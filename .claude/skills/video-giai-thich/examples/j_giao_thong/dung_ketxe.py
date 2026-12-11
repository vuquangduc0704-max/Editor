"""SAO Ở THỦ ĐỨC SÁNG NÀO ĐI LÀM CŨNG KẸT XE? — kịch bản Google Doc của anh (11/12/2026). 9:16, 1080x1920, 30 fps.

Kết hợp các skill đã học (video-giai-thich):
  - Mở/kết: màn hình chia đôi HÔM QUA / HÔM NAY vẽ vector (đồng hồ lệch 10 phút, 2 xe máy dừng sau xe buýt, đèn đỏ) — canh_vector.py.
  - Bản đồ 2D + 3D: ảnh vệ tinh thật Esri/Maxar, đường OSM thật (Quốc lộ 13 → cầu Bình Triệu 2 → Hàng Xanh; Phạm Văn Đồng → giao lộ Phan Văn Trị),
    chấm xe ra khỏi hẻm rồi dồn về trục lớn (đường đi tính trên mạng đường OSM), hàng xe dài dần ở đoạn hẹp, nhà OSM mọc khối 3D, ghim, đường đi xanh kiểu ứng dụng bản đồ.
  - Cảnh 'Ví dụ minh họa': mô phỏng chu kỳ đèn 40 xe tới / 30 xe qua, bộ đếm xe còn chờ 10 → 20 → 30 (số chỉ minh hoạ, đúng như kịch bản ghi).
  - Chữ kiểu H (kicker cam + tiêu đề serif đậm từ khoá cam), phụ đề kiểu G (trắng viền đen, tối đa 2 dòng), chip, con dấu.
Dữ liệu: © OpenStreetMap (ODbL). Ảnh vệ tinh © Esri, Maxar.
Nguồn tham khảo của kịch bản: Tuổi Trẻ (các điểm thắt trên Quốc lộ 13), Thanh Niên (dòng xe buổi sáng trên Phạm Văn Đồng).
"""
import json, math, os, sys
from functools import lru_cache
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")
sys.path.insert(0, SKILL)
D = Path(__file__).parent
sys.path.insert(0, str(D))
import numpy as np, cv2
from PIL import Image, ImageDraw
import canh_vector as V

DATA = D / "data"
W, H = 1080, 1920
CAM_ = (255, 106, 26); TIM = (150, 80, 230); XANH_DD = (66, 133, 244); DO = (226, 50, 44); VANG = (255, 214, 40); TRANG = (255, 255, 255)
XANH_LA = (40, 190, 90)
TROI = (200, 214, 232)
BT2 = (106.7132, 10.8209)          # cầu Bình Triệu 2
HX = (106.7113, 10.8016)           # ngã tư Hàng Xanh
TD = (106.7330, 10.8420)           # Thủ Đức (Hiệp Bình) — tâm cảnh nhìn từ trên cao


# ---------------------------------------------------------------- mốc lời đọc
@lru_cache(1)
def MOC(): return json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
def _cau(i): return next(c for c in MOC()["cau"] if c["id"] == i)
def ts(i): return _cau(i)["s"]
def te(i): return _cau(i)["e"]


def t_tu(i, w, lan=1):
    k = 0
    for s, e, x in _cau(i)["tu"]:
        if x.strip(",.?!:;“”\"…").lower().startswith(w.lower()):
            k += 1
            if k == lan: return s
    return ts(i)


def cl(u): return min(max(u, 0.0), 1.0)
def ez(u): u = cl(u); return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- dữ liệu (nạp lười trong từng tiến trình)
def _cum(c):
    k = math.cos(math.radians(10.83))
    d = [0.0]
    for a, b in zip(c, c[1:]): d.append(d[-1] + math.hypot((a[0] - b[0]) * k, a[1] - b[1]) * 111320)
    return np.array(d)


