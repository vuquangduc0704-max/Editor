"""DEMO KIỂU A — bản đồ vệ tinh màu tự nhiên + vùng màu + tiêu đề số tròn cam + thẻ chỉ số icon (học từ clip mẫu Metro TP.HCM).
Chủ đề: TP.HCM mới sau hợp nhất (1/7/2025).
Số liệu (báo chí, đã đối chiếu): diện tích ~6.772 km² = TP.HCM cũ ~2.095 + Bình Dương ~2.694,4 + Bà Rịa–Vũng Tàu ~1.983,19 km²;
dân số gần 14 triệu; 168 đơn vị cấp xã = 113 phường + 54 xã + 1 đặc khu (Côn Đảo) — NQ 1685/NQ-UBTVQH15; metro số 1: 19,7 km, 14 ga.
Ranh giới tỉnh cũ: geoBoundaries (CC BY 4.0); ranh TP mới, tuyến metro: © OpenStreetMap.
Phần MC / flycam của kiểu A: không có tư liệu → demo thay bằng cảnh bay trên ảnh vệ tinh; phụ đề trái kiểu MC dùng xuyên suốt.
"""
import json, math, sys
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")   # examples/<du_an>/ -> video-giai-thich/scripts
sys.path.insert(0, SKILL)
import numpy as np, cv2

D = Path(__file__).parent; DATA = D.parent / "data"
KB = {"cau": [
    {"id": "a1", "chu": "Từ ngày 1 tháng 7 năm 2025, bản đồ Thành phố Hồ Chí Minh đã được vẽ lại.", "nghi": 0.35},
    {"id": "a2", "chu": "Thành phố Hồ Chí Minh cũ, Bình Dương và Bà Rịa – Vũng Tàu hợp nhất thành một.", "nghi": 0.35},
    {"id": "a3", "chu": "Tổng diện tích khoảng 6.772 km², dân số gần 14 triệu người.", "nghi": 0.4},
    {"id": "a4", "chu": "Phía bắc là Bình Dương cũ, rộng hơn 2.694 km².", "nghi": 0.3},
    {"id": "a5", "chu": "Phía đông nam là Bà Rịa – Vũng Tàu cũ, hơn 1.983 km², mở thẳng ra biển.", "nghi": 0.35},
    {"id": "a6", "chu": "Thành phố mới có 168 đơn vị cấp xã: 113 phường, 54 xã và đặc khu Côn Đảo.", "nghi": 0.4},
    {"id": "a7", "chu": "Còn đường sắt đô thị, metro số 1 dài 19,7 km với 14 nhà ga vẫn là tuyến duy nhất đang chạy.", "nghi": 0.35},
    {"id": "a8", "chu": "Theo dõi kênh để xem tấm bản đồ này còn thay đổi thế nào nhé.", "nghi": 0.3},
]}
TU_KHOA = ["Bình", "Dương", "Bà", "Rịa", "Vũng", "Tàu", "hợp", "nhất", "diện", "tích", "phường", "xã", "đặc", "khu", "metro", "biển", "Côn", "Đảo"]
NGUON = "Ảnh vệ tinh © Esri, Maxar · Ranh giới © OpenStreetMap, geoBoundaries · Số liệu: NQ 1685/NQ-UBTVQH15, báo chí"

BD_C, BR_C, HC_C = (255, 70, 90), (40, 220, 150), (70, 140, 255)
_S = None


