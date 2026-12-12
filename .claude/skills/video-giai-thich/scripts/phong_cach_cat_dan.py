"""KIỂU I — "Cắt dán giấy / sổ tay địa phương" (nền giấy nhàu kẻ ô, nhãn băng keo xé, gắp thú).

Học từ clip mẫu anh gửi 12/12/2026 (TikTok @thodiatimtro "Vì sao Emart chọn Gò Vấp?", 1:55, 6 chương).
Phân tích: references/mau-cat-dan-giay.md.

Nét chính:
  - NỀN: giấy trắng NHÀU có lưới ô vuông mờ (như giấy kẻ ô vò lại), không bao giờ nền trơn; dải xanh rêu đậm phủ mép trên.
  - THANH CHƯƠNG trên cùng: "• TÊN SERIES · 2/6" vàng nhỏ + tên chương trắng đậm + vạch tiến độ (xong vàng, đang đỏ, chưa xám)
    + chip tên kênh bên phải. Người xem luôn biết đang ở chương mấy.
  - CHỮ = NHÃN GIẤY XÉ: băng vàng chữ xanh rêu đậm IN HOA (ý chính), nhãn đỏ chữ trắng (nhấn mạnh), giấy trắng chữ đậm (ghi chú),
    dòng phụ nghiêng nhỏ dán chồng lên góc nhãn chính; mọi nhãn hơi xoay (-6°…+6°), mép xé có viền xơ trắng, bóng đổ mềm.
  - ĐỒ VẬT CẮT DÁN kể chuyện: gắp thú (kẹp thả từ trên xuống gắp/thả vật), lịch bóc "NĂM 2015", đồng hồ lật số ngày,
    máy bay giấy bay dọc trục thời gian, kính lúp, micro, người que xanh rêu, sạp chợ, cái giỏ, con dấu đỏ viền "ĐẦU TIÊN",
    bong bóng "…", mảnh ghép (2 ý ghép thành 1).
  - BẢN ĐỒ GIẤY: tấm bản đồ phẳng màu kem, quận đang nói tô VÀNG, ranh giới nét đứt xanh rêu, tên quận chữ xám in hoa,
    đường chính đỏ mảnh, ghim đỏ; tấm bản đồ có mép xé như cắt từ tờ khác dán lên.
  - NGUỒN: chip xanh rêu nhỏ ở đáy ("Theo VnExpress (2015)"), ghi "MINH HOẠ" ở góc hình vẽ không phải ảnh thật.
  - NHỊP: ~1 vật/nhãn mới mỗi 1–2 s, vào bằng "dán bốp" (phóng 0.6→1 có nảy + xoay), ra bằng trượt/che; câu hỏi kết + "BÌNH LUẬN".
Mọi lớp: .ve(fr, t, ...) — fr float32 RGB 1080x1920, t = giây kể từ lúc lớp xuất hiện.
"""
import math
from functools import lru_cache
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import lop_chu as L

W, H = 1080, 1920
F_DEN, F_DAM = L.F_DEN, L.F_DAM
REU = (24, 62, 44)          # xanh rêu đậm: chữ trên băng vàng, người que, chip nguồn
VANG = (247, 206, 62)       # băng keo / quận đang nói
DO = (222, 64, 42)          # nhãn nhấn mạnh, ghim
KEM = (236, 226, 200)       # nền bản đồ giấy
GIAY = (246, 244, 238)      # giấy trắng ngà
XAM = (150, 150, 146)
TRANG = (255, 255, 255)
Y_THANH = 250               # thanh chương (né ~240 px UI TikTok trên cùng)


def _u(t, t0, d): return min(max((t - t0) / d, 0.0), 1.0)
def ease(u): return L.ease(u)
def back(u): return L.back(u)


