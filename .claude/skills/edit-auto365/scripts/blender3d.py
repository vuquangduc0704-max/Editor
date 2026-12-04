#!/usr/bin/env python3
"""Dựng 3D CHÂN THỰC bằng Blender chạy nền (headless, script bpy) — studio sáng kiểu chụp sản phẩm, Cycles GPU + khử nhiễu.
Chạy từ thư mục làm việc ($WS, vd. D:\\Clip Ai) bằng python của venv:
  <python> scripts/blender3d.py --install        # tải Blender 4.5 LTS portable (.zip chính thức) vào $WS/tools/blender (1 lần, ~400 MB)
  <python> scripts/blender3d.py --check          # mã 0 = có Blender; in phiên bản + GPU (OptiX/CUDA) dùng được
  <python> scripts/blender3d.py render film_layers <out_dir> [--args '{"layers":[...]}' | --args-file a.json]
        [--frames 1 72] [--res 1920 1080] [--fps 24] [--engine CYCLES|EEVEE] [--samples 32] [--alpha] [--video out.mp4|out.mov]
  (cảnh = tên file trong scripts/blender/ hoặc đường dẫn .py; args cảnh: xem references/blender-3d.md)
API: import blender3d as B3; pngs = B3.render("film_layers", out_dir, args={...}, frames=(1, 72), res=(1920, 1080));
     B3.to_video(pngs, "x.mp4", 24)   # .mp4 = h264 crf 12 · .mov = ProRes 4444 giữ alpha (CapCut)
Ra trong out_dir: f_0001.png … + timing.json (giây/khung) + file phụ của cảnh (film_layers → layers.json toạ độ 2D để e365 vẽ nhãn).
Blender: E365_BLENDER (đường dẫn blender.exe) > $WS/tools/blender/*/blender.exe > PATH. Không cài gì vào ổ C.
Giấy phép: Blender = GPL (dùng thương mại thoải mái; ảnh render thuộc về người dựng)."""
import os, sys, re, json, time, glob, shutil, hashlib, zipfile, tarfile, argparse, subprocess, urllib.request
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
WIN, MAC = sys.platform.startswith("win"), sys.platform == "darwin"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCENES = HERE / "blender"
SERIES = "4.5"                                              # LTS — API bpy ổn định tới 2027
BASE_URL = f"https://download.blender.org/release/Blender{SERIES}/"

def workspace():
    """$WS: biến E365_WS > thư mục cha của scripts/ (khi chạy trong xưởng). Chạy thẳng từ skill (ổ C) → xưởng D:\\Clip Ai."""
    if os.environ.get("E365_WS"): return Path(os.environ["E365_WS"])
    if (ROOT / "SKILL.md").exists() and WIN and Path("D:/Clip Ai").exists(): return Path("D:/Clip Ai")
    return ROOT

TOOLS = workspace() / "tools" / "blender"

def _ver(p):
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", str(p)); return tuple(int(x or 0) for x in m.groups()) if m else (0,)

def find_blender():
    e = os.environ.get("E365_BLENDER")
    if e and Path(e).exists(): return Path(e)
    exe = "blender.exe" if WIN else "blender"
    c = sorted(glob.glob(str(TOOLS / "*" / exe)), key=_ver, reverse=True)
    if MAC: c += sorted(glob.glob(str(TOOLS / "*" / "Blender.app/Contents/MacOS/Blender")), key=_ver, reverse=True)
    if c: return Path(c[0])
    if MAC and Path("/Applications/Blender.app/Contents/MacOS/Blender").exists():
        return Path("/Applications/Blender.app/Contents/MacOS/Blender")
    w = shutil.which("blender"); return Path(w) if w else None

# ---------------- cài ----------------
def _get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "e365-blender-setup"})
    return urllib.request.urlopen(req, timeout=timeout)

def latest():
    """Bản 4.5.x mới nhất + tên file đúng nền tảng (zip Windows / tar.xz Linux / dmg Mac)."""
    html = _get(BASE_URL).read().decode("utf-8", "replace")
    plat = "windows-x64.zip" if WIN else ("macos-arm64.dmg" if MAC else "linux-x64.tar.xz")
    vs = sorted({m for m in re.findall(rf'href="blender-({re.escape(SERIES)}\.\d+)-{re.escape(plat)}"', html)}, key=_ver)
    if not vs: raise SystemExit(f"Không thấy bản {SERIES}.x cho {plat} ở {BASE_URL}")
    v = vs[-1]; return v, f"blender-{v}-{plat}", (f"blender-{v}.sha256" if f'blender-{v}.sha256' in html else None)

