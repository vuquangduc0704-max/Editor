"""Ảnh → video chuyển động trên máy: FastWan2.2-TI2V-5B (Apache-2.0), 3 bước DMD, GPU 8 GB nhờ đẩy từng khối qua RAM.
Chạy: videogen.py <jobs.json>   job: {out, image, prompt, frames, seed, key}"""
import sys, time
from pathlib import Path
import cv2, numpy as np
import faces
from common import CFG, dump, ff, hf_cache, home, load, sha

REPO_ID = "FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"
STEPS = [1000, 757, 522]
LICENSE = "FastWan2.2-TI2V-5B: Apache-2.0"


def root(): return next(iter(sorted(Path(hf_cache()).glob(f"models--{REPO_ID.replace('/', '--')}/snapshots/*"))), None)


def installed():
    r = root(); return bool(r and list(r.glob("transformer/*.safetensors")) and list(r.glob("vae/*.safetensors")) and len(list(r.glob("text_encoder/*.safetensors"))) >= 3)


def keep(key_rgb, clip):
    """Độ giống mặt THẤP NHẤT giữa video và ảnh khoá (lấy mẫu cả clip, gồm đoạn cuối hay hỏng). Ảnh khoá không có mặt → None."""
    k = key_rgb[:, :, ::-1].copy(); f = faces.detect(k)
    if not f: return None
    E = [faces.embed(k, x) for x in f[:2]]; r = []
    for i in np.linspace(CFG["video"]["skip"], len(clip) - 1, 6).astype(int):
        b = clip[i][:, :, ::-1].copy(); G = [faces.embed(b, x) for x in faces.detect(b)[:3]]; r.append(min(max((faces.same(e, g) for g in G), default=0) for e in E))
    return round(min(r), 3)


