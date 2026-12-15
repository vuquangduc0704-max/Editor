"""NGUỒN GỐC CỦA QUẬN THỦ ĐỨC — kịch bản Google Doc của anh (15/12/2026). 9:16, 1080x1920, 30 fps. Kiểu I 'cắt dán giấy'.
Ranh giới 3 quận cũ: geoBoundaries VNM ADM2 2020 (OCHA, CC BY 3.0 IGO); phường Thủ Đức 2025: © OpenStreetMap (ODbL).
Nguồn nội dung (theo kịch bản): Tuổi Trẻ, Thanh Niên (守 bia mộ / 首 bài vị), Nghị định 03/CP, Nghị quyết 1111, Báo Chính phủ."""
import json, math, os, sys, zlib
from functools import lru_cache
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")   # copy ra ngoài thì sửa đường dẫn này
sys.path.insert(0, SKILL)
D = Path(__file__).parent
import numpy as np, cv2
from PIL import Image, ImageDraw
import lop_chu as L, phong_cach_cat_dan as P, phong_cach_ban_do as PB
W, H = 1080, 1920
REU, VANG, DO, KEM, GIAY, TRANG = P.REU, P.VANG, P.DO, P.KEM, P.GIAY, P.TRANG
F_HAN = r"C:\Windows\Fonts\msjhbd.ttc"; F_SERIF = None
for _p in Path(SKILL).parent.glob("assets/fonts/NotoSerif*"): F_SERIF = F_SERIF or str(_p)
cl = lambda u: min(max(u, 0.0), 1.0)
ez = lambda u: cl(u) ** 2 * (3 - 2 * cl(u))

# ------------------------------------------------ mốc
@lru_cache(1)
def MOC(): return json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
def _c(i): return next(c for c in MOC()["cau"] if c["id"] == i)
def ts(i): return _c(i)["s"]
def te(i): return _c(i)["e"]
def tt(i, w, lan=1):
    k = 0
    for s, e, x in _c(i)["tu"]:
        if x.strip(",.?!").lower() == w:
            k += 1
            if k == lan: return s
    raise KeyError((i, w))

GOP = [("một ngàn chín trăm lẻ chín", "1909"), ("một ngàn chín trăm chín mươi bảy", "1997"), ("hai ngàn không trăm hai mươi mốt", "2021"),
       ("hai ngàn không trăm hai mươi lăm", "2025"), ("ngày sáu tháng một", "Ngày 6 tháng 1"), ("số hai và chín", "số 2 và 9")]
def moc_sub():
    """Lời đọc viết chữ → phụ đề viết số; ngắt cụm theo dấu câu, tối đa 6 chữ."""
    out = []
    for c in MOC()["cau"]:
        tu = [list(x) for x in c["tu"]]
        for a, b in GOP:
            aw = a.split(); i = 0
            while i + len(aw) <= len(tu):
                doan = [x[2].strip(",.?!").lower() for x in tu[i:i + len(aw)]]
                if doan == aw:
                    duoi = tu[i + len(aw) - 1][2]; duoi = duoi[len(duoi.rstrip(",.?!")):]
                    bw = b.split(); s, e = tu[i][0], tu[i + len(aw) - 1][1]; st = (e - s) / len(bw)
                    tu[i:i + len(aw)] = [[s + st * k, s + st * (k + 1), w + (duoi if k == len(bw) - 1 else "")] for k, w in enumerate(bw)]
                i += 1
        ve = [[]]
        for x in tu:
            ve[-1].append(x)
            if x[2][-1] in ",.?!;": ve.append([])
        cum = []
        for v in ve:
            if not v: continue
            n = math.ceil(len(v) / 6); q = math.ceil(len(v) / n)
            cum += [v[i:i + q] for i in range(0, len(v), q)]
        for k, v in enumerate(cum):
            e = cum[k + 1][0][0] - 0.2 if k + 1 < len(cum) else c["e"]
            out.append({"id": c["id"], "s": v[0][0], "e": e, "tu": v})
    return {"cau": out}

# ------------------------------------------------ tiện ích
_K = {}
def obj(k, fn):
    if k not in _K: _K[k] = fn()
    return _K[k]
def dan(fr, im, x, y, a=1.0, s=1.0, neo="cc"): return L.dan(fr, im, x, y, a=a, s=s, neo=neo) if a > 0.003 else fr
def pop(fr, im, x, y, t, dai=99.0, neo="cc", s1=1.0):
    if t < 0 or t > dai + 0.2: return fr
    return dan(fr, im, x, y, a=cl(t / 0.08) * (1 - cl((t - dai) / 0.2)), s=s1 * (0.55 + 0.45 * P.back(cl(t / 0.35))), neo=neo)
def nhan(fr, t, x, y, dong, kieu="vang", co=80, goc=-2, dai=99.0, **kw):
    """Nhãn giấy, lắc nhẹ liên tục cho khung không đứng yên."""
    dong = (dong,) if isinstance(dong, str) else dong
    n = obj(("n", dong, kieu, co, goc, str(kw)), lambda: P.Nhan(list(dong), kieu, co, goc, seed=zlib.crc32(dong[0].encode()) % 97 + 1, **kw))
    return n.ve(fr, t, x, y + 5 * math.sin(t * 1.7 + x), dai=dai)
