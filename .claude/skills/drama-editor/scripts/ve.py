"""Bộ vẽ vector cho Motion Storytelling (Skia, CPU): easing, chữ, ánh sáng, nhân vật biết biểu cảm + nhép miệng, điện thoại. Khung ảo 1080×1920."""
import math, random
import skia
from common import FONTS

W, H = 1080, 1920
P = skia.Paint; AA = dict(AntiAlias=True)


# ---------- chuyển động
def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def out(x): return 1 - (1 - cl(x)) ** 3
def io(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, k=1.6): x = cl(x) - 1; return 1 + (k + 1) * x ** 3 + k * x * x
def ramp(t, a, d): return cl((t - a) / max(d, 1e-6))
def lerp(a, b, u): return a + (b - a) * u
def wob(t, seed=0, f=1.0): return (math.sin(t * 1.3 * f + seed * 1.7) + .6 * math.sin(t * 2.1 * f + seed * 4.1) + .3 * math.sin(t * 3.7 * f + seed)) / 1.9


# ---------- màu, nét
def rgb(h, a=1.0): h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * cl(a)))
def mix(a, b, u):
    a, b = a.lstrip("#"), b.lstrip("#"); return "#" + "".join(f"{round(lerp(int(a[i:i + 2], 16), int(b[i:i + 2], 16), cl(u))):02x}" for i in (0, 2, 4))
def fill(col, a=1.0, blur=0, **k):
    p = P(Color=rgb(col, a), **AA, **k)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def line(col, w, a=1.0, blur=0):
    p = fill(col, a, blur); p.setStyle(P.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(P.kRound_Cap); p.setStrokeJoin(P.kRound_Join); return p
def vgrad(y0, y1, *cols, a=1.0): return P(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [rgb(c, a) for c in cols]), **AA)
def glow(c, x, y, r, col, a=.5, add=True):
    p = P(Shader=skia.GradientShader.MakeRadial((x, y), r, [rgb(col, a), rgb(col, a * .35), rgb(col, 0)], [0, .4, 1]), **AA)
    if add: p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)
