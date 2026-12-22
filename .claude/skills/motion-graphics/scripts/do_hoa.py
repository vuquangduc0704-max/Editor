"""Đồ hoạ chuyển động: số liệu, so sánh, danh sách, logo, chuyển cảnh → MOV trong suốt. python do_hoa.py dh.json --ra dh.mov [--xem 0.5,1.5]
dh.json: {"khung":"1920x1080","fps":30,"dai":5,"lop":[{"loai":"so_dem","den":70,"don_vi":"W","nhan":"CÔNG SUẤT","x":480,"y":540,"t0":0.3,"t1":4.8}]}
Loại (x, y = tâm; mọi loại có t0, t1, mau): 
  so_dem tu(0), den, le(số lẻ), don_vi, nhan, co(220) · vong den(%), nhan, r(170) · cot ds[[nhãn, số]…], don_vi, nhan(tựa), rong, cao · so_sanh trai/phai {ten, so}, don_vi, nhan, rong
  duong ds[[nhãn, số]…], don_vi, nhan, rong, cao · danh_sach tua, ds[…], moc[giây…] (dòng đang nói sáng, dòng cũ ở lại) · the_so ds[[số, nhãn]…] (hàng thẻ thông số)
  logo anh(png), rong · chuyen mau2 (dải màu quét kín khung rồi mở, đặt đúng mối cắt: kín nhất ở giữa t0–t1) · nen (nền động đỏ–đen, kín khung)
Số phải là số ĐÃ XÁC NHẬN; thêm "nguon":"In trên hộp" để hiện chip nguồn."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
from lop2d import *
MO = "BeVietnamPro-Bold.ttf"; XAM = "#B9BEC6"
def vn(v, le=0): return f"{v:,.{le}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
def hcn(k, x, y, w, h, c, r=0, a=1.):
    if w < 1 or h < 1 or a <= 0: return
    m = np.zeros((math.ceil(h) + 2, math.ceil(w) + 2), np.float32); r = int(min(r, w / 2, h / 2))
    if r > 0: q = hinh_tron_goc(max(1, round(w)), max(1, round(h)), r); m[:q.shape[0], :q.shape[1]] = q
    else: m[:round(h), :round(w)] = 1
    chong(k, to(m, c), x, y, a)
def nguon(k, e, x, y, a):
    if e.get("nguon"): s = "Nguồn: " + e["nguon"]; w = rong_chu(s, 24, MO); hcn(k, x - w / 2 - 16, y, w + 32, 42, "#000000", 21, .62 * a); chu(k, s, x, y + 30, 24, XAM, MO, "m", a)
def so_dem(k, e, u, a, t):
    v = e.get("tu", 0) + (e["den"] - e.get("tu", 0)) * ra5(u / e.get("nhanh", 1.4)); co = e.get("co", 220); s, dv = vn(v, e.get("le", 0)), e.get("don_vi", ""); cuoi = vn(e["den"], e.get("le", 0)); w = rong_chu(cuoi, co); c2 = int(co * .5); wd = rong_chu(dv, c2) + (co * .07 if dv else 0); x = e["x"] - (w + wd) / 2; y = e["y"] + cao_hoa(co) / 2; d = (1 - ra5(u / .5)) * 40
    chu(k, s, x + w, y + d, co, e.get("mau", TRANG), neo="r", a=a); chu(k, dv, x + w + co * .07, y + d, c2, e.get("mau2", DO), a=a)
    g = ra5((u - .25) / .6); hcn(k, e["x"] - (w + wd) / 2 * g, y + co * .20, (w + wd) * g, 6, DO, 3, a)
    if e.get("nhan"): chu(k, e["nhan"], e["x"], y + co * .20 + 6 + 1.55 * cao_hoa(int(co * .24), MO) + 14, co_vua(e["nhan"], int(co * .24), max(w + wd, 420), MO), XAM, MO, "m", a * kep((u - .4) / .4))
    nguon(k, e, e["x"], y + co * .20 + 6 + 1.55 * cao_hoa(int(co * .24), MO) + 40, a * kep((u - .7) / .4))
def vong(k, e, u, a, t):
    r = e.get("r", 170); s = 3; L = int(r * 2 + 60); v = e["den"] / 100 * ra5(u / 1.4); g = np.zeros((L * s, L * s), np.uint8); n = g.copy(); c = (L * s // 2,) * 2; cv2.circle(n, c, r * s, 255, int(r * .15 * s), cv2.LINE_AA)
    p = np.array([[c[0] + r * s * math.sin(q), c[1] - r * s * math.cos(q)] for q in np.linspace(0, 2 * math.pi * v, 200)]).astype(np.int32); cv2.polylines(g, [p], False, 255, int(r * .15 * s), cv2.LINE_AA); m = lambda q: cv2.resize(q, (L, L), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    chong(k, to(m(n), "#FFFFFF"), e["x"] - L / 2, e["y"] - L / 2, .16 * a); chong(k, to(m(g), e.get("mau", DO)), e["x"] - L / 2, e["y"] - L / 2, a); co = int(r * .56); chu(k, vn(e["den"] * ra5(u / 1.4), e.get("le", 0)) + "%", e["x"], e["y"] + cao_hoa(co) / 2, co, neo="m", a=a)
    if e.get("nhan"): chu(k, e["nhan"], e["x"], e["y"] + r + 84, 38, XAM, MO, "m", a * kep((u - .4) / .4))
    nguon(k, e, e["x"], e["y"] + r + 108, a * kep((u - .7) / .4))
def tua(k, e, x, y, u, a):
    if e.get("nhan"): chu(k, e["nhan"], x, y + (1 - ra5(u / .5)) * 24, co_vua(e["nhan"], 46, e.get("rong", 900)), a=a * kep(u / .3)); g = ra5((u - .15) / .5); hcn(k, x, y + 20, 90 * g, 6, DO, 3, a)
def cot(k, e, u, a, t):
    W, H = e.get("rong", 900), e.get("cao", 520); x0, y1 = e["x"] - W / 2, e["y"] + H / 2; ds = e["ds"]; mx = max(v for _, v in ds); n = len(ds); b = W / n; tua(k, e, x0, e["y"] - H / 2 - 50, u, a); hcn(k, x0, y1, W * ra5(u / .5), 3, "#FFFFFF", 0, .4 * a)
    for i, (ten, v) in enumerate(ds):
        q = ra5((u - .25 - i * .1) / .9); h = (H - 60) * v / mx * q; nh = i == e.get("nhan_cot", max(range(n), key=lambda j: ds[j][1])); cx = x0 + b * (i + .5); hcn(k, cx - b * .3, y1 - h, b * .6, h, DO if nh else "#8A9099", 8, a)
        chu(k, vn(v * q, e.get("le", 0)) + e.get("don_vi", ""), cx, y1 - h - 16, 40, neo="m", a=a * kep(q * 3)); chu(k, ten, cx, y1 + 52, co_vua(ten, 32, b * .94, MO), TRANG if nh else XAM, MO, "m", a * kep(q * 2))
    nguon(k, e, e["x"], y1 + 84, a * kep((u - .9) / .4))
def so_sanh(k, e, u, a, t):
    W = e.get("rong", 1100); x0, y = e["x"] - W / 2, e["y"]; mx = max(e["trai"]["so"], e["phai"]["so"]); tua(k, e, x0, y - 170, u, a)
    for i, (q, c) in enumerate(((e["trai"], "#8A9099"), (e["phai"], DO))):
        v = ra5((u - .3 - i * .45) / 1.0); yy = y - 80 + i * 140; w = (W - 230) * q["so"] / mx * v; chu(k, q["ten"], x0, yy, co_vua(q["ten"], 34, W, MO), TRANG if i else XAM, MO, a=a * kep(v * 3)); hcn(k, x0, yy + 20, W - 230, 56, "#FFFFFF", 10, .09 * a); hcn(k, x0, yy + 20, w, 56, c, 10, a)
        chu(k, vn(q["so"] * v, e.get("le", 0)) + e.get("don_vi", ""), x0 + max(w, 1) + 20, yy + 20 + 28 + cao_hoa(52) / 2, 52, a=a * kep(v * 3))
    nguon(k, e, e["x"], y + 176, a * kep((u - 1.2) / .4))
def duong(k, e, u, a, t):
    W, H = e.get("rong", 1000), e.get("cao", 460); x0, y1 = e["x"] - W / 2, e["y"] + H / 2; ds = e["ds"]; vs = [v for _, v in ds]; lo, hi = min(0, min(vs)), max(vs); P = np.array([[x0 + W * i / (len(ds) - 1), y1 - (H - 70) * (v - lo) / (hi - lo)] for i, v in enumerate(vs)]); tua(k, e, x0, e["y"] - H / 2 - 50, u, a)
    for j in range(4): hcn(k, x0, y1 - (H - 70) * j / 3, W * ra5(u / .6), 2, "#FFFFFF", 0, (.4 if j == 0 else .13) * a)
    v = em((u - .3) / 1.5); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; z = np.linspace(0, d[-1] * v, 300); q = np.stack([np.interp(z, d, P[:, i]) for i in (0, 1)], 1); g = np.zeros(k.shape[:2], np.uint8)
    if v > 0:
        f = g.copy(); cv2.fillPoly(f, [np.round(np.r_[q, [[q[-1, 0], y1], [q[0, 0], y1]]] * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); yy = np.clip(1 - (np.arange(k.shape[0]) - (y1 - H)) / H, 0, 1)[:, None]; chong(k, to((f / 255. * yy * .38).astype(np.float32), DO), 0, 0, a)
        cv2.polylines(g, [np.round(q * 16).astype(np.int32)], False, 255, 7, cv2.LINE_AA, 4); chong(k, to(g.astype(np.float32) / 255, DO), 0, 0, a)
    for i, (ten, s) in enumerate(ds):
        h = kep((d[-1] * v - d[i] + 40) / 40) * (v > 0); r = 11 * lo_xo(h) if h > .02 else 0
        if r > 1: hcn(k, P[i, 0] - r, P[i, 1] - r, 2 * r, 2 * r, TRANG, r, a); chu(k, vn(s, e.get("le", 0)) + e.get("don_vi", ""), P[i, 0], P[i, 1] - 28, 36, neo="m", a=a * h)
        chu(k, ten, P[i, 0], y1 + 48, 28, XAM, MO, "m", a * kep((u - .2) / .4))
    nguon(k, e, e["x"], y1 + 76, a * kep((u - 1.2) / .4))
def danh_sach(k, e, u, a, t):
    x, y = e["x"], e["y"]; ds = e["ds"]; b = e.get("buoc", 104); moc = e.get("moc") or [e.get("t0", 0) + .4 + i * .8 for i in range(len(ds))]; co = e.get("co", 50); yy = y - b * (len(ds) - 1) / 2; dang = max([i for i, m in enumerate(moc) if t >= m], default=-1)
    if e.get("tua"): tua(k, dict(nhan=e["tua"], rong=e.get("rong", 1000)), x, yy - 118, u, a)
    for i, s in enumerate(ds):
        v = ra5((t - moc[i]) / .5)
        if v <= 0: continue
        sg = em((t - moc[i]) / .2) * (1 - em((t - moc[i+1]) / .25) if i + 1 < len(ds) else 1); X = x - (1 - v) * 60; Y = yy + i * b; hcn(k, X, Y - 32, 64, 64, DO if sg > .5 else "#5B616B", 32, a * v); chu(k, str(i + 1), X + 32, Y + cao_hoa(34) / 2, 34, neo="m", a=a * v); chu(k, s, X + 92, Y + cao_hoa(co) / 2, co_vua(s, co, e.get("rong", 1000) - 92), mau(XAM) * (1 - sg) + mau(TRANG) * sg, a=a * v)
def the_so(k, e, u, a, t):
    ds = e["ds"]; w = e.get("rong", 330); g = 28; h = 210; x = e["x"] - (len(ds) * w + (len(ds) - 1) * g) / 2
    for i, (s, ten) in enumerate(ds):
        v = ra5((u - i * .12) / .6); X = x + i * (w + g); Y = e["y"] - h / 2 + (1 - v) * 70; hcn(k, X, Y, w, h, "#121317", 18, .86 * a * v); hcn(k, X, Y + 24, 6, (h - 48) * ra5((u - .25 - i * .12) / .5), DO, 3, a); co = co_vua(s, 84, w - 60); chu(k, s, X + 34, Y + 108, co, a=a * v); chu(k, ten, X + 34, Y + 164, co_vua(ten, 30, w - 60, MO), XAM, MO, a=a * v)
    nguon(k, e, e["x"], e["y"] + h / 2 + 26, a * kep((u - .8) / .4))
def logo(k, e, u, a, t):
    im = anh(e["anh"], e.get("rong", 700)); h, w = im.shape[:2]; v = ra5((u - .15) / .8); s = .9 + .1 * ra5(u / 1.2) + .012 * u; q = im.copy(); xx = np.arange(w, dtype=np.float32); q *= np.clip((w * 1.25 * v - xx) / (w * .25), 0, 1)[None, :, None]
    g = (u - 1.0) / .8
    if 0 < g < 1: yy, x2 = np.mgrid[0:h, 0:w].astype(np.float32); z = np.exp(-((x2 + yy * .4 - (w + h) * 1.3 * em(g) + w * .15) / (w * .06))**2); q[..., :3] += (q[..., 3:] - q[..., :3]) * z[..., None] * .8
    q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR); chong(k, q, e["x"] - q.shape[1] / 2, e["y"] - q.shape[0] / 2, a); z = ra5((u - .5) / .7); hcn(k, e["x"] - w * .3 * z, e["y"] + h / 2 + 44, w * .6 * z, 5, DO, 2, a)
def chuyen(k, e, u, a, t):                                   # 3 dải xiên quét kín rồi mở: mối cắt nằm ở giữa
    H, W = k.shape[:2]; D = e.get("t1", 1) - e.get("t0", 0); xt = .28 * H
    for i, c in enumerate((e.get("mau2", DEN), "#FFFFFF", e.get("mau", DO))):
        l = .055 * (i if i < 3 else 0); vao = em((u / D - l) / .36); ra = em((u / D - .60 + l) / .36); A, B = -xt + (W + 2 * xt) * ra, -xt + (W + 2 * xt) * vao
        if B - A > 1: g = np.zeros((H, W), np.uint8); cv2.fillPoly(g, [np.int32([[A + xt / 2, 0], [B + xt / 2, 0], [B - xt / 2, H], [A - xt / 2, H]])], 255, cv2.LINE_AA); chong(k, to(g.astype(np.float32) / 255, c), 0, 0)
def nen(k, e, u, a, t):
    H, W = k.shape[:2]; y, x = np.mgrid[0:H:4, 0:W:4].astype(np.float32); d1 = np.hypot(x - W * (.75 + .1 * math.sin(t * .5)), y - H * (.25 + .1 * math.cos(t * .4))) / W; d2 = np.hypot(x - W * .15, y - H * .95) / W; c = mau(e.get("mau2", "#0C0D10")) + np.exp(-(d1 / .38)**2)[..., None] * mau(e.get("mau", DO)) * .42 + np.exp(-(d2 / .4)**2)[..., None] * .07
    v = np.clip(1 - np.abs(((x + y * .5 + t * 40) % 260) - 130) / 3, 0, 1)[..., None] * .025; o = cv2.resize(c + v, (W, H)); o += np.random.default_rng(1).normal(0, .004, (H, W, 1)); chong(k, np.dstack([o, np.ones((H, W))]).astype(np.float32), 0, 0, a)
LOAI = {f.__name__: f for f in (so_dem, vong, cot, so_sanh, duong, danh_sach, the_so, logo, chuyen, nen)}
def ve(spec, t):
    W, H = spec["W"], spec["H"]; k = khung(W, H)
    for e in spec["lop"]:
        t0, t1 = e.get("t0", 0), e.get("t1", spec["dai"] + 1)
        if e["loai"] not in LOAI: raise SystemExit(f"Không có loại '{e['loai']}'. Có: {', '.join(LOAI)}")
        if not t0 <= t <= t1: continue
        e = {"x": W / 2, "y": H / 2, **e}; kin = e["loai"] in ("chuyen", "nen"); g = k if kin else khung(W, H); LOAI[e["loai"]](g, e, t - t0, 1. if kin else 1 - vao3((t - t1 + .35) / .35), t)
        if not kin: chong(k, bong(g, 12, .5) if e.get("bong", True) else g, 0, 0)
    return k
if __name__ == "__main__": chinh(__file__, __doc__, ve)