def dau(fr, t, x, y, chu, co=64, goc=-8): return obj(("d", chu, co), lambda: P.ConDauVien(chu, co, goc)).ve(fr, t, x, y)
def nguon(fr, t, s): return obj(("ng", s), lambda: P.Nguon(s)).ve(fr, t)
def xoay(im, g): return np.asarray(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).rotate(g, Image.BICUBIC, expand=True)).astype(np.float32)
def ve2x(w, h, fn, bong=8):
    im = Image.new("RGBA", (w * 2, h * 2)); fn(ImageDraw.Draw(im), im); im = im.resize((w, h), Image.LANCZOS)
    return L.np_rgba(L.bong(im, bong, 0.35, 5))

def ve_chu(w, fo):
    """Chữ vẽ trên ô cao cố định → mọi từ chung chân chữ."""
    im = Image.new("RGBA", (int(fo.getlength(w)) + 24, 86)); ImageDraw.Draw(im).text((10, 60), w, font=fo, fill=(70, 40, 26, 255), anchor="ls"); return L.np_rgba(im)

# ------------------------------------------------ đồ vật
def bang_treo(chu1, chu2, mau, mau_chu):
    """Tấm bảng gỗ/sắt treo dây."""
    def f(d, im):
        for x in (170, 670): d.line([(x, 0), (x, 150)], fill=(90, 80, 66, 255), width=10)
        d.rounded_rectangle((10, 140, 830, 620), 40, fill=(70, 52, 36, 255)); d.rounded_rectangle((36, 166, 804, 594), 26, fill=mau + (255,))
        d.rounded_rectangle((58, 188, 782, 572), 18, outline=mau_chu + (255,), width=6)
        d.text((420, 290), chu1, font=L.font(P.F_DEN, 150), fill=mau_chu + (255,), anchor="mm")
        d.text((420, 460), chu2, font=L.font(P.F_DEN, 120), fill=mau_chu + (255,), anchor="mm")
    return ve2x(420, 320, f)
def sap_cho():
    def f(d, im):
        d.rectangle((60, 250, 90, 760), fill=(120, 84, 52, 255)); d.rectangle((830, 250, 860, 760), fill=(120, 84, 52, 255))
        for k in range(8):
            x = 30 + k * 108; m = DO if k % 2 == 0 else GIAY
            d.polygon([(x + 20, 130), (x + 112, 130), (x + 108, 300), (x, 300)], fill=m + (255,)); d.pieslice((x, 262, x + 108, 340), 0, 180, fill=m + (255,))
        d.rectangle((40, 560, 880, 780), fill=(176, 128, 78, 255)); d.rectangle((40, 560, 880, 590), fill=(140, 98, 58, 255))
        for k in range(1, 6): d.line([(40 + k * 140, 590), (40 + k * 140, 780)], fill=(140, 98, 58, 255), width=5)
        rng = np.random.default_rng(2)
        for j, m in enumerate(((70, 150, 70), (236, 140, 40), (200, 50, 50), (240, 200, 70))):
            x0 = 80 + j * 200
            d.polygon([(x0, 500), (x0 + 170, 500), (x0 + 150, 565), (x0 + 20, 565)], fill=(206, 168, 110, 255))
            for _ in range(11):
                x = x0 + 12 + rng.random() * 120; y = 440 + rng.random() * 45; d.ellipse((x, y, x + 44, y + 44), fill=tuple(int(c * (0.88 + 0.12 * rng.random())) for c in m) + (255,))
    return ve2x(460, 400, f)
def sach_bia():
    def f(d, im):
        d.rounded_rectangle((20, 20, 640, 860), 16, fill=(236, 228, 206, 255)); d.rounded_rectangle((0, 0, 620, 840), 16, fill=(126, 60, 42, 255))
        d.rectangle((0, 0, 50, 840), fill=(98, 44, 30, 255)); d.rectangle((90, 50, 580, 790), outline=(226, 190, 120, 255), width=6)
        for k, s in enumerate(("NAM KỲ", "PHONG TỤC", "NHƠN VẬT", "DIỄN CA")): d.text((335, 200 + k * 96), s, font=L.font(F_SERIF or P.F_DEN, 72), fill=(240, 210, 150, 255), anchor="mm")
        d.text((335, 640), "Nguyễn Liên Phong", font=L.font(F_SERIF or P.F_DAM, 42), fill=(240, 210, 150, 255), anchor="mm")
        d.text((335, 720), "1909", font=L.font(P.F_DEN, 60), fill=(240, 210, 150, 255), anchor="mm")
    return ve2x(340, 450, f)
