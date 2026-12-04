#!/usr/bin/env python3
"""VF6 — minh hoạ làm lại 24/11/2026 (anh: bỏ mũi tên + tracking 3D). Nền = khung THẬT 4K của chính xe (real/*.png).
Không mũi tên, không viền bám kính, không khiên, không máy quay xoay 3D: chỉ tiến máy chậm, nắng khối mềm, phim phủ kính thật.
Cùng kích thước + độ dài với file cũ để đổi đường dẫn trong CapCut mà giữ chuyển cảnh/hiệu ứng/lớp chỉnh màu của anh.
Chạy: python scenes.py [tên…] [--preview]"""
import sys, math, numpy as np, cv2
from pathlib import Path
D = Path(__file__).resolve().parent; sys.path.insert(0, str(D))
import lib3d as L
from lib3d import ease, lin, P, W, H, WS, HS, SS, FPS

def Zc(t, dur, z, c): return L.camera(t, dur, yaw=(0, 0), pitch=(0, 0), zoom=z, c=c)

_C = {}
def img(n, lift=1.0):
    k = (n, lift)
    if k not in _C:
        a = cv2.cvtColor(cv2.imread(str(D / f"real/{n}.png")), cv2.COLOR_BGR2RGB)
        if n == "rear":                                         # nền xe máy phía sau: làm mờ (biển số)
            m = np.zeros(a.shape[:2], np.float32)
            cv2.fillPoly(m, [np.int32([[0, 600], [780, 600], [770, 800], [470, 1170], [0, 1400]])], 1.0)
            m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
            a = (a * (1 - m) + cv2.GaussianBlur(a, (0, 0), 26) * m).astype(np.uint8)
        a = a.astype(np.float32)
        if lift != 1.0: a = 255 * (a / 255) ** (1 / lift)
        _C[k] = a
    return _C[k]

