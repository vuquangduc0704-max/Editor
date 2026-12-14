"""Lưới 2x3 mẫu lower third tone Auto365 — khung 21:9 2520x1080, 50 fps, 13 s.
Mỗi ô dựng ở khung ảo 1680x1080 (cỡ chữ như dùng thật trên video 1080p) rồi thu 1/2 vào ô 840x540.
Hàng trên: 01 Bold Stack · 02 Neon Script · 03 Elegant Script (bản sửa 14/12).
Hàng dưới: 04 Box Highlight · 05 Logo Divider · 06 Glass Card.
Tên thương hiệu dùng logo thật (LOGO_AUTO365.png, LOGO_3M_PROSHOP.png).
  python lt_grid.py preview [t ...]   |   python lt_grid.py [N tiến trình]
"""
import os
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")
import sys, math, subprocess, tempfile
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FD = HERE.parent / "fonts"          # gói: fonts/ nằm cạnh source/
SKF = FD
LOGOD = HERE.parent / "logos"
F_BLACK = str(SKF / "BeVietnamPro-Black.ttf")
F_BOLD = str(SKF / "BeVietnamPro-Bold.ttf")
F_PFI = str(SKF / "PlayfairDisplay-Italic.ttf")
F_LEX = str(FD / "LexendExa[wght].ttf")
F_DAN = str(FD / "DancingScript[wght].ttf")
F_ALL = str(FD / "Allura-Regular.ttf")
F_NSD = str(FD / "NotoSerifDisplay[wdth,wght].ttf")

W, H, CW, CH = 2520, 1080, 840, 540
VW, VH = 1680, 1080
FPS, DUR = 50, 13.0
SS = 2
T0, TOUT = 2.0, 9.4
RED, RED_D = (225, 28, 40), (150, 16, 24)
WHITE, INK, GREY, GREY_D = (255, 255, 255), (24, 24, 28), (242, 242, 244), (168, 168, 174)
LIGHT = os.environ.get("BG", "dark") == "light"
if LIGHT: WHITE = (22, 22, 26)                   # nền sáng: mọi chữ "trắng" chuyển sang đen
LM = 120

