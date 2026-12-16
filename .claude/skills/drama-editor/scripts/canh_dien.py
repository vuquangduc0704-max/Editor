"""Cảnh kịch tính KHÔNG CẦN CHỮ + hiệu ứng phủ (fx) theo nhịp cảm xúc. Cùng quy ước với canh.py: f(c, t, D, p, X)."""
import math, random
import skia
from ve import *
import canh
from dang import gesture, limb, palm, stand
from canh import TONES, GOLD, ROSE, NEVER, blur_layer, full, motes, room, sofa, vignette, cam, party, avatar, phone, hand, held, draw_heart, story_ui


# ---------- đồ vật nhỏ
def icon(c, k, x, y, s, t=0.0):
    with at(c, x, y, s):
        if k == "work":                                                      # cặp đi làm
            c.drawRRect(rr(-22, -50, 44, 30, 10), line("#6b4a34", 9)); c.drawRRect(rr(-52, -32, 104, 76, 14), fill("#a9713f")); c.drawRect(skia.Rect.MakeXYWH(-52, -2, 104, 8), fill("#7d4f2a")); c.drawRRect(rr(-10, -10, 20, 22, 5), fill(GOLD))
        elif k == "beer":
            with at(c, 0, 0, 1, math.sin(t * 4) * 8): c.drawRRect(rr(24, -22, 32, 46, 14), line("#fff3d6", 9)); c.drawRRect(rr(-34, -36, 62, 82, 12), fill("#ffbf3f")); c.drawRRect(rr(-40, -52, 74, 30, 15), fill("#fffdf4"))
        elif k == "game":
            c.drawRRect(rr(-58, -30, 116, 66, 32), fill("#f3f5ff")); c.drawLine(-42, 2, -18, 2, line("#5a628c", 9)); c.drawLine(-30, -10, -30, 14, line("#5a628c", 9)); c.drawCircle(26, 10, 7, fill(ROSE)); c.drawCircle(40, -6, 7, fill("#4fb3a5"))
        elif k == "heart": draw_heart(c, 0, 0, 42, ROSE)


def bowl(c, x, y, s, steam, t, col="#e9eef7"):
    with at(c, x, y, s):
        for i in range(3):
            if steam > .02: u = (t * .35 + i / 3) % 1; c.drawPath(path(("M", (i - 1) * 34, -30 - u * 60), ("C", (i - 1) * 34 + 22, -60 - u * 80, (i - 1) * 34 - 22, -90 - u * 90, (i - 1) * 34 + 6, -130 - u * 100)), line("#ffffff", 12, .38 * steam * math.sin(math.pi * u), 6))
        c.drawOval(skia.Rect.MakeLTRB(-92, -34, 92, 18), fill(mix("#f2b25c", "#8d7f86", 1 - steam))); c.drawPath(path(("M", -96, -10), ("C", -84, 76, 84, 76, 96, -10), ("C", 60, 22, -60, 22, -96, -10), "Z"), fill(col)); c.drawOval(skia.Rect.MakeLTRB(-96, -38, 96, 20), line(col, 9))


def tiny_bubble(c, x, y, s, col, rot=0, a=1.0, k=0):
    """Tin nhắn không chữ: chỉ vạch hoặc tim."""
    with at(c, x, y, s, rot, a):
        c.drawPath(path(("M", -50, 20), ("L", -74, 62), ("L", -14, 36), "Z"), fill(col)); c.drawRRect(rr(-90, -42, 180, 84, 38), fill(col))
        if k % 3 == 2: draw_heart(c, 0, 0, 22, "#ffffff")
        else: [c.drawRRect(rr(-58, -18 + j * 24, 116 - 44 * ((j + k) % 2), 11, 5), fill("#ffffff", .85)) for j in (0, 1)]