def diem_tai(c, cum, s):
    s = min(max(s, 0), cum[-1]); i = int(np.searchsorted(cum, s)); i = min(max(i, 1), len(c) - 1)
    f = (s - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
    return (c[i - 1][0] + (c[i][0] - c[i - 1][0]) * f, c[i - 1][1] + (c[i][1] - c[i - 1][1]) * f)


_S = None
def S():
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import bando as B, ban_do_duong as BD, lop_chu as L, phong_cach_giai_ma as G, phong_cach_ban_do as PB
        tu = json.loads((DATA / "tuyen.json").read_text(encoding="utf-8"))
        nv = B.NenVeTinh(kieu="sang")
        nv.chuan_bi([(13, (106.66, 10.78, 106.80, 10.90)), (15, (106.68, 10.79, 106.775, 10.875)),
                     (17, (106.704, 10.798, 106.728, 10.862)), (17, (106.689, 10.814, 106.732, 10.836))])
        ql = [tuple(p) for p in tu["ql13"]]; pv = [tuple(p) for p in tu["pvd"]]
        GL = tuple(tu["GL"])
        cq, cp = _cum(ql), _cum(pv)
        sB = cq[int(np.argmin([abs(p[1] - 10.8262) + abs(p[0] - 106.7136) for p in ql]))]     # điểm thắt: đầu cầu Bình Triệu
        hem = [([tuple(p) for p in h["duong"]], h["toi"]) for h in tu["hem"]]
        hem = [(c, toi, _cum(c)) for c, toi in hem]
        nhap = [[tuple(p) for p in c] for c in tu["nhap"]]
        chon = []
        for c in sorted(nhap, key=lambda c: -c[-1][1]):
            if 10.832 < c[-1][1] < 10.849 and all(abs(c[-1][1] - d[-1][1]) > 0.0012 for d in chon): chon.append(c)
        nhap = [(c, _cum(c)) for c in chon[:5]]
        pvt = [[tuple(p) for p in c] for c in tu["pvt"]]
        # nhà 3D quanh đầu cầu Bình Triệu và giao lộ Phan Văn Trị
        du = BD.tai_osm((106.675, 10.795, 106.775, 10.875), DATA, chia=9)
        N = du["nodes"]; tc = lambda w: [(N[i][0], N[i][1]) for i in w["nd"] if i in N]
        TAM = [(106.7145, 10.8285), GL]
        X, Y, off, hm, vung, cen = [], [], [0], [], [], []
        for w in du["ways"]:
            t = w["tags"]
            if "building" not in t or w["nd"][0] != w["nd"][-1]: continue
            c = tc(w)
            if len(c) < 4: continue
            lo = float(np.mean([p[0] for p in c[:-1]])); la = float(np.mean([p[1] for p in c[:-1]]))
            vv = [k for k, P in enumerate(TAM) if abs(lo - P[0]) < 0.0065 and abs(la - P[1]) < 0.0065]
            if not vv: continue
            for p in c[:-1]:
                x, y = B.wpx(p[0], p[1], 20); X.append(x); Y.append(y)
            off.append(len(X))
            try: lv = float(t.get("building:levels", "nan"))
            except ValueError: lv = float("nan")
            r = (int(w["id"]) * 2654435761 % 1000) / 1000
            hm.append(lv * 3.3 if lv == lv else 6.5 + 12 * r ** 1.6); vung.append(vv[0]); cen.append((lo, la))
        cen = np.array(cen); k = math.cos(math.radians(10.83))
        dist = [np.hypot((cen[:, 0] - P[0]) * k, cen[:, 1] - P[1]) * 111320 for P in TAM]
        print("  nha 3D:", len(hm), " hem:", len(hem), " nhap:", len(nhap), flush=True)
        _S = dict(B=B, L=L, G=G, PB=PB, nv=nv, ql=ql, pv=pv, cq=cq, cp=cp, sB=sB, GL=GL, hem=hem, nhap=nhap, pvt=pvt,
                  X=np.array(X), Y=np.array(Y), off=np.array(off), h=np.array(hm), vung=np.array(vung), dist=dist, cache={})
    return _S


def obj(k, fn):
    c = S()["cache"]
    if k not in c: c[k] = fn()
    return c[k]


def dan(fr, im, x, y, a=1.0, s=1.0, neo="cc"): return S()["L"].dan(fr, im, x, y, a=a, s=s, neo=neo)


def pop(fr, im, x, y, t, dai=99.0, neo="cc", s0=0.6):
    if t < 0 or t > dai + 0.25: return fr
    L = S()["L"]; a = cl(t / 0.15) * (1 - cl((t - dai) / 0.25)); s = s0 + (1 - s0) * L.back(cl(t / 0.38))
    return dan(fr, im, x, y, a=a, s=s, neo=neo)


def chip(txt, mau=CAM_, dac=True, co=30):
    return obj(("chip", txt, mau, dac, co), lambda: S()["G"].Chip(txt, mau, dac, co)).im


def dau(txt, mau=DO, goc=-9, co=60):
    return obj(("dau", txt, mau, goc, co), lambda: S()["G"].ConDau(txt, mau, co, goc))


def nhan(txt, co=34, mau=(32, 36, 46)):
    L = S()["L"]; return obj(("nh", txt, co, mau), lambda: L.np_rgba(L.bong(L.chu_anh(txt, L.F_DEN, co, mau, vien=6, mau_vien=(255, 255, 255)), 6, 0.35, 3)))


def bien(txt, nen=(16, 120, 70)):
    def mk():
        L = S()["L"]; c = L.chu_anh(txt, L.F_DEN, 38, TRANG); w, h = c.width + 56, c.height + 34
        im = Image.new("RGBA", (w + 8, h + 8)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, w + 3, h + 3), 12, fill=nen + (255,), outline=(255, 255, 255, 255), width=5); im.alpha_composite(c, (32, 21))
        return L.np_rgba(L.bong(im, 10, 0.5, 6))
    return obj(("bien", txt, nen), mk)


# ---------------------------------------------------------------- tiêu đề kiểu H trên dải tối
@lru_cache(1)
def _dai_toi():
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    return np.clip(1 - yy / 760, 0, 1) ** 1.4


def dai_toi(fr, a=1.0):
    k = _dai_toi() * 0.82 * a
    return fr * (1 - k) + np.array((10, 12, 18), np.float32) * k


def tieu_de(fr, t, kicker, dong, a=1.0, y=300):
    if t < 0 or a <= 0: return fr
    G = S()["G"]
    k = obj(("kk", kicker), lambda: G.Kicker(kicker, y=y)); td = obj(("td", tuple(dong)), lambda: G.TieuDeSerif(list(dong), y=y + 44, co=80))
    fr = k.ve(fr, t, a); return td.ve(fr, t - 0.15, a)


# ---------------------------------------------------------------- ghim kiểu ứng dụng bản đồ
def _anh_ghim(mau, icon):
    L = S()["L"]; w, h = 96, 132
    im = Image.new("RGBA", (w + 24, h + 28)); d = ImageDraw.Draw(im); ox, oy = 12, 6
    d.ellipse((ox + w / 2 - 18, oy + h - 4, ox + w / 2 + 18, oy + h + 9), fill=(0, 0, 0, 80))
    d.ellipse((ox, oy, ox + w, oy + w), fill=mau + (255,)); d.polygon([(ox + 9, oy + w * 0.66), (ox + w - 9, oy + w * 0.66), (ox + w / 2, oy + h)], fill=mau + (255,))
    toi = tuple(int(c * 0.72) for c in mau); d.ellipse((ox, oy, ox + w, oy + w), outline=toi + (255,), width=3)
    cx, cy = ox + w / 2, oy + w / 2; Wt = (255, 255, 255, 255)
    if icon == "nha":
        d.polygon([(cx - 24, cy), (cx, cy - 22), (cx + 24, cy)], fill=Wt); d.rectangle((cx - 16, cy, cx + 16, cy + 20), fill=Wt)
    elif icon == "co":
        d.line([(cx - 14, cy - 24), (cx - 14, cy + 24)], fill=Wt, width=5); d.polygon([(cx - 12, cy - 24), (cx + 22, cy - 14), (cx - 12, cy - 4)], fill=Wt)
    elif icon == "hoi":
        d.text((cx, cy + 2), "?", font=L.font(L.F_DEN, 56), fill=Wt, anchor="mm")
    else:
        d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=toi + (255,))
    return L.np_rgba(im)


