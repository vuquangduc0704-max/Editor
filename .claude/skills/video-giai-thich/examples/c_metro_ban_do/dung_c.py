"""DEMO KIỂU C — bản đồ vệ tinh + số liệu (học từ clip mẫu Nhật An BĐS).  Chủ đề: Metro số 1 sau một năm.
Số liệu: VTC News 18/12/2025 (sau 1 năm: >78.000 lượt tàu, gần 19 triệu lượt khách, vượt >14% kế hoạch);
VnEconomy (duyệt 2007 >17.000 tỷ, 2011 điều chỉnh >47.000 tỷ); chiều dài 19,7 km (2,6 km ngầm + 17,1 km trên cao), 14 ga (3 ngầm).
Chạy:  python dung_c.py            (làm giọng nếu chưa có → dựng → xuất MP4)
"""
import json, math, sys
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")   # examples/<du_an>/ -> video-giai-thich/scripts
sys.path.insert(0, SKILL)
import numpy as np, cv2

D = Path(__file__).parent; DATA = D.parent / "data"
KENH = "BigBoss AI"
KB = {"cau": [
    {"id": "c1", "chu": "Tuyến metro đầu tiên của Thành phố Hồ Chí Minh đã chạy được một năm.", "nghi": 0.2},
    {"id": "c2", "chu": "Vậy sau một năm, metro số 1 đang chở bao nhiêu người?", "nghi": 0.45},
    {"id": "c3", "chu": "Ngày 22 tháng 12 năm 2024, metro Bến Thành – Suối Tiên chính thức vận hành thương mại.", "nghi": 0.35},
    {"id": "c4", "chu": "Tuyến dài 19,7 km, gồm 2,6 km đi ngầm và 17,1 km đi trên cao.", "nghi": 0.3},
    {"id": "c5", "chu": "Có 14 nhà ga. Ba ga ngầm là Bến Thành, Nhà hát Thành phố và Ba Son.", "nghi": 0.3},
    {"id": "c6", "chu": "Từ trung tâm, tuyến vượt sông Sài Gòn, chạy dọc xa lộ Hà Nội, tới Bến xe Suối Tiên.", "nghi": 0.45},
    {"id": "c7", "chu": "Năm 2007, dự án được duyệt với hơn 17.000 tỷ đồng.", "nghi": 0.25},
    {"id": "c8", "chu": "Đến năm 2011, con số này được điều chỉnh lên hơn 47.000 tỷ, gần gấp ba.", "nghi": 0.45},
    {"id": "c9", "chu": "Theo VTC News, sau một năm, tuyến đã chạy hơn 78.000 chuyến tàu,", "nghi": 0.15},
    {"id": "c10", "chu": "phục vụ gần 19 triệu lượt khách, vượt hơn 14% kế hoạch.", "nghi": 0.45},
    {"id": "c11", "chu": "Một tuyến đã chạy. Câu hỏi tiếp theo: bao giờ có tuyến thứ hai?", "nghi": 0.35},
    {"id": "c12", "chu": "Bạn đã đi metro số 1 chưa? Bình luận cho mình biết nhé.", "nghi": 0.3},
]}
TU_KHOA = ["metro", "Bến", "Thành", "Suối", "Tiên", "ngầm", "trên", "cao", "ga", "tỷ", "triệu", "lượt", "kế", "hoạch", "Sài", "Gòn", "thứ", "hai"]

BT = (106.6975693, 10.7707755); ST = (106.81417, 10.8795689)
NGUON_SO = "Nguồn: VTC News 18/12/2025, VnEconomy · Ảnh vệ tinh © Esri, Maxar · Tuyến, ranh giới © OpenStreetMap"

_S = None
def S():
    """Trạng thái lười (mỗi tiến trình nạp 1 lần)."""
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import bando as B, lop_chu as L
        moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
        nen = B.NenVeTinh()
        nen.chuan_bi([(12, (106.2, 10.4, 107.3, 11.4)), (14, (106.58, 10.66, 106.92, 10.98)),
                      (15, (106.66, 10.74, 106.84, 10.91)), (16, (106.672, 10.752, 106.728, 10.80))])
        line, ga = B.tuyen_osm(11919223, DATA)
        phuong = B.vung_osm("R19260503", DATA)
        t = {c["id"]: (c["s"], c["e"]) for c in moc["cau"]}
        _S = dict(B=B, L=L, moc=moc, nen=nen, line=line, ga=ga, phuong=phuong, t=t,
                  sub=L.PhuDeKaraoke(moc, TU_KHOA, y=1420), kenh=L.TenKenh(KENH),
                  nguon=L.Nguon(NGUON_SO), cache={})
    return _S


