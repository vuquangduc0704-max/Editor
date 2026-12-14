"""Xuất 1 lower third Auto365 (6 kiểu trong lt_grid.py) thành lớp chữ TRONG SUỐT, chữ tuỳ ý.

Dùng:
  python lower_third.py --kieu 4 --nd noi_dung.json --dai 6 --khung 1920x1080 --nen toi --out lt.mov
  python lower_third.py --kieu 1 --nd noi_dung.json --xem 3.5        # chỉ xuất ảnh soát PNG (nền xám)

--nen toi  : chữ trắng + bóng (cảnh tối)      --nen sang : chữ đen #16161A + bóng nhẹ (cảnh sáng)
--khung    : 1920x1080 (ngang) | 1080x1920 (dọc: cụm chữ đặt cao hơn, né giao diện TikTok/Reels)
--dai      : tổng thời lượng (s). Chữ vào từ 0 s, bắt đầu ra ở dai-1.6 s.
Xuất ProRes 4444 yuva444p10le, 50 fps (đổi bằng --fps).

Nội dung JSON theo kiểu (bỏ trống khoá nào thì dùng chữ mẫu; logo: "3m" | "auto365" | "khong"):
  1 Bold Stack     : dong_tren, chu_to, chu_nho, chu_cung, logo
  2 Neon Script    : neon, chu_vien, chu_thich, logo
  3 Elegant Script : viet_tay, serif, chu_thich, logo           (viết tay tránh chữ "i")
  4 Red Keyword    : logo, chu_trang, chu_do, chu_thich
  5 Logo Divider   : logo, tieu_de, dia_chi
  6 Open Editorial : logo, tieu_de, tinh_nang (list)
"""
import argparse, json, math, os, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--kieu", type=int, required=True, choices=range(1, 7))
ap.add_argument("--nd", default=None, help="file JSON nội dung")
ap.add_argument("--dai", type=float, default=6.0)
ap.add_argument("--khung", default="1920x1080")
ap.add_argument("--nen", default="toi", choices=["toi", "sang"])
ap.add_argument("--fps", type=int, default=50)
ap.add_argument("--x", type=float, default=None, help="lề trái (px), mặc định 120 ngang / 90 dọc")
ap.add_argument("--dy", type=float, default=None, help="dời cả cụm theo chiều dọc (px)")
ap.add_argument("--out", default=None)
ap.add_argument("--xem", type=float, nargs="*", default=None, help="chỉ xuất ảnh soát tại các mốc (s)")
A = ap.parse_args()

os.environ["BG"] = "light" if A.nen == "sang" else "dark"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, cv2                                   # noqa: E402
import lt_grid as G                                       # noqa: E402
from lt_grid import (eo, ei, sio, font, text_el, text_mask, mask_to_el, tlen, capof, letters, logo_el,
                     put, rect, ramp, caption, drift_of, SP, RED, WHITE, LIGHT, L3M, LA365, A365_ROWS,
                     F_BLACK, F_BOLD, F_PFI, F_LEX, F_DAN, F_ALL, F_NSD)   # noqa: E402

FW, FH = [int(v) for v in A.khung.lower().split("x")]
DOC = FH > FW
LM = A.x if A.x is not None else (90 if DOC else 120)
DY = A.dy if A.dy is not None else (480 if DOC else 0)   # dọc: cụm chữ y≈1180–1480, trên vùng nút TikTok
VW, VH = FW + 400, FH + 400                               # vùng cắt (clip) đủ rộng cho mọi khung
T0, TOUT, DUR = 0.0, A.dai - 1.6, A.dai
ND = json.loads(Path(A.nd).read_text(encoding="utf-8")) if A.nd else {}
def g(k, mac_dinh): return ND.get(k, mac_dinh)

def LOGO(ten, cao, auto365_rows=False):
    ten = (ten or "khong").lower()
    if ten == "khong": return None
    if ten == "3m": return logo_el(L3M, cao)
    return logo_el(LA365, cao, A365_ROWS if auto365_rows else None)

def lw(e): return 0 if e is None else e.w - 2 * SP