def eo(x):  x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 5
def ei(x):  x = min(max(x, 0.0), 1.0); return x ** 3
def sio(x): x = min(max(x, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * x)

def font(path, size, var=None):
    f = ImageFont.truetype(path, int(size * SS))
    if var: f.set_variation_by_axes(var)
    return f

# ---- bóng đổ + lớp tối mờ (scrim) ----
BG_MODE = os.environ.get("BG", "dark")           # dark | light
SP = 30                                          # đệm quanh lớp cho bóng mờ
SH_OFF, SH_OP = (3.0, 0.20) if LIGHT else (4.0, 0.62)   # nền sáng: bóng rất nhẹ cho chữ đen
SCRIM = 0.38 if LIGHT else 0.0                   # nền sáng: mảng sáng mềm sau chữ đen

def shadow_of(alpha):
    return np.clip(0.62 * cv2.GaussianBlur(alpha, (0, 0), 9) + 0.42 * cv2.GaussianBlur(alpha, (0, 0), 2.2), 0, 1)

class El:
    def __init__(self, arr, ox, oy, sh=None, pad=True):
        if pad:
            arr = cv2.copyMakeBorder(arr, SP, SP, SP, SP, cv2.BORDER_CONSTANT, value=0); ox += SP; oy += SP
            sh = shadow_of(np.ascontiguousarray(arr[..., 3]))
        self.a, self.ox, self.oy, self.sh = arr, ox, oy, sh
    @property
    def w(self): return self.a.shape[1]
    @property
    def h(self): return self.a.shape[0]

def mask_to_el(mask2x, color, ox2, oy2, xscale=1.0):
    m = mask2x.astype(np.float32)
    h2, w2 = m.shape
    m = cv2.resize(m, (max(1, round(w2 * xscale / SS)), max(1, round(h2 / SS))), interpolation=cv2.INTER_AREA) / 255.0
    return El(np.dstack([m * (c / 255.0) for c in color] + [m]).astype(np.float32), ox2 * xscale / SS, oy2 / SS)

def text_mask(text, f, stroke=0, outline=False, pad=10, track=0.0):
    sw = int(round(stroke * SS))
    adv = [f.getlength(c) + track * SS for c in text] if track else None
    tw = sum(adv) if track else f.getlength(text)
    l, t, r, b = f.getbbox(text, anchor="ls", stroke_width=sw)
    r = max(r, tw); P = pad * SS
    w, h = int(r - l + 2 * P), int(b - t + 2 * P); ox, oy = P - l, P - t
    def draw(swd):
        im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
        if track:
            x = ox
            for c, a in zip(text, adv):
                d.text((x, oy), c, font=f, fill=255, anchor="ls", stroke_width=swd, stroke_fill=255); x += a
        else:
            d.text((ox, oy), text, font=f, fill=255, anchor="ls", stroke_width=swd, stroke_fill=255)
        return np.asarray(im, np.int16)
    m = draw(sw)
    if outline: m = np.clip(m - draw(0), 0, 255)
    return m.astype(np.uint8), ox, oy

def text_el(text, path, size, color, var=None, stroke=0, outline=False, xscale=1.0, pad=10, track=0.0):
    f = font(path, size, var)
    m, ox, oy = text_mask(text, f, stroke, outline, pad, track)
    return mask_to_el(m, color, ox, oy, xscale), f

def tlen(text, f, xscale=1.0, track=0.0):
    return (f.getlength(text) / SS + track * len(text)) * xscale

def capof(f): return -f.getbbox("H", anchor="ls")[1] / SS

def bounds(text, f, xscale=1.0): return [f.getlength(text[:i]) * xscale / SS for i in range(len(text) + 1)]

def slice_el(e, x0, x1):
    a0 = int(max(0, math.floor(e.ox + x0))); a1 = int(min(e.w, math.ceil(e.ox + x1)))
    return El(e.a[:, a0:a1].copy(), e.ox - a0, e.oy, e.sh[:, a0:a1].copy(), pad=False)

def letters(word, e, f, xscale=1.0, lpad=40, rpad=60):
    b = bounds(word, f, xscale); out = []
    for i, ch in enumerate(word):
        if ch == " ": continue
        out.append(slice_el(e, -lpad if i == 0 else b[i], b[i + 1] + (rpad if i == len(word) - 1 else 0)))
    return out

def logo_el(path, height, crop_rows=None):
    """Logo RGBA thật -> lớp premultiplied cao `height` px, neo góc trên-trái."""
    im = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255.0
    a = im[..., 3]
    ys, xs = np.where(a > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    if crop_rows: y0, y1 = crop_rows
    im = im[y0:y1, x0:x1].copy()
    if LIGHT:
        rgb = im[..., :3]; mx, mn = rgb.max(-1), rgb.min(-1)
        neutral = (mx - mn) < 0.18
        keep = np.clip((mx - 0.35) / 0.35, 0, 1)
        im[..., 3] = np.where(neutral, im[..., 3] * keep, im[..., 3])
        im[..., :3] = np.where(neutral[..., None], np.array(WHITE, np.float32) / 255, rgb)
    pm = np.dstack([im[..., :3] * im[..., 3:4], im[..., 3:4]])
    k = height / pm.shape[0]
    pm = cv2.resize(pm, (max(1, round(pm.shape[1] * k)), height), interpolation=cv2.INTER_AREA)
    pad = np.zeros((height + 4, pm.shape[1] + 4, 4), np.float32); pad[2:-2, 2:-2] = pm
    return El(pad, 2, 2)

def auto365_rows():
    """Chỉ lấy chữ AUTO365 (bỏ dòng khẩu hiệu bên dưới)."""
    a = np.asarray(Image.open(LOGOD / "LOGO_AUTO365.png").convert("RGBA"))[..., 3]
    rows = a.max(1) > 10; y0 = int(np.argmax(rows)); y = y0
    while y < len(rows) and rows[y]: y += 1
    return y0, y

L3M = LOGOD / "LOGO_3M_PROSHOP.png"
LA365 = LOGOD / "LOGO_AUTO365.png"
A365_ROWS = auto365_rows()

def put(buf, e, x, y, alpha=1.0, s=1.0, clip=None, wipe=None, shadow=True):
    if alpha <= 0.002: return
    if shadow and e.sh is not None:
        sh = e.sh if wipe is None else e.sh * wipe(e.sh.shape[1])[None, :]
        _put(buf, sh[..., None], e, x, y + SH_OFF, alpha * SH_OP, s, clip, dark=True)
    src = e.a
    if wipe is not None: src = src * wipe(src.shape[1])[None, :, None]
    _put(buf, src, e, x, y, alpha, s, clip)

def _put(buf, src, e, x, y, alpha, s, clip, dark=False):
    hh, ww = src.shape[:2]
    X0 = x - s * e.ox; Y0 = y - s * e.oy
    dx0, dy0 = int(math.floor(X0)) - 2, int(math.floor(Y0)) - 2
    dw, dh = int(ww * s) + 6, int(hh * s) + 6
    M = np.float32([[s, 0, X0 - dx0], [0, s, Y0 - dy0]])
    out = cv2.warpAffine(src, M, (dw, dh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if out.ndim == 2: out = out[..., None]
    bx0, by0, bx1, by1 = 0, 0, buf.shape[1], buf.shape[0]
    if clip is not None:
        bx0, by0 = max(bx0, int(round(clip[0]))), max(by0, int(round(clip[1])))
        bx1, by1 = min(bx1, int(round(clip[2]))), min(by1, int(round(clip[3])))
    x0, y0 = max(dx0, bx0), max(dy0, by0); x1, y1 = min(dx0 + dw, bx1), min(dy0 + dh, by1)
    if x1 <= x0 or y1 <= y0: return
    o = out[y0 - dy0:y1 - dy0, x0 - dx0:x1 - dx0] * alpha
    reg = buf[y0:y1, x0:x1]
    if dark: reg *= (1 - o)
    else: reg *= (1 - o[..., 3:4]); reg += o[..., :3]

def rect(buf, x0, y0, x1, y1, color, alpha=1.0, shadow=True):
    """Chữ nhật chống răng cưa cả 4 mép (cho thanh mọc ra chậm không giật)."""
    if alpha <= 0 or x1 - x0 <= 0.01 or y1 - y0 <= 0.01: return
    if shadow:
        P = SP; gx0, gy0 = int(math.floor(x0)) - P, int(math.floor(y0)) - P
        gx1, gy1 = int(math.ceil(x1)) + P, int(math.ceil(y1)) + P
        xs = np.arange(gx0, gx1, dtype=np.float32); ys = np.arange(gy0, gy1, dtype=np.float32)
        cx = np.clip(np.minimum(xs + 1, x1) - np.maximum(xs, x0), 0, 1)
        cy = np.clip(np.minimum(ys + 1, y1) - np.maximum(ys, y0), 0, 1)
        sh = shadow_of(cy[:, None] * cx[None, :]) * alpha * SH_OP
        oy = int(round(SH_OFF)); gy0 += oy; gy1 += oy
        a0, b0 = max(gy0, 0), max(gx0, 0); a1, b1 = min(gy1, buf.shape[0]), min(gx1, buf.shape[1])
        if a1 > a0 and b1 > b0:
            buf[a0:a1, b0:b1] *= (1 - sh[a0 - gy0:a1 - gy0, b0 - gx0:b1 - gx0])[..., None]
    ix0, ix1, iy0, iy1 = int(math.floor(x0)), int(math.ceil(x1)), int(math.floor(y0)), int(math.ceil(y1))
    xs = np.arange(ix0, ix1, dtype=np.float32); ys = np.arange(iy0, iy1, dtype=np.float32)
    cx = np.clip(np.minimum(xs + 1, x1) - np.maximum(xs, x0), 0, 1)
    cy = np.clip(np.minimum(ys + 1, y1) - np.maximum(ys, y0), 0, 1)
    a = (cy[:, None] * cx[None, :] * alpha)[..., None]
    reg = buf[iy0:iy1, ix0:ix1]; reg *= (1 - a); reg += a * (np.array(color, np.float32) / 255.0)

def rrect(buf, x0, y0, w, h, r, color, alpha=1.0, border=None):
    """Khung bo góc (SDF, mép mịn). border=(px, color, alpha)."""
    if alpha <= 0 or w <= 1: return
    ix0, iy0 = int(math.floor(x0)), int(math.floor(y0))
    ix1, iy1 = int(math.ceil(x0 + w)) + 1, int(math.ceil(y0 + h)) + 1
    xs = np.arange(ix0, ix1, dtype=np.float32) + 0.5; ys = np.arange(iy0, iy1, dtype=np.float32) + 0.5
    cx, cy, hx, hy = x0 + w / 2, y0 + h / 2, w / 2 - r, h / 2 - r
    qx = np.abs(xs[None, :] - cx) - max(hx, 0); qy = np.abs(ys[:, None] - cy) - hy
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - min(r, w / 2)
    a = np.clip(0.5 - d, 0, 1)
    reg = buf[iy0:iy1, ix0:ix1]
    aa = (a * alpha)[..., None]; reg *= (1 - aa); reg += aa * (np.array(color, np.float32) / 255.0)
    if border:
        bw, bc, ba = border
        ab = (np.clip(0.5 - np.abs(d + bw / 2) + bw / 2, 0, 1) * a * ba * alpha)[..., None]
        reg *= (1 - ab); reg += ab * (np.array(bc, np.float32) / 255.0)

def ramp(prog, feather):
    def f(w):
        x = np.arange(w, dtype=np.float32)
        return np.clip((prog * (w + feather) - x) / feather, 0, 1)
    return f

def caption(text, size=25, color=WHITE, track=4.0):
    return text_el(text, F_BOLD, size, color, track=track)[0]

def drift_of(u): return 9 * sio((u - 1.0) / 9.0)

# ======================= 01 BOLD STACK =======================
class S1:
    TW = 880
    L0, fL0 = text_el("TRẢI NGHIỆM PHIM CÁCH NHIỆT", F_BOLD, 30, WHITE, track=5)
    MAT, fM = text_el("MÁT", F_BLACK, 150, WHITE)
    cap1 = capof(fM); wMAT = tlen("MÁT", fM)
    GAP = 22
    _f = font(F_BLACK, 100)
    ss = 100 * (TW - wMAT - GAP) / tlen("& CHỐNG TIA UV", _f)
    SMALL, _ = text_el("& CHỐNG TIA UV", F_BLACK, ss, WHITE)
    CUNG, fC = text_el("CÙNG", F_BOLD, 30, WHITE, track=5)
    LOGO = logo_el(L3M, 62)
    Y1 = 868
    Y0 = Y1 - cap1 * 1.33 - 30
    LY = Y1 + 34
    CY = LY + 31 + capof(fC) / 2
    LX = tlen("CÙNG", fC, track=5) + 22

    @classmethod
    def draw(cls, buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.6: return
        X = LM + drift_of(u)
        def out(i): return ei((v - i * 0.08) / 1.0)
        e = eo(u / 1.4); o = out(3)
        put(buf, cls.L0, X - 50 * (1 - e) - 30 * o, cls.Y0, e * (1 - o) * 0.88, clip=(X - 1, 0, VW, VH))
        e = eo((u - 0.25) / 1.5); o = out(2)
        band = (0, cls.Y1 - cls.cap1 * 1.45, VW, cls.Y1 + 10)
        put(buf, cls.MAT, X, cls.Y1 + (1 - e + o) * cls.cap1 * 1.5, (e * (1 - o)) ** 0.6, clip=band)
        sx = X + cls.wMAT + cls.GAP
        e = eo((u - 0.8) / 1.4); o = out(1)
        put(buf, cls.SMALL, sx - 56 * (1 - e) - 30 * o, cls.Y1, e * (1 - o), clip=(sx - 1, 0, VW, VH))
        e = eo((u - 1.3) / 1.3); o = out(0)
        put(buf, cls.CUNG, X - 30 * (1 - e), cls.CY, e * (1 - o) * 0.88, clip=(X - 1, 0, VW, VH))
        e = eo((u - 1.5) / 1.8)
        put(buf, cls.LOGO, X + cls.LX - 30 * (1 - e) - 30 * o, cls.LY, e * (1 - o), wipe=ramp(sio((u - 1.5) / 1.6), 90))

# ======================= 02 NEON SCRIPT =======================
class S2:
    TW = 760
    WORD = "CẢ MÙA HÈ"
    _f = font(F_LEX, 100, [600])
    size = 100 * TW / tlen(WORD, _f)
    OUT, fO = text_el(WORD, F_LEX, size, WHITE, var=[600], stroke=0 if LIGHT else 2.0, outline=not LIGHT, pad=30)  # nền sáng: chữ đặc đen
    capO = capof(fO)
    LET = letters(WORD, OUT, fO)
    Y = 902
    _fs0 = font(F_DAN, 100, [600])
    _ssz = 100 * 620 / tlen("Mát lạnh", _fs0)
    _fs = font(F_DAN, _ssz, [600])
    _mt, _ox, _oy = text_mask("Mát lạnh", _fs, stroke=1.0, pad=80)
    _mc, _, _ = text_mask("Mát lạnh", _fs, stroke=0, pad=80)
    _mc = cv2.erode(_mc, np.ones((5, 5), np.uint8))
    ANG = 4.0
    _rot = lambda m, ang=ANG: np.asarray(Image.fromarray(m).rotate(ang, resample=Image.BICUBIC))
    _mt, _mc = _rot(_mt), _rot(_mc)
    _h2, _w2 = _mt.shape
    _cx, _cy = _w2 / 2, _h2 / 2
    TUBE = mask_to_el(_mt, (246, 52, 70), _cx, _cy)
    CORE = mask_to_el(_mc, (255, 200, 204), _cx, _cy)
    _m1 = _mt.astype(np.float32)
    G1 = mask_to_el(np.clip(cv2.GaussianBlur(_m1, (0, 0), 10) * 1.6, 0, 255), (240, 30, 48), _cx, _cy)
    G2 = mask_to_el(np.clip(cv2.GaussianBlur(_m1, (0, 0), 36) * 1.5, 0, 255), (215, 16, 34), _cx, _cy)
    # baseline script cách đỉnh dấu chữ viền ~40 px, bù độ xoay ở đầu trái -> không đè
    _sw = tlen("Mát lạnh", _fs)
    _base = Y - capO * 1.34 - 44 - (_sw / 2) * math.sin(math.radians(ANG))
    SX = LM + 6 + (_cx - _ox) / SS
    SY = _base + (_cy - _oy) / SS
    LOGO = logo_el(L3M, 30)
    CAPT = caption("PHIM CÁCH NHIỆT CRYSTALLINE", 24, track=4)
    YC = Y + 62

    @classmethod
    def draw(cls, buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.8: return
        dr = drift_of(u); X = LM + dr
        n = len(cls.LET)
        for j, el in enumerate(cls.LET):
            e = eo((u - j * 0.08) / 1.5); o = ei((v - 0.25 - j * 0.05) / 0.9)
            put(buf, el, X + (j - n / 2) * 11 * (1 - e), cls.Y + 30 * (1 - e) - 18 * o, e * (1 - o) * 0.95)
        p = sio((u - 0.9) / 2.2)
        if p > 0:
            o = ei(v / 1.0)
            heat = sio((u - 1.6) / 1.8)
            breath = 1 + 0.05 * math.sin(2 * math.pi * 0.35 * (t - 5.0)) * sio((u - 3.0) / 1.0)
            wp = ramp(p, 140); sx, sy = cls.SX + dr, cls.SY
            put(buf, cls.G2, sx, sy, shadow=False, alpha=(0.35 + 0.65 * heat) * breath * (1 - o), wipe=wp)
            put(buf, cls.G1, sx, sy, shadow=False, alpha=(0.45 + 0.55 * heat) * breath * (1 - o), wipe=wp)
            put(buf, cls.TUBE, sx, sy, 1 - o, wipe=wp)
            put(buf, cls.CORE, sx, sy, shadow=False, alpha=(0.3 + 0.55 * heat) * (1 - o), wipe=wp)
        e = eo((u - 1.7) / 1.2); o = ei((v - 0.2) / 0.9)
        rect(buf, X, cls.YC - 17, X + 40 * e, cls.YC - 12, RED, 1 - o)
        e = eo((u - 1.9) / 1.5)
        lx = X + 62
        put(buf, cls.LOGO, lx - 36 * (1 - e), cls.YC - 30, e * (1 - o), clip=(lx - 2, 0, VW, VH))
        tx = lx + cls.LOGO.w - 2 * SP + 20
        rect(buf, tx, cls.YC - 27, tx + 2, cls.YC + 1, WHITE, 0.5 * e * (1 - o))
        e = eo((u - 2.1) / 1.5)
        put(buf, cls.CAPT, tx + 20 - 36 * (1 - e), cls.YC, e * (1 - o) * 0.86, clip=(tx + 18, 0, VW, VH))

# ======================= 03 ELEGANT SCRIPT =======================
class S3:
    SCR, fS = text_el("Hoàn hảo", F_ALL, 230, WHITE, pad=60)
    wS = tlen("Hoàn hảo", fS)
    YS = 818
    WORD = "TỪNG CHI TIẾT"; XSC = 0.78
    _f = font(F_NSD, 100, [600, 100])
    size = 100 * wS * 0.58 / tlen(WORD, _f, XSC)
    TXT, fT = text_el(WORD, F_NSD, size, WHITE, var=[600, 100], xscale=XSC)
    wT = tlen(WORD, fT, XSC)
    XT = LM + wS - wT
    LET = letters(WORD, TXT, fT, XSC, 20, 30)
    YT = 936
    CAPT = caption("CHĂM SÓC XE", 24, track=4)
    LOGO = logo_el(LA365, 24, A365_ROWS)
    YC = YT + 60

    @classmethod
    def draw(cls, buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.8: return
        dr = drift_of(u); X = LM + dr
        p = sio(u / 2.6); o = ei((v - 0.3) / 1.1)
        put(buf, cls.SCR, X, cls.YS - 10 * o, 1 - o, wipe=ramp(p, 160))
        xt = cls.XT + dr
        for j, el in enumerate(cls.LET):
            e = eo((u - 1.05 - j * 0.05) / 1.6); oo = ei((v - j * 0.035) / 0.9)
            put(buf, el, xt + j * 5 * (1 - e), cls.YT + 16 * (1 - e) - 14 * oo, e * (1 - oo))
        e = eo((u - 1.9) / 1.6); oo = ei((v - 0.15) / 0.9)
        rect(buf, xt, cls.YT + 22, xt + cls.wT * e, cls.YT + 25, RED, 1 - oo)
        e = eo((u - 2.2) / 1.4)
        put(buf, cls.CAPT, xt - 36 * (1 - e), cls.YC, e * (1 - oo) * 0.86, clip=(xt - 2, 0, VW, VH))
        lx = xt + cls.CAPT.w - 2 * cls.CAPT.ox + 26
        rect(buf, lx - 14, cls.YC - 12, lx - 9, cls.YC - 7, RED, e * (1 - oo))
        put(buf, cls.LOGO, lx + 4 - 30 * (1 - e), cls.YC - 21, e * (1 - oo), clip=(lx, 0, VW, VH))

# ======================= 04 RED KEYWORD (không khung) =======================
class S4:
    LOGO = logo_el(LA365, 38, A365_ROWS)
    TA, fA = text_el("Ô TÔ", F_BLACK, 92, WHITE)
    TB, _ = text_el("MÁT HƠN", F_BLACK, 92, RED)
    DXB = tlen("Ô TÔ ", fA)
    cap = capof(fA)
    T2 = caption("CẢN TIA UV   ·   BẢO VỆ NỘI THẤT", 27, track=4)
    WL = tlen("Ô TÔ MÁT HƠN", fA)
    Y = 886
    LYT = Y - cap - 40 - 46 - 30

    @classmethod
    def draw(cls, buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.6: return
        X = LM + drift_of(u)
        def out(i): return ei((v - i * 0.09) / 1.0)
        e = eo(u / 1.5); o = out(3)
        put(buf, cls.LOGO, X - 40 * (1 - e) - 30 * o, cls.LYT, e * (1 - o), clip=(X - 1, 0, VW, VH))
        band = (0, cls.Y - cls.cap * 1.5, VW, cls.Y + 12)
        for el, dx, d0, i in ((cls.TA, 0, 0.3, 2), (cls.TB, cls.DXB, 0.55, 1)):
            e = eo((u - d0) / 1.6); o = out(i)
            put(buf, el, X + dx, cls.Y + (1 - e + o) * cls.cap * 1.4, (e * (1 - o)) ** 0.6, clip=band)
        e = eo((u - 1.1) / 1.6); o = out(0)
        rect(buf, X, cls.Y + 26, X + cls.WL * e * (1 - o), cls.Y + 29, RED, 1)
        e = eo((u - 1.35) / 1.5)
        put(buf, cls.T2, X - 50 * (1 - e) - 30 * o, cls.Y + 74, e * (1 - o) * 0.86, clip=(X - 1, 0, VW, VH))

# ======================= 05 LOGO DIVIDER (địa chỉ) =======================
class S5:
    LOGO = logo_el(LA365, 104)
    T1, f1 = text_el("TRỤ SỞ CHÍNH", F_BLACK, 48, WHITE, track=2)
    T2, f2 = text_el("4/4/1/7 Đường số 3, P. Hiệp Bình, TP.HCM", F_BOLD, 27, WHITE)
    YC = 850
    DX = LOGO.w - 2 * SP + 40

    @classmethod
    def draw(cls, buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.6: return
        X = LM + drift_of(u)
        o = ei((v - 0.2) / 1.1)
        e = sio(u / 2.0)
        put(buf, cls.LOGO, X - 20 * o, cls.YC - (cls.LOGO.h - 2 * SP - 4) / 2, (1 - o) * min(1, e * 1.5), wipe=ramp(e, 120))
        dx = X + cls.DX
        e = eo((u - 0.7) / 1.4); oo = ei((v - 0.1) / 0.9)
        hh = 120 * e * (1 - oo)
        rect(buf, dx, cls.YC - hh / 2, dx + 5, cls.YC + hh / 2, RED, 1)
        tx = dx + 34
        e = eo((u - 1.0) / 1.5)
        put(buf, cls.T1, tx - 60 * (1 - e) - 40 * oo, cls.YC - 10, e * (1 - oo), clip=(dx + 6, 0, VW, VH))
        e = eo((u - 1.3) / 1.5); oo = ei(v / 0.9)
        put(buf, cls.T2, tx - 60 * (1 - e) - 40 * oo, cls.YC + 38, e * (1 - oo) * 0.85, clip=(dx + 6, 0, VW, VH))

# ======================= 06 OPEN EDITORIAL (không khung) =======================
class S6:
    LOGO = logo_el(L3M, 40)
    TITLE, fT = text_el("Phim cách nhiệt Crystalline", F_PFI, 78, WHITE)
    capT = capof(fT)
    FEATS = [caption(x, 24, track=4) for x in ("CHỐNG NÓNG", "CẢN TIA UV", "KHÔNG NHIỄU SÓNG")]
    Y = 892
    LYT = Y - capT - 40 - 44

    @classmethod
    def draw(cls, buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.8: return
        X = LM + drift_of(u)
        o = ei((v - 0.3) / 1.0)
        e = eo(u / 1.5)
        put(buf, cls.LOGO, X - 40 * (1 - e) - 30 * o, cls.LYT, e * (1 - o), clip=(X - 1, 0, VW, VH))
        p = sio((u - 0.4) / 2.2); oo = ei((v - 0.15) / 1.0)
        put(buf, cls.TITLE, X, cls.Y - 12 * oo, 1 - oo, wipe=ramp(p, 180))
        x = X
        for j, f in enumerate(cls.FEATS):
            e = eo((u - 1.5 - j * 0.25) / 1.5); o3 = ei((v - j * 0.06) / 0.9)
            if j:
                rect(buf, x - 26, cls.Y + 50, x - 19, cls.Y + 57, RED, e * (1 - o3))
            put(buf, f, x - 30 * (1 - e), cls.Y + 64 - 10 * o3, e * (1 - o3) * 0.86)
            x += f.w - 2 * f.ox + 44

STYLES = (S1, S2, S3, S4, S5, S6)
LABELS = ("01   BOLD STACK", "02   NEON SCRIPT", "03   ELEGANT SCRIPT",
          "04   RED KEYWORD", "05   LOGO DIVIDER", "06   OPEN EDITORIAL")

def make_bg():
    yy, xx = np.mgrid[0:VH, 0:VW].astype(np.float32)
    if BG_MODE == "light":
        g = (238 - 30 * (yy / VH))[..., None] * np.ones(3, np.float32)
        g = g + 14 * np.exp(-(((xx - 1150) / 520) ** 2 + ((yy - 380) / 300) ** 2))[..., None]
        g = g - 10 * np.exp(-(((xx - 300) / 700) ** 2 + ((yy - 1000) / 260) ** 2))[..., None]
    else:
        g = (16 + 9 * (yy / VH))[..., None] * np.ones(3, np.float32)
        glow = np.exp(-(((xx - 200) / 900) ** 2 + ((yy - 960) / 380) ** 2))[..., None]
        g = g + glow * np.array([26, 3, 5], np.float32)
    vig = 1 - 0.35 * (((xx - VW / 2) / (VW * 0.75)) ** 2 + ((yy - VH / 2) / (VH * 0.7)) ** 2)
    g = g * vig[..., None] + np.random.default_rng(7).normal(0, 0.8, g.shape).astype(np.float32)
    bgs = []
    for i in range(6):
        b = (g / 255.0).copy()
        put(b, caption(LABELS[i], 26, (40, 40, 46) if BG_MODE == "light" else WHITE, track=5), 100, 110, 0.6 if BG_MODE == "light" else 0.45, shadow=False)
        rect(b, 80, 88, 87, 112, RED, 0.9, shadow=False)
        bgs.append(b)
    return bgs

BGS = make_bg()
_yy, _xx = np.mgrid[0:VH, 0:VW].astype(np.float32)
SCRIM_M = np.exp(-(((_xx - 620) / 1000) ** 2 + ((_yy - 880) / 250) ** 2) * 1.6)[..., None].astype(np.float32)

def scrim(buf, t):
    if SCRIM <= 0: return
    k = SCRIM * eo((t - T0) / 1.2) * (1 - sio((t - TOUT - 0.4) / 1.2))
    if k > 0.002: buf += k * SCRIM_M * (1 - buf)  # làm sáng dịu vùng sau chữ đen

def frame(t):
    img = np.empty((H, W, 3), np.float32)
    for i, S in enumerate(STYLES):
        b = BGS[i].copy(); scrim(b, t); S.draw(b, t)
        r, c = divmod(i, 3)
        img[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW] = cv2.resize(b, (CW, CH), interpolation=cv2.INTER_AREA)
    line = 0.15
    for x in (CW, 2 * CW): img[:, x - 1:x + 1] = img[:, x - 1:x + 1] * 0.4 + line * 0.6
    img[CH - 1:CH + 1] = img[CH - 1:CH + 1] * 0.4 + line * 0.6
    fade = sio(t / 2.0) * sio((DUR - t) / 2.0)
    return np.clip(img * fade * 255 + 0.5, 0, 255).astype(np.uint8)

def _chunk(args):
    a, b, out = args
    cv2.setNumThreads(1)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                          "-x264-params", f"keyint={FPS*2}:min-keyint={FPS*2}:scenecut=0", "-threads", "2", "-r", str(FPS), out],
                         stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); return p.wait()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        ts = [float(x) for x in sys.argv[2:]] or [3.0, 4.2, 6.0, 10.0]
        for t in ts:
            Image.fromarray(frame(t)).save(HERE.parent / f"preview/pvg_{BG_MODE}_{t:05.2f}.png")
        print("ok")
    else:
        import concurrent.futures as CF, time
        P = int(sys.argv[1]) if len(sys.argv) > 1 else 8
        nf = int(DUR * FPS); step = -(-nf // P)
        td = Path(tempfile.mkdtemp(prefix="ltgrid_"))
        jobs = [(a, min(nf, a + step), str(td / f"p{i:02d}.mp4")) for i, a in enumerate(range(0, nf, step))]
        t0 = time.time()
        with CF.ProcessPoolExecutor(len(jobs)) as ex:
            if any(ex.map(_chunk, jobs)): raise SystemExit("lỗi render")
        (td / "l.txt").write_text("".join(f"file '{j[2]}'\n" for j in jobs))
        out = HERE.parent / ("clips/LowerThird_Grid2x3_Auto365_21x9_50fps" + ("_NenSang" if BG_MODE == "light" else "") + ".mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(td / "l.txt"), "-c", "copy",
                        "-movflags", "+faststart", str(out)], check=True)
        print("OK", out, nf, "khung,", len(jobs), "tiến trình,", round(time.time() - t0), "s")
