"""Ảnh AI trên máy: RealVisXL 5 + IP-Adapter (giữ mặt, chỉ bật sau nửa số bước để bố cục theo mô tả, không bị ảnh thẻ ép nhìn thẳng).
"fast": true trong config = SDXL-Lightning 8 bước: nhanh gấp đôi nhưng ít nghe mô tả góc máy. Chạy: images.py <jobs.json>  (tiến trình riêng để trả VRAM).
job: {out, prompt, w, h, seed, n, refs:[png], eyes:bool, expect:[png ref], faces:int, side:"left|right|null", key}"""
import sys, time
from pathlib import Path
import cv2, numpy as np
import faces
from common import CFG, dump, hf_cache, load

BASE, LIGHT, VAE, IPA = "SG161222/RealVisXL_V5.0", "ByteDance/SDXL-Lightning", "madebyollin/sdxl-vae-fp16-fix", "h94/IP-Adapter"
NEG = ("cartoon, anime, 3d render, painting, text, watermark, logo, deformed hands, extra fingers, extra limbs, deformed face, plastic skin, oversaturated, "
       "looking at camera, eye contact, passport photo, studio backdrop, posing, nude, cleavage")
LICENSE = "RealVisXL V5.0 + SDXL-Lightning: CreativeML OpenRAIL++-M; IP-Adapter: Apache-2.0"


def installed():
    r = Path(hf_cache()); ok = lambda repo, f: any(r.glob(f"models--{repo.replace('/', '--')}/snapshots/*/{f}"))
    return ok(BASE, "unet/*.fp16.safetensors") and ok(LIGHT, "*8step_lora.safetensors") and ok(VAE, "*.safetensors") and ok(IPA, "sdxl_models/*plus-face*.safetensors") and ok(IPA, "models/image_encoder/model.safetensors")


def load_pipe():
    import torch
    from diffusers import AutoencoderKL, DPMSolverMultistepScheduler, EulerDiscreteScheduler, StableDiffusionXLPipeline
    from diffusers.hooks import apply_layerwise_casting
    from transformers import CLIPVisionModelWithProjection
    k = dict(cache_dir=hf_cache(), torch_dtype=torch.float16, local_files_only=True)
    pipe = StableDiffusionXLPipeline.from_pretrained(BASE, variant="fp16", use_safetensors=True, vae=AutoencoderKL.from_pretrained(VAE, **k),
                                                     image_encoder=CLIPVisionModelWithProjection.from_pretrained(IPA, subfolder="models/image_encoder", **k), **k)
    if CFG["image"]["fast"]:
        pipe.load_lora_weights(LIGHT, weight_name="sdxl_lightning_8step_lora.safetensors", cache_dir=hf_cache(), local_files_only=True); pipe.fuse_lora(); pipe.unload_lora_weights()
    pipe.load_ip_adapter(IPA, subfolder="sdxl_models", weight_name="ip-adapter-plus-face_sdxl_vit-h.safetensors", image_encoder_folder=None, cache_dir=hf_cache(), local_files_only=True)
    if CFG["image"]["fast"]: pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    else: pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True, algorithm_type="dpmsolver++")
    apply_layerwise_casting(pipe.unet, storage_dtype=torch.float8_e4m3fn, compute_dtype=torch.float16, non_blocking=True,      # GPU 8 GB: fp16 tràn VRAM 140 s/ảnh, fp8 9 s/ảnh
                            skip_modules_pattern=("norm", "time_embedding", "add_embedding", "conv_in", "conv_out", "encoder_hid_proj"))
    pipe.enable_model_cpu_offload(); pipe.vae.enable_tiling(); pipe.set_progress_bar_config(disable=True)
    return pipe


