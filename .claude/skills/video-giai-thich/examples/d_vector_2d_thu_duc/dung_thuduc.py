"""Một buổi chiều ở Thủ Đức có gì? — video dọc 9:16, 1080x1920, 30 fps (kịch bản Google Doc anh gửi 10/12/2026).

Kiểu: đồ hoạ vector 2D trên nền giấy kem, một nét mực xuyên suốt: đường ray ở ga -> 2 que xiên cá viên -> vòm cửa chợ.
Ảnh thật chỉ dùng làm thẻ ảnh pop up minh hoạ (anh cho phép), nguồn Wikimedia Commons, ghi tác giả + giấy phép ngay trên thẻ:
  ga_bien2  Thu Duc Station - Traditional station sign.jpg      XxxNMTxxx            CC0
  ga_4      11-01-2025 Thu Duc Station 4.jpg                     Xuanphuocle          CC0
  cavien3   Bicycle food cart selling "Cá viên chiên mắm", Huế   Chainwit.            CC BY 4.0   (ảnh minh hoạ, chụp ở Huế)
  ute       HCM-UTE 2026.jpg                                     Darklight786         CC BY-SA 4.0
  cho_thu_duc  Chợ Thủ Đức.jpg (2014)                            Bùi Thụy Đào Nguyên  CC BY-SA 3.0
  rau_cho   Vegetable vendor on Hội An Central market            Erwin Verbruggen     CC BY-SA 2.0 (ảnh minh hoạ)
Giọng: Edge TTS vi-VN-HoaiMyNeural (+6%). Nhạc: Mixkit "Sounds Good" (Mixkit License). Hiệu ứng âm: tự tổng hợp (am_thanh.py).
"""
import json, math, re, sys
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")   # examples/<du_an>/ -> video-giai-thich/scripts
sys.path.insert(0, SKILL)
import numpy as np, cv2

D = Path(__file__).parent
W, H = 1080, 1920
GIAY = (244, 236, 220); GIAY2 = (226, 214, 192); MUC = (38, 44, 60); CAM = (232, 116, 59); XANH = (42, 157, 143)
VANG = (242, 186, 64); DO = (205, 70, 80); LAM = (58, 112, 190); GO = (196, 150, 98); CA = (214, 140, 58); TRANG = (255, 252, 246)
_S = None


# ---------------------------------------------------------------- tiện ích
def cl(u): return min(max(u, 0.0), 1.0)
def ez(u): u = cl(u); return u * u * (3 - 2 * u)
def eo(u): u = cl(u); return 1 - (1 - u) ** 3
def bk(u, k=1.7): u = cl(u); return 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u
def mix(c1, c2, u): return tuple(int(lerp(a, b, u)) for a, b in zip(c1, c2))


class Cam:
    """Camera 2D: điểm thế giới (fx, fy) nằm giữa khung, phóng z."""
    def __init__(self, fx=540, fy=960, z=1.0): self.fx, self.fy, self.z = fx, fy, z
    def p(self, x, y): return ((x - self.fx) * self.z + W / 2, (y - self.fy) * self.z + H / 2)
    def ps(self, pts): return np.array([self.p(x, y) for x, y in pts], np.float32)
    @staticmethod
    def tron(a, b, u): return Cam(lerp(a.fx, b.fx, u), lerp(a.fy, b.fy, u), math.exp(lerp(math.log(a.z), math.log(b.z), u)))


def _i(pts): return np.round(np.asarray(pts, np.float32) * 16).astype(np.int32)


class Ve:
    """Bút vẽ lên khung uint8 RGB qua camera. Mọi hình có bóng giấy (lệch 7,9) cho cảm giác cắt giấy."""
    def __init__(self, img, cam, a=1.0): self.img, self.cam, self.a = img, cam, a

    def _blend(self, fn):
        if self.a >= 0.999: fn(self.img); return
        if self.a <= 0.01: return
        tmp = self.img.copy(); fn(tmp); cv2.addWeighted(tmp, self.a, self.img, 1 - self.a, 0, dst=self.img)

    def net(self, pts, mau=MUC, day=7, kin=False, bong=True):
        P = self.cam.ps(pts); d = max(1, int(round(day * self.cam.z)))
        def f(im):
            if bong: cv2.polylines(im, [_i(P + (5, 7))], kin, GIAY2, d, cv2.LINE_AA, shift=4)
            cv2.polylines(im, [_i(P)], kin, mau, d, cv2.LINE_AA, shift=4)
        self._blend(f)

    def da_giac(self, pts, mau, vien=MUC, day=5, bong=True):
        P = self.cam.ps(pts); d = max(1, int(round(day * self.cam.z)))
        def f(im):
            if bong: cv2.fillPoly(im, [_i(P + (7 * self.cam.z ** .5, 9 * self.cam.z ** .5))], GIAY2, cv2.LINE_AA, shift=4)
            cv2.fillPoly(im, [_i(P)], mau, cv2.LINE_AA, shift=4)
            if vien is not None: cv2.polylines(im, [_i(P)], True, vien, d, cv2.LINE_AA, shift=4)
        self._blend(f)

    def tron(self, x, y, r, mau, vien=MUC, day=5, bong=True):
        self.da_giac(vong(x, y, r), mau, vien, day, bong)

    def hcn(self, x0, y0, x1, y1, r, mau, vien=MUC, day=5, bong=True):
        self.da_giac(hcn_bo(x0, y0, x1, y1, r), mau, vien, day, bong)


def vong(x, y, r, n=48, a0=0, a1=2 * math.pi):
    return [(x + r * math.cos(a0 + (a1 - a0) * k / n), y + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def hcn_bo(x0, y0, x1, y1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2); p = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        p += [(cx + r * math.cos(math.radians(a + k * 10)), cy + r * math.sin(math.radians(a + k * 10))) for k in range(10)]
    return p


def ve_dan(pts, u):
    """Cắt polyline còn u phần độ dài (vẽ dần)."""
    pts = np.asarray(pts, np.float32)
    if u >= 1: return pts
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; L = seg[-1] * cl(u)
    k = int(np.searchsorted(seg, L)); k = max(1, min(k, len(pts) - 1))
    t = (L - seg[k - 1]) / max(1e-6, seg[k] - seg[k - 1])
    return np.vstack([pts[:k], pts[k - 1] + (pts[k] - pts[k - 1]) * t])


def lay_mau(pts, n=60):
    pts = np.asarray(pts, np.float32); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    s = np.linspace(0, seg[-1], n)
    return np.stack([np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])], 1)