def at(n, M, lift=1.0):                                         # ảnh 4K (toạ độ thiết kế 1920 x2) qua phép zoom
    S = np.diag([0.5, 0.5, 1.0])
    return cv2.warpPerspective(img(n, lift), M @ S, (WS, HS), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def poly(M, pts, f=1.6):
    m = np.zeros((HS, WS), np.uint8)
    cv2.fillPoly(m, [np.round(P(M, pts) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), f)

def sweep(M, p0, p1, u, soft=170):
    """Mép phim tiến từ p0 → p1 (toạ độ 1920): trả (đã phủ 0..1, ánh sáng mềm ở mép)."""
    a, b = P(M, [p0, p1]); v = b - a; n = np.linalg.norm(v); v = v / n
    yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32); d = (xx - a[0]) * v[0] + (yy - a[1]) * v[1]
    pos = -soft * SS + (n + 2 * soft * SS) * u
    k = max(0.0, math.sin(math.pi * min(1, max(0, u)))) ** .6
    return np.clip((pos - d) / (soft * SS) + .5, 0, 1).astype(np.float32), (np.exp(-((d - pos) / (soft * .42 * SS)) ** 2) * k).astype(np.float32)

def glass(bg, M, pts, p0, p1, u, haze, shade, sheen=0.0, keep=None, tint=(14, 18, 24)):
    """Kính chưa phim = thêm lớp sáng loá (haze); phim phủ tới đâu kính về màu thật/sậm hơn (shade) tới đó."""
    m = poly(M, pts)
    for k in keep or []: m = m * (1 - poly(M, k))
    cov, e = sweep(M, p0, p1, u)
    if haze:
        h = (m * (1 - cov) * haze)[..., None]; bg = bg + (np.array([214, 226, 232], np.float32) - bg) * h
    if shade:
        s = (m * cov * shade)[..., None]; bg = bg * (1 - s) + np.array(tint, np.float32) * s
    g = m * e * 0.42
    if 0 < sheen < 1:
        _, e2 = sweep(M, p0, (p1[0] + (p1[1] - p0[1]) * .6, p1[1]), sheen, 120); g = g + m * e2 * 0.26
    return bg + (255 - bg) * np.clip(g, 0, 1)[..., None]

_N = None
def noise(t):
    global _N
    if _N is None:
        r = np.random.default_rng(7); n = cv2.GaussianBlur(r.random((400, 1400)).astype(np.float32), (0, 0), 14)
        _N = (n - n.min()) / (n.max() - n.min())
    M = np.float32([[8, 0, -t * 22 * 8], [0, 8, 0]])
    return cv2.warpAffine(_N, M, (WS, HS), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def shafts(bg, M, quads, a, t, col=(255, 214, 150)):
    """Nắng khối mềm: dải sáng rộng, mờ, đậm ở gốc, có bụi trôi nhẹ — không nét, không mũi tên."""
    if a <= 0: return bg
    q = 4; A = np.zeros((HS // q, WS // q), np.float32)
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]].astype(np.float32)
    for pts, k, src, ln in quads:
        m = np.zeros_like(A)
        cv2.fillPoly(m, [np.round(P(M, pts) / q * 4).astype(np.int32)], 1.0, cv2.LINE_AA, shift=2)
        m = cv2.GaussianBlur(m, (0, 0), 16); s = P(M, [src])[0] / q
        d = np.hypot(xx - s[0], yy - s[1]) / (ln * SS / q)
        A = np.maximum(A, m * k * np.clip(1.15 - d, 0, 1))
    A = cv2.resize(A, (WS, HS), interpolation=cv2.INTER_LINEAR) * (0.72 + 0.5 * noise(t)) * a
    return bg + (np.array(col, np.float32) - bg * .55) * np.clip(A, 0, .85)[..., None]

def lum(a): return a @ np.array([.299, .587, .114], np.float32)

def warm(bg, a, col=(255, 150, 60)):
    if a <= 0: return bg
    c = np.array(col, np.float32) / 255; w = 255 - (255 - bg) * (1 - c * .42)
    return bg * (1 - a) + w * a * np.array([1.0, .95, .86], np.float32)

def fin(bg, t): return L.finish(L.red_line(bg, t, .1))

# ---------- cabin ----------
WSC = [(228, 398), (700, 380), (1235, 378), (1800, 392), (1842, 420), (1690, 790), (1640, 838), (1200, 832), (800, 828), (400, 798), (212, 440)]
MIR = [(850, 378), (1235, 378), (1185, 518), (850, 518)]
SUN = (1300, 372)
SH = [([(1180, 380), (1250, 380), (820, 1080), (380, 1080)], .62, SUN, 1050),
      ([(1290, 380), (1350, 380), (1420, 1080), (1010, 1080)], .55, SUN, 980),
      ([(1080, 520), (1130, 500), (300, 960), (60, 860)], .40, SUN, 1400)]
DASH = [[(330, 880), (720, 850), (690, 985), (200, 985)], [(1210, 860), (1560, 858), (1780, 960), (1210, 1000)]]

def hot(t, M, k, heat):
    bg = at("cabin", M, 1.28)
    if heat > 0:                                                # hơi nóng bốc trên taplo: hình rung nhẹ
        yy, xx = np.mgrid[0:HS, 0:WS].astype(np.float32); w = np.exp(-((yy / SS - 740) / 130) ** 2) * heat * cv2.GaussianBlur(cv2.erode(poly(M, WSC), np.ones((61, 61))), (0, 0), 16)
        mx = xx + w * 5 * np.sin(yy / 21 - t * 8) + w * 3 * np.sin(yy / 9 + xx / 120 - t * 11); my = yy + w * 3 * np.sin(xx / 46 + t * 6)
        bg = cv2.remap(bg, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bg = warm(bg, .46 * heat)
    for d in DASH:
        m = cv2.GaussianBlur(poly(M, d, 8), (0, 0), 22) * k
        bg = bg + (np.array([255, 208, 140], np.float32) - bg) * (m * (.26 + .20 * heat))[..., None]
    gl = L.sun_glow(bg, P(M, [SUN])[0], 250 + 60 * heat, .78 * k)               # loá nắng ở ngoài kính, trần xe chỉ hắt nhẹ
    g = cv2.GaussianBlur(poly(M, WSC), (0, 0), 9)[..., None]; bg = bg + (gl - bg) * (.14 + .86 * g)
    return shafts(bg, M, SH, .8 * k, t)

def f_nang_cabin(t):            # nắng @0,2 · trực tiếp qua kính @0,7–1,4 · nhiệt độ… @1,7 · tăng cao @2,7–3,2
    M = Zc(t, 4.6, (1.06, 1.13), (.52, .62))
    return fin(hot(t, M, ease(lin(t, .15, 1.2)), ease(lin(t, 1.5, 3.3))), t)

def f_cabin_cool(t):            # hành trình @0,35 · thoải mái @1,15 · tự tin @1,9
    M = Zc(t, 4.0, (1.12, 1.06), (.52, .62)); u = ease(lin(t, .05, 1.05)); c = ease(lin(t, .3, 1.35))
    bg = hot(t, M, 1 - .93 * c, .8 * (1 - c))
    bg = glass(bg, M, WSC, (960, 380), (960, 840), u, .10, .13, lin(t, 1.2, 2.4), keep=[MIR], tint=(26, 44, 62))
    return fin(bg * (1 - c) + bg * np.array([.97, 1.0, 1.04], np.float32) * c, t)

# ---------- kính lái BLK50 ----------
WS_ = [(490, 190), (640, 180), (1150, 180), (1310, 195), (1400, 270), (1500, 410), (1605, 600), (1600, 640), (1450, 700), (960, 684), (540, 712),
       (215, 610), (240, 560), (330, 420), (430, 270)]
def f_blk50(t):                 # kính lái @0,68 · BLK50 @1,84
    M = Zc(t, 3.6, (1.19, 1.26), (.49, .62)); bg = at("ws", M, 1.06)
    return fin(glass(bg, M, WS_, (900, 180), (900, 720), ease(lin(t, .35, 1.75)), .10, .46, lin(t, 1.8, 3.0), keep=[[(474, 186), (624, 176), (620, 204), (478, 214)]]), t)

# ---------- IR25: kính sườn rồi kính lưng ----------
SR = [(432, 545), (925, 516), (946, 760), (382, 737), (382, 590)]
SF = [(1030, 515), (1190, 515), (1310, 535), (1440, 575), (1560, 630), (1680, 690), (1700, 795), (1500, 785), (1088, 768)]
SQ = [(296, 680), (374, 592), (374, 733), (345, 728)]
RG = [(430, 452), (520, 498), (660, 524), (1060, 572), (1428, 612), (1385, 720), (1345, 886), (1100, 862), (820, 815), (600, 762), (400, 700), (242, 618), (330, 530)]
WIP = [(603, 664), (640, 645), (700, 660), (915, 720), (1045, 752), (1040, 788), (910, 768), (640, 725), (604, 690)]
def _side(t):
    M = Zc(t, 4.0, (1.22, 1.27), (.47, .55)); bg = at("side", M, 1.05); u = ease(lin(t, .12, 1.05))
    for pts, a, b in ((SQ, (290, 640), (376, 640)), (SR, (376, 640), (946, 640)), (SF, (1030, 640), (1700, 640))):
        bg = glass(bg, M, pts, a, b, u, .50, .12)
    return bg
def _rear(t):
    M = Zc(max(0, t - 1.0), 3.0, (1.19, 1.25), (.67, .55)); bg = at("rear", M, 1.05)
    return glass(bg, M, RG, (330, 620), (1428, 720), ease(lin(t, 1.22, 2.1)), .48, .14, lin(t, 2.1, 3.3), keep=[WIP])
def f_ir25(t):                  # kính sườn @0,58 · kính lưng @1,18 · IR25 @2,04
    x = ease(lin(t, 1.04, 1.20))
    return fin(_side(t) if x <= 0 else _rear(t) if x >= 1 else _side(t) * (1 - x) + _rear(t) * x, t)

# ---------- phối 2 mã trên cùng xe ----------
CW = [(905, 362), (1060, 356), (1300, 365), (1500, 388), (1520, 396), (1440, 570), (1330, 858), (1180, 862), (960, 830), (760, 740), (628, 650), (640, 570), (760, 470)]
CS1 = [(1612, 412), (1690, 392), (1706, 402), (1748, 592), (1700, 642), (1660, 650), (1600, 660), (1560, 690), (1522, 690), (1552, 530)]
CS2 = [(1742, 396), (1800, 394), (1830, 420), (1848, 490), (1784, 560)]
CWIP = [[(598, 636), (640, 634), (740, 665), (908, 768), (900, 785), (960, 838), (930, 842), (780, 720), (690, 725)]]
def f_ir25_rear(t):             # "với cách phối phim này": kính lái (nhạt) + kính sườn (sậm) cùng lên phim
    M = Zc(t, 3.2, (1.08, 1.15), (.62, .52)); bg = at("combo", M, 1.12)
    bg = glass(bg, M, CW, (900, 400), (1330, 840), ease(lin(t, 0, .85)), .40, .10, lin(t, .75, 1.9), keep=CWIP)
    for pts, a, b in ((CS1, (1520, 560), (1760, 480)), (CS2, (1735, 480), (1862, 470))):
        bg = glass(bg, M, pts, a, b, ease(lin(t, .2, 1.0)), .50, .12)
    return fin(bg, t)

# ---------- chống nóng ----------
HR = [(490, 552), (700, 525), (1050, 515), (1130, 780), (470, 822), (443, 605)]
HF = [(1140, 515), (1290, 520), (1420, 565), (1530, 630), (1590, 690), (1600, 758), (1245, 772)]
HSUN = (1770, 60)
HQ = [([(1650, -40), (1760, -40), (930, 640), (640, 640)], .75, HSUN, 1500), ([(1800, -40), (1930, 60), (1500, 690), (1230, 690)], .70, HSUN, 1300)]
def f_chongnong(t):             # tiết kiệm @0,12 · chống nóng @1,22: nắng tới kính bị phim chặn, nắng dịu hẳn
    M = Zc(t, 3.6, (1.06, 1.12), (.50, .58)); bg = at("heat", M, 1.05)
    c = ease(lin(t, 1.05, 1.9)); k = ease(lin(t, 0, .7)); u = ease(lin(t, .75, 1.55))
    bg = warm(bg, .30 * k * (1 - c))
    for pts, a, b in ((HR, (1120, 560), (470, 800)), (HF, (1600, 640), (1140, 640))):
        m = poly(M, pts); cov, _ = sweep(M, a, b, u); g = m * (1 - cov) * k * .42
        bg = bg + (np.array([255, 190, 110], np.float32) - bg * .35) * (g * .55 * (.45 + lum(bg) / 190))[..., None]   # kính hầm nóng khi chưa phim
        bg = glass(bg, M, pts, a, b, u, 0, .12, lin(t, 1.7, 2.9))
    bg = L.sun_glow(bg, P(M, [HSUN])[0], 300, .85 * k)
    return fin(shafts(bg, M, HQ, 1.3 * k * (1 - .72 * c), t), t)

SC = dict(nang_cabin=(f_nang_cabin, 4.6, 4.6), blk50=(f_blk50, 3.6, 2.88), ir25=(f_ir25, 4.0, 2.88), ir25_rear=(f_ir25_rear, 3.2, 1.32),
          chongnong=(f_chongnong, 3.6, 2.56), cabin_cool=(f_cabin_cool, 4.0, 2.6))
if __name__ == "__main__":
    ks = [k for k in sys.argv[1:] if not k.startswith("--")] or list(SC)
    for k in ks:
        f, dur, used = SC[k]
        if "--preview" in sys.argv:
            T = [cv2.resize(f(used * (j + .5) / 6), (800, 450), interpolation=cv2.INTER_AREA) for j in range(6)]
            cv2.imwrite(str(D / f"prev_{k}.jpg"), cv2.cvtColor(np.vstack([np.hstack(T[:3]), np.hstack(T[3:])]), cv2.COLOR_RGB2BGR), [1, 88]); print(k)
        else: L.encode(D / f"{k}_v2.mp4", round(dur * FPS), f)