def rr(x, y, w, h, r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
def path(*s):
    """('M',x,y) ('L',x,y) ('C',6 số) ('Q',4 số) 'Z'"""
    p = skia.Path()
    for q in s:
        if q == "Z": p.close()
        else: dict(M=p.moveTo, L=p.lineTo, C=p.cubicTo, Q=p.quadTo)[q[0]](*q[1:])
    return p


class at:
    """with at(c, x, y, s, rot): vẽ trong hệ toạ độ riêng"""
    def __init__(s, c, x=0, y=0, k=1.0, rot=0, alpha=None): s.c, s.a = c, (x, y, k, rot, alpha)
    def __enter__(s):
        x, y, k, r, al = s.a; s.n = s.c.save()
        if al is not None and al < .999: s.c.saveLayerAlpha(None, int(255 * cl(al)))
        s.c.translate(x, y); s.c.rotate(r); s.c.scale(*(k if isinstance(k, tuple) else (k, k)))
    def __exit__(s, *a): s.c.restoreToCount(s.n)


# ---------- chữ
_F = {}
def font(size, w="Bold"):
    if w not in _F: _F[w] = skia.Typeface.MakeFromFile(str(FONTS / f"BeVietnamPro-{w}.ttf"))
    f = skia.Font(_F[w], size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def tw(s, size, w="Bold"): return font(size, w).measureText(s)
def text(c, s, x, y, size, col="#ffffff", w="Bold", al="c", a=1.0, shadow=0):
    f = font(size, w); n = f.measureText(s); x -= n / 2 if al == "c" else n if al == "r" else 0
    if shadow: c.drawString(s, x, y + size * .04, f, fill("#000000", shadow * a, size * .16))
    c.drawString(s, x, y, f, fill(col, a)); return n
def wrap(s, size, width, w="Bold"):
    L = [""]
    for q in s.split():
        if L[-1] and tw(L[-1] + " " + q, size, w) > width: L.append(q)
        else: L[-1] = (L[-1] + " " + q).strip()
    if len(L) > 1 and len(L[-1].split()) == 1 and len(L[-2].split()) > 2: a = L[-2].split(); L[-2] = " ".join(a[:-1]); L[-1] = a[-1] + " " + L[-1]
    return L


# ---------- nhân vật
LOOK = {
    "female": dict(skin="#f2c3a2", shade="#d9967a", hair="#2b1d2b", shine="#5b3b55", top="#f1e4cf", top2="#d8c3a5", inner="#ffffff", lip="#c65a5d", long=True),
    "male": dict(skin="#e6b08a", shade="#c38362", hair="#1d1f2c", shine="#3f4763", top="#3f7f8c", top2="#2c5e6b", inner="#e8eef0", lip="#a95a50", long=False)}
MOOD = {  # brow: + = đầu mày nhướng lên (buồn), − = chau mày (giận); up: nhướng cả mày; lid: sụp mi; smile
    "normal": (0, 0, .08, .05), "happy": (.1, .35, .12, .8), "confused": (.35, .5, 0, -.15), "frustrated": (-.75, -.1, .12, -.45), "angry": (-1, -.25, .1, -.6),
    "disappointed": (.6, -.05, .28, -.5), "sad": (1, .15, .3, -.6), "regretful": (.8, 0, .36, -.35), "calm": (.15, .1, .15, .3), "silent": (.45, -.05, .34, -.25)}


def mood(a, b=None, u=1.0):
    A = MOOD[a]; return A if b is None else tuple(lerp(x, y, ss(u)) for x, y in zip(A, MOOD[b]))


def blink(t, seed=0):
    """Chớp mắt không đều: ~ mỗi 2,6–4,4 s."""
    k = 0; s = .9 + seed * .7; r = random.Random(seed * 77 + 5)
    while s < t + .2: k = max(k, 1 - abs(t - s) / .085); s += r.uniform(2.6, 4.4)
    return cl(k)


def eye(c, L, x, y, k, side, m, gaze, bl, wet):
    brow, up, lid, _ = m; o = cl(1 - lid - bl * (1 - lid)); w = 25 * k; h = 21 * o
    outer = side; p = path(("M", x - w, y + 2), ("C", x - w * .55, y - h * 1.15, x + w * .55, y - h * 1.15, x + w, y + 2), ("C", x + w * .5, y + 13 * min(1, o * 1.6), x - w * .5, y + 13 * min(1, o * 1.6), x - w, y + 2), "Z")
    if o > .08:
        c.drawPath(p, fill("#fffaf5")); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); ix, iy = x + gaze[0] * 10 * k, y - 1 + gaze[1] * 7
        c.drawOval(skia.Rect.MakeLTRB(ix - 14 * k, iy - 15, ix + 14 * k, iy + 15), fill("#3b2523")); c.drawOval(skia.Rect.MakeLTRB(ix - 7 * k, iy - 8, ix + 7 * k, iy + 8), fill("#140c10"))
        c.drawCircle(ix - 5 * k, iy - 6, 4.2, fill("#ffffff", .95)); c.drawCircle(ix + 5 * k, iy + 5, 2.2, fill("#ffffff", .5)); c.drawRect(skia.Rect.MakeLTRB(x - 40, y - 30, x + 40, y - h * .5), fill(L["shade"], .28, 4))
        if wet: c.drawOval(skia.Rect.MakeLTRB(x - w, y + 4, x + w, y + 15), fill("#cfeaff", .85 * wet))
        c.restore()
    lidp = path(("M", x - w * 1.04, y + 3), ("C", x - w * .55, y - h * 1.2, x + w * .55, y - h * 1.2, x + w * 1.04, y + 3)); c.drawPath(lidp, line(L["hair"], 5.5 if L["long"] else 4.6))
    if L["long"]: c.drawLine(x + outer * w * .98, y + 2, x + outer * (w + 9 * k), y - 6 - 3 * o, line(L["hair"], 4.2))
    if o > .3: c.drawPath(path(("M", x - w * .8, y - h - 5), ("Q", x, y - h * 1.2 - 8, x + w * .8, y - h - 5)), line(L["shade"], 2.6, .7))
    # mày: đầu trong / đầu ngoài
    by = y - 43 - up * 13 + lid * 6; inn = -outer; yi, yo = by - brow * 12, by + brow * 6 + 2; mid = by - 8
    c.drawPath(path(("M", x + inn * 24 * k, yi), ("Q", x + outer * 4 * k, mid - (4 if brow > -.2 else -2), x + outer * 31 * k, yo)), line(L["hair"], 7 if L["long"] else 9.5, .95))


def mouth(c, L, x, y, k, op, smile, rnd):
    w = (27 + 7 * max(0, smile) - 9 * rnd) * k; cv = smile * 11
    if op < .07:
        c.drawPath(path(("M", x - w, y - cv * .55), ("Q", x, y + cv * .9, x + w, y - cv * .55)), line("#7d3436", 4.6)); c.drawPath(path(("M", x - w * .4, y + 11 + cv * .3), ("Q", x, y + 14 + cv * .4, x + w * .4, y + 11 + cv * .3)), line(L["shade"], 3.2, .65)); return
    h = 5 + 25 * op; p = path(("M", x - w, y - cv * .45), ("C", x - w * .5, y - h * .42, x + w * .5, y - h * .42, x + w, y - cv * .45), ("C", x + w * .66, y + h * 1.05, x - w * .66, y + h * 1.05, x - w, y - cv * .45), "Z")
    c.drawPath(p, fill("#5a1f28")); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(x - w, y - h, x + w, y - h * .12), fill("#fff7f0")); c.drawOval(skia.Rect.MakeLTRB(x - w * .6, y + h * .38, x + w * .6, y + h * 1.4), fill("#d9737a")); c.restore(); c.drawPath(p, line(L["lip"], 4))