# ---------- cảnh
def clockwait(c, t, D, p, X):
    """Đợi cơm: đồng hồ kim quay, nắng trưa → đêm, tô đồ ăn nguội dần, ghế đối diện trống, điện thoại nằm im tới giây reply. spin = [bắt đầu, xong]"""
    a, b = p.get("spin", [.3, D * .7]); u = io(ramp(t, a, b - a)); sky = 1 - u; T = tuple(mix(i, j, sky * .75) for i, j in zip(TONES["cold"], TONES["day"])); L = X.look[p["who"]]; rp = ramp(t, p.get("reply", NEVER), .25)
    c.save(); px = cam(c, t, D, "push", .10); room(c, t, T, px, .9 * ramp(u, .75, .2), sky, 3); cx, cy = 285, 480; c.drawCircle(cx + 8, cy + 12, 196, fill("#000000", .3, 16)); c.drawCircle(cx, cy, 190, fill("#f4efe6")); c.drawCircle(cx, cy, 190, line(mix(T[2], "#000000", .3), 18))
    for i in range(12): m = math.radians(i * 30); c.drawLine(cx + math.sin(m) * 150, cy - math.cos(m) * 150, cx + math.sin(m) * (166), cy - math.cos(m) * 166, line("#4a4f6d", 9 if i % 3 == 0 else 5))
    h = lerp(12.08, 21.66, u); mh, mm = math.radians(h * 30), math.radians(h * 360); sp = 4 * u * (1 - u)
    if sp > .05: c.drawArc(skia.Rect.MakeLTRB(cx - 128, cy - 128, cx + 128, cy + 128), math.degrees(mm) - 90 - 130 * sp, 130 * sp, True, fill("#6f7bb5", .22 * sp))      # vệt kim phút quay nhanh
    c.drawLine(cx, cy, cx + math.sin(mh) * 88, cy - math.cos(mh) * 88, line("#2b2f4a", 15)); c.drawLine(cx, cy, cx + math.sin(mm) * 132, cy - math.cos(mm) * 132, line("#2b2f4a", 9)); c.drawCircle(cx, cy, 13, fill(ROSE))
    op, rd = X.mouth(p["who"], t); person(c, L, 545 + px, 800, 1.0, t, mood("normal", "sad", u), .1 + .25 * rp, .15 + .55 * u - .3 * rp + op * .08, 2 + 7 * u, op, rd, (.3, .3 + .5 * u), light=("#9cc4ff", .5 * rp, 0) if rp else (T[3], .25 * (1 - u), -1), dim=.10 * u)
    c.drawRect(skia.Rect.MakeLTRB(-500, 1190, W + 500, H + 500), fill(mix("#7a5348", T[1], .35))); c.drawRect(skia.Rect.MakeLTRB(-500, 1190, W + 500, 1212), fill(mix("#9a6d5c", T[1], .25))); c.drawOval(skia.Rect.MakeLTRB(360, 1236, 780, 1300), fill("#000000", .22, 12)); v = io(ramp(u, .45, .4)) * (1 - io(rp)); hx, hy = lerp(470, 655, v) + px, lerp(1262, 905, v)      # tay đặt trên bàn → chống cằm chờ
    limb(c, L, ((545 - 168 + px, 1130), (318 + px, 1290), (600 + px, 1272)), 84); palm(c, L, 596 + px, 1272, .66, 84, "flat"); limb(c, L, ((545 + 168 + px, 1130), (lerp(780, 800, v) + px, lerp(1300, 1330, v)), (hx, hy + 70 * v)), 84); palm(c, L, hx, hy + 66 * v, .70, lerp(-84, -14, v), "flat" if v < .5 else "fist"); bowl(c, 190, 1330, 1.1, 1 - u, t); bowl(c, 905, 1310, 1.0, 1 - u, t + 1, "#cfd8ea")
    with at(c, 560, 1392 + (math.sin(t * 60) * 5 if 0 < rp and t < p.get("reply", 0) + .5 else 0), 1, -8):
        if rp: glow(c, 0, 0, 330, "#8fb4ff", .8 * rp)
        c.drawRRect(rr(-105, -52, 210, 110, 22), fill("#15161f")); c.drawRRect(rr(-95, -43, 190, 92, 16), fill(mix("#0b0c14", "#a9c6ff", rp)))
        if rp: tiny_bubble(c, 0, 2, .55 * back(rp), "#4f7cff")
    motes(c, t, T[3], 14, .3); vignette(c, .35 + .25 * u); c.restore()


