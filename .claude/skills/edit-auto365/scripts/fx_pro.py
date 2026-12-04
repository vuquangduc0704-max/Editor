#!/usr/bin/env python3
"""fx_pro — kỹ thuật "phần mềm chuyên nghiệp" chuyển thành hàm cho xưởng (28/11/2026).

Học từ After Effects / Premiere / DaVinci Resolve / Blender, chỉ giữ cái làm hình THẬT và SANG hơn, hợp gu Auto365
(không glow kiểu game, không flare, không mũi tên — xem references/ky-thuat-pro.md):

  CHUYỂN ĐỘNG (AE Graph Editor)   ease(), bezier(), kf(), stagger(), spring()
  NHOÈ CHUYỂN ĐỘNG (AE/Blender)   motion_blur(frame_fn, t, fps) — trung bình khung phụ, màn trập 180°
  GHÉP LỚP (AE/Nuke)              light_wrap(), match_color(), grain(), match_grain(), soft_shadow(), comp()
  ỐNG KÍNH (Blender/Resolve)      rack_focus(), vignette(), halation()
  MÀU (Resolve node / scopes)     grade() → chuỗi filter ffmpeg cắm thẳng vào GRADE / VReader(grade=…);
                                  shot_match() khớp màu 2 máy quay; lut() nạp .cube; scopes() ảnh waveform/vectorscope để soát
Mọi hàm ảnh nhận/trả numpy float32 RGB 0..1 (hoặc uint8 — tự đổi) kích thước H×W×3; alpha H×W 0..1.
Chạy `python fx_pro.py --selftest [out.png]` để thử toàn bộ và xem ảnh mẫu.
"""
import math, os, subprocess, sys
import numpy as np

try:
    import cv2
except ImportError:                                            # cv2 có trong venv xưởng (opencv-python-headless)
    cv2 = None

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------- chuyển động
def _f(a): return a.astype(np.float32) / 255.0 if a.dtype == np.uint8 else a.astype(np.float32, copy=False)
def to_u8(a): return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
def clamp01(x): return 0.0 if x <= 0 else 1.0 if x >= 1 else x

def bezier(x1, y1, x2, y2):
    """Đường cong timing kiểu CSS/AE (P0=(0,0), P3=(1,1)). Trả hàm u∈[0,1] → giá trị. Giải x→t bằng Newton + chia đôi."""
    def bx(t): return 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3
    def by(t): return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3
    def dx(t): return 3 * (1 - t) ** 2 * x1 + 6 * (1 - t) * t * (x2 - x1) + 3 * t * t * (1 - x2)
    def f(u):
        u = clamp01(u); t = u
        for _ in range(8):
            d = dx(t)
            if abs(d) < 1e-6: break
            t2 = t - (bx(t) - u) / d
            if not 0 <= t2 <= 1: break
            t = t2
        else:
            return by(t)
        lo, hi = 0.0, 1.0
        for _ in range(30):
            t = (lo + hi) / 2
            if bx(t) < u: lo = t
            else: hi = t
        return by(t)
    return f

# Bộ ease chuẩn. "easy" = Easy Ease của AE (ảnh hưởng 33 %); "smooth" = Easy Ease 75 % (chuyển động sang, kiểu motion graphics hiện đại);
# "out" = vào nhanh dừng êm (chữ/thẻ xuất hiện); "in" = khởi chậm ra nhanh (thoát khung); "back" = vượt nhẹ 1 nhịp rồi về (dùng ÍT).
EASES = {
    "linear": lambda u: clamp01(u),
    "easy": bezier(0.33, 0, 0.67, 1),
    "smooth": bezier(0.75, 0, 0.25, 1),
    "out": bezier(0.16, 1, 0.3, 1),            # ease-out expo
    "in": bezier(0.7, 0, 0.84, 0),
    "back": bezier(0.34, 1.36, 0.64, 1),       # vượt ~8 %
}
def ease(u, kind="easy"): return EASES[kind](u) if isinstance(kind, str) else kind(u)

