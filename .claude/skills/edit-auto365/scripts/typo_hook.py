"""typo_hook — chữ "kinetic hook title" (tiêu đề hook xếp tầng, nhiều họ chữ, sticker, hộp màu, vòng vẽ tay).
Học từ mẫu anh gửi 04/12/2026: D:/Teaser AES Turbo BM DLB/Typo/63053674.mp4 ("Vertical Kinetic Hook Titles", 8 khối chữ dọc).
Chỉ học NGÔN NGỮ thiết kế (bố cục, nhịp, cách phối chữ) — không chép chữ/hình của mẫu. Chi tiết: references/typography.md.

Một khối = Card([...phần tử...]) xếp tầng giữa khung, mỗi phần tử một vai:
  kick   chữ nhỏ condensed nghiêng viết hoa (mở/nối: "TRƯỚC KHI", "ĐỪNG CHỈ NHÌN")    — Barlow Condensed ExtraBold Italic
  big    chữ chính rất to condensed (từ "đinh" của câu)                               — Anton, có vân chấm halftone nhẹ
  serif  chữ serif nghiêng đậm (nhấn kiểu tạp chí: "Chất lượng")                       — Playfair Display Black Italic
  script chữ viết tay gradient, viết dần trái→phải, chốt câu ("mát thật.")             — Pacifico
  box    chữ trong hộp màu, hộp quét ngang rồi chữ trồi lên ("PHIM TỐT")
  tag    sticker nghiêng ĐÈ lên góc phần tử trước, bật nảy ("lên tới", "dán đúng")
  circle chữ nhỏ có vòng elip vẽ tay quanh ("Luật #1", "PHÍ TIỀN")
  num    số đếm lên + đơn vị nhỏ ("99" "%")
  space  chữ nhỏ giãn ký tự ("C H Ọ N")
Trang trí khối: ring=True (2 vòng elip vẽ dần quanh cả khối), underline=True ở kick/big (nét cong vẽ dần dưới chữ).
Chữ có "3M" → tự thay bằng logo 3M (ô trắng) theo luật anh 04/12/2026.

Dùng:
  import typo_hook as T
  c = T.Card([T.kick("CHỐNG TIA"), T.big("UV"), T.num(99, "%"), T.tag("lên tới", on=1)], t_in=0.2, t_out=2.6)
  T.render([c], "out.mov", W=1080, H=1920, fps=30, dur=3.0)           # MOV ProRes 4444 trong suốt cho track CHỮ CapCut
  T.render([c], "prev.mp4", ..., bg="frame.jpg")                       # bản xem thử trên nền ảnh / màu
  python typo_hook.py --demo <thư mục>   → sheet 8 kiểu (auto365 + neon) + clip demo
"""
import os, sys, math, subprocess, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
FONT_DIRS = [HERE.parent / "assets/fonts", Path("D:/Clip Ai/assets/fonts"), Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"]
FONT_FILES = {"big": "Anton-Regular.ttf", "cond": "BarlowCondensed-Black.ttf", "kick": "BarlowCondensed-ExtraBoldItalic.ttf",
              "serif": "PlayfairDisplay-Italic-VF.ttf", "script": "Pacifico-Regular.ttf", "sans": "BeVietnamPro-Black.ttf"}
LOGO_3M = os.environ.get("LOGO_3M") or "D:/Logo 3M.png"

def _ffile(n):
    for d in FONT_DIRS:
        if (d / n).exists(): return str(d / n)
    raise FileNotFoundError(f"Thiếu font {n}: chép vào {FONT_DIRS[0]}")

_FC = {}
def font(role, size):
    k = (role, int(size))
    if k not in _FC:
        f = ImageFont.truetype(_ffile(FONT_FILES[role]), int(size))
        if role == "serif":
            try: f.set_variation_by_axes([900])                # Playfair Black Italic
            except Exception: pass
        _FC[k] = f
    return _FC[k]

# ---------- Bảng màu ----------
WHITE, INK, RED = (250, 250, 248), (21, 23, 28), (226, 32, 40)
PALETTES = {
    # Mặc định Auto365: trắng / đỏ / đen (không neon, không glow)
    "auto365": dict(main=WHITE, accent=RED, accent_g=((255, 70, 60), (200, 18, 30)), box=RED, box_fg=WHITE,
                    box2=WHITE, box2_fg=RED, tag=WHITE, tag_fg=INK, script=((255, 92, 70), (214, 24, 36)), line=RED,
                    kick=WHITE, chip=RED, chip_fg=WHITE),
    # Đúng tinh thần mẫu (vàng chanh / tím hồng / đỏ) — chỉ dùng khi anh yêu cầu
    "neon": dict(main=WHITE, accent=(226, 255, 46), accent_g=((240, 255, 60), (150, 225, 40)), box=(229, 32, 42), box_fg=WHITE,
                 box2=(205, 70, 255), box2_fg=WHITE, tag=(232, 255, 46), tag_fg=INK, script=((200, 255, 40), (255, 225, 0)),
                 line=(226, 255, 46), kick=WHITE, chip=(226, 255, 46), chip_fg=INK),
    # Kênh GLV: title vàng, keyword xanh dương, sub trắng
    "glv": dict(main=WHITE, accent=(255, 210, 0), accent_g=((255, 225, 40), (255, 180, 0)), box=(30, 136, 229), box_fg=WHITE,
                box2=(255, 210, 0), box2_fg=INK, tag=WHITE, tag_fg=(30, 136, 229), script=((90, 180, 255), (30, 120, 230)),
                line=(30, 136, 229), kick=WHITE, chip=(255, 210, 0), chip_fg=INK),
}

def ease_out(u, p=3): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** p
def ease_in(u, p=3): u = min(max(u, 0.0), 1.0); return u ** p
def back_out(u, s=1.7):
    u = min(max(u, 0.0), 1.0) - 1; return 1 + u * u * ((s + 1) * u + s)

# ---------- Vẽ chữ ----------
_LOGO = None
def _logo():
    global _LOGO
    if _LOGO is None:
        im = Image.open(LOGO_3M).convert("RGBA"); _LOGO = im.crop(im.getbbox())
    return _LOGO

def _fill(mask, fill):
    """mask L → RGBA; fill = màu hoặc (màu trên, màu dưới) gradient dọc."""
    w, h = mask.size
    if isinstance(fill[0], (tuple, list)):
        a, b = np.array(fill[0], np.float32), np.array(fill[1], np.float32)
        bb = mask.getbbox() or (0, 0, w, h); y0, y1 = bb[1], max(bb[3], bb[1] + 1)
        g = np.clip((np.arange(h, dtype=np.float32) - y0) / (y1 - y0), 0, 1)[:, None, None]
        rgb = (a * (1 - g) + b * g).repeat(w, 1).astype(np.uint8)
        im = Image.fromarray(np.dstack([rgb, np.array(mask)]), "RGBA")
    else:
        im = Image.new("RGBA", (w, h), tuple(fill) + (255,)); im.putalpha(mask)
    return im

def text_img(text, f, fill, tracking=0.0, pad=None):
    """Chữ → RGBA sát hộp thật (kể cả dấu tiếng Việt), "3M" → logo 3M trong ô trắng. Trả (img, baseline_y trong img)."""
    pad = int(f.size * 0.12) if pad is None else pad
    parts = text.split("3M"); cap = -f.getbbox("H", anchor="ls")[1]
    segs = []
    for i, q in enumerate(parts):
        if i: segs.append(("logo", None))
        if q: segs.append(("t", q))
    def seg_w(s):
        if s[0] == "logo": return int(cap * 1.55)
        return f.getlength(s[1]) + tracking * f.size * max(len(s[1]) - 1, 0)
    sp = f.size * 0.06
    W = int(sum(seg_w(s) for s in segs) + sp * (len(segs) - 1)) + 2 * pad
    probe = "".join(q for k, q in segs if k == "t") or "H"
    l, t, r, b = f.getbbox(probe, anchor="ls"); t = min(t, -cap); b = max(b, 0)
    H = int(b - t) + 2 * pad; base = pad - t
    m = Image.new("L", (W + int(f.size * 0.3), H)); d = ImageDraw.Draw(m)
    x = pad - min(l, 0); logos = []
    for k, q in segs:
        if k == "t":
            if tracking:
                for ch in q:
                    d.text((x, base), ch, font=f, fill=255, anchor="ls"); x += f.getlength(ch) + tracking * f.size
                x -= tracking * f.size
            else:
                d.text((x, base), q, font=f, fill=255, anchor="ls"); x += f.getlength(q)
        else:
            logos.append((int(x), int(base - cap))); x += seg_w((k, q))
        x += sp
    m = m.crop((0, 0, int(x - sp + pad), H)) if segs else m
    im = _fill(m, fill)
    for lx, ly in logos:                                       # ô trắng + logo 3M (đỏ) — như pill3m
        bw, bh = int(cap * 1.55), int(cap)
        ImageDraw.Draw(im).rounded_rectangle((lx, ly, lx + bw, ly + bh), int(cap * 0.12), fill=(255, 255, 255, 255))
        lg = _logo(); s = min(bw * 0.8 / lg.width, bh * 0.72 / lg.height)
        lg = lg.resize((max(1, int(lg.width * s)), max(1, int(lg.height * s))), Image.LANCZOS)
        im.alpha_composite(lg, (lx + (bw - lg.width) // 2, ly + (bh - lg.height) // 2))
    return im, base

def halftone(im, cell=7, strength=0.32, top=0.62):
    """Vân chấm in lụa trên nửa trên chữ to (như chữ "NO" của mẫu) — tối nhẹ, không phá nét."""
    w, h = im.size; a = np.array(im).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.clip(1 - yy / (h * top), 0, 1)                          # đậm ở đỉnh, nhạt dần
    cx = (xx % cell) - cell / 2; cy = (yy % cell) - cell / 2
    r = (cell * 0.5) * np.sqrt(g)
    dots = (np.sqrt(cx * cx + cy * cy) < r).astype(np.float32)
    k = 1 - strength * dots
    a[..., :3] *= k[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")

def hblur(im, k):
    """Nhoè ngang (motion smear) khi chữ lao vào — dùng tổng tích luỹ, nhanh."""
    k = int(k)
    if k < 2: return im
    a = np.array(im).astype(np.float32); a[..., :3] *= a[..., 3:4] / 255
    p = np.pad(a, ((0, 0), (k, k), (0, 0)), mode="constant"); c = np.cumsum(p, axis=1)
    o = (c[:, k + k // 2:k + k // 2 + a.shape[1]] - c[:, k // 2:k // 2 + a.shape[1]]) / k
    al = o[..., 3:4]; o[..., :3] = np.where(al > 0, o[..., :3] * 255 / np.maximum(al, 1e-3), 0)
    return Image.fromarray(o.clip(0, 255).astype(np.uint8), "RGBA")

def arc_img(w, h, color, width, p, start=200, tilt=-6, double=False):
    """Elip vẽ tay, vẽ dần theo p∈[0,1] (trim path). double = 2 vòng lệch nhau như vòng quanh 'JUDGE'."""
    pad = width * 3 + 8; im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad)); d = ImageDraw.Draw(im)
    if p <= 0: return im, pad
    loops = [(0, 0, 0)] + ([(-0.04, 0.05, 14)] if double else [])
    for i, (dx, dy, da) in enumerate(loops):
        q = ease_out(p * (1.15 if i == 0 else 1.0) - 0.15 * i)
        if q <= 0: continue
        ext = 380 * q
        box = (pad + dx * w, pad + dy * h, pad + w + dx * w, pad + h + dy * h)
        d.arc(box, start + da, start + da + ext, fill=tuple(color) + (255,), width=width)
    return im.rotate(tilt, Image.BICUBIC, expand=False), pad


# ---------- Phần tử ----------
class El:
    role = "big"; anim = "rise"
    def __init__(self, text="", size=None, color=None, on=None, anim=None, dx=0, dy=0, angle=0, delay=None,
                 underline=False, halftone=None, tracking=0.0, fit=True):
        self.text, self.size, self.color, self.on, self.dx, self.dy, self.angle = text, size, color, on, dx, dy, angle
        self.anim = anim or self.anim; self.delay = delay; self.underline = underline; self.tracking = tracking
        self.ht = halftone; self.fit = fit
    DEF_SIZE = 150
    def font(self): return font(self.role, self.size)
    def build(self, pal, maxw):
        self.size = self.size or self.DEF_SIZE; self.pal_line = pal["line"]
        col = self.color or self.default_color(pal)
        while True:
            img, base = text_img(self.text, self.font(), col, self.tracking)
            if not self.fit or img.width <= maxw or self.size < 30: break
            self.size = int(self.size * maxw / img.width * 0.98)
        if self.ht if self.ht is not None else (self.role == "big" and self.size >= 140): img = halftone(img, cell=max(5, self.size // 22))
        self.img, self.base = img, base
        self.pad = int(self.font().size * 0.12)
        if self.underline:
            self.ul = (img.width - 2 * self.pad, int(self.size * 0.14))
    def default_color(self, pal): return pal["main"]
    @property
    def box(self):                                   # hộp chữ thật trong img (để xếp tầng)
        bb = self.img.getchannel("A").getbbox() or (0, 0, *self.img.size); return bb
    # vẽ tại thời gian cục bộ u (giây kể từ lúc vào) → (img, dx, dy) hoặc None
    def at(self, u, pal):
        if u < 0: return None
        im = self.img; ox = oy = 0
        if self.anim == "rise":                       # trồi lên qua mask từ đáy chữ (giống Word của Auto365, nhanh hơn)
            p = ease_out(u / 0.32)
            if p < 1:
                b = self.box; hgt = b[3] - b[1]; dy = int(hgt * 1.05 * (1 - p))
                vis = b[3] + 4 - dy
                if vis <= 0: return None
                im = im.crop((0, 0, im.width, vis)); oy = dy
        elif self.anim in ("left", "right"):          # lao ngang có nhoè + vượt nhẹ (TOO SLOW → PEOPLE)
            p = back_out(u / 0.36, 1.2); s = -1 if self.anim == "left" else 1
            ox = int(s * (1 - p) * im.width * 0.9)
            v = abs(ox - int(s * (1 - back_out((u - 1 / 30) / 0.36, 1.2)) * im.width * 0.9))
            im = hblur(im, min(v * 0.7, im.width * 0.16))
            im = _alpha(im, min(1, u / 0.08))
        elif self.anim == "pop":                      # bật nảy (scale) + xoay về góc
            p = back_out(u / 0.30, 2.2); s = max(0.01, p)
            ang = self.angle + (1 - ease_out(u / 0.3)) * 14
            im = im.rotate(ang, Image.BICUBIC, expand=True) if ang else im
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
            ox = (self.img_r.width - im.width) // 2 - self.rot_off[0]; oy = (self.img_r.height - im.height) // 2 - self.rot_off[1]
            im = _alpha(im, min(1, u / 0.1))
            return im, ox, oy
        elif self.anim == "wipe":                     # viết dần trái → phải (chữ viết tay)
            p = ease_out(u / 0.5, 2)
            w = int(im.width * p)
            if w <= 0: return None
            im = im.crop((0, 0, w, im.height))
        elif self.anim == "fade":
            im = _alpha(im, ease_out(u / 0.25))
        if self.underline:
            im = self._with_ul(im, u)
        return im, ox, oy
    def _with_ul(self, im, u):
        w, h = self.ul; col = self.color or self.pal_line
        arc, pad = arc_img(int(w * 1.1), h * 4, col, max(3, self.size // 22), min(1, max(0, (u - 0.2) / 0.35)) * 0.5, start=20, tilt=-3)
        arc = arc.crop((0, arc.height // 2, arc.width, arc.height))
        out = Image.new("RGBA", (max(im.width, self.img.width), self.img.height + arc.height))
        out.alpha_composite(im, (0, 0))
        b = self.box; out.alpha_composite(arc, (max(0, (b[0] + b[2]) // 2 - arc.width // 2), b[3] - arc.height // 3))
        return out

def _alpha(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(a, 0)))); return im

class kick(El):
    role, anim, DEF_SIZE = "kick", "rise", 64
    def default_color(self, pal): return pal["kick"]
    def build(self, pal, maxw):
        self.text = self.text.upper(); self.pal_line = pal["line"]; super().build(pal, maxw)

class big(El):
    role, anim, DEF_SIZE = "big", "rise", 190
    def __init__(self, text, accent=False, **kw):
        super().__init__(text, **kw); self.accent = accent
    def default_color(self, pal): return pal["accent_g"] if self.accent else pal["main"]
    def build(self, pal, maxw):
        self.text = self.text.upper(); self.pal_line = pal["line"]; super().build(pal, maxw)

class cond(big):
    role, DEF_SIZE = "cond", 120

class serif(El):
    role, anim, DEF_SIZE = "serif", "rise", 120

class space(El):
    role, anim, DEF_SIZE = "sans", "fade", 40
    def __init__(self, text, **kw):
        kw.setdefault("tracking", 0.42); super().__init__(text.upper(), **kw)

class script(El):
    role, anim, DEF_SIZE = "script", "wipe", 120
    def default_color(self, pal): return pal["script"]

class num(El):
    """Số đếm lên: num(99, "%"). Chỉ dùng số đã xác nhận (luật không bịa thông số)."""
    role, anim, DEF_SIZE = "big", "count", 260
    def __init__(self, value, unit="", accent=True, dur=0.6, **kw):
        super().__init__(str(value), **kw); self.value, self.unit, self.accent, self.cdur = value, unit, accent, dur
    def _img(self, pal, v):
        col = self.color or (pal["accent_g"] if self.accent else pal["main"])
        a, base = text_img(str(v), font("big", self.size), col)
        if not self.unit: return a, base
        b, bb = text_img(self.unit, font("big", int(self.size * 0.42)), col)
        out = Image.new("RGBA", (a.width + b.width - int(self.size * 0.1), a.height))
        out.alpha_composite(a, (0, 0)); out.alpha_composite(b, (a.width - int(self.size * 0.1), max(0, base - bb - int(self.size * 0.30))))
        return out, base
    def build(self, pal, maxw):
        self.size = self.size or self.DEF_SIZE; self.pal = pal; self.cache = {}
        self.img, self.base = self._img(pal, self.value); self.pad = int(self.size * 0.12)
    def at(self, u, pal):
        if u < 0: return None
        is_int = float(self.value).is_integer()
        v = self.value * ease_out(u / self.cdur, 3)
        v = int(round(v)) if is_int else round(v, 1)
        if v not in self.cache: self.cache[v] = self._img(pal, v)[0]
        im = self.cache[v]; s = 1 + 0.08 * max(0, 1 - abs(u - self.cdur) / 0.12)    # nảy nhẹ khi chạm số cuối
        if s != 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
        im = _alpha(im, min(1, u / 0.1))
        return im, (self.img.width - im.width) // 2, (self.img.height - im.height) // 2

class box(El):
    """Chữ trong hộp màu (hộp quét ngang 0,18 s → chữ trồi lên). alt=True: hộp phụ (trắng chữ đỏ ở auto365)."""
    role, anim, DEF_SIZE = "big", "box", 120
    def __init__(self, text, alt=False, face="big", **kw):
        super().__init__(text, **kw); self.alt, self.role = alt, face
    def build(self, pal, maxw):
        if self.role in ("big", "cond"): self.text = self.text.upper()
        self.size = self.size or self.DEF_SIZE
        bg = pal["box2"] if self.alt else pal["box"]; fg = self.color or (pal["box2_fg"] if self.alt else pal["box_fg"])
        while True:
            t, base = text_img(self.text, self.font(), fg, pad=0)
            px, py = int(self.size * 0.18), int(self.size * 0.10)
            if t.width + 2 * px <= maxw or self.size < 30: break
            self.size = int(self.size * maxw / (t.width + 2 * px) * 0.98)
        tb = t.getchannel("A").getbbox()
        self.tx = t.crop((tb[0], tb[1], tb[2], tb[3]))
        self.bw, self.bh = self.tx.width + 2 * px, self.tx.height + 2 * py
        self.px, self.py, self.bg = px, py, bg
        im = Image.new("RGBA", (self.bw, self.bh)); ImageDraw.Draw(im).rectangle((0, 0, self.bw - 1, self.bh - 1), fill=bg + (255,))
        im.alpha_composite(self.tx, (px, py)); self.img = im; self.base = self.bh; self.pad = 0
    def at(self, u, pal):
        if u < 0: return None
        p = ease_out(u / 0.18, 3); w = int(self.bw * p)
        if w < 2: return None
        im = Image.new("RGBA", (self.bw, self.bh)); ImageDraw.Draw(im).rectangle((0, 0, w - 1, self.bh - 1), fill=self.bg + (255,))
        q = ease_out((u - 0.10) / 0.28)
        if q > 0:
            dy = int(self.tx.height * 1.1 * (1 - q)); vis = self.tx.height - dy
            if vis > 0:
                layer = Image.new("RGBA", im.size); layer.alpha_composite(self.tx.crop((0, 0, self.tx.width, vis)), (self.px, self.py + dy))
                m = Image.new("L", im.size); ImageDraw.Draw(m).rectangle((0, self.py - 2, self.bw, self.bh - self.py + 2), fill=255)
                layer.putalpha(Image.fromarray(np.minimum(np.array(layer.getchannel("A")), np.array(m))))
                im.alpha_composite(layer)
        if self.angle: im = im.rotate(self.angle, Image.BICUBIC, expand=True)
        return im, 0, 0

class tag(box):
    """Sticker nghiêng đè lên phần tử khác: on = chỉ số phần tử (trong Card) để bám; at = "br"|"bl"|"tr"|"tl"|"mid"."""
    anim = "pop"; DEF_SIZE = 62
    def __init__(self, text, on=None, at="br", angle=-6, face="cond", **kw):
        super().__init__(text, face=face, on=on, angle=angle, **kw); self.corner = at
    def build(self, pal, maxw):
        self.size = self.size or self.DEF_SIZE
        fg = self.color or pal["tag_fg"]; t, _ = text_img(self.text.upper() if self.role != "script" else self.text, self.font(), fg, pad=0)
        tb = t.getchannel("A").getbbox(); t = t.crop(tb)
        px, py = int(self.size * 0.30), int(self.size * 0.16)
        im = Image.new("RGBA", (t.width + 2 * px, t.height + 2 * py), pal["tag"] + (255,)); im.alpha_composite(t, (px, py))
        self.img = im; self.base = im.height; self.pad = 0
        self.img_r = im.rotate(self.angle, Image.BICUBIC, expand=True); self.rot_off = (0, 0)
    def at(self, u, pal):
        r = El.at(self, u, pal)
        return r

class circle(El):
    """Chữ nhỏ có vòng elip vẽ tay quanh (vẽ dần sau khi chữ hiện)."""
    role, anim, DEF_SIZE = "serif", "fade", 60
    def __init__(self, text, face="serif", double=False, **kw):
        super().__init__(text, **kw); self.role, self.double = face, double
    def default_color(self, pal): return pal["main"]
    def build(self, pal, maxw):
        self.__dict__.pop("img_full", None); super().build(pal, maxw); self.line = pal["line"]
        b = self.box; self.ew, self.eh = int((b[2] - b[0]) * 1.32), int((b[3] - b[1]) * 1.9)
        lw = max(3, self.size // 14); _, pad = arc_img(self.ew, self.eh, self.line, lw, 0)
        W = max(self.img.width, self.ew + 2 * pad); H = max(self.img.height, self.eh + 2 * pad)
        self.cx, self.cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        self.off = (int(W / 2 - self.cx), int(H / 2 - self.cy)); self.canvas = (W, H); self.lw = lw
        full = self._compose(self.img, 1.0); self.img_full = full
        self.text_img = self.img; self.img = full                 # hộp xếp tầng tính theo chữ + vòng
        self.base = self.off[1] + self.base
    def _compose(self, t, p):
        W, H = self.canvas; out = Image.new("RGBA", (W, H)); out.alpha_composite(t, self.off)
        arc, pad = arc_img(self.ew, self.eh, self.line, self.lw, p, double=self.double)
        out.alpha_composite(arc, (int(W / 2 - arc.width / 2), int(H / 2 - arc.height / 2)))
        return out
    @property
    def box(self):
        im = self.__dict__.get("img_full") or self.img
        return im.getchannel("A").getbbox() or (0, 0, *im.size)
    def at(self, u, pal):
        if u < 0: return None
        t = _alpha(self.text_img, ease_out(u / 0.2))
        return self._compose(t, min(1, max(0, (u - 0.15) / 0.4))), 0, 0


# ---------- Khối ----------
class Card:
    """Khối chữ xếp tầng. elems theo thứ tự trên → dưới (tag/circle có on=… thì bám phần tử khác, không chiếm dòng).
    gap = khoảng hở giữa 2 dòng × cỡ chữ dòng dưới (≥ 0,25 theo luật 'chữ không dính sát' 21/11/2026; mẫu gốc xếp sát hơn — Auto365 giữ luật).
    stagger = giây giữa 2 phần tử (mẫu: ~3–5 khung ở 30 fps)."""
    def __init__(self, elems, t_in=0.0, t_out=None, cx=0.5, cy=0.45, maxw=0.82, palette="auto365", gap=0.25,
                 stagger=0.13, ring=False, push=0.035, out="punch", align="center"):
        self.elems, self.t_in, self.t_out, self.cx, self.cy, self.maxw = elems, t_in, t_out, cx, cy, maxw
        self.pal = PALETTES[palette] if isinstance(palette, str) else palette
        self.gap, self.stagger, self.ring, self.push, self.out, self.align = gap, stagger, ring, push, out, align
        self.built = None
    def build(self, W, H):
        if self.built == (W, H): return
        sc = min(W, H) / 1080                                       # cỡ chữ viết theo khung thiết kế cạnh ngắn 1080
        mw = int(self.maxw * (W if W < H else H * 0.9))
        for e in self.elems:
            if e.size and not getattr(e, "_scaled", False): e.size = int(e.size * sc); e._scaled = True
            elif not e.size: e.size = int(e.DEF_SIZE * sc); e._scaled = True
            e.build(self.pal, mw)
        # xếp tầng theo hộp chữ thật
        y = 0; place = {}; rows = []
        for i, e in enumerate(self.elems):
            if isinstance(e, tag) or e.on is not None: continue
            b = e.box
            if rows: y += int(self.gap * e.size) + 2
            place[i] = [0, y - b[1]]; rows.append((i, y, y + b[3] - b[1])); y += b[3] - b[1]
        cw = max(self.elems[i].box[2] - self.elems[i].box[0] for i, *_ in rows)
        for i, *_ in rows:
            e = self.elems[i]; b = e.box; w = b[2] - b[0]
            x = {"center": (cw - w) / 2, "left": 0, "right": cw - w}[self.align]
            place[i][0] = int(x - b[0] + e.dx); place[i][1] += e.dy
        for i, e in enumerate(self.elems):                         # sticker bám phần tử khác
            if i in place: continue
            j = e.on if e.on is not None else max(k for k in place if k < i)
            pe = self.elems[j]; pb = pe.box; px, py = place[j]
            ref = e.img_r if isinstance(e, tag) else e.img
            # sticker chỉ ĐÈ GÓC (~1/3 hộp sticker nằm trên chữ), không che lõi chữ — anh cần đọc được chữ chính
            ax = {"br": pb[2] - ref.width * 0.30, "bl": pb[0] - ref.width * 0.70, "tr": pb[2] - ref.width * 0.30,
                  "tl": pb[0] - ref.width * 0.70, "mid": (pb[0] + pb[2]) / 2 - ref.width / 2}[getattr(e, "corner", "mid")]
            ay = {"b": pb[3] - ref.height * 0.35, "t": pb[1] - ref.height * 0.65, "m": (pb[1] + pb[3]) / 2 - ref.height / 2}[
                getattr(e, "corner", "mid")[0] if getattr(e, "corner", "mid") != "mid" else "m"]
            place[i] = [int(px + ax + e.dx), int(py + ay + e.dy)]
        # hộp bao cả khối
        xs0, ys0, xs1, ys1 = [], [], [], []
        for i, e in enumerate(self.elems):
            ref = e.img_r if isinstance(e, tag) else e.img; x, y0 = place[i]
            xs0.append(x); ys0.append(y0); xs1.append(x + ref.width + (e.img.width * 0.2 if e.underline else 0))
            ys1.append(y0 + ref.height + (e.size * 0.6 if e.underline else 0))
        m = int(60 * sc); x0, y0 = min(xs0) - m, min(ys0) - m
        self.cw, self.ch = int(max(xs1) - x0 + m), int(max(ys1) - y0 + m)
        self.place = {i: (p[0] - x0, p[1] - y0) for i, p in place.items()}
        self.m = m; avail = W * (1 - 2 * 0.075)                    # cả khối (kể cả sticker thò ra) phải nằm trong vùng an toàn
        self.fit = min(1.0, avail / max(1, self.cw - 2 * m * 0.6))
        if self.ring:                                              # 2 vòng elip quanh các dòng chính
            rb = [self.place[i][1] + self.elems[i].box[1] for i, *_ in rows]; re_ = [self.place[i][1] + self.elems[i].box[3] for i, *_ in rows]
            self.ring_box = (self.cw * 0.5, (min(rb) + max(re_)) / 2, cw * 1.18, (max(re_) - min(rb)) * 0.62)
        # thời điểm vào từng phần tử
        t = self.t_in; self.starts = []
        for e in self.elems:
            if e.delay is not None: t = self.t_in + e.delay
            self.starts.append(t); t += self.stagger
        self.t_end_in = max(self.starts) + 0.5
        if self.t_out is None: self.t_out = self.t_end_in + 1.4
        self.t_out = max(self.t_out, self.t_end_in + 1.2)            # đứng yên ≥ 1,2 s (Word.HOLD_MIN)
        self.built = (W, H)
    def frame(self, t, W, H):
        """RGBA của cả khối ở thời điểm t (đã bóng mềm), kèm vị trí đặt; None nếu khối chưa/đã hết."""
        self.build(W, H)
        if t < self.t_in or t > self.t_out + 0.3: return None
        cv = Image.new("RGBA", (self.cw, self.ch))
        if self.ring:
            cx, cy, rw, rh = self.ring_box; p = min(1, max(0, (t - self.t_in - 0.25) / 0.6))
            arc, pad = arc_img(int(rw), int(rh), self.pal["line"], max(4, int(self.elems[0].size * 0.05)), p, start=150, tilt=-8, double=True)
            cv.alpha_composite(arc, (int(cx - arc.width / 2), int(cy - arc.height / 2)))
        for i, (e, s) in enumerate(zip(self.elems, self.starts)):
            r = e.at(t - s, self.pal)
            if r is None: continue
            im, ox, oy = r; x, y = self.place[i]
            X, Y = int(x + ox), int(y + oy)
            src = im.crop((max(0, -X), max(0, -Y), im.width, im.height)); cv.alpha_composite(src, (max(0, X), max(0, Y)))
        # bóng mềm (thẻ chữ TRÊN cảnh → chỉ soft shadow, không glow)
        a = cv.getchannel("A"); sh = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        sm = a.filter(ImageFilter.GaussianBlur(max(4, self.cw // 90))).point(lambda v: int(v * 0.5))
        sh.putalpha(sm); full = Image.new("RGBA", cv.size); full.alpha_composite(sh, (0, max(3, self.cw // 160))); full.alpha_composite(cv)
        # chuyển động cả khối: đẩy chậm vào + ra
        s = self.fit * (1 + self.push * min(1, max(0, (t - self.t_in) / max(0.1, self.t_out - self.t_in))))
        alpha = 1.0
        if t > self.t_out:
            q = ease_in((t - self.t_out) / 0.3, 2)
            if self.out == "punch": s *= 1 - 0.10 * q
            alpha = 1 - q
        if s != 1: full = full.resize((max(1, int(full.width * s)), max(1, int(full.height * s))), Image.BICUBIC)
        full = _alpha(full, alpha)
        x = self.cx * W - full.width / 2; mg = self.m * s * 0.6; sx = W * 0.07
        x = min(max(x, sx - mg), W - sx + mg - full.width)        # dời vào trong nếu lệch mép
        return full, (int(x), int(self.cy * H - full.height / 2))
    def check(self, W, H, safe=0.06):
        """Soát: khối tràn vùng an toàn, dòng xếp tầng dính sát (bỏ qua sticker/vòng đè có chủ đích)."""
        self.build(W, H); errs = []
        fr = self.frame(self.t_end_in + 0.2, W, H)
        if fr:
            im, (x, y) = fr; bb = im.getchannel("A").getbbox()
            if bb and (x + bb[0] < W * safe or y + bb[1] < H * safe or x + bb[2] > W * (1 - safe) or y + bb[3] > H * (1 - safe)):
                errs.append(f"khối tràn vùng an toàn: {(x + bb[0], y + bb[1], x + bb[2], y + bb[3])}")
        rows = [(i, e) for i, e in enumerate(self.elems) if not isinstance(e, tag) and e.on is None]
        for (i, a), (j, b) in zip(rows, rows[1:]):
            ab, bb_ = a.box, b.box; ya = self.place[i][1] + ab[3]; yb = self.place[j][1] + bb_[1]
            if yb - ya < 0.2 * b.size: errs.append(f"'{a.text}' / '{b.text}' hở {yb - ya}px < {0.2 * b.size:.0f}px")
        return errs


# ---------- Xuất ----------
def _bg_img(bg, W, H):
    if bg is None: return None
    if isinstance(bg, tuple): return Image.new("RGBA", (W, H), bg + (255,))
    im = Image.open(bg).convert("RGBA"); s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))

def studio_bg(W, H):
    """Nền xem thử: xám than có quầng sáng giữa (như mẫu)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.55) / H) ** 2)
    v = (44 - 30 * np.clip(r / 0.75, 0, 1)).astype(np.uint8)
    return Image.fromarray(np.dstack([v, v, (v * 1.06).clip(0, 255).astype(np.uint8), np.full_like(v, 255)]), "RGBA")

def frame_at(cards, t, W, H, bg=None):
    cv = bg.copy() if bg is not None else Image.new("RGBA", (W, H))
    for c in cards:
        r = c.frame(t, W, H)
        if r: im, (x, y) = r; cv.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 else cv.paste(im, (x, y), im)
    return cv

def render(cards, out, W=1080, H=1920, fps=30, dur=None, bg=None):
    """out .mov → ProRes 4444 trong suốt (track CHỮ CapCut); .mp4 → xem thử (bg = None→nền studio, màu (r,g,b), hoặc đường dẫn ảnh)."""
    for c in cards: c.build(W, H)
    dur = dur or max(c.t_out + 0.35 for c in cards)
    alpha = str(out).lower().endswith(".mov")
    bgi = None if alpha else (_bg_img(bg, W, H) if bg is not None else studio_bg(W, H))
    if alpha:
        enc = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0"]
    else:
        enc = ["-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps),
                          "-i", "-", *enc, str(out)], stdin=subprocess.PIPE)
    for k in range(int(round(dur * fps))):
        p.stdin.write(frame_at(cards, k / fps, W, H, bgi).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError(f"ffmpeg lỗi khi xuất {out}")
    return out


# ---------- 8 kiểu khối (công thức rút từ mẫu, nội dung Auto365) ----------
def recipes(palette="auto365"):
    P = dict(palette=palette)
    return {
        "1_xep_tang_vong": Card([kick("KHÁCH NHÌN"), big("ĐÈN XE"), box("ngay lập tức", alt=True, face="serif", size=70),
                                 kick("TRƯỚC KHI"), big("LÊN ĐƯỜNG", size=170), script("đẹp hơn.", size=100)], ring=True, **P),
        "2_chu_khong_lo": Card([big("KHÔNG", size=300), tag("dán đúng", on=0, at="br"), box("PHIM TỐT"),
                                circle("phí tiền", face="serif", size=58)], maxw=0.70, **P),
        "3_so_dem": Card([kick("CHẶN TIA"), big("UV", size=230), tag("lên tới", on=1, at="tr", angle=6),
                          num(99, "%"), box("THÔNG SỐ HÃNG", alt=True, face="cond", size=46)], **P),
        "4_serif_logo": Card([circle("MỚI", face="cond", size=52), serif("Phim 3M", size=130), tag("dòng cao cấp", on=1, at="tl", angle=-5),
                              cond("CẢN NHIỆT", size=96), big("VƯỢT TRỘI", accent=True, underline=True)], **P),
        "5_luat_sticker": Card([circle("Luật #1", face="kick", size=56), box("PHIM RẺ", alt=True, size=150, angle=-3),
                                script("là", size=90, color=WHITE), box("MAU BONG!", size=130, angle=-2)], **P),
        "6_lao_ngang": Card([kick("ĐÈN YẾU", underline=True), big("ĐI ĐÊM", accent=True, anim="left"), big("NGUY HIỂM", anim="right"),
                             box("NÂNG CẤP NGAY", face="cond", size=54)], **P),
        "7_tap_chi": Card([space("CHỌN"), serif("Chất lượng", size=125), space("KHÔNG PHẢI"),
                           box("Giá rẻ", alt=False, face="serif", size=110, angle=-2)], **P),
        "8_cam_xuc": Card([cond("ĐỪNG CHỈ NHÌN", size=78), big("MÀU PHIM", accent=True, size=200),
                           tag("tối ≠ mát", on=1, at="tr", angle=5), cond("HÃY CẢM NHẬN", size=78), script("mát thật.", size=120)], **P),
    }


if __name__ == "__main__" and "--demo" in sys.argv:
    od = Path(sys.argv[sys.argv.index("--demo") + 1] if len(sys.argv) > sys.argv.index("--demo") + 1 else "typo_demo"); od.mkdir(parents=True, exist_ok=True)
    W, H = 1080, 1920
    for pal in ("auto365", "neon"):
        R = recipes(pal); tiles = []
        for name, c in R.items():
            errs = c.check(W, H); print(pal, name, "OK" if not errs else errs)
            tiles.append(frame_at([c], c.t_end_in + 0.3, W, H, studio_bg(W, H)).convert("RGB").resize((360, 640), Image.LANCZOS))
        sheet = Image.new("RGB", (360 * 4, 640 * 2))
        for k, im in enumerate(tiles): sheet.paste(im, ((k % 4) * 360, (k // 4) * 640))
        sheet.save(od / f"sheet_{pal}.jpg", quality=92); print("→", od / f"sheet_{pal}.jpg")
    # clip demo: 8 khối nối nhau, mỗi khối ~2,6 s
    R = recipes("auto365"); cards = []; t = 0.0
    for c in R.values():
        c.t_in = t; c.t_out = t + 2.2; c.built = None; cards.append(c); t += 2.6
    render(cards, od / "typo_demo_auto365.mp4", W, H, 30, dur=t)
    print("→", od / "typo_demo_auto365.mp4")