def person(c, L, x, y, s=1.0, t=0.0, m=MOOD["normal"], yaw=0.0, pitch=0.0, tilt=0.0, op=0.0, rnd=0.0, gaze=(0, 0), tear=0.0, seed=0, back_view=False, light=None, body=True, shrug=0.0, dim=0.0):
    """(x, y) = giữa hai mắt; s = 1 → đầu cao ~330 px. light = (màu, cường độ, phía −1/1/0 = hắt từ dưới). dim = chìm vào tối."""
    F = L["long"]; br = math.sin(t * 1.9 + seed) * 3; hw = 104 if F else 112; sh = 196 if F else 246; sway = wob(t, seed, .8) * 5
    with at(c, x, y, s):
        bounds = skia.Rect.MakeLTRB(-420, -330, 420, 1500); c.saveLayer(bounds)
        hx, hy = yaw * 12, pitch * 10
        def hairback():
            if not F: return
            c.drawPath(path(("M", 0, -172), ("C", -165, -172, -160, 40, -148, 150), ("C", -142, 240, -172 + sway, 300, -138 + sway, 372), ("C", -70, 402 + sway, 70, 402 - sway, 138 + sway, 368), ("C", 172 + sway, 300, 142, 240, 148, 150), ("C", 160, 40, 165, -172, 0, -172), "Z"), fill(mix(L["hair"], "#000000", .2)))
        with at(c, hx, hy, 1, tilt): 
            if not back_view: hairback()
        if not body: c.drawRect(skia.Rect.MakeLTRB(-42, 90, 42, 215), fill(mix(L["skin"], L["shade"], .75)))
        if body:
            o = br - shrug * 26
            c.drawPath(path(("M", -44, 90), ("L", -50, 235), ("L", 50, 235), ("L", 44, 90), "Z"), fill(mix(L["skin"], L["shade"], .75)))
            tor = path(("M", -52, 206 + o), ("C", -100, 226 + o, -sh + 30, 236 + o, -sh, 296 + o), ("C", -sh - 34, 380 + o, -sh - 44, 640, -sh - 50, 1500), ("L", sh + 50, 1500), ("C", sh + 44, 640, sh + 34, 380 + o, sh, 296 + o), ("C", sh - 30, 236 + o, 100, 226 + o, 52, 206 + o), "Z")
            c.drawPath(tor, fill(L["top"])); c.save(); c.clipPath(tor, skia.ClipOp.kIntersect, True)
            if not back_view:
                if F:      # áo khoác len hở cổ + áo trong
                    c.drawPath(path(("M", -58, 196 + o), ("C", -56, 330, -30, 480, -26, 1500), ("L", 26, 1500), ("C", 30, 480, 56, 330, 58, 196 + o), "Z"), fill(L["inner"])); c.drawPath(path(("M", -48, 196), ("Q", 0, 300 + o, 48, 196), "Z"), fill(L["skin"]))
                    for q in (-1, 1): c.drawPath(path(("M", q * 60, 200 + o), ("C", q * 58, 330, q * 32, 480, q * 28, 1500)), line(L["top2"], 15))
                else:      # sơ mi mở cổ
                    c.drawPath(path(("M", -40, 200), ("L", 0, 322 + o), ("L", 40, 200), "Z"), fill(L["skin"])); c.drawLine(0, 322 + o, 0, 1500, line(L["top2"], 5))
                    for q in (-1, 1): c.drawPath(path(("M", q * 44, 196 + o), ("L", q * 92, 226 + o), ("L", q * 58, 312 + o), ("L", 0, 318 + o), "Z"), fill(mix(L["top"], "#ffffff", .1)))
                    for k in range(5): c.drawCircle(0, 372 + k * 86 + o, 6, fill(L["inner"], .85))
            for q in (-1, 1): c.drawPath(path(("M", q * (sh - 46), 420 + o), ("C", q * (sh - 30), 560, q * (sh - 34), 800, q * (sh - 30), 1500)), line(L["top2"], 6, .8))
            c.drawPath(path(("M", sh + 60, 200), ("C", sh - 60, 420, sh - 70, 800, sh - 70, 1500), ("L", sh + 80, 1500), "Z"), fill(L["top2"], .45, 18)); c.restore()
            if not back_view: c.save(); c.clipRect(skia.Rect.MakeLTRB(-48, 130, 48, 222), skia.ClipOp.kIntersect, True); c.drawOval(skia.Rect.MakeLTRB(-86, 60, 86, 186), fill(L["shade"], .75, 6)); c.restore()
        with at(c, hx, hy, 1, tilt):
            if back_view:
                if F: hairback(); c.drawPath(path(("M", -120, 60), ("C", -150, -190, 150, -190, 120, 60), ("L", 128, 300), ("L", -128, 300), "Z"), fill(L["hair"])); [c.drawPath(path(("M", q * 40, -120), ("C", q * 80, 0, q * 70, 160, q * 84 + sway, 350)), line(L["shine"], 5, .45)) for q in (-1, .1, 1)]
                else:
                    [c.drawOval(skia.Rect.MakeLTRB(q * 112 - 18, -14, q * 112 + 18, 52), fill(L["skin"])) for q in (-1, 1)]; c.drawPath(path(("M", -108, -20), ("C", -108, 110, -60, 130, 0, 130), ("C", 60, 130, 108, 110, 108, -20), "Z"), fill(L["skin"]))
                    c.drawPath(path(("M", -114, 30), ("C", -140, -100, -100, -190, 0, -192), ("C", 100, -190, 140, -100, 114, 30), ("C", 90, 92, -90, 92, -114, 30), "Z"), fill(L["hair"]))
            else:
                fx = yaw * 34; fy = pitch * 22; ch = 138 if F else 150; cw = 34 if F else 52
                for q in (-1, 1):                                           # tai: bên xa khuất dần
                    if q * yaw < .55 and not F: ex = q * hw - yaw * 16; c.drawOval(skia.Rect.MakeLTRB(ex - 18, -18, ex + 18, 46), fill(L["skin"])); c.drawOval(skia.Rect.MakeLTRB(ex - 8, -4, ex + 8, 30), fill(L["shade"], .6))
                face = path(("M", -hw, -40), ("C", -hw - 4, 40, -hw + 12, 96, -cw + yaw * 14, ch - 12), ("C", -cw * .5 + yaw * 14, ch + 4, cw * .5 + yaw * 14, ch + 4, cw + yaw * 14, ch - 12), ("C", hw - 12, 96, hw + 4, 40, hw, -40), ("C", hw, -190, -hw, -190, -hw, -40), "Z")
                c.drawPath(face, fill(L["skin"])); c.save(); c.clipPath(face, skia.ClipOp.kIntersect, True)
                sd = -1 if yaw > 0 else 1; c.drawPath(path(("M", sd * 150, -200), ("C", sd * 70, -60, sd * 92, 60, sd * 20, 190), ("L", sd * 170, 190), "Z"), fill(L["shade"], .42, 14)); c.drawRect(skia.Rect.MakeLTRB(-130, -190, 130, -78), fill(L["shade"], .45, 16))
                for q in (-1, 1): c.drawOval(skia.Rect.MakeLTRB(fx + q * 62 - 30, 42 + fy, fx + q * 62 + 30, 74 + fy), fill("#ec7f78", .34 if F else .16, 11))
                bl = blink(t, seed)
                for q in (-1, 1): eye(c, L, fx + q * 47 * (1 - .22 * max(0, q * yaw)), 4 + fy, 1 - .3 * max(0, q * yaw), q, m, gaze, bl, tear)
                nx = fx * 1.28; c.drawPath(path(("M", nx + (yaw or .3) * 12, 18 + fy), ("Q", nx + (18 if yaw >= 0 else -18), 50 + fy, nx + (2 if yaw >= 0 else -2), 54 + fy)), line(L["shade"], 4.6, .95))
                mouth(c, L, fx * 1.12, 90 + fy + op * 3, 1 - .12 * abs(yaw), op, m[3], rnd)
                if tear > .25:
                    u = ((t * .42 + seed * .3) % 1.0); q = 1 if yaw < 0 else -1; ty = 26 + fy + io(u) * 96; tx = fx + q * 50
                    c.drawLine(tx, 24 + fy, tx + q * 2, ty, line("#dff3ff", 5, .45 * tear)); c.drawCircle(tx + q * 2, ty, 7, fill("#e9f7ff", .95 * tear * (1 - ramp(u, .86, .14))))
                c.restore()
                if F:
                    px = 26 + yaw * 30
                    for q in (-1, 1):
                        e = 128 * q; c.drawPath(path(("M", px - q * 6, -160), ("C", q * 70 + px * .5, -186, e * 1.2, -120, e * 1.04, 10), ("C", e * 1.06, 90, e * 1.18 + sway, 170, e * 1.08 + sway, 250), ("C", e * .86 + sway, 190, e * .92, 90, e * .80 + yaw * 8, 20), ("C", e * .80, -44, px + q * 52, -62, px + q * 4, -118), ("L", px - q * 6, -160), "Z"), fill(L["hair"]))
                        c.drawPath(path(("M", px + q * 34, -134), ("C", e * .86, -120, e * 1.03, -60, e * .98, 6)), line(L["shine"], 7, .6))
                else:
                    d = yaw * 16; c.drawPath(path(("M", -hw - 4, 4), ("C", -hw - 26, -70, -126, -170, -40, -196), ("C", 10, -216, 96, -206, 122, -130), ("C", 136, -80, hw + 12, -40, hw + 4, 4), ("C", hw - 6, -22, hw - 8, -50, 82 + d, -78), ("C", 50 + d, -96, 10 + d, -62, -34 + d, -88), ("C", -62 + d, -80, -hw + 10, -50, -hw - 4, 4), "Z"), fill(L["hair"]))
                    for k in (0, 1): c.drawPath(path(("M", -70 + k * 52 + d, -112 - k * 6), ("C", -50 + k * 50, -168, 10 + k * 46, -180, 56 + k * 22, -160)), line(L["shine"], 6, .55))
        # ánh sáng môi trường: chỉ ăn vào hình người
        if dim: p = fill("#0c1030", dim); p.setBlendMode(skia.BlendMode.kSrcATop); c.drawRect(bounds, p)
        if light:
            col, k, sd = light; g = skia.GradientShader.MakeRadial((sd * 230, 420 if sd == 0 else -60), 620 if sd == 0 else 420, [rgb(col, k), rgb(col, 0)]); p = P(Shader=g, **AA); p.setBlendMode(skia.BlendMode.kSrcATop); c.drawRect(bounds, p)
        c.restore()