def main(jobs):
    import torch
    from diffusers import AutoencoderKLWan, WanTransformer3DModel
    from diffusers.hooks import apply_group_offloading
    from transformers import AutoTokenizer, UMT5EncoderModel
    todo = [j for j in load(jobs) if not (Path(j["out"]).exists() and (load(Path(j["out"]).with_suffix(".json"), {}) or {}).get("key") == j["key"])]
    if not todo: return
    torch.set_grad_enabled(False); r = root(); V = CFG["video"]; t0 = time.time(); dt = torch.bfloat16
    tok = AutoTokenizer.from_pretrained(r / "tokenizer"); emb = {}; kho = home() / "cache" / "wan_text"; kho.mkdir(parents=True, exist_ok=True); te = None
    for p in {j["prompt"] for j in todo}:
        f = kho / f"{sha(p)}.pt"
        if not f.exists():
            if te is None:                                                  # bộ đọc chữ 11 GB: đẩy từng lớp qua GPU (CPU mất ~1 phút/câu)
                te = UMT5EncoderModel.from_pretrained(r / "text_encoder", torch_dtype=dt).eval(); apply_group_offloading(te, onload_device=torch.device("cuda"), offload_device=torch.device("cpu"), offload_type="leaf_level", use_stream=True)
            x = tok(p, padding="max_length", max_length=512, truncation=True, return_tensors="pt").to("cuda"); n = int(x.attention_mask.sum())
            h = te(x.input_ids, x.attention_mask).last_hidden_state.cpu(); h[:, n:] = 0; torch.save(h[:, :n].clone(), f)
        h = torch.load(f, weights_only=True); emb[p] = torch.cat([h, torch.zeros(1, 512 - h.shape[1], h.shape[2], dtype=h.dtype)], 1)
    del te; torch.cuda.empty_cache(); print(f"  đọc mô tả chuyển động xong {time.time() - t0:.0f}s", flush=True)
    tr = WanTransformer3DModel.from_pretrained(r / "transformer", torch_dtype=dt).eval()
    apply_group_offloading(tr, onload_device=torch.device("cuda"), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=1, use_stream=True)
    vae = AutoencoderKLWan.from_pretrained(r / "vae", torch_dtype=dt).eval(); vae.enable_tiling()
    mean = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1).to("cuda", torch.float32); std = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1).to("cuda", torch.float32)
    for q, j in enumerate(todo):
        W, H = j.get("w", V["width"]), j.get("h", V["height"]); F = j["frames"]; g = torch.Generator("cpu").manual_seed(j["seed"])
        im = cv2.imread(j["image"]); s = max(W / im.shape[1], H / im.shape[0]); im = cv2.resize(im, (round(im.shape[1] * s), round(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
        y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2; im = im[y:y + H, x:x + W, ::-1].copy()
        px = torch.from_numpy(im).permute(2, 0, 1)[None, :, None].to("cuda", dt) / 127.5 - 1
        vae.to("cuda"); cond = ((vae.encode(px).latent_dist.mode().float() - mean) / std).to(torch.float32); vae.to("cpu"); torch.cuda.empty_cache()
        best = None
        for n in range(V["tries"]):                                      # mặt lệch khỏi ảnh khoá thì thử hạt khác, giữ bản tốt nhất
            shp = (1, cond.shape[1], (F - 1) // 4 + 1, cond.shape[3], cond.shape[4]); mask = torch.ones((1, 1, *shp[2:]), device="cuda"); mask[:, :, 0] = 0
            g = torch.Generator("cpu").manual_seed(j["seed"] + 7919 * n); x = torch.randn(shp, generator=g).to("cuda"); hold = float(j.get("hold", V["hold"]))
            e = emb[j["prompt"]].to("cuda", dt)
            for i, t in enumerate(STEPS):
                xi = mask * x + (1 - mask) * cond; ts = (mask[0, 0, :, ::2, ::2] * t).flatten()[None]
                with torch.autocast("cuda", enabled=False): v = tr(hidden_states=xi.to(dt), timestep=ts, encoder_hidden_states=e, return_dict=False)[0].float()
                x0 = xi - t / 1000 * v
                if i == 0: x0 = (1 - hold) * x0 + hold * cond                  # kéo bố cục về ảnh khoá; giữ đúng 3 mốc nhiễu đã huấn luyện (mốc khác sinh đốm trắng)
                if i + 1 < len(STEPS): k = STEPS[i + 1] / 1000; x = (1 - k) * x0 + k * torch.randn(shp, generator=g).to("cuda")
            x = (mask * x0 + (1 - mask) * cond) * std + mean; torch.cuda.empty_cache(); vae.to("cuda")
            o = vae.decode(x.to(dt), return_dict=False)[0][0].float().clamp(-1, 1); vae.to("cpu")
            a = ((o.permute(1, 2, 3, 0) + 1) * 127.5).round().byte().cpu().numpy(); del o; torch.cuda.empty_cache()
            A = a.astype(np.float32); m0, s0 = im.reshape(-1, 3).mean(0), im.reshape(-1, 3).std(0); ref = A[V["skip"]:].reshape(-1, 3)
            a = np.clip((A - ref.mean(0)) * (s0 / np.maximum(ref.std(0), 1)) + m0, 0, 255).astype(np.uint8)      # model đẩy gắt tương phản: kéo màu về ảnh khoá, một hệ số cho cả clip nên không nhấp nháy
            sim = keep(im, a); best = (sim, a, n) if best is None or (sim or 0) > (best[0] or 0) else best
            if sim is None or sim >= V["face_keep"]: break
        sim, a, n = best
        out = Path(j["out"]); tmp = out.with_suffix(".tmp.mp4")
        ff("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(V["fps"]), "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", tmp, stdin_bytes=a.tobytes()); tmp.replace(out)
        g8 = np.stack([cv2.resize(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), (90, 160)) for f in a]).astype(np.float32)
        dump(out.with_suffix(".json"), dict(key=j["key"], prompt=j["prompt"], seed=j["seed"] + 7919 * n, face_keep=sim, frames=len(a), motion=round(float(np.abs(np.diff(g8, axis=0)).mean()), 3), ai=True, license=LICENSE))
        print(f"  video {q + 1}/{len(todo)} {out.stem}: {len(a)} khung, giữ mặt {sim} (lần {n + 1}), {time.time() - t0:.0f}s, VRAM đỉnh {torch.cuda.max_memory_allocated() / 2 ** 30:.1f} GB", flush=True)


if __name__ == "__main__": main(sys.argv[1])
