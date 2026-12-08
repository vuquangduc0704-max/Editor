"""Lớp chữ + thẻ đồ hoạ cho video giải thích dọc 9:16 (1080x1920).

Học từ 3 clip mẫu anh gửi 08/12/2026 (D:\\BigBoss AI\\Demo):
  KIỂU C (bản đồ + số liệu): tiêu đề 2 dòng trắng/vàng, chip ngày viền vàng, tên kênh, thẻ số navy, biểu đồ cột,
         thẻ trích báo nền trắng đầu đỏ, checklist, phụ đề karaoke (từ khoá/số vàng), dòng nguồn ở đáy.
  KIỂU A (bản đồ + MC + flycam): tiêu đề có số tròn màu cam, thẻ chỉ số (icon + số trên nền xanh chanh),
         nhãn khối tối, phụ đề trái có vạch vàng cho đoạn MC.
  KIỂU B (hoạt hình 3D): chữ to in hoa giữa dưới từng cụm 1–2 từ, chip nhãn nhỏ, tiêu đề màu.
Mọi phần tử: ve(fr, t) với fr = khung float32 HxWx3 (0..255), t = giây kể từ lúc phần tử bắt đầu.
"""
import math, re
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
F_DEN = str(FONT_DIR / "BeVietnamPro-Black.ttf")      # đậm nhất: tiêu đề, số
F_DAM = str(FONT_DIR / "BeVietnamPro-Bold.ttf")       # phụ đề, nhãn

TRANG = (255, 255, 255); VANG = (255, 204, 41); CAM = (255, 122, 26); CHANH = (205, 255, 40)
NAVY = (18, 34, 92); XANH = (74, 140, 255); DO = (225, 40, 45); XANH_LA = (90, 235, 120)


# ---------------- tiện ích ----------------
def ease(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3
def ease_io(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def back(u, k=1.6): u = min(max(u, 0.0), 1.0); return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2


@lru_cache(64)
def font(p, s): return ImageFont.truetype(p, int(s))


def np_rgba(im): return np.asarray(im).astype(np.float32)


def dan(fr, im, x, y, a=1.0, s=1.0, neo="tl"):
    """Dán ảnh RGBA float lên khung. neo: tl (trên-trái), tc (trên-giữa), cc (tâm), bc (đáy-giữa)."""
    if a <= 0.01 or s <= 0.02: return fr
    if abs(s - 1) > 1e-3:
        import cv2
        im = cv2.resize(im, (max(1, int(im.shape[1] * s)), max(1, int(im.shape[0] * s))), interpolation=cv2.INTER_LINEAR)
    h, w = im.shape[:2]
    X = x if neo[1] == "l" else x - w / 2 if neo[1] == "c" else x - w
    Y = y if neo[0] == "t" else y - h / 2 if neo[0] == "c" else y - h
    X, Y = int(round(X)), int(round(Y))
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(fr.shape[1], X + w), min(fr.shape[0], Y + h)
    if x1 <= x0 or y1 <= y0: return fr
    sub = im[y0 - Y:y1 - Y, x0 - X:x1 - X]; k = sub[..., 3:4] / 255 * a
    fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - k) + sub[..., :3] * k
    return fr


def bong(im, r=10, a=0.75, dy=4):
    """Thêm bóng đổ mềm dưới ảnh RGBA PIL (giữ kích thước + lề)."""
    pad = r * 2
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    m = Image.new("L", out.size); m.paste(im.getchannel("A"), (pad, pad + dy))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a)))
    out.alpha_composite(sh); out.alpha_composite(im, (pad, pad))
    return out


def chu_anh(txt, f, s, mau=TRANG, vien=0, mau_vien=(0, 0, 0)):
    fo = font(f, s); bb = fo.getbbox(txt, stroke_width=vien)
    im = Image.new("RGBA", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4))
    ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), txt, font=fo, fill=mau + (255,), stroke_width=vien, stroke_fill=mau_vien + (255,))
    return im


def chu_nhieu_mau(phan, f, s, khoang=0):
    """phan = [(chữ, màu), ...] trên 1 dòng → ảnh PIL RGBA (cao theo font, căn baseline)."""
    fo = font(f, s); asc, desc = fo.getmetrics()
    rong = int(sum(fo.getlength(t) for t, _ in phan)) + 8
    im = Image.new("RGBA", (rong, asc + desc + 8)); d = ImageDraw.Draw(im); x = 4
    for t, m in phan:
        d.text((x, 4), t, font=fo, fill=m + (255,)); x += fo.getlength(t)
    return im