def kf(t, keys, kind="easy"):
    """Nội suy keyframe: keys = [(giây, giá trị[, ease đoạn tới])]; giá trị là số hoặc tuple. Trước/sau → giữ đầu/cuối (AE hold)."""
    if t <= keys[0][0]: return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / max(1e-9, b[0] - a[0]), a[2] if len(a) > 2 else kind)
            va, vb = a[1], b[1]
            if isinstance(va, (tuple, list)): return tuple(x + (y - x) * u for x, y in zip(va, vb))
            return va + (vb - va) * u
    return keys[-1][1]

def stagger(t, i, start, each=0.06, dur=0.5, kind="out"):
    """Tiến độ 0..1 của phần tử thứ i khi các phần tử lần lượt vào cách nhau `each` giây (AE text animator / offset layer)."""
    return ease((t - start - i * each) / dur, kind)

def spring(t, freq=2.2, damp=6.0):
    """Lò xo tắt dần (expression 'inertial bounce' của AE): 0 → 1, vượt rồi lắng. Chỉ dùng cho chi tiết nhỏ (chip, icon)."""
    if t <= 0: return 0.0
    return 1 - math.exp(-damp * t) * math.cos(2 * math.pi * freq * t)


def motion_blur(frame_fn, t, fps, samples=6, shutter=180):
    """Nhoè chuyển động thật: trung bình `samples` khung phụ trong thời gian màn trập (180° = nửa khung, chuẩn điện ảnh).
    frame_fn(t) → ảnh. Dùng cho lớp chuyển động nhanh (thẻ bay, chữ trượt, zoom mạnh); lớp đứng yên không cần."""
    span = shutter / 360 / fps
    acc = None
    for k in range(samples):
        im = _f(np.asarray(frame_fn(t - span / 2 + span * (k + 0.5) / samples)))
        acc = im.copy() if acc is None else acc + im
    return acc / samples


# ---------------------------------------------------------------- ghép lớp
def _blur(a, sigma):
    if sigma <= 0: return a
    if cv2 is not None: return cv2.GaussianBlur(a, (0, 0), sigma)
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a, (sigma, sigma, 0) if a.ndim == 3 else sigma)

def comp(bg, fg, alpha):
    """Ghép fg lên bg theo alpha (straight). Trả float."""
    bg, fg = _f(bg), _f(fg); a = alpha[..., None] if alpha.ndim == 2 else alpha
    return fg * a + bg * (1 - a)

def light_wrap(bg, fg, alpha, width=8, amount=0.2):
    """Light wrap (AE/Nuke): ánh sáng nền tràn nhẹ vào mép lớp ghép → hết cảm giác 'dán đè'. Trả fg đã wrap (ghép bằng comp).
    CHỈ cho vật ghép VÀO cảnh (sản phẩm tách nền, render 3D). Thẻ/khung đồ hoạ (card, panel) KHÔNG dùng: mép bị quầng xám (thử 28/11/2026)."""
    bg, fg = _f(bg), _f(fg)
    edge = np.clip(_blur(1 - alpha.astype(np.float32), width), 0, 1) * alpha            # vùng mép bên trong lớp
    light = _blur(bg, width)
    return fg + (1 - (1 - light) * (1 - fg) - fg) * (edge * amount)[..., None]           # screen theo mép

