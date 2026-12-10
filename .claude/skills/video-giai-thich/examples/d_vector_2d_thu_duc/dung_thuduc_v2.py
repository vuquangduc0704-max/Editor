"""Một buổi chiều ở Thủ Đức — bản v2: BẢN ĐỒ kiểu ứng dụng bản đồ (anh yêu cầu "dùng bản đồ Google Maps cho sinh động, chân thực").

Không dùng ô bản đồ Google (điều khoản Google cấm lấy ô ngoài API có key) → bản đồ đường phố vẽ từ OpenStreetMap theo bảng màu giống
Google Maps (ban_do_duong.py) + ảnh vệ tinh thật Esri/Maxar khi bay sát, nghiêng 3D, ghim đỏ thả xuống, đường đi xanh dương kiểu chỉ đường.
Giữ nguyên giọng đọc, mốc chữ, hiệu ứng âm, phụ đề, tiêu đề mục và thẻ ảnh thật của v1 (dung_thuduc.py).
Dữ liệu: OSM (ODbL) — ga Thủ Đức (way 1047603045), chợ Thủ Đức (way 499426667), metro số 1 (relation 11919223),
đường đi ga → Nguyễn Văn Bá → Võ Văn Ngân → vòng xoay chợ → Kha Vạn Cân (Dijkstra trên mạng đường OSM, ưu tiên Võ Văn Ngân).
"""
import json, math, re, sys
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")
sys.path.insert(0, SKILL); sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, cv2
import dung_thuduc as V

D = Path(__file__).parent; DATA = D / "data"
W, H = 1080, 1920
GA, CHO = (106.7717, 10.8464), (106.7542, 10.8502)
TRUONG = (106.769206, 10.849827)                      # ĐH Công nghệ Kỹ thuật TP.HCM (OSM way 218273808), trên Võ Văn Ngân
DIEM4 = (106.7590, 10.8560)                           # chỗ đặt ghim "điểm thứ tư?" (chỉ minh hoạ, không phải địa điểm thật)
XANH_DD = (66, 133, 244); DO_GHIM = (234, 67, 53); TROI = (214, 226, 238)
_S = None


def S():
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import bando as B, ban_do_duong as BD
        v = V.S()
        du = BD.tai_osm((106.744, 10.828, 106.782, 10.870), DATA, chia=4)
        nd = BD.NenDuong(); nd.chuan_bi(du, [(17, (106.745, 10.829, 106.781, 10.869)), (18, (106.749, 10.840, 106.777, 10.858))], cache_dir=DATA)
        nv = B.NenVeTinh(kieu="sang"); nv.chuan_bi([(16, (106.745, 10.829, 106.781, 10.869)), (18, (106.749, 10.840, 106.777, 10.858)),
                                                    (19, (106.7685, 10.8440, 106.7745, 10.8490)), (19, (106.7515, 10.8480, 106.7570, 10.8525))])
        from shapely.geometry import Polygon
        W_ = {w["id"]: w for w in du["ways"]}
        ga_poly = Polygon(BD.toa_do(du, W_["1047603045"])); cho_poly = Polygon(BD.toa_do(du, W_["499426667"]))
        metro, _ = B.tuyen_osm(11919223, DATA)
        dd = json.loads((DATA / "duong_di.json").read_text())
        gan = lambda c, p, r: min((x - p[0]) ** 2 + (y - p[1]) ** 2 for x, y in c) < r ** 2
        xa_lo = [BD.toa_do(du, w) for w in du["ways"] if w["tags"].get("name") in ("Võ Nguyên Giáp", "Song Hành Võ Nguyên Giáp")
                 and w["tags"].get("highway") and gan(BD.toa_do(du, w), GA, 0.006)]
        kvc = [BD.toa_do(du, w) for w in du["ways"] if w["tags"].get("name") == "Kha Vạn Cân" and gan(BD.toa_do(du, w), CHO, 0.004)]
        quan = BD.diem_quan_an(du, dd, 0.0005)
        # điểm 'cá viên' trên Võ Văn Ngân: giữa tuyến
        L = _dai(dd); mid = _diem_tai(dd, L, L.max() * 0.55)
        # chuẩn hoá metro: đoạn quanh ga, khoảng cách theo mét
        _S = dict(B=B, BD=BD, v=v, nd=nd, nv=nv, ga_poly=ga_poly, cho_poly=cho_poly, metro=metro, dd=dd, Ldd=L, xa_lo=xa_lo, kvc=kvc,
                  quan=quan, CA=mid, cache={})
    return _S


def _dai(c):
    c = np.asarray(c, np.float64); k = np.cos(np.radians(c[:, 1].mean()))
    return np.r_[0, np.cumsum(np.hypot(np.diff(c[:, 0]) * k, np.diff(c[:, 1])))] * 111320