def S():
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import bando as B, lop_chu as L
        from shapely.geometry import shape, box
        from shapely.ops import unary_union
        moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
        nen = B.NenVeTinh(kieu="tu_nhien")
        nen.chuan_bi([(9, (103.5, 7.0, 110.0, 14.5)), (10, (104.6, 8.6, 108.8, 12.9)), (12, (106.2, 10.2, 107.7, 11.6)),
                      (14, (106.58, 10.66, 106.92, 10.98))])
        hcm_moi = shape(json.loads((DATA / "hcm_moi.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"])
        land = unary_union([shape(f["geometry"]).intersection(box(104.5, 8, 110, 13.5)) for f in
                            json.loads((DATA / "ne_10m_land.geojson").read_text(encoding="utf-8"))["features"]
                            if shape(f["geometry"]).intersects(box(104.5, 8, 110, 13.5))])
        hcm_moi = hcm_moi.intersection(land.buffer(0.004))
        cu = {f["properties"]["shapeName"]: shape(f["geometry"]) for f in json.loads((DATA / "vn_adm1_cu.geojson").read_text(encoding="utf-8"))["features"]}
        line, ga = B.tuyen_osm(11919223, DATA)
        t = {c["id"]: (c["s"], c["e"]) for c in moc["cau"]}
        _S = dict(B=B, L=L, moc=moc, nen=nen, hcm=hcm_moi, bd=cu["Bình Dương"], br=cu["Bà Rịa–Vũng Tàu"].intersection(land.buffer(0.004)),
                  hc=cu["Ho Chi Minh"], line=line, ga=ga, t=t, cache={},
                  sub=L.PhuDeTrai(moc, TU_KHOA, x=80, y=1520, co=46, rong=880), nguon=L.Nguon(NGUON))
    return _S


def obj(k, fn):
    c = S()["cache"]
    if k not in c: c[k] = fn()
    return c[k]


def ez(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def vien_trang(flat, kh, g, u=1.0, a=1.0):
    """Viền trắng mảnh vẽ dần (u) như mẫu kiểu A."""
    B = S()["B"]
    if a <= 0: return flat
    m = np.zeros(flat.shape[:2], np.uint8)
    for p in B._da_giac(g):
        if p.area < 2e-4: continue
        pts = kh.flats(p.exterior.coords)
        if u < 1:
            seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; pts = pts[:max(2, int(np.searchsorted(seg, seg[-1] * u)))]
        cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], u >= 1, 255, 4, cv2.LINE_AA, shift=2)
    k = (m.astype(np.float32) / 255 * a)[..., None]
    gl = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 5)[..., None] * a * 0.6
    return np.clip(flat * (1 - k) + 255 * k + 255 * gl * 0.5, 0, 255)


def nhan_vung(fr, kh, lonlat, ten, t, mau):
    L = S()["L"]
    if t < 0: return fr
    def mk():
        from PIL import ImageDraw
        c = L.chu_anh(ten.upper(), L.F_DEN, 34)
        im = L.hop_bo(c.width + 40, c.height + 26, 8, (20, 20, 24, 225)); ImageDraw.Draw(im).rectangle((0, 0, 8, im.height), fill=mau + (255,))
        im.alpha_composite(c, (24, 13)); return L.np_rgba(L.bong(im, 10, 0.6))
    im = obj(("nv", ten), mk); x, y = kh.chieu(*lonlat)
    return L.dan(fr, im, x, y, a=min(1, t / 0.2), s=0.85 + 0.15 * L.back(t / 0.3), neo="cc")