def match_color(fg, ref, alpha=None, amount=0.5, luma=False):
    """Khớp màu lớp ghép theo nền (Lab). Mặc định CHỈ khớp sắc độ (a, b — ám màu/nhiệt độ màu), giữ nguyên độ sáng của lớp ghép:
    ảnh đêm ghép lên cảnh ngày vẫn phải tối (thử 28/11/2026: khớp cả sáng → ảnh đêm bạc trắng, lộ nhiễu).
    luma=True: khớp thêm sáng/tương phản (kẹp tỉ lệ 0,8–1,25) — chỉ khi lớp ghép cùng điều kiện sáng với nền (ảnh hộp chụp riêng, sản phẩm)."""
    if cv2 is None: return _f(fg)
    f8, r8 = to_u8(_f(fg)), to_u8(_f(ref))
    fl, rl = cv2.cvtColor(f8, cv2.COLOR_RGB2LAB).astype(np.float32), cv2.cvtColor(r8, cv2.COLOR_RGB2LAB).astype(np.float32)
    m = (alpha > 0.5) if alpha is not None else np.ones(fl.shape[:2], bool)
    fm, fs = fl[m].mean(0), fl[m].std(0) + 1e-3; rm, rs = rl.reshape(-1, 3).mean(0), rl.reshape(-1, 3).std(0) + 1e-3
    out = fl.copy()
    out[..., 1:] += (rm[1:] - fm[1:]) * amount                                         # dịch ám màu về phía nền
    if luma:
        k = np.clip(rs[0] / fs[0], 0.8, 1.25)
        out[..., 0] = (fl[..., 0] - fm[0]) * (1 + (k - 1) * amount) + fm[0] + (rm[0] - fm[0]) * amount * 0.5
    res = _f(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB))
    if alpha is not None: res = np.where(m[..., None], res, _f(fg))
    return res

def grain(img, amount=0.035, size=1.2, seed=None, luma_weighted=True):
    """Hạt phim/nhiễu cảm biến (Resolve Film Grain): mạnh ở trung tông, nhẹ ở vùng tối và sáng gắt. Phủ đều MỌI lớp đồ hoạ để
    đồ hoạ sạch quá không lệch với cảnh quay. seed cố định theo khung để render song song ra giống hệt."""
    im = _f(img); rng = np.random.default_rng(seed)
    n = rng.standard_normal(im.shape[:2]).astype(np.float32)
    if size > 1: n = _blur(n, size - 1) * size
    if luma_weighted:
        y = im @ np.float32([0.299, 0.587, 0.114]); n = n * (4 * y * (1 - y))
    return np.clip(im + amount * n[..., None], 0, 1)

def noise_level(img, block=16):
    """Đo độ nhiễu cảm biến (σ, thang 0..1) trên VÙNG PHẲNG: chia ô, lấy phân vị 20 % độ lệch cao tần của các ô
    (hoa văn tường gạch, cửa cuốn, lá cây không bị tính là nhiễu)."""
    y = _f(img) @ np.float32([0.299, 0.587, 0.114]); r = y - _blur(y, 1.5)
    h, w = (r.shape[0] // block) * block, (r.shape[1] // block) * block
    b = np.abs(r[:h, :w]).reshape(h // block, block, w // block, block).transpose(0, 2, 1, 3).reshape(-1, block * block)
    yb = y[:h, :w].reshape(h // block, block, w // block, block).mean((1, 3)).ravel()
    ok = (yb > 0.08) & (yb < 0.92)                                                       # bỏ ô cháy/đen (nhiễu bị kẹp)
    sig = np.median(b[ok] if ok.any() else b, 1) * 1.4826
    return float(np.percentile(sig, 20)) * 1.35                                          # bù phần nhiễu bị _blur(1.5) nuốt

def match_grain(gfx, plate, seed=None, cap=0.025):
    """Phủ hạt lên đồ hoạ đúng bằng mức nhiễu của cảnh quay `plate` (trần `cap`: cảnh toàn hoa văn vẫn có thể bị đo dư)."""
    target, base = min(noise_level(plate), cap), noise_level(gfx)
    if target <= base + 1e-4: return _f(gfx)
    amt = target - base                                         # đo thử 1 lần rồi hiệu chỉnh (hạt có trọng số theo độ sáng nên không tuyến tính 1:1)
    got = noise_level(grain(gfx, amount=amt, seed=seed)) - base
    return grain(gfx, amount=amt * (target - base) / max(got, 1e-4), seed=seed)

def soft_shadow(alpha, offset=(0, 18), blur=22, opacity=0.35):
    """Bóng đổ mềm (AE Drop Shadow chỉnh đúng): đậm sát vật, loãng xa → trả alpha bóng để comp màu đen lên nền."""
    a = alpha.astype(np.float32)
    M = np.float32([[1, 0, offset[0]], [0, 1, offset[1]]])
    if cv2 is not None: a = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]))
    return np.clip(_blur(a, blur) * opacity, 0, 1)


