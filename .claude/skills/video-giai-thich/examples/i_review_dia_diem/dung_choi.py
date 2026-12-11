"""THỦ ĐỨC CÓ GÌ CHƠI? — review 3 khu ăn chơi (kịch bản Google Doc của anh, 11/12/2026). 9:16, 1080x1920, 30 fps.

Kết hợp các skill đã học (video-giai-thich):
  - Bản đồ 2D + 3D: ảnh vệ tinh thật Esri/Maxar, nhà dựng khối 3D từ dấu nhà OpenStreetMap mọc lên theo sóng, đường phố OSM phát sáng,
    ghim kiểu ứng dụng bản đồ, cung bay giữa các điểm (kiểu H), khối nổi cho Gigamall, hồ Đại Nhật tô nước.
  - Chữ kiểu H: kicker cam + tiêu đề serif đậm từ khoá cam gạch chân, con dấu, chip, checklist số tròn; phụ đề kiểu G (trắng viền đen, từ khoá vàng).
  - Cảnh minh hoạ vector tự vẽ (kịch bản yêu cầu tự tạo hình, không cần footage): phố ăn vặt về đêm, mặt cắt trung tâm thương mại + thang cuốn,
    hồ nước hoàng hôn → đêm với nhạc nước.
Dữ liệu: © OpenStreetMap (ODbL): Hoàng Diệu 2, Gigamall (way 665759768), Hồ Đại Nhật (way 1170378129), Kênh Sông Trăng (way 1170378135).
Số liệu: không dùng "hồ rộng 16 hecta" (đo trên OSM hồ ≈ 6,7 ha; 16 ha nhiều khả năng là quy mô khu nhạc nước) → đọc "hồ Đại Nhật rộng lớn".
"""
import json, math, sys
from functools import lru_cache
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")
sys.path.insert(0, SKILL)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

D = Path(__file__).parent; DATA = D / "data"
W, H = 1080, 1920
BT = (106.6981, 10.7725)                 # chợ Bến Thành = "trung tâm Sài Gòn"
HD2 = (106.7650, 10.8566)
GIGA = (106.72193, 10.82795)
HO = (106.70638, 10.84640)
DIEM4 = (106.7440, 10.8455)              # ghim "?" (chỉ minh hoạ, không phải địa điểm thật)
TONG = (106.7357, 10.8420)
CAM_ = (255, 106, 26); TIM = (150, 80, 230); HONG = (240, 70, 140); XANH_DD = (66, 133, 244); DO_GHIM = (234, 67, 53)
VANG = (255, 214, 40); TRANG = (255, 255, 255)
TROI = (200, 214, 232)


# ---------------------------------------------------------------- mốc lời đọc
@lru_cache(1)
def MOC(): return json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
def _cau(i): return next(c for c in MOC()["cau"] if c["id"] == i)
def ts(i): return _cau(i)["s"]
def te(i): return _cau(i)["e"]


def t_tu(i, w, lan=1):
    """Mốc bắt đầu của chữ thứ `lan` bắt đầu bằng w (không dấu câu, thường) trong câu i."""
    k = 0
    for s, e, x in _cau(i)["tu"]:
        if x.strip(",.?!:;“”\"").lower().startswith(w.lower()):
            k += 1
            if k == lan: return s
    return ts(i)


def cl(u): return min(max(u, 0.0), 1.0)
def ez(u): u = cl(u); return u * u * (3 - 2 * u)
def eo(u): u = cl(u); return 1 - (1 - u) ** 3


# ---------------------------------------------------------------- dữ liệu nặng (nạp lười trong từng tiến trình)
_S = None
def S():
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import bando as B, ban_do_duong as BD, lop_chu as L, phong_cach_giai_ma as G, phong_cach_ban_do as PB
        from shapely.geometry import Polygon
        du = BD.tai_osm((106.698, 10.822, 106.775, 10.864), DATA, chia=7)
        nv = B.NenVeTinh(kieu="sang")
        bx = lambda c, r: (c[0] - r, c[1] - r, c[0] + r, c[1] + r)
        nv.chuan_bi([(12, (106.60, 10.70, 106.86, 10.93)), (14, (106.66, 10.75, 106.81, 10.89)), (16, (106.69, 10.81, 106.785, 10.875)),
                     (18, bx(HD2, 0.0065)), (18, bx(GIGA, 0.0055)), (18, bx(HO, 0.0065))])
        N = du["nodes"]; Wy = {w["id"]: w for w in du["ways"]}
        tc = lambda w: [(N[i][0], N[i][1]) for i in w["nd"] if i in N]
        hd2 = [tc(w) for w in du["ways"] if w["tags"].get("name") == "Hoàng Diệu 2" and w["tags"].get("highway")]
        pvd = [c for c in (tc(w) for w in du["ways"] if w["tags"].get("name") == "Phạm Văn Đồng" and w["tags"].get("highway") and len(w["nd"]) > 1)
               if c and min(abs(p[0] - GIGA[0]) + abs(p[1] - GIGA[1]) for p in c) < 0.012]
        giga = Polygon(tc(Wy["665759768"])) if "665759768" in Wy else None
        ho = Polygon(tc(Wy["1170378129"])) if "1170378129" in Wy else None
        kenh = tc(Wy["1170378135"]) if "1170378135" in Wy else []
        quan = [(lo, la) for lo, la, *_ in BD.diem_quan_an(du, [p for c in hd2 for p in c], 0.0006)][:40]
        # nhà 3D quanh 3 điểm
        X, Y, off, hm, cen, vung = [], [], [0], [], [], []
        for w in du["ways"]:
            t = w["tags"]
            if "building" not in t or w["nd"][0] != w["nd"][-1] or w["id"] == "665759768": continue
            c = tc(w)
            if len(c) < 4: continue
            lo = float(np.mean([p[0] for p in c[:-1]])); la = float(np.mean([p[1] for p in c[:-1]]))
            vv = [k for k, P in enumerate((HD2, GIGA, HO)) if abs(lo - P[0]) < 0.0075 and abs(la - P[1]) < 0.0075]
            if not vv: continue
            for p in c[:-1]:
                x, y = B.wpx(p[0], p[1], 20); X.append(x); Y.append(y)
            off.append(len(X))
            try: lv = float(t.get("building:levels", "nan"))
            except ValueError: lv = float("nan")
            r = (int(w["id"]) * 2654435761 % 1000) / 1000
            hm.append(lv * 3.3 if lv == lv else 6.5 + 12 * r ** 1.6); cen.append((lo, la)); vung.append(vv[0])
        cen = np.array(cen); k = math.cos(math.radians(10.84))
        dist = [np.hypot((cen[:, 0] - P[0]) * k, cen[:, 1] - P[1]) * 111320 for P in (HD2, GIGA, HO)]
        print("  nha 3D:", len(hm), " quan HD2:", len(quan), " hd2 ways:", len(hd2), flush=True)
        _S = dict(B=B, BD=BD, L=L, G=G, PB=PB, nv=nv, hd2=hd2, pvd=pvd, giga=giga, ho=ho, kenh=kenh, quan=quan,
                  X=np.array(X), Y=np.array(Y), off=np.array(off), h=np.array(hm), vung=np.array(vung), dist=dist, cache={})
    return _S


def obj(k, fn):
    c = S()["cache"]
    if k not in c: c[k] = fn()
    return c[k]


def dan(fr, im, x, y, a=1.0, s=1.0, neo="cc"): return S()["L"].dan(fr, im, x, y, a=a, s=s, neo=neo)


def pop(fr, im, x, y, t, dai=99.0, neo="cc", s0=0.6):
    """Bật vào (nảy), giữ, mờ ra ở cuối 'dai' giây."""
    if t < 0 or t > dai + 0.25: return fr
    L = S()["L"]; a = cl(t / 0.15) * (1 - cl((t - dai) / 0.25)); s = s0 + (1 - s0) * L.back(cl(t / 0.38))
    return dan(fr, im, x, y, a=a, s=s, neo=neo)