def obj(key, fn):
    c = S()["cache"]
    if key not in c: c[key] = fn()
    return c[key]


def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def dist_km(a, b):
    return math.hypot((a[0] - b[0]) * 111.32 * math.cos(math.radians(a[1])), (a[1] - b[1]) * 110.57)


def diem_tren_tuyen(line, u):
    """Điểm ở tỉ lệ u (0..1) theo chiều dài tuyến + hướng."""
    d = np.r_[0, np.cumsum([dist_km(line[i], line[i + 1]) for i in range(len(line) - 1)])]
    L = d[-1] * min(max(u, 0), 1); i = min(len(line) - 2, int(np.searchsorted(d, L)) - 1); i = max(0, i)
    f = (L - d[i]) / max(1e-9, d[i + 1] - d[i])
    return (line[i][0] + (line[i + 1][0] - line[i][0]) * f, line[i][1] + (line[i + 1][1] - line[i][1]) * f)


# ---------------- cảnh ----------------
def nen_ban_do(cam, ve_flat=None, ve_man=None, may=0.18):
    s = S(); B = s["B"]; kh = B.Khung(cam)
    fl = B.ve_nen_phang(s["nen"], kh)
    if may: fl = B.may_tren_dat(fl, kh, may)
    if ve_flat: fl = ve_flat(fl, kh)
    fr = B.chieu_man(fl, kh)
    if ve_man: fr = ve_man(fr, kh)
    return B.hoan_thien(fr), kh


