"""Lớp đồ hoạ học từ 3 mẫu TikTok bản đồ (anh gửi 10/12/2026) — chi tiết: references/mau-tiktok-ban-do.md.

  E  "Sài Gòn trên bản đồ"  : vệ tinh tối, tiêu đề 2 tầng (dòng nhỏ trắng + dòng to VÀNG ÁNH KIM), chữ cũ mờ chồng khi đổi tên,
                               tuyến vàng dày vẽ dần, nhãn viên thuốc tối viền trắng, ảnh tư liệu nhỏ + chú thích nghiêng.
  F  "Võ Nam"  (neon)       : vệ tinh tối, vùng dự án VIỀN NEON phát sáng + số to neon giữa vùng, mỗi tuyến một màu neon,
                               chip vàng "TIN VUI 1/3", checklist thẻ đen viền xanh, làm mờ nền khi hiện thẻ.
  G  "Fujihome" (sáng)      : bản đồ xám nhạt tối giản, ranh giới đen dày, chip đen nhỏ + tiêu đề đen rất đậm trái trên,
                               phụ đề TRẮNG VIỀN ĐEN DÀY từ khoá vàng, hộp chú thích trắng ở dưới, vòng khoanh nét đứt, đồng hồ hành trình.
Mọi lớp: .ve(fr, t) như lop_chu (fr float32 RGB 1080x1920, t = giây kể từ lúc hiện).
"""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import lop_chu as L

W, H = 1080, 1920
VANG_KIM = ((255, 236, 150), (236, 178, 40))      # gradient trên → dưới
NEON = {"xanh_la": (80, 255, 120), "vang": (255, 214, 60), "cyan": (60, 220, 255), "hong": (255, 90, 200), "cam": (255, 150, 40), "do": (255, 70, 70)}


def _ease(u): return L.ease(u)


# ---------------- E: tiêu đề vàng ánh kim + chữ cũ mờ chồng ----------------
def chu_vang_kim(txt, co=96, f=None):
    f = f or L.F_DEN
    m = L.chu_anh(txt, f, co, (255, 255, 255)); w, h = m.size
    g = np.linspace(0, 1, h)[:, None]
    a, b = np.array(VANG_KIM[0]), np.array(VANG_KIM[1])
    rgb = (a * (1 - g[..., None]) + b * g[..., None]).repeat(w, 1).astype(np.uint8)
    im = Image.fromarray(rgb).convert("RGBA"); im.putalpha(m.getchannel("A"))
    glow = Image.new("RGBA", (w + 60, h + 60)); gm = Image.new("L", glow.size); gm.paste(m.getchannel("A"), (30, 30))
    glow.putalpha(gm.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.55)))
    glow = Image.composite(Image.new("RGBA", glow.size, (255, 190, 40, 255)), glow, glow.getchannel("A"))
    out = Image.new("RGBA", glow.size); out.alpha_composite(glow); out.alpha_composite(im, (30, 30))
    return out


class TieuDeHaiTang:
    """Dòng nhỏ trắng (mốc / ngữ cảnh) + dòng to vàng ánh kim; cu = chữ cũ hiện mờ chồng phía sau (đổi tên)."""
    def __init__(self, nho, to, cu="", y=150, co_nho=44, co_to=96):
        a = L.chu_anh(nho.upper(), L.F_DEN, co_nho, (255, 255, 255)); b = chu_vang_kim(to.upper(), co_to)
        while b.width > W - 60: co_to -= 6; b = chu_vang_kim(to.upper(), co_to)
        self.a, self.b, self.y = L.np_rgba(a), L.np_rgba(b), y
        self.c = L.np_rgba(L.chu_anh(cu.upper(), L.F_DEN, co_to, (200, 200, 200))) if cu else None

    def ve(self, fr, t, a_ngoai=1.0):
        fr = L.dan(fr, self.a, W / 2, self.y, a=min(1, t / 0.25) * a_ngoai, neo="tc")
        yb = self.y + self.a.shape[0] + 4
        if self.c is not None:
            fr = L.dan(fr, self.c, W / 2, yb + 30, a=0.35 * a_ngoai, neo="tc")
        u = _ease((t - 0.15) / 0.4)
        return L.dan(fr, self.b, W / 2, yb, a=u * a_ngoai, s=0.92 + 0.08 * L.back((t - 0.15) / 0.4), neo="tc")


