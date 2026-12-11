"""KIỂU H — "Giải mã dòng tiền" (biên tập tối, chữ serif đậm gạch chân cam).

Học từ clip mẫu anh gửi 11/12/2026 (Facebook Reels "Trà Đá Biz / mag.studio": VinFast bán nhà máy rồi làm xe cho Mỹ, 3:52).
Phân tích: references/mau-giai-ma-dong-tien.md.

Nét chính:
  - NỀN: b-roll thật (nhà máy, dây chuyền, xe) tối ~30%, hơi mờ, giữ suốt đoạn → đồ hoạ nằm trên. Không bao giờ nền đen trơn.
  - CHỮ: dòng "kicker" nhỏ cam IN HOA giãn chữ (mốc thời gian · chủ đề) + tiêu đề 2 dòng SERIF ĐEN ĐẬM căn trái,
         từ khoá màu cam CÓ GẠCH CHÂN; chữ hiện từng từ trượt lên, từ khoá "bật" muộn hơn chút.
  - ĐỒ HOẠ SỐ LIỆU dạng ẩn dụ: chồng xu (1 đồng bán ↔ 14 đồng nợ), lưới 100 ô (67 ô có xe), cột đỏ ↔ cột cyan,
         thanh tiến độ so sánh, số đếm lên "~182.000", thẻ số tối bo góc "05/2026 ~13.310 tỷ".
  - ẢNH: thẻ ảnh viền trắng bo góc + con dấu nghiêng BÁN (đỏ) / MUA (xanh) / DỪNG; ô logo trắng; chip cam đặc / viền.
  - BẢN ĐỒ: vệ tinh Esri, ranh giới cyan phát sáng, ghim đỏ + nhãn đen, CUNG BAY cam/cyan có đầu sáng, thẻ lịch trình viền màu.
  - DÒNG THỜI GIAN là xương sống: các thẻ số đã nói được ghim lên trục ngang; chuyển ý = máy quay lùi ra trục rồi lướt tới mốc mới;
         kết bài thu về toàn trục + checklist số tròn ①②③ "hãy nhìn ba thứ".
  - SƠ ĐỒ VECTOR đơn giản: nhà có phòng (bán rồi thuê lại), xe nhìn từ trên + vùng quét camera/radar/lidar.
  - CTA cuối: thẻ kênh + chuông lắc + con trỏ bấm; câu chốt quay về hình mở đầu (vòng lặp).
Mọi lớp: .ve(fr, t, ...) — fr float32 RGB 1080x1920, t = giây kể từ lúc lớp xuất hiện.
"""
import math
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import lop_chu as L

W, H = 1080, 1920
F_SERIF = str(L.FONT_DIR / "NotoSerif-Black.ttf")       # tiêu đề, số to
F_SERIF2 = str(L.FONT_DIR / "NotoSerif-ExtraBold.ttf")  # mô tả dưới số, nhãn serif
F_SANS = L.F_DEN                                         # kicker, chip, nhãn in hoa

CAM = (255, 106, 26); DO = (226, 50, 44); XANH_LA = (60, 190, 90); CYAN = (70, 215, 240)
VANG_XU = (250, 196, 50); TRANG = (255, 255, 255); XAM = (150, 156, 166); THE = (38, 42, 50)
LE = 104            # lề trái chuẩn
Y_KICKER = 330      # vùng trên ~280 px để trống cho UI Reels/TikTok
Y_TIEU_DE = 372


def ease(u): return L.ease(u)
def back(u): return L.back(u)
def _u(t, t0, d): return min(max((t - t0) / d, 0.0), 1.0)


# ---------------- NỀN ----------------
def nen_broll(anh, toi=0.30, mo=2.5, khu_mau=0.35):
    """Khung b-roll (RGB uint8/float, đã đúng 1080x1920) → nền tối hơi mờ, bớt màu."""
    f = np.asarray(anh, np.float32)
    if mo > 0: f = cv2.GaussianBlur(f, (0, 0), mo)
    g = f.mean(2, keepdims=True); f = f * (1 - khu_mau) + g * khu_mau
    return f * toi + np.array([8, 9, 12], np.float32) * (1 - toi) * 0.6


def chuyen_mo(fa, fb, u):
    """Chuyển cảnh mờ-hoà kiểu mẫu: hai cảnh cùng nhoè mạnh ở giữa rồi nét lại."""
    u = min(max(u, 0.0), 1.0); s = 2 + 26 * math.sin(math.pi * u)
    a = cv2.GaussianBlur(fa, (0, 0), s); b = cv2.GaussianBlur(fb, (0, 0), s)
    k = L.ease_io(u); return a * (1 - k) + b * k