def ghim(fr, x, y, t, mau, icon="cham", s=1.0):
    if t < 0: return fr
    L = S()["L"]; im = obj(("ghim", mau, icon), lambda: _anh_ghim(mau, icon))
    roi = (1 - L.back(t / 0.45)) * 170 if t < 0.45 else 0
    return dan(fr, im, x, y - roi, a=cl(t / 0.15), s=s * (0.85 + 0.15 * L.back(t / 0.45)), neo="bc")


def nguon_ban_do():
    L = S()["L"]; return obj("ngbd", lambda: L.np_rgba(L.chu_anh("Ảnh vệ tinh © Esri, Maxar · Bản đồ © OpenStreetMap", L.F_DAM, 20, (60, 64, 74), vien=3, mau_vien=(255, 255, 255))))


# ---------------------------------------------------------------- nhà 3D
def ve_nha_3d(fr, kh, nang):
    s = S(); X, Y, off = s["X"], s["Y"], s["off"]
    if len(off) < 2: return fr
    from bando import FW, FH
    dx = (X - kh._x0) * kh._r * kh.k; dy = (Y - kh._y0) * kh._r * kh.k
    F = np.stack([FW / 2 + dx * kh._c - dy * kh._s, FH / 2 + dx * kh._s + dy * kh._c], 1)
    ci = off[:-1]; n = np.diff(off)
    fx = np.add.reduceat(F[:, 0], ci) / n; fy = np.add.reduceat(F[:, 1], ci) / n
    trong = (fx > -60) & (fx < FW + 60) & (fy > -60) & (fy < FH + 60)
    he = nang(np.arange(len(n))); trong &= he > 0.02
    ids = np.nonzero(trong)[0]
    if len(ids) == 0: return fr
    mv = lambda P: cv2.perspectiveTransform(P.reshape(-1, 1, 2).astype(np.float64), kh.M).reshape(-1, 2)
    Sx = mv(F); Cc = mv(np.stack([fx[ids], fy[ids]], 1)); C2 = mv(np.stack([fx[ids] + 1 / kh.cam.mpp, fy[ids]], 1))
    ppm = np.hypot(*(C2 - Cc).T) * (0.18 + 1.05 * kh.cam.nghieng)
    hs = s["h"][ids] * he[ids] * ppm
    chan = mv(np.array([[FW / 2, 0.0]]))[0, 1] + 60
    ok = (Cc[:, 1] > max(-200, chan)) & (Cc[:, 1] < H + 400) & (Cc[:, 0] > -200) & (Cc[:, 0] < W + 200) & (hs > 0.3)
    ids, Cc, hs = ids[ok], Cc[ok], hs[ok]
    troi = np.array(TROI, np.float32)
    for j in np.argsort(Cc[:, 1]):
        i = ids[j]; b = Sx[off[i]:off[i + 1]]; h = hs[j]; top = b - [0, h]; m = len(b)
        mai = np.array((238, 236, 230), np.float32)
        mu = cl((Cc[j, 1] - 120) / 700) if kh.cam.nghieng > 0.05 else 1.0
        mai = mai * (0.55 + 0.45 * mu) + troi * (0.45 - 0.45 * mu)
        for e in range(m):
            p0, p1 = b[e], b[(e + 1) % m]
            q = np.array([p0, p1, top[(e + 1) % m], top[e]])
            sang = 0.62 + 0.22 * math.cos(math.atan2(p1[1] - p0[1], p1[0] - p0[0]) - 0.6)
            cv2.fillPoly(fr, [np.round(q * 4).astype(np.int32)], tuple(float(c) * sang for c in mai), cv2.LINE_AA, shift=2)
        cv2.fillPoly(fr, [np.round(top * 4).astype(np.int32)], tuple(float(c) for c in mai), cv2.LINE_AA, shift=2)
        if h > 4: cv2.polylines(fr, [np.round(top * 4).astype(np.int32)], True, tuple(float(c) * 0.78 for c in mai), 1, cv2.LINE_AA, shift=2)
    return fr


def song_nha(t):
    s = S(); vung, dist = s["vung"], s["dist"]
    moc = {0: (t_tu("q3", "tới") - 0.4, ts("p1") + 0.6), 1: (t_tu("p3", "tới") - 0.6, ts("d1") + 0.3)}
    def nang(idx):
        out = np.zeros(len(idx))
        for v, (t0, t1) in moc.items():
            m = vung[idx] == v
            if not m.any(): continue
            d = dist[v][idx[m]]
            up = np.clip((t - t0 - d / 900) / 0.9, 0, 1); dn = np.clip((t1 - t) / 0.8, 0, 1)
            out[m] = (up * up * (3 - 2 * up)) * dn
        return out
    return nang


# ---------------------------------------------------------------- camera bản đồ
def huong_len(a, b):
    """xoay (độ) để hướng a → b chỉ lên trên màn hình."""
    k = math.cos(math.radians(a[1])); de = (b[0] - a[0]) * k; ds = -(b[1] - a[1])
    return -90 - math.degrees(math.atan2(ds, de))