SX0, SY0 = 90, 470   # sách mở: góc trái trên
def sach_mo():
    def f(d, im):
        d.rounded_rectangle((0, 20, 1800, 1300), 20, fill=(126, 60, 42, 255))
        d.polygon([(24, 40), (900, 10), (900, 1250), (24, 1280)], fill=(240, 230, 204, 255)); d.polygon([(1776, 40), (900, 10), (900, 1250), (1776, 1280)], fill=(246, 238, 216, 255))
        for k in range(36):
            g = int(60 * (1 - k / 36)); d.line([(900 - k * 2, 10), (900 - k * 2, 1250)], fill=(240 - g, 230 - g, 204 - g, 255), width=2); d.line([(900 + k * 2, 10), (900 + k * 2, 1250)], fill=(246 - g, 238 - g, 216 - g, 255), width=2)
        for k, s in enumerate(("NAM KỲ", "PHONG TỤC", "NHƠN VẬT", "DIỄN CA")): d.text((450, 300 + k * 120), s, font=L.font(F_SERIF or P.F_DEN, 88), fill=(90, 46, 30, 255), anchor="mm")
        d.line([(260, 800), (640, 800)], fill=(90, 46, 30, 255), width=5)
        d.text((450, 880), "Nguyễn Liên Phong", font=L.font(F_SERIF or P.F_DAM, 58), fill=(90, 46, 30, 255), anchor="mm")
    return ve2x(900, 660, f)
def bia_mo():
    def f(d, im):
        d.rectangle((20, 860, 760, 960), fill=(128, 126, 118, 255)); d.rectangle((80, 800, 700, 870), fill=(150, 148, 140, 255))
        d.rectangle((130, 250, 650, 810), fill=(176, 174, 164, 255)); d.pieslice((130, 40, 650, 470), 180, 360, fill=(176, 174, 164, 255))
        d.rectangle((180, 290, 600, 760), fill=(198, 196, 186, 255)); d.pieslice((180, 100, 600, 490), 180, 360, fill=(198, 196, 186, 255))
        d.text((390, 480), "守", font=ImageFont_han(330), fill=(50, 46, 40, 255), anchor="mm")
    return ve2x(390, 490, f)
def bai_vi():
    def f(d, im):
        v = (222, 176, 74, 255); n = (140, 34, 26, 255)
        d.polygon([(80, 960), (700, 960), (640, 850), (140, 850)], fill=(104, 24, 18, 255)); d.rectangle((170, 800, 610, 860), fill=v)
        d.rectangle((190, 190, 590, 810), fill=n); d.rectangle((215, 215, 565, 785), outline=v, width=9)
        d.polygon([(130, 200), (650, 200), (590, 110), (470, 80), (390, 20), (310, 80), (190, 110)], fill=v); d.ellipse((355, 90, 425, 160), fill=n)
        d.text((390, 490), "首", font=ImageFont_han(310), fill=(250, 214, 120, 255), anchor="mm")
    return ve2x(390, 490, f)
def ImageFont_han(s):
    from PIL import ImageFont
    return ImageFont.truetype(F_HAN, s)
def ong_ta():
    """Dáng người khăn đóng áo dài — hình tượng trưng, không có nét mặt (không dựng chân dung giả)."""
    def f(d, im):
        d.polygon([(250, 330), (450, 330), (560, 1080), (140, 1080)], fill=REU + (255,))
        d.polygon([(255, 340), (90, 700), (170, 740), (300, 480)], fill=REU + (255,)); d.polygon([(445, 340), (610, 700), (530, 740), (400, 480)], fill=REU + (255,))
        d.ellipse((250, 110, 450, 340), fill=(226, 190, 150, 255)); d.pieslice((236, 70, 464, 290), 180, 360, fill=(30, 36, 34, 255)); d.rectangle((236, 170, 464, 206), fill=(30, 36, 34, 255))
        d.line([(350, 350), (470, 480), (490, 1000)], fill=VANG + (255,), width=7)
    return ve2x(350, 550, f)
def kinh_lup():
    def f(d, im):
        d.line([(300, 300), (460, 460)], fill=(90, 60, 40, 255), width=54); d.ellipse((20, 20, 340, 340), fill=(210, 232, 240, 120), outline=REU + (255,), width=30)
        d.arc((70, 70, 290, 290), 190, 250, fill=TRANG + (255,), width=16)
    return ve2x(250, 250, f)
def to_nghi_dinh():
    def f(d, im):
        d.rectangle((10, 10, 690, 890), fill=(252, 250, 244, 255), outline=(190, 186, 176, 255), width=3)
        d.text((350, 90), "CHÍNH PHỦ", font=L.font(P.F_DEN, 46), fill=(40, 40, 40, 255), anchor="mm"); d.line([(250, 130), (450, 130)], fill=(40, 40, 40, 255), width=4)
        d.text((350, 230), "NGHỊ ĐỊNH", font=L.font(P.F_DEN, 74), fill=DO + (255,), anchor="mm"); d.text((350, 320), "03/CP", font=L.font(P.F_DEN, 74), fill=REU + (255,), anchor="mm")
        d.text((350, 410), "06/01/1997", font=L.font(P.F_DEN, 56), fill=REU + (255,), anchor="mm")
        for k in range(7): d.rounded_rectangle((80, 500 + k * 46, 620 - (k % 3) * 70, 514 + k * 46), 6, fill=(206, 204, 196, 255))
    return ve2x(350, 450, f)