def hand(c, L, x, y, s=1.0, rot=0, flip=1, sleeve=True):
    """Bàn tay cầm điện thoại nhìn từ trước: 4 ngón vòng sang mép máy."""
    with at(c, x, y, (s * flip, s), rot):
        if sleeve: c.drawPath(path(("M", 40, 150), ("L", 190, 120), ("L", 420, 1300), ("L", 170, 1340), "Z"), fill(L["top"])); c.drawLine(44, 152, 190, 122, line(L["top2"], 22))
        c.drawPath(path(("M", 10, -60), ("C", 70, -110, 150, -40, 172, 130), ("L", 52, 158), ("C", 10, 110, -10, 20, 10, -60), "Z"), fill(mix(L["skin"], L["shade"], .35)))
        for k in range(4): yy = -96 + k * 50; c.drawRRect(rr(-34 + k * 3, yy, 104, 42, 21), fill(L["skin"])); c.drawLine(-12 + k * 3, yy + 42, 58, yy + 42, line(L["shade"], 3, .7)); c.drawRRect(rr(-30 + k * 3, yy + 10, 24, 21, 9), fill("#ffe3d6", .8))


def figure(c, L, x, y, s=1.0, t=0.0, face=1, seed=0, phone=0.0, lean=0.0, hug=0.0, legs=1.0, pose=None, **k):
    """Người ngồi cả dáng (cảnh rộng), vẽ bằng dang.sit. yaw/gaze: + = nhìn về phía trước mặt mình. Ôm thì dùng cảnh `hug`."""
    import dang
    dang.sit(c, L, x, y, s, t, face, seed, pose or ("phone" if phone else "lap"), lean, legs, **k)