def bezier(p0, p1, p2, n=50):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.array, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2


# ---------------------------------------------------------------- biểu tượng (toạ độ thế giới, s = tỉ lệ)
def toa_tau(v, x, y, s=1.0, n=1):
    """Toa metro nhìn ngang (trắng, sọc xanh lam), tâm đáy (x,y) là đầu tàu bên trái."""
    for k in range(n):
        x0 = x + k * 330 * s
        v.hcn(x0, y - 120 * s, x0 + 320 * s, y, 26 * s, TRANG)
        v.hcn(x0 + 4 * s, y - 52 * s, x0 + 316 * s, y - 34 * s, 4 * s, LAM, vien=None, bong=False)
        for j in range(4):
            v.hcn(x0 + (22 + j * 74) * s, y - 100 * s, x0 + (78 + j * 74) * s, y - 64 * s, 8 * s, (150, 200, 235), day=3, bong=False)
        for wx in (60, 260):
            v.tron(x0 + wx * s, y + 4 * s, 16 * s, MUC, vien=None, bong=False)


def xien(v, x0, y0, x1, y1, n=4, r=40, mau=CA, u=1.0):
    """Que xiên từ (x0,y0) (đáy) tới (x1,y1) (đỉnh) + n viên cá; u = số viên đã trượt vào (0..n)."""
    v.net([(x0, y0), (x1, y1)], GO, 11)
    for k in range(n):
        uk = cl(u - k)
        if uk <= 0: continue
        t_dich = 0.25 + 0.62 * (n - 1 - k) / max(1, n - 1)        # viên đầu trượt xuống thấp nhất
        t = lerp(1.08, t_dich, eo(uk))
        cx, cy = lerp(x0, x1, t), lerp(y0, y1, t)
        v.tron(cx, cy, r, mau, day=5)
        v.tron(cx - r * .32, cy - r * .32, r * .22, (246, 196, 120), vien=None, bong=False)
        for a in (0.4, 2.2, 4.0):
            v.tron(cx + r * .55 * math.cos(a), cy + r * .5 * math.sin(a), r * .08, (150, 86, 30), vien=None, bong=False)


def gio(v, x, y, s=1.0, rau=True):
    """Giỏ đi chợ, tâm đáy (x,y)."""
    v.net(vong(x, y - 120 * s, 78 * s, 30, math.pi, 2 * math.pi), MUC, 9 * s)
    if rau:
        for dx, c in ((-50, (96, 168, 76)), (-10, (70, 140, 60)), (35, (120, 186, 90)), (65, (214, 80, 60))):
            v.tron(x + dx * s, y - 110 * s, 34 * s, c, day=4)
    v.da_giac([(x - 110 * s, y - 110 * s), (x + 110 * s, y - 110 * s), (x + 82 * s, y), (x - 82 * s, y)], VANG)
    for k in range(1, 4):
        yy = y - 110 * s + k * 27 * s
        v.net([(x - (110 - k * 7) * s, yy), (x + (110 - k * 7) * s, yy)], (170, 120, 40), 3 * s, bong=False)


def xe_may(v, x, y, s=1.0, mau=DO):
    """Xe máy + người lái, hướng sang phải, tâm đáy (x,y)."""
    for wx in (-48, 48):
        v.tron(x + wx * s, y - 22 * s, 22 * s, MUC, vien=None)
        v.tron(x + wx * s, y - 22 * s, 9 * s, GIAY2, vien=None, bong=False)
    v.da_giac([(x - 60 * s, y - 40 * s), (x + 30 * s, y - 40 * s), (x + 62 * s, y - 70 * s), (x + 40 * s, y - 30 * s), (x - 64 * s, y - 28 * s)], mau, day=4)
    v.da_giac([(x - 22 * s, y - 50 * s), (x + 8 * s, y - 50 * s), (x + 14 * s, y - 104 * s), (x - 14 * s, y - 104 * s)], (70, 80, 110), day=4)
    v.tron(x + 2 * s, y - 122 * s, 20 * s, VANG, day=4)
    v.net([(x + 10 * s, y - 92 * s), (x + 50 * s, y - 72 * s)], MUC, 6 * s, bong=False)


def ly_nuoc(v, x, y, s=1.0, mau=(214, 120, 60)):
    """Ly nước nhìn từ trên xuống."""
    v.tron(x, y, 62 * s, TRANG)
    v.tron(x, y, 50 * s, mau, vien=None, bong=False)
    for a in (0.6, 2.1, 3.9):
        v.hcn(x + 24 * s * math.cos(a) - 9 * s, y + 24 * s * math.sin(a) - 9 * s, x + 24 * s * math.cos(a) + 9 * s, y + 24 * s * math.sin(a) + 9 * s,
              3 * s, (235, 245, 250), day=2, bong=False)
    v.net([(x + 8 * s, y - 6 * s), (x + 70 * s, y - 80 * s)], (230, 80, 90), 9 * s)


def ban_ben(v, x, y, s=1.0, mau=(60, 70, 100)):
    """Đầu một người bạn nhìn từ trên (tóc + vai)."""
    v.da_giac(vong(x, y + 40 * s, 90 * s, 30, math.pi, 2 * math.pi), mau, day=4)
    v.tron(x, y - 20 * s, 52 * s, (52, 40, 36), day=4)


