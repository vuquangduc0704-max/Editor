"""Lớp đồ hoạ 2D trong suốt dùng chung cho motion-graphics, motion-text, vfx-auto và nhãn của skill 3d-*.
Mỗi skill có hàm `ve(spec, t) -> RGBA float32 NHÂN SẴN alpha (H, W, 4)`; `chinh(mo_ta, ve)` lo dòng lệnh, render song song, xuất
.mov ProRes 4444 trong suốt (cho CapCut), .mp4 ghép lên nền, hoặc ảnh soát --xem."""
import argparse, json, math, os, re, subprocess, sys, unicodedata
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
SKILLS = Path(__file__).resolve().parent.parent; FONTS = SKILLS / "typo-lower-third" / "fonts"
DO, TRANG, DEN = "#E11C28", "#FFFFFF", "#101114"

# ---- toán chuyển động ----
def kep(x, a=0., b=1.): return a if x < a else b if x > b else x
def ra5(x): return 1 - (1 - kep(x))**5                       # vào: nhanh rồi êm (quint)
def ra3(x): return 1 - (1 - kep(x))**3
def vao3(x): return kep(x)**3                                # ra
def em(x): x = kep(x); return x * x * (3 - 2 * x)
def lo_xo(x, nay=.12):                                       # vượt nhẹ ~nay rồi về 1
    x = kep(x); return 1 - math.exp(-6 * x) * math.cos(2 * math.pi * x * 1.15) * (1 - x) if x < 1 else 1.
