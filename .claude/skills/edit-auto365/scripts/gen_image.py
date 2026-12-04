#!/usr/bin/env python3
"""Tạo ảnh minh hoạ bằng AI chạy NGAY TRÊN MÁY (không cần tài khoản/API key) — SDXL 1.0 + SDXL-Lightning 8 bước.
Chạy từ thư mục làm việc ($WS):
  <python> scripts/gen_image.py --install          # cài torch + diffusers, tải model (~7 GB) vào $WS/models/hf (1 lần)
  <python> scripts/gen_image.py --check            # mã 0 = sẵn sàng
  <python> scripts/gen_image.py <out.png> "<prompt tiếng Anh>" [--ar 16:9|9:16|1:1|4:3] [--n 4] [--seed 7]
                                [--look dark|clean|flat|none] [--ref anh_mau.png --strength 0.55]
Ra: <out>.png (n>1 → <out>_1.png … <out>_n.png) đã phóng lên 1920x1080 / 1080x1920 / 1080x1080 / 1440x1080,
kèm <out>.json (prompt, seed, model, giấy phép, "ai": true) để ghi brief.md và báo ảnh nào là AI.
GPU: NVIDIA (CUDA) / Apple Silicon (MPS); không có GPU vẫn chạy CPU nhưng rất chậm (vài phút/ảnh).
Giấy phép: SDXL 1.0 + SDXL-Lightning = CreativeML OpenRAIL++-M (dùng thương mại được, theo điều khoản hạn chế sử dụng);
VAE fp16-fix = MIT. Ảnh AI CHỈ để minh hoạ/bối cảnh, không làm bằng chứng (xem SKILL.md)."""
import os, sys, json, math, argparse, subprocess, time
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("HF_HOME", str(ROOT / "models" / "hf"))
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error"); os.environ.setdefault("DIFFUSERS_VERBOSITY", "error")
import warnings; warnings.filterwarnings("ignore")
WIN, MAC = sys.platform.startswith("win"), sys.platform == "darwin"

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
BASE_FILES = ["model_index.json", "scheduler/*", "tokenizer/*", "tokenizer_2/*", "unet/config.json",
              "text_encoder/config.json", "text_encoder/model.fp16.safetensors",
              "text_encoder_2/config.json", "text_encoder_2/model.fp16.safetensors"]
LIGHT, LIGHT_FILE = "ByteDance/SDXL-Lightning", "sdxl_lightning_8step_unet.safetensors"
VAE = "madebyollin/sdxl-vae-fp16-fix"
STEPS = 8
# kích thước sinh (bucket SDXL) → kích thước giao
AR = {"16:9": ((1344, 768), (1920, 1080)), "9:16": ((768, 1344), (1080, 1920)),
      "1:1": ((1024, 1024), (1080, 1080)), "4:3": ((1152, 896), (1440, 1080))}
LOOK = {
    "dark": "cinematic photo, dark moody automotive studio, low-key lighting, deep shadows, subtle red rim light, "
            "photorealistic, sharp focus, high detail",
    "clean": "clean commercial product photo, soft studio lighting, neutral background, photorealistic, sharp focus, high detail",
    "flat": "flat vector illustration, minimal, clean shapes, dark charcoal background, white and red accents",
    "none": "",
}
NOTEXT = "no text, no letters, no watermark, no logo"


def pip(*a):
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *a])
    if r.returncode: sys.exit(f"pip lỗi khi cài: {' '.join(a)}")


def has(m):
    import importlib.util as u
    return u.find_spec(m) is not None


def install():
    t0 = time.time()
    if not has("torch"):
        print("== Cài PyTorch (~2,5 GB)…", flush=True)
        if WIN or sys.platform.startswith("linux"):
            gpu = subprocess.run(["nvidia-smi"], capture_output=True).returncode == 0 if _which("nvidia-smi") else False
            pip("torch", "--index-url", "https://download.pytorch.org/whl/" + ("cu128" if gpu else "cpu"))
        else:
            pip("torch")
    if not all(has(m) for m in ("diffusers", "transformers", "accelerate", "safetensors")):
        print("== Cài diffusers + transformers + accelerate…", flush=True)
        pip("diffusers>=0.31", "transformers", "accelerate", "safetensors", "huggingface_hub")
    from huggingface_hub import snapshot_download, hf_hub_download
    print(f"== Tải model vào {os.environ['HF_HOME']} (~7 GB, lần đầu lâu)…", flush=True)
    for repo, pats in PATTERNS.items(): snapshot_download(repo, allow_patterns=pats)
    hf_hub_download(LIGHT, LIGHT_FILE)
    print(f"Xong cài ({(time.time() - t0) / 60:.1f} phút).")
    return check()


def _which(x):
    import shutil
    return shutil.which(x)


PATTERNS = {BASE: BASE_FILES, VAE: ["config.json", "diffusion_pytorch_model.safetensors"]}


def _local(repo, fn=None):
    from huggingface_hub import snapshot_download, hf_hub_download
    try:
        if fn: return hf_hub_download(repo, fn, local_files_only=True)
        return snapshot_download(repo, allow_patterns=PATTERNS[repo], local_files_only=True)
    except Exception:
        return None


