"""Hiệu ứng ánh sáng, tia điện, khói, hạt → MOV trong suốt đặt trên clip. python hieu_ung.py fx.json --ra fx.mov [--xem 0.5,1,2]
fx.json: {"khung":"1920x1080","fps":30,"dai":3,"fx":[{"kieu":"tia_dien","tu":[300,540],"den":[1600,540],"t0":0.2,"t1":2}]}
Toạ độ = pixel khung. Kiểu + tham số riêng (mọi kiểu có t0, t1, mau, manh):
  tia_dien tu, den, nhanh(5) · khoi x, y, rong(700), huong([0,-1]) · hat x, y, so(140), toa(rộng vùng) · tia_lua x, y, so(160), goc(độ, -90 = lên), xoe(50)
  vong_xung x, y, ban_kinh(600) · vet_sang x, y, dai(1400) (loé ngang anamorphic) · quet_sang goc(20) · chum_den x, y, goc(180 = sang trái), xoe(14), dai(1500) · bui_sang so(70)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
from lop2d import *
def bi(t, e, spec, vao=.12, ra=.4):                          # cường độ theo thời gian
    t0, t1 = e.get("t0", 0), e.get("t1", spec["dai"]); return 0. if t < t0 or t > t1 else em((t - t0) / vao) * em((t1 - t) / ra) * e.get("manh", 1)
@lru_cache(8)
def nhieu(hat, n=512):                                       # nhiễu fbm lặp liền mép
    r = np.random.default_rng(hat); o = np.zeros((n, n), np.float32); a = 1.
    for k in (4, 8, 16, 32, 64, 128):
        g = r.random((k, k)).astype(np.float32); g = np.pad(g, 2, mode="wrap"); s = n // k; q = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); o += a * q[2*s:2*s+n, 2*s:2*s+n]; a *= .55
    return (o - o.min()) / (o.max() - o.min())
def lay(n, x, y): return cv2.remap(n, (x % 511).astype(np.float32), (y % 511).astype(np.float32), cv2.INTER_LINEAR)
def luoi(W, H, s=2): y, x = np.mgrid[0:H // s, 0:W // s].astype(np.float32) * s; return x, y
def gay(r, a, b, xoc, cap=7):                                # đường gấp khúc kiểu sét: chia đôi, lệch giảm dần
    p = np.array([a, b], np.float64)
    for _ in range(cap):
        m = (p[1:] + p[:-1]) / 2; d = p[1:] - p[:-1]; n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); m += n * r.normal(0, xoc, (len(m), 1)); q = np.empty((len(p) + len(m), 2)); q[::2] = p; q[1::2] = m; p = q; xoc *= .53
    return p
def net(g, p, c, d): cv2.polylines(g, [np.round(p * 16).astype(np.int32)], False, tuple(float(v) for v in c), d, cv2.LINE_AA, 4)
def tia_dien(W, H, t, e, a):
    s = np.zeros((H, W, 3), np.float32); c = mau(e.get("mau", "#7DB8FF")); A, B = np.array(e["tu"], float), np.array(e["den"], float); L = np.linalg.norm(B - A); b = int(t * 14); r = np.random.default_rng(b * 7919 + 13); lung = .55 + .45 * r.random()
    mo = em((t - e.get("t0", 0)) / .12)
    for q in range(2):
        p = gay(r, A, A + (B - A) * mo, L * .07); lp = np.stack([np.interp(np.arange(0, len(p) - 1, 1), np.arange(len(p)), p[:, i]) for i in (0, 1)], 1); net(s, lp, c * (1.0 if q == 0 else .4) + (.35 if q == 0 else 0), 3 if q == 0 else 1)
        if q == 0:
            for _ in range(e.get("nhanh", 5)):
                i = r.integers(8, len(p) - 8); d = (B - A) / L; g = r.uniform(.35, .9) * r.choice((-1, 1)); v = np.array([d[0] * math.cos(g) - d[1] * math.sin(g), d[0] * math.sin(g) + d[1] * math.cos(g)]); net(s, gay(r, p[i], p[i] + v * L * r.uniform(.08, .24), L * .02, 5), c * .7, 1)
    for P in (A, A + (B - A) * mo): cv2.circle(s, tuple(int(v) for v in P), 5, tuple(float(v) for v in c + .5), -1, cv2.LINE_AA)
    return nhoe(s, (4, 16, 60), (1.3, 1.1, .9)) * a * lung
def khoi(W, H, t, e, a):                                     # khói thật sự CHE nền (alpha), không phải cộng sáng
    x, y = luoi(W, H, 3); n1, n2 = nhieu(3), nhieu(8); R = e.get("rong", 700); hx, hy = e.get("huong", [0, -1]); q = t - e.get("t0", 0); cx, cy = e.get("x", W / 2), e.get("y", H * .8); d = q * 95; k = 512 / R * .55
    wx = (lay(n1, x * k * .7 - hx * d * .3, y * k * .7 - hy * d * .3) - .5) * 190; wy = (lay(n2, x * k * .7 + 99 + d * .1, y * k * .7 - hy * d * .35) - .5) * 190
    v = lay(n1, (x + wx) * k - hx * d * .9 + 40, (y + wy) * k - hy * d * .9) * .65 + lay(n2, (x + wx) * k * 2.1 - hx * d * 1.5, (y + wy) * k * 2.1 - hy * d * 1.5) * .35
    doc = (x - cx) * hx + (y - cy) * hy; ngang = (x - cx) * -hy + (y - cy) * hx; xa = R * (.35 + .85 * em(q / 1.6)); mo = .30 * R + .34 * np.clip(doc, 0, None)
    m = np.exp(-(ngang / mo)**2) * np.clip((doc + R * .12) / (R * .25), 0, 1) * np.clip(1 - doc / xa, 0, 1)**.8; A = np.clip((v - .27) * 2.6, 0, 1) * np.clip(m * 1.5, 0, 1) * a * .95; A = A * A * (3 - 2 * A)
    sg = np.clip(.62 + (v - lay(n1, (x + wx) * k - hx * d * .9 + 46, (y + wy) * k - hy * d * .9 + 8)) * 4, .3, 1); A, sg = cv2.resize(A, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1), cv2.resize(sg, (W, H)); o = to(A, e.get("mau", "#C9CED6")); o[..., :3] *= sg[..., None]; return o
def cham(s, x, y, r, c, a): 
    if a > .01 and -50 < x < s.shape[1] + 50 and -50 < y < s.shape[0] + 50: cv2.circle(s, (int(x * 16), int(y * 16)), max(8, int(r * 16)), tuple(float(v * a) for v in c), -1, cv2.LINE_AA, 4)
def hat(W, H, t, e, a):                                      # hạt sáng bay lên lấp lánh
    s = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(e.get("hat", 5)); n = e.get("so", 140); c = mau(e.get("mau", "#FFC46B")); X, Y, T = e.get("x", W / 2), e.get("y", H * .7), e.get("toa", W * .35); q = t - e.get("t0", 0)
    for i in range(n):
        d, lech, x0, v, f, R = r.uniform(1.2, 2.6), r.random(), r.normal(0, .45), r.uniform(60, 190), r.uniform(.6, 2), r.uniform(1, 3.6); u = (q / d + lech) % 1
        if q / d + lech < 1 and u * d > q: continue
        cham(s, X + x0 * T + math.sin(u * 6 * f + i) * 26, Y + r.normal(0, 30) - v * u * d * 1.5, R, c, math.sin(math.pi * u) * (.55 + .45 * math.sin(q * 9 * f + i)))
    return nhoe(s, (3, 10, 30), (1, .9, .5)) * a
def tia_lua(W, H, t, e, a):                                  # tia lửa: bắn ra, rơi theo trọng lực, vệt dài theo vận tốc, nguội dần vàng → đỏ
    s = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(e.get("hat", 9)); n = e.get("so", 160); X, Y = e.get("x", W / 2), e.get("y", H / 2); q = t - e.get("t0", 0); D = e.get("t1", 2) - e.get("t0", 0); lt = e.get("lien_tuc", False)
    for i in range(n):
        g = math.radians(e.get("goc", -90) + r.normal(0, e.get("xoe", 50) / 2)); v = r.uniform(350, 1500); d = r.uniform(.35, 1.1); sinh = r.random() * max(.05, D - .9) if lt else r.random() * .06; u = q - sinh; ca = 2.2
        if not 0 < u < d: continue
        P = lambda z: (X + math.cos(g) * v * (1 - math.exp(-ca * z)) / ca, Y + math.sin(g) * v * (1 - math.exp(-ca * z)) / ca + 520 * z * z); A, B = P(max(0, u - .028)), P(u); k = u / d; c = np.array([1.6, 1.25 - .85 * k, .75 * (1 - k)**2]) * (1 - k)**.6
        cv2.line(s, tuple(int(z * 16) for z in A), tuple(int(z * 16) for z in B), tuple(float(z) for z in c), 2 if i % 3 else 3, cv2.LINE_AA, 4)
    f = math.exp(-q * 14) if not lt else .25; cham(s, X, Y, 26 * f + 3, np.array([1, .9, .7]), f); return nhoe(s, (3, 12, 45), (1, .8, .6)) * a
def vong_xung(W, H, t, e, a):
    x, y = luoi(W, H); u = (t - e.get("t0", 0)) / e.get("nhanh", .8)
    if not 0 < u < 1: return None
    R = e.get("ban_kinh", 600) * ra3(u); d = np.hypot(x - e.get("x", W / 2), y - e.get("y", H / 2)); w = 5 + 26 * u; m = (np.exp(-((d - R) / w)**2) + .35 * np.exp(-(np.clip(R - d, 0, None) / (w * 5))**2) * (d < R)) * (1 - u)**1.3
    return cv2.resize(m[..., None] * (mau(e.get("mau", "#FF4A3D")) * .9 + .25 * np.exp(-((d - R) / w)**2)[..., None]), (W, H)) * a
def vet_sang(W, H, t, e, a):
    x, y = luoi(W, H); dx, dy = x - e.get("x", W / 2), y - e.get("y", H / 2); L = e.get("dai", 1400) / 2; r = np.hypot(dx, dy); v = 1 + .06 * math.sin(t * 23); c = mau(e.get("mau", "#8EC1FF"))
    m = np.exp(-(dy / 3.2)**2) * np.exp(-(np.abs(dx) / (L * .5))**1.3) + .45 * np.exp(-(dy / 13)**2) * np.exp(-(np.abs(dx) / (L * .28))**1.5); lo = 1.3 * np.exp(-(r / 24)**2) + .38 * np.exp(-r / 85); return cv2.resize((m[..., None] * c + lo[..., None] * (c * .5 + .5)) * v, (W, H)) * a
def quet_sang(W, H, t, e, a):
    x, y = luoi(W, H); g = math.radians(e.get("goc", 20)); d = x * math.cos(g) + y * math.sin(g); u = em((t - e.get("t0", 0)) / (e.get("t1", 1) - e.get("t0", 0))); p = -.2 * W + 1.6 * W * u; m = np.exp(-((d - p) / 90)**2) * .55 + np.exp(-((d - p - 150) / 22)**2) * .3
    return cv2.resize(m[..., None] * mau(e.get("mau", TRANG)), (W, H)) * a
def chum_den(W, H, t, e, a):                                 # luồng sáng đèn có bụi/sương trôi bên trong
    x, y = luoi(W, H); dx, dy = x - e["x"], y - e["y"]; g = math.radians(e.get("goc", 180)); doc = dx * math.cos(g) + dy * math.sin(g); ng = -dx * math.sin(g) + dy * math.cos(g); L = e.get("dai", 1500); rg = 14 + np.clip(doc, 0, None) * math.tan(math.radians(e.get("xoe", 14)))
    m = np.exp(-(ng / rg)**4) * (doc > 0) * np.exp(-np.clip(doc, 0, None) / (L * .45)) * np.clip(doc / 12, 0, 1) * np.clip(1.35 - doc / L, 0, 1); n = .5 + .8 * lay(nhieu(3), x * .35 - t * 34, y * .35 + t * 9); r = np.hypot(dx, dy); lo = 1.2 * np.exp(-(r / 26)**2) + .4 * np.exp(-r / 80); c = mau(e.get("mau", "#EAF2FF"))
    return cv2.resize((m * n * .75)[..., None] * c + lo[..., None] * (c * .6 + .4), (W, H)) * a
def bui_sang(W, H, t, e, a):                                 # bụi bokeh trôi chậm, xa gần khác nhau
    s = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(e.get("hat", 2)); c = mau(e.get("mau", "#FFFFFF"))
    for i in range(e.get("so", 70)): z = r.uniform(.2, 1)**2; cham(s, (r.random() * W + t * 26 * (z + .3)) % W, (r.random() * H - t * 16 * (z + .3)) % H, 1.2 + 12 * z, c, (.42 - .32 * z) * (.6 + .4 * math.sin(t * 1.7 + i)))
    return cv2.GaussianBlur(s, (0, 0), 1.6) * a
FX = {f.__name__: f for f in (tia_dien, khoi, hat, tia_lua, vong_xung, vet_sang, quet_sang, chum_den, bui_sang)}
def ve(spec, t):
    k = khung(spec["W"], spec["H"])
    for e in spec["fx"]:
        if e["kieu"] not in FX: raise SystemExit(f"Không có hiệu ứng '{e['kieu']}'. Có: {', '.join(FX)}")
        a = bi(t, e, spec, .5 if e["kieu"] in ("khoi", "bui_sang", "hat", "chum_den") else .06, .6 if e["kieu"] != "tia_dien" else .15)
        if a <= 0: continue
        s = FX[e["kieu"]](spec["W"], spec["H"], t, e, a)
        if s is None: continue
        chong(k, s, 0, 0) if s.shape[2] == 4 else cong(k, s)
    return k
if __name__ == "__main__": chinh(__file__, __doc__, ve)