def canh(t):
    s = S(); B, L, T = s["B"], s["L"], s["t"]
    a = {k: T[k][0] for k in T}
    o = []
    WIDE = B.Cam(106.98, 10.84, 150, 0.0, cy=0.42)
    hien = lambda k: (t - a[k] + 0.15)
    if t < a["a2"] - 0.2:                                             # A1: viền TP mới vẽ dần
        u = t / (a["a2"] - 0.2)
        cam = B.Cam.tron(B.Cam(106.98, 10.84, 230, 0.0, cy=0.42), WIDE, ez(u))
        kh = B.Khung(cam); fl = B.ve_nen_phang(s["nen"], kh)
        fl = B.to_vung(fl, kh, s["hcm"], (255, 255, 255), a=0.18 * ez(u * 2), vien=(255, 255, 255), day=2)
        fl = vien_trang(fl, kh, s["hcm"], u=ez(t / 2.2))
        fr = B.hoan_thien(B.chieu_man(fl, kh))
        o += [(obj("nk", lambda: L.NhanKhoi("TP Hồ Chí Minh", y=1060)), t - 1.2)]
    elif t < a["a4"] - 0.2:                                           # A2–A3: 3 vùng cũ tô màu + thẻ chỉ số
        tl = t - (a["a2"] - 0.2)
        cam = B.Cam.tron(WIDE, B.Cam(106.98, 10.84, 140, 0.0, cy=0.42), ez(tl / 8))
        kh = B.Khung(cam); fl = B.ve_nen_phang(s["nen"], kh)
        for i, (g, c) in enumerate([(s["hc"], HC_C), (s["bd"], BD_C), (s["br"], BR_C)]):
            fl = B.to_vung(fl, kh, g, c, a=0.85 * ez((tl - 0.3 - i * 0.9) / 0.5), vien=(255, 255, 255), day=3)
        fl = vien_trang(fl, kh, s["hcm"])
        fr = B.hoan_thien(B.chieu_man(fl, kh))
        for i, (ten, ll, c) in enumerate([("TP.HCM cũ", (106.66, 10.80), HC_C), ("Bình Dương cũ", (106.65, 11.17), BD_C), ("Bà Rịa – Vũng Tàu cũ", (107.22, 10.55), BR_C)]):
            fr = nhan_vung(fr, kh, ll, ten, tl - 0.5 - i * 0.9, c)
        if t > a["a3"] - 0.2:
            fr = fr * 0.8
            o += [(obj("cs1", lambda: L.TheChiSo("ga", "Tổng diện tích", "6.772 km²", y=1120)), hien("a3")),
                  (obj("cs2", lambda: L.TheChiSo("nguoi", "Dân số", "gần 14 triệu", y=1320)), t - (a["a3"] + 1.8))]
    elif t < a["a5"] - 0.2:                                           # A4: Bình Dương cũ
        tl = t - (a["a4"] - 0.2)
        cam = B.Cam.tron(B.Cam(106.98, 10.84, 140, 0.0, cy=0.42), B.Cam(106.68, 11.17, 72, 0.25, -8, cy=0.45), ez(tl / 1.6))
        kh = B.Khung(cam); fl = B.ve_nen_phang(s["nen"], kh)
        fl = B.to_vung(fl, kh, s["bd"], BD_C, a=0.75, vien=(255, 255, 255), day=4)
        fl = vien_trang(fl, kh, s["hcm"], a=0.7)
        fr = B.hoan_thien(B.chieu_man(fl, kh))
        o += [(obj("ts1", lambda: L.TieuDeSo(1, "Bình Dương cũ", "", [("Diện tích", "2.694 km²")], y=230, mau=(255, 110, 120))), tl)]
    elif t < a["a6"] - 0.2:                                           # A5: Bà Rịa – Vũng Tàu cũ
        tl = t - (a["a5"] - 0.2)
        cam = B.Cam.tron(B.Cam(106.68, 11.17, 72, 0.25, -8, cy=0.45), B.Cam(107.28, 10.56, 68, 0.25, 6, cy=0.45), ez(tl / 1.8))
        kh = B.Khung(cam); fl = B.ve_nen_phang(s["nen"], kh)
        fl = B.to_vung(fl, kh, s["br"], BR_C, a=0.75, vien=(255, 255, 255), day=4)
        fl = vien_trang(fl, kh, s["hcm"], a=0.7)
        fr = B.hoan_thien(B.chieu_man(fl, kh))
        o += [(obj("ts2", lambda: L.TieuDeSo(2, "Bà Rịa – Vũng Tàu cũ", "", [("Diện tích", "1.983 km²")], y=230, mau=(70, 235, 160))), tl)]
    elif t < a["a7"] - 0.2:                                           # A6: 168 đơn vị
        tl = t - (a["a6"] - 0.2)
        cam = B.Cam.tron(B.Cam(107.28, 10.56, 68, 0.25, 6, cy=0.45), B.Cam(106.98, 10.84, 140, 0.0, cy=0.42), ez(tl / 1.8))
        kh = B.Khung(cam); fl = B.ve_nen_phang(s["nen"], kh)
        fl = B.to_vung(fl, kh, s["hcm"], (255, 190, 40), a=0.5, vien=(255, 255, 255), day=3)
        fr = B.hoan_thien(B.chieu_man(fl, kh))
        o += [(obj("ts3", lambda: L.TieuDeSo(3, "168 đơn vị cấp xã", "", [("Phường", "113"), ("Xã", "54"), ("Đặc khu", "1")], y=230)), tl),
              (obj("cs3", lambda: L.TheChiSo("ga", "Đặc khu", "Côn Đảo", y=1200)), t - (a["a6"] + 3.2))]
    else:                                                             # A7–A8: metro số 1
        tl = t - (a["a7"] - 0.2)
        cam = B.Cam.tron(B.Cam(106.98, 10.84, 140, 0.0, cy=0.42), B.Cam(106.755, 10.826, 21, 0.3, -12, cy=0.47), ez(tl / 2.2))
        if t > a["a8"] - 0.2:
            cam = B.Cam.tron(cam, B.Cam(106.98, 10.84, 150, 0.0, cy=0.42), ez((t - a["a8"] + 0.2) / 3.5))
        kh = B.Khung(cam); fl = B.ve_nen_phang(s["nen"], kh)
        fl = vien_trang(fl, kh, s["hcm"], a=0.8)
        fl = B.duong_sang(fl, kh, s["line"], (255, 130, 30), u=ez((tl - 1.6) / 2.5), day=6, glow=6)
        fr = B.chieu_man(fl, kh)
        for i, (ten, lo, la) in enumerate(s["ga"]):
            u = (tl - 1.6 - 2.5 * i / 14) / 0.25
            if u > 0:
                x, y = kh.chieu(lo, la); r = max(2, 7 * min(1.2, L.back(u)))
                cv2.circle(fr, (int(x * 4), int(y * 4)), int(r * 4), (255, 150, 60), -1, cv2.LINE_AA, shift=2)
        fr = B.hoan_thien(fr)
        if t < a["a8"] - 0.2:
            o += [(obj("ts4", lambda: L.TieuDeSo(4, "Metro số 1", "(Bến Thành - Suối Tiên)", [("Chiều dài", "19,7 km"), ("Số nhà ga", "14")], y=230)), tl)]
        else:
            o += [(obj("nk2", lambda: L.NhanKhoi("Theo dõi kênh", y=1060, co=62)), t - a["a8"] - 0.3)]
    return fr, o