# ======================================================================= NỀN
@lru_cache(2)
def _nen_giay(seed=3, o=40):
    """Giấy kẻ ô bị vò: các MẶT PHẲNG nhỏ (Voronoi) nghiêng ngẫu nhiên → mảng sáng/tối có nếp gấp thẳng, lưới gãy theo nếp."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed); h2, w2 = H // 2, W // 2
    pts = rng.random((70, 2)) * (w2, h2)
    yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
    _, idx = cKDTree(pts).query(np.c_[xx.ravel(), yy.ravel()]); idx = idx.reshape(h2, w2)
    gx, gy, c0 = rng.normal(0, 0.11, 70), rng.normal(0, 0.11, 70), rng.normal(0, 3, 70)
    sang = c0[idx] + gx[idx] * (xx - pts[idx, 0]) + gy[idx] * (yy - pts[idx, 1])
    sang = cv2.GaussianBlur(sang.astype(np.float32), (0, 0), 1.6) + cv2.GaussianBlur(rng.standard_normal((h2, w2)).astype(np.float32), (0, 0), 60) * 90
    bien = (cv2.Laplacian(idx.astype(np.float32), cv2.CV_32F) != 0).astype(np.float32)
    sang = sang - cv2.GaussianBlur(bien, (0, 0), 0.7) * 6
    dx = (rng.normal(0, 2.2, 70)[idx]).astype(np.float32); dy = (rng.normal(0, 2.2, 70)[idx]).astype(np.float32)
    up = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    sang, dx, dy = up(sang), up(dx), up(dy)
    sang += cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.0) * 2.5
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    gx_ = np.abs(((X + dx) % o) - o / 2); gy_ = np.abs(((Y + dy) % o) - o / 2)
    luoi = np.clip(1.5 - np.minimum(o / 2 - gx_, o / 2 - gy_), 0, 1) * 0.42
    nen_ = 224 + sang
    fr = np.dstack([nen_ + 1, nen_ - 1, nen_ - 4]).astype(np.float32)
    fr = fr * (1 - luoi[..., None]) + np.array([96, 98, 100], np.float32) * luoi[..., None]
    return np.clip(fr, 0, 255)


@lru_cache(1)
def _dai_tren():
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    return np.clip(1.35 - yy / 460, 0, 1) ** 1.5


def nen(mau_tren=(16, 44, 32)):
    """Khung nền mới: giấy nhàu kẻ ô + dải xanh rêu mép trên (chỗ thanh chương)."""
    fr = _nen_giay().copy(); k = _dai_tren()
    return fr * (1 - k) + np.array(mau_tren, np.float32) * k


def toi_vien(fr, a=0.18):
    """Tối nhẹ 4 góc như ảnh chụp tờ giấy (dùng cho cảnh kết)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.6
    return fr * (1 - a * np.clip(r, 0, 1) ** 2)[..., None]


# ======================================================================= GIẤY XÉ
def _mep(n, rng, bien=5.0):
    """Độ lệch mép xé dọc 1 cạnh dài n px."""
    a = cv2.GaussianBlur(rng.standard_normal((1, n + 40)).astype(np.float32), (0, 0), 6)[0, 20:20 + n]
    b = rng.standard_normal(n).astype(np.float32) * 0.35
    return (a / (np.abs(a).max() + 1e-6)) * bien + b * bien * 0.5


def _hinh_xe(w, h, rng, bien=5.0, lui=0.0):
    """Đa giác hình chữ nhật mép xé (w×h), thụt vào `lui` px."""
    pts = []
    st = 3
    for x, d in zip(range(0, w, st), _mep(len(range(0, w, st)), rng, bien)): pts.append((x, lui + abs(d)))
    for y, d in zip(range(0, h, st), _mep(len(range(0, h, st)), rng, bien)): pts.append((w - lui - abs(d), y))
    for x, d in zip(range(w, 0, -st), _mep(len(range(w, 0, -st)), rng, bien)): pts.append((x, h - lui - abs(d)))
    for y, d in zip(range(h, 0, -st), _mep(len(range(h, 0, -st)), rng, bien)): pts.append((lui + abs(d), y))
    return pts