def _diem_tai(c, L, s):
    c = np.asarray(c, np.float64); s = min(max(s, 0), L[-1])
    return (float(np.interp(s, L, c[:, 0])), float(np.interp(s, L, c[:, 1])))


def _doan(c, L, s0, s1, n=24):
    return [_diem_tai(c, L, s) for s in np.linspace(s0, s1, n)]


def cl(u): return min(max(u, 0.0), 1.0)
def ez(u): u = cl(u); return u * u * (3 - 2 * u)
def eo(u): u = cl(u); return 1 - (1 - u) ** 3
ts, te, t_tu = V.ts, V.te, V.t_tu


# ---------------------------------------------------------------- camera theo thời gian
def huong_len(a, b):
    """Góc xoay (độ) để hướng a→b chỉ lên trên màn hình."""
    dx = (b[0] - a[0]) * math.cos(math.radians(a[1])); dy = b[1] - a[1]
    return -(90 - math.degrees(math.atan2(dy, dx)))


def camera(t):
    """→ (Cam, lam): lam = 0 bản đồ đường phố, 1 ảnh vệ tinh."""
    B = S()["B"]; s = S()
    TONG = B.Cam(106.7630, 10.8490, 2.22, 0.0, 0.0, cy=0.5)
    t_bay = te("h3") + 0.5; t_g = ts("g1") + 0.6
    GA_C = B.Cam(GA[0], GA[1], 0.62, 0.42, -24, cy=0.5)
    if t < t_bay:
        return B.Cam.tron(B.Cam(106.7630, 10.8490, 2.32, 0, 0, cy=0.5), TONG, ez(t / t_bay)), 0.0
    if t < t_g:
        u = ez((t - t_bay) / (t_g - t_bay)); return B.Cam.tron(TONG, GA_C, u), cl((u - 0.35) / 0.5)
    t_v = ts("v1") - 0.7
    if t < t_v:
        u = (t - t_g) / (t_v - t_g)
        return B.Cam(GA[0], GA[1], 0.62 - 0.1 * u, 0.42 + 0.06 * u, -24 - 22 * u, cy=0.5), 1.0
    t_c = ts("c1") - 0.4
    L = s["Ldd"]; dd = s["dd"]
    if t < t_c:                                                  # bay dọc Võ Văn Ngân
        u = (t - t_v) / (t_c - t_v)
        p = ez(u) * L[-1] * 0.97
        a = _diem_tai(dd, L, p); b = _diem_tai(dd, L, min(L[-1], p + 180))
        rot = huong_len(a, b)
        cam = B.Cam(a[0], a[1], 0.95, 0.45, rot, cy=0.58)
        if u < 0.12: cam = B.Cam.tron(B.Cam(GA[0], GA[1], 0.52, 0.48, -46, cy=0.5), cam, ez(u / 0.12))
        return cam, 1.0
    t_k = ts("k1") - 0.9
    CHO_C = B.Cam(CHO[0], CHO[1], 0.6, 0.5, -60, cy=0.5)
    if t < t_k:
        u = (t - t_c) / (t_k - t_c)
        a_end = _diem_tai(dd, L, L[-1] * 0.97); b_end = _diem_tai(dd, L, L[-1])
        den = B.Cam(a_end[0], a_end[1], 0.95, 0.45, huong_len(a_end, b_end), cy=0.58)
        cam = B.Cam.tron(den, CHO_C, ez((t - t_c) / 1.4))
        quay = B.Cam(CHO[0], CHO[1], 0.6 - 0.12 * u, 0.5 + 0.18 * ez((t - ts("c2")) / 2.5), -60 + 40 * u, cy=0.5)
        if t > t_c + 1.4: cam = quay
        return cam, 1.0
    u = ez((t - t_k) / 2.2)
    return B.Cam.tron(B.Cam(CHO[0], CHO[1], 0.48, 0.68, -20, cy=0.5), B.Cam(106.7630, 10.8505, 2.25, 0, 0, cy=0.5), u), 1 - cl((u - 0.2) / 0.6)