# ---------------------------------------------------------------- ống kính
def rack_focus(img, focus_mask, blur_bg=6.0, blur_fg=0.0):
    """Độ sâu trường ảnh giả (Blender DOF / Resolve lens blur): vùng mask=1 nét, còn lại mờ blur_bg (px). Đổi blur_bg theo thời gian
    = kéo nét (rack focus) — chuyển sự chú ý từ MC sang sản phẩm mà không cắt cảnh."""
    im = _f(img); m = np.clip(_blur(focus_mask.astype(np.float32), 8), 0, 1)[..., None]
    sharp = _blur(im, blur_fg) if blur_fg > 0 else im
    return sharp * m + _blur(im, blur_bg) * (1 - m)

def vignette(img, amount=0.18, softness=0.65, center=(0.5, 0.5)):
    """Tối góc nhẹ dẫn mắt vào giữa (Resolve power window ngược). amount ≤ 0.25 để không lộ."""
    im = _f(img); h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx / w - center[0]) * (w / h)) ** 2 + (yy / h - center[1]) ** 2) / math.hypot(0.5 * w / h, 0.5)
    v = 1 - amount * np.clip((d - (1 - softness)) / softness, 0, 1) ** 2
    return im * v[..., None]

def halation(img, threshold=0.82, sigma=14, amount=0.12, tint=(1.0, 0.35, 0.2)):
    """Halation phim nhựa (Resolve 19+/Dehancer): quầng đỏ cam rất nhẹ quanh điểm sáng gắt (đèn pha, nắng loá kính).
    Đây KHÔNG phải glow kiểu game: chỉ chạm vùng > threshold, amount ≤ 0.15."""
    im = _f(img); y = im.max(2)
    hi = np.clip((y - threshold) / (1 - threshold), 0, 1)
    h = _blur(hi, sigma)[..., None] * np.float32(tint)
    return np.clip(im + h * amount, 0, 1)


# ---------------------------------------------------------------- màu (ffmpeg)
def grade(exposure=0.0, contrast=1.0, pivot=0.435, saturation=1.0, temp=0.0, tint=0.0,
          lift=(0, 0, 0), gamma=(0, 0, 0), gain=(0, 0, 0), lut_file=None, lut_mix=1.0, sharpen=0.0):
    """Dựng chuỗi filter ffmpeg theo thứ tự node của Resolve: (1) cân bằng — phơi sáng, nhiệt độ/tint; (2) primary — lift/gamma/gain,
    contrast quanh pivot; (3) look — LUT; (4) saturation sau cùng; (5) sharpen nhẹ. Cắm vào GRADE của build hoặc VReader(grade=…).
    exposure: stop (±); temp: + ấm / − lạnh (≈ ±0.1 là nhiều); lift/gamma/gain: (r,g,b) lệch nhỏ ±0.05."""
    f = []
    if exposure: f.append(f"exposure=exposure={exposure:.3f}")
    if temp or tint:
        t, g = temp, tint
        f.append(f"colorbalance=rm={t * 0.6:.3f}:bm={-t * 0.6:.3f}:gm={-g * 0.5:.3f}:rh={t * 0.4:.3f}:bh={-t * 0.4:.3f}")
    if any(lift) or any(gamma) or any(gain):
        f.append("colorbalance=" + ":".join(f"{c}{z}={v:.3f}" for z, vals in (("s", lift), ("m", gamma), ("h", gain))
                                             for c, v in zip("rgb", vals) if v))
    if contrast != 1.0:                                          # contrast quanh pivot (Resolve dùng 0.435 log)
        p, c = pivot, contrast                                   # đường cong S mềm: dốc c ở pivot, hai đầu giữ 0/1 (tăng) hoặc nâng/hạ (giảm)
        xs = [0.0, p / 2, p, (1 + p) / 2, 1.0]
        ys = [min(1.0, max(0.0, p + (x - p) * c)) for x in xs]
        if c > 1: ys[0], ys[-1] = 0.0, 1.0; ys[1] = max(ys[1], 0.02); ys[3] = min(ys[3], 0.98)
        f.append("curves=all='" + " ".join(f"{x:.3f}/{y:.3f}" for x, y in zip(xs, ys)) + "'")
    if lut_file:
        lf = str(lut_file).replace("\\", "/").replace(":", "\\:")
        f.append(f"split[a][b];[b]lut3d=file='{lf}'[l];[a][l]blend=all_mode=normal:all_opacity={lut_mix:.2f}"
                 if lut_mix < 1 else f"lut3d=file='{lf}'")
    if saturation != 1.0: f.append(f"eq=saturation={saturation:.3f}")
    if sharpen: f.append(f"unsharp=5:5:{sharpen:.2f}:5:5:0")
    return ",".join(f) or "null"