def encode(pipe, text, neg):
    """Prompt dài hơn 77 token: chia khúc 75 rồi nối, không bị cắt cụt."""
    import torch
    out = []; pooled = []
    toks = [[t(s, add_special_tokens=False, truncation=False, verbose=False).input_ids for s in (text, neg)]
            for t in (pipe.tokenizer, pipe.tokenizer_2)]
    n = max(1, max(-(-len(x) // 75) for pair in toks for x in pair))
    for tk, te, pair in zip((pipe.tokenizer, pipe.tokenizer_2), (pipe.text_encoder, pipe.text_encoder_2), toks):
        te.to("cuda"); row = []; pp = []
        for ids in pair:
            hs = []
            for i in range(n):
                c = ids[i * 75:i * 75 + 75]; c = [tk.bos_token_id] + c + [tk.eos_token_id]; c += [tk.pad_token_id] * (77 - len(c))
                o = te(torch.tensor([c], device="cuda"), output_hidden_states=True); hs.append(o.hidden_states[-2])
                if i == 0: pp.append(o[0])
            row.append(torch.cat(hs, 1))
        out.append(row); pooled = pp; te.to("cpu")
    return dict(prompt_embeds=torch.cat([out[0][0], out[1][0]], -1), negative_prompt_embeds=torch.cat([out[0][1], out[1][1]], -1),
                pooled_prompt_embeds=pooled[0], negative_pooled_prompt_embeds=pooled[1])


def score(bgr, j):
    """Điểm chọn ảnh: đúng số mặt, giống nhân vật, hướng nhìn đúng trục. Trả (điểm, báo cáo, có lật ảnh không)."""
    fs = faces.detect(bgr); want = j.get("faces"); r = dict(found=len(fs), expected=want, match=[]); sc = 0.0; flip = False
    if want is not None: sc -= abs(len([f for f in fs if f[2] > .09 * bgr.shape[1]]) - want) * (1.0 if want else .6)
    if fs and j.get("expect"):
        emb = [faces.embed(bgr, f) for f in fs[:3]]
        for ref in j["expect"]:
            rf = cv2.imread(ref); d = faces.detect(rf)
            if d: e = faces.embed(rf, d[0]); r["match"].append(round(max(faces.same(e, x) for x in emb), 3))
        if r["match"]: sc += min(r["match"]) * 1.5
    if len(fs) and j.get("side") and (want or 0) == 1:
        y = faces.yaw(fs[0]); r["yaw"] = round(y, 2); sc += min(abs(y), .6) * .8; flip = (y < -.12) if j["side"] == "left" else (y > .12)   # người bên trái nhìn sang phải
    sc += min(cv2.Laplacian(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var(), 300) / 3000
    return sc, r, flip


def eyes_only(bgr):
    """Cắt vùng trán–mắt–mũi theo mốc mặt: miệng nằm ngoài khung (người đang nói mà không có lip-sync)."""
    f = faces.detect(bgr)
    if not f: return None
    f = f[0]; H, W = bgr.shape[:2]; ey, my = (f[5] + f[7]) / 2, (f[11] + f[13]) / 2; cx = (f[4] + f[6]) / 2; bot = ey + (my - ey) * .66; h = min((my - ey) * 2.7, bot, H); w = h * W / H; x = float(np.clip(cx - w / 2, 0, W - w)); y = bot - h
    return cv2.resize(bgr[int(y):int(bot), int(x):int(x + w)], (W, H), interpolation=cv2.INTER_LANCZOS4)


def main(jobs):
    import torch
    from PIL import Image
    c = CFG["image"]; todo = [j for j in load(jobs) if not (Path(j["out"]).exists() and (load(Path(j["out"]).with_suffix(".json"), {}) or {}).get("key") == j["key"])]
    if not todo: return
    steps = 8 if c["fast"] else c["steps"]; cfg = 1.5 if c["fast"] else c["cfg"]; pipe = load_pipe(); blank = Image.new("RGB", (224, 224), (127, 127, 127)); t0 = time.time()
    for q, j in enumerate(todo):
        refs = [Image.fromarray(cv2.cvtColor(faces.crop(im, (faces.detect(im) or [[0, 0, im.shape[1], im.shape[0]]])[0]), cv2.COLOR_BGR2RGB)).resize((448, 448)) for im in map(cv2.imread, j.get("refs", []))]
        emb = encode(pipe, j["prompt"], NEG + (", " + j["negative"] if j.get("negative") else "")); kw = {}
        if len(refs) == 2:                                             # hai người: mỗi mặt một nửa khung
            m = np.zeros((2, j["h"], j["w"]), np.float32); m[0, :, :j["w"] // 2] = 1; m[1, :, j["w"] // 2:] = 1
            kw = dict(ip_adapter_image=[refs], cross_attention_kwargs={"ip_adapter_masks": [torch.from_numpy(m)[None]]}); scale = [[c["ip_scale"]] * 2]; off = [[0.0] * 2]
        else:
            kw = dict(ip_adapter_image=refs[0] if refs else blank); scale = c["ip_scale"] if refs else 0.0; off = 0.0
        def cb(p, i, t, k): p.set_ip_adapter_scale(scale if i + 1 >= c["ip_start"] * steps else off); return k
        best = None; n = j.get("n", c["candidates"])
        for i in range(n * 2):                                         # đủ tốt thì dừng sớm; sai số người thì thử thêm tới gấp đôi
            good = best and best[1]["found"] == best[1]["expected"] and all(x >= .5 for x in best[1]["match"]) and (not j.get("side") or abs(best[1].get("yaw", 0)) > .2)
            if best and (good and i >= 1 or i >= n and best[1]["found"] == best[1]["expected"]): break
            sd = j["seed"] + i * 1009
            pipe.set_ip_adapter_scale(off)
            im = pipe(**emb, **kw, width=j["w"], height=j["h"], num_inference_steps=steps, guidance_scale=cfg, callback_on_step_end=cb, generator=torch.Generator("cpu").manual_seed(sd)).images[0]
            bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); s, r, fl = score(bgr, j)
            if best is None or s > best[0]: best = (s, r, fl, bgr, sd)
        s, r, fl, bgr, sd = best
        if fl: bgr = cv2.flip(bgr, 1)
        if j.get("eyes"): e = eyes_only(bgr); bgr = bgr if e is None else e; r["eyes_crop"] = e is not None
        out = Path(j["out"]); cv2.imwrite(str(out), bgr); dump(out.with_suffix(".json"), dict(key=j["key"], prompt=j["prompt"], seed=sd, score=round(s, 3), mirrored=bool(fl), **r, ai=True, license=LICENSE))
        print(f"  ảnh {q + 1}/{len(todo)} {out.stem}: mặt {r['found']}/{r['expected']} giống {r['match']} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__": main(sys.argv[1])