class NhanVienThuoc:
    """Nhãn viên thuốc nền tối viền trắng mảnh (gắn cạnh tuyến/điểm)."""
    def __init__(self, txt, co=34, nen=(22, 26, 40), vien=(235, 235, 240), mau=(255, 255, 255)):
        c = L.chu_anh(txt.upper(), L.F_DEN, co, mau); w, h = c.width + 44, c.height + 22
        im = Image.new("RGBA", (w + 6, h + 6)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, w, h), h // 2, fill=nen + (235,), outline=vien + (255,), width=3)
        im.alpha_composite(c, (25, 14)); self.im = L.np_rgba(L.bong(im, 8, 0.5, 4))

    def ve(self, fr, t, x=W / 2, y=H / 2, a_ngoai=1.0, neo="cc"):
        return L.dan(fr, self.im, x, y, a=min(1, t / 0.2) * a_ngoai, s=0.85 + 0.15 * L.back(t / 0.3), neo=neo)


def gach_ten_cu(fr, x0, y, x1, u, mau=(230, 50, 50), day=6):
    """Gạch ngang đỏ vẽ dần qua tên cũ."""
    if u <= 0: return fr
    cv2.line(fr, (int(x0), int(y)), (int(x0 + (x1 - x0) * min(1, u)), int(y)), mau, day, cv2.LINE_AA); return fr


# ---------------- F: neon ----------------
def vung_neon(fr, P, mau=NEON["xanh_la"], a=1.0, day=7, fill=0.16):
    """Viền vùng neon phát sáng (P = điểm màn hình Nx2). Nhiều lớp mờ chồng nhau như mẫu."""
    if a <= 0: return fr
    m = np.zeros(fr.shape[:2], np.float32); pts = np.round(np.asarray(P) * 4).astype(np.int32)
    cv2.polylines(m, [pts], True, 1.0, day, cv2.LINE_AA, shift=2)
    f = np.zeros_like(m); cv2.fillPoly(f, [pts], 1.0, cv2.LINE_AA, shift=2)
    c = np.array(mau, np.float32)
    g = cv2.GaussianBlur(m, (0, 0), 10) * 2.2 + cv2.GaussianBlur(m, (0, 0), 28) * 1.6
    fr = fr * (1 - f[..., None] * fill * a) + c * (f * fill * a)[..., None]
    fr = fr + c * np.clip(g * a, 0, 1.2)[..., None] * 0.75
    lo = np.clip(m * a, 0, 1)[..., None]
    return np.clip(fr * (1 - lo) + (c * 0.45 + 255 * 0.55) * lo, 0, 255)


def tuyen_neon(fr, P, mau=NEON["vang"], u=1.0, a=1.0, day=8, cham_dau=True):
    """Tuyến neon (màn hình) vẽ dần, đầu tuyến có chấm sáng."""
    if u <= 0 or a <= 0: return fr
    P = np.asarray(P, np.float32); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Lm = seg[-1] * min(1, u)
    k = max(1, int(np.searchsorted(seg, Lm))); k = min(k, len(P) - 1)
    q = np.vstack([P[:k], P[k - 1] + (P[k] - P[k - 1]) * ((Lm - seg[k - 1]) / max(1e-6, seg[k] - seg[k - 1]))])
    m = np.zeros(fr.shape[:2], np.float32); cv2.polylines(m, [np.round(q * 4).astype(np.int32)], False, 1.0, day, cv2.LINE_AA, shift=2)
    if cham_dau and u < 1: cv2.circle(m, (int(q[-1][0] * 4), int(q[-1][1] * 4)), int(day * 1.6 * 4), 1.0, -1, cv2.LINE_AA, shift=2)
    c = np.array(mau, np.float32); g = cv2.GaussianBlur(m, (0, 0), 9) * 2.0
    fr = fr + c * np.clip(g * a, 0, 1)[..., None] * 0.8
    lo = (m * a)[..., None]
    return np.clip(fr * (1 - lo) + (c * 0.5 + 255 * 0.5) * lo, 0, 255)


