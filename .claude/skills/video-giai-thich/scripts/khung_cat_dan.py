"""KHUNG DỰNG CHUNG cho clip kiểu I 'cắt dán giấy' (rút từ clip Nguồn gốc quận Thủ Đức) — dùng cho series nhiều tập.
Trong file dựng:
    import khung_cat_dan as K; from khung_cat_dan import *
    K.cau_hinh(D, series="Xe Ôm Biết Tuốt · Tập 01", chuong=[...tên], dau=["a1","b1",...id câu mở mỗi chương], canh=lambda: [c1, c2...],
               nguon=lambda k, t: "..."|None, tu_khoa=[...], gop=[("mười chín","19")], mau_tren=(60,24,18), mau_quet=(222,64,42))
    ve_khung = K.ve_khung;  if __name__ == "__main__": K.chay(__file__, ra="....mp4")      # --thu 1,2,3 → ảnh soát; không có → xuất clip
Mỗi cảnh: def c1(fr, t) -> fr, t = giây tuyệt đối của clip; dùng ts/te/tt để bắt mốc lời đọc."""
import json, math, os, sys, zlib
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw
import lop_chu as L, phong_cach_cat_dan as P, phong_cach_ban_do as PB
W, H = 1080, 1920
REU, VANG, DO, KEM, GIAY, TRANG = P.REU, P.VANG, P.DO, P.KEM, P.GIAY, P.TRANG
CF = {}; _K = {}; _M = {}
cl = lambda u: min(max(u, 0.0), 1.0)
ez = lambda u: cl(u) ** 2 * (3 - 2 * cl(u))


def cau_hinh(D, **kw): CF.update(D=Path(D), gop=[], tu_khoa=[], mau_tren=(16, 44, 32), mau_quet=VANG, y_sub=1425, kenh=None, nguon=lambda k, t: None); CF.update(kw)
def MOC():
    if not _M: _M.update(json.loads((CF["D"] / "am" / "moc.json").read_text(encoding="utf-8")))
    return _M
def _c(i): return next(c for c in MOC()["cau"] if c["id"] == i)
def ts(i): return _c(i)["s"]
def te(i): return _c(i)["e"]
def tt(i, w, lan=1):
    """Giây bắt đầu của chữ w (lần thứ `lan`) trong câu i."""
    k = 0
    for s, e, x in _c(i)["tu"]:
        if x.strip(",.?!…").lower() == w:
            k += 1
            if k == lan: return s
    raise KeyError((i, w))


def moc_sub():
    """Lời đọc viết chữ → phụ đề viết số (CF['gop']); ngắt cụm theo dấu câu, tối đa 6 chữ."""
    out = []
    for c in MOC()["cau"]:
        tu = [list(x) for x in c["tu"]]
        for a, b in CF["gop"]:
            aw = a.split(); i = 0
            while i + len(aw) <= len(tu):
                if [x[2].strip(",.?!…").lower() for x in tu[i:i + len(aw)]] == aw:
                    z = tu[i + len(aw) - 1][2]; z = z[len(z.rstrip(",.?!…")):]; bw = b.split(); s, e = tu[i][0], tu[i + len(aw) - 1][1]; st = (e - s) / len(bw)
                    tu[i:i + len(aw)] = [[s + st * k, s + st * (k + 1), w + (z if k == len(bw) - 1 else "")] for k, w in enumerate(bw)]
                i += 1
        ve = [[]]
        for x in tu:
            ve[-1].append(x)
            if x[2][-1] in ",.?!;…": ve.append([])
        cum = []
        for v in ve:
            if v: q = math.ceil(len(v) / math.ceil(len(v) / 6)); cum += [v[i:i + q] for i in range(0, len(v), q)]
        for k, v in enumerate(cum): out.append({"id": c["id"], "s": v[0][0], "e": cum[k + 1][0][0] - 0.2 if k + 1 < len(cum) else c["e"], "tu": v})
    return {"cau": out}


# ---------------------------------------------------------------- tiện ích vẽ
def obj(k, fn):
    if k not in _K: _K[k] = fn()
    return _K[k]
def dan(fr, im, x, y, a=1.0, s=1.0, neo="cc"): return L.dan(fr, im, x, y, a=a, s=s, neo=neo) if a > 0.003 and s > 0.01 else fr
def pop(fr, im, x, y, t, dai=99.0, neo="cc", s1=1.0):
    if t < 0 or t > dai + 0.2: return fr
    return dan(fr, im, x, y, a=cl(t / 0.08) * (1 - cl((t - dai) / 0.2)), s=s1 * (0.55 + 0.45 * P.back(cl(t / 0.35))), neo=neo)
def nhan(fr, t, x, y, dong, kieu="vang", co=80, goc=-2, dai=99.0, **kw):
    """Nhãn giấy, lắc nhẹ liên tục cho khung không đứng yên."""
    dong = (dong,) if isinstance(dong, str) else tuple(dong)
    n = obj(("n", dong, kieu, co, goc, str(kw)), lambda: P.Nhan(list(dong), kieu, co, goc, seed=zlib.crc32(dong[0].encode()) % 97 + 1, **kw))
    return n.ve(fr, t, x, y + 5 * math.sin(t * 1.7 + x), dai=dai)