def install():
    b = find_blender()
    if b and _ver(b.parent.name)[:2] == _ver(SERIES)[:2] or (b and not str(b).startswith(str(TOOLS))):
        print("Đã có Blender:", b); return check()
    v, fn, sha_fn = latest(); TOOLS.mkdir(parents=True, exist_ok=True)
    if MAC:
        print(f"Mac: tải {BASE_URL}{fn}, kéo Blender.app vào {TOOLS / ('blender-' + v)}/ (hoặc /Applications) rồi chạy --check"); return 1
    dl = TOOLS / "_dl"; dl.mkdir(exist_ok=True); zp = dl / fn
    want = None
    if sha_fn:
        for line in _get(BASE_URL + sha_fn).read().decode().splitlines():
            p = line.split()
            if len(p) >= 2 and p[-1].lstrip("*") == fn: want = p[0].lower()
    def sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for blk in iter(lambda: f.read(1 << 22), b""): h.update(blk)
        return h.hexdigest()
    if not (zp.exists() and want and sha(zp) == want):
        print(f"Tải {BASE_URL}{fn} …", flush=True); tmp = zp.with_suffix(zp.suffix + ".part")
        with _get(BASE_URL + fn, timeout=120) as r, open(tmp, "wb") as f:
            n, tot, t0 = 0, int(r.headers.get("Content-Length") or 0), time.time()
            while True:
                blk = r.read(1 << 20)
                if not blk: break
                f.write(blk); n += len(blk)
                if n % (50 << 20) < (1 << 20): print(f"  {n >> 20} / {tot >> 20} MB ({(n >> 20) / max(time.time() - t0, 1e-3):.0f} MB/s)", flush=True)
        tmp.replace(zp)
    if want:
        got = sha(zp)
        if got != want: zp.unlink(); raise SystemExit(f"SHA-256 KHÔNG khớp ({got} ≠ {want}) → đã xoá, chạy lại --install")
        print("SHA-256 khớp:", want)
    else: print("CẢNH BÁO: không có file .sha256 để đối chiếu")
    print("Giải nén …", flush=True)
    if fn.endswith(".zip"):
        with zipfile.ZipFile(zp) as z: z.extractall(TOOLS)
    else:
        with tarfile.open(zp) as t: t.extractall(TOOLS)
    zp.unlink(missing_ok=True)
    try: dl.rmdir()
    except OSError: pass
    return check()

# ---------------- kiểm ----------------
PROBE = r"""
import bpy, json, sys
out = {"version": bpy.app.version_string, "gpu": {}}
p = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
    try:
        p.compute_device_type = t; p.get_devices()
        ds = [d.name for d in p.devices if d.type == t]
        if ds: out["gpu"][t] = ds
    except Exception: pass
print("E365JSON:" + json.dumps(out))
"""

def probe(b=None):
    b = b or find_blender()
    if not b: return None
    r = subprocess.run([str(b), "-b", "--factory-startup", "--python-expr", PROBE], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=180)
    for line in r.stdout.splitlines():
        if line.startswith("E365JSON:"): return json.loads(line[9:])
    raise SystemExit("Blender chạy lỗi:\n" + (r.stdout + r.stderr)[-2000:])

def check(quiet=False):
    b = find_blender()
    if not b:
        if not quiet: print("THIẾU Blender → <python> scripts/blender3d.py --install  (vào", TOOLS, ")")
        return 1
    info = probe(b)
    if not quiet:
        print("Blender:", info["version"], "—", b)
        if info["gpu"]: print("GPU Cycles:", "; ".join(f"{k}: {', '.join(v)}" for k, v in info["gpu"].items()))
        else: print("KHÔNG có GPU cho Cycles → render CPU (chậm, nên dùng --engine EEVEE hoặc ít sample)")
        if not shutil.which("ffmpeg"): print("THIẾU ffmpeg (cần cho to_video)")
    return 0

# ---------------- render ----------------
def scene_path(s):
    p = Path(s)
    if p.suffix == ".py" and p.exists(): return p.resolve()
    p = SCENES / (s if s.endswith(".py") else s + ".py")
    if not p.exists(): raise SystemExit(f"Không có cảnh {s} (thư mục {SCENES})")
    return p