# ---------------------------------------------------------------- camera
def camera(t):
    B = S()["B"]; C = B.Cam
    W0 = C(BT[0] + 0.012, BT[1] + 0.03, 26, 0.15, 0, cy=0.5)
    TQ = C(TONG[0], TONG[1] + 0.002, 9.4, 0.28, 0, cy=0.52)
    c_hd = C(HD2[0], HD2[1], 0.95, 0.48, 28, cy=0.55); c_gi = C(GIGA[0], GIGA[1], 0.85, 0.50, -20, cy=0.55); c_ho = C(HO[0], HO[1], 1.05, 0.46, 15, cy=0.55)
    t_a, t_b, t_c, t_k = ts("a1") - 0.3, ts("b1") - 0.3, ts("c1") - 0.3, ts("k1") - 0.4
    if t < ts("h2"):
        return C.tron(C(BT[0] + 0.006, BT[1] + 0.012, 30, 0.1, 0, cy=0.5), W0, ez(t / ts("h2"))), 0
    if t < t_a:
        return C.tron(W0, TQ, ez((t - ts("h2")) / 1.8)), 0
    if t < ts("a3"):                                              # bay xuống Hoàng Diệu 2 rồi lia dọc phố
        u = ez((t - t_a) / 2.0); c = C.tron(TQ, c_hd, u)
        if t > t_a + 2.0: v = (t - t_a - 2.0); c = C(HD2[0], HD2[1], 0.95 - 0.03 * v, 0.48 + 0.01 * v, 28 + 4 * v, cy=0.55)
        return c, 1
    if t < t_b:
        return C(HD2[0], HD2[1], 0.8, 0.5, 40, cy=0.55), 1
    if t < t_tu("b2", "nơi"):                                     # lên cao, bay sang Gigamall
        u = ez((t - t_b) / max(1.0, ts("b1") + 2.6 - t_b))
        mid = C((HD2[0] + GIGA[0]) / 2, (HD2[1] + GIGA[1]) / 2, 4.2, 0.30, 0, cy=0.52)
        c = C.tron(C(HD2[0], HD2[1], 0.95, 0.48, 30, cy=0.55), mid, ez(u * 2)) if u < 0.5 else C.tron(mid, c_gi, ez(u * 2 - 1))
        if t > ts("b1") + 2.6: v = t - ts("b1") - 2.6; c = C(GIGA[0], GIGA[1], 0.85 - 0.02 * v, 0.50, -20 + 5 * v, cy=0.55)
        return c, 1
    if t < t_c:
        return C(GIGA[0], GIGA[1], 0.8, 0.5, 0, cy=0.55), 1
    if t < ts("c4") - 0.2:                                        # bay sang Vạn Phúc
        u = ez((t - t_c) / max(1.0, ts("c2") + 0.4 - t_c))
        mid = C((GIGA[0] + HO[0]) / 2, (GIGA[1] + HO[1]) / 2, 3.4, 0.30, 0, cy=0.52)
        c = C.tron(C(GIGA[0], GIGA[1], 0.8, 0.5, -10, cy=0.55), mid, ez(u * 2)) if u < 0.5 else C.tron(mid, c_ho, ez(u * 2 - 1))
        if t > ts("c2") + 0.4: v = t - ts("c2") - 0.4; c = C(HO[0], HO[1], 1.05 + 0.01 * v, 0.46, 15 + 3.5 * v, cy=0.55)
        return c, 1
    if t < t_k:
        return C(HO[0], HO[1], 1.0, 0.5, 30, cy=0.55), 1
    u = ez((t - t_k) / 1.8)
    return C.tron(C(HO[0], HO[1], 1.2, 0.46, 30, cy=0.55), C(TONG[0], TONG[1] + 0.002, 9.4, 0.22, 0, cy=0.5), u), 1 - cl(u * 1.4)


# ---------------------------------------------------------------- nhà 3D (từ v3, tổng quát cho 3 vùng)
def ve_nha_3d(fr, kh, nang):
    s = S(); X, Y, off = s["X"], s["Y"], s["off"]
    if len(off) < 2: return fr
    from bando import FW, FH
    dx = (X - kh._x0) * kh._r * kh.k; dy = (Y - kh._y0) * kh._r * kh.k
    F = np.stack([FW / 2 + dx * kh._c - dy * kh._s, FH / 2 + dx * kh._s + dy * kh._c], 1)
    ci = off[:-1]; n = np.diff(off)
    fx = np.add.reduceat(F[:, 0], ci) / n; fy = np.add.reduceat(F[:, 1], ci) / n
    trong = (fx > -60) & (fx < FW + 60) & (fy > -60) & (fy < FH + 60)
    he = nang(np.arange(len(n)))
    trong &= he > 0.02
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
    """Hệ số mọc nhà theo vùng + sóng khoảng cách."""
    s = S(); vung, dist = s["vung"], s["dist"]
    moc = {0: (ts("a1") + 1.2, ts("b1") + 0.6), 1: (ts("b1") + 2.0, ts("c1") + 0.6), 2: (ts("c2") - 0.4, ts("k1") + 0.2)}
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


# ---------------------------------------------------------------- lớp bản đồ 2D
def _anh_ghim(mau, icon, so=None):
    L = S()["L"]; w, h = 96, 132
    im = Image.new("RGBA", (w + 24, h + 28)); d = ImageDraw.Draw(im); ox, oy = 12, 6
    d.ellipse((ox + w / 2 - 18, oy + h - 4, ox + w / 2 + 18, oy + h + 9), fill=(0, 0, 0, 80))
    d.ellipse((ox, oy, ox + w, oy + w), fill=mau + (255,)); d.polygon([(ox + 9, oy + w * 0.66), (ox + w - 9, oy + w * 0.66), (ox + w / 2, oy + h)], fill=mau + (255,))
    toi = tuple(int(c * 0.72) for c in mau); d.ellipse((ox, oy, ox + w, oy + w), outline=toi + (255,), width=3)
    cx, cy = ox + w / 2, oy + w / 2; Wt = (255, 255, 255, 255)
    if so is not None:
        d.text((cx, cy + 2), str(so), font=L.font(L.F_DEN, 50), fill=Wt, anchor="mm")
    elif icon == "an":
        d.line([(cx - 12, cy - 24), (cx - 12, cy + 24)], fill=Wt, width=5)
        for dx in (-18, -12, -6): d.line([(cx + dx, cy - 24), (cx + dx, cy - 9)], fill=Wt, width=3)
        d.pieslice((cx + 2, cy - 26, cx + 22, cy + 6), 180, 360, fill=Wt); d.rectangle((cx + 3, cy - 16, cx + 12, cy + 24), fill=Wt)
    elif icon == "tui":
        d.rounded_rectangle((cx - 20, cy - 12, cx + 20, cy + 24), 5, fill=Wt); d.arc((cx - 11, cy - 28, cx + 11, cy - 2), 180, 360, fill=Wt, width=5)
    elif icon == "tim":
        d.ellipse((cx - 22, cy - 18, cx + 1, cy + 4), fill=Wt); d.ellipse((cx - 1, cy - 18, cx + 22, cy + 4), fill=Wt)
        d.polygon([(cx - 21, cy - 4), (cx + 21, cy - 4), (cx, cy + 22)], fill=Wt)
    elif icon == "hoi":
        d.text((cx, cy + 2), "?", font=L.font(L.F_DEN, 56), fill=Wt, anchor="mm")
    else:
        d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=toi + (255,))
    return L.np_rgba(im)


def ghim(fr, x, y, t, mau, icon="cham", s=1.0, so=None):
    if t < 0: return fr
    L = S()["L"]; im = obj(("ghim", mau, icon, so), lambda: _anh_ghim(mau, icon, so))
    roi = (1 - L.back(t / 0.45)) * 170 if t < 0.45 else 0
    return dan(fr, im, x, y - roi, a=cl(t / 0.15), s=s * (0.85 + 0.15 * L.back(t / 0.45)), neo="bc")


def nhan(txt, co=34, mau=(32, 36, 46)):
    L = S()["L"]; return L.np_rgba(L.bong(L.chu_anh(txt, L.F_DEN, co, mau, vien=6, mau_vien=(255, 255, 255)), 6, 0.35, 3))