def vom_nhon(cx, day_y, rong, cao_chan, cao_vom, n=70):
    """Vòm nhọn (2 cung tròn gặp nhau ở đỉnh) + 2 chân thẳng. Trả polyline từ chân trái -> đỉnh -> chân phải."""
    r = rong * 0.95; xL, xR = cx - rong / 2, cx + rong / 2; yb = day_y - cao_chan
    # cung trái: tâm ở (xL + r, yb), đi từ góc 180° tới góc mà x = cx
    aL = math.acos((cx - (xL + r)) / r); h_tt = r * math.sin(aL)
    k = cao_vom / max(1e-6, h_tt)
    left = [(xL + r + r * math.cos(math.pi - (math.pi - aL) * i / (n // 2)), yb - k * r * math.sin(math.pi - (math.pi - aL) * i / (n // 2))) for i in range(n // 2 + 1)]
    right = [(2 * cx - x, y) for x, y in reversed(left)]
    return [(xL, day_y)] + left + right[1:] + [(xR, day_y)]


def can(v, x, y, s=1.0, goc=0.0):
    """Cân đồng hồ (mặt số + kim lệch goc rad), tâm đáy (x,y)."""
    v.hcn(x - 110 * s, y - 60 * s, x + 110 * s, y, 18 * s, (214, 70, 70))
    v.hcn(x - 150 * s, y - 330 * s, x + 150 * s, y - 300 * s, 12 * s, (190, 196, 204))
    v.net([(x, y - 300 * s), (x, y - 240 * s)], MUC, 10 * s)
    v.tron(x, y - 160 * s, 100 * s, (214, 70, 70))
    v.tron(x, y - 160 * s, 80 * s, TRANG, day=3, bong=False)
    for k in range(-4, 5):
        a = -math.pi / 2 + k * 0.32
        v.net([(x + 66 * s * math.cos(a), y - 160 * s + 66 * s * math.sin(a)), (x + 76 * s * math.cos(a), y - 160 * s + 76 * s * math.sin(a))], MUC, 3 * s, bong=False)
    a = -math.pi / 2 + goc
    v.net([(x, y - 160 * s), (x + 70 * s * math.cos(a), y - 160 * s + 70 * s * math.sin(a))], DO, 5 * s, bong=False)
    v.tron(x, y - 160 * s, 9 * s, MUC, vien=None, bong=False)


def ban_tay(v, x, y, s=1.0):
    """Bàn tay nắm quai (nhìn nghiêng, từ trên đưa xuống), (x,y) là chỗ nắm."""
    da = (236, 188, 150)
    v.da_giac([(x - 40 * s, y - 240 * s), (x + 40 * s, y - 240 * s), (x + 46 * s, y - 40 * s), (x - 46 * s, y - 40 * s)], (90, 120, 170), day=4)
    v.hcn(x - 58 * s, y - 60 * s, x + 58 * s, y + 30 * s, 36 * s, da, day=4)
    for k in range(4):
        v.net([(x - 40 * s + k * 26 * s, y - 2 * s), (x - 40 * s + k * 26 * s, y + 24 * s)], (190, 140, 110), 3 * s, bong=False)


# ---------------------------------------------------------------- dữ liệu dùng chung (lười, mỗi tiến trình nạp 1 lần)
def S():
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import lop_chu as L
        moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
        T = {c["id"]: c for c in moc["cau"]}
        rng = np.random.default_rng(7)
        n = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H)) * 3.2 + rng.normal(0, 1.6, (H, W)).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        giay = np.clip(np.array(GIAY, np.float32)[None, None] * vig[..., None] + n[..., None], 0, 255).astype(np.uint8)
        _S = dict(L=L, moc=moc, T=T, giay=giay, cache={})
    return _S


def obj(k, fn):
    c = S()["cache"]
    if k not in c: c[k] = fn()
    return c[k]


def t_tu(cid, tu, lan=1):
    """Mốc bắt đầu của chữ `tu` (lần thứ `lan`) trong câu cid."""
    c = S()["T"][cid]; k = 0
    for s, e, w in c["tu"]:
        if re.sub(r"[^\w]", "", w.lower()) == tu.lower():
            k += 1
            if k == lan: return s
    raise KeyError(f"{cid}:{tu}")


def ts(cid): return S()["T"][cid]["s"]
def te(cid): return S()["T"][cid]["e"]


# ---------------------------------------------------------------- lớp chữ (toạ độ màn hình)
def anh_chu(txt, co, mau=MUC, f="den", vien=0, mau_vien=TRANG):
    L = S()["L"]; return L.chu_anh(txt, L.F_DEN if f == "den" else L.F_DAM, co, mau, vien, mau_vien)


def nhan_chip(txt, nen=MUC, mau=TRANG, co=40, pad=(30, 16)):
    from PIL import Image
    L = S()["L"]; c = anh_chu(txt, co, mau, "dam"); im = L.hop_bo(c.width + pad[0] * 2, c.height + pad[1] * 2, (c.height + pad[1] * 2) // 2, nen + (255,))
    im.alpha_composite(c, (pad[0], pad[1])); return L.np_rgba(L.bong(im, 10, 0.35, 6))


def tieu_de_muc(so, ten):
    """Tiêu đề mục: số tròn cam + tên mục, hiện TRƯỚC phụ đề."""
    from PIL import Image, ImageDraw
    L = S()["L"]; c = anh_chu(ten, 58, MUC); r = 46
    im = Image.new("RGBA", (r * 2 + 26 + c.width + 10, max(r * 2, c.height) + 10))
    d = ImageDraw.Draw(im); d.ellipse((0, 5, r * 2, 5 + r * 2), fill=CAM + (255,))
    so_im = anh_chu(so, 44, TRANG); im.alpha_composite(so_im, (r - so_im.width // 2, 5 + r - so_im.height // 2))
    im.alpha_composite(c, (r * 2 + 26, 5 + r - c.height // 2))
    return L.np_rgba(im)


def bong_bong(txt, co=50, nen=TRANG, mau=MUC, duoi="trai", rong_max=760):
    """Bong bóng tin nhắn có đuôi."""
    from PIL import Image, ImageDraw
    L = S()["L"]; fo = L.font(L.F_DAM, co)
    dong = []; cur = ""
    for w in txt.split():
        th = (cur + " " + w).strip()
        if fo.getlength(th) > rong_max and cur: dong.append(cur); cur = w
        else: cur = th
    dong.append(cur)
    lh = int(co * 1.3); w = int(max(fo.getlength(d) for d in dong)) + 70; h = lh * len(dong) + 44
    im = Image.new("RGBA", (w + 10, h + 40)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w, h), 34, fill=nen + (255,), outline=MUC + (255,), width=5)
    tx = 60 if duoi == "trai" else w - 60
    d.polygon([(tx - 24, h - 4), (tx + 24, h - 4), (tx - 30 if duoi == "trai" else tx + 30, h + 34)], fill=nen + (255,))
    d.line([(tx - 24, h - 2), (tx - 30 if duoi == "trai" else tx + 30, h + 34), (tx + 24, h - 2)], fill=MUC + (255,), width=5)
    for k, dd in enumerate(dong):
        d.text((35, 22 + k * lh), dd, font=fo, fill=mau + (255,))
    return L.np_rgba(L.bong(im, 10, 0.3, 6))


def the_anh(ten, chu, nguon, rong=640, cao=None, goc=-3.0):
    """Thẻ ảnh kiểu polaroid: ảnh thật + chú thích + tác giả/giấy phép."""
    from PIL import Image, ImageDraw, ImageOps
    L = S()["L"]
    a = ImageOps.exif_transpose(Image.open(D / "anh" / f"{ten}.jpg")).convert("RGB")
    cao = cao or int(rong * a.height / a.width)
    a = ImageOps.fit(a, (rong, cao), Image.LANCZOS, centering=(0.5, 0.5))
    b = 20; im = Image.new("RGBA", (rong + 2 * b, cao + b + 104), TRANG + (255,))
    im.paste(a, (b, b)); d = ImageDraw.Draw(im)
    d.text((b + 4, cao + b + 14), chu, font=L.font(L.F_DAM, 34), fill=MUC + (255,))
    d.text((b + 4, cao + b + 62), nguon, font=L.font(L.F_DAM, 22), fill=(120, 118, 110, 255))
    im = im.rotate(goc, Image.BICUBIC, expand=True)
    return L.np_rgba(L.bong(im, 14, 0.4, 10))


def pop(fr, im, x, y, t, dai, vao=0.35, ra=0.3, neo="cc"):
    """Hiện phần tử: nảy vào (t>=0) .. giữ .. thu nhỏ biến mất (t>dai)."""
    L = S()["L"]
    if t < 0 or t > dai + ra: return fr
    if t < vao: s, a = 0.6 + 0.4 * bk(t / vao), min(1, t / (vao * 0.6))
    elif t > dai: u = (t - dai) / ra; s, a = 1 - 0.15 * u, 1 - u
    else: s, a = 1.0, 1.0
    return L.dan(fr, im, x, y, a=a, s=s, neo=neo)


class PhuDe:
    """Phụ đề từ lời đọc, tối đa 2 dòng mỗi nhịp; chữ đang đọc tô cam. Nền giấy trắng bo góc."""
    def __init__(self, moc, y=1650, co=48, rong=900):
        L = S()["L"]; self.L = L; self.fo = L.font(L.F_DAM, co); self.co = co; self.y = y; self.rong = rong
        self.nhip = []
        for c in moc["cau"]:
            tu = c["tu"]; cum = []; cur = []
            for i, w in enumerate(tu):
                cur.append(w)
                if self._dong(cur) > 2 or (w[2][-1] in ",:;.?!”" and len(cur) >= 5 and i < len(tu) - 2):
                    if self._dong(cur) > 2: cum.append(cur[:-1]); cur = [w]
                    else: cum.append(cur); cur = []
            if cur:
                if cum and len(cur) <= 2 and self._dong(cum[-1] + cur) <= 2: cum[-1] += cur
                else: cum.append(cur)
            for k, cc in enumerate(cum):
                s = cc[0][0]; e = (cum[k + 1][0][0] if k + 1 < len(cum) else c["e"] + 0.25)
                self.nhip.append((s - 0.05, e, cc))
        self.cache = {}

    def _xep(self, tu):
        dong = [[]]
        for w in tu:
            th = " ".join(x[2] for x in dong[-1] + [w])
            if self.fo.getlength(th) > self.rong and dong[-1]: dong.append([w])
            else: dong[-1].append(w)
        return dong

    def _dong(self, tu): return len(self._xep(tu))

    def _anh(self, k, hl):
        from PIL import Image, ImageDraw
        key = (k, hl)
        if key in self.cache: return self.cache[key]
        dong = self._xep(self.nhip[k][2]); lh = int(self.co * 1.32)
        wmax = int(max(self.fo.getlength(" ".join(x[2] for x in d)) for d in dong))
        im = Image.new("RGBA", (wmax + 64, lh * len(dong) + 34)); dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 26, fill=TRANG + (236,))
        j = 0
        for r, d in enumerate(dong):
            x = 32 + (wmax - self.fo.getlength(" ".join(w[2] for w in d))) / 2
            for w in d:
                dr.text((x, 14 + r * lh), w[2], font=self.fo, fill=(CAM if j == hl else MUC) + (255,))
                x += self.fo.getlength(w[2] + " "); j += 1
        out = self.L.np_rgba(self.L.bong(im, 10, 0.25, 5)); self.cache[key] = out; return out

    def ve(self, fr, t):
        for k, (s, e, tu) in enumerate(self.nhip):
            if s <= t < e:
                hl = max([i for i, w in enumerate(tu) if w[0] <= t] or [0])
                a = min(1, (t - s) / 0.12)
                return self.L.dan(fr, self._anh(k, hl), W / 2, self.y, a=a, neo="cc")
        return fr


# ---------------------------------------------------------------- sơ đồ 3 điểm (mở đầu + kết)
P1, P2, P3, P4 = (250, 1010), (540, 740), (830, 1010), (540, 1300)
DUONG12 = bezier(P1, (330, 760), P2); DUONG23 = bezier(P2, (750, 760), P3); DUONG34 = bezier(P3, (840, 1280), P4)


def so_do(img, cam, t_tau, t_xien, t_gio, u12, u23, u34=0.0, t_p4=-1.0, nhan=True, nhay=-1):
    v = Ve(img, cam)
    if u12 > 0: v.net(ve_dan(DUONG12, u12), MUC, 9)
    if u23 > 0: v.net(ve_dan(DUONG23, u23), MUC, 9)
    if u34 > 0:
        P = ve_dan(DUONG34, u34)
        for k in range(0, len(P) - 1, 2): v.net(P[k:k + 2], MUC, 6)          # nét đứt tới điểm thứ tư
    for (x, y), tt, ve in ((P1, t_tau, "tau"), (P2, t_xien, "xien"), (P3, t_gio, "gio")):
        if tt < 0: continue
        s = bk(tt / 0.45) * (1 + (0.08 * math.sin((tt - 0.45) * 7) * math.exp(-(tt - 0.45) * 2) if tt > 0.45 else 0))
        v.tron(x, y, 128 * s, TRANG, day=6)
        cs = Cam(cam.fx - (x - cam.fx) * 0, cam.fy, cam.z)
        if ve == "tau": toa_tau(v, x - 105 * s, y + 46 * s, 0.66 * s)
        elif ve == "xien": xien(v, x - 30 * s, y + 80 * s, x + 30 * s, y - 92 * s, 3, 30 * s, u=3)
        else: gio(v, x, y + 70 * s, 0.62 * s)
    if t_p4 >= 0:
        s = bk(t_p4 / 0.45) * (1 + 0.06 * math.sin(t_p4 * 5))
        P = vong(P4[0], P4[1], 128 * s, 60)
        for k in range(0, 60, 4): v.net(P[k:k + 3], CAM, 7, bong=False)
    return img


def nhan_so_do(fr, cam, t_tau, t_xien, t_gio):
    for (x, y), tt, ten in ((P1, t_tau, "Ga Thủ Đức"), (P2, t_xien, "Cá viên chiên"), (P3, t_gio, "Chợ Thủ Đức")):
        if tt < 0.15: continue
        im = obj(("nsd", ten), lambda ten=ten: nhan_chip(ten, MUC, TRANG, 34, (24, 12)))
        X, Y = cam.p(x, y + 175)
        fr = S()["L"].dan(fr, im, X, Y, a=min(1, (tt - 0.15) / 0.25), s=cam.z ** 0.6, neo="cc")
    return fr


# ---------------------------------------------------------------- các cảnh
def canh_mo(t):
    """0 → g1: ba biểu tượng + nét mực, tiêu đề, phóng vào toa tàu."""
    img = S()["giay"].copy()
    a_tau, a_xien, a_gio = t_tu("h1", "ga") - 0.1, t_tu("h2", "cá") - 0.1, t_tu("h3", "nhớ") - 0.1
    t_zoom = te("h3") + 0.55; t_het = ts("g1") - 0.35
    cam = Cam(540, 960, 1.0)
    if t > t_zoom: cam = Cam.tron(cam, Cam(P1[0], P1[1] - 20, 7.0), ez((t - t_zoom) / (t_het - t_zoom)) ** 1.6)
    so_do(img, cam, t - a_tau, t - a_xien, t - a_gio, ez((t - a_xien + 0.3) / 0.8), ez((t - a_gio + 0.2) / 0.8))
    fr = img.astype(np.float32)
    fr = nhan_so_do(fr, cam, t - a_tau, t - a_xien, t - a_gio)
    o = []
    if t < te("h3") + 0.1:
        o.append(("hen", lambda: tieu_de_muc("?", "Hẹn ở đâu?"), W / 2, 330, t + 0.2, te("h3") - 0.1))
    else:
        tt = t - te("h3") - 0.1
        o.append(("td", lambda: tieu_de_chinh(), W / 2, 360, tt, 99))
    for k, f, x, y, tl, dai in o:
        im = obj(k, f)
        fr = pop(fr, im, x, y, tl, dai, neo="cc") if cam.z < 1.5 else S()["L"].dan(fr, im, x, y, a=max(0, 1 - (cam.z - 1.5) / 1.5), neo="cc")
    return fr


def tieu_de_chinh():
    from PIL import Image
    L = S()["L"]; a = anh_chu("Một chiều ở", 60, MUC); b = anh_chu("quận Thủ Đức cũ", 92, CAM, vien=0)
    im = Image.new("RGBA", (max(a.width, b.width) + 20, a.height + b.height + 24))
    im.alpha_composite(a, ((im.width - a.width) // 2, 0)); im.alpha_composite(b, ((im.width - b.width) // 2, a.height + 18))
    return L.np_rgba(L.bong(im, 8, 0.25, 5))


# Cảnh ga: toạ độ thế giới
Y_RAY = 760; Y_DUONG = 1390


def canh_ga(t, chi_ray=0.0):
    """g1 → g5: khung 2 tầng — tàu trên cầu cạn, xe máy bên dưới. chi_ray: 0..1 làm mờ mọi thứ trừ đường ray (chuyển cảnh)."""
    img = S()["giay"].copy()
    t0 = ts("g1") - 0.35
    cam = Cam.tron(Cam(540, 900, 1.35), Cam(540, 960, 1.0), eo((t - t0) / 1.2))
    a = 1 - chi_ray
    v = Ve(img, cam, a)
    # mặt đường + vạch kẻ
    v.hcn(-400, Y_DUONG - 70, 1480, Y_DUONG + 70, 0, (120, 124, 134), vien=None, bong=False)
    for k in range(-3, 12):
        x = k * 160 - (t * 120) % 160
        v.hcn(x, Y_DUONG - 4, x + 80, Y_DUONG + 4, 3, (236, 230, 214), vien=None, bong=False)
    # trụ cầu cạn
    for x in (170, 540, 910):
        v.hcn(x - 34, Y_RAY + 40, x + 34, Y_DUONG - 70, 6, (200, 192, 178))
    v.hcn(-400, Y_RAY + 10, 1480, Y_RAY + 60, 6, (210, 202, 188))
    # mái ga
    u_ga = eo((t - t_tu("g1", "ga") + 0.2) / 0.7)
    if u_ga > 0:
        mai = [(540 + 330 * math.cos(math.pi + math.pi * k / 40) * 1.0, Y_RAY - 150 - 90 * math.sin(math.pi * k / 40)) for k in range(41)]
        v.net(ve_dan(mai, u_ga), MUC, 10)
        for x in (250, 830):
            if u_ga > 0.6: v.net([(x, Y_RAY - 150), (x, Y_RAY + 10)], MUC, 8)
    # xe máy tầng dưới
    t_xe = t_tu("g3", "xe") - 0.25
    if t > t_xe:
        mau = [DO, LAM, XANH, VANG, (150, 90, 170), CAM]
        for k in range(9):
            x = -160 + (t - t_xe) * 300 - k * 210
            if -150 < x < 1250: xe_may(v, x, Y_DUONG + 30 - (k % 2) * 40, 0.85, mau[k % 6])
    # tàu tầng trên (vào ga, chậm dần)
    t_tau = t_tu("g4", "đoàn") - 0.3
    if t > t_tau:
        u = eo((t - t_tau) / 2.0)
        toa_tau(v, lerp(1150, 70, u), Y_RAY, 1.0, 3)
    # đường ray (nét xuyên suốt) — vẽ sau cùng để nổi
    Vr = Ve(img, cam, 1.0)
    for dy in (-2, 10):
        Vr.net([(-400, Y_RAY + dy), (1480, Y_RAY + dy)], MUC, 6, bong=dy > 0)
    fr = img.astype(np.float32); L = S()["L"]
    if a > 0.02:
        fr = pop(fr, obj("tm1", lambda: tieu_de_muc("1", "Ga Thủ Đức")), W / 2, 250, t - t0, 99)
        X, Y = cam.p(540, Y_RAY - 290)
        fr = pop(fr, obj("chip_ga", lambda: nhan_chip("GA THỦ ĐỨC · METRO SỐ 1", LAM, TRANG, 36)), X, Y, t - t_tu("g1", "ga"), t_tu("g5", "gặp") - t_tu("g1", "ga") - 0.3)
        tg = t_tu("g2", "hai", 2)
        X1, Y1 = cam.p(60, Y_RAY - 190); X2, Y2 = cam.p(80, Y_DUONG - 130)
        fr = pop(fr, obj("tren", lambda: nhan_chip("TRÊN CAO", CAM, TRANG, 30, (20, 10))), X1, Y1, t - tg, 99, neo="cl")
        fr = pop(fr, obj("duoi", lambda: nhan_chip("MẶT ĐƯỜNG", XANH, TRANG, 30, (20, 10))), X2, Y2, t - tg - 0.2, 99, neo="cl")
        # thẻ ảnh thật
        fr = pop(fr, obj("a_bien", lambda: the_anh("ga_bien2", "Biển ga Thủ Đức", "Ảnh: XxxNMTxxx · Wikimedia Commons · CC0", 420, 520, 4)),
                 760, 1180, t - (t_tu("g1", "tuyến") - 0.1), te("g1") - t_tu("g1", "tuyến") + 0.15)
        fr = pop(fr, obj("a_cau", lambda: the_anh("ga_4", "Từ trên cầu nhìn xuống", "Ảnh: Xuanphuocle · Wikimedia Commons · CC0", 760, 520, -2.5)),
                 W / 2, 1080, t - (ts("g2") + 0.25), t_tu("g2", "hai", 2) - ts("g2") - 0.45)
        # bong bóng hỏi
        fr = pop(fr, obj("bb1", lambda: bong_bong("Gặp trên cầu…", 46, duoi="trai")), 330, 470, t - t_tu("g5", "gặp"), 99)
        fr = pop(fr, obj("bb2", lambda: bong_bong("…hay dưới đường?", 46, (255, 236, 210), duoi="phai")), 720, 1130, t - t_tu("g5", "dưới"), 99)
    if a < 1: fr = fr * 1  # (đã mờ qua Ve)
    return fr, cam


def canh_xien(t):
    """v1 → v4: 2 đường ray thu thành 2 que xiên, cá viên trượt vào, mở thành mặt bàn."""
    img = S()["giay"].copy()
    t0 = ts("v1") - 0.75                                  # bắt đầu biến ray -> que
    u = ez((t - t0) / 0.9)
    t_mo = t_tu("v2", "muốn") - 0.1
    cam = Cam.tron(Cam(540, 960, 1.0), Cam(540, 1010, 0.62), ez((t - t_mo) / 1.6))
    v = Ve(img, cam)
    # mặt bàn (hiện khi mở khung)
    ub = ez((t - t_mo) / 1.0)
    if ub > 0:
        vb = Ve(img, cam, ub)
        vb.hcn(-260, 260, 1340, 1820, 60, (205, 160, 112), day=6)
        for k in range(6): vb.net([(-230, 330 + k * 260), (1310, 330 + k * 260)], (186, 140, 94), 4, bong=False)
        vb.tron(540, 960, 330, TRANG, day=5)                 # đĩa
        vb.tron(540, 960, 290, (246, 240, 228), vien=(220, 210, 196), day=3, bong=False)
    # 2 nét: ray (ngang, dài) -> que xiên (xiên, ngắn)
    for k, (ya, que) in enumerate(((Y_RAY - 2, ((400, 1200), (520, 700))), (Y_RAY + 10, ((640, 1200), (760, 700))))):
        A = np.array([(-400, ya), (1480, ya)], np.float32); B = np.array(que, np.float32)
        P = A + (B - A) * u
        if u < 0.999:
            v.net(P, mix(MUC, GO, u), lerp(6, 11, u))
        else:
            xien(v, *que[0], *que[1], 4, 44, u=max(0.0, (t - (ts("v1") + 0.1 + k * 0.55)) / 0.3))
    # ly nước + bạn bè quanh bàn
    t_ly = t_tu("v3", "ly") - 0.2
    for k, (x, y, m) in enumerate(((150, 520, (214, 120, 60)), (930, 1420, (120, 70, 40)), (950, 560, (240, 170, 60)))):
        if t > t_ly + k * 0.18:
            s = bk((t - t_ly - k * 0.18) / 0.4); ly_nuoc(v, x, y, s, m)
    t_ban = t_tu("v4", "cả") - 0.15
    for k, (x, y, m) in enumerate(((-120, 960, (90, 120, 170)), (1200, 960, (200, 90, 90)))):
        if t > t_ban + k * 0.2:
            s = bk((t - t_ban - k * 0.2) / 0.4); ban_ben(v, x, y, 1.3 * s, m)
    fr = img.astype(np.float32)
    fr = pop(fr, obj("tm2", lambda: tieu_de_muc("2", "Phố sinh viên Võ Văn Ngân")), W / 2, 250, t - (ts("v1") - 0.45), 99)
    fr = pop(fr, obj("bien_vvn", lambda: bien_duong("Đ. VÕ VĂN NGÂN")), W / 2, 420, t - t_tu("v1", "võ"), t_mo - t_tu("v1", "võ") + 0.4)
    fr = pop(fr, obj("a_cavien", lambda: the_anh("cavien3", "Xe cá viên chiên (ảnh minh hoạ)", "Ảnh: Chainwit. · Wikimedia Commons · CC BY 4.0", 600, 450, 3)),
             W / 2, 1000, t - (t_tu("v2", "buổi") - 0.1), t_tu("v2", "ăn") - t_tu("v2", "buổi") - 0.35)
    fr = pop(fr, obj("bb_an", lambda: bong_bong("Ăn gì rồi về không?", 62, duoi="trai")), W / 2, 470, t - (t_tu("v2", "ăn") - 0.05), 99)
    fr = pop(fr, obj("a_truong", lambda: the_anh("ute", "Cổng trường trên đường Võ Văn Ngân", "Ảnh: Darklight786 · Wikimedia Commons · CC BY-SA 4.0", 640, 440, -3)),
             W / 2, 1060, t - (t_tu("v4", "quanh") - 0.1), t_tu("v4", "nhiều") - t_tu("v4", "quanh") + 0.1)
    return fr, cam


def bien_duong(txt):
    """Biển tên đường kiểu VN: nền xanh dương, viền trắng."""
    from PIL import Image, ImageDraw
    L = S()["L"]; c = anh_chu(txt, 60, TRANG)
    im = Image.new("RGBA", (c.width + 90, c.height + 70)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=(32, 86, 160, 255))
    d.rounded_rectangle((9, 9, im.width - 10, im.height - 10), 10, outline=TRANG + (255,), width=5)
    im.alpha_composite(c, (45, 35)); return L.np_rgba(L.bong(im, 10, 0.35, 8))


QUE_VOM = ((640, 1200), (760, 700))      # que xiên bên phải của cảnh trước, đổi sang toạ độ màn hình khi chuyển


def canh_cho(t, cam_xien):
    """c1 → c6: que xiên uốn thành vòm nhọn, nhân thành dãy cửa chợ, đẩy khung qua vòm, bên trong: giỏ rau, cân, bàn tay."""
    img = S()["giay"].copy()
    t0 = ts("c1") - 1.25
    u = ez((t - t0) / 1.0)
    # que (toạ độ màn hình của cảnh trước) -> vòm giữa
    q = np.array([cam_xien.p(*QUE_VOM[0]), cam_xien.p(*QUE_VOM[1])], np.float32)
    vom = np.array(vom_nhon(540, 1250, 300, 330, 230), np.float32)
    n = len(vom)
    que_mau = np.stack([np.linspace(q[0, 0], q[1, 0], n), np.linspace(q[0, 1], q[1, 1], n)], 1)
    # que gập đôi: nửa đầu đi lên, nửa sau quay về -> khớp hình vòm (chân trái -> đỉnh -> chân phải)
    h = n // 2
    que_gap = np.vstack([que_mau[::2][:h + 1], que_mau[::2][:n - h - 1][::-1]])[:n]
    t_day = t_tu("c1", "chợ") - 0.2
    t_vao = t_tu("c5", "lại") - 0.05                       # đẩy khung qua vòm
    t_nhin = ts("c2") + 0.2
    camF = Cam(540, 960, 1.0)
    if t > t_nhin: camF = Cam.tron(camF, Cam(540, 860, 1.06), ez((t - t_nhin) / 2.4))       # ngước nhìn lên mặt chợ
    if t > t_vao: camF = Cam.tron(camF, Cam(540, 1100, 9.0), ez((t - t_vao) / 0.9) ** 1.8)
    v = Ve(img, camF)
    trong = t > t_vao + 0.75
    if not trong:
        u_day = eo((t - t_day) / 0.9)
        if u_day > 0:                                        # mặt tiền chợ
            vf = Ve(img, camF, u_day)
            vf.da_giac([(40, 1290), (40, 700), (300, 700), (540, 470), (780, 700), (1040, 700), (1040, 1290)], TRANG, day=6)
            vf.hcn(250, 560, 830, 640, 10, DO, day=4)
            vf.net([(20, 1290), (1060, 1290)], MUC, 8)
        if u < 1:
            Ve(img, Cam()).net(que_gap + (vom - que_gap) * u, mix(GO, MUC, u), lerp(11, 9, u))
        else:
            for k, dx in enumerate((-400, -200, 0, 200, 400)):
                uk = eo((t - t_day - abs(k - 2) * 0.12) / 0.5) if dx else 1
                if uk <= 0: continue
                sc = 1 if dx == 0 else 0.62 * uk
                vk = np.array(vom_nhon(540 + dx * uk, 1250, 300 * sc, 330 * sc, 230 * sc), np.float32)
                hl = ez((t - t_tu("c3", "nhọn") + 0.1) / 0.5) * (1 - ez((t - te("c3") - 0.6) / 0.6))
                v.da_giac(np.vstack([vk, vk[:1]]), (214, 196, 170) if dx else (236, 222, 196), vien=None, bong=False)
                v.net(vk, mix(MUC, CAM, hl), 9 + 5 * hl)
                if hl > 0.05:
                    tip = vk[np.argmin(vk[:, 1])]
                    v.tron(tip[0], tip[1], 14 + 10 * hl, CAM, vien=None, bong=False)
    else:                                                    # bên trong chợ
        ti = t - (t_vao + 0.75)
        img[:] = (np.array((250, 228, 190), np.float32)[None, None] * 0.6 + S()["giay"] * 0.4).astype(np.uint8)
        vi = Ve(img, Cam(540, 960, 1.0))
        vi.hcn(-40, 1240, 1120, 1500, 20, (176, 128, 84), day=6)        # sạp gỗ
        for k in range(4): vi.net([(-20, 1290 + k * 55), (1100, 1290 + k * 55)], (150, 104, 64), 4, bong=False)
        t_can = t_tu("c5", "cân") - 0.25
        if t > t_can:
            s = bk((t - t_can) / 0.4)
            can(vi, 300, 1260, 1.05 * s, 0.35 * math.sin((t - t_can) * 3.2) * math.exp(-(t - t_can) * 0.35))
        t_gio = t_tu("c5", "giỏ") - 0.2; t_tay = t_tu("c5", "bàn") - 0.15
        if t > t_gio:
            s = bk((t - t_gio) / 0.4); nh = 260 * ez((t - t_tay - 0.5) / 1.0)
            gio(vi, 760, 1265 - nh, 1.35 * s)
            if t > t_tay:
                yt = lerp(-200, 1265 - 1.35 * 198 - nh, eo((t - t_tay) / 0.5))
                ban_tay(vi, 760, yt, 1.0)
    fr = img.astype(np.float32)
    if t > ts("c1") - 0.5:
        fr = pop(fr, obj("tm3", lambda: tieu_de_muc("3", "Những vòm cửa chợ Thủ Đức")), W / 2, 250, t - (ts("c1") - 0.45), 99)
    if t > t_tu("c1", "kha") - 0.1:
        fr = pop(fr, obj("chip_cho", lambda: nhan_chip("Chợ Thủ Đức · Kha Vạn Cân", DO, TRANG, 38)), W / 2, 390, t - t_tu("c1", "kha"), 99)
    fr = pop(fr, obj("a_cho", lambda: the_anh("cho_thu_duc", "Mặt tiền chợ Thủ Đức", "Ảnh: Bùi Thụy Đào Nguyên · Wikimedia Commons · CC BY-SA 3.0", 720, 480, -2)),
             W / 2, 1020, t - (ts("c4") - 0.05), te("c4") - ts("c4") + 0.1)
    tc6 = ts("c6") - 0.05; dai6 = te("c6") - ts("c6") + 0.7
    fr = pop(fr, obj("a_xa", lambda: the_anh("cho_thu_duc", "Từ xa", "Bùi Thụy Đào Nguyên · CC BY-SA 3.0", 430, 330, -4)), 300, 900, t - tc6, dai6)
    fr = pop(fr, obj("a_gan", lambda: the_anh("rau_cho", "Lại gần (ảnh minh hoạ)", "Erwin Verbruggen · CC BY-SA 2.0", 430, 330, 3)), 780, 1130, t - tc6 - 0.35, dai6 - 0.35)
    return fr


def canh_ket(t):
    """k1 → hết: thu về sơ đồ 3 điểm, nét mực kéo tới chấm trống thứ tư, câu hỏi giữ 2+ giây."""
    img = S()["giay"].copy()
    t0 = ts("k1") - 0.9
    cam = Cam.tron(Cam(P3[0], P3[1], 5.0), Cam(540, 1000, 1.0), ez((t - t0) / 1.3))
    t_p4 = t_tu("k2", "thêm") - 0.1
    so_do(img, cam, 9, 9, 9, 1, 1, u34=ez((t - ts("k2") - 0.1) / 1.6), t_p4=t - t_p4)
    fr = img.astype(np.float32)
    fr = nhan_so_do(fr, cam, 9, 9, 9)
    L = S()["L"]
    if cam.z < 1.6:
        fr = L.dan(fr, obj("tm4", lambda: tieu_de_muc("4", "Điểm thứ tư")), W / 2, 250, a=cl((1.6 - cam.z) / 0.5), neo="cc")
    X, Y = cam.p(*P2)
    fr = pop(fr, obj("bb_k", lambda: bong_bong("“Ăn gì rồi về?”", 44, duoi="trai")), X + 40, Y - 230, t - (t_tu("k1", "ăn") - 0.1), te("k1") - t_tu("k1", "ăn") + 0.3)
    if t > t_tu("k2", "nào") - 0.1:
        X, Y = cam.p(*P4)
        fr = pop(fr, obj("hoi", lambda: S()["L"].np_rgba(anh_chu("?", 150, CAM))), X, Y, t - (t_tu("k2", "nào") - 0.1), 99)
    t_cau = te("k2") + 0.3
    if t > t_cau:
        fr = pop(fr, obj("cuoi", lambda: cau_cuoi()), W / 2, 1640, t - t_cau, 99)
    return fr


def cau_cuoi():
    from PIL import Image, ImageDraw
    L = S()["L"]; a = anh_chu("Điểm thứ tư", 76, TRANG); b = anh_chu("của bạn ở đâu?", 76, VANG)
    w = max(a.width, b.width) + 100; im = Image.new("RGBA", (w, a.height + b.height + 90))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, im.height - 1), 40, fill=MUC + (255,))
    im.alpha_composite(a, ((w - a.width) // 2, 36)); im.alpha_composite(b, ((w - b.width) // 2, 36 + a.height + 18))
    return L.np_rgba(L.bong(im, 14, 0.4, 10))


# ---------------------------------------------------------------- khung hình
def ve_khung(t):
    s = S()
    if "sub" not in s: s["sub"] = PhuDe(s["moc"])
    g1, v1, c1, k1 = ts("g1") - 0.35, ts("v1") - 0.75, ts("c1") - 1.25, ts("k1") - 0.9
    cam_x_cuoi = Cam(540, 1010, 0.62)
    if t < g1:
        fr = canh_mo(t)
    elif t < v1:
        fr, _ = canh_ga(t)
        if t > g1 and t < g1 + 0.3:                                   # hoà từ cảnh mở (đang phóng sát toa tàu)
            fr = fr * ((t - g1) / 0.3) + canh_mo(g1 - 0.01) * (1 - (t - g1) / 0.3)
        if t > v1 - 0.55:                                             # chỉ giữ đường ray
            fr, _ = canh_ga(t, chi_ray=ez((t - (v1 - 0.55)) / 0.5))
    elif t < c1:
        fr, _ = canh_xien(t)
    elif t < k1:
        fr = canh_cho(t, cam_x_cuoi)
    else:
        fr = canh_ket(t)
        if t < k1 + 0.35:
            fr = fr * ((t - k1) / 0.35) + canh_cho(k1 - 0.01, cam_x_cuoi) * (1 - (t - k1) / 0.35)
    # trước khi đổi cảnh chợ: làm mờ bàn, chỉ để que phải (cảnh xiên → chợ xử lý bằng hoà nhanh)
    if c1 - 0.6 < t < c1:
        u = (t - (c1 - 0.6)) / 0.6
        nen = S()["giay"].astype(np.float32).copy()
        Ve_tmp = nen.astype(np.uint8); Ve(Ve_tmp, cam_x_cuoi).net(list(QUE_VOM), GO, 11); xien(Ve(Ve_tmp, cam_x_cuoi), *QUE_VOM[0], *QUE_VOM[1], 4, 44, u=4 * (1 - u))
        fr = fr * (1 - ez(u)) + Ve_tmp.astype(np.float32) * ez(u)
    fr = s["sub"].ve(fr, t)
    dai = s["moc"]["dai"]
    if t < 0.25: fr = fr * (0.4 + 0.6 * t / 0.25) + S()["giay"] * (0.6 - 0.6 * t / 0.25)
    if t > dai - 0.4: fr = fr * max(0, (dai - t) / 0.4)
    return fr


if __name__ == "__main__":
    import dung
    moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
    if "--thu" in sys.argv:
        import time
        ds = [float(x) for x in sys.argv[sys.argv.index("--thu") + 1].split(",")] if len(sys.argv) > sys.argv.index("--thu") + 1 else \
            [x for c in moc["cau"] for x in (c["s"] + 0.5, c["e"] - 0.2)]
        for k, tt in enumerate(ds):
            t0 = time.time()
            cv2.imwrite(str(D / "thu" / f"thu_{k:02d}_{tt:05.1f}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            print(k, f"{tt:.1f}s", f"{time.time() - t0:.2f}s", flush=True)
        sys.exit()
    dung.xuat(__file__, "ve_khung", dai=moc["dai"], ra=D / "ThuDuc_mot_buoi_chieu.mp4",
              giong=D / "am" / "giong_sfx.wav", nhac=D / "nhac.mp3", nhac_db=-22, so_tien_trinh=12)
