"""Chữ keyword có "3M" → 1 hộp đỏ, logo 3M (ô trắng nhỏ) thay chữ 3M, animation đơn giản (anh chốt 01/12/2026 ở clip BMW:
nhiều hộp + nhiều effect bị lổm chổm trên CapCut PC). Dùng: import pill3m; pill3m.install(E)  (sau fxtext.install)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
LOGO_PATH = os.environ.get("LOGO_3M") or next((q for q in (os.path.join(os.getcwd(), "assets", "logo_3m.png"), "D:/Logo 3M.png") if os.path.exists(q)), "D:/Logo 3M.png")   # logo 3M anh nạp: D:/Logo 3M.png


def _ease(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3


def install(E):
    Base = E.Word
    LOGO = Image.open(LOGO_PATH).convert("RGBA"); LOGO = LOGO.crop(LOGO.getbbox())

    def pill(text, size, theme):
        path, col, ink, sw, *box = E.STYLES[theme]["k"]; f = ImageFont.truetype(str(path), size)
        if not box: box, col = [tuple(E.RED[:3])], (255, 255, 255)          # theme không có hộp (dark) → hộp đỏ chữ trắng
        cap = -f.getbbox("PPFGLOSHCRY", anchor="ls")[1]
        parts = [p.strip() for p in text.split("3M")]; segs = []
        for i, q in enumerate(parts):
            if i > 0: lh = int(cap * .78); segs.append(("l", lh, int(lh * LOGO.width / LOGO.height) + int(cap * .36)))
            if q: segs.append(("t", q, f.getlength(q)))
        gap = size * .24; padx, pady = int(size * .20), int(size * .14)
        wt = int(sum(x[2] for x in segs) + gap * (len(segs) - 1) + 2 * padx); ht = int(cap + 2 * pady); sh = max(6, int(18 * E.S))
        sm = Image.new("L", (wt + 2 * sh, ht + 2 * sh)); ImageDraw.Draw(sm).rounded_rectangle((sh, sh + 6 * E.S, sh + wt, sh + ht + 6 * E.S), int(size * .08), fill=110)
        im = Image.new("RGBA", sm.size, (0, 0, 0, 0)); im.putalpha(sm.filter(ImageFilter.GaussianBlur(8 * E.S)))
        d = ImageDraw.Draw(im); d.rounded_rectangle((sh, sh, sh + wt, sh + ht), int(size * .08), fill=box[0] + (255,))
        x = sh + padx; base = sh + pady + cap
        for k, v, w in segs:
            if k == "t": d.text((x, base), v, font=f, fill=col + (255,), anchor="ls")
            else:
                ty = sh + pady; d.rounded_rectangle((x, ty, x + w, ty + cap), int(size * .06), fill=(255, 255, 255, 255))
                lg = LOGO.resize((int(v * LOGO.width / LOGO.height), v), Image.LANCZOS)
                im.alpha_composite(lg, (int(x + (w - lg.width) / 2), int(ty + (cap - v) / 2))); d = ImageDraw.Draw(im)
            x += w + gap
        return im, sh, padx, pady, cap, wt, ht

    class Word(Base):
        def __init__(self, text, sty, size, t_in, t_out=99, slide=-1, theme="dark", pad=None):
            super().__init__(text, sty, size, t_in, t_out, slide, theme, pad)
            self.pill = None
            if sty == "k" and "3M" in text.split():
                im, sh, padx, pady, cap, wt, ht = pill(text, size, theme)
                self.pill, self.psh, self.ppadx, self.ppady, self.pcap = im, sh, padx, pady, cap
                self.adv = wt - 2 * padx; self.top, self.bot = -(cap + pady), pady; self.gh = cap
                self.img = im; self.off = (-padx - sh, -(cap + pady) - sh)

        def draw(self, canvas, t, x, y):
            if self.pill is None: return super().draw(canvas, t, x, y)
            if t < self.t_in or t > self.t_out + self.OUT: return
            p = _ease((t - self.t_in) / .30); q = _ease((t - self.t_out) / .35) if t > self.t_out else 0
            al = p * (1 - q); sc = .94 + .06 * p
            if al <= 0: return
            im = self.pill; w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc))
            m = im.resize((w, h), Image.BICUBIC) if sc < .999 else im
            if al < .999: m = m.copy(); m.putalpha(m.getchannel("A").point(lambda v: int(v * al)))
            X = int(x + self.off[0] + (im.width - w) / 2); Y = int(y + self.off[1] + (im.height - h) / 2 - 12 * E.S * q)
            cx0, cy0 = max(0, -X), max(0, -Y); cx1, cy1 = min(m.width, canvas.width - X), min(m.height, canvas.height - Y)
            if cx1 > cx0 and cy1 > cy0: canvas.alpha_composite(m.crop((cx0, cy0, cx1, cy1)), (X + cx0, Y + cy0))

    E.Word = Word
    return Word