def bien_duong(txt):
    """Biển tên đường xanh lá viền trắng (kiểu biển VN)."""
    L = S()["L"]; c = L.chu_anh(txt, L.F_DEN, 40, TRANG); w, h = c.width + 60, c.height + 36
    im = Image.new("RGBA", (w + 8, h + 8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w + 3, h + 3), 12, fill=(16, 120, 70, 255), outline=(255, 255, 255, 255), width=5); im.alpha_composite(c, (34, 22))
    return L.np_rgba(L.bong(im, 10, 0.5, 6))


def nguon_ban_do():
    L = S()["L"]; return L.np_rgba(L.chu_anh("Ảnh vệ tinh © Esri, Maxar · Bản đồ © OpenStreetMap", L.F_DAM, 20, (60, 64, 74), vien=3, mau_vien=(255, 255, 255)))



# ---------------------------------------------------------------- ảnh thật (Wikimedia Commons, giấy phép mở)
ANH = {
    "ktx": ("ktx_spkt.jpg", "KTX ĐH Sư phạm Kỹ thuật – cạnh Hoàng Diệu 2", "07/2023 · Syced · CC0"),
    "hd2": ("hd2_pho.jpg", "Đầu đường Hoàng Diệu 2", "07/2023 · Syced · CC0"),
    "hd2b": ("hd2_pho2.jpg", "Khu Hoàng Diệu 2 – Kha Vạn Cân", "07/2023 · Syced · CC0"),
    "giga": ("giga_dem.jpg", "Thủ Đức về đêm nhìn từ sân thượng Gigamall", "11/2024 · Xuanphuocle · CC BY-SA 4.0"),
    "pvd": ("giga_toan_canh.jpg", "Gigamall – 240-242 Phạm Văn Đồng", "Ảnh đường phố KartaView · CC BY-SA 4.0"),
    "vp": ("vp_diamond.jpg", "Quảng trường Diamond – Vạn Phúc City", "01/2023 · Mickey Đại Phát · CC BY-SA 4.0"),
}