# ------------------------------------------------ bản đồ thật
LON0, LAT0, TLE = 106.790, 10.812, 3850   # px / độ
KX = math.cos(math.radians(10.82))
def px(lo, la, tl=1.0, cx=540, cy=850, c=(LON0, LAT0)): return (cx + (lo - c[0]) * KX * TLE * tl, cy - (la - c[1]) * TLE * tl)
@lru_cache(1)
def VUNG():
    q = {}
    for f in json.loads((D / "data" / "quan_cu.json").read_text()):
        q[f["properties"]["shapeName"]] = f["geometry"]["coordinates"][0]
    p = json.loads((D / "data" / "phuong_nom.json").read_text(encoding="utf8"))[0]["geojson"]["coordinates"][0]
    return {"q2": q["Quan 2"], "q9": q["Quan 9"], "td": q["Thu Duc"], "ph": p}
def manh(ten, mau, tl=1.0, xe=True):
    """Mảnh giấy cắt theo đúng ranh giới: (ảnh RGBA, x, y góc trên trái khi không dời)."""
    def mk():
        c = (LON0, LAT0) if tl == 1.0 else (106.7565, 10.8560)
        pts = np.array([px(a, b, tl, c=c) for a, b in VUNG()[ten]]); p0 = np.floor(pts.min(0)) - 16; wh = np.ceil(pts.max(0) - p0).astype(int) + 16
        im = Image.new("RGBA", (wh[0] * 2, wh[1] * 2)); d = ImageDraw.Draw(im); q = [tuple(v) for v in (pts - p0) * 2]
        d.polygon(q, fill=tuple(mau) + (255,)); d.line(q + [q[0]], fill=(252, 250, 244, 255), width=14, joint="curve"); d.line(q + [q[0]], fill=REU + (255,), width=4, joint="curve")
        im = im.resize(tuple(int(v) for v in wh), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
        n = cv2.GaussianBlur(np.random.default_rng(3).standard_normal(a.shape[:2]).astype(np.float32), (0, 0), 1.3) * 9
        a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255); b = L.bong(Image.fromarray(a.astype(np.uint8)), 10, 0.4, 7)
        le = (b.width - wh[0]) / 2
        return L.np_rgba(b), p0[0] - le, p0[1] - le
    return obj(("m", ten, mau, tl), mk)
def dat_manh(fr, ten, mau, dx=0, dy=0, a=1.0, tl=1.0):
    im, x, y = manh(ten, mau, tl); return dan(fr, im, x + dx, y + dy, a=a, neo="tl")
def tam_giua(ten, tl=1.0):
    c = (LON0, LAT0) if tl == 1.0 else (106.7565, 10.8560)
    p = np.array([px(a, b, tl, c=c) for a, b in VUNG()[ten]], np.float32); m = cv2.moments(p.reshape(-1, 1, 2)); return m["m10"] / m["m00"], m["m01"] / m["m00"]

# ------------------------------------------------ cảnh
N = 6
CH = ["Đố anh em", "Cuốn sách năm 1909", "Hai chữ cùng đọc “Thủ”", "Điều còn bỏ ngỏ", "Một huyện thành ba quận", "Cùng tên, khác địa giới"]
MH = lambda fr, x=960, y=440: dan(fr, obj("mh", P.nhan_minh_hoa), x, y)

def c1(fr, t):
    for k, (x, w, b) in enumerate(((285, "chợ", ("CHỢ", "THỦ ĐỨC", (247, 206, 62), REU)), (795, "quận", ("QUẬN", "THỦ ĐỨC", (30, 84, 150), TRANG)))):
        im = obj(("bg", k), lambda b=b: bang_treo(*b)); t0 = 0.15 + 0.25 * k
        y = 640 - 700 * (1 - P.back(cl((t - t0) / 0.6))); g = 5 * math.exp(-max(0, t - t0) * 0.9) * math.sin((t - t0) * 5) + 1.1 * math.sin(t * 1.6 + k)
        n = tt("h1", w); s = 1 + 0.08 * math.sin(math.pi * cl((t - n) / 0.5))
        lui = ez((t - ts("h2") + 0.15) / 0.4)                          # nhường chỗ cho cuốn sách
        fr = dan(fr, xoay(im, g), x + (70 - 140 * k) * -0.2 * lui, y - 130 * lui, s=s * (1 - 0.2 * lui))
    tq = te("h1") - 0.1; t2 = ts("h2")
    if t < t2 + 0.2:
        fr = nhan(fr, t - tt("h1", "chưa"), 540, 930, ("CÁI NÀO", "CÓ TRƯỚC?"), "do", 92, -3, dai=t2 - tt("h1", "chưa") - 0.1)
        if tq <= t < t2:
            u = (t - tq) / (t2 - tq); im = Image.new("RGBA", (440, 440)); d = ImageDraw.Draw(im)
            d.ellipse((20, 20, 420, 420), fill=GIAY + (255,)); d.arc((36, 36, 404, 404), -90, -90 + 360 * (1 - u), fill=DO + (255,), width=34)
            d.text((220, 222), "2" if u < 0.5 else "1", font=L.font(P.F_DEN, 210), fill=REU + (255,), anchor="mm")
            fr = pop(fr, L.np_rgba(im.resize((220, 220), Image.LANCZOS)), 540, 1210, t - tq)
    if t > t2 - 0.1:
        u = t - t2 + 0.1; y = 1120 - (1 - P.ease(cl(u / 0.6))) * 1100
        fr = dan(fr, obj("bia", sach_bia), 320, y); fr = obj("gt", P.GapThu).ve(fr, 0.6 + u, 320, y - 120)
        fr = nhan(fr, t - tt("h2", "sài"), 790, 1010, ("IN Ở", "SÀI GÒN"), "trang", 62, 3)
        fr = nhan(fr, t - tt("h2", "trăm") + 0.2, 790, 1200, ("HƠN", "100 NĂM TRƯỚC"), "vang", 50, -3)
    return MH(fr, 960, 1300)