def spotlight(c, t, D, p, X):
    """Bị "hỏi cung": đèn đung đưa trong phòng tối, từng con mắt khổng lồ mở ra nhìn chằm chằm. eyes = [giây, giây, giây]"""
    who = p["who"]; c.save(); cam(c, t, D, "push", .12); full(c, vgrad(0, H, "#171a36", "#07080f")); E = p["eyes"]; pos = ((215, 430, 1.15, 0), (870, 380, 1.3, 1), (170, 900, .95, 2), (915, 880, 1.05, 3), (545, 215, 1.0, 4))
    for (x, y, s, i) in pos:
        t0 = E[min(i, len(E) - 1)] + max(0, i - len(E) + 1) * .12; o = back(ramp(t, t0, .22), 1.2) * (1 - blink(t + i, i + 3))
        if o <= .03: continue
        with at(c, x, y, s * 1.25):
            glow(c, 0, 0, 190, "#8f9dff", .30 * o); e = path(("M", -118, 0), ("C", -60, -84 * o, 60, -84 * o, 118, 0), ("C", 60, 74 * o, -60, 74 * o, -118, 0), "Z"); c.drawPath(e, fill("#e9edff")); c.save(); c.clipPath(e, skia.ClipOp.kIntersect, True); gx, gy = (540 - x) * .06, (760 - y) * .06
            c.drawCircle(gx, gy, 46, fill("#5b4bb5")); c.drawCircle(gx, gy, 23, fill("#0d0b1c")); c.drawCircle(gx - 14, gy - 14, 9, fill("#ffffff")); c.restore(); c.drawPath(e, line("#0d0b1c", 8))
    sw = math.sin(t * 2.6) * 11 * math.exp(-t * .12); op, rd = X.mouth(who, t); sd = X.side[who]
    c.save(); c.translate(W / 2, -260); c.rotate(sw); c.drawLine(0, 0, 0, 560, line("#050610", 9)); g = skia.GradientShader.MakeLinear([(0, 600), (0, 1900)], [rgb("#ffe2a8", .30), rgb("#ffe2a8", 0)]); c.drawPath(path(("M", -60, 600), ("L", 60, 600), ("L", 470, 1950), ("L", -470, 1950), "Z"), P(Shader=g, AntiAlias=True, BlendMode=skia.BlendMode.kScreen))
    c.drawPath(path(("M", -26, 540), ("L", 26, 540), ("L", 104, 612), ("L", -104, 612), "Z"), fill("#3b3f63")); glow(c, 0, 620, 220, "#fff0c2", .9); c.restore()
    person(c, X.look[who], W / 2, 800, 1.2, t, mood("frustrated", "confused", ramp(t, E[-1], .5)), math.sin(t * 2.2) * .5, op * .1, wob(t, 5) * 2, op, rd, (math.sin(t * 2.2), -.2), seed=2, shrug=.8 * math.sin(math.pi * ramp(t, E[0], 1.0)), light=("#ffe2a8", .34, 1 if sw < 0 else -1), dim=.16)
    with at(c, W / 2, 800, 1.2): gesture(c, X.look[who], "open", t, ramp(t, E[0] - .1, .4))
    c.restore(); vignette(c, .6)


def rift(c, t, D, p, X):
    """Nứt đôi: sàn và sofa tách làm hai, mỗi người trôi về một phía. open = giây bắt đầu nứt"""
    o = p.get("open", .15); u = out(ramp(t, o, .35)) * .45 + io(ramp(t, o + .3, max(.6, D - o - .4))) * .55; T = TONES["cold"]; c.save(); cam(c, t, D, "pull", .14); c.translate(0, -150); d = 135 * u
    if u > 0: full(c, vgrad(300, H, "#05060f", "#3a1230")); glow(c, W / 2, 1750, 700, ROSE, .45 * u)
    Z = [(W / 2 + (26 if i % 2 else -26) + wob(i * 3.1, i) * 22, -500 + i * 170) for i in range(19)]; a, b = X.pair
    for q, who in ((-1, a), (1, b)):
        c.save(); c.translate(q * d, abs(d) * .16); c.rotate(q * 2.6 * u); z = skia.Path(); z.moveTo(*Z[0]); [z.lineTo(*k) for k in Z[1:]]; z.lineTo(W / 2 + q * 1400, 2600); z.lineTo(W / 2 + q * 1400, -600); z.close(); c.save(); c.clipPath(z, skia.ClipOp.kIntersect, True); room(c, t, T, 0, .45 - .3 * u, 0); sofa(c, W / 2, 1400, 960, T); c.restore()
        if u > 0: e = skia.Path(); e.moveTo(*Z[0]); [e.lineTo(*k) for k in Z[1:]]; c.drawPath(e, line("#cfd9ff", 5, .7 * u))
        figure(c, X.look[who], W / 2 + q * 235, 1396, 1.42, t, q, seed=0 if q < 0 else 2, pose="cross", m=mood("frustrated", "disappointed", u), yaw=lerp(.2, .6, u), pitch=.4 * u, gaze=(.5, .4 * u)); c.restore()
    r = random.Random(9)
    for i in range(22): v = ramp(t, o + r.random() * .5, 1.3); c.drawRect(skia.Rect.MakeXYWH(W / 2 + r.uniform(-60, 60), r.uniform(300, 1500) + 620 * v * v, r.uniform(8, 24), r.uniform(8, 20)), fill("#8088b5", (1 - v) * (v > 0)))
    c.restore(); vignette(c, .55)


