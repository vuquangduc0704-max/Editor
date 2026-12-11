"""Cảnh vector 2D cho clip 'Sao ở Thủ Đức sáng nào đi làm cũng kẹt xe?':
  - tach_doi(): màn hình chia đôi HÔM QUA / HÔM NAY (đồng hồ lệch 10 phút, 2 xe máy dừng sau xe buýt, đèn đỏ)
  - canh_den(): mô phỏng chu kỳ đèn từ trên xuống (40 xe tới / 30 xe qua mỗi lượt, bộ đếm xe còn chờ 10 → 20 → 30)
Mọi hình tự vẽ (PIL / OpenCV), không dùng tài sản ngoài.
"""
import math
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw

W, H = 1080, 1920
CAM_ = (255, 106, 26); XANH = (40, 190, 90); DO = (226, 50, 44); VANG = (255, 214, 40)


def cl(u): return min(max(u, 0.0), 1.0)
def ez(u): u = cl(u); return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ chia đôi
PX0, PW, PH = 40, 1000, 400          # khung mỗi ô
PY = (560, 990)                       # y trên của ô HÔM QUA, HÔM NAY
DUONG_Y = 300                         # mặt đường (toạ độ trong ô)


@lru_cache(2)
def _nen_o(sang):
    """Nền một ô: trời sáng sớm, nhà phố, vỉa hè, mặt đường 2 làn."""
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    top, bot = np.array((255, 196, 140)), np.array((190, 220, 245))
    for y in range(0, 240, 3):
        u = y / 240; d.rectangle((0, y, PW, y + 3), fill=tuple(int(v) for v in top * (1 - u) + bot * u))
    x = -20; k = 0
    while x < PW:
        w = 120 + (k * 37) % 70; h = 120 + (k * 53) % 90
        c = (150 + (k * 13) % 40, 140 + (k * 7) % 30, 150 + (k * 11) % 35)
        d.rectangle((x, 240 - h, x + w, 240), fill=c)
        for r in range(2):
            for cc in range(2): d.rectangle((x + 16 + cc * (w // 2), 240 - h + 18 + r * 40, x + 6 + cc * (w // 2) + w // 2 - 24, 240 - h + 44 + r * 40), fill=(250, 236, 200))
        x += w + 4; k += 1
    d.rectangle((0, 240, PW, 262), fill=(190, 186, 180))
    d.rectangle((0, 262, PW, PH), fill=(72, 76, 86))
    for xx in range(0, PW, 90): d.rectangle((xx, 330, xx + 48, 336), fill=(235, 235, 235))
    d.rectangle((0, 262, PW, 266), fill=(230, 230, 230))
    return np.asarray(im, np.float32)


def _bus():
    im = Image.new("RGBA", (300, 150)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 10, 296, 122), 18, fill=(36, 160, 90, 255), outline=(20, 90, 50, 255), width=4)
    d.rectangle((4, 70, 296, 84), fill=(255, 214, 40, 255))
    for k in range(5): d.rounded_rectangle((20 + k * 52, 24, 62 + k * 52, 60), 6, fill=(190, 225, 250, 255))
    d.rounded_rectangle((266, 24, 292, 100), 6, fill=(190, 225, 250, 255))
    for x in (60, 236): d.ellipse((x - 24, 100, x + 24, 148), fill=(30, 30, 34, 255)); d.ellipse((x - 10, 114, x + 10, 134), fill=(160, 160, 170, 255))
    d.rectangle((20, 88, 120, 104), fill=(255, 255, 255, 255))
    d.text((70, 96), "BUS", fill=(36, 160, 90, 255), anchor="mm")
    return np.asarray(im, np.float32)


def _xe_may(mu=CAM_, banh=0.0):
    """Người đi xe máy (nhìn ngang), đội mũ màu mu."""
    im = Image.new("RGBA", (170, 170)); d = ImageDraw.Draw(im)
    for x in (34, 136):
        d.ellipse((x - 26, 116, x + 26, 168), fill=(30, 30, 34, 255)); d.ellipse((x - 11, 131, x + 11, 153), fill=(170, 170, 180, 255))
        a = banh + (0.6 if x > 100 else 0)
        d.line([(x - 10 * math.cos(a), 142 - 10 * math.sin(a)), (x + 10 * math.cos(a), 142 + 10 * math.sin(a))], fill=(60, 60, 66, 255), width=3)
    d.polygon([(30, 128), (60, 100), (128, 100), (150, 132), (120, 138), (52, 138)], fill=(210, 40, 50, 255))
    d.line([(128, 100), (140, 70)], fill=(40, 40, 44, 255), width=6)
    d.rounded_rectangle((70, 50, 112, 104), 16, fill=(60, 110, 200, 255))          # áo
    d.line([(108, 64), (138, 72)], fill=(60, 110, 200, 255), width=12)              # tay
    d.ellipse((72, 14, 114, 56), fill=(250, 210, 170, 255))
    d.pieslice((68, 6, 120, 56), 180, 360, fill=mu + (255,)); d.rectangle((68, 28, 120, 34), fill=mu + (255,))
    return np.asarray(im, np.float32)


def _den(mau_sang):
    im = Image.new("RGBA", (70, 230)); d = ImageDraw.Draw(im)
    d.rectangle((30, 120, 40, 230), fill=(60, 60, 66, 255))
    d.rounded_rectangle((6, 4, 64, 130), 12, fill=(36, 38, 44, 255))
    for k, (m, key) in enumerate((((230, 50, 44), "do"), ((250, 190, 40), "vang"), ((40, 200, 90), "xanh"))):
        c = m if key == mau_sang else tuple(int(v * 0.25) for v in m)
        d.ellipse((17, 12 + k * 38, 53, 48 + k * 38), fill=c + (255,))
    return np.asarray(im, np.float32)


@lru_cache(8)
def _anh(k, *a):
    return {"bus": _bus, "den": _den, "xe": _xe_may}[k](*a)


def dong_ho(fr, x, y, phut, r=62, nhan=""):
    """Đồng hồ kim + số (phut = phút tính từ 0:00)."""
    cv2.circle(fr, (int(x), int(y)), r + 6, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(fr, (int(x), int(y)), r, (40, 44, 54), 5, cv2.LINE_AA)
    for k in range(12):
        a = k * math.pi / 6; cv2.line(fr, (int(x + (r - 12) * math.sin(a)), int(y - (r - 12) * math.cos(a))), (int(x + (r - 4) * math.sin(a)), int(y - (r - 4) * math.cos(a))), (40, 44, 54), 3, cv2.LINE_AA)
    am = phut % 60 / 60 * 2 * math.pi; ah = (phut / 60 % 12) / 12 * 2 * math.pi
    cv2.line(fr, (int(x), int(y)), (int(x + r * 0.5 * math.sin(ah)), int(y - r * 0.5 * math.cos(ah))), (30, 30, 36), 7, cv2.LINE_AA)
    cv2.line(fr, (int(x), int(y)), (int(x + r * 0.8 * math.sin(am)), int(y - r * 0.8 * math.cos(am))), DO, 4, cv2.LINE_AA)
    cv2.circle(fr, (int(x), int(y)), 6, (30, 30, 36), -1, cv2.LINE_AA)
    return fr


def tach_doi(t, S, trang, dan):
    """trang: dict cho từng ô 0 (hôm qua) / 1 (hôm nay): {'phut', 'xe_x', 'chay', 'den', 'nhan', 'mo'}.
    S: hàm lấy font/chữ (lop_chu); dan: hàm dán RGBA. Trả về khung RGB float."""
    L = S
    fr = np.zeros((H, W, 3), np.float32); fr[:] = (26, 30, 42)
    for o in (0, 1):
        tr = trang[o]; y0 = PY[o]
        o_im = _nen_o(0).copy()
        fr[y0:y0 + PH, PX0:PX0 + PW] = o_im
        # đèn + xe buýt + xe mình
        fr = dan(fr, _anh("den", tr.get("den", "do")), PX0 + 930, y0 + 250, neo="bc", s=0.85)
        fr = dan(fr, _anh("bus"), PX0 + 760, y0 + DUONG_Y + 74, neo="bc", s=1.0)
        for k, xx in enumerate(tr.get("xe_khac", ())):
            fr = dan(fr, _anh("xe", (120, 120, 130), 0.0), PX0 + xx, y0 + DUONG_Y + 84, neo="bc", s=0.72)
        fr = dan(fr, _anh("xe", CAM_, round((t * 9 if tr.get("chay") else 0) % 6.28, 1)), PX0 + tr["xe_x"], y0 + DUONG_Y + 84, neo="bc", s=0.8)
        # viền ô
        cv2.rectangle(fr, (PX0, y0), (PX0 + PW, y0 + PH), (255, 255, 255), 6, cv2.LINE_AA)
        if tr.get("mo", 0) > 0:
            fr[y0:y0 + PH, PX0:PX0 + PW] = fr[y0:y0 + PH, PX0:PX0 + PW] * (1 - tr["mo"]) + np.array((20, 22, 30), np.float32) * tr["mo"]
        fr = dong_ho(fr, PX0 + 100, y0 + 100, tr["phut"])
        p = int(tr["phut"]); fr = dan(fr, L.np_rgba(L.chu_anh(f"{p // 60}:{p % 60:02d}", L.F_DEN, 46, (255, 255, 255), vien=6, mau_vien=(30, 30, 36))), PX0 + 100, y0 + 196, neo="cc")
    return fr


# ------------------------------------------------------------------ đèn xanh: mô phỏng hàng xe (nhìn từ trên xuống)
LAN = 6; LX0 = 330; LAN_W = 70; DUNG_Y = 800; HANG = 52
MAU_XE = [(70, 140, 255), (240, 90, 140), (90, 200, 120), (250, 190, 60), (160, 110, 240), (90, 200, 220), (230, 120, 70)]


@lru_cache(1)
def nen_nga_tu():
    fr = np.zeros((H, W, 3), np.float32); fr[:] = (214, 222, 214)
    fr[:, LX0 - 30:LX0 + LAN * LAN_W + 30] = (78, 82, 92)                   # đường dọc
    fr[640:DUNG_Y - 30] = (78, 82, 92)                                      # đường ngang (giao lộ)
    for k in range(1, LAN):
        x = LX0 + k * LAN_W
        for y in range(DUNG_Y + 10, H, 60): cv2.line(fr, (x, y), (x, y + 30), (230, 230, 230), 3)
    cv2.line(fr, (LX0 - 30, DUNG_Y), (LX0 + LAN * LAN_W + 30, DUNG_Y), (255, 255, 255), 10)    # vạch dừng
    for x in range(LX0 - 20, LX0 + LAN * LAN_W + 30, 34): cv2.rectangle(fr, (x, DUNG_Y - 28), (x + 18, DUNG_Y - 8), (240, 240, 240), -1)
    fr[:, :LX0 - 30] = fr[:, :LX0 - 30] * 0.9 + np.array((120, 160, 120), np.float32) * 0.1
    return fr


def xe_tren(fr, x, y, mau, a=1.0, nhan=False):
    """Xe máy nhìn từ trên (thân + đầu người)."""
    if a <= 0.01: return fr
    lop = fr.copy()
    cv2.ellipse(lop, (int(x), int(y)), (13, 22), 0, 0, 360, tuple(int(c * 0.6) for c in mau), -1, cv2.LINE_AA)
    cv2.ellipse(lop, (int(x), int(y + 2)), (10, 17), 0, 0, 360, mau, -1, cv2.LINE_AA)
    cv2.circle(lop, (int(x), int(y - 2)), 9, (250, 250, 250) if not nhan else CAM_, -1, cv2.LINE_AA)
    if nhan: cv2.circle(lop, (int(x), int(y)), 30, CAM_, 4, cv2.LINE_AA)
    return fr * (1 - a) + lop * a


def hang_xe(fr, t, chu_ky, song=None, minh=None):
    """chu_ky: [(a0, a1, g0, g1)] — 40 xe tới đều trong [a0, a1], đèn xanh [g0, g1] cho 30 xe qua.
    song: (t0, t1, so_hang) — làn sóng xuất phát ở cuối: chỉ xe trong 'so_hang' hàng đầu nhích lên (xe mình đứng yên).
    Trả (khung, số xe đang chờ, đèn đang xanh?)."""
    E = sum(30 * ez((t - g0) / (g1 - g0)) for a0, a1, g0, g1 in chu_ky)
    xanh = any(g0 - 0.1 <= t <= g1 + 0.3 for a0, a1, g0, g1 in chu_ky)
    den = 0
    for c, (a0, a1, g0, g1) in enumerate(chu_ky):
        for j0 in range(40):
            j = c * 40 + j0; ta = a0 + (a1 - a0) * j0 / 40
            if t < ta: continue
            den += 1
            r = (j - E) / LAN
            if song and r >= 0:
                t0, t1, nh = song; e = 1.2 * ez((t - t0) / (t1 - t0)) * cl((nh - r) / 1.0)
                r = r - e if r - e > -0.2 or r < nh else r
            x = LX0 + LAN_W * (j % LAN + 0.5); xen = 6 * math.sin(j * 2.3)
            if r >= 0: y = DUNG_Y + 34 + r * HANG
            else: y = DUNG_Y + 34 + r * HANG * 3.2
            u = ez((t - ta) / 0.55); y = y + (1 - u) * (H + 80 - y)
            a = cl((y - 560) / 120)
            fr = xe_tren(fr, x + xen, y, MAU_XE[j % len(MAU_XE)], a, nhan=(j == minh))
    cho = max(0, den - round(E))
    return fr, cho, xanh