def giay_xe(w, h, mau, seed=0, vien_xo=True, bien=5.0, van=True):
    """Tấm giấy màu mép xé (PIL RGBA, đã có bóng). vien_xo = viền xơ trắng như giấy bị xé lộ lõi."""
    rng = np.random.default_rng(seed)
    pad = 10; im = Image.new("RGBA", (w + pad * 2, h + pad * 2)); d = ImageDraw.Draw(im)
    if vien_xo:
        d.polygon([(x + pad, y + pad) for x, y in _hinh_xe(w, h, rng, bien * 1.3, -4)], fill=(250, 249, 244, 255))
    d.polygon([(x + pad, y + pad) for x, y in _hinh_xe(w, h, rng, bien, 3 if vien_xo else 0)], fill=tuple(mau) + (255,))
    if van:  # vân giấy nhẹ
        a = np.asarray(im).astype(np.float32)
        n = cv2.GaussianBlur(rng.standard_normal(a.shape[:2]).astype(np.float32), (0, 0), 1.2) * 7
        a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255)
        im = Image.fromarray(a.astype(np.uint8))
    return L.bong(im, 9, 0.38, 5)


def nghieng_chu(im, k=0.2):
    """Chữ nghiêng giả (dòng phụ kiểu viết tay) bằng phép xô."""
    w, h = im.size; dx = int(abs(k) * h)
    return im.transform((w + dx, h), Image.AFFINE, (1, k, -dx if k > 0 else 0, 0, 1, 0), Image.BICUBIC)


def _xoay(im, goc):
    return im.rotate(goc, resample=Image.BICUBIC, expand=True) if abs(goc) > 0.05 else im


# ======================================================================= NHÃN
KIEU_NHAN = {  # nền, chữ
    "vang": (VANG, REU), "do": (DO, TRANG), "trang": (GIAY, REU), "reu": (REU, TRANG), "kem": (KEM, REU),
}