def teardrop(c, t, D, p, X):
    """Giọt nước mắt rơi xuống màn hình đang chiếu cuộc vui: gợn sóng, màu tắt dần. hit = giây chạm"""
    h = p.get("hit", .55); v = t - h; c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, H, "#1a1f40", "#080a16")); sat = 1 - .85 * ss(ramp(v, .1, .9)); m = .3 * (1 - sat)
    f = skia.ColorFilters.Matrix([m + sat, m, m, 0, 0, m, m + sat, m, 0, 0, m, m, m + sat, 0, 0, 0, 0, 0, 1, 0])
    c.saveLayer(None, P(ColorFilter=f)); phone(c, W / 2, 800, 1.2, lambda q: story_ui(q, t * .6, p, X, D * 2), -5 + (math.sin(v * 40) * 1.2 * math.exp(-v * 7) if v > 0 else 0), glowc="#ffa25e", g=.5 * sat); c.restore(); x, y = W / 2 + 40, 900
    if v < 0: yy = lerp(-160, y, (t / h) ** 2); c.drawPath(path(("M", x, yy - 58), ("C", x + 10, yy - 26, x + 30, yy - 6, x + 30, yy + 12), ("C", x + 30, yy + 50, x - 30, yy + 50, x - 30, yy + 12), ("C", x - 30, yy - 6, x - 10, yy - 26, x, yy - 58), "Z"), fill("#dff1ff", .92)); c.drawCircle(x - 9, yy + 14, 7, fill("#ffffff"))
    else:
        for i in range(4):
            k = ramp(v, i * .13, 1.1)
            if 0 < k < 1: rad = 330 * out(k); c.drawOval(skia.Rect.MakeLTRB(x - rad, y - rad * .8, x + rad, y + rad * .8), line("#e6f4ff", 9 * (1 - k) + 1, .8 * (1 - k)))
        for i in range(9):
            g = math.radians(200 + i * 17.5); k = ramp(v, 0, .55)
            if k < 1: c.drawCircle(x + math.cos(g) * 230 * k, y + math.sin(g) * 260 * k + 330 * k * k, 10 * (1 - k) + 2, fill("#dff1ff", 1 - k))
        c.drawOval(skia.Rect.MakeLTRB(x - 40, y - 26, x + 40, y + 26), fill("#dff1ff", .55)); c.drawOval(skia.Rect.MakeLTRB(x - 24, y - 17, x, y - 5), fill("#ffffff", .8))
    c.restore(); vignette(c, .65)


def flood(c, t, D, p, X):
    """Tin nhắn không chữ bay ào ào quanh người, đồng hồ quay tít, rồi TẤT CẢ rơi rụng ở giây calm: thứ cần không phải là số lượng."""
    k = p.get("calm", D * .6); f = ramp(t, k, .7); c.save(); cam(c, t, D, "push", .12); T = TONES["dark"]; room(c, t, T, 0, .25, 0, 9); cy = 760; a = 1 - f; r = random.Random(3)
    c.drawCircle(W / 2, cy, 430, line("#8f9dff", 10, .20 * a)); [c.drawLine(W / 2, cy, W / 2 + math.cos(t * s) * n, cy + math.sin(t * s) * n, line("#8f9dff", w, .24 * a)) for s, n, w in ((9, 400, 10), (1.6, 260, 17))]
    B = []
    for i in range(22):
        b0 = r.random() * .9; w = r.uniform(.9, 1.7) * (1 if i % 2 else -1); ph = r.random() * 6.28; rx, ry = r.uniform(330, 520), r.uniform(250, 560); v = back(ramp(t, b0 * .8, .3)); g = ph + w * t * (1 - f * .6); z = math.sin(g); e = ramp(t, k + r.random() * .25, .8); B.append((z, W / 2 + math.cos(g) * rx, cy + z * ry * .55 + (i % 7 - 3) * 95 + 1500 * e * e + (330 * max(0, 1 - abs(math.cos(g) * rx) / 300) if z > 0 else 0), v * (.62 + .22 * z), i, e))
    draw_b = lambda q: tiny_bubble(c, q[1], q[2], q[3], ("#4f7cff", "#e0697a", "#59628f")[q[4] % 3], math.sin(t * 3 + q[4]) * 8 + q[5] * 70, 1 - .5 * q[5], q[4])
    [draw_b(q) for q in B if q[0] < 0 and q[3] > .02]; op, rd = X.mouth(p["who"], t)
    person(c, X.look[p["who"]], W / 2, cy + 40, 1.3, t, mood("frustrated", "sad", f), .15 * math.sin(t), -.05 + op * .1 + .2 * f, 0, op, rd, (0, .1), tear=.6 * f, light=("#8fb4ff", .3 * a, 0)); [draw_b(q) for q in B if q[0] >= 0 and q[3] > .02]; c.restore(); vignette(c, .5 + .2 * f)