def hop_bo(w, h, r, nen, vien=None, day_vien=3):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w - 2, h - 2), r, fill=nen, outline=vien, width=day_vien if vien else 0)
    return im


def la_so(txt): return bool(re.search(r"\d", txt))


# ---------------- KIỂU C ----------------
class TieuDe:
    """Tiêu đề 2 dòng giữa trên: dòng 1 trắng, dòng 2 vàng (in hoa). Hiện: trượt lên + mờ dần vào."""
    def __init__(self, d1, d2="", y=150, c1=78, c2=60, mau2=VANG):
        l1 = chu_anh(d1.upper(), F_DEN, c1); l2 = chu_anh(d2.upper(), F_DEN, c2, mau2) if d2 else None
        while l1.width > W - 80:                      # quá rộng → thu nhỏ
            c1 -= 4; l1 = chu_anh(d1.upper(), F_DEN, c1)
        while l2 is not None and l2.width > W - 80:
            c2 -= 4; l2 = chu_anh(d2.upper(), F_DEN, c2, mau2)
        h = l1.height + (l2.height + 14 if l2 else 0); w = max(l1.width, l2.width if l2 else 0)
        im = Image.new("RGBA", (w, h)); im.alpha_composite(l1, ((w - l1.width) // 2, 0))
        if l2: im.alpha_composite(l2, ((w - l2.width) // 2, l1.height + 14))
        self.im = np_rgba(bong(im, 12, 0.85)); self.y = y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        u = ease(t / 0.35)
        return dan(fr, self.im, W / 2, self.y + (1 - u) * 26 - 24, a=u * a_ngoai, neo="tc")


class ChipNgay:
    def __init__(self, txt, x=62, y=96):
        c = chu_anh(txt, F_DAM, 26, VANG); w, h = c.width + 30, c.height + 16
        im = hop_bo(w, h, 6, (0, 0, 0, 90), VANG + (255,), 3); im.alpha_composite(c, (15, 8))
        self.im = np_rgba(im); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        return dan(fr, self.im, self.x, self.y, a=ease(t / 0.3) * a_ngoai)


class TenKenh:
    def __init__(self, txt, x=W - 52, y=98):
        self.im = np_rgba(bong(chu_anh(txt, F_DAM, 27), 6, 0.6)); self.x, self.y = x, y

    def ve(self, fr, t=0, a_ngoai=1.0):
        return dan(fr, self.im, self.x, self.y, a=0.92 * a_ngoai, neo="tr")


class Nguon:
    """Dòng nguồn nhỏ ở đáy (bắt buộc khi có số liệu/ảnh vệ tinh)."""
    def __init__(self, txt, y=H - 34):
        fo = font(F_DAM, 17)
        while fo.getlength(txt) > W - 50 and fo.size > 12: fo = font(F_DAM, fo.size - 1)
        im = Image.new("RGBA", (W, 30)); ImageDraw.Draw(im).text((W / 2, 4), txt, font=fo, fill=(255, 255, 255, 150), anchor="ma")
        self.im = np_rgba(im); self.y = y

    def ve(self, fr, t=0, a_ngoai=1.0): return dan(fr, self.im, 0, self.y, a=a_ngoai)


class TheSo:
    """Thẻ số liệu navy trong suốt: chấm tròn + nhãn in hoa + dòng phụ + SỐ TO."""
    def __init__(self, nhan, so, phu="", x=48, y=1080, rong=640, mau_so=TRANG):
        n = chu_anh(nhan.upper(), F_DAM, 31); p = chu_anh(phu.upper(), F_DAM, 22, (175, 190, 225)) if phu else None
        s = chu_anh(so, F_DEN, 96, mau_so)
        rong = max(rong, n.width + 110, s.width + 60, (p.width + 60) if p else 0)
        h = 30 + n.height + (p.height + 10 if p else 0) + 18 + s.height + 34
        im = hop_bo(rong, h, 18, (20, 42, 120, 205), (95, 150, 255, 255), 3); d = ImageDraw.Draw(im)
        d.ellipse((26, 30, 26 + 30, 60), fill=(90, 160, 255, 255))
        im.alpha_composite(n, (74, 28)); y0 = 28 + n.height + 10
        if p: im.alpha_composite(p, (30, y0)); y0 += p.height + 10
        im.alpha_composite(s, (28, y0 + 8))
        self.im = np_rgba(bong(im, 16, 0.6)); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        sc = 0.86 + 0.14 * back(t / 0.4)
        h, w = self.im.shape[:2]
        return dan(fr, self.im, self.x + w / 2, self.y + h / 2, a=min(1, t / 0.18) * a_ngoai, s=sc, neo="cc")


class BieuDoCot:
    """Thẻ biểu đồ cột: cột mọc dần, số đếm lên. cot = [(nhãn dưới, giá trị, chữ số trên cột)]."""
    def __init__(self, tieu_de, cot, nguon="", x=60, y=520, rong=960, cao=640, mau=(70, 140, 255), mau_cot=None):
        self.tieu_de, self.cot, self.nguon = tieu_de, cot, nguon
        self.x, self.y, self.w, self.h, self.mau = x, y, rong, cao, mau
        self.mau_cot = mau_cot or [mau] * len(cot)
        nen = hop_bo(rong, cao, 20, (14, 24, 60, 215), (60, 80, 150, 255), 2)
        nen.alpha_composite(chu_anh(tieu_de.upper(), F_DAM, 30, VANG), (30, 28))
        if nguon:
            ImageDraw.Draw(nen).text((30, cao - 40), nguon, font=font(F_DAM, 19), fill=(170, 180, 210, 255))
        self.nen = np_rgba(nen)
        self.vmax = max(v for _, v, _ in cot)

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        a = min(1, t / 0.25) * a_ngoai
        fr = dan(fr, self.nen, self.x, self.y, a=a)
        n = len(self.cot); vung = self.w - 80; bw = min(170, vung / n * 0.55); day = self.y + self.h - 100; top = self.y + 150
        for i, (nh, v, chu) in enumerate(self.cot):
            u = ease((t - 0.25 - 0.35 * i) / 0.8)
            if u <= 0: continue
            cx = self.x + 40 + vung * (i + 0.5) / n; hh = (day - top) * v / self.vmax * u
            im = hop_bo(int(bw), max(14, int(hh)), 10, self.mau_cot[i] + (255,))
            fr = dan(fr, np_rgba(im), cx, day, a=a, neo="bc")
            fr = dan(fr, np_rgba(chu_anh(nh, F_DAM, 26)), cx, day + 14, a=a, neo="tc")
            so = chu if u >= 0.999 else _dem(chu, u)
            fr = dan(fr, np_rgba(chu_anh(so, F_DEN, 44)), cx, day - hh - 12, a=a, neo="bc")
        return fr


def _dem(chu, u):
    """Đếm số lên theo u (giữ định dạng 1.234 / 19,7)."""
    m = re.search(r"[\d.,]+", chu)
    if not m: return chu
    raw = m.group(0); dec = "," in raw
    v = float(raw.replace(".", "").replace(",", ".")); x = v * u
    if dec:
        nd = len(raw.split(",")[1]); s = f"{x:.{nd}f}".replace(".", ",")
    else:
        s = f"{int(round(x)):,}".replace(",", ".")
    return chu[:m.start()] + s + chu[m.end():]


class TheBao:
    """Thẻ trích báo: nền trắng, dải đầu đỏ 'Theo ...', tiêu đề đậm, nội dung; đoạn 'to_vang' được tô nền vàng."""
    def __init__(self, nguon, tieu_de, noi_dung, to_vang="", x=70, y=560, rong=940):
        pad = 30; fo_t, fo_n = font(F_DEN, 36), font(F_DAM, 28)
        dong_t = _ngat(tieu_de, fo_t, rong - 2 * pad); dong_n = _ngat(noi_dung, fo_n, rong - 2 * pad)
        h = 58 + 22 + len(dong_t) * 48 + 14 + len(dong_n) * 40 + 28
        im = hop_bo(rong, h, 14, (250, 250, 248, 255)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, rong - 1, 58), 14, fill=DO + (255,)); d.rectangle((0, 30, rong - 1, 58), fill=DO + (255,))
        d.text((pad, 13), nguon, font=font(F_DAM, 26), fill=(255, 255, 255, 255))
        yy = 58 + 22
        for l in dong_t:
            d.text((pad, yy), l, font=fo_t, fill=(20, 20, 25, 255)); yy += 48
        yy += 14
        for l in dong_n:
            k = l.find(to_vang) if to_vang else -1
            if k >= 0:
                x0 = pad + fo_n.getlength(l[:k]); x1 = x0 + fo_n.getlength(to_vang)
                d.rectangle((x0 - 4, yy + 3, x1 + 4, yy + 38), fill=(255, 214, 40, 255))
            d.text((pad, yy), l, font=fo_n, fill=(45, 45, 50, 255)); yy += 40
        self.im = np_rgba(bong(im, 18, 0.55)); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        u = ease(t / 0.45)
        return dan(fr, self.im, self.x, self.y + (1 - u) * 60, a=min(1, t / 0.2) * a_ngoai)

def _ngat(txt, fo, rong):
    out, cur = [], ""
    for w in txt.split():
        th = (cur + " " + w).strip()
        if fo.getlength(th) <= rong: cur = th
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


class CheckList:
    """Thẻ danh sách có ô tick hiện lần lượt (mỗi dòng cách 'nhip' giây)."""
    def __init__(self, tieu_de, dong, x=60, y=600, rong=820, nhip=0.6, gach=()):
        self.tieu_de, self.dong, self.x, self.y, self.w, self.nhip, self.gach = tieu_de, dong, x, y, rong, nhip, set(gach)
        fo = font(F_DAM, 28)
        self.items = []
        for i, l in enumerate(dong):
            lines = _ngat(l, fo, rong - 120); hh = 26 + 38 * len(lines)
            im = hop_bo(rong, hh, 10, (240, 244, 255, 235)); d = ImageDraw.Draw(im)
            yy = 13
            for ln in lines:
                d.text((24, yy), ln, font=fo, fill=(20, 30, 60, 255)); yy += 38
            d.rounded_rectangle((rong - 62, hh / 2 - 18, rong - 26, hh / 2 + 18), 6, fill=(40, 110, 255, 255))
            d.line((rong - 54, hh / 2, rong - 46, hh / 2 + 9, rong - 33, hh / 2 - 9), fill=(255, 255, 255, 255), width=5)
            if i in self.gach: d.line((20, hh / 2, rong - 80, hh / 2), fill=(220, 40, 40, 255), width=4)
            self.items.append(np_rgba(im))
        hd = hop_bo(len(tieu_de) * 17 + 60, 44, 8, (30, 90, 230, 255))
        ImageDraw.Draw(hd).text((20, 7), tieu_de.upper(), font=font(F_DAM, 24), fill=(255, 255, 255, 255))
        self.hd = np_rgba(hd)

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        fr = dan(fr, self.hd, self.x, self.y, a=min(1, t / 0.2) * a_ngoai)
        y = self.y + 58
        for i, im in enumerate(self.items):
            u = (t - 0.25 - i * self.nhip) / 0.3
            if u > 0: fr = dan(fr, im, self.x + (1 - ease(u)) * -40, y, a=min(1, u) * a_ngoai)
            y += im.shape[0] + 12
        return fr


class PhuDeKaraoke:
    """Phụ đề cụm 3–6 chữ (trắng, đậm, chữ thường), chữ hiện theo lời đọc; số + từ khoá tô vàng. y ≈ 1400 như mẫu."""
    def __init__(self, moc, tu_khoa=(), y=1400, co=50, toi_da=6, mau_nhan=VANG):
        self.y, self.co, self.mau_nhan = y, co, mau_nhan
        kw = {k.lower() for k in tu_khoa}
        self.cum = []
        for c in moc["cau"]:
            tu = c["tu"]; i = 0
            while i < len(tu):
                n = min(toi_da, len(tu) - i)
                # ngắt cụm ở dấu câu nếu có
                for k in range(i, i + n):
                    if re.search(r"[,.;:?!]$", tu[k][2]) and k - i >= 2: n = k - i + 1; break
                if len(tu) - (i + n) in (1, 2) and n + len(tu) - (i + n) <= toi_da + 2: n = len(tu) - i
                cum = tu[i:i + n]
                self.cum.append([(s, e, w, la_so(w) or re.sub(r"[^\w]", "", w.lower()) in kw) for s, e, w in cum])
                i += n
        self.cache = {}

    def _anh(self, k, n):
        key = (k, n)
        if key not in self.cache:
            cum = self.cum[k][:n]
            phan = []
            for j, (s, e, w, nhan) in enumerate(cum):
                ww = re.sub(r"[,;:]$", "", w)
                phan.append((ww + ("" if j == len(cum) - 1 else " "), self.mau_nhan if nhan else TRANG))
            im = chu_nhieu_mau(phan, F_DAM, self.co)
            self.cache[key] = np_rgba(bong(im, 8, 0.9, 3))
        return self.cache[key]

    def ve(self, fr, t, a_ngoai=1.0):
        for k, cum in enumerate(self.cum):
            s0, e1 = cum[0][0], cum[-1][1]
            nxt = self.cum[k + 1][0][0] if k + 1 < len(self.cum) else e1 + 0.6
            if s0 - 0.05 <= t < min(nxt, e1 + 0.7):
                n = sum(1 for s, *_ in cum if s - 0.05 <= t)
                return dan(fr, self._anh(k, max(1, n)), W / 2, self.y, a=a_ngoai, neo="tc")
        return fr


# ---------------- KIỂU A ----------------
class TieuDeSo:
    """Tiêu đề có số tròn (①) màu cam + 1–2 dòng in hoa cùng màu; dưới là hàng chỉ số nhỏ (CHIỀU DÀI / 19,7 KM)."""
    def __init__(self, so, d1, d2="", chi_so=(), x=60, y=220, mau=CAM, co=58):
        r = int(co * 0.78)
        l1 = chu_anh(d1.upper(), F_DEN, co, mau); l2 = chu_anh(d2.upper(), F_DEN, int(co * 0.8), mau) if d2 else None
        while 2 * r + 24 + max(l1.width, l2.width if l2 else 0) > W - 2 * x:
            co -= 4; r = int(co * 0.78); l1 = chu_anh(d1.upper(), F_DEN, co, mau); l2 = chu_anh(d2.upper(), F_DEN, int(co * 0.8), mau) if d2 else None
        w = 2 * r + 24 + max(l1.width, l2.width if l2 else 0) + 10
        hcs = 120 if chi_so else 0
        h = max(2 * r + 6, l1.height + (l2.height + 10 if l2 else 0)) + 24 + hcs
        im = Image.new("RGBA", (max(w, 600), h)); d = ImageDraw.Draw(im)
        d.ellipse((3, 3, 2 * r + 3, 2 * r + 3), outline=mau + (255,), width=6)
        d.text((r + 3, r + 3), str(so), font=font(F_DEN, int(r * 1.15)), fill=mau + (255,), anchor="mm")
        im.alpha_composite(l1, (2 * r + 24, max(0, r - l1.height // 2) if not l2 else 0))
        if l2: im.alpha_composite(l2, (2 * r + 24, l1.height + 10))
        x0 = 6; yb = h - hcs + 8
        for nh, gt in chi_so:
            d.text((x0, yb), nh.upper(), font=font(F_DAM, 28), fill=(255, 255, 255, 235))
            d.text((x0, yb + 38), gt, font=font(F_DEN, 54), fill=mau + (255,)); x0 += max(260, int(font(F_DEN, 54).getlength(gt)) + 60)
        self.im = np_rgba(bong(im, 12, 0.85)); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        u = ease(t / 0.4)
        return dan(fr, self.im, self.x + (1 - u) * -50, self.y, a=u * a_ngoai)

def icon(ten, sz=150):
    """Icon trắng trên ô đen bo góc: 'tien' (đồng xu $), 'tau' (tàu điện), 'ga' (ghim), 'nguoi'."""
    S = 4; s = sz * S; im = Image.new("RGBA", (s, s)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), 30 * S, fill=(12, 12, 14, 245))
    c = s / 2; lw = 6 * S; wc = (255, 255, 255, 255)
    if ten == "tien":
        for k in range(4): d.rounded_rectangle((c - 50 * S, c + (10 - k * 16) * S, c + 10 * S, c + (24 - k * 16) * S), 6 * S, outline=wc, width=lw // 2)
        d.ellipse((c - 5 * S, c - 25 * S, c + 52 * S, c + 32 * S), outline=wc, width=lw); d.text((c + 23 * S, c + 3 * S), "$", font=font(F_DEN, 44 * S), fill=wc, anchor="mm")
    elif ten == "tau":
        d.rounded_rectangle((c - 40 * S, c - 50 * S, c + 40 * S, c + 35 * S), 16 * S, outline=wc, width=lw)
        d.rectangle((c - 28 * S, c - 38 * S, c + 28 * S, c - 5 * S), outline=wc, width=lw // 2)
        for sx in (-1, 1): d.ellipse((c + sx * 22 * S - 7 * S, c + 12 * S, c + sx * 22 * S + 7 * S, c + 26 * S), fill=wc)
        d.line((c - 30 * S, c + 35 * S, c - 45 * S, c + 58 * S), fill=wc, width=lw); d.line((c + 30 * S, c + 35 * S, c + 45 * S, c + 58 * S), fill=wc, width=lw)
    elif ten == "ga":
        d.ellipse((c - 34 * S, c - 52 * S, c + 34 * S, c + 16 * S), outline=wc, width=lw); d.ellipse((c - 10 * S, c - 28 * S, c + 10 * S, c - 8 * S), fill=wc)
        d.line((c - 26 * S, c + 2 * S, c, c + 50 * S, c + 26 * S, c + 2 * S), fill=wc, width=lw, joint="curve")
    else:
        d.ellipse((c - 18 * S, c - 50 * S, c + 18 * S, c - 14 * S), outline=wc, width=lw)
        d.arc((c - 42 * S, c - 6 * S, c + 42 * S, c + 76 * S), 180, 360, fill=wc, width=lw)
    return im.resize((sz, sz), Image.LANCZOS)


class TheChiSo:
    """Kiểu A: icon vuông đen + nhãn nghiêng trắng in hoa + GIÁ TRỊ trên khối xanh chanh. Trượt từ trái vào."""
    def __init__(self, ten_icon, nhan, gia_tri, x=60, y=1100, mau=CHANH):
        ic = icon(ten_icon, 150)
        n = chu_anh(nhan.upper(), F_DAM, 30); n = n.transform(n.size, Image.AFFINE, (1, 0.18, -0.18 * n.height / 2, 0, 1, 0), Image.BICUBIC)
        g = chu_anh(gia_tri.upper(), F_DEN, 74, (10, 10, 10))
        kw = g.width + 40; kh = g.height + 22
        w = 150 + 26 + max(n.width, kw) + 10; h = max(150, n.height + 12 + kh)
        im = Image.new("RGBA", (w, h)); im.alpha_composite(ic, (0, (h - 150) // 2))
        im.alpha_composite(n, (176, 2)); d = ImageDraw.Draw(im)
        d.rectangle((176, n.height + 12, 176 + kw, n.height + 12 + kh), fill=mau + (255,)); im.alpha_composite(g, (196, n.height + 23))
        self.im = np_rgba(bong(im, 14, 0.7)); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        u = ease(t / 0.45)
        return dan(fr, self.im, self.x + (1 - u) * -260, self.y, a=min(1, t / 0.2) * a_ngoai)


class NhanKhoi:
    """Kiểu A: nhãn khối xám đậm chữ trắng in hoa (vd. 'TP HỒ CHÍ MINH')."""
    def __init__(self, txt, x=W / 2, y=980, co=70):
        c = chu_anh(txt.upper(), F_DEN, co); im = Image.new("RGBA", (c.width + 50, c.height + 34))
        ImageDraw.Draw(im).rectangle((0, 0, im.width, im.height), fill=(40, 40, 44, 235)); im.alpha_composite(c, (25, 17))
        self.im = np_rgba(bong(im, 14, 0.7)); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        u = ease(t / 0.35)
        return dan(fr, self.im, self.x, self.y, a=u * a_ngoai, s=0.92 + 0.08 * u, neo="tc")


class PhuDeTrai:
    """Kiểu A (đoạn MC): phụ đề 2–3 dòng bên trái, vạch vàng đứng, từ khoá màu vàng cam."""
    def __init__(self, moc, tu_khoa=(), x=96, y=640, co=44, rong=700):
        self.x, self.y, self.co, self.rong = x, y, co, rong
        self.kw = {k.lower() for k in tu_khoa}; self.cau = moc["cau"]; self.cache = {}

    def _anh(self, i):
        if i in self.cache: return self.cache[i]
        fo = font(F_DEN, self.co); dong = [[]]; cur = 0
        for s, e, w in self.cau[i]["tu"]:
            ww = w + " "
            if cur + fo.getlength(ww) > self.rong and dong[-1]: dong.append([]); cur = 0
            dong[-1].append((ww, (255, 186, 30) if (la_so(w) or re.sub(r"[^\w]", "", w.lower()) in self.kw) else TRANG)); cur += fo.getlength(ww)
        ims = [chu_nhieu_mau(d, F_DEN, self.co) for d in dong]
        h = sum(i_.height for i_ in ims) - 6 * (len(ims) - 1)
        im = Image.new("RGBA", (self.rong + 60, h + 10)); ImageDraw.Draw(im).rectangle((0, 4, 9, h + 4), fill=(255, 186, 30, 255))
        y = 0
        for i_ in ims: im.alpha_composite(i_, (26, y)); y += i_.height - 6
        self.cache[i] = np_rgba(bong(im, 8, 0.85)); return self.cache[i]

    def ve(self, fr, t, a_ngoai=1.0):
        for i, c in enumerate(self.cau):
            if c["s"] - 0.05 <= t < c["e"] + 0.25:
                return dan(fr, self._anh(i), self.x - 26, self.y, a=min(1, (t - c["s"] + 0.05) / 0.15) * a_ngoai)
        return fr


# ---------------- KIỂU B ----------------
class ChuTo:
    """Kiểu B: chữ in hoa rất to giữa dưới, đổi theo từng cụm 1–2 từ của lời đọc, nảy nhẹ khi đổi."""
    def __init__(self, moc, y=1500, co=96, cum=2):
        self.y, self.co = y, co; self.cum = []
        for c in moc["cau"]:
            tu = c["tu"]; i = 0
            while i < len(tu):                       # cụm tối đa `cum` từ, ngắt ngay sau dấu câu
                j = i
                while j < min(len(tu), i + cum) - 1 and not re.search(r"[,.;:?!]$", tu[j][2]): j += 1
                g = tu[i:j + 1]; self.cum.append((g[0][0], g[-1][1], " ".join(w for _, _, w in g).upper())); i = j + 1
        self.cache = {}

    def ve(self, fr, t, a_ngoai=1.0):
        for k, (s, e, txt) in enumerate(self.cum):
            nxt = self.cum[k + 1][0] if k + 1 < len(self.cum) else e + 0.5
            if s - 0.03 <= t < nxt:
                if txt not in self.cache:
                    co = self.co; im = chu_anh(txt, F_DEN, co, vien=0)
                    while im.width > W - 90: co -= 6; im = chu_anh(txt, F_DEN, co)
                    self.cache[txt] = np_rgba(bong(im, 14, 0.95, 5))
                sc = 0.9 + 0.1 * back((t - s) / 0.22)
                return dan(fr, self.cache[txt], W / 2, self.y, a=a_ngoai, s=sc, neo="cc")
        return fr


class ChipNhan:
    """Kiểu B: chip nhãn nhỏ nền tối viền sáng (vd. 'HƯỚNG 1')."""
    def __init__(self, txt, y=230):
        c = chu_anh(txt.upper(), F_DAM, 28); im = hop_bo(c.width + 46, c.height + 22, (c.height + 22) // 2, (14, 22, 16, 230), (200, 220, 200, 255), 3)
        im.alpha_composite(c, (23, 11)); self.im = np_rgba(bong(im, 8, 0.6)); self.y = y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        return dan(fr, self.im, W / 2, self.y, a=ease(t / 0.25) * a_ngoai, s=0.85 + 0.15 * back(t / 0.3), neo="tc")


class TieuDeMau:
    """Kiểu B: tiêu đề in hoa 1 dòng màu (xanh chanh/vàng/đỏ) phía trên."""
    def __init__(self, txt, mau=(190, 235, 60), y=300, co=64):
        im = chu_anh(txt.upper(), F_DEN, co, mau)
        while im.width > W - 80: co -= 4; im = chu_anh(txt.upper(), F_DEN, co, mau)
        self.im = np_rgba(bong(im, 12, 0.85)); self.y = y

    def ve(self, fr, t, a_ngoai=1.0):
        if t < 0: return fr
        u = ease(t / 0.3)
        return dan(fr, self.im, W / 2, self.y + (1 - u) * 20, a=u * a_ngoai, neo="tc")