class Nhan:
    """Nhãn giấy xé 1–2 dòng. dong = ["GÒ VẤP"] hoặc ["ĐẠI SIÊU THỊ", "đầu tiên"] (dòng thường → nhỏ nghiêng).
    phu = dòng phụ nghiêng nhỏ dán chồng góc dưới-phải (vd. "hơn 10 năm trước")."""

    def __init__(self, dong, kieu="vang", co=92, goc=-3.0, phu=None, kieu_phu="trang", seed=1):
        nen_m, chu_m = KIEU_NHAN[kieu]
        anh = []
        for s in dong:
            hoa = s == s.upper()
            c = L.chu_anh(s, F_DEN if hoa else F_DAM, co if hoa else co * 0.62, chu_m)
            anh.append(c if hoa else nghieng_chu(c, 0.18))
        w = max(a.width for a in anh) + int(co * 0.62); h = sum(a.height for a in anh) + int(co * 0.18) * (len(anh) - 1) + int(co * 0.48)
        g = giay_xe(w, h, nen_m, seed)
        y = (g.height - (h - int(co * 0.48))) // 2
        for a in anh:
            g.alpha_composite(a, ((g.width - a.width) // 2, y)); y += a.height + int(co * 0.18)
        if phu:
            nm, cm = KIEU_NHAN[kieu_phu]
            c = nghieng_chu(L.chu_anh(phu, F_DAM, co * 0.42, cm), 0.18)
            p = giay_xe(c.width + 36, c.height + 22, nm, seed + 7, bien=3)
            p.alpha_composite(c, ((p.width - c.width) // 2, (p.height - c.height) // 2))
            p = _xoay(p, 3)
            out = Image.new("RGBA", (max(g.width, int(g.width * 0.45) + p.width), g.height + int(p.height * 0.6)))
            out.alpha_composite(g, (0, 0)); out.alpha_composite(p, (out.width - p.width, g.height - int(p.height * 0.4)))
            g = out
        self.im = L.np_rgba(_xoay(g, goc))

    def ve(self, fr, t, x, y, dai=99.0, neo="cc", a=1.0):
        """Dán bốp: phóng 0.55→1 có nảy, trong 0.35 s; mờ ra 0.2 s khi hết `dai`."""
        if t < 0 or t > dai + 0.2: return fr
        s = 0.55 + 0.45 * back(_u(t, 0, 0.35)); al = a * _u(t, 0, 0.08) * (1 - _u(t, dai, 0.2))
        return L.dan(fr, self.im, x, y, a=al, s=s, neo=neo)


class ConDauVien:
    """Con dấu đỏ VIỀN (chữ đỏ trong khung đỏ, nền trong), đóng xuống nghiêng — 'ĐẦU TIÊN'."""

    def __init__(self, chu, co=64, goc=-8, mau=DO):
        c = L.chu_anh(chu, F_DEN, co, mau); p = int(co * 0.35)
        im = Image.new("RGBA", (c.width + p * 2, c.height + p * 2)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((3, 3, im.width - 4, im.height - 4), 12, outline=mau + (255,), width=6)
        im.alpha_composite(c, (p, p))
        a = np.asarray(im).astype(np.float32)  # mực loang lổ
        n = cv2.GaussianBlur(np.random.default_rng(len(chu)).random(a.shape[:2]).astype(np.float32), (0, 0), 1.5)
        a[..., 3] *= np.clip(0.55 + n * 0.9, 0, 1)
        self.im = L.np_rgba(_xoay(Image.fromarray(a.astype(np.uint8)), goc))

    def ve(self, fr, t, x, y, neo="cc"):
        if t < 0: return fr
        s = 1.6 - 0.6 * ease(_u(t, 0, 0.18)); return L.dan(fr, self.im, x, y, a=_u(t, 0, 0.06), s=s, neo=neo)


# ======================================================================= THANH CHƯƠNG + NGUỒN
class ThanhChuong:
    """Thanh trên cùng: '• SERIES · i/n' + tên chương + vạch tiến độ + chip kênh."""

    def __init__(self, series, chuong, i, n, kenh=None):
        self.k = L.np_rgba(L.chu_anh(f"•  {series.upper()} · {i}/{n}", F_DEN, 22, VANG))
        self.c = L.np_rgba(L.chu_anh(chuong, F_DEN, 46, TRANG))
        im = Image.new("RGBA", (n * 46, 8)); d = ImageDraw.Draw(im)
        for j in range(n):
            m = DO if j == i - 1 else VANG if j < i - 1 else (110, 118, 112)
            d.rounded_rectangle((j * 46, 0, j * 46 + 36, 7), 3, fill=m + (255,))
        self.v = L.np_rgba(im)
        self.kenh = None
        if kenh:
            c = L.chu_anh(kenh.upper(), F_DEN, 22, VANG); b = L.hop_bo(c.width + 30, c.height + 16, 14, (10, 28, 20, 230))
            b.alpha_composite(c, (15, 8)); self.kenh = L.np_rgba(b)

    def ve(self, fr, t, x=56, y=Y_THANH):
        a = _u(t, 0, 0.3)
        fr = L.dan(fr, self.k, x, y, a=a); fr = L.dan(fr, self.c, x, y + 34, a=a)
        fr = L.dan(fr, self.v, x, y + 100, a=a)
        if self.kenh is not None: fr = L.dan(fr, self.kenh, W - 56, y - 6, a=a, neo="tr")
        return fr


class Nguon:
    """Chip nguồn xanh rêu nhỏ ở đáy (né vùng nút TikTok)."""

    def __init__(self, txt, y=1560):
        c = L.chu_anh(txt, F_DAM, 22, TRANG); b = L.hop_bo(c.width + 28, c.height + 14, 8, REU + (235,))
        b.alpha_composite(c, (14, 7)); self.im = L.np_rgba(b); self.y = y

    def ve(self, fr, t):
        return L.dan(fr, self.im, W / 2, self.y, a=_u(t, 0, 0.3), neo="cc")


def nhan_minh_hoa():
    c = L.chu_anh("MINH HOẠ", F_DEN, 20, TRANG); b = L.hop_bo(c.width + 20, c.height + 12, 6, REU + (255,))
    b.alpha_composite(c, (10, 6)); return L.np_rgba(b)


# ======================================================================= ĐỒ VẬT CẮT DÁN
class GapThu:
    """Kẹp gắp thú thả từ trên xuống (dây + hộp ray vàng-đen + 2 càng). Gắp vật `vat` (RGBA) rồi thả/đưa lên.
    lich: [(t, 'xuong'|'kep'|'mo'|'len')] — mặc định: xuống 0–0.6 s, kẹp 0.6, mở 1.6 rồi lên."""

    def __init__(self, rong=230):
        self.r = rong
        hop = Image.new("RGBA", (rong, 70)); d = ImageDraw.Draw(hop)
        d.rounded_rectangle((0, 0, rong - 1, 69), 10, fill=REU + (255,))
        for k in range(0, rong, 26): d.polygon([(k + 6, 40), (k + 20, 40), (k + 12, 58), (k - 2, 58)], fill=VANG + (255,))
        d.rectangle((14, 16, rong - 14, 30), fill=(40, 90, 64, 255)); d.ellipse((18, 18, 28, 28), fill=DO + (255,))
        self.hop = L.np_rgba(L.bong(hop, 6, 0.35, 3))

    def _cang(self, mo):
        r = self.r; im = Image.new("RGBA", (r, 170)); d = ImageDraw.Draw(im); cx = r // 2
        d.rectangle((cx - 12, 0, cx + 12, 40), fill=(150, 154, 160, 255)); d.ellipse((cx - 22, 30, cx + 22, 74), fill=(120, 124, 130, 255))
        for s in (-1, 1):
            g = 0.25 + 0.55 * mo
            x1 = cx + s * (20 + 40 * g); x2 = cx + s * (36 + 52 * g); x3 = cx + s * (12 + 30 * g)
            d.line([(cx + s * 10, 52), (x1, 100), (x2, 140), (x3, 166)], fill=(60, 64, 70, 255), width=16, joint="curve")
            d.line([(cx + s * 10, 52), (x1, 100), (x2, 140), (x3, 166)], fill=(170, 174, 180, 255), width=8, joint="curve")
        return L.np_rgba(im)

    def ve(self, fr, t, x, y_vat, vat=None, t_len=None):
        """x, y_vat: tâm vật được gắp. Kẹp xuống trong 0.6 s, giữ, tới t_len thì kéo lên mang vật theo."""
        if t < 0: return fr
        len_ = 0 if t_len is None else ease(_u(t, t_len, 0.7))
        y_ke = (y_vat - 150) - (1 - ease(_u(t, 0, 0.6))) * 700 - len_ * 900
        mo = 1 - ease(_u(t, 0.55, 0.25))
        # dây
        y_top = 0; y_bot = int(y_ke - 60)
        if y_bot > y_top: fr[y_top:y_bot, int(x) - 3:int(x) + 3] = np.array([40, 44, 48], np.float32)
        if vat is not None: fr = L.dan(fr, vat, x, y_vat - len_ * 900 if t > 0.55 else y_vat, neo="cc")
        fr = L.dan(fr, self._cang(mo), x, y_ke - 70, neo="tc")
        return L.dan(fr, self.hop, x, y_ke - 130, neo="tc")


class LichBoc:
    """Tờ lịch bóc 'NĂM / 2015' (đầu đỏ có khoen, thân giấy trắng). Đổi năm = lật tờ."""

    def __init__(self, co=150):
        self.co = co; self._c = {}

    def _to(self, nam):
        if nam in self._c: return self._c[nam]
        co = self.co; so = L.chu_anh(str(nam), F_DEN, co, REU)
        w = so.width + 90; h = so.height + int(co * 0.95)
        g = giay_xe(w, h, GIAY, seed=nam, bien=3); d = ImageDraw.Draw(g)
        d.rectangle((12, 12, g.width - 12, 12 + int(co * 0.5)), fill=DO + (255,))
        n = L.chu_anh("NĂM", F_DEN, co * 0.2, TRANG); g.alpha_composite(n, ((g.width - n.width) // 2, 12 + int(co * 0.13)))
        for k in (0.25, 0.75): d.ellipse((int(g.width * k) - 9, 2, int(g.width * k) + 9, 24), fill=(60, 60, 60, 255))
        g.alpha_composite(so, ((g.width - so.width) // 2, 12 + int(co * 0.62)))
        self._c[nam] = L.np_rgba(g); return self._c[nam]

    def ve(self, fr, t, x, y, nam, nam_truoc=None, t_lat=0.0, goc_s=1.0):
        if t < 0: return fr
        s = (0.6 + 0.4 * back(_u(t, 0, 0.35))) * goc_s
        if nam_truoc is None or t >= t_lat + 0.35:
            return L.dan(fr, self._to(nam), x, y, a=_u(t, 0, 0.08), s=s, neo="cc")
        fr = L.dan(fr, self._to(nam), x, y, s=s, neo="cc")
        if t < t_lat: return L.dan(fr, self._to(nam_truoc), x, y, s=s, neo="cc")
        u = _u(t, t_lat, 0.35); im = self._to(nam_truoc)  # tờ cũ bị bóc: co dọc + bay lên
        h = max(2, int(im.shape[0] * (1 - u)))
        return L.dan(fr, cv2.resize(im, (im.shape[1], h)), x, y - im.shape[0] * s / 2 - u * 120, a=1 - u, s=s, neo="tc")


class DongHoLat:
    """Bảng lật số 'NGÀY · THÁNG · NĂM' — từng ô lật tới giá trị cuối (ô đen chữ trắng, chấm đỏ)."""

    def __init__(self, ngay, thang, nam, co=96):
        self.gt = [f"{ngay:02d}", f"{thang:02d}", f"{nam}"]; self.co = co

    def _o(self, txt):
        co = self.co; c = L.chu_anh(txt, F_DEN, co, TRANG)
        im = Image.new("RGBA", (c.width + 30, int(co * 1.25))); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 10, fill=(26, 28, 30, 255))
        im.alpha_composite(c, (15, (im.height - c.height) // 2)); d.line([(0, im.height // 2), (im.width, im.height // 2)], fill=(70, 70, 70, 255), width=3)
        return im

    def ve(self, fr, t, x, y, nhip=0.45):
        if t < 0: return fr
        o = []
        for k, g in enumerate(self.gt):
            u = _u(t, 0.15 + k * nhip, 0.4)
            goc = 2000 if len(g) == 4 else 1  # số chạy lên tới giá trị thật (năm chạy từ 2000)
            v = g if u >= 1 else (str(int(goc + (int(g) - goc) * u)).zfill(len(g)) if u > 0 else "–" * len(g))
            o.append(self._o(v))
        w = sum(i.width for i in o) + 2 * 26 + 60; h = o[0].height + 60
        g = giay_xe(w, h, GIAY, seed=9, bien=3); d = ImageDraw.Draw(g)
        tt = L.chu_anh("NGÀY  ·  THÁNG  ·  NĂM", F_DEN, 18, REU); g.alpha_composite(tt, ((g.width - tt.width) // 2, 14))
        xx = 40
        for k, i in enumerate(o):
            g.alpha_composite(i, (xx, 46)); xx += i.width
            if k < 2: d.ellipse((xx + 7, 46 + i.height // 2 - 6, xx + 19, 46 + i.height // 2 + 6), fill=DO + (255,)); xx += 26
        return L.dan(fr, L.np_rgba(_xoay(g, -2)), x, y, a=_u(t, 0, 0.1), s=0.7 + 0.3 * back(_u(t, 0, 0.35)), neo="cc")


class TrucThoiGian:
    """Trục thời gian giấy: vạch xanh rêu + mốc năm, máy bay giấy bay từ mốc này sang mốc khác (vệt chấm phía sau)."""

    def __init__(self, cac_nam, x0=90, x1=990, y=1180):
        self.n = cac_nam; self.x0, self.x1, self.y = x0, x1, y
        self.nh = {n: L.np_rgba(L.chu_anh(str(n), F_DEN, 58, REU)) for n in cac_nam}
        mb = Image.new("RGBA", (150, 90)); d = ImageDraw.Draw(mb)
        d.polygon([(0, 20), (150, 45), (40, 88)], fill=(250, 250, 248, 255), outline=REU + (255,))
        d.polygon([(0, 20), (150, 45), (55, 52)], fill=(222, 222, 218, 255), outline=REU + (255,)); d.line([(55, 52), (40, 88)], fill=REU + (255,), width=3)
        self.mb = L.np_rgba(L.bong(mb, 5, 0.35, 4))

    def x_cua(self, nam):
        k = self.n.index(nam); return self.x0 + 60 + (self.x1 - self.x0 - 180) * k / max(1, len(self.n) - 1)

    def ve(self, fr, t, tu, den, t_bay=0.5, d_bay=1.2, noi_bat=None):
        if t < 0: return fr
        a = _u(t, 0, 0.3); y = self.y; ve = int((self.x1 - self.x0) * ease(_u(t, 0, 0.5)))
        fr[y - 3:y + 3, self.x0:self.x0 + ve] = fr[y - 3:y + 3, self.x0:self.x0 + ve] * (1 - a) + np.array(REU, np.float32) * a
        for n in self.n:
            xn = int(self.x_cua(n)); fr[y - 16:y + 16, xn - 3:xn + 3] = np.array(REU, np.float32)
            nh = self.nh[n]
            if n == noi_bat: fr = L.dan(fr, L.np_rgba(L.chu_anh(str(n), F_DEN, 70, DO, vien=5, mau_vien=GIAY)), xn, y - 26, a=a, neo="bc")
            else: fr = L.dan(fr, nh, xn, y - 26, a=a, neo="bc")
        u = ease(_u(t, t_bay, d_bay)); xa, xb = self.x_cua(tu), self.x_cua(den)
        xm = xa + (xb - xa) * u; ym = y + 70 - math.sin(u * math.pi) * 60
        for k in range(14):  # vệt chấm
            uu = u - k * 0.035
            if uu <= 0: break
            xk = xa + (xb - xa) * uu; yk = y + 70 - math.sin(uu * math.pi) * 60
            cv2.circle(fr, (int(xk - 40), int(yk + 12)), 4, tuple(float(c) for c in (120, 124, 120)), -1, cv2.LINE_AA)
        return L.dan(fr, self.mb, xm, ym, a=a, neo="cc")


def nguoi_que(cao=300, mau=REU):
    """Người que xanh rêu (đầu tròn + thân hình thang) — pictogram minh hoạ người dân/khách."""
    w = int(cao * 0.42); im = Image.new("RGBA", (w, cao)); d = ImageDraw.Draw(im); r = int(cao * 0.13)
    d.ellipse((w // 2 - r, 0, w // 2 + r, 2 * r), fill=mau + (255,))
    d.polygon([(w * 0.18, cao * 0.3), (w * 0.82, cao * 0.3), (w * 0.95, cao * 0.62), (w * 0.8, cao * 0.62), (w * 0.72, cao * 0.45),
               (w * 0.7, cao), (w * 0.53, cao), (w * 0.5, cao * 0.7), (w * 0.47, cao), (w * 0.3, cao), (w * 0.28, cao * 0.45),
               (w * 0.2, cao * 0.62), (w * 0.05, cao * 0.62)], fill=mau + (255,))
    return L.np_rgba(im)


def bong_noi(rong=150):
    """Bong bóng chat '…' trắng viền xanh rêu, chấm đỏ — mời bình luận."""
    h = int(rong * 0.55); im = Image.new("RGBA", (rong + 10, h + 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, rong, h), h // 2, fill=TRANG + (255,), outline=REU + (255,), width=6)
    d.polygon([(rong * 0.22, h - 4), (rong * 0.14, h + 24), (rong * 0.38, h - 4)], fill=TRANG + (255,), outline=REU + (255,))
    d.rectangle((rong * 0.2, h - 9, rong * 0.4, h - 3), fill=TRANG + (255,))
    for k in range(3): cx = rong * (0.3 + 0.2 * k); d.ellipse((cx - 9, h / 2 - 7, cx + 9, h / 2 + 11), fill=DO + (255,))
    return L.np_rgba(L.bong(im, 6, 0.3, 3))


def vung_sang(fr, t, x, y_dinh, y_day, rong=520, a=0.45):
    """Chùm đèn sân khấu vàng nhạt chiếu xuống (dùng khi 'nhân vật' phát biểu)."""
    k = a * _u(t, 0, 0.4)
    if k <= 0: return fr
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array([[x - 60, y_dinh], [x + 60, y_dinh], [x + rong / 2, y_day], [x - rong / 2, y_day]], np.int32)], 255)
    cv2.ellipse(m, (int(x), int(y_day)), (int(rong / 2), 60), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 14).astype(np.float32)[..., None] / 255 * k
    return fr * (1 - m) + np.array(VANG, np.float32) * m


def the_anh_giay(anh_rgb, rong, chu=None, goc=3, seed=4):
    """Ảnh thật dán trên tấm giấy trắng mép xé, chú thích chữ xanh rêu đậm bên dưới (kiểu thẻ EMART)."""
    a = Image.fromarray(np.asarray(anh_rgb, np.uint8)).convert("RGB"); h = int(a.height * rong / a.width)
    a = a.resize((rong, h), Image.LANCZOS)
    c = L.chu_anh(chu, F_DEN, 46, REU) if chu else None
    g = giay_xe(rong + 40, h + 40 + (c.height + 24 if c else 0), GIAY, seed, bien=4)
    g.paste(a, (30, 30));
    if c: g.alpha_composite(c, ((g.width - c.width) // 2, h + 50))
    return L.np_rgba(_xoay(g, goc))


# ======================================================================= BẢN ĐỒ GIẤY
class BanDoGiay:
    """Bản đồ phẳng màu kem cắt dán. vung = {ten: [(x,y) px...]} đa giác đã chiếu sẵn ra pixel khung 1080x1920.
    noi_bat = tên vùng tô vàng; duong = [[(x,y)...]] đường chính vẽ đỏ mảnh."""

    def __init__(self, vung, nhan=None, duong=(), noi_bat=None, khung=(30, 400, 1050, 1640)):
        x0, y0, x1, y1 = khung
        nen_ = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(nen_)
        tam = giay_xe(x1 - x0, y1 - y0, (226, 222, 206), seed=21, bien=7)
        nen_.alpha_composite(tam, (x0 - 10 - 9, y0 - 10 - 9))
        for ten, pts in vung.items():
            m = VANG if ten == noi_bat else KEM
            d.polygon([tuple(p) for p in pts], fill=m + (255,))
        self.nen = L.np_rgba(nen_)
        vien = np.zeros((H, W), np.uint8)
        for pts in vung.values():
            p = np.array(pts, np.float32)
            for a, b in zip(p, np.roll(p, -1, 0)):
                n = int(np.hypot(*(b - a)) / 14) + 1
                for k in range(0, n, 2):  # nét đứt
                    pa = a + (b - a) * k / n; pb = a + (b - a) * min(n, k + 1) / n
                    cv2.line(vien, tuple(int(v) for v in pa), tuple(int(v) for v in pb), 255, 4, cv2.LINE_AA)
        self.vien = vien.astype(np.float32)[..., None] / 255
        dd = np.zeros((H, W), np.uint8)
        for pl in duong: cv2.polylines(dd, [np.array(pl, np.int32)], False, 255, 5, cv2.LINE_AA)
        self.duong = dd.astype(np.float32)[..., None] / 255
        self.nhan = [(L.np_rgba(L.chu_anh(s.upper(), F_DEN, 30, (120, 118, 106))), x, y) for s, x, y in (nhan or [])]

    def ve(self, fr, t, a=1.0):
        if t < 0: return fr
        k = a * _u(t, 0, 0.35)
        fr = L.dan(fr, self.nen, 0, 0, a=k)
        fr = fr * (1 - self.vien * 0.85 * k) + np.array(REU, np.float32) * self.vien * 0.85 * k
        kd = self.duong * ease(_u(t, 0.2, 0.6)) * k
        fr = fr * (1 - kd) + np.array((190, 40, 40), np.float32) * kd
        for im, x, y in self.nhan: fr = L.dan(fr, im, x, y, a=k, neo="cc")
        return fr


def ghim_do(cao=96):
    w = int(cao * 0.72); im = Image.new("RGBA", (w + 10, cao + 10)); d = ImageDraw.Draw(im)
    d.ellipse((5, 5, w + 5, w + 5), fill=DO + (255,)); d.polygon([(10, w * 0.7), (w, w * 0.7), (w / 2 + 5, cao + 5)], fill=DO + (255,))
    d.ellipse((w / 2 - w * 0.17 + 5, w / 2 - w * 0.17 + 5, w / 2 + w * 0.17 + 5, w / 2 + w * 0.17 + 5), fill=TRANG + (255,))
    return L.np_rgba(L.bong(im, 5, 0.35, 4))