def _stats(img):
    im = _f(img).reshape(-1, 3)
    y = im @ np.float32([0.299, 0.587, 0.114]); m = (y > 0.04) & (y < 0.96)   # bỏ vùng cháy/đen
    return np.percentile(im[m], 10, 0), im[m].mean(0), np.percentile(im[m], 90, 0)

def shot_match(src_img, ref_img, strength=0.8, mode="luma", qs=(2, 10, 25, 50, 75, 90, 98)):
    """Shot match (Resolve): khớp tông 2 khung (2 máy quay, 2 thời điểm nắng, trong xưởng vs ngoài trời) bằng so khớp phân vị từng kênh
    → chuỗi `curves` ffmpeg áp lên GRADE của clip src. Chân đen nâng tối đa 0,03 (không mờ sữa), đầu trắng giữ 1/1, đường cong luôn tăng.
    mode="luma" (mặc định): chỉ khớp sáng/tương phản, một đường cong chung cho 3 kênh — AN TOÀN khi 2 khung khác nội dung.
    mode="rgb": khớp cả màu từng kênh — CHỈ dùng khi 2 khung cùng chủ thể/cùng cảnh (2 máy quay cùng lúc); khác nội dung sẽ ám màu
    (thử 28/11/2026: cảnh xe đỏ cận khớp theo cảnh mặt tiền → mặt người ám xanh)."""
    a = _f(src_img).reshape(-1, 3); b = _f(ref_img).reshape(-1, 3)
    if mode == "luma":
        w = np.float32([0.299, 0.587, 0.114]); a, b = (a @ w)[:, None], (b @ w)[:, None]
    pa, pb = np.percentile(a, qs, 0), np.percentile(b, qs, 0)                      # (len(qs), 3)
    out = []
    for c in range(a.shape[1]):
        xs, ys = [0.0], [0.0]
        for x, y in zip(pa[:, c], pb[:, c]):
            y = x + (y - x) * strength
            if x <= xs[-1] + 0.02 or x >= 0.995: continue
            y = min(max(y, ys[-1] + 0.005), 0.995)
            if x < 0.15: y = min(y, x + 0.03)                                        # không nâng đen
            xs.append(float(x)); ys.append(float(y))
        xs.append(1.0); ys.append(1.0)
        out.append(" ".join(f"{x:.3f}/{y:.3f}" for x, y in zip(xs, ys)))
    return "curves=all='%s'" % out[0] if len(out) == 1 else "curves=r='%s':g='%s':b='%s'" % tuple(out)

def apply_ffmpeg_filter(img, vf):
    """Áp chuỗi filter ffmpeg lên 1 ảnh numpy (để xem trước grade/shot_match trên khung tĩnh)."""
    im = to_u8(_f(img)); h, w = im.shape[:2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-",
                        "-vf", vf + ",format=rgb24", "-f", "rawvideo", "-"], input=im.tobytes(), capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode(errors="replace")[-400:])
    return _f(np.frombuffer(p.stdout, np.uint8).reshape(h, w, 3))

def lut(img, cube):
    """Nạp LUT .cube (Resolve/Premiere Lumetri) lên ảnh numpy — xem trước; khi dựng dùng grade(lut_file=…)."""
    return apply_ffmpeg_filter(img, grade(lut_file=cube))