def camera(t):
    s = S(); C = s["B"].Cam; ql, cq, pv, cp, sB = s["ql"], s["cq"], s["pv"], s["cp"], s["sB"]
    tg, tq, tp = ts("g1") - 0.3, ts("q1") - 0.3, ts("p1") - 0.3
    xq = huong_len(diem_tai(ql, cq, sB - 2600), diem_tai(ql, cq, sB))
    xp = huong_len(pv[0], pv[-1])
    TQ = C(TD[0] - 0.004, TD[1] - 0.002, 5.0, 0.12, 0, cy=0.56)
    if t < tq:                                               # nhìn từ trên cao: thu từ gần ra xa
        u = ez((t - tg) / 2.4)
        return C.tron(C(106.733, 10.842, 3.0, 0.0, 0, cy=0.55), TQ, u), 0
    if t < tp:                                               # bay dọc Quốc lộ 13 về phía cầu
        u0 = ez((t - tq) / 1.8)
        prog = cl((t - tq) / max(1.0, te("q3") - tq))
        p = diem_tai(ql, cq, sB - 3200 + 2700 * ez(prog))
        if t > te("q3"):                                     # q4: lùi lên cao thấy cả hàng xe tới cầu
            v = ez((t - te("q3")) / 1.6); p0 = diem_tai(ql, cq, sB - 500); p1 = diem_tai(ql, cq, sB - 900)
            c = C.tron(C(p0[0], p0[1], 1.25, 0.5, xq, cy=0.58), C(p1[0], p1[1], 2.6, 0.34, xq, cy=0.5), v)
            return c, 1
        c = C(p[0], p[1], 1.25 + 0.15 * (1 - prog), 0.5, xq, cy=0.58)
        return C.tron(TQ, c, u0), 1
    # Phạm Văn Đồng → giao lộ Phan Văn Trị
    u0 = ez((t - tp) / 1.8)
    prog = cl((t - ts("p2")) / max(1.0, t_tu("p3", "tới") - ts("p2")))
    p = diem_tai(pv, cp, cp[-1] * (0.15 + 0.68 * ez(prog)))
    c = C(p[0], p[1], 1.5, 0.48, xp, cy=0.58)
    if t > t_tu("p3", "tới"):
        v = ez((t - t_tu("p3", "tới")) / 1.6); gl = s["GL"]; q = diem_tai(pv, cp, cp[-1] - 260)
        c = C.tron(c, C((gl[0] + q[0]) / 2, (gl[1] + q[1]) / 2, 0.95, 0.5, xp + 12 * ez((t - ts("p4")) / 3), cy=0.6), v)
    if t < ts("p2"):
        q0 = diem_tai(pv, cp, cp[-1] * 0.15)
        c0 = C(q0[0], q0[1], 3.2, 0.32, xp, cy=0.55)
        cq_ = diem_tai(ql, cq, sB - 900)
        return C.tron(C(cq_[0], cq_[1], 2.6, 0.34, xq, cy=0.5), c0, u0), 1
    return c, 1