class SoNeon:
    """Số to chữ neon (vd. '14,01 HA') đặt giữa vùng."""
    def __init__(self, txt, mau=NEON["xanh_la"], co=110):
        c = L.chu_anh(txt, L.F_DEN, co, tuple(int(v * 0.6 + 255 * 0.4) for v in mau)); w, h = c.size
        g = Image.new("RGBA", (w + 80, h + 80)); gm = Image.new("L", g.size); gm.paste(c.getchannel("A"), (40, 40))
        g = Image.composite(Image.new("RGBA", g.size, mau + (255,)), Image.new("RGBA", g.size), gm.filter(ImageFilter.GaussianBlur(16)))
        g.alpha_composite(c, (40, 40)); self.im = L.np_rgba(g)

    def ve(self, fr, t, x=W / 2, y=H / 2, a_ngoai=1.0):
        return L.dan(fr, self.im, x, y, a=min(1, t / 0.3) * a_ngoai, s=0.8 + 0.2 * L.back(t / 0.4), neo="cc")


class ChipVang:
    """Chip vàng chữ đen nhỏ ('TẬP 9', 'TIN VUI 1/3')."""
    def __init__(self, txt, co=36):
        c = L.chu_anh(txt.upper(), L.F_DEN, co, (20, 20, 24)); im = L.hop_bo(c.width + 34, c.height + 20, 12, (255, 214, 60, 255))
        im.alpha_composite(c, (17, 10)); self.im = L.np_rgba(im)

    def ve(self, fr, t, x=W / 2, y=380, a_ngoai=1.0):
        return L.dan(fr, self.im, x, y, a=min(1, t / 0.2) * a_ngoai, s=0.8 + 0.2 * L.back(t / 0.3), neo="tc")


def mo_nen(fr, u, sigma=14, toi=0.45):
    """Làm mờ + tối nền khi hiện thẻ/checklist (mẫu F)."""
    if u <= 0: return fr
    b = cv2.GaussianBlur(fr, (0, 0), sigma * u) * (1 - toi * u)
    return b