def the_that(k, rong=820, cao=560, goc=0):
    """Thẻ ảnh thật viền trắng + nhãn địa điểm (ẢNH THẬT) + dòng nguồn → np RGBA."""
    def mk():
        L = S()["L"]; G = S()["G"]; fn, nhan_, ng = ANH[k]
        a = np.asarray(Image.open(D / "anh" / fn).convert("RGB"))
        the = G.the_anh(a, rong, cao)                                   # np RGBA (có bóng)
        ti = Image.fromarray(np.clip(the, 0, 255).astype(np.uint8), "RGBA")
        c1 = L.chu_anh("ẢNH THẬT", L.F_DEN, 24, (255, 255, 255)); c2 = L.chu_anh(nhan_, L.F_DEN, 34, (25, 28, 36))
        c3 = L.chu_anh(ng, L.F_DAM, 20, (90, 96, 110))
        w = max(c2.width, c3.width) + 48; h = c2.height + c3.height + 34
        tag = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(tag)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=(255, 255, 255, 250))
        tag.alpha_composite(c2, (24, 12)); tag.alpha_composite(c3, (24, 18 + c2.height))
        pill = Image.new("RGBA", (c1.width + 28, c1.height + 14)); ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), 10, fill=CAM_ + (255,))
        pill.alpha_composite(c1, (14, 6))
        W2 = max(ti.width, w + 40); H2 = ti.height + h - 20
        out = Image.new("RGBA", (W2, H2)); out.alpha_composite(ti, ((W2 - ti.width) // 2, 0))
        out.alpha_composite(tag, (30, ti.height - 40)); out.alpha_composite(pill, (34, 26))
        if goc: out = out.rotate(goc, expand=True, resample=Image.BICUBIC)
        return L.np_rgba(out)
    return obj(("that", k, rong, cao, goc), mk)


def hien_that(fr, k, t, t0, t1, x=W / 2, y=900, rong=820, cao=560, goc=0, toi=0.45):
    """Hiện thẻ ảnh thật từ t0 đến t1 (nảy vào, trượt nhẹ, mờ ra); nền tối nhẹ cho thẻ nổi."""
    if not (t0 - 0.05 <= t < t1 + 0.3): return fr
    u = t - t0; a = cl(u / 0.2) * (1 - cl((t - t1) / 0.3))
    if toi: fr = fr * (1 - toi * a) + np.array((8, 10, 16), np.float32) * (toi * a)
    L = S()["L"]; s = (0.85 + 0.15 * L.back(cl(u / 0.4))) * (1 + 0.015 * u)
    return dan(fr, the_that(k, rong, cao, goc), x, y - 8 * u, a=a, s=s)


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


def chip(txt, mau=CAM_, dac=True, co=30):
    G = S()["G"]; return obj(("chip", txt, mau, dac, co), lambda: G.Chip(txt, mau, dac, co)).im


def dau(txt, mau=(226, 50, 44), goc=-9, co=60):
    return obj(("dau", txt, mau, goc, co), lambda: S()["G"].ConDau(txt, mau, co, goc))


# ---------------------------------------------------------------- biểu tượng vẽ tay (PIL) → RGBA np
def _ve(w, h, fn, vien=True):
    L = S()["L"]; im = Image.new("RGBA", (w, h)); fn(ImageDraw.Draw(im), im)
    if vien:
        a = im.getchannel("A").filter(ImageFilter.MaxFilter(13))
        o = Image.new("RGBA", im.size, (255, 255, 255, 0)); o.putalpha(a); o.alpha_composite(im); im = o
    return L.np_rgba(L.bong(im, 12, 0.5, 8))


def ic_tra_sua(mau=(214, 170, 120)):
    def f(d, im):
        d.polygon([(40, 70), (180, 70), (164, 250), (56, 250)], fill=mau + (255,), outline=(70, 50, 40, 255))
        d.pieslice((40, 20, 180, 120), 180, 360, fill=(250, 250, 250, 230), outline=(70, 50, 40, 255), width=3)
        d.rectangle((36, 66, 184, 78), fill=(255, 255, 255, 255), outline=(70, 50, 40, 255))
        d.line([(120, 70), (150, 0)], fill=(230, 60, 80, 255), width=12)
        for k in range(9): x = 66 + (k % 5) * 22 + (k // 5) * 10; y = 214 + (k // 5) * 18; d.ellipse((x, y, x + 16, y + 16), fill=(50, 30, 25, 255))
    return _ve(220, 262, f)


def ic_tra_trai_cay():
    def f(d, im):
        d.polygon([(40, 60), (180, 60), (164, 250), (56, 250)], fill=(255, 170, 60, 230), outline=(160, 80, 20, 255))
        for x, y in ((70, 120), (120, 160), (80, 200)):
            d.ellipse((x, y, x + 50, y + 50), fill=(250, 240, 120, 255), outline=(230, 200, 40, 255), width=4)
            d.line([(x + 25, y + 3), (x + 25, y + 47)], fill=(230, 200, 40, 255), width=2); d.line([(x + 3, y + 25), (x + 47, y + 25)], fill=(230, 200, 40, 255), width=2)
        d.ellipse((140, 70, 170, 100), fill=(90, 200, 90, 255))
        d.line([(110, 60), (90, 0)], fill=(40, 170, 200, 255), width=12); d.rectangle((36, 56, 184, 68), fill=(255, 255, 255, 255))
    return _ve(220, 262, f)


def ic_banh_trang():
    def f(d, im):
        d.ellipse((20, 120, 240, 240), fill=(250, 250, 250, 255), outline=(150, 150, 150, 255), width=3)
        d.ellipse((34, 110, 226, 190), fill=(222, 150, 70, 255))
        rng = np.random.default_rng(3)
        for _ in range(26):
            x, y = 50 + rng.random() * 160, 120 + rng.random() * 55; d.line([(x, y), (x + 26, y + rng.random() * 14 - 7)], fill=(250, 220, 160, 255), width=5)
        for x, y in ((80, 128), (140, 140), (180, 124)): d.ellipse((x, y, x + 26, y + 22), fill=(255, 250, 235, 255), outline=(200, 160, 120, 255))
        for x, y in ((60, 150), (120, 120), (200, 150)): d.ellipse((x, y, x + 20, y + 12), fill=(80, 180, 70, 255))
        d.polygon([(200, 40), (214, 44), (160, 150), (150, 146)], fill=(240, 240, 240, 255), outline=(150, 150, 150, 255))
    return _ve(260, 250, f)


def ic_do_chien():
    def f(d, im):
        for k, dx in enumerate((50, 120, 190)):
            d.line([(dx, 30), (dx, 250)], fill=(200, 160, 100, 255), width=7)
            for j in range(4):
                y = 50 + j * 44; m = [(240, 150, 50), (230, 110, 50), (250, 190, 80)][(k + j) % 3]
                d.ellipse((dx - 30, y, dx + 30, y + 46), fill=m + (255,), outline=(150, 70, 20, 255), width=3)
    return _ve(240, 270, f)


def ic_tui(day=1.0):
    def f(d, im):
        d.polygon([(30, 90), (230, 90), (250, 300), (10, 300)], fill=(250, 245, 230, 255), outline=(150, 140, 120, 255))
        d.arc((80, 20, 180, 140), 180, 360, fill=(150, 140, 120, 255), width=10)
    return _ve(260, 310, f)


def ic_tui_mua_sam(mau=(150, 80, 230)):
    def f(d, im):
        d.rounded_rectangle((20, 80, 200, 260), 14, fill=mau + (255,)); d.arc((60, 20, 160, 130), 180, 360, fill=(60, 30, 110, 255), width=10)
        d.rectangle((20, 140, 200, 158), fill=(255, 214, 40, 255))
    return _ve(220, 270, f)


def ic_bap_rang():
    def f(d, im):
        rng = np.random.default_rng(5)
        for _ in range(30):
            x, y = 40 + rng.random() * 150, 20 + rng.random() * 70; d.ellipse((x, y, x + 34, y + 30), fill=(255, 245, 210, 255), outline=(220, 190, 120, 255))
        d.polygon([(30, 80), (210, 80), (185, 270), (55, 270)], fill=(255, 255, 255, 255))
        for k in range(4): x0 = 30 + k * 45; d.polygon([(x0 + 8, 80), (x0 + 30, 80), (x0 + 25 - k * 3, 270), (x0 + 12 + k * 3 - 6, 270)], fill=(226, 40, 50, 255))
    return _ve(240, 280, f)


def ic_ve():
    L = S()["L"]
    def f(d, im):
        d.rounded_rectangle((10, 40, 270, 160), 14, fill=(226, 40, 50, 255)); d.ellipse((0, 84, 30, 116), fill=(0, 0, 0, 0))
        d.line([(200, 50), (200, 150)], fill=(255, 255, 255, 255), width=3)
        d.text((105, 100), "VÉ", font=L.font(L.F_DEN, 54), fill=(255, 255, 255, 255), anchor="mm")
    return _ve(280, 200, f)


def ic_to():
    def f(d, im):
        d.pieslice((20, 40, 240, 250), 0, 180, fill=(250, 250, 250, 255), outline=(120, 120, 130, 255), width=4)
        d.ellipse((20, 110, 240, 170), fill=(240, 160, 60, 255), outline=(120, 120, 130, 255), width=3)
        for x, y in ((70, 120), (130, 112), (170, 128)): d.ellipse((x, y, x + 30, y + 22), fill=(120, 200, 90, 255))
        d.line([(150, 20), (230, 150)], fill=(150, 100, 60, 255), width=8); d.line([(180, 20), (240, 150)], fill=(150, 100, 60, 255), width=8)
    return _ve(260, 260, f)


def ic_nguoi(mau=(255, 170, 60), cao=1.0):
    def f(d, im):
        d.ellipse((40, 10, 110, 80), fill=(250, 210, 170, 255)); d.pieslice((40, 4, 110, 70), 180, 360, fill=(40, 30, 30, 255))
        d.rounded_rectangle((20, 86, 130, 220), 40, fill=mau + (255,))
    return _ve(150, 230, f)


def ic_mat_troi():
    def f(d, im):
        for k in range(12):
            a = k * math.pi / 6; d.line([(130 + 70 * math.cos(a), 130 + 70 * math.sin(a)), (130 + 118 * math.cos(a), 130 + 118 * math.sin(a))], fill=(255, 170, 30, 255), width=12)
        d.ellipse((70, 70, 190, 190), fill=(255, 200, 40, 255))
    return _ve(260, 260, f)


def ic_may_mua():
    def f(d, im):
        for x, y, r in ((60, 60, 60), (120, 40, 70), (180, 70, 55)): d.ellipse((x - r, y - r + 40, x + r, y + r + 40), fill=(150, 165, 185, 255))
        d.rectangle((10, 90, 240, 140), fill=(150, 165, 185, 255))
        for k in range(7): x = 30 + k * 32; d.line([(x, 160), (x - 10, 200)], fill=(80, 150, 250, 255), width=7)
    return _ve(260, 220, f)


def ic_may_anh():
    def f(d, im):
        d.rounded_rectangle((10, 50, 250, 210), 26, fill=(50, 54, 66, 255)); d.rectangle((80, 26, 160, 56), fill=(50, 54, 66, 255))
        d.ellipse((80, 80, 180, 180), fill=(200, 210, 230, 255), outline=(20, 20, 26, 255), width=12); d.ellipse((200, 66, 226, 88), fill=(255, 214, 40, 255))
    return _ve(260, 220, f)


# ---------------------------------------------------------------- cảnh minh hoạ vector
@lru_cache(4)
def nen_pho(dem=1.0):
    """Phố ăn vặt: dãy mặt tiền + biển hiệu + dây đèn. dem 0 (chiều) .. 1 (tối)."""
    L = S()["L"]; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    top = np.array((255, 150, 90)) * (1 - dem) + np.array((20, 26, 60)) * dem; bot = np.array((255, 210, 150)) * (1 - dem) + np.array((60, 40, 90)) * dem
    for y in range(0, 1100, 4):
        u = y / 1100; d.rectangle((0, y, W, y + 4), fill=tuple(int(v) for v in top * (1 - u) + bot * u))
    mau = [(232, 90, 70), (70, 150, 220), (250, 190, 60), (90, 190, 120), (200, 90, 200), (240, 130, 50)]
    ten = ["TRÀ SỮA", "ĂN VẶT", "BÁNH TRÁNG", "TRÀ TRÁI CÂY", "XIÊN QUE", "CƠM SINH VIÊN"]
    x = -40
    for k in range(7):
        w = 250 + (k * 37) % 70; h = 560 + (k * 53) % 160; y0 = 1220 - h
        d.rectangle((x, y0, x + w, 1220), fill=(int(70 + 20 * (k % 2)), int(60 + 15 * (k % 3)), int(80 + 10 * (k % 2))))
        for r in range(3):
            for c in range(2): d.rectangle((x + 30 + c * (w // 2 - 10), y0 + 40 + r * 110, x + 30 + c * (w // 2 - 10) + w // 2 - 60, y0 + 110 + r * 110), fill=(255, 220, 140) if (k + r + c) % 3 else (90, 100, 130))
        m = mau[k % 6]; d.rounded_rectangle((x + 16, 1020, x + w - 16, 1110), 14, fill=m, outline=(255, 255, 255), width=4)
        fo = L.font(L.F_DEN, 34); tx = ten[k % 6]
        while fo.getlength(tx) > w - 60: fo = L.font(L.F_DEN, fo.size - 2)
        d.text((x + w / 2, 1065), tx, font=fo, fill=(255, 255, 255), anchor="mm")
        d.rectangle((x + 20, 1110, x + w - 20, 1220), fill=(255, 236, 190)); x += w
    d.rectangle((0, 1220, W, H), fill=(52, 50, 62)); d.rectangle((0, 1220, W, 1250), fill=(120, 116, 128))
    for k in range(0, W, 60):                                     # dây đèn
        y = 900 + 30 * math.sin(k / W * math.pi)
        d.ellipse((k + 20, y, k + 40, y + 20), fill=(255, 230, 120))
    d.line([(0, 905), (W, 905)], fill=(30, 30, 30), width=2)
    f = np.asarray(im, np.float32)
    if dem > 0.3:                                                 # quầng sáng biển hiệu
        g = np.zeros_like(f); g[1000:1130] = (255, 200, 140); f = np.clip(f + cv2.GaussianBlur(g, (0, 0), 40) * 0.35 * dem, 0, 255)
    return f


@lru_cache(2)
def nen_mall():
    """Mặt cắt trung tâm thương mại 4 tầng."""
    L = S()["L"]; im = Image.new("RGB", (W, H), (236, 232, 246)); d = ImageDraw.Draw(im)
    d.rectangle((60, TOP, 1020, 1380), fill=(250, 248, 255), outline=(120, 90, 200), width=8)
    d.polygon([(40, TOP), (540, TOP - 80), (1040, TOP)], fill=(150, 80, 230))
    d.text((540, TOP - 28), "GIGAMALL", font=L.font(L.F_DEN, 46), fill=(255, 255, 255), anchor="mm")
    for k in range(4):
        y = TOP + k * TH; d.line([(60, y), (1020, y)], fill=(170, 150, 220), width=6)
    d.rectangle((0, 1380, W, H), fill=(200, 196, 214))
    return np.asarray(im, np.float32)


TOP, TH = 660, 180
TANG = [("ẨM THỰC", ic_to, 1), ("BUFFET", ic_to, 2), ("MUA SẮM", ic_tui_mua_sam, 3), ("RẠP PHIM CGV", ic_bap_rang, 4)]


def canh_mall(t, sang_tang):
    """sang_tang[k] 0..1: tầng k (dưới→trên: 0..3) sáng + hiện biểu tượng; thang cuốn chạy."""
    fr = nen_mall().copy(); L = S()["L"]
    for k in range(4):
        y1 = 1380 - k * TH; y0 = y1 - TH
        if sang_tang[k] > 0:
            m = np.array((255, 236, 170), np.float32); a = 0.6 * sang_tang[k]
            fr[y0 + 4:y1 - 4, 68:1012] = fr[y0 + 4:y1 - 4, 68:1012] * (1 - a) + m * a
        # thang cuốn chéo + bậc chạy
        x0, x1 = 600, 860
        cv2.line(fr, (x0, y1 - 8), (x1, y0 + 12), (120, 120, 140), 14, cv2.LINE_AA)
        for j in range(6):
            u = ((t * 0.6 + j / 6) % 1.0); px = x0 + (x1 - x0) * u; py = (y1 - 8) + (y0 + 12 - y1 + 8) * u
            cv2.rectangle(fr, (int(px - 12), int(py - 14)), (int(px + 12), int(py - 4)), (80, 80, 96), -1)
    for k, (ten, fn, _) in enumerate(TANG):
        y1 = 1380 - k * TH; yc = y1 - TH // 2
        if sang_tang[k] > 0:
            u = sang_tang[k]
            fr = dan(fr, obj(("ict", k), lambda fn=fn: fn()), 250, yc, a=cl(u * 3), s=0.42 * (0.7 + 0.3 * L.back(cl(u * 2))))
            fr = dan(fr, chip(ten, (150, 80, 230), True, 34), 340, yc, a=cl(u * 3), neo="cl")
    return fr


def nen_ho(gio):
    """Hồ nước + bờ + toà nhà; gio 0 = chiều, 1 = hoàng hôn, 2 = đêm."""
    trang = [((120, 180, 240), (210, 235, 250)), ((250, 120, 80), (255, 200, 120)), ((10, 14, 40), (40, 30, 80))]
    k = min(1.999, max(0, gio)); i = int(k); u = k - i
    a0, a1 = trang[i], trang[min(2, i + 1)]
    top = np.array(a0[0]) * (1 - u) + np.array(a1[0]) * u; bot = np.array(a0[1]) * (1 - u) + np.array(a1[1]) * u
    yy = np.linspace(0, 1, 980)[:, None, None]
    sky = (top * (1 - yy) + bot * yy).astype(np.float32) * np.ones((1, W, 1), np.float32)
    fr = np.zeros((H, W, 3), np.float32); fr[:980] = sky
    dem = cl(gio - 1)
    for k2, (x, w, h) in enumerate(((40, 120, 380), (180, 160, 520), (360, 110, 300), (700, 150, 460), (880, 170, 600))):
        c = np.array((70, 80, 110), np.float32) * (1 - 0.6 * dem)
        fr[980 - h:980, x:x + w] = c
        for r in range(8, h - 20, 46):
            for cc in range(14, w - 20, 36):
                if (r + cc + k2) % 3: fr[980 - h + r:980 - h + r + 18, x + cc:x + cc + 18] = (255, 220, 140) if dem > 0.2 else (150, 170, 200)
    fr[980:1000] = np.array((60, 110, 70), np.float32) * (1 - 0.5 * dem)
    wt = np.array((40, 110, 170), np.float32) * (1 - u * (i == 0)) + np.array((230, 120, 90), np.float32) * (u * (i == 0)) if i == 0 else \
         np.array((230, 120, 90), np.float32) * (1 - u) + np.array((14, 20, 50), np.float32) * u
    fr[1000:1500] = wt
    ref = fr[1000 - 500:1000][::-1] * 0.45; fr[1000:1500] = fr[1000:1500] * 0.6 + ref * 0.4
    fr[1500:] = np.array((70, 120, 80), np.float32) * (1 - 0.6 * dem)
    if gio < 1.6:                                                 # mặt trời
        sy = int(560 + 380 * cl(gio)); cv2.circle(fr, (760, sy), 70, (255, 230, 150), -1, cv2.LINE_AA)
    return fr


def nhac_nuoc(fr, t, a=1.0):
    """Các cột nước phun theo nhịp, đổi màu ánh sáng + phản chiếu."""
    lop = np.zeros_like(fr)
    mau = [(255, 80, 160), (80, 200, 255), (255, 214, 60), (140, 90, 255), (90, 255, 160)]
    for k in range(11):
        x = 110 + k * 86; hgt = 260 + 200 * (0.5 + 0.5 * math.sin(t * 3.2 + k * 0.7)) * (0.6 + 0.4 * math.sin(t * 1.3 + k))
        m = mau[(k + int(t * 1.5)) % 5]
        for j in range(26):
            u = j / 25; yy = 1000 - hgt * math.sin(math.pi * u * 0.5 + 0.0) ** 0.7 * (1 - u * 0.15); xx = x + 30 * math.sin(u * 3 + t * 2 + k)
            cv2.circle(lop, (int(xx), int(yy)), int(10 - 6 * u), m, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(lop, (0, 0), 14)
    fr = np.clip(fr + (lop * 0.8 + g * 1.4) * a, 0, 255)
    ref = (lop[500:1000][::-1] * 0.35 + g[500:1000][::-1] * 0.6) * a
    fr[1000:1500] = np.clip(fr[1000:1500] + ref, 0, 255)
    return fr


# ---------------------------------------------------------------- khung hình
def khung_ban_do(t):
    s = S(); B = s["B"]
    cam, lam = camera(t); kh = B.Khung(cam)
    flat = B.ve_nen_phang(s["nv"], kh)
    # đường phố 2D (lớp đường sáng)
    if ts("a1") - 0.3 < t < ts("b1") + 1.5:
        a = ez((t - t_tu("a1", "hoàng") + 0.3) / 0.6) * (1 - ez((t - ts("b1") + 0.3) / 0.5))
        for c in s["hd2"]: flat = B.duong_sang(flat, kh, c, (255, 140, 40), u=1, day=10, a=a, glow=10)
    if ts("b2") - 0.2 < t < ts("b3") + 0.4:
        a = ez((t - t_tu("b2", "đại") + 0.2) / 0.6) * (1 - ez((t - ts("b3")) / 0.4))
        for c in s["pvd"]: flat = B.duong_sang(flat, kh, c, (255, 210, 60), u=1, day=10, a=a, glow=10)
    if ts("c2") - 0.5 < t < ts("k1"):
        if s["ho"] is not None:
            a = ez((t - t_tu("c3", "hồ") + 0.2) / 0.6)
            flat = B.to_vung(flat, kh, s["ho"], (60, 190, 255), a=0.85 * a, vien=(220, 250, 255), day=5)
        if s["kenh"]:
            a = ez((t - t_tu("c3", "kênh") + 0.2) / 0.6); flat = B.duong_sang(flat, kh, s["kenh"], (120, 230, 255), u=ez((t - t_tu("c3", "kênh")) / 1.0), day=9, a=a, glow=10)
    fr = B.chieu_man(flat, kh, TROI)
    if lam > 0: fr = ve_nha_3d(fr, kh, song_nha(t))
    if s["giga"] is not None and ts("b1") + 1.0 < t < ts("c1") + 1.2:
        ag = ez((t - ts("b1") - 1.6) / 0.6) * (1 - ez((t - ts("c1") - 0.4) / 0.8))
        fr = B.khoi_noi(fr, kh, s["giga"], cao=40 / max(0.4, cam.mpp) * (0.18 + 1.05 * cam.nghieng) * 2.2, mau=(160, 100, 240), a=ag, u=ez((t - ts("b1") - 1.6) / 0.8))
    P = lambda ll: kh.chieu(*ll)
    L = s["L"]
    # --- ghim
    pins = [(HD2, CAM_, "an", "Hoàng Diệu 2", t_tu("h2", "ăn") - 0.05, 1), (GIGA, TIM, "tui", "Gigamall", t_tu("h2", "giải") - 0.05, 2),
            (HO, HONG, "tim", "Vạn Phúc City", t_tu("h2", "hẹn") - 0.05, 3)]
    tong = t < ts("a1") - 0.2 or t > ts("k1") - 0.4
    for ll, mau, ic, ten, t0, so in pins:
        x, y = P(ll)
        if tong:
            so_ = so if (ts("h3") < t < ts("a1")) else None
            tl = t - t0 if t < ts("a1") else 9
            if t > ts("k1") - 0.4:                               # CTA: nhấn từng điểm
                kk = {1: "k1", 2: "k2", 3: "k3"}[so]; act = ts(kk) <= t < te(kk) + 0.2
                fr = ghim(fr, x, y, tl, mau, ic, 1.35 if act else 1.0)
            else:
                fr = ghim(fr, x, y, tl, mau, ic, so=so_)
            if tl > 0.3: fr = dan(fr, obj(("nh", ten), lambda ten=ten: nhan(ten, 34)), x, y + 10, a=cl((tl - 0.3) / 0.25), neo="tc")
    if ts("a1") <= t < ts("a3"):
        x, y = P(HD2); fr = ghim(fr, x, y - 60, t - t_tu("a1", "hoàng"), CAM_, "an")
        for k, ll in enumerate(s["quan"]):
            x, y = P(ll)
            if -60 < x < W + 60 and 400 < y < H - 300: fr = ghim(fr, x, y, t - t_tu("a2", "quán") - 0.05 * k, (240, 140, 40), "an", 0.62)
    if ts("b1") + 1.4 < t < ts("b3") + 0.3:
        x, y = P(GIGA); fr = ghim(fr, x, y - 120, t - ts("b1") - 1.6, TIM, "tui", 1.15)
    if ts("c2") - 0.2 < t < ts("c4"):
        x, y = P(HO); fr = ghim(fr, x + 200, y - 60, t - t_tu("c2", "vạn"), HONG, "tim", 1.15)
    if t > ts("k5") - 0.2:
        x, y = P(DIEM4); fr = ghim(fr, x, y, t - t_tu("k5", "bỏ"), (150, 156, 168), "hoi", 1.25)
    # cung bay khi chuyển điểm
    G = s["G"]
    if ts("b1") - 0.3 < t < ts("b1") + 2.8:
        fr = G.cung_bay(fr, P(HD2), P(GIGA), ez((t - ts("b1") + 0.1) / 1.6), CAM_, 0.25, 8, a=1 - ez((t - ts("b1") - 2.2) / 0.6))
    if ts("c1") - 0.3 < t < ts("c2") + 0.6:
        fr = G.cung_bay(fr, P(GIGA), P(HO), ez((t - ts("c1") + 0.1) / 1.6), TIM, 0.25, 8, a=1 - ez((t - ts("c2")) / 0.6))
    if t > ts("k5") - 0.2:
        fr = G.cung_bay(fr, P(HO), P(DIEM4), ez((t - t_tu("k5", "bỏ")) / 1.2), (150, 156, 168), 0.3, 6)
    # nhãn trên bản đồ
    if ts("h1") <= t < ts("h2") + 1.0:
        x, y = P(BT); fr = ghim(fr, x, y, t - 0.3, DO_GHIM); fr = pop(fr, obj("nbt", lambda: nhan("Trung tâm Sài Gòn", 38)), x, y + 10, t - 0.6, ts("h2") + 0.5, neo="tc")
        xt, yt = P(TONG)
        u = ez((t - 0.9) / 1.4); pts = np.array([(xt + (x - xt) * f, yt + (y - yt) * f - 160 * math.sin(math.pi * f)) for f in np.linspace(0, u, 40)])
        if u > 0:
            for k in range(0, len(pts) - 1, 2): cv2.line(fr, tuple(int(v) for v in pts[k]), tuple(int(v) for v in pts[k + 1]), (30, 30, 40), 9, cv2.LINE_AA)
            fr = dan(fr, obj("xe", lambda: _ve(160, 120, lambda d, im: (d.rounded_rectangle((20, 40, 140, 80), 20, fill=(240, 80, 60, 255)), d.ellipse((10, 70, 50, 110), fill=(30, 30, 30, 255)), d.ellipse((110, 70, 150, 110), fill=(30, 30, 30, 255)), d.ellipse((60, 4, 96, 40), fill=(250, 210, 170, 255))))), pts[-1][0], pts[-1][1] - 40, s=0.7)
        if t > ts("h2") - 0.1:
            fr = S()["PB"].dau_x(fr, (xt + x) / 2, (yt + y) / 2 - 120, 90, ez((t - ts("h2") + 0.1) / 0.4))
    if ts("a1") + 0.6 < t < ts("a3"):
        fr = pop(fr, obj("b_hd2", lambda: bien_duong("ĐƯỜNG HOÀNG DIỆU 2")), W / 2, 1250, t - t_tu("a1", "hoàng"), ts("a3") - t_tu("a1", "hoàng") - 0.3)
        fr = pop(fr, chip("Quán ăn · thức uống bình dân", CAM_, True, 32), W / 2, 492, t - t_tu("a2", "quán"), ts("a3") - t_tu("a2", "quán") - 0.3)
    if ts("b1") <= t < ts("b3"):
        for k, (w, txt) in enumerate((("ăn", "VỪA ĂN UỐNG"), ("mua", "VỪA MUA SẮM"), ("vui", "VỪA VUI CHƠI"))):
            tt = t_tu("b1", w, 1 if w != "ăn" else 1)
            fr = pop(fr, chip(txt, TIM, True, 32), 250 + k * 0, 640 + k * 76, t - tt, ts("b2") - tt + 0.5, neo="cl")
        fr = pop(fr, obj("b_pvd", lambda: bien_duong("ĐẠI LỘ PHẠM VĂN ĐỒNG")), W / 2, 1295, t - t_tu("b2", "đại"), te("b2") - t_tu("b2", "đại"))
    if ts("c1") <= t < ts("c4"):
        for k, (w, txt) in enumerate((("thoáng", "THOÁNG ĐÃNG"), ("cảnh", "CẢNH ĐẸP"), ("chụp", "THÍCH CHỤP HÌNH"))):
            tt = t_tu("c1", w); fr = pop(fr, chip(txt, HONG, True, 32), 110, 640 + k * 76, t - tt, ts("c3") - tt, neo="cl")
        if s["ho"] is not None:
            c = s["ho"].centroid; x, y = P((c.x, c.y)); fr = pop(fr, obj("nho", lambda: nhan("Hồ Đại Nhật", 40, (20, 90, 160))), x, y, t - t_tu("c3", "hồ"), 99)
        x, y = P((HO[0] + 0.0016, HO[1] - 0.0004)); fr = pop(fr, chip("Quảng trường Diamond", (40, 40, 52), True, 28), x, y + 40, t - t_tu("c3", "quảng"), 99)
        if s["kenh"]:
            c = s["kenh"][len(s["kenh"]) // 2]; x, y = P(c); fr = pop(fr, obj("nk", lambda: nhan("Kênh Sông Trăng", 32, (20, 110, 170))), x, y + 30, t - t_tu("c3", "kênh"), 99)
        fr = pop(fr, chip("Đi dạo ven mặt nước", (40, 150, 200), True, 30), W / 2, 1240, t - t_tu("c3", "đi"), 99)
    # --- ảnh thật trên bản đồ
    fr = hien_that(fr, "ktx", t, t_tu("a1", "hội"), t_tu("a1", "hoàng") - 0.1, y=880, goc=2)
    fr = hien_that(fr, "hd2", t, t_tu("a2", "con"), t_tu("a2", "thức") - 0.05, y=860, goc=-2, toi=0.3)
    fr = hien_that(fr, "hd2b", t, t_tu("a2", "thức"), ts("a3") - 0.25, y=880, goc=2, toi=0.3)
    fr = hien_that(fr, "giga", t, t_tu("b1", "giga") - 0.05, t_tu("b2", "nằm") - 0.1, y=860, rong=900, cao=400)
    fr = hien_that(fr, "pvd", t, t_tu("b2", "nằm") - 0.05, t_tu("b2", "nơi") - 0.05, y=860, rong=900, cao=520, goc=-2, toi=0.35)
    fr = hien_that(fr, "vp", t, t_tu("c3", "quảng"), t_tu("c3", "cùng") - 0.05, x=W / 2 + 40, y=860, rong=560, cao=700, goc=2, toi=0.3)
    fr = dan(fr, obj("ngbd", nguon_ban_do), W / 2, H - 16, a=0.9, neo="bc")
    return fr


def khung_minh_hoa(t):
    """Cảnh vector (không phải bản đồ) — trả None nếu t thuộc đoạn bản đồ."""
    L = S()["L"]; G = S()["G"]
    # --- Hoàng Diệu 2: phố ăn vặt
    if ts("a3") - 0.2 <= t < ts("b1") - 0.25:
        dem = 0.35 + 0.65 * ez((t - t_tu("a4", "chiều")) / 1.6)
        fr = nen_pho(round(dem, 2)).copy()
        if t < ts("a5") - 0.1:
            mon = [("bánh", ic_banh_trang, "BÁNH TRÁNG TRỘN", 290, 700), ("đồ", ic_do_chien, "ĐỒ CHIÊN", 790, 700),
                   ("trà", ic_tra_sua, "TRÀ SỮA", 290, 1060), ("trà", ic_tra_trai_cay, "TRÀ TRÁI CÂY", 790, 1060)]
            lan = {"bánh": 1, "đồ": 1}
            for k, (w, fn, ten, x, y) in enumerate(mon):
                tt = t_tu("a3", w, 2 if k == 3 else 1)
                fr = pop(fr, obj(("ic", ten), fn), x, y, t - tt, 99, s0=0.3)
                fr = pop(fr, chip(ten, CAM_, True, 30), x, y + 150, t - tt - 0.12, 99)
            if t > ts("a4") - 0.1:
                for k, x in enumerate((260, 420, 640, 820)):
                    fr = pop(fr, obj(("ng", k), lambda k=k: ic_nguoi([(255, 170, 60), (90, 170, 255), (240, 90, 140), (120, 210, 120)][k])), x, 1330, t - t_tu("a4", "rủ") - 0.08 * k, 99, s0=0.3)
                fr = pop(fr, obj("bb1", lambda: S()["PB"].HopChuThich([(None, "Tám chuyện tới tối…")], 0, 0, 520).im), 300, 1030, t - t_tu("a4", "tám"), 99)
                fr = pop(fr, chip("CHIỀU TỐI = GIỜ VÀNG", (226, 50, 44), True, 34), W / 2, 560, t - t_tu("a4", "chiều"), 99)
        else:
            t5 = t - ts("a5")
            fr = dai_toi(fr, 0.5)
            fr = pop(fr, chip("DỰ ĐỊNH", (90, 96, 110), True, 34), 290, 640, t5, 99)
            fr = pop(fr, obj(("ic", "TRÀ SỮA"), ic_tra_sua), 290, 900, t5 + 0.1, 99)
            fr = pop(fr, chip("1 LY TRÀ SỮA", CAM_, True, 30), 290, 1080, t5, 99)
            tt = t_tu("a5", "nhưng")
            fr = pop(fr, chip("THỰC TẾ", (226, 50, 44), True, 34), 790, 640, t - tt, 99)
            fr = pop(fr, obj("tui", ic_tui), 790, 1000, t - tt - 0.1, 99)
            do = [ic_tra_sua, ic_do_chien, ic_banh_trang, ic_tra_trai_cay, ic_do_chien, ic_tra_sua]
            for k, fn in enumerate(do):
                u = cl((t - tt - 0.3 - 0.18 * k) / 0.35)
                if u > 0: fr = dan(fr, obj(("ic", "x", k), fn), 720 + (k % 3) * 70, 760 + 220 * eo(u) - k * 34, s=0.36, a=cl(u * 3))
            if t > t_tu("a5", "túi") - 0.1: fr = dau("CẢ TÚI ĐỒ ĂN!", (226, 50, 44), -8, 52).ve(fr, t - t_tu("a5", "túi") + 0.1, W / 2, 1300)
        return tieu_de(fr, t - ts("a3") + 2, "01 · phố ăn vặt", ("*Hoàng Diệu 2*",)) if t < ts("a5") else tieu_de(fr, t - ts("a5") + 2, "01 · phố ăn vặt", ("Chỉ định mua *1 ly…*",))
    # --- Gigamall: mặt cắt + nhóm khách + thời tiết
    if t_tu("b2", "nơi") <= t < ts("c1") - 0.25:
        if t < ts("b3") - 0.1:
            sang = [cl((t - t_tu("b2", w, n)) / 0.5) for w, n in (("ẩm", 1), ("búp", 1), ("cửa", 1), ("rạp", 1))]
            fr = canh_mall(t, sang)
            if t > t_tu("b2", "rạp"): fr = pop(fr, obj("ve", ic_ve), 830, 1380 - 3 * TH - TH // 2, t - t_tu("b2", "rạp") - 0.3, 99, s0=0.3)
            fr = dai_toi(fr, 0.9)
            return tieu_de(fr, t - ts("b2") + 2, "02 · ăn – mua – chơi", ("*Gigamall*", "Phạm Văn Đồng"))
        if t < ts("b4") - 0.1:
            fr = nen_mall().copy() * 0.35 + np.array((30, 20, 60), np.float32) * 0.65
            nhom = [("gia", "GIA ĐÌNH", "ĐƯỢC!", (90, 170, 255)), ("bạn", "BẠN BÈ", "VUI!", (255, 170, 60)), ("người", "NGƯỜI YÊU", "HỢP LÝ!", (240, 90, 140))]
            for k, (w, ten, st, m) in enumerate(nhom):
                tt = t_tu("b3", w); y = 680 + k * 300
                fr = pop(fr, obj(("ng2", k), lambda m=m: ic_nguoi(m)), 230, y + 40, t - tt, 99, s0=0.3)
                fr = pop(fr, obj(("ng3", k), lambda m=m: ic_nguoi(tuple(int(c * 0.8) for c in m))), 330, y + 60, t - tt - 0.05, 99, s0=0.3)
                fr = pop(fr, chip(ten, m, True, 36), 450, y + 40, t - tt - 0.1, 99, neo="cl")
                if t > tt + 0.4: fr = dau(st, (60, 190, 90) if k < 2 else (226, 50, 44), -8, 46).ve(fr, t - tt - 0.4, 870, y + 40)
            return tieu_de(fr, t - ts("b3") + 2, "02 · gigamall", ("Đi với *ai* cũng hợp",))
        fr = np.zeros((H, W, 3), np.float32); fr[:] = (34, 30, 60)
        tn = t_tu("b4", "nắng"); tm = t_tu("b4", "mưa"); tv = t_tu("b4", "vào")
        sp = ez((t - tv) / 0.6)
        if t < tv + 0.6:
            fr[:, :W // 2] = (255, 190, 110); fr[:, W // 2:] = (110, 130, 160)
            fr = pop(fr, obj("mt", ic_mat_troi), 270 - 400 * sp, 900, t - tn, 99, s0=0.3)
            fr = pop(fr, chip("NẮNG NÓNG", (226, 50, 44), True, 36), 270 - 400 * sp, 1120, t - tn - 0.1, 99)
            fr = pop(fr, obj("mm", ic_may_mua), 810 + 400 * sp, 900, t - tm, 99, s0=0.3)
            fr = pop(fr, chip("MƯA BẤT CHỢT", (40, 110, 220), True, 36), 810 + 400 * sp, 1120, t - tm - 0.1, 99)
        if t > tv:
            m = canh_mall(t, [1, 1, 1, 1]); a = ez((t - tv) / 0.5); fr = fr * (1 - a) + m * a
            fr = pop(fr, chip("VÀO ĐÂY LÀ XONG!", TIM, True, 40), W / 2, 1515, t - tv, 99)
            tc = t_tu("b4", "cả")
            if t > tc - 0.1: fr = S()["PB"].DongHo(13 * 60, 55, "Chủ Nhật", 330, 1575).ve(fr, t - tc + 0.1)
        fr = dai_toi(fr, 0.9)
        return tieu_de(fr, t - ts("b4") + 2, "02 · gigamall", ("Nắng hay mưa", "cũng *không lo*"))
    # --- Vạn Phúc: nhạc nước, hoàng hôn → đêm
    if ts("c4") - 0.2 <= t < ts("k1") - 0.4:
        if t < ts("c5"):
            fr = nen_ho(2.0); fr = nhac_nuoc(fr, t, ez((t - ts("c4")) / 0.8))
            fr = hien_that(fr, "vp", t, ts("c4"), t_tu("c4", "thưởng") - 0.1, y=900, rong=600, cao=760, goc=-2, toi=0.55)
            fr = pop(fr, chip("NHẠC NƯỚC + ÁNH SÁNG", HONG, True, 36), W / 2, 1580, t - t_tu("c4", "nhạc"), 99)
            fr = pop(fr, chip("Theo lịch biểu diễn", (40, 44, 60), False, 26), W / 2, 1660, t - t_tu("c4", "nhạc") - 0.3, 99)
            fr = dai_toi(fr, 0.8)
            return tieu_de(fr, t - ts("c4") + 2, "03 · vạn phúc city", ("*Nhạc nước* trên hồ",))
        if t < ts("c6"):
            th, td_, tc = t_tu("c5", "hoàng"), t_tu("c5", "tối"), t_tu("c5", "chụp")
            gio = 0.2 + 0.8 * ez((t - th + 0.6) / 1.0) + 1.0 * ez((t - td_) / 1.0)
            fr = nen_ho(gio)
            if t > td_ + 0.4:                                     # đèn lối đi + đôi bạn
                for k in range(8): cv2.circle(fr, (80 + k * 130, 1560), 10, (255, 220, 140), -1, cv2.LINE_AA)
                fr = dan(fr, obj("ng_a", lambda: ic_nguoi((240, 90, 140))), 470, 1640, s=0.8, a=ez((t - td_ - 0.4) / 0.4))
                fr = dan(fr, obj("ng_b", lambda: ic_nguoi((90, 170, 255))), 590, 1650, s=0.8, a=ez((t - td_ - 0.5) / 0.4))
            if t > tc:
                fl = max(0.0, 1 - (t - tc) / 0.25); fr = fr * (1 - fl) + 255 * fl
                fr = pop(fr, obj("mayanh", ic_may_anh), 850, 1240, t - tc, 99, s0=0.3)
            for k, (w, txt) in enumerate((("hoàng", "NGẮM HOÀNG HÔN"), ("tối", "TỐI ĐI DẠO"), ("chụp", "CHỤP HÌNH"))):
                tt = t_tu("c5", w); fr = pop(fr, chip(txt, HONG if k != 1 else (90, 120, 230), True, 32), 110, 640 + k * 76, t - tt, 99, neo="cl")
            fr = dai_toi(fr, 0.7)
            return tieu_de(fr, t - ts("c5") + 2, "03 · vạn phúc city", ("Hẹn hò *ven hồ*",))
        fr = nen_ho(2.0); fr = nhac_nuoc(fr, t, 0.5); fr = dai_toi(fr, 1.0) * 0.8
        ck = obj("ck", lambda: G.CheckSoTron(["Chiều: ngắm hoàng hôn", "Tối: đi dạo ven hồ", "Chụp hình cùng người thương"], y=700))
        fr = ck.ve(fr, t - ts("c6"), [0, 0.25, 0.5])
        if t > t_tu("c6", "lý") - 0.1: fr = dau("LÝ TƯỞNG!", (240, 70, 140), -8, 60).ve(fr, t - t_tu("c6", "lý") + 0.1, W / 2, 1120)
        return tieu_de(fr, t - ts("c6") + 2, "03 · vạn phúc city", ("Lịch trình *hẹn hò*",))
    return None


def ve_khung(t):
    s = S(); L = s["L"]; G = s["G"]
    fr = khung_minh_hoa(t)
    if fr is None:
        fr = khung_ban_do(t)
        fr = dai_toi(fr, 1.0)
        if t < ts("a1") - 0.2:
            if t > ts("h3") - 0.2: fr = tieu_de(fr, t - ts("h3") + 0.2, "thủ đức · review", ("*3 khu ăn chơi*", "nổi tiếng nhất"))
            elif t > 0.2: fr = tieu_de(fr, t - 0.2, "ai nói?", ("Đi chơi phải vô", "*trung tâm Sài Gòn?*"))
        elif t < ts("b1") - 0.2: fr = tieu_de(fr, t - ts("a1") + 0.2, "01 · phố ăn vặt", ("*Hoàng Diệu 2*",))
        elif t < ts("c1") - 0.2: fr = tieu_de(fr, t - ts("b1") + 0.2, "02 · ăn – mua – chơi", ("*Gigamall*",))
        elif t < ts("k1") - 0.4: fr = tieu_de(fr, t - ts("c1") + 0.2, "03 · hẹn hò · chụp hình", ("*Vạn Phúc City*",))
        else:
            if t < ts("k4"):
                fr = tieu_de(fr, t - ts("k1") + 0.4, "tóm lại", ("Thủ Đức *có đủ*",))
                for k, (kk, txt, m) in enumerate((("k1", "ĂN NGON · GIÁ SINH VIÊN", CAM_), ("k2", "MUA SẮM · GIẢI TRÍ", TIM), ("k3", "HẸN HÒ · NGẮM CẢNH", HONG))):
                    fr = pop(fr, chip(txt, m, True, 32), 110, 1150 + k * 80, t - ts(kk), 99, neo="cl")
            else:
                fr = tieu_de(fr, t - ts("k4"), "bình luận nha", ("Anh em Thủ Đức", "*chính hiệu* đâu rồi?"))
                if t > ts("k5"):
                    bb = obj("cmt", lambda: S()["PB"].HopChuThich([((255, 214, 40), "Còn chỗ nào mình bỏ sót?"), ((90, 170, 255), "Bình luận bên dưới nha!")], 0, 0, 760).im)
                    fr = pop(fr, bb, W / 2, 1180, t - ts("k5") - 0.2, 99)
    else:
        # chuyển cảnh nhoè-nét giữa bản đồ và minh hoạ
        for t0 in (ts("a3") - 0.2, t_tu("b2", "nơi"), ts("c4") - 0.2):
            if t0 <= t < t0 + 0.35:
                u = (t - t0) / 0.35; fb = dai_toi(khung_ban_do(t0 - 0.01), 1.0); fr = G.chuyen_mo(fb, fr, 0.5 + 0.5 * u)
    for t0 in (ts("b1") - 0.25, ts("c1") - 0.25, ts("k1") - 0.4):
        if t0 - 0.35 <= t < t0:
            pass
    if "sub" not in s:
        kw = ["thủ", "đức", "sài", "gòn", "hoàng", "diệu", "hai", "giga", "mall", "vạn", "phúc", "xi-ti", "phạm", "văn", "đồng", "xê", "giê", "vê",
              "đại", "nhật", "đai-mân", "sông", "trăng", "nhạc", "nước", "trà", "sữa", "bánh", "tráng", "búp", "phê", "hẹn", "hò", "ba"]
        s["sub"] = s["PB"].PhuDeVienDen(MOC(), kw, y=1420, co=56, toi_da=6)
    fr = s["sub"].ve(fr, t)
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
    dung.xuat(__file__, "ve_khung", dai=MOC()["dai"], ra=D.parent / "ThuDuc_co_gi_choi_v3_gigamall.mp4", giong=D / "am" / "giong.wav",
              nhac=D / "nhac.mp3", nhac_db=-20, so_tien_trinh=12)