# ---------------------------------------------------------------- vẽ trên mặt đất (nghiêng theo bản đồ)
def ve_tau(flat, kh, s_tau):
    """Đoàn tàu 3 toa (≈ 66 m) chạy trên tuyến metro; s_tau = mét trên tuyến (đầu tàu)."""
    s = S(); m = s.setdefault("metroL", _dai(s["metro"]))
    pts = kh.flats(_doan(s["metro"], m, s_tau - 66, s_tau, 16))
    d = max(3, int(7.0 / (kh.cam.mpp / math.cos(math.radians(kh.cam.lat))) ))
    p4 = np.round(pts * 4).astype(np.int32)
    cv2.polylines(flat, [p4], False, (40, 50, 70), d + 4, cv2.LINE_AA, shift=2)
    cv2.polylines(flat, [p4], False, (250, 250, 252), d, cv2.LINE_AA, shift=2)
    cv2.polylines(flat, [p4], False, (40, 110, 200), max(1, d // 3), cv2.LINE_AA, shift=2)
    return flat


def ve_xe(flat, kh, t, t0):
    """Dòng xe máy (chấm màu) chạy trên Xa lộ (Võ Nguyên Giáp) quanh ga."""
    s = S(); rng = np.random.default_rng(1)
    mau = [(235, 70, 60), (250, 250, 250), (60, 120, 220), (250, 200, 40), (40, 40, 48), (90, 200, 120)]
    r = max(2, int(2.4 / (kh.cam.mpp / math.cos(math.radians(kh.cam.lat)))))
    a = min(1, (t - t0) / 0.6)
    for k, c in enumerate(s["xa_lo"]):
        L = _dai(c)
        if L[-1] < 30: continue
        v = 9 + 3 * (k % 3); n = int(L[-1] / 14)
        for j in range(n):
            ss = (j * 14 + rng.random() * 8 + (t - t0) * v) % L[-1]
            x, y = kh.flat(*_diem_tai(c, L, ss))
            cv2.circle(flat, (int(x * 4), int(y * 4)), int(r * 4 * a), mau[(j + k) % 6], -1, cv2.LINE_AA, shift=2)
    return flat


def duong_dd(flat, kh, u, a=1.0):
    """Đường đi xanh dương kiểu chỉ đường (viền đậm + lòng sáng), vẽ tới u (0..1)."""
    if u <= 0 or a <= 0: return flat
    s = S(); pts = _doan(s["dd"], s["Ldd"], 0, s["Ldd"][-1] * cl(u), max(2, int(90 * u)))
    P = np.round(kh.flats(pts) * 4).astype(np.int32)
    px = 1 / (kh.cam.mpp / math.cos(math.radians(kh.cam.lat)))
    d = int(np.clip(9 * px, 7, 26)); lay = flat.copy()
    cv2.polylines(lay, [P], False, (25, 90, 200), d + 6, cv2.LINE_AA, shift=2)
    cv2.polylines(lay, [P], False, XANH_DD, d, cv2.LINE_AA, shift=2)
    return flat * (1 - a) + lay * a


def net_dut(flat, kh, c, mau=(120, 120, 130), day=6, buoc=22):
    P = kh.flats(c); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for s0 in np.arange(0, seg[-1], buoc * 2):
        q = np.array([np.interp([s0, min(seg[-1], s0 + buoc)], seg, P[:, i]) for i in (0, 1)]).T
        cv2.polylines(flat, [np.round(q * 4).astype(np.int32)], False, mau, day, cv2.LINE_AA, shift=2)
    return flat


# ---------------------------------------------------------------- lớp màn hình
def ghim(fr, x, y, t, mau=DO_GHIM, icon="cham", s=1.0):
    """Ghim kiểu ứng dụng bản đồ (giọt nước), rơi xuống + nảy. (x,y) = mũi ghim."""
    if t < 0: return fr
    L = V.S()["L"]
    im = obj(("ghim", mau, icon), lambda: _anh_ghim(mau, icon))
    rơi = (1 - V.bk(t / 0.45)) * 160 if t < 0.45 else 0
    sc = s * (0.85 + 0.15 * V.bk(t / 0.45))
    # bóng trên đất
    cv2.ellipse(fr, (int(x), int(y)), (int(16 * sc), int(6 * sc)), 0, 0, 360, (0, 0, 0), -1, cv2.LINE_AA) if False else None
    sh = np.zeros_like(fr[..., 0]) if False else None
    return L.dan(fr, im, x, y - rơi, a=min(1, t / 0.15), s=sc, neo="bc")


def _anh_ghim(mau, icon):
    from PIL import Image, ImageDraw
    L = V.S()["L"]; w, h = 84, 116
    im = Image.new("RGBA", (w + 24, h + 28)); d = ImageDraw.Draw(im); ox, oy = 12, 6
    d.ellipse((ox + w / 2 - 16, oy + h - 4, ox + w / 2 + 16, oy + h + 8), fill=(0, 0, 0, 70))
    d.ellipse((ox, oy, ox + w, oy + w), fill=mau + (255,))
    d.polygon([(ox + 8, oy + w * 0.66), (ox + w - 8, oy + w * 0.66), (ox + w / 2, oy + h)], fill=mau + (255,))
    toi = tuple(int(c * 0.72) for c in mau)
    d.ellipse((ox, oy, ox + w, oy + w), outline=toi + (255,), width=3)
    cx, cy = ox + w / 2, oy + w / 2
    if icon == "cham": d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=toi + (255,))
    elif icon == "tau":
        d.rounded_rectangle((cx - 20, cy - 22, cx + 20, cy + 14), 8, fill=(255, 255, 255, 255))
        d.rectangle((cx - 14, cy - 16, cx + 14, cy - 2), fill=mau + (255,))
        d.ellipse((cx - 14, cy + 4, cx - 6, cy + 12), fill=mau + (255,)); d.ellipse((cx + 6, cy + 4, cx + 14, cy + 12), fill=mau + (255,))
        d.line([(cx - 12, cy + 16), (cx - 20, cy + 24)], fill=(255, 255, 255, 255), width=4); d.line([(cx + 12, cy + 16), (cx + 20, cy + 24)], fill=(255, 255, 255, 255), width=4)
    elif icon == "an":                                           # dao nĩa
        d.line([(cx - 10, cy - 22), (cx - 10, cy + 22)], fill=(255, 255, 255, 255), width=5)
        for dx in (-16, -10, -4): d.line([(cx + dx, cy - 22), (cx + dx, cy - 8)], fill=(255, 255, 255, 255), width=3)
        d.pieslice((cx + 2, cy - 24, cx + 20, cy + 6), 180, 360, fill=(255, 255, 255, 255)); d.rectangle((cx + 2, cy - 15, cx + 11, cy + 22), fill=(255, 255, 255, 255))
    elif icon == "cho":                                          # giỏ
        d.arc((cx - 16, cy - 26, cx + 16, cy + 2), 180, 360, fill=(255, 255, 255, 255), width=4)
        d.polygon([(cx - 22, cy - 10), (cx + 22, cy - 10), (cx + 16, cy + 18), (cx - 16, cy + 18)], fill=(255, 255, 255, 255))
    elif icon == "truong":                                       # mũ tốt nghiệp
        d.polygon([(cx, cy - 20), (cx + 26, cy - 8), (cx, cy + 4), (cx - 26, cy - 8)], fill=(255, 255, 255, 255))
        d.rectangle((cx - 14, cy - 2, cx + 14, cy + 12), fill=(255, 255, 255, 255))
    elif icon == "hoi":
        f = L.font(L.F_DEN, 50); d.text((cx, cy + 2), "?", font=f, fill=(255, 255, 255, 255), anchor="mm")
    return L.np_rgba(im)


def nhan_ban_do(txt, co=34, mau=(40, 44, 52)):
    """Nhãn địa điểm kiểu bản đồ: chữ đậm, viền trắng dày."""
    L = V.S()["L"]; return L.np_rgba(L.chu_anh(txt, L.F_DEN, co, mau, vien=6, mau_vien=(255, 255, 255)))


def obj(k, fn): return V.obj(("v2",) + (k if isinstance(k, tuple) else (k,)), fn)


def tim_kiem(t):
    """Thanh tìm kiếm trên cùng (gõ dần)."""
    from PIL import Image, ImageDraw
    L = V.S()["L"]; full = "Thủ Đức, TP. Hồ Chí Minh"; n = int(cl(t / 1.4) * len(full))
    def mk(n=n):
        im = Image.new("RGBA", (940, 120)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 10, 930, 110), 50, fill=(255, 255, 255, 255))
        d.ellipse((52, 38, 82, 68), outline=(90, 96, 110, 255), width=5); d.line([(78, 64), (94, 80)], fill=(90, 96, 110, 255), width=6)
        f = L.font(L.F_DAM, 40); d.text((124, 60), full[:n] + ("|" if n < len(full) else ""), font=f, fill=(40, 44, 52, 255), anchor="lm")
        d.ellipse((846, 30, 906, 90), fill=(66, 133, 244, 255)); d.text((876, 60), "A", font=L.font(L.F_DEN, 34), fill=(255, 255, 255, 255), anchor="mm")
        return L.np_rgba(L.bong(im, 12, 0.3, 6))
    return obj(("tk", n), mk)