# ---------- điện thoại
def phone(c, x, y, s, content, rot=0, lit=1.0, glowc="#8fb4ff", g=.35):
    """Màn hình 560×1150, gốc (0,0) ở góc trên trái màn. content(c) vẽ bên trong."""
    if g * lit: glow(c, x, y, 900 * s, glowc, g * lit)
    with at(c, x, y, s, rot):
        c.drawRRect(rr(-300, -580, 600, 1200, 84), fill("#000000", .5, 40)); c.drawRRect(rr(-302, -597, 604, 1194, 84), fill("#2d2f3d")); c.drawRRect(rr(-294, -589, 588, 1178, 78), fill("#0a0b11"))
        c.save(); c.clipRRect(rr(-280, -575, 560, 1150, 64), skia.ClipOp.kIntersect, True); c.translate(-280, -575); content(c)
        if lit < 1: c.drawRect(skia.Rect.MakeWH(560, 1150), fill("#05060a", 1 - lit))
        c.drawRRect(rr(205, 18, 150, 40, 20), fill("#05060a")); c.restore()


def avatar(c, L, x, y, r, ring=0, t=0, bg="#8db5bd"):
    if ring: p = line("#ff5f7e", r * .13 * 1.0, ring); p.setShader(skia.GradientShader.MakeSweep(x, y, [rgb("#ffb35c", ring), rgb("#ff4f79", ring), rgb("#9b5cff", ring), rgb("#ffb35c", ring)])); c.drawCircle(x, y, r * 1.2, p)
    c.save(); q = skia.Path(); q.addCircle(x, y, r); c.clipPath(q, skia.ClipOp.kIntersect, True); c.drawCircle(x, y, r, fill(bg)); person(c, L, x, y + r * .05, r / 190, t, MOOD["happy"]); c.restore()