# ---------------- CHỮ ----------------
class Kicker:
    """Dòng nhỏ cam IN HOA giãn chữ, gõ từng ký tự."""
    def __init__(self, txt, x=LE, y=Y_KICKER, co=27, mau=CAM):
        self.txt, self.x, self.y, self.co, self.mau = txt.upper(), x, y, co, mau

    def ve(self, fr, t, a_ngoai=1.0):
        n = int(len(self.txt) * _u(t, 0, 0.45)) if t < 0.45 else len(self.txt)
        if n <= 0: return fr
        fo = L.font(F_SANS, self.co); im = Image.new("RGBA", (W, self.co + 16)); d = ImageDraw.Draw(im); x = 0
        for ch in self.txt[:n]:
            d.text((x, 4), ch, font=fo, fill=self.mau + (255,)); x += fo.getlength(ch) + 3.2
        if t < 0.6: d.rectangle((x + 4, 6, x + 9, self.co + 6), fill=self.mau + (255,))
        return L.dan(fr, L.np_rgba(im), self.x, self.y, a=a_ngoai)


class TieuDeSerif:
    """Tiêu đề serif đen đậm căn trái. dong = ["VinFast *bán* nhà máy,", "rồi *làm xe* cho Mỹ"] — *...* = từ khoá cam gạch chân.
    Hiện từng từ (trượt lên + rõ dần), từ khoá trễ 0.12 s và bật nhẹ; gạch chân vẽ trái → phải."""
    def __init__(self, dong, x=LE, y=Y_TIEU_DE, co=74, rong_max=W - 2 * LE + 20, gian=1.06):
        fo = L.font(F_SERIF, co)
        while max(fo.getlength(s.replace("*", "")) for s in dong) > rong_max and co > 40:
            co -= 3; fo = L.font(F_SERIF, co)
        self.co, self.x, self.y, self.fo = co, x, y, fo
        self.tu = []        # (ảnh, x, y, khoá, thứ tự)
        k = 0; asc, desc = fo.getmetrics(); lh = int(co * gian)
        for i, s in enumerate(dong):
            xx = 0; khoa = False
            for phan in _tach_khoa(s):
                khoa = phan[1]
                for w in phan[0].split(" "):
                    if not w: continue
                    mau = CAM if khoa else TRANG
                    im = Image.new("RGBA", (int(fo.getlength(w)) + 8, asc + desc + 14)); d = ImageDraw.Draw(im)
                    d.text((2, 2), w, font=fo, fill=mau + (255,))
                    if khoa:
                        yy = asc + max(6, co // 9); d.rectangle((2, yy, im.width - 6, yy + max(4, co // 16)), fill=CAM + (255,))
                    self.tu.append((L.np_rgba(L.bong(im, 6, 0.55, 3)), xx, i * lh, khoa, k)); k += 1
                    xx += fo.getlength(w + " ")
        self.cao = len(dong) * lh

    def ve(self, fr, t, a_ngoai=1.0, dy=0.0):
        for im, xx, yy, khoa, k in self.tu:
            t0 = 0.05 * k + (0.12 if khoa else 0)
            u = _u(t, t0, 0.32)
            if u <= 0: continue
            s = (0.8 + 0.2 * back(u)) if khoa else 1.0
            fr = L.dan(fr, im, self.x + xx - 6, self.y + yy + dy + 26 * (1 - ease(u)), a=ease(u) * a_ngoai, s=s)
        return fr


def _tach_khoa(s):
    out = []; p = s.split("*")
    for i, x in enumerate(p):
        if x: out.append((x, i % 2 == 1))
    return out


class SoDem:
    """Số to serif đếm lên (cam/đỏ/cyan) + dòng mô tả serif trắng + dòng phụ in hoa xám (từ khoá cam)."""
    def __init__(self, gia_tri, tien_to="~", hau_to="", mo_ta="", phu="", mau=CAM, co=96, x=LE, y=640, le=0):
        self.v, self.tt, self.ht, self.mau, self.co, self.x, self.y, self.le = gia_tri, tien_to, hau_to, mau, co, x, y, le
        self.mt = L.np_rgba(L.chu_anh(mo_ta, F_SERIF2, 34)) if mo_ta else None
        self.phu = L.np_rgba(_chu_phu(phu)) if phu else None

    def chu(self, u):
        v = self.v * ease(u)
        s = f"{v:,.{self.le}f}".replace(",", "#").replace(".", ",").replace("#", ".")
        return self.tt + s + self.ht

    def ve(self, fr, t, a_ngoai=1.0, dai=1.1):
        u = _u(t, 0, dai)
        im = L.np_rgba(L.bong(L.chu_anh(self.chu(u), F_SERIF, self.co, self.mau), 8, 0.6, 4))
        fr = L.dan(fr, im, self.x - 12, self.y, a=min(1, t / 0.15) * a_ngoai)
        yy = self.y + im.shape[0] - 8
        if self.mt is not None: fr = L.dan(fr, self.mt, self.x, yy, a=_u(t, 0.25, 0.3) * a_ngoai); yy += self.mt.shape[0] + 14
        if self.phu is not None: fr = L.dan(fr, self.phu, self.x, yy, a=_u(t, 0.5, 0.3) * a_ngoai)
        return fr


def _chu_phu(s, co=25):
    """'CỨ 1 ĐỒNG GIÁ BÁN *GẦN 14 ĐỒNG NỢ*' → ảnh in hoa xám, phần *...* cam."""
    fo = L.font(F_SANS, co); parts = _tach_khoa(s.upper())
    im = Image.new("RGBA", (int(sum(fo.getlength(p) + 2.2 * len(p) for p, _ in parts)) + 10, co + 12)); d = ImageDraw.Draw(im); x = 2
    for p, k in parts:
        for ch in p:
            d.text((x, 3), ch, font=fo, fill=(CAM if k else (200, 204, 212)) + (255,)); x += fo.getlength(ch) + 2.2
    return im


class TheSoToi:
    """Thẻ số tối bo góc: mốc nhỏ xám + SỐ to cam + mô tả trắng. Dùng để ghim lên dòng thời gian / nhắc lại."""
    def __init__(self, moc, so, mo_ta, rong=420, mau=CAM):
        fm = L.font(F_SANS, 26); fs = L.font(F_SERIF, 66); fd = L.font(F_SERIF2, 26)
        while fs.getlength(so) > rong - 50: fs = L.font(F_SERIF, fs.size - 4)
        dong = L._ngat(mo_ta, fd, rong - 50) if mo_ta else []
        h = 40 + 34 + fs.size + 16 + len(dong) * 34 + 26
        im = L.hop_bo(rong, h, 22, THE + (238,), (70, 76, 88, 255), 2); d = ImageDraw.Draw(im)
        d.text((26, 26), moc, font=fm, fill=(190, 196, 206, 255))
        d.text((24, 62), so, font=fs, fill=mau + (255,))
        for i, s in enumerate(dong): d.text((26, 62 + fs.size + 22 + i * 34), s, font=fd, fill=(235, 235, 240, 255))
        self.im = L.np_rgba(L.bong(im, 14, 0.7, 6))

    def ve(self, fr, t, x, y, a_ngoai=1.0, s=1.0, neo="tl"):
        return L.dan(fr, self.im, x, y, a=min(1, t / 0.2) * a_ngoai, s=s * (0.9 + 0.1 * back(t / 0.35)), neo=neo)


# ---------------- ẢNH / NHÃN ----------------
def the_anh(anh_rgb, rong, cao, vien=7, r=16):
    """Ảnh (np RGB) cắt vừa khung rong x cao (cover), viền trắng bo góc + bóng → np RGBA."""
    a = np.asarray(anh_rgb, np.uint8); h, w = a.shape[:2]; k = max(rong / w, cao / h)
    a = cv2.resize(a, (max(rong, int(w * k + 1)), max(cao, int(h * k + 1))), interpolation=cv2.INTER_AREA)
    y0 = (a.shape[0] - cao) // 2; x0 = (a.shape[1] - rong) // 2; a = a[y0:y0 + cao, x0:x0 + rong]
    im = Image.new("RGBA", (rong + 2 * vien, cao + 2 * vien)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=(255, 255, 255, 255))
    m = Image.new("L", (rong, cao)); ImageDraw.Draw(m).rounded_rectangle((0, 0, rong - 1, cao - 1), max(2, r - vien), fill=255)
    im.paste(Image.fromarray(a), (vien, vien), m)
    return L.np_rgba(L.bong(im, 16, 0.7, 8))


def bat_the(fr, im, x, y, t, a_ngoai=1.0, neo="tl"):
    """Thẻ bật vào: phóng 0.85 → 1 có nảy, rõ dần."""
    return L.dan(fr, im, x, y, a=min(1, t / 0.2) * a_ngoai, s=0.85 + 0.15 * back(t / 0.4), neo=neo)


class ConDau:
    """Con dấu chữ in hoa viền đôi, nghiêng, đập xuống (BÁN đỏ / MUA xanh / DỪNG / NỢ?)."""
    def __init__(self, txt, mau=DO, co=62, goc=-9, nen=(255, 255, 255)):
        c = L.chu_anh(txt.upper(), F_SANS, co, mau); w, h = c.width + 56, c.height + 36
        im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((2, 2, w - 3, h - 3), 12, fill=nen + (235,), outline=mau + (255,), width=6)
        d.rounded_rectangle((11, 11, w - 12, h - 12), 8, outline=mau + (255,), width=2)
        im.alpha_composite(c, (28, 16)); im = im.rotate(goc, expand=True, resample=Image.BICUBIC)
        self.im = L.np_rgba(L.bong(im, 8, 0.5, 4))

    def ve(self, fr, t, x, y, a_ngoai=1.0):
        u = _u(t, 0, 0.22); s = 1.7 - 0.7 * ease(u) + (0.05 * math.sin(min(t, 0.5) * 30) * (1 - _u(t, 0.22, 0.25)) if t > 0.22 else 0)
        return L.dan(fr, self.im, x, y, a=u * a_ngoai, s=s, neo="cc")


class Chip:
    """Chip viên thuốc: dac=True → nền cam chữ trắng; dac=False → nền tối viền màu chữ trắng; gach=True → chữ gạch đỏ."""
    def __init__(self, txt, mau=CAM, dac=True, co=26, gach=False):
        c = L.chu_anh(txt.upper(), F_SANS, co, TRANG); w, h = c.width + 40, c.height + 22
        im = Image.new("RGBA", (w + 4, h + 4)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((2, 2, w, h), h // 2, fill=(mau + (255,)) if dac else ((16, 18, 22, 225)), outline=mau + (255,), width=3)
        im.alpha_composite(c, (22, 12))
        if gach: d.line((14, h // 2 + 2, w - 12, h // 2 + 2), fill=DO + (255,), width=4)
        self.im = L.np_rgba(im); self.w, self.h = im.size

    def ve(self, fr, t, x, y, a_ngoai=1.0, neo="tl"):
        return L.dan(fr, self.im, x, y, a=min(1, t / 0.18) * a_ngoai, s=0.8 + 0.2 * back(t / 0.3), neo=neo)


def o_logo(logo_rgba, rong=190, cao=110, r=18):
    """Ô trắng bo góc chứa logo (PIL RGBA) căn giữa."""
    im = L.hop_bo(rong, cao, r, (255, 255, 255, 255)); lg = logo_rgba.copy(); lg.thumbnail((rong - 40, cao - 30))
    im.alpha_composite(lg, ((rong - lg.width) // 2, (cao - lg.height) // 2)); return L.np_rgba(L.bong(im, 10, 0.6, 5))


# ---------------- BIỂU ĐỒ ẨN DỤ ----------------
class ChongXu:
    """Hai chồng xu trên một đường đáy: trái (vàng, n_trai) ↔ phải (đỏ, n_phai) — 'cứ 1 đồng bán gần 14 đồng nợ'."""
    def __init__(self, n_trai=1, n_phai=14, nhan=("1 đồng", "~14 đồng"), x0=150, x1=W - 150, y_day=1440):
        self.n = (n_trai, n_phai); self.nhan = nhan; self.x0, self.x1, self.yd = x0, x1, y_day

    def ve(self, fr, t, a_ngoai=1.0):
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); fo = L.font(F_SERIF2, 28)
        d.line((self.x0, self.yd, self.x1, self.yd), fill=(220, 220, 225, int(255 * a_ngoai)), width=3)
        for j, (n, mau, cx) in enumerate([(self.n[0], VANG_XU, self.x0 + 120), (self.n[1], DO, self.x0 + 450)]):
            k = int(round(n * _u(t, 0.2 + 0.1 * j, 1.0 if j else 0.3)))
            for i in range(k):
                y = self.yd - 22 - i * 26
                d.ellipse((cx - 62, y - 14, cx + 62, y + 14), fill=tuple(int(c * 0.65) for c in mau) + (255,))
                d.ellipse((cx - 62, y - 20, cx + 62, y + 8), fill=mau + (255,), outline=tuple(int(c * 0.8) for c in mau) + (255,), width=2)
            d.text((cx, self.yd + 16), self.nhan[j], font=fo, fill=(mau if j else (235, 235, 235)) + (255,), anchor="ma")
        return L.dan(fr, L.np_rgba(im), 0, 0, a=a_ngoai)


class LuoiO:
    """Lưới tong ô (cot cột) — day ô tô cam lần lượt, còn lại ô trống viền xám. 'Cứ 100 chỗ, ~67 chỗ có xe'."""
    def __init__(self, tong=100, day=67, cot=10, x=LE, y=640, o=70, khe=12, mau=CAM, nhan=""):
        self.tong, self.day, self.cot, self.x, self.y, self.o, self.khe, self.mau = tong, day, cot, x, y, o, khe, mau
        self.nhan = L.np_rgba(L.chu_anh(nhan, F_SANS, 26, (230, 230, 235))) if nhan else None

    def ve(self, fr, t, a_ngoai=1.0, dai=1.4):
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); k = self.day * ease(_u(t, 0.1, dai)); p = self.o + self.khe
        for i in range(self.tong):
            r, c = divmod(i, self.cot); x = self.x + c * p; y = self.y + r * p
            if i < int(k):
                d.rounded_rectangle((x, y, x + self.o, y + self.o), 10, fill=self.mau + (255,))
                d.rounded_rectangle((x + self.o * .28, y + self.o * .3, x + self.o * .72, y + self.o * .62), 4, outline=(255, 235, 210, 255), width=3)
            else:
                d.rounded_rectangle((x, y, x + self.o, y + self.o), 10, outline=(120, 126, 136, 200), width=2)
        if self.nhan is not None: im.alpha_composite(Image.fromarray(self.nhan.astype(np.uint8)), (self.x, self.y - 44))
        return L.dan(fr, L.np_rgba(im), 0, 0, a=min(1, t / 0.2) * a_ngoai)


class CotSoSanh:
    """Cột so sánh trên đường đáy (vd. nợ cũ 100 đỏ ↔ nợ mới ~5 cyan); số trên đỉnh đếm theo."""
    def __init__(self, gia_tri, mau, nhan, x=LE + 40, y_day=1450, cao_max=640, rong=170, khe=210, tien_to=("", "~")):
        self.v, self.mau, self.nhan, self.x, self.yd, self.cm, self.r, self.k, self.tt = gia_tri, mau, nhan, x, y_day, cao_max, rong, khe, tien_to

    def ve(self, fr, t, a_ngoai=1.0):
        im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); vmax = max(self.v)
        fo = L.font(F_SERIF, 50); fn = L.font(F_SERIF2, 26)
        d.line((self.x - 30, self.yd, self.x + len(self.v) * (self.r + self.k), self.yd), fill=(225, 225, 230, 255), width=3)
        for i, (v, m, n) in enumerate(zip(self.v, self.mau, self.nhan)):
            u = ease(_u(t, 0.15 + 0.35 * i, 0.9)); hh = max(6, self.cm * v / vmax * u); x = self.x + i * (self.r + self.k)
            d.rectangle((x, self.yd - hh, x + self.r, self.yd), fill=m + (255,))
            if u > 0.05:
                s = f"{self.tt[i % len(self.tt)]}{v * u:.0f}"; d.text((x + self.r / 2, self.yd - hh - 12), s, font=fo, fill=(m if i else TRANG) + (255,), anchor="md")
            for j, ln in enumerate(n.split("\n")): d.text((x, self.yd + 12 + j * 30), ln, font=fn, fill=(m if m != TRANG else (235, 235, 235)) + (255,))
        return L.dan(fr, L.np_rgba(im), 0, 0, a=min(1, t / 0.2) * a_ngoai)


def thanh_tien_do(fr, x, y, rong, u, mau, nhan, a=1.0):
    """Thanh tiến độ bo tròn (nền xám) + nhãn in hoa nhỏ phía trên."""
    im = Image.new("RGBA", (rong + 10, 70)); d = ImageDraw.Draw(im)
    d.text((0, 0), nhan.upper(), font=L.font(F_SANS, 22), fill=(230, 230, 235, 255))
    d.rounded_rectangle((0, 38, rong, 60), 11, fill=(90, 96, 106, 200))
    if u > 0.01: d.rounded_rectangle((0, 38, max(22, int(rong * u)), 60), 11, fill=mau + (255,))
    return L.dan(fr, L.np_rgba(im), x, y, a=a)


# ---------------- BẢN ĐỒ: ghim + cung bay ----------------
def ghim(fr, x, y, nhan="", t=1.0, mau=DO, a=1.0, nhan_duoi=True):
    """Ghim đỏ rơi xuống + nhãn chữ in hoa nền đen bo góc."""
    u = _u(t, 0, 0.35); yy = y - 60 * (1 - back(u))
    im = Image.new("RGBA", (64, 84)); d = ImageDraw.Draw(im)
    d.ellipse((6, 2, 58, 54), fill=mau + (255,)); d.polygon([(12, 40), (52, 40), (32, 80)], fill=mau + (255,)); d.ellipse((22, 18, 42, 38), fill=(120, 10, 10, 255))
    fr = L.dan(fr, L.np_rgba(L.bong(im, 6, 0.6, 4)), x, yy, a=u * a, neo="bc")
    if nhan:
        c = L.chu_anh(nhan.upper(), F_SANS, 24, TRANG); b = L.hop_bo(c.width + 26, c.height + 16, 8, (14, 16, 20, 235), (235, 235, 240, 255), 2)
        b.alpha_composite(c, (13, 8)); fr = L.dan(fr, L.np_rgba(b), x, (yy + 16) if nhan_duoi else (yy - 96), a=_u(t, 0.2, 0.25) * a, neo="tc")
    return fr


def cung_bay(fr, p0, p1, u, mau=CAM, cao=0.28, day=7, a=1.0):
    """Cung cong p0 → p1 vẽ dần (u 0..1), có quầng sáng + chấm đầu trắng. cao = độ vồng theo chiều dài."""
    if u <= 0: return fr
    (x0, y0), (x1, y1) = p0, p1; L_ = math.hypot(x1 - x0, y1 - y0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - cao * L_
    s = np.linspace(0, u, max(8, int(80 * u)))[:, None]
    P = (1 - s) ** 2 * np.array([x0, y0]) + 2 * (1 - s) * s * np.array([mx, my]) + s ** 2 * np.array([x1, y1])
    pts = P.astype(np.int32).reshape(-1, 1, 2)
    glow = np.zeros_like(fr); cv2.polylines(glow, [pts], False, mau, day * 3, cv2.LINE_AA); glow = cv2.GaussianBlur(glow, (0, 0), 10)
    fr = np.clip(fr + glow * 0.55 * a, 0, 255); lop = fr.copy(); cv2.polylines(lop, [pts], False, mau, day, cv2.LINE_AA)
    if u < 1: cv2.circle(lop, tuple(int(v) for v in P[-1]), day + 3, (255, 255, 255), -1, cv2.LINE_AA)
    return fr * (1 - a) + lop * a


class TheLichTrinh:
    """Thẻ dòng lịch trình viền màu: mốc (màu) | nơi (trắng serif)."""
    def __init__(self, moc, noi, mau=CAM, rong=W - 2 * LE + 20):
        im = L.hop_bo(rong, 84, 18, (10, 12, 16, 220), mau + (255,), 3); d = ImageDraw.Draw(im)
        d.text((28, 42), moc.upper(), font=L.font(F_SANS, 28), fill=mau + (255,), anchor="lm")
        d.text((int(rong * 0.5), 42), noi.upper(), font=L.font(F_SERIF, 32), fill=(255, 255, 255, 255), anchor="lm")
        self.im = L.np_rgba(im)

    def ve(self, fr, t, x, y, a_ngoai=1.0):
        return L.dan(fr, self.im, x - 40 * (1 - ease(_u(t, 0, 0.35))), y, a=_u(t, 0, 0.25) * a_ngoai)


# ---------------- DÒNG THỜI GIAN (xương sống câu chuyện) ----------------
class DongThoiGian:
    """Trục ngang dài (canvas rộng) với các mốc + thẻ ghim; máy quay (cx, zoom) lướt dọc trục.
    moc = [(x_canvas, nhan_tren, nhan_duoi)], the = [(x_canvas, y_canvas, TheSoToi)]. Vạch đỏ dọc = 'đang ở đây'."""
    def __init__(self, moc, the=(), rong=3200, y_truc=980):
        self.moc, self.the, self.rong, self.yt = moc, list(the), rong, y_truc

    def ve(self, fr, t, cx, z=1.0, a_ngoai=1.0, hien_den=None):
        """cx = toạ độ canvas đặt giữa màn; z = phóng (1 = chữ thật cỡ, 0.35 = nhìn toàn trục). hien_den: chỉ hiện mốc có x <= giá trị."""
        lop = np.zeros((H, W, 3), np.float32); k = np.zeros((H, W, 1), np.float32)
        def X(x): return W / 2 + (x - cx) * z
        def Y(y): return H / 2 + (y - H / 2) * z
        x0, x1 = X(0), X(self.rong); yy = Y(self.yt)
        cv2.line(lop, (int(x0), int(yy)), (int(x1), int(yy)), (225, 225, 230), max(2, int(3 * z)), cv2.LINE_AA)
        cv2.line(k, (int(x0), int(yy)), (int(x1), int(yy)), 1, max(2, int(3 * z)), cv2.LINE_AA)
        fr = fr * (1 - k * a_ngoai) + lop * k * a_ngoai
        fo = L.font(F_SANS, max(10, int(24 * z)))
        for x, tren, duoi in self.moc:
            if hien_den is not None and x > hien_den: continue
            xs = X(x)
            if xs < -200 or xs > W + 200: continue
            cv2.circle(fr, (int(xs), int(yy)), max(4, int(9 * z)), CAM, -1, cv2.LINE_AA)
            im = Image.new("RGBA", (600, 160)); d = ImageDraw.Draw(im)
            if tren: d.text((300, 60), tren.upper(), font=fo, fill=(235, 235, 240, 255), anchor="md")
            if duoi: d.text((300, 100), duoi.upper(), font=fo, fill=(190, 196, 206, 255), anchor="ma")
            fr = L.dan(fr, L.np_rgba(im), xs, yy, a=a_ngoai, neo="cc")
        for x, y, th in self.the:
            if hien_den is not None and x > hien_den: continue
            if -600 < X(x) < W + 600: fr = th.ve(fr, 1.0, X(x), Y(y), a_ngoai=a_ngoai, s=z, neo="cc")
        return fr


def vach_do(fr, x, y0=0, y1=H, a=0.9):
    """Vạch đỏ dọc mảnh — dấu 'ở đây' của dòng thời gian (mẫu để suốt clip)."""
    lop = fr.copy(); cv2.line(lop, (int(x), int(y0)), (int(x), int(y1)), DO, 3, cv2.LINE_AA); return fr * (1 - a) + lop * a


class CheckSoTron:
    """Danh sách số tròn cam ①②③ trên thanh tối — mỗi dòng hiện ở mốc t_dong[i]."""
    def __init__(self, dong, x=LE - 30, y=1180, rong=W - 2 * LE + 60):
        self.it = []
        for i, s in enumerate(dong):
            im = L.hop_bo(rong, 64, 14, (16, 18, 22, 215), (70, 76, 88, 255), 2); d = ImageDraw.Draw(im)
            d.ellipse((14, 12, 54, 52), fill=(255, 196, 40, 255)); d.text((34, 32), str(i + 1), font=L.font(F_SANS, 26), fill=(20, 20, 20, 255), anchor="mm")
            d.text((72, 32), s, font=L.font(F_SERIF2, 28), fill=(245, 245, 245, 255), anchor="lm"); self.it.append(L.np_rgba(im))
        self.x, self.y = x, y

    def ve(self, fr, t, t_dong, a_ngoai=1.0):
        for i, (im, t0) in enumerate(zip(self.it, t_dong)):
            if t >= t0: fr = L.dan(fr, im, self.x - 30 * (1 - ease(_u(t, t0, 0.3))), self.y + i * 80, a=_u(t, t0, 0.25) * a_ngoai)
        return fr


# ---------------- SƠ ĐỒ VECTOR ----------------
def so_do_nha(fr, cx, cy, u_phong, nhan=("VINFAST Ở", "CHO THUÊ", ""), w=520, a=1.0):
    """Nhà nét trắng có 3 phòng; u_phong[i] 0..1 = phòng i được tô cam (bán nhà rồi thuê lại để ở)."""
    im = Image.new("RGBA", (w + 80, int(w * 0.9))); d = ImageDraw.Draw(im); ox = 40; top = 10; mh = int(w * 0.38)
    d.line([(ox - 30, top + mh), (ox + w / 2, top), (ox + w + 30, top + mh)], fill=(240, 240, 240, 255), width=9, joint="curve")
    bx0, by0, bx1, by1 = ox + 30, top + mh - 10, ox + w - 30, top + mh + int(w * 0.38)
    d.rounded_rectangle((bx0, by0, bx1, by1), 10, fill=(40, 44, 52, 255), outline=(240, 240, 240, 255), width=6)
    pw = (bx1 - bx0 - 40) / 3
    for i in range(3):
        x = bx0 + 10 + i * (pw + 10); r = (x, by0 + 18, x + pw, by1 - 18)
        if u_phong[i] > 0.02:
            d.rounded_rectangle(r, 6, fill=(255, 140, 30, int(255 * min(1, u_phong[i]))))
        else:
            for k in range(0, int(r[3] - r[1]), 14): d.line((r[0], r[1] + k, r[0], r[1] + k + 7), fill=(160, 166, 176, 255), width=2); d.line((r[2], r[1] + k, r[2], r[1] + k + 7), fill=(160, 166, 176, 255), width=2)
        if nhan[i] and u_phong[i] > 0.5:
            d.text(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2), nhan[i], font=L.font(F_SANS, 20), fill=(255, 255, 255, 255), anchor="mm")
    return L.dan(fr, L.np_rgba(im), cx, cy, a=a, neo="cc")


def xe_cam_bien(fr, cx, cy, u_quet=(1, 1, 1), t=0.0, a=1.0):
    """Xe nhìn từ trên + làn nét đứt; u_quet = (camera cyan hình nón, radar cam quạt rộng, lidar vòng xanh nét đứt)."""
    lop = fr.copy()
    for dx in (-150, 150):
        for k in range(-520, 560, 70): cv2.line(lop, (cx + dx, cy + k), (cx + dx + (8 if dx > 0 else -8), cy + k + 38), (235, 235, 235), 4, cv2.LINE_AA)
    if u_quet[2] > 0:
        r = int(230 * ease(u_quet[2]))
        for g in range(0, 360, 12): cv2.ellipse(lop, (cx, cy), (r, r), 0, g, g + 6, (80, 220, 120), 3, cv2.LINE_AA)
    over = np.zeros_like(fr)
    if u_quet[1] > 0:
        L_ = 260 * ease(u_quet[1]); cv2.fillPoly(over, [np.array([[cx, cy - 120], [cx - 1.0 * L_, cy - 120 - 0.45 * L_], [cx + 1.0 * L_, cy - 120 - 0.45 * L_]], np.int32)], (255, 140, 30))
    if u_quet[0] > 0:
        L_ = 300 * ease(u_quet[0]); cv2.fillPoly(over, [np.array([[cx, cy - 120], [cx - 0.35 * L_, cy - 120 - L_], [cx + 0.35 * L_, cy - 120 - L_]], np.int32)], (70, 215, 240))
    lop = np.where(over.sum(2, keepdims=True) > 0, lop * 0.55 + over * 0.45, lop)
    cv2.rectangle(lop, (cx - 70, cy - 130), (cx + 70, cy + 130), (240, 242, 246), -1, cv2.LINE_AA)
    cv2.rectangle(lop, (cx - 50, cy - 60), (cx + 50, cy + 40), (40, 44, 52), -1, cv2.LINE_AA)
    return fr * (1 - a) + lop * a


# ---------------- CTA ----------------
def cta_kenh(fr, t, ten_kenh, dong1="THEO DÕI KÊNH", dong2="ĐỂ XEM TIẾP", y=560):
    """Thẻ kênh + chuông lắc + con trỏ trượt vào bấm (t 0..~2.5 s)."""
    fr = L.dan(fr, L.np_rgba(L.chu_anh(dong1, F_SANS, 64, TRANG)), W / 2, y, a=_u(t, 0, 0.3), neo="tc")
    fr = L.dan(fr, L.np_rgba(L.chu_anh(dong2, F_SANS, 78, CAM)), W / 2, y + 84, a=_u(t, 0.15, 0.3), s=0.9 + 0.1 * back(_u(t, 0.15, 0.4)), neo="tc")
    card = L.hop_bo(560, 300, 22, (255, 255, 255, 255)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, 559, 170), 22, fill=(28, 44, 92, 255)); d.rectangle((0, 140, 559, 170), fill=(28, 44, 92, 255))
    d.text((40, 85), ten_kenh, font=L.font(F_SANS, 48), fill=(255, 255, 255, 255), anchor="lm")
    d.ellipse((24, 196, 104, 276), fill=(28, 44, 92, 255)); d.text((64, 236), ten_kenh[:1].upper(), font=L.font(F_SANS, 40), fill=(255, 255, 255, 255), anchor="mm")
    nut_on = t > 1.5; d.rounded_rectangle((380, 214, 540, 258), 22, fill=((200, 200, 205) if nut_on else (24, 119, 242)) + (255,))
    d.text((460, 236), "Đã theo dõi" if nut_on else "Theo dõi", font=L.font(F_SANS, 22), fill=(255, 255, 255, 255), anchor="mm")
    fr = L.dan(fr, L.np_rgba(L.bong(card, 18, 0.7, 8)), W / 2, y + 230, a=_u(t, 0.3, 0.3), s=0.9 + 0.1 * back(_u(t, 0.3, 0.4)), neo="tc")
    cx = W / 2 + 190 + 260 * (1 - ease(_u(t, 0.7, 0.8))); cy = y + 230 + 236 + 200 * (1 - ease(_u(t, 0.7, 0.8)))
    cur = Image.new("RGBA", (44, 60)); ImageDraw.Draw(cur).polygon([(2, 2), (2, 50), (14, 38), (24, 58), (32, 54), (22, 34), (40, 34)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    if t > 0.7: fr = L.dan(fr, L.np_rgba(cur), cx, cy, a=1.0, s=0.85 if 1.4 < t < 1.6 else 1.0)
    goc = 18 * math.sin(t * 18) * math.exp(-max(0, t - 1.6) * 2) if t > 1.6 else 0
    bell = Image.new("RGBA", (120, 120)); db = ImageDraw.Draw(bell)
    db.pieslice((20, 14, 100, 94), 180, 360, fill=(255, 176, 30, 255)); db.rectangle((20, 54, 100, 84), fill=(255, 176, 30, 255)); db.ellipse((48, 82, 72, 104), fill=(255, 176, 30, 255))
    bell = bell.rotate(goc, resample=Image.BICUBIC)
    return L.dan(fr, L.np_rgba(bell), W / 2, y + 600, a=_u(t, 0.5, 0.3), neo="tc")