def tieu_de_nen(so, ten):
    """Tiêu đề mục trên nền trắng bo tròn (đọc được trên bản đồ)."""
    from PIL import Image, ImageDraw
    L = V.S()["L"]; c = V.anh_chu(ten, 50, (32, 36, 46)); r = 38
    w = r * 2 + 22 + c.width + 46; h = max(r * 2, c.height) + 28
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 245))
    d.ellipse((14, (h - 2 * r) // 2, 14 + 2 * r, (h + 2 * r) // 2), fill=V.CAM + (255,))
    so_im = V.anh_chu(so, 38, V.TRANG); im.alpha_composite(so_im, (14 + r - so_im.width // 2, h // 2 - so_im.height // 2))
    im.alpha_composite(c, (14 + 2 * r + 18, h // 2 - c.height // 2))
    return L.np_rgba(L.bong(im, 12, 0.35, 6))


def the_dia_diem(ten, dong2, anh, nhan_anh=None):
    """Thẻ địa điểm kiểu bản đồ: ảnh nhỏ trái + tên + mô tả."""
    from PIL import Image, ImageDraw, ImageOps
    L = V.S()["L"]; w, h = 960, 250
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=(255, 255, 255, 250))
    a = ImageOps.fit(ImageOps.exif_transpose(Image.open(D / "anh" / f"{anh}.jpg")).convert("RGB"), (210, 210), Image.LANCZOS)
    m = Image.new("L", (210, 210)); ImageDraw.Draw(m).rounded_rectangle((0, 0, 209, 209), 26, fill=255)
    im.paste(a, (20, 20), m)
    d.text((256, 38), ten, font=L.font(L.F_DEN, 52), fill=(32, 36, 46, 255))
    y = 116
    for k, dd in enumerate(dong2):
        d.text((256, y), dd, font=L.font(L.F_DAM, 30 if k == 0 else 22), fill=((90, 96, 110) if k == 0 else (140, 140, 148)) + (255,)); y += 46 if k == 0 else 34
    return L.np_rgba(L.bong(im, 14, 0.35, 8))


def nguon_anh():
    L = V.S()["L"]; return L.np_rgba(L.chu_anh("Bản đồ © OpenStreetMap · Ảnh vệ tinh © Esri, Maxar", L.F_DAM, 22, (70, 74, 84), vien=3, mau_vien=(255, 255, 255)))


# ---------------------------------------------------------------- khung hình
def ve_khung(t):
    s = S(); B, BD, L = s["B"], s["BD"], V.S()["L"]
    cam, lam = camera(t); kh = B.Khung(cam)
    if lam <= 0.01: flat = B.ve_nen_phang(s["nd"], kh)
    elif lam >= 0.99: flat = B.ve_nen_phang(s["nv"], kh)
    else: flat = B.ve_nen_phang(s["nd"], kh) * (1 - lam) + B.ve_nen_phang(s["nv"], kh) * lam
    dd, Ldd = s["dd"], s["Ldd"]
    a_tau, a_ca, a_cho = t_tu("h1", "ga") - 0.1, t_tu("h2", "cá") - 0.1, t_tu("h3", "nhớ") - 0.1
    k1 = ts("k1") - 0.9
    # --- lớp mặt đất
    if t < te("h3") + 0.5:                                         # mở đầu: nét đứt nối 3 ghim
        if t > a_ca: flat = net_dut(flat, kh, _doan(dd, Ldd, 0, Ldd[-1] * 0.55 * ez((t - a_ca) / 0.8), 40), (110, 116, 130), 5)
        if t > a_cho: flat = net_dut(flat, kh, _doan(dd, Ldd, Ldd[-1] * 0.55, Ldd[-1] * (0.55 + 0.45 * ez((t - a_cho) / 0.8)), 30), (110, 116, 130), 5)
    t_g1 = ts("g1"); t_v = ts("v1") - 0.7; t_c = ts("c1") - 0.4
    if t_g1 - 0.6 < t < t_v + 1.0:                                 # ga + tuyến metro
        am = ez((t - t_tu("g1", "metro") + 0.2) / 0.8) * (1 - ez((t - t_v) / 1.0))
        flat = B.duong_sang(flat, kh, s["metro"], (40, 150, 255), u=1, day=6, a=am, glow=8)
        flat = B.to_vung(flat, kh, s["ga_poly"], (66, 133, 244), a=0.7 * ez((t - t_tu("g1", "ga")) / 0.5) * (1 - ez((t - t_v) / 1.0)), vien=(255, 255, 255), day=4)
        t_xe = t_tu("g3", "xe") - 0.3
        if t > t_xe: flat = ve_xe(flat, kh, t, t_xe)
        mL = s.setdefault("metroL", _dai(s["metro"]))
        if "s_ga" not in s:
            c = np.asarray(s["metro"]); s["s_ga"] = float(mL[np.argmin((c[:, 0] - GA[0]) ** 2 + (c[:, 1] - GA[1]) ** 2)])
        t_tau = t_tu("g4", "đoàn") - 0.3
        if t > t_tau:
            u = eo((t - t_tau) / 2.3); flat = ve_tau(flat, kh, s["s_ga"] + 33 + 520 * (1 - u))
        else:
            flat = ve_tau(flat, kh, s["s_ga"] - 900)              # tàu ở xa (ngoài khung)
    if t > t_v - 0.2:                                              # đường đi xanh
        if t < t_c: u = ez((t - t_v) / (t_c - t_v)) * 0.97 + 0.03 * ez((t - t_v) / 0.5)
        else: u = 1.0
        flat = duong_dd(flat, kh, u)
    if t_c - 0.3 < t < k1 + 1.0:                                   # Kha Vạn Cân sáng vàng
        ak = ez((t - t_tu("c1", "kha") + 0.1) / 0.6) * (1 - ez((t - ts("c3")) / 1.0))
        for c in s["kvc"]: flat = B.duong_sang(flat, kh, c, (255, 190, 40), u=1, day=8, a=ak, glow=8)
    if t > k1 and t > ts("k2"):                                     # nét đứt tới điểm thứ tư
        u4 = ez((t - ts("k2") - 0.1) / 1.6)
        flat = net_dut(flat, kh, [(CHO[0] + (DIEM4[0] - CHO[0]) * f, CHO[1] + (DIEM4[1] - CHO[1]) * f + 0.0012 * math.sin(math.pi * f)) for f in np.linspace(0, u4, 30)], (234, 120, 50), 7)
    fr = B.chieu_man(flat, kh, TROI)
    if t_c + 0.2 < t < k1 + 0.8:                                   # chợ nổi khối
        ac = ez((t - t_tu("c1", "chợ") + 0.2) / 0.6) * (1 - ez((t - k1) / 0.8))
        fr = B.khoi_noi(fr, kh, s["cho_poly"], cao=34 / max(0.4, cam.mpp), mau=(234, 120, 60), a=ac, u=ez((t - t_tu("c1", "chợ")) / 0.7))
    # --- ghim
    P = lambda ll: kh.chieu(*ll)
    if t < te("h3") + 1.1 or t > k1:
        for ll, tt, mau, ic, ten in ((GA, a_tau, (66, 133, 244), "tau", "Ga Thủ Đức"), (s["CA"], a_ca, (240, 140, 40), "an", "Cá viên chiên · Võ Văn Ngân"),
                                     (CHO, a_cho, DO_GHIM, "cho", "Chợ Thủ Đức")):
            tl = t - tt if t < k1 else 9
            x, y = P(ll); fr = ghim(fr, x, y, tl, mau, ic)
            if tl > 0.3: fr = L.dan(fr, obj(("nbd", ten), lambda ten=ten: nhan_ban_do(ten, 32)), x, y + 8, a=cl((tl - 0.3) / 0.25), neo="tc")
        if t > k1 and t > t_tu("k2", "thêm") - 0.1:
            x, y = P(DIEM4); fr = ghim(fr, x, y, t - (t_tu("k2", "thêm") - 0.1), (150, 156, 168), "hoi", 1.15)
    if t_g1 - 0.3 < t < t_v:
        x, y = P(GA); fr = ghim(fr, x, y, t - t_tu("g1", "ga"), (66, 133, 244), "tau")
    if t_v < t < t_c + 0.5:                                        # quán ăn + trường dọc Võ Văn Ngân
        for k, (lo, la, ten, loai) in enumerate(s["quan"]):
            x, y = P((lo, la))
            if -50 < x < W + 50 and 150 < y < H: fr = ghim(fr, x, y, t - (t_tu("v3", "gọi") - 0.1) - 0.08 * k, (240, 140, 40), "an", 0.7)
        x, y = P(TRUONG)
        if -50 < x < W + 50 and 150 < y < H:
            tl = t - (t_tu("v4", "trường") - 0.15); fr = ghim(fr, x, y, tl, (90, 110, 200), "truong", 0.95)
            if tl > 0.3: fr = L.dan(fr, obj("nb_tr", lambda: nhan_ban_do("Trường ĐH Công nghệ Kỹ thuật", 28)), x, y + 6, a=cl((tl - 0.3) / 0.25), neo="tc")
    if t_c < t < k1:
        x, y = P(CHO); fr = ghim(fr, x, y - 40, t - t_tu("c1", "chợ"), DO_GHIM, "cho")
    # --- chữ, thẻ (màn hình)
    pop = V.pop
    if t < te("h3") + 0.1:
        fr = L.dan(fr, tim_kiem(t), W / 2, 120, a=cl(t / 0.3) * (1 - cl((t - te("h3")) / 0.1)), neo="tc")
    if te("h3") - 0.1 < t < ts("g1") - 0.2:
        fr = pop(fr, obj("tdc", lambda: _tieu_de_trang()), W / 2, 330, t - te("h3") + 0.1, ts("g1") - te("h3") - 0.5)
    if t_g1 - 0.45 < t < t_v:
        fr = pop(fr, obj("td1", lambda: tieu_de_nen("1", "Ga Thủ Đức")), W / 2, 200, t - (t_g1 - 0.45), t_v - t_g1 + 0.1)
        fr = pop(fr, obj("tdd_ga", lambda: the_dia_diem("Ga Thủ Đức", ["Ga trên cao · Metro số 1", "Bến Thành – Suối Tiên"], "ga_bien2")),
                 W / 2, 1400, t - t_tu("g1", "ga"), ts("g2") - t_tu("g1", "ga") + 0.1)
        fr = pop(fr, obj("a_cau", lambda: V.the_anh("ga_4", "Từ trên cầu nhìn xuống", "Ảnh: Xuanphuocle · Wikimedia Commons · CC0", 760, 520, -2.5)),
                 W / 2, 1000, t - (ts("g2") + 0.25), t_tu("g2", "hai", 2) - ts("g2") - 0.45)
        tg = t_tu("g2", "hai", 2)
        xm, ym = P(_diem_tai(s["metro"], s["metroL"], s["s_ga"] + 140)) if "s_ga" in s else (700, 800)
        fr = pop(fr, obj("tren", lambda: V.nhan_chip("TRÊN CAO · TÀU METRO", (40, 110, 220), V.TRANG, 30, (20, 10))), xm, ym - 40, t - tg, 99)
        xr, yr = P(s["xa_lo"][0][len(s["xa_lo"][0]) // 2]) if s["xa_lo"] else (300, 1200)
        fr = pop(fr, obj("duoi", lambda: V.nhan_chip("DƯỚI ĐƯỜNG · XE MÁY", V.XANH, V.TRANG, 30, (20, 10))), min(max(xr, 260), 820), min(max(yr + 60, 900), 1450), t - tg - 0.2, 99)
        fr = pop(fr, obj("bb1", lambda: V.bong_bong("Gặp trên cầu…", 46, duoi="trai")), 330, 420, t - t_tu("g5", "gặp"), 99)
        fr = pop(fr, obj("bb2", lambda: V.bong_bong("…hay dưới đường?", 46, (255, 236, 210), duoi="phai")), 720, 1380, t - t_tu("g5", "dưới"), 99)
    if t_v - 0.1 < t < t_c:
        fr = pop(fr, obj("td2", lambda: tieu_de_nen("2", "Phố sinh viên Võ Văn Ngân")), W / 2, 200, t - (t_v - 0.1), t_c - t_v - 0.1)
        fr = pop(fr, obj("bien", lambda: V.bien_duong("Đ. VÕ VĂN NGÂN")), W / 2, 360, t - t_tu("v1", "võ"), t_tu("v2", "muốn") - t_tu("v1", "võ"))
        fr = pop(fr, obj("a_ca", lambda: V.the_anh("cavien3", "Xe cá viên chiên (ảnh minh hoạ)", "Ảnh: Chainwit. · Wikimedia Commons · CC BY 4.0", 600, 450, 3)),
                 W / 2, 980, t - (t_tu("v2", "buổi") - 0.1), t_tu("v2", "ăn") - t_tu("v2", "buổi") - 0.35)
        fr = pop(fr, obj("bb_an", lambda: V.bong_bong("Ăn gì rồi về không?", 62, duoi="trai")), W / 2, 420, t - (t_tu("v2", "ăn") - 0.05), te("v3") - t_tu("v2", "ăn") + 0.3)
        fr = pop(fr, obj("a_tr", lambda: V.the_anh("ute", "Cổng trường trên đường Võ Văn Ngân", "Ảnh: Darklight786 · Wikimedia Commons · CC BY-SA 4.0", 640, 440, -3)),
                 W / 2, 1000, t - (t_tu("v4", "nhiều") - 0.1), te("v4") - t_tu("v4", "nhiều") + 0.2)
    if t_c - 0.1 < t < k1:
        fr = pop(fr, obj("td3", lambda: tieu_de_nen("3", "Những vòm cửa chợ Thủ Đức")), W / 2, 200, t - (t_c - 0.1), k1 - t_c)
        fr = pop(fr, obj("chip_cho", lambda: V.nhan_chip("Chợ Thủ Đức · Kha Vạn Cân", V.DO, V.TRANG, 38)), W / 2, 330, t - t_tu("c1", "kha"), k1 - t_tu("c1", "kha") - 0.2)
        fr = pop(fr, obj("a_cho", lambda: V.the_anh("cho_thu_duc", "Mặt tiền chợ: dãy vòm cửa nhọn", "Ảnh: Bùi Thụy Đào Nguyên · Wikimedia Commons · CC BY-SA 3.0", 820, 550, -2)),
                 W / 2, 1000, t - (t_tu("c3", "những") - 0.1), te("c4") - t_tu("c3", "những") + 0.1)
        fr = pop(fr, obj("a_rau", lambda: V.the_anh("rau_cho", "Bên trong: giỏ rau, cân, bàn tay lựa đồ", "Ảnh minh hoạ: Erwin Verbruggen · CC BY-SA 2.0", 820, 550, 2)),
                 W / 2, 1000, t - (t_tu("c5", "lại") - 0.05), te("c5") - t_tu("c5", "lại") + 0.15)
        for k, (tu, ten, x, y) in enumerate((("cân", "Cái cân", 270, 720), ("giỏ", "Giỏ rau", 810, 760), ("bàn", "Bàn tay lựa đồ", 560, 1350))):
            fr = pop(fr, obj(("cc", ten), lambda ten=ten: V.nhan_chip(ten, V.CAM, V.TRANG, 34)), x, y, t - t_tu("c5", tu), te("c5") - t_tu("c5", tu) + 0.1)
        tc6 = ts("c6") - 0.05; dai6 = te("c6") - ts("c6") + 0.6
        fr = pop(fr, obj("a_xa", lambda: V.the_anh("cho_thu_duc", "Từ xa", "Bùi Thụy Đào Nguyên · CC BY-SA 3.0", 430, 330, -4)), 300, 900, t - tc6, dai6)
        fr = pop(fr, obj("a_gan", lambda: V.the_anh("rau_cho", "Lại gần (ảnh minh hoạ)", "Erwin Verbruggen · CC BY-SA 2.0", 430, 330, 3)), 780, 1130, t - tc6 - 0.35, dai6 - 0.35)
    if t > k1:
        fr = pop(fr, obj("td4", lambda: tieu_de_nen("4", "Điểm thứ tư")), W / 2, 200, t - (k1 + 0.6), 99)
        x, y = P(s["CA"])
        fr = pop(fr, obj("bb_k", lambda: V.bong_bong("“Ăn gì rồi về?”", 44, duoi="trai")), x + 60, y - 230, t - (t_tu("k1", "ăn") - 0.1), te("k1") - t_tu("k1", "ăn") + 0.3)
        if t > t_tu("k2", "thêm"):
            x, y = P(DIEM4)
            fr = pop(fr, obj("them", lambda: V.nhan_chip("+  Thêm điểm dừng", (66, 133, 244), V.TRANG, 34)), x, y + 60, t - t_tu("k2", "nào"), 99)
        if t > te("k2") + 0.3:
            fr = pop(fr, V.obj("cuoi", V.cau_cuoi), W / 2, 1640, t - te("k2") - 0.3, 99)
    fr = L.dan(fr, obj("nguon", nguon_anh), W / 2, H - 14, a=0.9, neo="bc")
    if "sub" not in s: s["sub"] = V.PhuDe(V.S()["moc"])
    fr = s["sub"].ve(fr, t)
    dai = V.S()["moc"]["dai"]
    if t > dai - 0.4: fr = fr * max(0, (dai - t) / 0.4)
    return fr


def _tieu_de_chinh_anh():
    return V.tieu_de_chinh()


def _tieu_de_trang():
    """Tiêu đề chính trên nền trắng (bản đồ phía sau)."""
    from PIL import Image, ImageDraw
    L = V.S()["L"]; a = V.anh_chu("Một chiều ở", 58, (32, 36, 46)); b = V.anh_chu("quận Thủ Đức cũ", 88, V.CAM)
    w = max(a.width, b.width) + 90; h = a.height + b.height + 80
    im = Image.new("RGBA", (w, h)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), 44, fill=(255, 255, 255, 245))
    im.alpha_composite(a, ((w - a.width) // 2, 30)); im.alpha_composite(b, ((w - b.width) // 2, 30 + a.height + 16))
    return L.np_rgba(L.bong(im, 14, 0.35, 8))


if __name__ == "__main__":
    import dung
    moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
    if "--thu" in sys.argv:
        import time
        ds = [float(x) for x in sys.argv[sys.argv.index("--thu") + 1].split(",")]
        for k, tt in enumerate(ds):
            t0 = time.time()
            cv2.imwrite(str(D / "thu" / f"v2_{k:02d}_{tt:05.1f}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            print(k, f"{tt:.1f}s", f"{time.time() - t0:.2f}s", flush=True)
        sys.exit()
    dung.xuat(__file__, "ve_khung", dai=moc["dai"], ra=D / "ThuDuc_mot_buoi_chieu_v2_ban_do.mp4",
              giong=D / "am" / "giong_sfx.wav", nhac=D / "nhac.mp3", nhac_db=-22, so_tien_trinh=10)