def day_sky(ph):
    """ph 0 = nửa đêm, .25 bình minh, .5 trưa, .75 hoàng hôn → (trên, dưới, độ sáng)"""
    K = [(0, "#0a0e26", "#222c58", 0), (.22, "#4a4a86", "#f0a07a", .4), (.32, "#6fb0e0", "#d4ecf7", 1), (.66, "#6fb0e0", "#e6eef0", 1), (.77, "#5b3f78", "#f2895f", .4), (.88, "#0f1433", "#2c3566", 0), (1, "#0a0e26", "#222c58", 0)]; ph %= 1
    for a, b in zip(K, K[1:]):
        if a[0] <= ph <= b[0]: u = ss((ph - a[0]) / (b[0] - a[0])); return mix(a[1], b[1], u), mix(a[2], b[2], u), lerp(a[3], b[3], u)


def rain(c, t, a, ground=1560, seed=1, n=150, shelter=None, x0=-500, x1=W + 500):
    """shelter = (tâm x, nửa rộng, y mép ô): dưới ô không có mưa."""
    if a <= .01: return
    r = random.Random(seed); p = line("#cfe0ff", 3.2, .42 * a)
    for i in range(int(n * a)):
        x = r.uniform(x0, x1); v = r.uniform(1700, 2500); L = r.uniform(46, 92); y = (r.random() * 2600 + v * t) % 2600 - 600; xx = x - y * .10
        end = min(y + L, ground)
        if shelter and abs(xx - shelter[0]) < shelter[1]: end = min(end, shelter[2])
        if y < end: c.drawLine(xx, y, xx - (end - y) * .10, end, p)
    for i in range(int(26 * a)):
        k = (t * 2.4 + r.random()) % 1; x = r.uniform(x0, x1)
        if not (shelter and abs(x - shelter[0]) < shelter[1]): c.drawOval(skia.Rect.MakeLTRB(x - 34 * k, ground + 12 - 8 * k, x + 34 * k, ground + 12 + 8 * k), line("#cfe0ff", 3, .5 * a * (1 - k)))