def c2(fr, t):
    t0 = ts("s1") - 0.3; t4 = ts("s4") - 0.15
    if t < t4 + 0.3:
        ra = ez((t - t4) / 0.3); y0 = SY0 + 120 + 900 * (1 - P.ease(cl((t - t0) / 0.5))) - 1500 * ra
        im = obj("sm", sach_mo); fr = dan(fr, im, 540, y0 + 330)
        lat = cl((t - t0 - 0.5) / 0.6)                                    # trang giấy lật từ phải sang trái
        if 0 < lat < 1:
            c = math.cos(lat * math.pi); xx = 540 + 430 * c; b = 60 * math.sin(lat * math.pi)
            q = np.array([[540, y0 + 12], [xx, y0 + 18 - b], [xx, y0 + 640 - b], [540, y0 + 632]], np.int32)
            cv2.fillPoly(fr, [q], (250, 243, 222) if c < 0 else (226, 216, 190), cv2.LINE_AA); cv2.polylines(fr, [q], True, (150, 130, 100), 2, cv2.LINE_AA)
        fr = obj("lb", lambda: P.LichBoc(104)).ve(fr, t - tt("s1", "một") + 0.1, 235, y0 - 10, 1909, 2026, 0.35) if ra < 0.5 else fr
        if t > tt("s1", "nguyễn"):
            fr = nhan(fr, t - tt("s1", "nguyễn"), 730, y0 + 20, "NGUYỄN LIÊN PHONG", "reu", 44, 2, dai=t4 - tt("s1", "nguyễn") - 0.1)
        fr = nhan(fr, t - tt("s1", "chợ"), 760, y0 + 250, ("CHỢ", "THỦ ĐỨC"), "vang", 70, -3, dai=ts("s2") - tt("s1", "chợ") - 0.1)
        if t > ts("s2") - 0.35:                                           # dải giấy trích 2 câu thơ, viết dần theo lời đọc
            u = P.ease(cl((t - ts("s2") + 0.35) / 0.4)); yb = y0 + 430 + 500 * (1 - u)
            fr = dan(fr, obj("dai", lambda: L.np_rgba(P.giay_xe(990, 270, (250, 244, 224), 12))), 540, yb, a=u)
            fo = L.font(F_SERIF or P.F_DAM, 50)
            for j, (cid, cau) in enumerate((("s2", "Thuở xưa ông Tạ Dương Minh,"), ("s3", "Lập chợ Thủ Đức tại Linh Chiểu rày."))):
                tu = _c(cid)["tu"]; x = 540 - fo.getlength(cau) / 2; y = yb - 100 + 100 * j
                for k, w in enumerate(cau.split()):
                    ww = fo.getlength(w + " ")
                    if j and k in (1, 2, 3):
                        v = ez((t - tu[1][0] - 0.1 - 0.22 * (k - 1)) / 0.22)
                        if v > 0: cv2.rectangle(fr, (int(x - 8), int(y + 4)), (int(x - 8 + (ww + 1) * v), int(y + 74)), VANG, -1)
                    im = obj(("tho", w), lambda: ve_chu(w, fo)); fr = dan(fr, im, x - 10, y, a=cl((t - tu[k][0] + 0.1) / 0.2), neo="tl"); x += ww
        return fr
    # s4: trục thời gian chợ trước – quận sau
    u = t - t4 - 0.2; y = 1010; x1, x2 = 250, 830
    vx = int(90 + 900 * ez(u / 0.6)); cv2.line(fr, (90, y), (vx, y), REU, 8, cv2.LINE_AA)
    for k, (x, nam, w) in enumerate(((x1, "1909", "đức"), (x2, "1997", "quận"))):
        ta = tt("s4", w) - 0.15 if k else ts("s4") + 0.15
        if t > ta: cv2.circle(fr, (x, y), int(20 * P.back(cl((t - ta) / 0.3))), DO, -1, cv2.LINE_AA)
        fr = nhan(fr, t - ta, x, y + 110, nam, "trang", 84, -3 + 5 * k)
        im = obj(("bg", k), lambda: bang_treo(*(("CHỢ", "THỦ ĐỨC", (247, 206, 62), REU), ("QUẬN", "THỦ ĐỨC", (30, 84, 150), TRANG))[k]))
        fr = pop(fr, im, x, y - 220, t - ta)
    fr = dau(fr, t - tt("s4", "trước"), 350, 560, "CHỢ CÓ TRƯỚC!", 72, -7)
    fr = nhan(fr, t - tt("s4", "quận") - 0.25, 830, y + 245, "quận ra đời sau", "reu", 60, 2)
    return MH(fr)