def ve_khung(t):
    s = S()
    fr, o = canh(t)
    for el, tl in o: fr = el.ve(fr, tl)
    fr = s["sub"].ve(fr, t); fr = s["nguon"].ve(fr)
    dai = s["moc"]["dai"]
    if t > dai - 0.5: fr = fr * max(0, (dai - t) / 0.5)
    return fr


if __name__ == "__main__":
    import giong, dung
    if not (D / "am" / "moc.json").exists() or "--giong" in sys.argv:
        giong.lam_giong(KB, D / "am", giong.GIONG_NU, "+8%")
    moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
    if "--thu" in sys.argv:
        import time
        for k, c in enumerate(moc["cau"]):
            for j, tt in enumerate([c["s"] + 0.6, c["e"] - 0.3]):
                t0 = time.time()
                cv2.imwrite(str(D / f"thu_{k:02d}{j}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
                print(k, j, f"{tt:.1f}s", f"{time.time() - t0:.2f}s")
        sys.exit()
    dung.xuat(__file__, "ve_khung", dai=moc["dai"], ra=D.parent.parent / "ban_giao" / "Demo_A_ban_do_TPHCM_moi.mp4",
              giong=D / "am" / "giong.wav", nhac=r"D:\Clip Ai\assets\music\_downloaded\mixkit_better_times_are_coming_440.mp3", so_tien_trinh=12)