class CheckListNeon:
    """Thẻ đen viền xanh neon, ô tick xanh / ô trống; dòng tick lần lượt."""
    def __init__(self, tieu_de, dong, x=W / 2, y=700, rong=900, mau=NEON["xanh_la"]):
        self.dong, self.x, self.y, self.mau = dong, x, y, mau
        fo = L.font(L.F_DAM, 40); ft = L.font(L.F_DEN, 34); lh = 84
        h = 110 + lh * len(dong); self.lh = lh; self.rong = rong
        im = Image.new("RGBA", (rong, h)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((2, 2, rong - 3, h - 3), 26, fill=(12, 16, 14, 235), outline=mau + (255,), width=4)
        d.text((34, 30), tieu_de.upper(), font=ft, fill=(255, 220, 80, 255)); d.line([(30, 88), (rong - 30, 88)], fill=(80, 90, 85, 255), width=2)
        for k, (txt, xong) in enumerate(dong):
            yy = 108 + k * lh; d.rounded_rectangle((34, yy, 84, yy + 50), 8, outline=(220, 220, 220, 255), width=4)
            d.text((110, yy + 2), txt, font=fo, fill=(240, 240, 240, 255))
        self.nen = L.np_rgba(im)
        tick = Image.new("RGBA", (50, 50)); td = ImageDraw.Draw(tick); td.rounded_rectangle((0, 0, 49, 49), 8, fill=mau + (255,))
        td.line([(11, 26), (21, 36), (39, 14)], fill=(10, 20, 10, 255), width=7); self.tick = L.np_rgba(tick)

    def ve(self, fr, t, a_ngoai=1.0, nhip=0.6):
        x0 = self.x - self.rong / 2
        fr = L.dan(fr, self.nen, self.x, self.y, a=min(1, t / 0.25) * a_ngoai, neo="tc")
        for k, (_, xong) in enumerate(self.dong):
            u = (t - 0.4 - k * nhip) / 0.25
            if xong and u > 0: fr = L.dan(fr, self.tick, x0 + 59, self.y + 133 + k * self.lh, a=min(1, u) * a_ngoai, s=0.6 + 0.4 * L.back(u), neo="cc")
        return fr


# ---------------- G: sáng tối giản ----------------
class TieuDeTraiTren:
    """Chip đen nhỏ '• BẢN ĐỒ · QUẬN 9' + tiêu đề đen rất đậm, căn trái trên."""
    def __init__(self, chip, tieu_de, x=56, y=200, co=78):
        c = L.chu_anh("• " + chip.upper(), L.F_DEN, 28, (255, 255, 255)); im = L.hop_bo(c.width + 28, c.height + 16, 6, (24, 24, 28, 255))
        im.alpha_composite(c, (14, 8)); self.chip = L.np_rgba(im)
        self.td = L.np_rgba(L.chu_anh(tieu_de, L.F_DEN, co, (18, 18, 22), vien=4, mau_vien=(255, 255, 255))); self.x, self.y = x, y

    def ve(self, fr, t, a_ngoai=1.0):
        fr = L.dan(fr, self.chip, self.x, self.y, a=min(1, t / 0.2) * a_ngoai)
        return L.dan(fr, self.td, self.x - 4, self.y + self.chip.shape[0] + 8, a=_ease((t - 0.1) / 0.3) * a_ngoai)


class PhuDeVienDen:
    """Phụ đề kiểu TikTok: chữ trắng rất đậm VIỀN ĐEN DÀY, từ khoá vàng; theo mốc từng chữ (moc.json)."""
    def __init__(self, moc, tu_khoa=(), y=1330, co=62, toi_da=7):
        self.y, self.co = y, co; kh = {k.lower() for k in tu_khoa}; self.nhip = []
        for c in moc["cau"]:
            tu = c["tu"]
            for i in range(0, len(tu), toi_da):
                cc = tu[i:i + toi_da]; e = tu[i + toi_da][0] if i + toi_da < len(tu) else c["e"] + 0.2
                self.nhip.append((cc[0][0], e, [(w[2], w[2].strip(",.?!:;“”\"").lower() in kh or L.la_so(w[2])) for w in cc]))
        self.cache = {}

    def _anh(self, k):
        if k not in self.cache:
            phan = []
            for w, nhan in self.nhip[k][2]: phan.append((w + " ", (255, 214, 40) if nhan else (255, 255, 255)))
            fo = L.font(L.F_DEN, self.co); wtot = int(sum(fo.getlength(p) for p, _ in phan)) + 40
            im = Image.new("RGBA", (wtot, int(self.co * 1.5))); d = ImageDraw.Draw(im); x = 20
            for p, m in phan:
                d.text((x, 6), p, font=fo, fill=m + (255,), stroke_width=max(5, self.co // 9), stroke_fill=(0, 0, 0, 255)); x += fo.getlength(p)
            while im.width > W - 40: im = im.resize((int(im.width * 0.95), int(im.height * 0.95)), Image.LANCZOS)
            self.cache[k] = L.np_rgba(im)
        return self.cache[k]

    def ve(self, fr, t, a_ngoai=1.0):
        for k, (s, e, _) in enumerate(self.nhip):
            if s <= t < e:
                u = min(1, (t - s) / 0.12); return L.dan(fr, self._anh(k), W / 2, self.y, a=u * a_ngoai, s=0.94 + 0.06 * u, neo="cc")
        return fr


class HopChuThich:
    """Hộp chú thích trắng dưới khung, vạch vàng trên, mỗi dòng = (màu chấm/None, chữ); hiện lần lượt."""
    def __init__(self, dong, x=60, y=1440, rong=900):
        fo = L.font(L.F_DAM, 34); lh = 58; h = 40 + lh * len(dong)
        im = Image.new("RGBA", (rong, h)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, rong - 1, h - 1), 18, fill=(255, 255, 255, 245)); d.rectangle((18, 0, rong - 18, 5), fill=(255, 200, 40, 255))
        for k, (mau, txt) in enumerate(dong):
            yy = 24 + k * lh
            if mau: d.ellipse((30, yy + 10, 54, yy + 34), fill=tuple(mau) + (255,), outline=(30, 30, 30, 255), width=2)
            d.text((70, yy + 2), txt, font=fo, fill=(30, 30, 36, 255))
        self.im = L.np_rgba(L.bong(im, 12, 0.3, 6)); self.x, self.y, self.n, self.lh = x, y, len(dong), lh

    def ve(self, fr, t, a_ngoai=1.0, nhip=0.35):
        hien = min(self.n, int(max(0, t) / nhip) + 1)
        sub = self.im.copy(); cat = 24 + 14 + hien * self.lh + 24
        sub[cat:] = 0
        return L.dan(fr, sub, self.x - 24, self.y - 24, a=min(1, t / 0.2) * a_ngoai)


class DongHo:
    """Đồng hồ hành trình '6:52 Thứ Hai' chạy theo t (mô phỏng đi lại)."""
    def __init__(self, gio0=6 * 60 + 30, phut_moi_giay=4, thu="Thứ Hai", x=70, y=420):
        self.g0, self.k, self.thu, self.x, self.y = gio0, phut_moi_giay, thu, x, y; self.cache = {}

    def ve(self, fr, t, a_ngoai=1.0):
        p = int(self.g0 + max(0, t) * self.k); key = p
        if key not in self.cache:
            txt = f"{p // 60}:{p % 60:02d}"; a = L.chu_anh(txt, L.F_DEN, 48, (255, 255, 255)); b = L.chu_anh(self.thu, L.F_DAM, 28, (230, 230, 230))
            w = 90 + a.width + 16 + b.width + 30; im = L.hop_bo(w, 84, 16, (30, 34, 44, 245)); d = ImageDraw.Draw(im)
            d.ellipse((22, 20, 66, 64), fill=(255, 255, 255, 255)); ang = (p % 60) / 60 * 2 * math.pi - math.pi / 2
            d.line([(44, 42), (44 + 15 * math.cos(ang), 42 + 15 * math.sin(ang))], fill=(30, 34, 44, 255), width=4)
            im.alpha_composite(a, (84, 42 - a.height // 2)); im.alpha_composite(b, (84 + a.width + 16, 46 - b.height // 2))
            self.cache[key] = L.np_rgba(L.bong(im, 10, 0.4, 5))
        return L.dan(fr, self.cache[key], self.x, self.y, a=min(1, t / 0.2) * a_ngoai)


def vong_net_dut(fr, x, y, r, u=1.0, mau=(110, 50, 170), day=6, buoc=14):
    """Vòng tròn nét đứt khoanh cụm (vẽ dần theo u)."""
    n = int(2 * math.pi * r / buoc)
    for k in range(0, int(n * min(1, u)), 2):
        a0, a1 = 2 * math.pi * k / n - math.pi / 2, 2 * math.pi * (k + 1) / n - math.pi / 2
        cv2.line(fr, (int(x + r * math.cos(a0)), int(y + r * math.sin(a0))), (int(x + r * math.cos(a1)), int(y + r * math.sin(a1))), mau, day, cv2.LINE_AA)
    return fr


def dau_x(fr, x, y, s=70, u=1.0, mau=(225, 40, 40), day=16):
    """Dấu X đỏ loại trừ (vẽ 2 nét lần lượt)."""
    u1, u2 = min(1, u * 2), max(0, min(1, u * 2 - 1))
    cv2.line(fr, (int(x - s), int(y - s)), (int(x - s + 2 * s * u1), int(y - s + 2 * s * u1)), mau, day, cv2.LINE_AA)
    if u2 > 0: cv2.line(fr, (int(x + s), int(y - s)), (int(x + s - 2 * s * u2), int(y - s + 2 * s * u2)), mau, day, cv2.LINE_AA)
    return fr


def nen_toi_ve_tinh(fr, toi=0.55, khu_mau=0.55):
    """Vệ tinh tối khử màu (mẫu E/F) + dải tối trên cho tiêu đề."""
    g = fr.mean(axis=2, keepdims=True); fr = (g + (fr - g) * (1 - khu_mau)) * (1 - toi)
    yy = np.linspace(0, 1, fr.shape[0])[:, None, None]
    return fr * (0.55 + 0.45 * np.clip(yy / 0.22, 0, 1)) + np.array((10, 14, 24), np.float32) * (1 - np.clip(yy / 0.22, 0, 1)) * 0.4


def nen_sang_toi_gian(fr, xam=0.85):
    """Bản đồ xám nhạt tối giản (mẫu G): khử gần hết màu, sáng lên."""
    g = fr.mean(axis=2, keepdims=True); fr = g + (fr - g) * (1 - xam)
    return np.clip(fr * 0.35 + 236 * 0.65, 0, 255)