def _hai_chu(fr, t, t0, y=850, s=1.0):
    for k, (x, im, tn, w) in enumerate(((290, "bm", "BIA MỘ", "bia"), (790, "bv", "BÀI VỊ", "bài"))):
        ta = tt("t5", w) - 0.15 if t0 is None else t0; an = t - ta if t0 is None else 9
        fr = pop(fr, obj(im, bia_mo if k == 0 else bai_vi), x, y + 5 * math.sin(t * 1.5 + k * 2), an)
        fr = nhan(fr, an - 0.2, x, y - 305, tn, "trang", 52, -2 + 4 * k)
        fr = nhan(fr, (t - tt("t5", "thủ")) if t0 is None else 9, x, y + 300, ("“THỦ”",), "vang", 80, 2 - 4 * k)
    return fr

GT = ("MỘT CÁCH GIẢI THÍCH VỀ TÊN GỌI",)
def c3(fr, t):
    fr = nhan(fr, t - ts("t2") + 0.1, 540, 440, GT, "reu", 38, 0)
    if t < ts("t2") + 0.1:
        u = t - ts("t1")
        fr = nhan(fr, t - tt("t1", "thủ"), 290, 780, "THỦ", "vang", 140, -4, dai=ts("t2") - tt("t1", "thủ") - 0.1)
        fr = nhan(fr, t - tt("t1", "đức"), 780, 810, "ĐỨC", "vang", 140, 4, dai=ts("t2") - tt("t1", "đức") - 0.1)
        fr = nhan(fr, t - tt("t1", "đâu"), 540, 1110, "TỪ ĐÂU MÀ CÓ?", "do", 84, -2, dai=ts("t2") - tt("t1", "đâu") - 0.1)
        return fr
    if t < ts("t4") - 0.15:
        fr = pop(fr, obj("ot", ong_ta), 260, 880, t - ts("t2") - 0.15)
        fr = nhan(fr, t - tt("t2", "tạ"), 260, 1230, "TẠ DƯƠNG MINH", "trang", 50, -2)
        tb = tt("t3", "đặt"); u = ez((t - tb) / 0.7)                      # tên hiệu bay từ người sang bảng chợ
        fr = pop(fr, obj("sap", sap_cho), 770, 960, t - ts("t3") + 0.1)
        x = 690 + (770 - 690) * u; yy = 660 + (735 - 660) * u - 90 * math.sin(math.pi * u)
        fr = nhan(fr, t - tt("t2", "tên") - 0.25, 720, 560, "tên hiệu", "trang", 70, 2, dai=tb - tt("t2", "tên") - 0.2)
        fr = nhan(fr, t - tt("t2", "thủ"), x, yy + 10, "THỦ ĐỨC", "vang", 92, -2)
        if t > tb + 0.6: fr = nhan(fr, t - tb - 0.6, 770, 1235, "CHỢ THỦ ĐỨC", "do", 56, 2)
        return MH(fr, 960, 520)
    if t < ts("t5") - 0.05:
        x = 540 + 120 * math.sin((t - ts("t4")) * 2.4); fr = nhan(fr, t - ts("t4"), 540, 800, ("CHI TIẾT", "LẠ"), "do", 150, -3)
        return pop(fr, obj("kl", kinh_lup), x + 170, 1080, t - ts("t4") - 0.2)
    fr = _hai_chu(fr, t, None)
    fr = nhan(fr, t - tt("t5", "giống"), 540, 1290, "ĐỌC GIỐNG", "reu", 50, 0, dai=tt("t5", "khác") - tt("t5", "giống") - 0.2)
    fr = nhan(fr, t - tt("t5", "khác") + 0.1, 540, 1290, "VIẾT KHÁC NHAU", "do", 58, 0)
    return MH(fr, 540, 850)

def c4(fr, t):
    fr = nhan(fr, 9, 540, 440, GT, "reu", 38, 0)
    t2 = ts("b2") - 0.1
    if t < t2:
        fr = _hai_chu(fr, t, 0)
        return nhan(fr, t - tt("b1", "câu") + 0.1, 540, 850, "?", "do", 190, -6)
    fr = pop(fr, obj("ot", ong_ta), 240, 850, t - t2)
    fr = nhan(fr, t - tt("b2", "đức") + 0.15, 705, 640, "THỦ ĐỨC", "vang", 104, -3)
    fr = nhan(fr, t - tt("b2", "tên"), 705, 830, "tên hiệu của ông?", "trang", 80, 2)
    fr = nhan(fr, t - te("b2") + 0.1, 705, 1035, "?", "do", 170, 5)
    return dau(MH(fr, 960, 520), t - tt("b3", "bàn") + 0.1, 540, 1240, "CÒN BÀN LUẬN", 76, -5)