def dau(fr, t, x, y, chu, co=64, goc=-8): return obj(("d", chu, co, goc), lambda: P.ConDauVien(chu, co, goc)).ve(fr, t, x, y)
def xoay(im, g): return np.asarray(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).rotate(g, Image.BICUBIC, expand=True)).astype(np.float32)
def ve2x(w, h, fn, bong=8):
    """Vẽ vector trên khung 2w×2h rồi thu nhỏ (mịn nét) + bóng. fn(d, im)."""
    im = Image.new("RGBA", (w * 2, h * 2)); fn(ImageDraw.Draw(im), im); im = im.resize((w, h), Image.LANCZOS)
    return L.np_rgba(L.bong(im, bong, 0.35, 5) if bong else im)
def minh_hoa(fr, x=960, y=440, chu=None):
    if not chu: return dan(fr, obj("mh", P.nhan_minh_hoa), x, y)
    def mk():
        c = L.chu_anh(chu, P.F_DEN, 22, TRANG); b = L.hop_bo(c.width + 24, c.height + 14, 6, REU + (255,)); b.alpha_composite(c, (12, 7)); return L.np_rgba(b)
    return dan(fr, obj(("mh", chu), mk), x, y)
def dem_nguoc(fr, t, t0, t1, x, y, so=2):
    """Vòng đếm ngược cho câu đố."""
    if not t0 <= t < t1: return fr
    u = (t - t0) / (t1 - t0); im = Image.new("RGBA", (440, 440)); d = ImageDraw.Draw(im)
    d.ellipse((20, 20, 420, 420), fill=GIAY + (255,)); d.arc((36, 36, 404, 404), -90, -90 + 360 * (1 - u), fill=DO + (255,), width=34)
    d.text((220, 222), str(so - int(u * so)), font=L.font(P.F_DEN, 210), fill=REU + (255,), anchor="mm")
    return pop(fr, L.np_rgba(im.resize((220, 220), Image.LANCZOS)), x, y, t - t0)


# ---------------------------------------------------------------- ghép khung
def N(): return len(CF["dau"])
def bat_dau(k): return 0.0 if k == 0 else ts(CF["dau"][k]) - 0.35
def canh(k, t):
    fr = CF["canh"]()[k](P.nen(CF["mau_tren"]), t)
    fr = obj(("tc", k), lambda: P.ThanhChuong(CF["series"], CF["chuong"][k], k + 1, N(), CF["kenh"])).ve(fr, 9 if k else t)
    s = CF["nguon"](k, t)
    return obj(("ng", s), lambda: P.Nguon(s)).ve(fr, 9) if s else fr
def phu_de(): return obj("sub", lambda: PB.PhuDeVienDen(moc_sub(), CF["tu_khoa"], y=CF["y_sub"], co=56, toi_da=6))
def ve_khung(t):
    cv2.setNumThreads(1); k = max(i for i in range(N()) if t >= bat_dau(i)); fr = canh(k, t); b = bat_dau(k)
    if k and t < b + 0.4:                                                # tờ giấy màu quét ngang khi sang chương
        u = (t - b) / 0.4; cu = canh(k - 1, b - 0.01) if u < 0.5 else fr
        fr = dan(cu, obj("quet", lambda: L.np_rgba(P.giay_xe(1400, H + 80, CF["mau_quet"], 5, bien=16))), 540 + (0.5 - u) * 2 * 1300, H / 2)
    if not os.environ.get("KHONG_SUB"): fr = phu_de().ve(fr, t)
    dai = MOC()["dai"]; return fr * cl((dai - t) / 0.35) if t > dai - 0.35 else fr


def chay(file, ra, nhac_db=-19):
    D = CF["D"]
    if "--thu" in sys.argv:
        (D / "thu").mkdir(exist_ok=True); ims = []
        for f in (D / "thu").glob("*.jpg"): f.unlink()
        for x in sys.argv[sys.argv.index("--thu") + 1].split(","):
            im = np.clip(ve_khung(float(x)), 0, 255).astype(np.uint8); im = cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA)[..., ::-1].copy()
            cv2.putText(im, f"{float(x):.1f}", (8, 26), 0, 0.8, (0, 0, 255), 2); ims.append(im)
        for i in range(0, len(ims), 8):
            h = ims[i:i + 8]; h += [np.zeros_like(ims[0])] * (8 - len(h)); cv2.imwrite(str(D / "thu" / f"tong_{i // 8}.jpg"), np.vstack([np.hstack(h[:4]), np.hstack(h[4:])]), [1, 88])
        print("thu", len(ims)); return
    import dung
    dung.xuat(file, "ve_khung", dai=MOC()["dai"], ra=ra, giong=D / "am" / "giong_sfx.wav", nhac=D / "am" / "nhac.wav", nhac_db=nhac_db, so_tien_trinh=12)