def mau(c):
    if isinstance(c, str): c = c.lstrip("#"); return np.array([int(c[i:i+2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.array(c, np.float32)

# ---- chữ ----
def nfc(s): return unicodedata.normalize("NFC", str(s))
@lru_cache(64)
def phong(co, ten="BeVietnamPro-Black.ttf"): return ImageFont.truetype(str(ten if Path(ten).is_absolute() else FONTS / ten), int(co))
def cao_hoa(co, ten="BeVietnamPro-Black.ttf"): b = phong(co, ten).getbbox("H"); return b[3] - b[1]
@lru_cache(512)
def mask_chu(s, co, ten="BeVietnamPro-Black.ttf", le=6):
    """→ (mask float HxW, ox, oy): đặt pixel (ox, oy) của mask vào (x, chân chữ) là đúng vị trí. Đủ chỗ cho dấu tiếng Việt."""
    f = phong(co, ten); s = nfc(s); b = f.getbbox(s, anchor="ls"); w, h = b[2] - b[0] + 2 * le, b[3] - b[1] + 2 * le
    im = Image.new("L", (max(1, w), max(1, h))); ImageDraw.Draw(im).text((le - b[0], le - b[1]), s, 255, f, anchor="ls")
    return np.asarray(im, np.float32) / 255, le - b[0], le - b[1]
def rong_chu(s, co, ten="BeVietnamPro-Black.ttf"): return phong(co, ten).getlength(nfc(s))
def co_vua(s, co, rong, ten="BeVietnamPro-Black.ttf"):       # tự co cỡ chữ cho vừa bề ngang
    w = rong_chu(s, co, ten); return co if w <= rong else max(12, int(co * rong / w))

# ---- khung vẽ (premultiplied) ----
def khung(W, H): return np.zeros((H, W, 4), np.float32)
def chong(k, lop, x, y, a=1.):
    """Đè `lop` RGBA nhân sẵn lên k tại (x, y) góc trên trái — toạ độ lẻ được (dịch dưới 1 px, chữ trôi không giật)."""
    xi, yi = math.floor(x), math.floor(y); fx, fy = x - xi, y - yi; h, w = lop.shape[:2]
    if fx > .01 or fy > .01: lop = cv2.warpAffine(lop, np.float32([[1, 0, fx], [0, 1, fy]]), (w + 1, h + 1)); h, w = h + 1, w + 1
    x0, y0, x1, y1 = max(0, xi), max(0, yi), min(k.shape[1], xi + w), min(k.shape[0], yi + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return k
    s = lop[y0-yi:y1-yi, x0-xi:x1-xi] * a; d = k[y0:y1, x0:x1]; d *= 1 - s[..., 3:]; d += s; return k
def to(m, c):                                                # mask + màu → lớp nhân sẵn
    o = np.empty((*m.shape, 4), np.float32); o[..., :3] = m[..., None] * mau(c); o[..., 3] = m; return o
def cong(k, sang, a=1.):
    """Cộng ánh sáng (RGB) lên k; alpha = độ sáng → đặt trên hình nào cũng ra vầng sáng, không viền đen."""
    s = sang * a; k[..., :3] += s; np.maximum(k[..., 3], np.minimum(1, s.max(2) + k[..., 3] * (1 - np.minimum(1, s.max(2)))), out=k[..., 3]); return k
def chu(k, s, x, y, co, c=TRANG, ten="BeVietnamPro-Black.ttf", neo="l", a=1.):
    m, ox, oy = mask_chu(s, co, ten); w = rong_chu(s, co, ten); x -= {"l": 0, "m": w / 2, "r": w}[neo]; return chong(k, to(m, c), x - ox, y - oy, a)
def bong(k, r=14, a=.55, dy=5):
    """Đổ bóng mềm 2 lớp SAU khi đã xếp xong mọi thứ (bóng tan hết trong khung, không bị lẹm)."""
    A = k[..., 3]; b = np.maximum(cv2.GaussianBlur(A, (0, 0), r) * a, cv2.GaussianBlur(A, (0, 0), r * .3) * a * .8); b = cv2.warpAffine(b, np.float32([[1, 0, 0], [0, 1, dy]]), A.shape[::-1])
    o = k.copy(); o[..., 3] = A + b * (1 - A); return o
def nhoe(sang, rs=(3, 12, 40), ws=(1, .6, .35)):             # vầng sáng nhiều cỡ, làm ở 1/4 cho nhanh
    o = sang.copy(); h, w = sang.shape[:2]; n = cv2.resize(sang, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    for r, q in zip(rs, ws): o += cv2.resize(cv2.GaussianBlur(n, (0, 0), max(.6, r / 4)), (w, h)) * q
    return o
def hinh_tron_goc(w, h, r):
    s = 4; im = Image.new("L", (int(w * s), int(h * s))); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * s - 1, h * s - 1), r * s, 255)
    return np.asarray(im.resize((int(w), int(h)), Image.LANCZOS), np.float32) / 255
@lru_cache(32)
def anh(path, w=0, h=0):
    im = Image.open(path).convert("RGBA")
    if w or h: q = min((w or 1e9) / im.width, (h or 1e9) / im.height); im = im.resize((max(1, round(im.width * q)), max(1, round(im.height * q))), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255; a = a.copy(); a[..., :3] *= a[..., 3:]; return a
def bat_tat(t, t0, t1, vao=.45, ra=.35):                     # (tiến độ vào 0..1, tiến độ ra 0..1)
    return kep((t - t0) / vao), kep((t - (t1 - ra)) / ra)

# ---- xuất ----
_V = {}
def _nap(file, spec): 
    cv2.setNumThreads(1); sys.path.insert(0, str(Path(file).parent)); import importlib.util as u
    s = u.spec_from_file_location("m2d", file); m = u.module_from_spec(s); s.loader.exec_module(m); _V.update(ve=m.ve, spec=spec)
def _mot(i):
    sp = _V["spec"]; k = _V["ve"](sp, i / sp["fps"]); a = np.clip(k[..., 3:], 0, 1); rgb = np.where(a > 1e-4, k[..., :3] / np.maximum(a, 1e-4), 0)
    return (np.clip(np.concatenate([rgb, a], 2), 0, 1) * 65535 + .5).astype("<u2").tobytes()
def so_luong(): return max(1, min(10, int((os.cpu_count() or 4) * .8 / 2)))
def soat_chu(spec):                                          # luật của anh: "3M" phải là logo thật
    for s in re.findall(r'"([^"]*)"', json.dumps(spec, ensure_ascii=False)):
        if re.search(r"\b3M\b", s) and not re.search(r"[/\\]|\.(png|jpg|mov|mp4)", s): print("LƯU Ý: chữ '3M' phải thay bằng logo 3M thật →", s)
def xuat(file, spec, ra, nen=None):
    W, H, fps = spec["W"], spec["H"], spec["fps"]; n = round(spec["dai"] * fps); ra = Path(ra); ra.parent.mkdir(parents=True, exist_ok=True); soat_chu(spec)
    vao = ["-f", "rawvideo", "-pix_fmt", "rgba64le", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if ra.suffix.lower() == ".mov": lenh = [*vao, "-c:v", "prores_ks", "-profile:v", "4444", "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"]
    else:
        nen = nen or "#0D0E11"; ng = ["-f", "lavfi", "-i", f"color=0x{nen[1:]}:s={W}x{H}:r={fps}"] if nen.startswith("#") else ["-stream_loop", "-1", "-i", nen]
        lenh = [*ng, *vao, "-filter_complex", f"[0:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[n];[n][1:v]overlay=format=auto,format=gbrp,scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709,format=yuv420p[v]",
                "-map", "[v]", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-movflags", "+faststart", "-frames:v", str(n)]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *lenh, str(ra)], stdin=subprocess.PIPE)
    with get_context("spawn").Pool(so_luong(), _nap, (str(file), spec)) as pool:
        for b in pool.imap(_mot, range(n), 2): p.stdin.write(b)
    p.stdin.close()
    if p.wait(): raise SystemExit("ffmpeg lỗi khi xuất " + str(ra))
    print(f"RA: {ra} ({n} khung, {W}x{H}, {fps} fps)"); return ra
def len_nen(k, nen="#26292F"):
    b = np.empty((*k.shape[:2], 3), np.float32); b[:] = mau(nen); a = np.clip(k[..., 3:], 0, 1); return (np.clip(b * (1 - a) + k[..., :3], 0, 1) * 255 + .5).astype(np.uint8)
def xem(ve, spec, ts, ra, nen="#26292F"):
    W, H = spec["W"], spec["H"]; soat_chu(spec); w = 800 if W >= H else 405; h = round(w * H / W); c = min(3 if W >= H else 5, len(ts)); s = Image.new("RGB", (w * c, h * -(-len(ts) // c)))
    for i, t in enumerate(ts): s.paste(Image.fromarray(len_nen(ve(spec, t), nen)).resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
    ra = Path(ra).with_suffix(".jpg"); ra.parent.mkdir(parents=True, exist_ok=True); s.save(ra, quality=92); print("ẢNH SOÁT:", ra)
def chinh(file, mo_ta, ve):
    a = argparse.ArgumentParser(description=mo_ta, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("spec", help="file .json")
    a.add_argument("--ra", required=True, help=".mov = lớp trong suốt cho CapCut · .mp4 = ghép lên nền"); a.add_argument("--nen", help="#mã màu hoặc video nền (chỉ .mp4)")
    a.add_argument("--khung", help="ghi đè khung, vd. 1080x1920"); a.add_argument("--xem", help="giây cần soát, vd. 0.3,1,2.5 → ảnh ghép"); a = a.parse_args()
    s = json.loads(Path(a.spec).read_text(encoding="utf-8-sig")); s.setdefault("fps", 30); s.setdefault("dai", 4)
    s["W"], s["H"] = map(int, (a.khung or s.get("khung", "1920x1080")).split("x"))
    if a.xem: xem(ve, s, [float(x) for x in a.xem.split(",")], a.ra, a.nen if (a.nen or "").startswith("#") else "#26292F")
    else: xuat(file, s, a.ra, a.nen)