M2, M9, MT, MX = (236, 150, 84), (126, 178, 140), VANG, (214, 208, 190)
def c5(fr, t):
    ta = tt("q2", "chia") if True else 0; t1 = ts("q2") - 0.2
    if t < ta - 0.1:
        fr = nhan(fr, t - tt("q1", "ngày"), 540, 520, "CÓ NGÀY THÁNG RÕ RÀNG", "vang", 58, -2, dai=ts("q2") + 2.2 - tt("q1", "ngày"))
        fr = obj("dh", lambda: P.DongHoLat(6, 1, 1997, 120)).ve(fr, t - t1, 540, 760, 0.75) if t > t1 else pop(fr, obj(("bg", 1), lambda: bang_treo("QUẬN", "THỦ ĐỨC", (30, 84, 150), TRANG)), 540, 860 + 6 * math.sin(t * 2), t - ts("q1") + 0.2, s1=1.5)
        return pop(fr, obj("nd", to_nghi_dinh), 540, 1100, t - tt("q2", "chính") + 0.1)
    tb = tt("q2", "ba") - 0.15; u = P.back(cl((t - tb) / 0.6)) if t > tb else 0
    vao = t - ta + 0.1; a = cl(vao / 0.25); ro = 1.3 * math.sin(t * 1.5)
    mau = lambda m: m if t > tb else VANG
    for ten, m, dx, dy in (("q2", M2, -60, 60), ("q9", M9, 75, 35), ("td", MT, -55, -65)):
        fr = dat_manh(fr, ten, mau(m), dx * u, dy * u + ro, a)
    fr = nhan(fr, t - tt("q2", "huyện"), 540, 860, "HUYỆN THỦ ĐỨC", "reu", 70, -2, dai=tb - tt("q2", "huyện") - 0.15)
    for ten, chu, dx, dy, t0, ox, oy, co in (("q2", "QUẬN 2", -60, 60, tt("q3", "2" if False else "hai", 2), 0, 0, 56), ("q9", "QUẬN 9", 75, 35, tt("q3", "chín"), 0, 0, 56), ("td", "QUẬN THỦ ĐỨC", -55, -65, tt("q4", "thủ"), 40, 0, 50)):
        x, y = tam_giua(ten); fr = nhan(fr, t - t0, x + dx + ox, y + dy + oy, chu, "do" if ten == "td" else "trang", co, -2)
    fr = nhan(fr, t - tb, 300, 1268, "TÁCH THÀNH 3 QUẬN", "reu", 44, -2)
    return dau(fr, t - tt("q4", "giữ"), 770, 1235, "GIỮ TÊN CŨ", 56, -6)

def c6(fr, t):
    t2 = ts("p2") - 0.15; t3 = ts("p3") - 0.15
    if t < t2:
        tg = tt("p1", "hợp") - 0.1; u = 1 - P.back(cl((t - tg) / 0.5)) if t > tg else 1; k = ez((t - tg - 0.25) / 0.35)
        for ten, m, dx, dy in (("q2", M2, -60, 60), ("q9", M9, 75, 35), ("td", MT, -55, -65)):
            mm = tuple(int(a + (b - a) * round(k * 4) / 4) for a, b in zip(m, VANG)); fr = dat_manh(fr, ten, mm, dx * u, dy * u + 1.3 * math.sin(t * 1.5))
        for ten, chu, dx, dy, ox in (("q2", "QUẬN 2", -60, 60, 0), ("q9", "QUẬN 9", 75, 35, 0), ("td", "QUẬN THỦ ĐỨC", -55, -65, 40)):
            x, y = tam_giua(ten); fr = nhan(fr, 9 if t < tg else 9 + t - tg, x + dx + ox, y + dy, chu, "do" if ten == "td" else "trang", 56 if ten != "td" else 50, -2, dai=9)
        fr = nhan(fr, t - tt("p1", "thành", 2) + 0.05, 540, 1255, "THÀNH PHỐ THỦ ĐỨC", "do", 78, -2)
        return nhan(fr, t - tt("p1", "hai") if t > tt("p1", "hai") else -1, 860, 470, "2021", "trang", 100, -4)
    if t < t3:
        z = 1.6; u = P.ease(cl((t - t2) / 0.5))
        fr = dat_manh(fr, "td", MX, 0, 60 * (1 - u), u, z)
        fr = nhan(fr, t - t2 - 0.2, 250, 480, "2025", "trang", 100, -4)
        x, y = tam_giua("td", z); fr = nhan(fr, t - t2 - 0.5, 800, 560, "ranh quận cũ", "reu", 56, 2)
        tp = tt("p2", "phường") - 0.1
        if t > tp:
            s = P.back(cl((t - tp) / 0.4)); fr = dat_manh(fr, "ph", VANG, 0, -60 * (1 - s), cl((t - tp) / 0.15), z)
            x, y = tam_giua("ph", z); v = ez((t - tp - 0.15) / 0.3); x2, y2 = 830, 1080
            if v > 0: cv2.line(fr, (int(x), int(y)), (int(x + (x2 - x) * v), int(y + (y2 - y) * v)), DO, 7, cv2.LINE_AA); cv2.circle(fr, (int(x), int(y)), 13, DO, -1, cv2.LINE_AA)
            fr = nhan(fr, t - tp - 0.35, x2, y2, ("PHƯỜNG", "THỦ ĐỨC"), "do", 66, 2)
        return nhan(fr, t - tt("p2", "một"), 540, 1260, "MỘT PHẦN ĐỊA BÀN QUẬN CŨ", "vang", 54, -1)
    # kết: hỏi người xem
    fr = dat_manh(fr, "td", MX, 0, 0, 0.55, 1.6)
    fr = nhan(fr, t - tt("p3", "quận") + 0.1, 540, 490, "HỒI ĐÓ", "trang", 84, -3)
    fr = nhan(fr, t - tt("p3", "anh"), 540, 725, ("BẠN Ở", "PHƯỜNG NÀO?"), "vang", 104, -2)
    ng = obj("nq", lambda: [P.nguoi_que(210, m) for m in (REU, DO, (30, 84, 150), REU, (176, 110, 30))])
    for k, im in enumerate(ng):
        t0 = ts("p4") + 0.18 * k; y = 1120 - 22 * abs(math.sin(max(0, t - t0) * 3.2 + k))
        fr = pop(fr, im, 200 + 170 * k, y, t - t0)
        fr = pop(fr, obj("bn", lambda: P.bong_noi(110)), 235 + 170 * k, y - 150, t - t0 - 0.7 - 0.1 * k)
    return nhan(fr, t - tt("p4", "danh") + 0.1, 540, 1290, "ĐIỂM DANH NHA!", "do", 70, -2)