# ---------------- 01 BOLD STACK ----------------
def kieu1():
    TW = 880 if not DOC else min(880, FW - 2 * LM)
    L0, _ = text_el(g("dong_tren", "TRẢI NGHIỆM PHIM CÁCH NHIỆT"), F_BOLD, 30, WHITE, track=5)
    big = g("chu_to", "MÁT"); small = g("chu_nho", "& CHỐNG TIA UV")
    MAT, fM = text_el(big, F_BLACK, 150, WHITE)
    cap1 = capof(fM); wMAT = tlen(big, fM); GAP = 22
    ss = 100 * (TW - wMAT - GAP) / tlen(small, font(F_BLACK, 100))
    ss = max(28, min(ss, 120))
    SMALL, _ = text_el(small, F_BLACK, ss, WHITE)
    cung = g("chu_cung", "CÙNG")
    CUNG, fC = text_el(cung, F_BOLD, 30, WHITE, track=5) if cung else (None, font(F_BOLD, 30))
    LG = LOGO(g("logo", "3m"), 62)
    Y1 = 868; Y0 = Y1 - cap1 * 1.33 - 30; LY = Y1 + 34; CY = LY + 31 + capof(fC) / 2
    LX = (tlen(cung, fC, track=5) + 22) if cung else 0

    def draw(buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.6: return
        X = LM + drift_of(u)
        def out(i): return ei((v - i * 0.08) / 1.0)
        e = eo(u / 1.4); o = out(3)
        put(buf, L0, X - 50 * (1 - e) - 30 * o, Y0, e * (1 - o) * 0.88, clip=(X - 1, 0, VW, VH))
        e = eo((u - 0.25) / 1.5); o = out(2)
        put(buf, MAT, X, Y1 + (1 - e + o) * cap1 * 1.5, (e * (1 - o)) ** 0.6, clip=(0, Y1 - cap1 * 1.45, VW, Y1 + 10))
        sx = X + wMAT + GAP
        e = eo((u - 0.8) / 1.4); o = out(1)
        put(buf, SMALL, sx - 56 * (1 - e) - 30 * o, Y1, e * (1 - o), clip=(sx - 1, 0, VW, VH))
        e = eo((u - 1.3) / 1.3); o = out(0)
        if CUNG: put(buf, CUNG, X - 30 * (1 - e), CY, e * (1 - o) * 0.88, clip=(X - 1, 0, VW, VH))
        e = eo((u - 1.5) / 1.8)
        if LG: put(buf, LG, X + LX - 30 * (1 - e) - 30 * o, LY, e * (1 - o), wipe=ramp(sio((u - 1.5) / 1.6), 90))
    return draw

# ---------------- 02 NEON SCRIPT ----------------
def kieu2():
    TW = 760 if not DOC else min(760, FW - 2 * LM)
    WORD = g("chu_vien", "CẢ MÙA HÈ"); NEON = g("neon", "Mát lạnh")
    size = 100 * TW / tlen(WORD, font(F_LEX, 100, [600]))
    OUT, fO = text_el(WORD, F_LEX, size, WHITE, var=[600], stroke=0 if LIGHT else 2.0, outline=not LIGHT, pad=30)
    capO = capof(fO); LET = letters(WORD, OUT, fO); Y = 902
    ssz = 100 * min(620, TW * 0.82) / tlen(NEON, font(F_DAN, 100, [600]))
    fs = font(F_DAN, ssz, [600])
    mt, ox, oy = text_mask(NEON, fs, stroke=1.0, pad=80)
    mc, _, _ = text_mask(NEON, fs, stroke=0, pad=80)
    mc = cv2.erode(mc, np.ones((5, 5), np.uint8))
    from PIL import Image
    ANG = 4.0
    rot = lambda m: np.asarray(Image.fromarray(m).rotate(ANG, resample=Image.BICUBIC))
    mt, mc = rot(mt), rot(mc)
    h2, w2 = mt.shape; cx, cy = w2 / 2, h2 / 2
    TUBE = mask_to_el(mt, (246, 52, 70), cx, cy)
    CORE = mask_to_el(mc, (255, 200, 204), cx, cy)
    m1 = mt.astype(np.float32)
    G1 = mask_to_el(np.clip(cv2.GaussianBlur(m1, (0, 0), 10) * 1.6, 0, 255), (240, 30, 48), cx, cy)
    G2 = mask_to_el(np.clip(cv2.GaussianBlur(m1, (0, 0), 36) * 1.5, 0, 255), (215, 16, 34), cx, cy)
    sw = tlen(NEON, fs)
    base = Y - capO * 1.34 - 44 - (sw / 2) * math.sin(math.radians(ANG))
    SXo = 6 + (cx - ox) / G.SS; SY = base + (cy - oy) / G.SS
    LG = LOGO(g("logo", "3m"), 30)
    CAPT = caption(g("chu_thich", "PHIM CÁCH NHIỆT CRYSTALLINE"), 24, track=4)
    YC = Y + 62

    def draw(buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.8: return
        dr = drift_of(u); X = LM + dr; n = len(LET)
        for j, el in enumerate(LET):
            e = eo((u - j * 0.08) / 1.5); o = ei((v - 0.25 - j * 0.05) / 0.9)
            put(buf, el, X + (j - n / 2) * 11 * (1 - e), Y + 30 * (1 - e) - 18 * o, e * (1 - o) * 0.95)
        p = sio((u - 0.9) / 2.2)
        if p > 0:
            o = ei(v / 1.0); heat = sio((u - 1.6) / 1.8)
            breath = 1 + 0.05 * math.sin(2 * math.pi * 0.35 * (t - 5.0)) * sio((u - 3.0) / 1.0)
            wp = ramp(p, 140); sx = LM + SXo + dr
            put(buf, G2, sx, SY, shadow=False, alpha=(0.35 + 0.65 * heat) * breath * (1 - o), wipe=wp)
            put(buf, G1, sx, SY, shadow=False, alpha=(0.45 + 0.55 * heat) * breath * (1 - o), wipe=wp)
            put(buf, TUBE, sx, SY, 1 - o, wipe=wp)
            put(buf, CORE, sx, SY, shadow=False, alpha=(0.3 + 0.55 * heat) * (1 - o), wipe=wp)
        e = eo((u - 1.7) / 1.2); o = ei((v - 0.2) / 0.9)
        rect(buf, X, YC - 17, X + 40 * e, YC - 12, RED, 1 - o)
        e = eo((u - 1.9) / 1.5); lx = X + 62
        if LG:
            put(buf, LG, lx - 36 * (1 - e), YC - 30, e * (1 - o), clip=(lx - 2, 0, VW, VH))
            tx = lx + lw(LG) + 20
            rect(buf, tx, YC - 27, tx + 2, YC + 1, WHITE, 0.5 * e * (1 - o))
        else:
            tx = lx - 20
        e = eo((u - 2.1) / 1.5)
        put(buf, CAPT, tx + 20 - 36 * (1 - e), YC, e * (1 - o) * 0.86, clip=(tx + 18, 0, VW, VH))
    return draw

# ---------------- 03 ELEGANT SCRIPT ----------------
def kieu3():
    scr = g("viet_tay", "Hoàn hảo")
    if "i" in scr: print("CẢNH BÁO: chữ viết tay Allura có 'i' — chấm i dễ đọc thành dấu sắc", file=sys.stderr)
    SCR, fS = text_el(scr, F_ALL, 230, WHITE, pad=60)
    wS = tlen(scr, fS)
    if DOC and wS > FW - 2 * LM:
        SCR, fS = text_el(scr, F_ALL, 230 * (FW - 2 * LM) / wS, WHITE, pad=60); wS = tlen(scr, fS)
    YS = 818; WORD = g("serif", "TỪNG CHI TIẾT"); XSC = 0.78
    size = 100 * wS * 0.58 / tlen(WORD, font(F_NSD, 100, [600, 100]), XSC)
    TXT, fT = text_el(WORD, F_NSD, size, WHITE, var=[600, 100], xscale=XSC)
    wT = tlen(WORD, fT, XSC); XTo = wS - wT
    LET = letters(WORD, TXT, fT, XSC, 20, 30)
    YT = 936; CAPT = caption(g("chu_thich", "CHĂM SÓC XE"), 24, track=4)
    LG = LOGO(g("logo", "auto365"), 24, True); YC = YT + 60

    def draw(buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.8: return
        dr = drift_of(u); X = LM + dr
        p = sio(u / 2.6); o = ei((v - 0.3) / 1.1)
        put(buf, SCR, X, YS - 10 * o, 1 - o, wipe=ramp(p, 160))
        xt = LM + XTo + dr
        for j, el in enumerate(LET):
            e = eo((u - 1.05 - j * 0.05) / 1.6); oo = ei((v - j * 0.035) / 0.9)
            put(buf, el, xt + j * 5 * (1 - e), YT + 16 * (1 - e) - 14 * oo, e * (1 - oo))
        e = eo((u - 1.9) / 1.6); oo = ei((v - 0.15) / 0.9)
        rect(buf, xt, YT + 22, xt + wT * e, YT + 25, RED, 1 - oo)
        e = eo((u - 2.2) / 1.4)
        put(buf, CAPT, xt - 36 * (1 - e), YC, e * (1 - oo) * 0.86, clip=(xt - 2, 0, VW, VH))
        if LG:
            lx = xt + CAPT.w - 2 * CAPT.ox + 26
            rect(buf, lx - 14, YC - 12, lx - 9, YC - 7, RED, e * (1 - oo))
            put(buf, LG, lx + 4 - 30 * (1 - e), YC - 21, e * (1 - oo), clip=(lx, 0, VW, VH))
    return draw

# ---------------- 04 RED KEYWORD ----------------
def kieu4():
    LG = LOGO(g("logo", "auto365"), 38, True)
    a = g("chu_trang", "Ô TÔ"); b = g("chu_do", "MÁT HƠN")
    sz = 92
    fA0 = font(F_BLACK, sz); WL = tlen(f"{a} {b}".strip(), fA0)
    lim = FW - 2 * LM
    if WL > lim: sz = 92 * lim / WL
    TA, fA = text_el(a, F_BLACK, sz, WHITE) if a else (None, font(F_BLACK, sz))
    TB, _ = text_el(b, F_BLACK, sz, RED)
    DXB = tlen(a + " ", fA) if a else 0
    cap = capof(fA); WL = tlen(f"{a} {b}".strip(), fA)
    T2 = caption(g("chu_thich", "CẢN TIA UV   ·   BẢO VỆ NỘI THẤT"), 27, track=4)
    Y = 886; LYT = Y - cap - 40 - 46 - 30

    def draw(buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.6: return
        X = LM + drift_of(u)
        def out(i): return ei((v - i * 0.09) / 1.0)
        e = eo(u / 1.5); o = out(3)
        if LG: put(buf, LG, X - 40 * (1 - e) - 30 * o, LYT, e * (1 - o), clip=(X - 1, 0, VW, VH))
        band = (0, Y - cap * 1.5, VW, Y + 12)
        for el, dx, d0, i in ((TA, 0, 0.3, 2), (TB, DXB, 0.55, 1)):
            if el is None: continue
            e = eo((u - d0) / 1.6); o = out(i)
            put(buf, el, X + dx, Y + (1 - e + o) * cap * 1.4, (e * (1 - o)) ** 0.6, clip=band)
        e = eo((u - 1.1) / 1.6); o = out(0)
        rect(buf, X, Y + 26, X + WL * e * (1 - o), Y + 29, RED, 1)
        e = eo((u - 1.35) / 1.5)
        put(buf, T2, X - 50 * (1 - e) - 30 * o, Y + 74, e * (1 - o) * 0.86, clip=(X - 1, 0, VW, VH))
    return draw

# ---------------- 05 LOGO DIVIDER ----------------
def kieu5():
    LG = LOGO(g("logo", "auto365"), 104 if not DOC else 64)
    T1, _ = text_el(g("tieu_de", "TRỤ SỞ CHÍNH"), F_BLACK, 48 if not DOC else 40, WHITE, track=2)
    T2, _ = text_el(g("dia_chi", "4/4/1/7 Đường số 3, P. Hiệp Bình, TP.HCM"), F_BOLD, 27 if not DOC else 24, WHITE)
    YC = 850; DX = (lw(LG) + 40) if LG else 0

    def draw(buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.6: return
        X = LM + drift_of(u); o = ei((v - 0.2) / 1.1)
        e = sio(u / 2.0)
        if LG: put(buf, LG, X - 20 * o, YC - (LG.h - 2 * SP - 4) / 2, (1 - o) * min(1, e * 1.5), wipe=ramp(e, 120))
        dx = X + DX
        e = eo((u - 0.7) / 1.4); oo = ei((v - 0.1) / 0.9)
        hh = 120 * e * (1 - oo)
        rect(buf, dx, YC - hh / 2, dx + 5, YC + hh / 2, RED, 1)
        tx = dx + 34
        e = eo((u - 1.0) / 1.5)
        put(buf, T1, tx - 60 * (1 - e) - 40 * oo, YC - 10, e * (1 - oo), clip=(dx + 6, 0, VW, VH))
        e = eo((u - 1.3) / 1.5); oo = ei(v / 0.9)
        put(buf, T2, tx - 60 * (1 - e) - 40 * oo, YC + 38, e * (1 - oo) * 0.85, clip=(dx + 6, 0, VW, VH))
    return draw

# ---------------- 06 OPEN EDITORIAL ----------------
def kieu6():
    LG = LOGO(g("logo", "3m"), 40)
    tt = g("tieu_de", "Phim cách nhiệt Crystalline")
    sz = 78; w = tlen(tt, font(F_PFI, sz)); lim = FW - 2 * LM
    if w > lim: sz = 78 * lim / w
    TITLE, fT = text_el(tt, F_PFI, sz, WHITE)
    capT = capof(fT)
    FEATS = [caption(x, 24, track=4) for x in g("tinh_nang", ["CHỐNG NÓNG", "CẢN TIA UV", "KHÔNG NHIỄU SÓNG"])]
    Y = 892; LYT = Y - capT - 40 - 44

    def draw(buf, t):
        u, v = t - T0, t - TOUT
        if u < 0 or v > 1.8: return
        X = LM + drift_of(u); o = ei((v - 0.3) / 1.0)
        e = eo(u / 1.5)
        if LG: put(buf, LG, X - 40 * (1 - e) - 30 * o, LYT, e * (1 - o), clip=(X - 1, 0, VW, VH))
        p = sio((u - 0.4) / 2.2); oo = ei((v - 0.15) / 1.0)
        put(buf, TITLE, X, Y - 12 * oo, 1 - oo, wipe=ramp(p, 180))
        x = X
        for j, f in enumerate(FEATS):
            e = eo((u - 1.5 - j * 0.25) / 1.5); o3 = ei((v - j * 0.06) / 0.9)
            if j: rect(buf, x - 26, Y + 50, x - 19, Y + 57, RED, e * (1 - o3))
            put(buf, f, x - 30 * (1 - e), Y + 64 - 10 * o3, e * (1 - o3) * 0.86)
            x += f.w - 2 * f.ox + 44
    return draw

DRAW = {1: kieu1, 2: kieu2, 3: kieu3, 4: kieu4, 5: kieu5, 6: kieu6}[A.kieu]()

def layer(t):
    """RGBA float (premultiplied → straight) của lớp chữ tại t: vẽ trên nền đen và trắng, suy alpha."""
    hh = FH + 200
    b0 = np.zeros((hh, FW, 3), np.float32); b1 = np.ones((hh, FW, 3), np.float32)
    # dời cụm theo DY bằng cách vẽ vào bộ đệm có gốc y lệch
    for b in (b0, b1):
        view = b[max(0, DY):] if DY >= 0 else b
        DRAW(view, t)
    a = np.clip(1 - (b1 - b0).mean(axis=2), 0, 1)
    rgb = np.where(a[..., None] > 1e-4, b0 / np.maximum(a[..., None], 1e-4), 0)
    return np.dstack([np.clip(rgb, 0, 1), a])[:FH]

def ghi(path, nf):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba64le", "-s", f"{FW}x{FH}",
                          "-r", str(A.fps), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
                          "-vendor", "apl0", path], stdin=subprocess.PIPE)
    for i in range(nf):
        p.stdin.write((layer(i / A.fps) * 65535 + 0.5).astype("<u2").tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit("lỗi ffmpeg")

if __name__ == "__main__":
    if A.xem is not None:
        for t in (A.xem or [3.0]):
            L = layer(t); bg = np.full((FH, FW, 3), 0.18 if A.nen == "toi" else 0.86, np.float32)
            img = bg * (1 - L[..., 3:]) + L[..., :3] * L[..., 3:]
            out = Path(A.out or f"lt_kieu{A.kieu}_{A.nen}_{t:04.1f}.png")
            cv2.imwrite(str(out.with_suffix(".png")), (img[..., ::-1] * 255 + 0.5).astype(np.uint8))
            print("anh soat:", out.with_suffix(".png"))
    else:
        out = A.out or f"lt_kieu{A.kieu}_{A.nen}.mov"
        ghi(out, int(round(DUR * A.fps)))
        print("OK", out)