def render(scene_script, out_dir, args=None, frames=(1, 72), res=(1920, 1080), engine="CYCLES", samples=None, alpha=False,
           fps=24, device="AUTO", only=None, log=True, timeout=None, **extra):
    """Chạy `blender -b --factory-startup -P <cảnh> -- <json>`; trả danh sách PNG (đã sắp). samples None → Cycles 32 / EEVEE 32.
    device: AUTO (OptiX → CUDA → CPU) | OPTIX | CUDA | CPU. only=[khung…] → chỉ render vài khung lẻ (soát).
    extra → _render (vd. look="Base Contrast", exposure=0.3)."""
    b = find_blender()
    if not b: raise SystemExit("Chưa có Blender → <python> scripts/blender3d.py --install")
    out = Path(out_dir).resolve(); out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("f_*.png"): old.unlink()
    a = dict(args or {})
    a["_render"] = {"out_dir": str(out), "frames": list(frames), "res": list(res), "engine": engine.upper(), "fps": fps,
                    "samples": samples, "alpha": bool(alpha), "device": device.upper(), "only": list(only or []), **extra}
    af = out / "_args.json"; af.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
    cmd = [str(b), "-b", "--factory-startup", "-noaudio", "-P", str(scene_path(scene_script)), "--", "@" + str(af)]
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    tail = []
    for line in p.stdout:
        tail = (tail + [line])[-60:]
        if log and (line.startswith(("E365", "Error", "Traceback")) or "Saved:" in line or "rror" in line[:40]):
            print("  " + line.rstrip(), flush=True)
    if p.wait(timeout=timeout): raise SystemExit("Blender lỗi:\n" + "".join(tail)[-3000:])
    pngs = sorted(out.glob("f_*.png"))
    if not pngs: raise SystemExit("Blender không ra khung nào:\n" + "".join(tail)[-3000:])
    if log:
        tj = out / "timing.json"; t = json.loads(tj.read_text()) if tj.exists() else {}
        print(f"Xong {len(pngs)} khung trong {time.time() - t0:.1f} s"
              + (f" — {t.get('avg_s', 0):.2f} s/khung ({t.get('device', '?')})" if t else ""), flush=True)
    return pngs

def to_video(pngs, out, fps=24, crf=12):
    """PNG → .mp4 (h264 crf 12, yuv420p) hoặc .mov (ProRes 4444, giữ alpha cho CapCut). Khung phải liên tiếp f_####.png."""
    pngs = [Path(x) for x in pngs]; out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.as_posix()}'\nduration {1 / fps:.6f}\n" for p in pngs), encoding="utf-8")
    src = ["-f", "concat", "-safe", "0", "-i", str(lst)]
    if out.suffix.lower() == ".mov":
        codec = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", "-vendor", "apl0"]
    else:
        codec = ["-c:v", "libx264", "-crf", str(crf), "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                 "-vf", "format=rgb24"]  # alpha (nếu có) bị bỏ → nền đen; muốn nền trong suốt dùng .mov
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "4", *src, "-r", str(fps), *codec, str(out)],
                       capture_output=True, text=True)
    lst.unlink(missing_ok=True)
    if r.returncode: raise SystemExit("ffmpeg lỗi: " + r.stderr[-2000:])
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", help="render"); ap.add_argument("scene", nargs="?"); ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--install", action="store_true"); ap.add_argument("--check", action="store_true")
    ap.add_argument("--args", default=None, help="JSON args của cảnh"); ap.add_argument("--args-file", default=None)
    ap.add_argument("--frames", nargs=2, type=int, default=(1, 72)); ap.add_argument("--res", nargs=2, type=int, default=(1920, 1080))
    ap.add_argument("--fps", type=int, default=24); ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--samples", type=int, default=None); ap.add_argument("--alpha", action="store_true")
    ap.add_argument("--device", default="AUTO"); ap.add_argument("--video", default=None)
    ap.add_argument("--only", nargs="*", type=int, default=None, help="chỉ render các khung này (soát nhanh)")
    a = ap.parse_args()
    if a.install: sys.exit(install())
    if a.check: sys.exit(check())
    if a.cmd != "render" or not (a.scene and a.out_dir): ap.error("cần: render <cảnh> <out_dir> (hoặc --install / --check)")
    args = json.loads(Path(a.args_file).read_text(encoding="utf-8")) if a.args_file else (json.loads(a.args) if a.args else {})
    pngs = render(a.scene, a.out_dir, args, tuple(a.frames), tuple(a.res), a.engine, a.samples, a.alpha, a.fps, a.device, a.only)
    if a.video: print("Video:", to_video(pngs, a.video, a.fps))

if __name__ == "__main__":
    main()