def pin(fr, kh, lonlat, ten, t, mau=(255, 140, 30)):
    """Ghim tròn cam + nhãn xanh navy (như mẫu)."""
    L = S()["L"]
    if t < 0: return fr
    x, y = kh.chieu(*lonlat)
    def mk():
        from PIL import Image, ImageDraw
        c = L.chu_anh(ten.upper(), L.F_DAM, 26); w = c.width + 74; h = 54
        im = L.hop_bo(w, h, 8, (18, 40, 110, 235), (110, 160, 255, 255), 2); d = ImageDraw.Draw(im)
        d.ellipse((10, 9, 46, 45), fill=mau + (255,)); d.ellipse((21, 20, 35, 34), fill=(255, 255, 255, 255))
        im.alpha_composite(c, (56, (h - c.height) // 2)); return L.np_rgba(L.bong(im, 8, 0.6))
    im = obj(("pin", ten), mk)
    u = L.back(t / 0.35)
    return L.dan(fr, im, x + im.shape[1] / 2 - 48, y, a=min(1, t / 0.15), s=0.6 + 0.4 * u, neo="cc")


def cham_ga(fr, kh, ga, t, nhip=0.07, mau=(120, 255, 160)):
    for i, (ten, lo, la) in enumerate(ga):
        u = (t - i * nhip) / 0.25
        if u <= 0: continue
        x, y = kh.chieu(lo, la); r = max(2.0, 9 * S()["L"].back(u))
        cv2.circle(fr, (int(x * 4), int(y * 4)), int(r * 4 + 8), (255, 255, 255), -1, cv2.LINE_AA, shift=2)
        cv2.circle(fr, (int(x * 4), int(y * 4)), int(r * 4 - 6), mau, -1, cv2.LINE_AA, shift=2)
    return fr


def phu_toi(fr, a):
    return fr * (1 - 0.45 * a) + np.array((10, 16, 30), np.float32) * 0.45 * a


def canh(t):
    """Chọn cảnh theo thời gian; trả (khung, tiêu đề, phần tử thêm)."""
    s = S(); B, L, T = s["B"], s["L"], s["t"]; line, ga = s["line"], s["ga"]
    t1, t3, t4, t5, t6, t7, t9, t11 = (T[k][0] for k in ("c1", "c3", "c4", "c5", "c6", "c7", "c9", "c11"))
    o = []    # (phần tử, t_local)
    if t < t3 - 0.2:                                                   # S1 mở: mây + toàn cảnh
        u = t / (t3 - 0.2)
        cam = B.Cam.tron(B.Cam(106.755, 10.828, 36, 0.35, -8), B.Cam(106.752, 10.826, 26, 0.5, -14), ease(u))
        fr, kh = nen_ban_do(cam, lambda f, k: B.duong_sang(f, k, line, u=1, a=0.55 + 0.45 * ease(u * 2), day=6))
        fr = B.may_bay_vao(fr, t, 1.8)
        o += [(obj("td1", lambda: L.TieuDe("Metro số 1", "sau một năm chạy")), t - 0.6)]
    elif t < t4 - 0.2:                                                  # S2 Bến Thành: khối nổi phường + ghim ga
        tl = t - (t3 - 0.2); u = tl / (t4 - t3)
        cam = B.Cam.tron(B.Cam(106.700, 10.776, 7.5, 0.45, -10), B.Cam(106.698, 10.775, 5.2, 0.6, -20), ease(u))
        fr, kh = nen_ban_do(cam, lambda f, k: B.duong_sang(f, k, line, u=1, a=0.9, day=8),
                            lambda f, k: B.khoi_noi(f, k, s["phuong"], 70, u=tl / 0.9, a=0.9))
        fr = pin(fr, kh, BT, "Ga Bến Thành", tl - 0.7)
        o += [(obj("chip", lambda: L.ChipNgay("22/12/2024")), tl), (obj("td2", lambda: L.TieuDe("Bến Thành – Suối Tiên", "chính thức chở khách")), tl)]
    elif t < t5 - 0.2:                                                  # S3 tuyến chạy dần + thẻ chiều dài
        tl = t - (t4 - 0.2); u = tl / (t5 - t4)
        cam = B.Cam.tron(B.Cam(106.712, 10.79, 9, 0.5, -30), B.Cam(106.757, 10.83, 22, 0.42, -38), ease(u * 1.15))
        fr, kh = nen_ban_do(cam, lambda f, k: B.duong_sang(f, k, line, u=ease(tl / 3.2), day=7))
        o += [(obj("td3", lambda: L.TieuDe("Dài 19,7 km", "2,6 km đi ngầm")), tl),
              (obj("so3", lambda: L.TheSo("Chiều dài tuyến", "19,7 km", "2,6 km ngầm · 17,1 km trên cao", y=980)), tl - 0.9)]
    elif t < t6 - 0.2:                                                  # S4 14 ga, 3 ga ngầm
        tl = t - (t5 - 0.2); u = tl / (t6 - t5)
        cam = B.Cam.tron(B.Cam(106.735, 10.805, 14, 0.5, -38), B.Cam(106.706, 10.781, 6.5, 0.55, -30), ease((u - 0.35) / 0.6))
        fr, kh = nen_ban_do(cam, lambda f, k: B.duong_sang(f, k, line, u=1, day=7))
        fr = cham_ga(fr, kh, ga, tl - 0.2)
        if u > 0.45:
            for i, g in enumerate(ga[:3]): fr = pin(fr, kh, g[1:], g[0], tl - (t6 - t5) * 0.45 - i * 0.35)
        o += [(obj("td4", lambda: L.TieuDe("14 nhà ga", "3 ga ngầm ở trung tâm")), tl)]
    elif t < t7 - 0.2:                                                  # S5 bay dọc tuyến
        tl = t - (t6 - 0.2); u = tl / (t7 - t6)
        p = diem_tren_tuyen(line, 0.12 + 0.86 * ease(u))
        cam = B.Cam(p[0], p[1], 9.5, 0.66, -42, cy=0.6)
        fr, kh = nen_ban_do(cam, lambda f, k: B.duong_sang(f, k, line, u=1, day=9))
        fr = cham_ga(fr, kh, ga, 9)
        if u > 0.8: fr = pin(fr, kh, ST, "Bến xe Suối Tiên", tl - (t7 - t6) * 0.8)
        o += [(obj("td5", lambda: L.TieuDe("Từ trung tâm", "tới Suối Tiên")), tl)]
    else:                                                               # S6–S8 toàn cảnh tối dần + thẻ
        tl = t - (t7 - 0.2); u = tl / 30
        cam = B.Cam(106.752 + 0.01 * u, 10.826, 24 - 6 * min(1, u), 0.5, -14 - 10 * u)
        fr, kh = nen_ban_do(cam, lambda f, k: B.duong_sang(f, k, line, u=1, day=6))
        fr = cham_ga(fr, kh, ga, 9)
        if t < t9 - 0.2:                                                # S6 vốn
            fr = phu_toi(fr, min(1, (t - t7 + 0.2) / 0.4))
            o += [(obj("td6", lambda: L.TieuDe("Vốn tăng", "gần gấp ba")), t - t7 + 0.2),
                  (obj("bd6", lambda: L.BieuDoCot("Tổng mức đầu tư (tỷ đồng)", [("Duyệt 2007", 17000, "17.000+"), ("Điều chỉnh 2011", 47000, "47.000+")],
                                                   "Nguồn: VnEconomy", y=470, cao=760, mau_cot=[(70, 140, 255), (255, 90, 80)])), t - t7 + 0.1)]
        elif t < t11 - 0.2:                                             # S7 kết quả 1 năm
            tl7 = t - (t9 - 0.2); fr = phu_toi(fr, 1)
            o += [(obj("td7", lambda: L.TieuDe("1 năm vận hành", "gần 19 triệu lượt khách")), tl7),
                  (obj("bao7", lambda: L.TheBao("Theo VTC News · 18/12/2025", "Metro số 1 sau 1 năm vận hành",
                                                "Tuyến vận hành an toàn hơn 78.000 lượt tàu, phục vụ gần 19 triệu lượt hành khách, vượt hơn 14% kế hoạch.",
                                                "gần 19 triệu lượt hành khách", y=480)), tl7),
                  (obj("so7", lambda: L.TheSo("Khách năm đầu", "~19 triệu", "vượt 14% kế hoạch", y=980, x=170, rong=740)), t - T["c10"][0] + 0.1)]
        else:                                                           # S8 kết + bình luận
            tl8 = t - (t11 - 0.2); fr = phu_toi(fr, max(0, 1 - tl8 / 0.6))
            o += [(obj("td8", lambda: L.TieuDe("Bạn đã đi", "metro số 1 chưa?")), tl8)]
            if t > T["c12"][0]:
                fr = binh_luan(fr, t - T["c12"][0])
    return fr, o


def binh_luan(fr, t):
    L = S()["L"]
    def mk():
        from PIL import Image, ImageDraw
        im = L.hop_bo(560, 200, 22, (255, 255, 255, 250), (90, 150, 255, 255), 5); d = ImageDraw.Draw(im)
        d.text((280, 48), "BÌNH LUẬN", font=L.font(L.F_DEN, 64), fill=(40, 100, 245, 255), anchor="mt")
        d.text((280, 132), "ĐÃ ĐI / CHƯA ĐI", font=L.font(L.F_DAM, 30), fill=(30, 40, 70, 255), anchor="mt")
        return L.np_rgba(L.bong(im, 16, 0.6))
    im = obj("bl", mk)
    return L.dan(fr, im, 540, 1060, a=min(1, t / 0.2), s=0.8 + 0.2 * L.back(t / 0.35), neo="cc")


def ve_khung(t):
    s = S(); L = s["L"]
    fr, o = canh(t)
    for el, tl in o: fr = el.ve(fr, tl)
    fr = s["kenh"].ve(fr); fr = s["nguon"].ve(fr)
    fr = s["sub"].ve(fr, t)
    dai = s["moc"]["dai"]
    if t > dai - 0.5: fr = fr * max(0, (dai - t) / 0.5)                # tắt dần cuối
    return fr


if __name__ == "__main__":
    import giong, dung
    if not (D / "am" / "moc.json").exists() or "--giong" in sys.argv:
        giong.lam_giong(KB, D / "am", giong.GIONG_NAM, "+10%")
    moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
    if "--thu" in sys.argv:                                            # xuất vài khung xem thử
        import time
        for k, c in enumerate(moc["cau"]):
            tt = (c["s"] + c["e"]) / 2; t0 = time.time()
            cv2.imwrite(str(D / f"thu_{k:02d}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            print(k, f"{tt:.1f}s", f"{time.time() - t0:.2f}s/khung")
        sys.exit()
    nhac = r"D:\Clip Ai\assets\music\_downloaded\mixkit_deep_urban_1167.mp3"
    dung.xuat(__file__, "ve_khung", dai=moc["dai"], ra=D.parent.parent / "ban_giao" / "Demo_C_ban_do_so_lieu_Metro1.mp4",
              giong=D / "am" / "giong.wav", nhac=nhac, so_tien_trinh=14)