def scopes(src, out_png, at=None, width=1280):
    """Ảnh soát màu kiểu Resolve: khung + waveform luma + vectorscope (+ đường tông da) — XEM ảnh này khi chỉnh màu:
    waveform không chạm 0/100 (cháy/chết đen), da người nằm trên đường skin line, xe trắng không ám màu (chấm giữa vectorscope)."""
    pre = (["-ss", str(at)] if at is not None else []) + ["-i", str(src), "-frames:v", "1"]
    vf = (f"scale={width}:-2,format=yuv444p,split=3[a][b][c];"
          "[b]waveform=mode=column:intensity=0.05:envelope=instant:graticule=green:flags=numbers+dots:scale=ire,scale={w}:360[wf];"
          "[c]vectorscope=mode=color3:graticule=color:flags=name,scale=360:360[vs];"
          "[wf][vs]hstack[sc];[a]format=yuv444p[a2];[a2][sc]vstack=shortest=1").replace("{w}", str(width - 360))
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *pre, "-filter_complex", vf, str(out_png)], capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode(errors="replace")[-400:])
    return out_png


# ---------------------------------------------------------------- tự kiểm
def _selftest(out):
    import time
    H, W = 540, 960
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bg = np.stack([0.55 + 0.35 * xx / W, 0.45 + 0.1 * yy / H, 0.35 + 0.2 * (1 - xx / W)], -1)       # nền ấm, có gradient
    bg = grain(bg, 0.04, seed=1)
    a = np.zeros((H, W), np.float32); cv2.rectangle(a, (330, 150), (630, 390), 1.0, -1)
    a = _blur(a, 1.2)
    fg = np.zeros((H, W, 3), np.float32); fg[:] = (0.2, 0.55, 0.95)                                  # thẻ xanh lạnh, sạch
    t0 = time.time()
    fg2 = match_color(fg, bg, a, 0.5); fg3 = light_wrap(bg, match_grain(fg2, bg, seed=2), a)
    sh = soft_shadow(a)
    plain = comp(bg, fg, a)
    pro = comp(comp(bg, np.zeros_like(bg), sh), fg3, a)
    pro = vignette(halation(pro), 0.2)
    def mv(t):
        m = np.zeros((H, W), np.float32); x = 100 + 700 * ease(t, "out")
        cv2.circle(m, (int(x), 270), 40, 1.0, -1); return comp(bg, np.ones_like(bg), m)
    mb = motion_blur(mv, 0.12, 30, samples=8)
    foc = np.zeros((H, W), np.float32); cv2.circle(foc, (480, 270), 180, 1.0, -1); rf = rack_focus(bg, foc, 7)
    gd = apply_ffmpeg_filter(bg, grade(exposure=0.2, contrast=1.15, saturation=0.9, temp=-0.05))
    sm = apply_ffmpeg_filter(gd, shot_match(gd, bg))
    err0, err1 = float(np.abs(gd.mean((0, 1)) - bg.mean((0, 1))).sum()), float(np.abs(sm.mean((0, 1)) - bg.mean((0, 1))).sum())
    assert abs(kf(1.0, [(0, 0), (2, 10)]) - 5) < 1e-6 and abs(ease(0.5, "easy") - 0.5) < 1e-3 and ease(1, "out") == 1
    assert err1 < err0, f"shot_match không kéo về ref ({err0:.3f} → {err1:.3f})"
    sheet = np.concatenate([np.concatenate([plain, pro, mb], 1), np.concatenate([rf, gd, sm], 1)], 0)
    import PIL.Image as I
    I.fromarray(to_u8(sheet)).save(out)
    print(f"selftest OK ({time.time() - t0:.2f} s) — shot_match lệch trung bình {err0:.3f} → {err1:.3f} → {out}")
    print("  hàng trên: ghép thường | ghép pro (khớp màu + hạt + light wrap + bóng mềm + halation + vignette) | motion blur")
    print("  hàng dưới: rack focus | grade() | shot_match() về khung gốc")

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        rest = [a for a in sys.argv[1:] if a != "--selftest"]
        _selftest(rest[0] if rest else os.path.join(os.getcwd(), "_fx_pro_selftest.png"))
    else:
        print(__doc__)