CANH = [c1, c2, c3, c4, c5, c6]; DAU = ["h1", "s1", "t1", "b1", "q1", "p1"]
def bat_dau(k): return 0.0 if k == 0 else ts(DAU[k]) - 0.35
def nguon_cua(k, t):
    if k == 1: return "Nam Kỳ phong tục nhơn vật diễn ca · in năm 1909"
    if k == 2 and t > ts("t2"): return "Theo Thanh Niên" if t > ts("t5") else "Theo Tuổi Trẻ (2020)"
    if k == 3: return "Theo Thanh Niên"
    if k == 4: return "Nghị định 03/CP · 06/01/1997" + (" · Ranh giới: geoBoundaries/OCHA" if t > tt("q2", "chia") else "")
    if k == 5 and t < ts("p2") - 0.15: return "Nghị quyết 1111 (2020) · Ranh giới: geoBoundaries/OCHA"
    if k == 5 and t < ts("p3"): return "Báo Chính phủ (2025) · Ranh phường © OpenStreetMap"
def canh(k, t, chuyen=False):
    fr = CANH[k](P.nen(), t)
    fr = obj(("tc", k), lambda: P.ThanhChuong("Nguồn gốc quận Thủ Đức", CH[k], k + 1, N)).ve(fr, 9 if k else t)
    s = nguon_cua(k, t)
    return nguon(fr, 9, s) if s else fr
def ve_khung(t):
    cv2.setNumThreads(1)
    k = max(i for i in range(N) if t >= bat_dau(i)); fr = canh(k, t); b = bat_dau(k)
    if k and t < b + 0.4:                                                # tờ giấy vàng quét ngang
        u = (t - b) / 0.4; cu = canh(k - 1, b - 0.01) if u < 0.5 else fr
        g = obj("quet", lambda: L.np_rgba(P.giay_xe(1400, H + 80, VANG, 5, bien=16)))
        fr = dan(cu, g, 540 + (0.5 - u) * 2 * 1300, H / 2)
    if not os.environ.get("KHONG_SUB"):
        fr = obj("sub", lambda: PB.PhuDeVienDen(moc_sub(), ["thủ", "đức", "tạ", "dương", "minh", "nguyễn", "liên", "phong", "chợ", "quận", "huyện", "phường", "linh", "chiểu"], y=1425, co=56, toi_da=6)).ve(fr, t)
    dai = MOC()["dai"]
    return fr * cl((dai - t) / 0.35) if t > dai - 0.35 else fr

if __name__ == "__main__":
    import dung
    if "--thu" in sys.argv:
        import time
        for f in (D / "thu").glob("*.jpg"): f.unlink()
        ims = []
        for x in sys.argv[sys.argv.index("--thu") + 1].split(","):
            t0 = time.time(); im = np.clip(ve_khung(float(x)), 0, 255).astype(np.uint8); dt = time.time() - t0
            im = cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA)[..., ::-1].copy(); cv2.putText(im, f"{float(x):.1f}", (8, 26), 0, 0.8, (0, 0, 255), 2); ims.append(im); print(x, f"{dt:.2f}s", flush=True)
        for i in range(0, len(ims), 8):
            h = ims[i:i + 8] + [np.zeros_like(ims[0])] * (8 - len(ims[i:i + 8])); cv2.imwrite(str(D / "thu" / f"tong_{i // 8}.jpg"), np.vstack([np.hstack(h[:4]), np.hstack(h[4:])]), [1, 88])
        sys.exit()
    ra = sys.argv[sys.argv.index("--ra") + 1] if "--ra" in sys.argv else str(D.parent / "ThuDuc_nguon_goc_v1.mp4")
    dung.xuat(__file__, "ve_khung", dai=MOC()["dai"], ra=ra, giong=D / "am" / "giong_sfx.wav", nhac=D / "am" / "nhac.wav", nhac_db=-19, so_tien_trinh=12)
