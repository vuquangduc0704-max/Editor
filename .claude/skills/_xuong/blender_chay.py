"""Gọi Blender headless cho các skill 3d-* (chạy bằng Python thường, KHÔNG phải trong Blender).
  render(spec, thu_muc, khung=(1,120), co=(1920,1080), fps=30, mau=32, nen_trong=False, chi=[1,60]) → danh sách PNG
  ra_video(png, "x.mp4"|"x.mov", fps)   # .mov = ProRes 4444 giữ nền trong suốt cho CapCut
Tìm Blender: biến BLENDER_EXE → %LOCALAPPDATA%/video-giai-thich (bản cài của repo Editor) → PATH."""
import glob, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
DAY = Path(__file__).resolve().parent

def tim_blender():
    e = os.environ.get("BLENDER_EXE")
    if e and Path(e).exists(): return e
    exe = "blender.exe" if os.name == "nt" else "blender"
    goc = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "video-giai-thich")
    c = sorted(glob.glob(os.path.join(goc, "blender-*", exe)), key=lambda p: [int(x) for x in re.findall(r"\d+", Path(p).parent.name)])
    if c: return c[-1]
    w = shutil.which("blender")
    if w: return w
    raise SystemExit("THIẾU Blender 4.5 LTS → chạy CAI-DAT-EDITOR.bat (bước 8b) hoặc đặt biến BLENDER_EXE")

def render(spec, thu_muc, khung=(1, 120), co=(1920, 1080), fps=30, mau=32, nen_trong=False, chi=None, may="CYCLES"):
    ra = Path(thu_muc).resolve(); ra.mkdir(parents=True, exist_ok=True)
    for f in ra.glob("k_*.png"): f.unlink()
    s = dict(spec); s["_r"] = dict(ra=str(ra), khung=list(khung), co=list(co), fps=fps, mau=mau, trong=bool(nen_trong), chi=list(chi or []), may=may)
    js = ra / "_canh.json"; js.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    t0 = time.time(); nhat = ra / "_blender.log"
    with open(nhat, "w", encoding="utf-8", errors="replace") as lg:
        ma = subprocess.run([tim_blender(), "-b", "--factory-startup", "-noaudio", "--python-exit-code", "7",
                             "-P", str(DAY / "canh3d.py"), "--", str(js)], stdout=lg, stderr=subprocess.STDOUT).returncode
    png = sorted(ra.glob("k_*.png")); can = len(chi) if chi else khung[1] - khung[0] + 1
    if ma or len(png) != can:
        raise SystemExit(f"Blender lỗi (mã {ma}, {len(png)}/{can} khung):\n" + nhat.read_text(encoding="utf-8", errors="replace")[-2500:])
    print(f"Xong {len(png)} khung / {time.time()-t0:.0f} s ({(time.time()-t0)/len(png):.2f} s/khung) → {ra}", flush=True)
    return png

def ra_video(png, ra, fps=30, crf=14):
    ra = Path(ra); ra.parent.mkdir(parents=True, exist_ok=True); m = Path(png[0]).parent / "k_%04d.png"
    dau = int(Path(png[0]).stem[2:])
    if ra.suffix.lower() == ".mov": c = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"]
    else: c = ["-c:v", "libx264", "-crf", str(crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-start_number", str(dau), "-i", str(m), *c, "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(ra)], check=True)
    return ra

def tham_so(mo_ta):
    """Bộ tham số dòng lệnh chung cho 4 skill 3d-*."""
    import argparse
    a = argparse.ArgumentParser(description=mo_ta, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--mau-vat", default="den_bi", help="'den_bi' (mô hình mẫu) | file .glb/.gltf/.obj/.fbx/.stl | ảnh .png/.webp/.jpg (chỉ 3d-product)")
    a.add_argument("--dai", type=float, default=5.0, help="giây"); a.add_argument("--fps", type=int, default=30)
    a.add_argument("--khung", default="1920x1080", help="1920x1080 | 1080x1920 …"); a.add_argument("--nen", default="toi", help="toi | sang | trong (nền trong suốt → .mov)")
    a.add_argument("--mau", type=int, default=32, help="số mẫu Cycles: 16 nháp · 32 thường · 96 giao kính/kim loại")
    a.add_argument("--xem", default="", help="chỉ render vài giây lẻ để soát, vd. 0,2.5,4.9"); a.add_argument("--ra", required=True)
    a.add_argument("--nhan-mau", default="#E11C28", help="màu nhấn vòng viền mô hình mẫu / nhãn")
    a.add_argument("--mat-na", action="store_true", help="xuất mặt nạ sản phẩm (.mov, alpha) cùng cú máy → vfx-auto/hau_ky đặt khói, tia sáng phía SAU sản phẩm")
    a.add_argument("--vo-kinh", default="", help="tên linh kiện (cách nhau dấu phẩy) biến thành vỏ kính trong để thấy ruột")
    a.add_argument("--xoay-dau", type=float, default=0, help="xoay mô hình (độ) để mặt trước quay về máy")
    return a

def chay(a, spec, ghep=None):
    """Render theo tham số chung → video, hoặc ảnh ghép khi --xem. ghep(png, i, thu_muc) → ảnh đã vẽ nhãn (tuỳ chọn)."""
    if a.mat_na: a.nen, a.mau = "trong", 6; spec["mat_na"] = True
    W, H = map(int, a.khung.split("x")); n = max(2, round(a.dai * a.fps)); ra = Path(a.ra)
    if a.nen == "trong" and ra.suffix.lower() != ".mov" and not a.xem: raise SystemExit("--nen trong cần --ra …​.mov (mp4 không giữ được nền trong suốt)")
    chi = sorted({min(n, max(1, round(float(x) * a.fps) + 1)) for x in a.xem.split(",")}) if a.xem else None
    tam = ra.parent / ("_" + ra.stem + ("_xem" if chi else "_khung"))
    spec = {"vat": a.mau_vat, "nen": a.nen, "nhan_mau": a.nhan_mau, "xoay_dau": a.xoay_dau, "vo_kinh": a.vo_kinh, **spec}
    png = render(spec, tam, (1, n), (W, H), a.fps, a.mau, a.nen == "trong", chi)
    if ghep: png = ghep(png, tam)
    if chi:
        from PIL import Image
        w = 960 if W >= H else 480; h = round(w * H / W); cot = min(3 if W >= H else 5, len(png))
        s = Image.new("RGB", (w * cot, h * -(-len(png) // cot)), "#777")
        for i, p in enumerate(png):
            im = Image.open(p).convert("RGBA").resize((w, h)); s.paste(im, (i % cot * w, i // cot * h), im)
        ra = ra.with_suffix(".jpg"); s.save(ra, quality=90)
    else: ra_video(png, ra, a.fps)
    print("RA:", ra); return ra