def check(quiet=False):
    miss = [m for m in ("torch", "diffusers", "transformers", "accelerate") if not has(m)]
    if miss:
        if not quiet: print("THIẾU thư viện:", ", ".join(miss), "→ <python> scripts/gen_image.py --install")
        return 1
    m = [n for n, p in [("SDXL base", _local(BASE)), ("SDXL-Lightning", _local(LIGHT, LIGHT_FILE)), ("VAE", _local(VAE))] if not p]
    if m:
        if not quiet: print("THIẾU model:", ", ".join(m), "→ <python> scripts/gen_image.py --install")
        return 1
    import torch
    dev = "cuda" if torch.cuda.is_available() else "mps" if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu"
    if not quiet: print(f"OK tạo ảnh trên máy: SDXL-Lightning, thiết bị {dev}" + ("" if dev != "cpu" else " (CPU — rất chậm)"))
    return 0


def load(img2img):
    import torch
    from diffusers import (StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, UNet2DConditionModel,
                           AutoencoderKL, EulerDiscreteScheduler)
    from safetensors.torch import load_file
    os.environ["HF_HUB_OFFLINE"] = "1"
    dev = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    dt = torch.float16 if dev != "cpu" else torch.float32
    base = _local(BASE)
    unet = UNet2DConditionModel.from_config(UNet2DConditionModel.load_config(base, subfolder="unet")).to(dt)
    unet.load_state_dict(load_file(_local(LIGHT, LIGHT_FILE), device="cpu"))
    vae = AutoencoderKL.from_pretrained(_local(VAE), torch_dtype=dt)
    cls = StableDiffusionXLImg2ImgPipeline if img2img else StableDiffusionXLPipeline
    kw = dict(unet=unet, vae=vae, torch_dtype=dt)
    if dev != "cpu": kw["variant"] = "fp16"
    pipe = cls.from_pretrained(base, **kw)
    pipe.scheduler = EulerDiscreteScheduler.from_config(pipe.scheduler.config, timestep_spacing="trailing")
    if dev == "cuda" and torch.cuda.get_device_properties(0).total_memory < 12 * 1024 ** 3:
        pipe.enable_model_cpu_offload()          # GPU 8 GB: chuyển từng khối lên GPU khi cần
    else:
        pipe.to(dev)
    pipe.set_progress_bar_config(disable=True)
    return pipe, dev


def fit(img, size):
    """Cắt giữa + đổi cỡ ảnh mẫu về đúng khung sinh."""
    from PIL import Image
    W, H = size; w, h = img.size; s = max(W / w, H / h)
    img = img.convert("RGB").resize((math.ceil(w * s), math.ceil(h * s)), Image.LANCZOS)
    l, t = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((l, t, l + W, t + H))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", nargs="?"); ap.add_argument("prompt", nargs="?")
    ap.add_argument("--install", action="store_true"); ap.add_argument("--check", action="store_true")
    ap.add_argument("--ar", default="16:9", choices=AR); ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--seed", type=int, default=None); ap.add_argument("--look", default="dark", choices=LOOK)
    ap.add_argument("--ref"); ap.add_argument("--strength", type=float, default=0.55)
    a = ap.parse_args()
    if a.install: sys.exit(install())
    if a.check: sys.exit(check())
    if not (a.out and a.prompt): ap.error("cần <out.png> và \"<prompt>\" (hoặc --install / --check)")
    if check(quiet=True): sys.exit("Chưa cài tạo ảnh → <python> scripts/gen_image.py --install")
    import torch
    from PIL import Image, ImageFilter
    gen_size, out_size = AR[a.ar]
    prompt = ", ".join(x for x in [a.prompt.strip().rstrip(","), LOOK[a.look], NOTEXT] if x)
    seed0 = a.seed if a.seed is not None else int(time.time()) % 100000
    t0 = time.time(); pipe, dev = load(bool(a.ref)); print(f"Nạp model {time.time() - t0:.0f} s ({dev})", flush=True)
    ref = fit(Image.open(a.ref), gen_size) if a.ref else None
    out = Path(a.out).with_suffix(".png"); out.parent.mkdir(parents=True, exist_ok=True)
    paths = [out] if a.n == 1 else [out.with_name(f"{out.stem}_{i + 1}.png") for i in range(a.n)]
    meta = []
    for i, p in enumerate(paths):
        seed = seed0 + i; t1 = time.time()
        g = torch.Generator("cpu").manual_seed(seed)
        kw = dict(prompt=prompt, num_inference_steps=STEPS, guidance_scale=0.0, generator=g)
        if ref is not None: kw.update(image=ref, strength=a.strength)
        else: kw.update(width=gen_size[0], height=gen_size[1])
        img = pipe(**kw).images[0]
        img = img.resize(out_size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
        img.save(p)
        print(f"  {p}  (seed {seed}, {time.time() - t1:.1f} s)", flush=True)
        meta.append(dict(file=p.name, seed=seed))
    info = dict(ai=True, model="SDXL 1.0 + SDXL-Lightning 8-step (local)", license="CreativeML OpenRAIL++-M",
                prompt=a.prompt, full_prompt=prompt, look=a.look, ar=a.ar, ref=a.ref, strength=a.strength if a.ref else None,
                images=meta, created=time.strftime("%Y-%m-%d %H:%M"))
    out.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Xong {len(paths)} ảnh — XEM ẢNH trước khi dùng (tay, chữ, logo méo, xe sai dáng).")


if __name__ == "__main__":
    main()