def bench(c, t, sky, v, lampk):
    """Ghế đá + đèn đường + phố xa. sky = (trên, dưới, sáng); v = độ ấm; lampk = đèn"""
    r = random.Random(5); x = -900; s = sky[2]
    while x < W + 900:
        w = r.uniform(90, 170); h = r.uniform(140, 460); c.drawRect(skia.Rect.MakeXYWH(x, 1560 - h, w + 2, h), fill(mix(mix("#141a3c", "#8f5868", v), "#93a9c4", s * .8)))
        for k in range(int(h // 70)):
            if r.random() < .5: c.drawRect(skia.Rect.MakeXYWH(x + r.uniform(12, w - 26), 1580 - h + k * 66, 14, 18), fill("#ffd58a", .7 * (1 - s)))
        x += w
    c.drawRect(skia.Rect.MakeLTRB(-1200, 1560, W + 1200, 3600), fill(mix(mix("#0b0f24", "#50334c", v), "#6f7f8c", s * .7))); lx = 130; pc = mix("#0b0f24", "#46506a", s); c.drawLine(lx, 1566, lx, 900, line(pc, 14)); c.drawLine(lx, 900, lx + 90, 880, line(pc, 12))
    if lampk > .02: glow(c, lx + 96, 900, 460, "#ffd08a", .7 * lampk); c.drawPath(path(("M", lx + 66, 896), ("L", lx + 130, 896), ("L", lx + 420, 1560), ("L", lx - 160, 1560), "Z"), P(Shader=skia.GradientShader.MakeLinear([(0, 896), (0, 1560)], [rgb("#ffd08a", .26 * lampk), rgb("#ffd08a", .03)]), AntiAlias=True))
    c.drawOval(skia.Rect.MakeXYWH(lx + 60, 878, 74, 26), fill(mix("#59617e", "#fff0cf", lampk))); c.drawOval(skia.Rect.MakeXYWH(W / 2 - 420, 1548, 840, 50), fill("#000000", .35, 16))
    for yy in (1180, 1250): c.drawRRect(rr(250, yy, 580, 40, 12), fill(mix("#7a5348", "#a77a62", s)))
    for x in (270, 784): c.drawRect(skia.Rect.MakeXYWH(x, 1180, 26, 386), fill("#2a1f2c"))
    c.drawRRect(rr(230, 1366, 620, 36, 12), fill(mix("#94665a", "#bf9078", s)))


def longwait(c, t, D, p, X):
    """CAO TRÀO "người phải chờ": ngày đêm trôi vùn vụt trên đầu, cô vẫn ngồi đó; cuối cùng dừng ở đêm mưa, máy lùi ra rất xa. cycles, stop (giây trời ngừng quay), rain_at"""
    st = p.get("stop", D * .55); n = p.get("cycles", 3); u = ramp(t, .15, st - .15); e = u * u * (3 - 2 * u); ph = .80 + n * e + .1 * e; sky = day_sky(ph); ra = ss(ramp(t, p.get("rain_at", st), .9)); z = lerp(1.42, .86, io(t / D)); L = X.look[p["who"]]
    c.save(); full(c, vgrad(0, 1500, sky[0], sky[1])); r = random.Random(2)
    for i in range(60): c.drawCircle(r.random() * W, r.random() * 1000, r.uniform(1, 3.4), fill("#ffffff", .7 * (1 - sky[2]) * (1 - ra)))
    c.translate(W / 2, 1150); c.scale(z, z); c.translate(-W / 2, -1330)
    for q, col, off in ((1, "#ffe08a", 0), (0, "#e8eeff", .5)):                # mặt trời, mặt trăng chạy vòng cung
        g = ((ph + off) % 1 - .5) * 2
        if abs(g) < .62: x = W / 2 + g * 1050; y = 420 + g * g * 1500; a = 1 - ra; glow(c, x, y, 360, col, .6 * a); c.drawCircle(x, y, 84 if q else 62, fill(col, a))
    for i in range(5):                                                       # mây trôi theo tốc độ thời gian, kéo đen khi mưa
        x = (i * 520 + ph * 2600 * (1 + i * .13)) % 2700 - 800; y = 560 + (i * 137 % 260); cc = mix(mix("#39427a", "#ffffff", sky[2]), "#2a2f4d", ra); [c.drawOval(skia.Rect.MakeXYWH(x + dx, y + dy, w, h), fill(cc, .55 + .3 * ra, 10)) for dx, dy, w, h in ((0, 30, 300, 90), (70, -20, 170, 120), (150, 10, 190, 100))]
    fl = (.35 if ra > .4 and math.sin(t * 31) > .86 else 1); bench(c, t, sky, 0, (1 - sky[2]) * fl); sink = ss(ramp(t, 0, D * .8))
    figure(c, L, 390, 1366, .92, t, 1, m=mood("normal", "sad", sink), pose="self" if ra > .35 else "phone" if sink < .75 else "lap", yaw=.25, pitch=.35 + .55 * sink, gaze=(.3, .6), lean=.5 * sink, light=("#9cc4ff", .22 * (1 - sink), 0)); rs = random.Random(8)
    for i in range(16):                                                      # lá rơi
        k = (t * rs.uniform(.35, .6) + rs.random()) % 1; x = rs.uniform(-200, W + 300) - k * 260; y = 700 + k * 860
        with at(c, x + math.sin(k * 9 + i) * 50, y, 1, k * 500 + i * 40): c.drawOval(skia.Rect.MakeLTRB(-16, -7, 16, 7), fill(("#e0935a", "#c96f52", "#d9b25f")[i % 3], .85 * (1 - ra)))
    rain(c, t, ra); c.restore(); vignette(c, .45 + .3 * ra)


def umbrella(c, t, D, p, X):
    """Trả cảnh chờ: đêm mưa, người kia chạy tới che ô; mưa thôi rơi trên cô rồi tạnh hẳn, trời ấm dần. comes, at (giây chạy vào), stop (giây tạnh)"""
    a = p.get("at", .3); go = out(ramp(t, a, 1.0)); cv = back(ramp(t, a + .85, .45), 1.1); v = ss(ramp(t, p.get("stop", D * .62), D * .3)); ra = 1 - v; sky = (mix("#0a0e26", "#5b4470", v), mix("#222c58", "#f0a07a", v), .25 * v); z = lerp(.92, 1.42, io(ramp(t, 0, D))); c.save(); full(c, vgrad(0, 1500, sky[0], sky[1]))
    c.translate(W / 2, 1120); c.scale(z, z); c.translate(-W / 2 - 10, -1330); glow(c, 780, 900, 900, "#ffb877", .55 * v); bench(c, t, sky, v, 1); L, M = X.look[p["who"]], X.look[p["comes"]]; op, rd = X.mouth(p["comes"], t); x = lerp(1350, 700, go); run_ = (1 - go) * abs(math.sin(t * 15)) * 34
    S = .92; tilt = 6 * cv; figure(c, L, 390, 1366, S, t, 1, pose="self" if cv < .5 else "lap", m=mood("sad", "calm", v), yaw=.25 + .4 * cv, pitch=lerp(.8, -.45, cv), gaze=(.5, lerp(.7, -.7, cv)), lean=.4 * (1 - cv)); rx = io(ramp(t, a + 1.5, .7))
    reach = (lerp(60, (x - 452) / S, rx), lerp(-60, 30 - 150 * .2, rx)); hipy = 1590 - S * 360                          # tay kia đặt lên vai cô
    reach = (reach[0], lerp(-70, (1150 - hipy) / S, rx)); hx, hy = x - 64 * S, hipy - 178 * S - abs(math.sin(t * 13)) * 22 * (1 - go) * S; ux, uy, w = lerp(x - 40, 560, cv), lerp(800, 792, cv) - run_ * .5, lerp(200, 345, cv)
    c.drawLine(hx - 4, hy + 46, ux, uy - 20, line("#e9e2d6", 10)); stand(c, M, x, 1590, S, t, -1, seed=2, pose="umbrella", walk=1 - ss(ramp(t, a + .55, .4)), lean=.9 * (1 - go) + .35 * rx, reach=reach, m=mood("regretful", "calm", v), yaw=.55, pitch=.35 + op * .1, op=op, rnd=rd, gaze=(.6, .5))
    c.drawPath(path(("M", ux - w, uy), ("C", ux - w, uy - w * .82, ux + w, uy - w * .82, ux + w, uy), ("Q", ux + w * .75, uy - 34, ux + w * .5, uy), ("Q", ux + w * .25, uy - 34, ux, uy), ("Q", ux - w * .25, uy - 34, ux - w * .5, uy), ("Q", ux - w * .75, uy - 34, ux - w, uy), "Z"), fill("#e0697a"))
    for k in (-.5, 0, .5): c.drawPath(path(("M", ux, uy - w * .61), ("Q", ux + k * w * 1.25, uy - w * .45, ux + k * w, uy)), line("#b94a60", 5))
    rain(c, t, ra, shelter=(ux, w, uy - w * .45))
    for i in range(18):                                                      # tạnh: đốm sáng bay lên
        k = (t * .3 + i / 18) % 1; c.drawCircle(120 + i * 53 % 900 + math.sin(t + i) * 20, 1540 - k * 800, 6, fill("#ffe2a0", .9 * v * math.sin(math.pi * k), 2))
    c.restore(); vignette(c, .6 - .25 * v)


def memory(c, t, D, p, X):
    """Vỡ lẽ: mặt người này, ba ký ức về người kia lần lượt hiện lên quanh đầu. panels = [{kind, p, at, t}]"""
    who = p["who"]; c.save(); cam(c, t, D, "push", .14); full(c, vgrad(0, H, "#2a2f5c", "#0d1024")); glow(c, W / 2, 900, 800, "#8f9dff", .22); op, rd = X.mouth(who, t); n = sum(t > q["at"] for q in p["panels"]); look = (0, (-.7, .7, 0)[max(0, n - 1)])[n > 0]
    person(c, X.look[who], W / 2, 1020, 1.35, t, mood("confused", "regretful", ramp(t, p["panels"][0]["at"], .8)), look * .5, -.15 + op * .1, 0, op, rd, (look, -.5), seed=2, tear=.4 * ss(ramp(t, D * .7, 1)), light=("#9cb4ff", .25, 0))
    for i, q in enumerate(p["panels"]):
        u = ramp(t, q["at"], .55)
        if u <= 0: continue
        x, y, ro, s = ((250, 400, -7, .40), (830, 430, 6, .40), (540, 330, 0, .44))[i % 3]; y += math.sin(t * 1.4 + i * 2) * 12 + (1 - out(u)) * 160
        with at(c, x, y, s * (.8 + .2 * back(u)), ro, cl(u * 1.5)):
            glow(c, 0, 0, 800, "#b9c8ff", .30); c.save(); c.clipRRect(rr(-430, -560, 860, 1120, 80), skia.ClipOp.kIntersect, True); c.translate(-W / 2, -850); canh.KINDS[q["kind"]](c, q.get("t", .5) + (t - q["at"]) * .7, q.get("D", 4), q["p"], X); c.restore(); c.drawRRect(rr(-430, -560, 860, 1120, 80), line("#e6ecff", 14, .9))
    c.restore(); vignette(c, .45)


# ---------- hiệu ứng phủ: fx = [{"k": tên, "at": giây, "dur": giây, …}]
def scribble(c, x, y, s, t):
    r = random.Random(int(t * 9)); q = skia.Path(); q.moveTo(x, y)
    for i in range(13): q.quadTo(x + r.uniform(-70, 70) * s, y + r.uniform(-46, 46) * s, x + r.uniform(-62, 62) * s, y + r.uniform(-38, 38) * s)
    c.drawPath(q, line("#ff6f7d", 8 * s))


def fx_under(c, t, F):
    """Biến đổi cả khung trước khi vẽ cảnh: rung, giật zoom, nhịp tim, nghiêng, rút màu."""
    for f in F:
        a, d, k = f.get("at", 0), f.get("dur", .5), f["k"]; v = t - a
        if k == "drain":
            s = lerp(1, f.get("to", .25), ss(ramp(t, a, d))); m = [.30 * (1 - s), .59 * (1 - s), .11 * (1 - s)]
            c.saveLayer(None, P(ColorFilter=skia.ColorFilters.Matrix([m[0] + s, m[1], m[2], 0, 0, m[0], m[1] + s, m[2], 0, 0, m[0], m[1], m[2] + s, 0, 0, 0, 0, 0, 1, 0])))
        if v < 0: continue
        c.translate(W / 2, H * .42)
        if k == "shake" and v < d: g = f.get("amp", 16) * (1 - v / d) ** 1.5; c.scale(1.03, 1.03); c.translate(math.sin(v * 71) * g, math.cos(v * 57) * g * .7); c.rotate(math.sin(v * 43) * g * .05)
        elif k == "punch": z = 1 + f.get("amp", .12) * math.exp(-v / max(.05, d)); c.scale(z, z)
        elif k == "beat" and v < d: w = v * f.get("bpm", 66) / 60 % 1; z = 1 + f.get("amp", .022) * (math.exp(-((w - .08) / .05) ** 2) + .6 * math.exp(-((w - .30) / .06) ** 2)); c.scale(z, z)
        elif k == "tilt": c.rotate(f.get("amp", 3) * ss(ramp(t, a, d))); z = 1 + abs(f.get("amp", 3)) * .018 * ss(ramp(t, a, d)); c.scale(z, z)
        c.translate(-W / 2, -H * .42)


def fx_over(c, t, F):
    for f in F:
        a, d, k = f.get("at", 0), f.get("dur", .5), f["k"]; v = t - a
        if v < 0: continue
        if k == "flash" and v < d: full(c, fill(f.get("col", "#ffffff"), f.get("amp", .7) * (1 - v / d) ** 2))
        elif k == "dark": full(c, fill("#04050c", f.get("amp", .6) * ss(v / d)))
        elif k == "close": r = lerp(1500, f.get("r", 420), io(ramp(v, 0, d))); x, y = f.get("x", 540), f.get("y", 800); full(c, P(Shader=skia.GradientShader.MakeRadial((x, y), r, [rgb("#04050c", 0), rgb("#04050c", .93 * ss(v / d))], [.55, 1]), AntiAlias=True))      # bóng tối khép lại quanh một người
        elif k == "beat" and v < d: w = v * f.get("bpm", 66) / 60 % 1; full(c, P(Shader=skia.GradientShader.MakeRadial((W / 2, H * .42), 1150, [rgb("#7a1230", 0), rgb("#7a1230", .5 * math.exp(-((w - .1) / .12) ** 2))], [.5, 1]), AntiAlias=True))
        elif k == "rain": rain(c, t, f.get("amp", .6), 2400, 7)
        elif k == "anger": u = back(ramp(t, a, .25)); scribble(c, f.get("x", 800), f.get("y", 420) - 10 * math.sin(t * 8), 1.1 * u, t) if v < d else None
        elif k == "lines" and v < d:                                          # vạch tốc độ dồn vào giữa
            r = random.Random(int(t * 15))
            for i in range(34): g = r.random() * 6.283; n = r.uniform(620, 820); x, y = math.cos(g), math.sin(g); c.drawPath(path(("M", 540 + x * n, 800 + y * n * 1.25), ("L", 540 + math.cos(g - .02) * 1700, 800 + math.sin(g - .02) * 1900), ("L", 540 + math.cos(g + .02) * 1700, 800 + math.sin(g + .02) * 1900), "Z"), fill("#ffffff", .16 * (1 - v / d)))
        elif k == "petals":
            r = random.Random(12)
            for i in range(f.get("n", 26)):
                u = (v * r.uniform(.10, .2) + r.random()) % 1; x = r.uniform(-100, W + 200) - u * 300 + math.sin(v * 1.5 + i) * 40; al = min(1, v / .8)
                if i % 4 == 0: draw_heart(c, x, H - u * (H + 100), r.uniform(12, 26), ROSE, .75 * al)
                else:
                    with at(c, x, -40 + u * (H + 80), r.uniform(.7, 1.3), v * 60 + i * 50): c.drawPath(path(("M", 0, -18), ("C", 20, -14, 16, 14, 0, 18), ("C", -14, 10, -14, -10, 0, -18), "Z"), fill(("#ffc2cf", "#ffdce0", "#ffb0a8")[i % 3], .85 * al))
        elif k == "rays":
            for i in range(7):
                g = math.radians(60 + i * 10 + math.sin(v * .4 + i) * 2); q = fill("#ffe2a8", .10 * min(1, v / d), 18); q.setBlendMode(skia.BlendMode.kScreen); c.drawPath(path(("M", -100, -200), ("L", -100 + math.cos(g - .05) * 2600, -200 + math.sin(g - .05) * 2600), ("L", -100 + math.cos(g + .05) * 2600, -200 + math.sin(g + .05) * 2600), "Z"), q)


canh.KINDS.update(clockwait=clockwait, spotlight=spotlight, rift=rift, teardrop=teardrop, flood=flood, longwait=longwait, umbrella=umbrella, memory=memory)