# ---------------------------------------------------------------- chấm xe
def cham(flat, kh, ll, mau, r=6, vien=True):
    x, y = kh.flat(*ll)
    if not (-20 < x < 1720 and -20 < y < 2720): return flat
    rr = r
    if vien: cv2.circle(flat, (int(x), int(y)), rr + 3, (20, 22, 30) if mau == (255, 255, 255) else (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(flat, (int(x), int(y)), rr, mau, -1, cv2.LINE_AA)
    return flat


def xe_hem(flat, kh, t):
    """Chấm xe rời hẻm rồi dồn về trục lớn (g2–g3)."""
    s = S(); t0 = ts("g2") - 0.1; t1 = te("g3") + 0.6
    rng = np.random.default_rng(11)
    for k, (c, toi, cum) in enumerate(s["hem"]):
        st = t0 + rng.random() * 1.6; dur = (t1 - st) * (0.75 + 0.5 * rng.random())
        if t < st: continue
        f = (t - st) / dur
        if t < ts("g3"): f *= 0.5                                         # g2: mới chạy trong hẻm
        ss = cum[-1] * min(1.0, f)
        if f > 1: ss = cum[-1]
        mau = CAM_ if toi == "ql13" else TIM
        for tail in (3, 2, 1):
            p = diem_tai(c, cum, ss - tail * 40)
            x, y = kh.flat(*p); cv2.circle(flat, (int(x), int(y)), 3 + tail, tuple(c_ * 0.6 + 100 for c_ in mau), -1, cv2.LINE_AA)
        flat = cham(flat, kh, diem_tai(c, cum, ss), mau, 8)
    return flat


def hang_xe_tuyen(c, cum, sB, t, t_bat, Q, n=70, toc=13.0, mau_chay=(255, 255, 255), mau_ket=DO, cach=26.0):
    """Xe chạy dọc tuyến tới điểm thắt sB; hàng chờ dài Q(t) mét. Trả list (lon, lat, màu)."""
    out = []
    for i in range(n):
        s_free = sB - n * cach - 500 + (t - t_bat) * toc + i * cach
        if s_free < 0: continue
        duoi = sB - Q
        if s_free > duoi:
            s = duoi + (s_free - duoi) * 0.13
            s = min(s, sB - 4)
            mau = mau_ket
        else:
            s, mau = s_free, mau_chay
        out.append((diem_tai(c, cum, s), mau))
    return out


# ---------------------------------------------------------------- khung bản đồ
def khung_ban_do(t):
    s = S(); B = s["B"]; L = s["L"]; G = s["G"]
    cam, lam = camera(t); kh = B.Khung(cam)
    flat = B.ve_nen_phang(s["nv"], kh)
    ql, cq, pv, cp, sB, GL = s["ql"], s["cq"], s["pv"], s["cp"], s["sB"], s["GL"]
    P = lambda ll: kh.chieu(*ll)
    # --- trục lớn phát sáng (g3)
    if ts("g3") - 0.2 < t < ts("q1"):
        aq = ez((t - t_tu("g3", "quốc") + 0.2) / 0.5); ap = ez((t - t_tu("g3", "phạm") + 0.2) / 0.5)
        flat = B.duong_sang(flat, kh, ql, CAM_, u=1, day=12, a=aq, glow=12)
        flat = B.duong_sang(flat, kh, pv, TIM, u=1, day=12, a=ap, glow=12)
    if ts("g2") - 0.3 < t < ts("q1") - 0.1:
        flat = xe_hem(flat, kh, t)
    # --- Quốc lộ 13
    if ts("q1") - 0.3 <= t < ts("p1") + 0.6:
        a = 1 - ez((t - ts("p1")) / 0.5)
        flat = B.duong_sang(flat, kh, ql, XANH_DD, u=ez((t - ts("q1") + 0.2) / 1.6), day=14, a=a, glow=8)
        # đoạn hẹp đầu cầu
        if t > t_tu("q3", "đoạn") - 0.2:
            seg = [diem_tai(ql, cq, x) for x in np.linspace(sB - 160, sB + 140, 12)]
            flat = B.duong_sang(flat, kh, seg, DO, u=1, day=20, a=ez((t - t_tu("q3", "đoạn") + 0.2) / 0.4) * a, glow=16)
        # xe nhập vào ở giao lộ (q2)
        if t > t_tu("q2", "giao") - 0.3:
            for k, (c, cum) in enumerate(s["nhap"]):
                for j in range(6):
                    f = ((t - t_tu("q2", "giao") - 0.15 * k) * 0.35 + j / 6) % 1.0
                    if t - t_tu("q2", "giao") - 0.15 * k < 0: continue
                    flat = cham(flat, kh, diem_tai(c, cum, cum[-1] * f), (90, 200, 120), 5)
        Q = 60 + 1500 * ez((t - t_tu("q3", "xe") + 0.2) / (te("q4") - t_tu("q3", "xe")))
        for ll, m in hang_xe_tuyen(ql, cq, sB, t, ts("q1"), Q, n=110, toc=30, cach=30):
            flat = cham(flat, kh, ll, m, 10 if m == DO else 8)
    # --- Phạm Văn Đồng
    if ts("p1") - 0.3 <= t:
        flat = B.duong_sang(flat, kh, pv, TIM, u=1, day=12, a=ez((t - ts("p1") + 0.3) / 0.5) * (1 - ez((t - ts("p2")) / 0.4)), glow=12)
        if t > ts("p2") - 0.2:
            flat = B.duong_sang(flat, kh, pv, XANH_DD, u=ez((t - ts("p2") + 0.1) / 1.6), day=14, a=1, glow=8)
        if t > t_tu("p3", "phan") - 0.3:
            for c in s["pvt"]: flat = B.duong_sang(flat, kh, c, VANG, u=1, day=10, a=ez((t - t_tu("p3", "phan") + 0.3) / 0.5), glow=10)
        if t > t_tu("p3", "xe", 2) - 0.4:                    # xe từ Phan Văn Trị nhập vào
            for k, c in enumerate(s["pvt"][:4]):
                cum = _cum(c); end_gl = math.hypot(c[0][0] - GL[0], c[0][1] - GL[1]) < math.hypot(c[-1][0] - GL[0], c[-1][1] - GL[1])
                cc = c[::-1] if end_gl else c; cum = _cum(cc)
                for j in range(7):
                    f = ((t - t_tu("p3", "xe", 2)) * 0.3 + j / 7) % 1.0
                    flat = cham(flat, kh, diem_tai(cc, cum, cum[-1] * (0.4 + 0.6 * f)), (250, 190, 40), 5)
        Q = 40 + 650 * ez((t - t_tu("p3", "dòng") + 0.2) / (te("p4") - t_tu("p3", "dòng")))
        cho = hang_xe_tuyen(pv, cp, cp[-1] - 18, t, ts("p1"), Q, n=90, toc=26, mau_chay=(255, 255, 255), mau_ket=DO, cach=40)
        for ll, m in cho: flat = cham(flat, kh, ll, m, 10 if m == DO else 8)
    fr = B.chieu_man(flat, kh, TROI)
    if lam > 0: fr = ve_nha_3d(fr, kh, song_nha(t))
    # --- nhãn, ghim, biển
    if ts("g3") - 0.2 < t < ts("q1") - 0.1:
        x, y = P(diem_tai(ql, cq, sB - 2200)); fr = pop(fr, bien("QUỐC LỘ 13", (200, 80, 20)), x + 110, y, t - t_tu("g3", "quốc"), 99)
        x, y = P(diem_tai(pv, cp, cp[-1] * 0.08)); fr = pop(fr, bien("PHẠM VĂN ĐỒNG", (110, 60, 190)), min(W - 230, x + 120), y + 70, t - t_tu("g3", "phạm"), 99)
        fr = pop(fr, chip("MỖI NGƯỜI MỘT NGẢ", (40, 44, 60), True, 32), W / 2, 1290, t - t_tu("g2", "mỗi"), ts("g3") - t_tu("g2", "mỗi"))
        fr = pop(fr, chip("CÙNG GIỜ · CÙNG HƯỚNG", CAM_, True, 34), W / 2, 1290, t - t_tu("g3", "giờ"), 99)
        x, y = P(TD); fr = pop(fr, nhan("THỦ ĐỨC", 40), x + 60, y - 160, t - ts("g1"), ts("g2") - ts("g1") + 0.5)
    if ts("q1") - 0.2 < t < ts("p1"):
        x, y = P(diem_tai(ql, cq, sB))
        if y > 640: fr = pop(fr, bien("CẦU BÌNH TRIỆU 2"), x, y - 80, t - ts("q1") - 0.6, 99)
        if t < te("q1") + 0.3:
            fr = pop(fr, chip("THỦ ĐỨC – HÀNG XANH", XANH_DD, True, 34), W / 2, 1290, t - t_tu("q1", "hàng"), te("q1") - t_tu("q1", "hàng") + 0.3)
        if t > t_tu("q2", "giao") - 0.1:
            for k, (c, cum) in enumerate(s["nhap"]):
                x, y = P(c[-1])
                if 420 < y < 1360 and 0 < x < W:
                    u = (t - t_tu("q2", "giao") - 0.15 * k)
                    if u > 0:
                        r = int(26 + 14 * math.sin(u * 6)); cv2.circle(fr, (int(x), int(y)), r, (90, 200, 120), 5, cv2.LINE_AA)
                        if k < 2: fr = pop(fr, chip("+ XE NHẬP VÀO", (40, 150, 80), True, 26), x, y - 50, u, ts("q3") - t_tu("q2", "giao"))
        if ts("q3") - 0.1 < t < ts("q4"):
            x, y = P(diem_tai(ql, cq, sB - 20))
            fr = pop(fr, chip("ĐOẠN HẸP", DO, True, 32), min(W - 140, max(140, x)), max(660, y - 150), t - t_tu("q3", "đoạn"), 99)
            fr = pop(fr, chip("XE TRƯỚC: QUA CHẬM", (40, 44, 60), True, 28), 60, 1190, t - t_tu("q3", "trước"), 99, neo="cl")
            fr = pop(fr, chip("XE SAU: VẪN TỚI ĐỀU", (40, 44, 60), True, 28), 60, 1260, t - t_tu("q3", "sau"), 99, neo="cl")
        if t > ts("q4") - 0.1:
            Q = 60 + 1500 * ez((t - t_tu("q3", "xe") + 0.2) / (te("q4") - t_tu("q3", "xe")))
            pm = diem_tai(ql, cq, sB - Q - 30); x, y = P(pm); xb, yb = P(diem_tai(ql, cq, sB))
            u = ez((t - ts("q4")) / 0.8)
            for f in np.linspace(0, u, 28)[:-1:2]:
                a0 = (x + (xb - x) * f, y + (yb - y) * f); a1 = (x + (xb - x) * (f + u / 28), y + (yb - y) * (f + u / 28))
                cv2.line(fr, (int(a0[0]), int(a0[1])), (int(a1[0]), int(a1[1])), CAM_, 6, cv2.LINE_AA)
            cv2.circle(fr, (int(x), int(y)), 16, CAM_, -1, cv2.LINE_AA); cv2.circle(fr, (int(x), int(y)), 30 + int(6 * math.sin(t * 5)), CAM_, 4, cv2.LINE_AA)
            fr = pop(fr, nhan("MÌNH Ở ĐÂY", 34, CAM_), x, y + 40, t - ts("q4"), 99, neo="tc")
            fr = pop(fr, chip("CÒN CẢ MỘT ĐOẠN TỚI CẦU", CAM_, True, 32), W / 2, 1560, t - t_tu("q4", "cách"), 99)
            if t > t_tu("q4", "nhích"): fr = dau("NHÍCH TỪNG CHÚT", DO, -7, 50).ve(fr, t - t_tu("q4", "nhích"), W / 2, 1150)
    if ts("p1") - 0.2 < t:
        x, y = P(GL)
        if t < ts("p2") + 0.2:
            fr = pop(fr, chip("ĐƯỜNG RỘNG…", TIM, True, 34), 60, 1190, t - t_tu("p1", "đường"), 99, neo="cl")
            fr = pop(fr, chip("…VẪN KẸT?", DO, True, 34), 60, 1260, t - t_tu("p1", "kẹt"), 99, neo="cl")
        if t > ts("p2") - 0.1:
            x0, y0 = P(pv[0])
            if 700 < y0 < H: fr = ghim(fr, x0, y0, t - t_tu("p2", "thủ"), XANH_DD, "nha", 0.9)
            if y > 700: fr = ghim(fr, x, y, t - t_tu("p2", "gò"), DO, "co", 0.9)
            if t < ts("p3"): fr = pop(fr, chip("THỦ ĐỨC – GÒ VẤP", XANH_DD, True, 34), W / 2, 1290, t - t_tu("p2", "thủ"), ts("p3") - t_tu("p2", "thủ"))
        if t > t_tu("p3", "phan") - 0.2:
            u = t - t_tu("p3", "phan")
            for r0 in (0, 0.6):
                v = ((u + r0) % 1.2) / 1.2; cv2.circle(fr, (int(x), int(y)), int(40 + 90 * v), VANG, max(2, int(8 * (1 - v))), cv2.LINE_AA)
            fr = pop(fr, bien("GIAO LỘ PHAN VĂN TRỊ", (200, 140, 10)), W / 2, 1150, u, 99)
            if t < ts("p4"): fr = pop(fr, chip("+ XE ĐƯỜNG BÊN NHẬP VÀO", (200, 140, 10), True, 30), W / 2, 1290, t - t_tu("p3", "xe", 2), 99)
        if t > ts("p4") - 0.1:
            u = t - ts("p4")
            fr = dan(fr, obj(("den3", "xanh" if t > t_tu("p4", "xanh") else "do"), lambda: V._den("xanh" if t > t_tu("p4", "xanh") else "do")),
                     min(W - 90, x + 160), y - 20, a=cl(u / 0.2), s=0.9 * (0.6 + 0.4 * S()["L"].back(cl(u / 0.4))), neo="bc")
            Q = 40 + 650 * ez((t - t_tu("p3", "dòng") + 0.2) / (te("p4") - t_tu("p3", "dòng")))
            pm = diem_tai(pv, cp, cp[-1] - 18 - Q - 20); xm, ym = P(pm)
            cv2.circle(fr, (int(xm), int(ym)), 14, CAM_, -1, cv2.LINE_AA); cv2.circle(fr, (int(xm), int(ym)), 28 + int(5 * math.sin(t * 5)), CAM_, 4, cv2.LINE_AA)
            fr = pop(fr, nhan("XE MÌNH", 32, CAM_), xm, ym + 36, u - 0.4, 99, neo="tc")
            fr = pop(fr, chip("ĐỂ Ý ĐÈN XANH NHA!", XANH_LA, True, 34), W / 2, 1290, t - t_tu("p4", "để"), 99)
    fr = dan(fr, nguon_ban_do(), W / 2, H - 16, a=0.9, neo="bc")
    return fr


# ---------------------------------------------------------------- cảnh vector
def _chu_ky():
    a = ts("d1") + 0.1
    g1 = t_tu("d2", "xanh") - 0.05
    c1 = (a, min(a + 1.8, g1 - 0.3), g1, g1 + 1.6)
    c2 = (te("d3") - 0.3, te("d3") + 0.4, ts("d4") + 0.2, ts("d4") + 0.8)
    t3 = t_tu("d4", "ba", 2)
    c3 = (ts("d4") + 0.6, ts("d4") + 1.2, t3 - 0.55, t3 + 0.05)
    return [c1, c2, c3]


def canh_den(t):
    L = S()["L"]; G = S()["G"]
    fr = V.nen_nga_tu().copy()
    ck = _chu_ky()
    song = (t_tu("d5", "đèn") - 0.1, te("d5"), 2.2) if t > t_tu("d5", "đèn") - 0.1 else None
    if song: ck = ck + [(99, 99, t_tu("d5", "đèn") - 0.1, te("d5") + 3)]
    fr, cho, xanh = V.hang_xe(fr, t, ck[:3], song=song, minh=119)
    if song: xanh = True
    fr = dan(fr, obj(("den", xanh), lambda: V._den("xanh" if xanh else "do")), V.LX0 + V.LAN * V.LAN_W + 70, V.DUNG_Y - 10, neo="bc", s=0.95)
    # bộ đếm
    def o_so(ten, so, mau):
        k = ("oso", ten, so, mau)
        def mk():
            im = Image.new("RGBA", (250, 150)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, 249, 149), 18, fill=(255, 255, 255, 245), outline=mau + (255,), width=5)
            d.text((125, 34), ten, font=L.font(L.F_DEN, 26), fill=(60, 64, 74, 255), anchor="mm")
            d.text((125, 96), str(so), font=L.font(L.F_DEN, 72), fill=mau + (255,), anchor="mm")
            return L.np_rgba(L.bong(im, 10, 0.4, 5))
        return obj(k, mk)
    x0 = 160
    fr = pop(fr, o_so("XE TỚI / LƯỢT", 40, XANH_DD), x0, 900, t - t_tu("d2", "bốn"), 99)
    fr = pop(fr, o_so("XE QUA / LƯỢT", 30, XANH_LA), x0, 1070, t - t_tu("d2", "ba"), 99)
    so_cho = 0
    for (a0, a1, g0, g1), v in zip(ck[:3], (10, 20, 30)):
        if t > g1: so_cho = v
    if t > t_tu("d3", "dư") - 0.3:
        fr = pop(fr, o_so("CÒN CHỜ", so_cho, DO), x0, 1240, t - t_tu("d3", "dư") + 0.3, 99)
    if t > ts("d1") - 0.2:
        fr = dan(fr, chip("VÍ DỤ MINH HỌA", (40, 44, 60), True, 30), W / 2, 590, a=cl((t - ts("d1") + 0.2) / 0.3))
    if t > t_tu("d4", "xếp") - 0.1 and t < ts("d5"):
        fr = dau("30 XE XẾP HÀNG", DO, -6, 52).ve(fr, t - t_tu("d4", "xếp") + 0.1, W / 2, 1570)
    if t > t_tu("d5", "đứng") - 0.1:
        fr = dau("VẪN ĐỨNG YÊN", DO, -7, 54).ve(fr, t - t_tu("d5", "đứng") + 0.1, W / 2, 1570)
    fr = dai_toi(fr, 1.0)
    return tieu_de(fr, t - ts("d1") + 0.4, "04 · ví dụ minh họa", ("Đèn xanh rồi,", "sao *vẫn đứng yên?*"))


def canh_tach_doi(t, ket=False):
    L = S()["L"]
    if not ket:
        t_som = t_tu("h2", "sớm"); t_kq = t_tu("h3", "tới")
        p_nay = 7 * 60 - 10 * ez((t - t_som) / 0.9)
        dung = ez((t - ts("h3") - 0.2) / 1.0)
        tua = ez((t - t_kq) / 0.8)
        trang = []
        for o in (0, 1):
            ph = (7 * 60 if o == 0 else p_nay) + 25 * tua
            x = 120 + 240 * cl(t / 2.6) + (465 - 360) * dung
            x = min(x, 465)
            trang.append(dict(phut=ph, xe_x=x, chay=dung < 0.99, den="do", xe_khac=(330,) if t > ts("h3") else ()))
        fr = V.tach_doi(t, L, trang, lambda fr, im, x, y, a=1.0, s=1.0, neo="cc": dan(fr, im, x, y, a=a, s=s, neo=neo))
        for o, txt, m in ((0, "HÔM QUA", (90, 96, 110)), (1, "HÔM NAY", CAM_)):
            fr = dan(fr, chip(txt, m, True, 34), V.PX0 + 220, V.PY[o] + 64, neo="cl")
        fr = pop(fr, chip("XUẤT PHÁT 7:00", (40, 44, 60), True, 26), V.PX0 + 220, V.PY[0] + 124, t - 0.6, 99, neo="cl")
        if t > t_som - 0.1:
            fr = pop(fr, chip("ĐI SỚM 10 PHÚT", XANH_LA, True, 26), V.PX0 + 220, V.PY[1] + 124, t - t_som, 99, neo="cl")
        if t > t_kq - 0.1:
            fr = dau("KẸT SỚM 10 PHÚT!", DO, -8, 64).ve(fr, t - t_kq - 0.5, W / 2, 975)
        fr = dai_toi(fr, 1.0)
        if t < ts("h3") - 0.1: return tieu_de(fr, t - 0.2, "thủ đức · 7 giờ sáng", ("Quyết tâm", "đi làm *sớm 10 phút*"))
        return tieu_de(fr, t - ts("h3") + 0.1, "thủ đức · 7 giờ sáng", ("Kết quả là…", "*kẹt xe sớm 10 phút!*"))
    # --- kết: xe HÔM NAY nhích lên một chút
    t_x = t_tu("k1", "chút") - 0.4
    trang = [dict(phut=7 * 60 + 25, xe_x=465, chay=False, den="do", xe_khac=(330,), mo=0.0),
             dict(phut=7 * 60 + 15, xe_x=465 + 70 * ez((t - t_x) / 0.9), chay=t_x < t < t_x + 0.9, den="do", xe_khac=(330,), mo=0.0)]
    hoi = ez((t - ts("k2") + 0.1) / 0.6)
    trang[0]["mo"] = 0.55 * hoi; trang[1]["mo"] = 0.55 * hoi
    fr = V.tach_doi(t, L, trang, lambda fr, im, x, y, a=1.0, s=1.0, neo="cc": dan(fr, im, x, y, a=a, s=s, neo=neo))
    for o, txt, m in ((0, "HÔM QUA", (90, 96, 110)), (1, "HÔM NAY", CAM_)):
        fr = dan(fr, chip(txt, m, True, 34), V.PX0 + 220, V.PY[o] + 64, neo="cl")
    if t < ts("k2"):
        fr = pop(fr, chip("+ GẦN ĐÈN ĐỎ HƠN… CHÚT XÍU", CAM_, True, 30), V.PX0 + 520, V.PY[1] + 140, t - t_x - 0.3, 99)
    fr = dai_toi(fr, 1.0)
    if t < ts("k2") - 0.1:
        return tieu_de(fr, t - ts("k1") + 0.3, "đi sớm 10 phút", ("Chỉ để đứng", "*gần đèn đỏ hơn*"))
    fr = tieu_de(fr, t - ts("k2") + 0.1, "điểm danh nha", ("Bạn kẹt", "*ở khúc nào?*"))
    bb = obj("cmt", lambda: S()["PB"].HopChuThich([(CAM_, "Quốc lộ 13? Phạm Văn Đồng?"), ((90, 170, 255), "Bình luận khúc bạn hay mắc nha!")], 0, 0, 800).im)
    fr = pop(fr, bb, W / 2, 1000, t - t_tu("k3", "điểm"), 99)
    return fr


# ---------------------------------------------------------------- ghép khung
def _ban_do_co_chu(t):
    fr = dai_toi(khung_ban_do(t), 1.0)
    if t < ts("q1") - 0.2: return tieu_de(fr, t - ts("g1") + 0.3, "01 · cùng giờ, cùng hướng", ("Mọi ngả đường", "*dồn ra trục lớn*"))
    if t < ts("p1") - 0.2: return tieu_de(fr, t - ts("q1") + 0.2, "02 · quốc lộ 13 · cầu bình triệu 2", ("*Quốc lộ 13*", "nhích từng chút"))
    return tieu_de(fr, t - ts("p1") + 0.2, "03 · phạm văn đồng · gò vấp", ("Đường rộng", "sao *vẫn kẹt?*"))


def ve_khung(t):
    s = S(); G = s["G"]
    T_G, T_D, T_K = ts("g1") - 0.3, ts("d1") - 0.35, ts("k1") - 0.3
    if t < T_G: fr = canh_tach_doi(t)
    elif t < T_D: fr = _ban_do_co_chu(t)
    elif t < T_K: fr = canh_den(t)
    else: fr = canh_tach_doi(t, ket=True)
    for t0, truoc in ((T_G, lambda: canh_tach_doi(T_G - 0.01)), (T_D, lambda: _ban_do_co_chu(T_D - 0.01)), (T_K, lambda: canh_den(T_K - 0.01))):
        if t0 <= t < t0 + 0.35: fr = G.chuyen_mo(truoc(), fr, 0.5 + 0.5 * (t - t0) / 0.35)
    if "sub" not in s:
        kw = ["thủ", "đức", "mười", "phút", "kẹt", "quốc", "lộ", "ba", "phạm", "văn", "đồng", "hàng", "xanh", "bình", "triệu", "gò", "vấp",
              "phan", "trị", "đèn", "bốn", "mươi", "đỏ", "hẻm"]
        s["sub"] = s["PB"].PhuDeVienDen(MOC(), kw, y=1420, co=56, toi_da=6)
    if not os.environ.get("KHONG_SUB"): fr = s["sub"].ve(fr, t)
    dai = MOC()["dai"]
    if t < 0.25: fr = fr * (t / 0.25)
    if t > dai - 0.35: fr = fr * max(0, (dai - t) / 0.35)
    return fr


if __name__ == "__main__":
    import dung
    if "--thu" in sys.argv:
        import time
        (D / "thu").mkdir(exist_ok=True)
        ds = [float(x) for x in sys.argv[sys.argv.index("--thu") + 1].split(",")]
        for k, tt in enumerate(ds):
            t0 = time.time()
            cv2.imwrite(str(D / "thu" / f"{k:02d}_{tt:05.1f}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            print(k, f"{tt:.1f}s", f"{time.time() - t0:.2f}s", flush=True)
        sys.exit()
    if "--capcut" in sys.argv:
        os.environ["KHONG_SUB"] = "1"
        dung.xuat(__file__, "ve_khung", dai=MOC()["dai"], ra=D.parent / "capcut" / "hinh_khong_phu_de.mp4", so_tien_trinh=12)
        sys.exit()
    ra = sys.argv[sys.argv.index("--ra") + 1] if "--ra" in sys.argv else str(D.parent / "ThuDuc_ket_xe_v1.mp4")
    dung.xuat(__file__, "ve_khung", dai=MOC()["dai"], ra=ra, giong=D / "am" / "giong_sfx.wav",
              nhac=D / "am" / "nhac_cat.wav", nhac_db=-19, so_tien_trinh=12)
