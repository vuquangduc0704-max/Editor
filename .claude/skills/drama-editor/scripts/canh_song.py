"""Cảnh cho tập 6–10 (chia tay để thử lòng, gánh nặng trong đầu, đùa quá trớn, mật khẩu, ước mơ). Không dùng chữ. Cùng quy ước: f(c, t, D, p, X)."""
import math, random
import skia
from ve import *
import canh
from canh import TONES, GOLD, ROSE, NEVER, full, motes, room, sofa, vignette, cam, draw_heart, held, lamp
from canh_dien import tiny_bubble, day_sky, bowl, rain, icon
from canh_doi import EXTRA, mute, say, spot, sym, bench_city, private_ui, lock_icon
from dang import sit, stand, palm, limb


def box(a, b, c, d): return skia.Rect.MakeLTRB(a, b, c, d)


def sy(c, k, x, y, s=1.0, t=0.0, rot=0):
    """Biểu tượng thêm: shirt water bolt cart calendar plane camera pin call star dish trash; còn lại dùng sym."""
    with at(c, x, y, s, rot):
        if k == "shirt": c.drawPath(path(("M", -20, -42), ("Q", 0, -26, 20, -42), ("L", 58, -18), ("L", 42, 10), ("L", 30, 2), ("L", 30, 48), ("L", -30, 48), ("L", -30, 2), ("L", -42, 10), ("L", -58, -18), "Z"), fill("#5b8def")); c.drawLine(0, -30, 0, 44, line("#3f6bc4", 4))
        elif k == "water": c.drawRRect(rr(-13, -56, 26, 20, 5), fill("#3f6bc4")); c.drawRRect(rr(-28, -40, 56, 96, 16), fill("#a9dcf5")); c.drawRRect(rr(-28, 28, 56, 28, 12), fill("#4aa3d8")); c.drawRect(box(-28, -8, 28, 12), fill("#ffffff", .8))
        elif k == "bolt": c.drawRRect(rr(-40, -52, 80, 104, 8), fill("#fffaf0")); c.drawPath(path(("M", 10, -40), ("L", -22, 8), ("L", -2, 8), ("L", -10, 42), ("L", 24, -8), ("L", 4, -8), "Z"), fill("#f2a13b"))
        elif k == "cart": c.drawPath(path(("M", -58, -38), ("L", -38, -38), ("L", -20, 22), ("L", 40, 22)), line("#5a628c", 8)); c.drawCircle(4, -36, 14, fill("#e2552f")); c.drawCircle(28, -36, 12, fill("#8ccf7e")); c.drawPath(path(("M", -34, -26), ("L", 54, -26), ("L", 40, 10), ("L", -24, 10), "Z"), fill("#4fb3a5")); [c.drawCircle(q, 40, 9, fill("#5a628c")) for q in (-14, 32)]
        elif k == "calendar": c.drawRRect(rr(-46, -44, 92, 94, 10), fill("#e8e6ee")); c.drawRRect(rr(-46, -44, 92, 28, 10), fill(ROSE)); [c.drawRRect(rr(-34 + i % 4 * 18, -6 + i // 4 * 18, 12, 12, 3), fill("#b3afc2")) for i in range(12)]; draw_heart(c, 8, 18, 14, ROSE)
        elif k == "plane":
            c.rotate(-28); c.drawPath(path(("M", -56, -8), ("L", 36, -10), ("Q", 64, 0, 36, 10), ("L", -56, 8), "Z"), fill("#7f9cc4"))
            for q, col in ((-1, "#9db6d8"), (1, "#5f7fae")): c.drawPath(path(("M", 8, q * 8), ("L", -22, q * 50), ("L", -36, q * 50), ("L", -18, q * 8), "Z"), fill(col))
            c.drawPath(path(("M", -44, -6), ("L", -62, -28), ("L", -68, -28), ("L", -60, -4), "Z"), fill("#5f7fae"))
        elif k == "camera": c.drawRRect(rr(-52, -28, 104, 72, 14), fill("#3b3f63")); c.drawRRect(rr(-20, -42, 40, 20, 6), fill("#3b3f63")); c.drawCircle(0, 8, 26, fill("#e6ecff")); c.drawCircle(0, 8, 17, fill("#5b8def"))
        elif k == "pin": c.drawPath(path(("M", 0, 56), ("C", -18, 20, -42, 6, -42, -18), ("C", -42, -64, 42, -64, 42, -18), ("C", 42, 6, 18, 20, 0, 56), "Z"), fill(ROSE)); c.drawCircle(0, -18, 16, fill("#ffffff"))
        elif k == "call": c.rotate(-40); c.drawPath(path(("M", -42, -8), ("Q", 0, 40, 42, -8)), line("#4fb3a5", 22)); [c.drawRRect(rr(q * 42 - 17, -30, 34, 34, 10), fill("#4fb3a5")) for q in (-1, 1)]; c.rotate(40); [c.drawArc(box(-2 - i * 14, -50 - i * 14, 38 + i * 14, -10 + i * 14), -80, 70, False, line("#4fb3a5", 6)) for i in (0, 1)]
        elif k == "star": c.drawPath(path(*[("L" if i else "M", math.sin(i * math.pi / 5) * (24 if i % 2 else 54), -math.cos(i * math.pi / 5) * (24 if i % 2 else 54)) for i in range(10)], "Z"), fill(GOLD))
        elif k == "dish": [c.drawOval(box(-50, 20 - i * 18, 50, 46 - i * 18), fill(("#b9c6de", "#8fa6c4")[i % 2])) for i in range(4)]
        elif k == "trash": c.drawPath(path(("M", -10, -40), ("C", -60, -20, -60, 50, 0, 50), ("C", 60, 50, 60, -20, 10, -40), "Z"), fill("#4a4f6d")); c.drawPath(path(("M", -16, -50), ("L", 0, -36), ("L", 16, -50)), line("#e0697a", 9))
        else: sym(c, k, 0, 0, 1, t)


def chip(c, k, x, y, s, t): glow(c, x, y, 150 * s, "#b9c8ff", .3); c.drawCircle(x, y, 82 * s, fill("#ffffff", .96)); sy(c, k, x, y + 2, 1.02 * s, t)


def basket(c, x, y, s=1.0):
    with at(c, x, y, s):
        for i, col in enumerate(("#e0697a", "#5b8def", "#f2d06b", "#8ccf7e", "#f4efe6")): c.drawOval(box(-104 + i * 38, -134 - (i % 2) * 22, -30 + i * 38, -60), fill(col))
        c.drawPath(path(("M", -120, -90), ("L", 120, -90), ("L", 96, 0), ("L", -96, 0), "Z"), fill("#d9b184")); [c.drawLine(-108 + i * 4, -66 + i * 22, 108 - i * 4, -66 + i * 22, line("#b98c5c", 6)) for i in range(3)]; c.drawRRect(rr(-130, -102, 260, 24, 12), fill("#c99b68"))


def girl_boy(X): a, b = X.pair; return (a, b) if X.look[a]["long"] else (b, a)


# ---------- tập 6
def pull(c, t, D, p, X):
    """Đòi đi, rồi lại níu: cô quay lưng bước, anh nắm tay giữ lại. at = [giây hiện từng lần] (3 phần tử = 3 khung xếp dọc, 1 = toàn khung), slip = giây tay tuột ra"""
    G, M = girl_boy(X); A = p.get("at", [-1]); n = len(A); many = n > 1; c.save(); cam(c, t, D, "push", .05); full(c, vgrad(0, H, "#1b2044", "#090b1a")); S = .47 if many else 1.12; sl = io(ramp(t, p.get("slip", NEVER), .7)); SKY = (("#e08a6a", "#5b3f78"), ("#2c3566", "#141a3c"), ("#6f8fb0", "#3a4a6e")) if many else (("#2c3566", "#10142e"),)
    for i, q in enumerate(A):
        u = back(ramp(t, q, .35), 1.1)
        if u <= .01: continue
        R = (-480, -205, 480, 205) if many else (-900, -1100, 900, 1300); g = 180 if many else 640; y0 = 385 + i * 430 if many else 860
        with at(c, lerp(W / 2 + (900 if i % 2 else -900), W / 2, u), y0, 1, (1 - u) * (6 if i % 2 else -6)):
            c.save(); rad = 44 if many else 0; c.clipRRect(skia.RRect.MakeRectXY(box(*R), rad, rad), skia.ClipOp.kIntersect, True); c.drawRect(box(*R), vgrad(R[1], g, *SKY[i % len(SKY)])); c.drawRect(box(R[0], g - 12, R[2], R[3]), fill("#15172b")); v = max(0, t - q); dx = 14 * math.sin(v * 5) * math.exp(-v * .8)
            glow(c, 250, -60, 420 if many else 900, ("#ffcf9a", "#9cb4ff", "#e6f0ff")[i % 3], .35); gap = 204 * S + 60 * sl; op = X.mouth(M, t)[0]
            stand(c, X.look[G], gap / 2 + dx + 120 * sl, g, S, t, 1, 0, "hold" if sl < .3 else "side", .5, .55, freq=5, reach=(-92, -64), m=MOOD["angry" if many else "sad"], yaw=.5, gaze=(.5, 0))
            stand(c, X.look[M], -gap / 2 + dx * .6, g, S, t, 1, 2, "hold", .12, .9 - .3 * sl, freq=4, reach=(112, -64 + 30 * sl), m=MOOD["regretful"], yaw=.5, pitch=.1 + .4 * sl, gaze=(.6, .1), op=op)
            if i == 1 or not many: rain(c, t + i, .45, g + 4, 3 + i, 120, x0=-560, x1=640)
            c.restore()
            if many: c.drawRRect(skia.RRect.MakeRectXY(box(*R), 44, 44), line("#e6ecff", 7, .85))
    c.restore(); vignette(c, .45)


def broken_heart(c, x, y, r, op=0.0, col=ROSE, dim=0.0):
    """Tim nứt làm hai nửa; op 0 liền → 1 rời."""
    col = mix(col, "#5a5f7d", dim); Z = [((-14 if i % 2 else 16) * r / 200, -r * 1.3 + i * r * .34) for i in range(9)]
    for q in (-1, 1):
        with at(c, x + q * op * r * .22, y + op * r * .05, 1, q * op * 9):
            z = skia.Path(); z.moveTo(*Z[0]); [z.lineTo(*k) for k in Z[1:]]; z.lineTo(q * r * 2, r * 1.5); z.lineTo(q * r * 2, -r * 1.5); z.close(); c.save(); c.clipPath(z, skia.ClipOp.kIntersect, op > .01); draw_heart(c, 0, 0, r, col); c.drawOval(box(-r * .8, -r * .66, -r * .4, -r * .34), fill("#ffffff", .28 * (1 - dim))); c.restore()


def mendheart(c, t, D, p, X):
    """Mỗi lần nghe "chia tay" tim lại nứt, rồi phải khâu rất lâu mới liền; lần sau nứt tiếp. who, hits = [giây]"""
    who = p["who"]; K = p["hits"]; n = sum(t >= q for q in K); last = K[n - 1] if n else -9; nx = K[n] if n < len(K) else D + 1.2; v = t - last; heal = io(ramp(t, last + .35, max(.5, nx - last - .5))) if n else 1; op = 1 - heal if n else 0; sh = 18 * math.exp(-v * 7) if n else 0
    c.save(); cam(c, t, D, "push", .08); c.translate(math.sin(t * 70) * sh, math.cos(t * 61) * sh); full(c, vgrad(0, H, "#262c56", "#0b0e20")); hy = 500; R = 235 * (1 + .03 * math.sin(t * 5)); glow(c, W / 2, hy, 620, ROSE, .18 + .28 * heal); ring = box(W / 2 - 352, hy - 352, W / 2 + 352, hy + 352); c.drawOval(ring, line("#8f9dff", 12, .18)); c.drawArc(ring, -90, 360 * heal, False, line("#8f9dff", 12, .75)); broken_heart(c, W / 2, hy, R, op, dim=.35 * op)
    for i in range(6):                                                       # mũi khâu hiện dần khi tim liền
        if n and heal > (i + 1) / 7: yy = hy - 100 + i * 50; xx = W / 2 + (-14 if i % 2 else 16); c.drawLine(xx - 34, yy - 8, xx + 34, yy + 10, line("#fff3df", 9))
    for j in range(max(0, n - 1)):
        with at(c, W / 2 + (-125, 130, -60)[j % 3], hy + (-60, -30, 90)[j % 3], 1, (-24, 30, 40)[j % 3]): c.drawRRect(rr(-62, -20, 124, 40, 20), fill("#e8c39a")); c.drawRRect(rr(-20, -18, 40, 36, 6), fill("#f6ddc0")); [c.drawCircle(a, b, 3, fill("#b98c5c")) for a in (-8, 8) for b in (-7, 7)]
    mo, rd = X.mouth(who, t); person(c, X.look[who], W / 2, 1150, .95, t, mood("sad", "regretful", .4), .12 * math.sin(t), -.28 + mo * .1 + (.25 * math.exp(-v * 2) if n else 0), wob(t, 5) * 2, mo, rd, (0, -.6), seed=0 if X.look[who]["long"] else 2, light=(ROSE, .25 * heal, 0)); motes(c, t, "#aebcff", 16, .25); c.restore(); vignette(c, .5)


def muted(c, t, D, p, X):
    """Muốn nói rồi lại nuốt vào: bóng lời vừa thành hình thì vỡ vụn, đầu cúi dần. who, tries = [giây]"""
    who = p["who"]; K = p["tries"]; sd = X.side[who]; c.save(); px = cam(c, t, D, "push", .12); room(c, t, TONES["dark"], px, .2, 0, 9); op, rd = X.mouth(who, t); sink = sum(ss(ramp(t, q + .75, .5)) for q in K) / len(K); x, y = W / 2 + sd * 120, 850
    person(c, X.look[who], x, y, 1.42, t, mood("silent", "sad", sink), -sd * .4, .1 + .5 * sink + op * .08, wob(t, 5), op, rd, (-sd * .4, .1 + .6 * sink), seed=2, light=("#9db6ff", .2, sd), dim=.08)
    for i, q in enumerate(K):
        u = ramp(t, q, .6); f = ramp(t, q + .8, .7); bx, by = x - sd * (330 + 20 * u), y - 60 - 150 * out(u)
        if u <= 0: continue
        if f <= 0: tiny_bubble(c, bx, by, 1.75 * back(u), "#dfe6ff", 0, .95, 2 if i == len(K) - 1 else i)
        elif f < 1:
            r = random.Random(i)
            for j in range(18):
                xx, yy, z, w = r.uniform(-150, 150), r.uniform(-70, 70), r.uniform(14, 40), r.uniform(-200, 200)
                with at(c, bx + xx * (1 + .5 * f), by + yy + 620 * f * f, 1, f * w): c.drawPath(path(("M", -z, -z * .5), ("L", z * .8, -z * .7), ("L", z * .3, z * .8), "Z"), fill("#dfe6ff", .9 * (1 - f)))
    c.restore(); vignette(c, .55)


def leavedoor(c, t, D, p, X):
    """CAO TRÀO "lần cuối gặp nhau": cô bước ra cửa sáng, cửa khép dần, anh đứng lại trong tối. go = giây bước, shut = [giây bắt đầu khép, giây khép hẳn]"""
    G, M = girl_boy(X); g0 = p.get("go", .2); s0, s1 = p["shut"]; u = io(ramp(t, g0, s1 - g0 - .2)); sh = io(ramp(t, s0, s1 - s0)); L = 1 - sh; c.save(); cam(c, t, D, "pull", .12); full(c, vgrad(0, 1500, mix("#10132c", "#2c2f57", L), mix("#090a18", "#1b1d3d", L))); c.drawRect(box(-600, 1380, W + 600, 3400), fill("#0c0d1c")); x0, x1, y0, y1 = 480, 920, 470, 1380; w = (x1 - x0) * L
    c.drawRect(box(x0 - 34, y0 - 34, x1 + 34, y1), fill("#3a3450")); c.drawRect(box(x0, y0, x1, y1), fill("#2a2640")); c.drawRRect(rr(x0 + 50, y0 + 60, x1 - x0 - 100, 330, 12), line("#3a3450", 8)); c.drawRRect(rr(x0 + 50, y0 + 460, x1 - x0 - 100, 380, 12), line("#3a3450", 8)); glow(c, x0 + w / 2, 900, 900 * L + 60, "#ffd9a0", .75 * L)
    if w > 3:
        c.save(); c.clipRect(box(x0, y0, x0 + w, y1)); c.drawRect(box(x0, y0, x1, y1), vgrad(y0, y1, "#fff3d6", "#ffc98a")); stand(c, X.look[G], lerp(650, 690, u), lerp(1376, 1352, u), lerp(.90, .72, u), t, 1, 0, "side", .7, .15, freq=7, m=MOOD["sad"], yaw=.6, dim=.15); rain(c, t, .25, 1400, 4, 130, x0=x0 - 100, x1=x1 + 200); c.restore()
        c.drawPath(path(("M", x0, y1), ("L", x0 + w, y1), ("L", x0 + w * 1.4 - 190, 1920), ("L", x0 - 420, 1920), "Z"), P(Shader=skia.GradientShader.MakeLinear([(0, y1), (0, 1900)], [rgb("#ffd9a0", .5 * L + .1), rgb("#ffd9a0", 0)]), AntiAlias=True))
    if L < .98: c.drawLine(x0 + w, y0, x0 + w, y1, line("#4a4364", 10)); c.drawCircle(x0 + w + 40, 950, 13, fill(GOLD, .8))
    k = ss(ramp(t, g0 + .3, .7)) * (1 - ss(ramp(t, s0 + .6 * (s1 - s0), .6))); op, rd = X.mouth(M, t); stand(c, X.look[M], 270, 1500, 1.16, t, 1, 2, "reach", 0, .25 * k, reach=(lerp(-30, 150, k), lerp(-24, -190, k)), m=mood("regretful", "sad", sh), yaw=.45, pitch=.05 + .5 * ss(ramp(t, s1 - .2, .8)) + op * .1, op=op, rnd=rd, gaze=(.6, .5 * sh), light=("#ffd9a0", .45 * L, 1), dim=.28 * sh, tear=.6 * sh); c.restore(); vignette(c, .5 + .25 * sh)


# ---------- tập 7
def gaming(c, t, D, p, X):
    """Cô đặt giỏ quần áo xuống sàn, anh ngồi sofa dán mắt vào game. at = giây giỏ chạm sàn, pause = giây anh ngẩng lên"""
    a, b = X.pair; h0 = p.get("at", .35); u = ramp(t, h0 - .3, .3) ** 2; hit = max(0, t - h0); sh = 14 * math.exp(-hit * 9) if hit > 0 else 0; pz = io(ramp(t, p.get("pause", NEVER), .4)); T = TONES["night"]; c.save(); px = cam(c, t, D, "push", .10); c.translate(0, -150 + abs(math.sin(hit * 50)) * sh); room(c, t, T, px, .8, 0); sofa(c, 730, 1400, 640, T); fl = .5 + .3 * math.sin(t * 13) * math.sin(t * 5); op, rd = X.mouth(b, t)
    sit(c, X.look[b], 800, 1396, 1.34, t, -1, 2, "lap", .5 * (1 - pz), 1, m=mood("normal", "confused", pz), yaw=.4, pitch=.35 * (1 - pz) + op * .1, op=op, rnd=rd, gaze=(.5, .4 * (1 - pz)), light=("#7fb0ff", .35 * fl + .1, -1)); icon(c, "game", 716, 1334, .9, t); op, rd = X.mouth(a, t); x, g, S = 270, 1640, 1.16; cr = hit > .3
    stand(c, X.look[a], x, g, S, t, 1, 0, "cross" if cr else "hold", 0, .7 * u * (1 - ss(ramp(hit, .05, .4))), reach=(92, lerp(-96, 10, u)), m=MOOD["angry"], yaw=.45, pitch=.15 + op * .1, op=op, rnd=rd, gaze=(.6, .2)); basket(c, x + 150, lerp(g - 400, g + 40, u), 1.02)
    if 0 < hit < .5: [c.drawOval(box(x + 150 + q * (120 + 160 * hit) - 40, g - 10 - 60 * hit, x + 150 + q * (120 + 160 * hit) + 40, g + 24), fill("#ffffff", .25 * (1 - hit * 2), 8)) for q in (-1, 1)]
    motes(c, t, T[3], 14, .25); vignette(c, .45); c.restore()


def gamepad(c, t, D, p, X):
    """Cận tay cầm chơi game, màn hình phía trước. pause = giây dừng (hai vạch), off = giây tắt hẳn"""
    L = X.look[p["who"]]; pz, of = p.get("pause", NEVER), p.get("off", NEVER); o = ss(ramp(t, of, .25)); g = min(t, pz); c.save(); cam(c, t, D, "push", .08); full(c, vgrad(0, H, "#1a1f40", "#080a16")); glow(c, W / 2, 560, 900, "#7fb0ff", .5 * (1 - o)); R = box(110, 300, 970, 830); c.drawRRect(rr(84, 274, 912, 582, 30), fill("#0c0d18")); c.save(); c.clipRect(R); c.drawRect(R, vgrad(300, 830, "#3b4fb0", "#e08aa0")); c.drawCircle(760, 430, 60, fill("#ffe9b8")); r = random.Random(3)
    for i in range(9): x = 110 + (i * 190 - g * 160) % 1500 - 200; h = r.uniform(80, 220); c.drawRect(box(x, 740 - h, x + 120, 740), fill("#4a3f8a"))
    c.drawRect(box(110, 740, 970, 830), fill("#2b2450")); [c.drawRRect(rr(110 + (i * 130 - g * 420) % 1040 - 60, 758, 64, 12, 6), fill(GOLD)) for i in range(8)]; [c.drawCircle(110 + (i * 260 - g * 420) % 1040, 600 - 40 * (i % 2), 20, fill(GOLD)) for i in range(4)]
    with at(c, 330, 712 - 130 * abs(math.sin(g * 3.1)), 1, math.sin(g * 3.1) * 10): c.drawRRect(rr(-38, -52, 76, 76, 18), fill("#4fd0c0")); [c.drawCircle(q, -20, 9, fill("#10142e")) for q in (4, 24)]
    if t > pz: c.drawRect(R, fill("#0a0c1c", .55 * ss(ramp(t, pz, .2)))); z = back(ramp(t, pz, .25)); [c.drawRRect(rr(540 + q * 46 - 22 * z, 565 - 80 * z, 44 * z, 160 * z, 8), fill("#ffffff", .95)) for q in (-1, 1)]
    if o > 0:
        c.drawRect(R, fill("#05060c", o)); w = 420 * (1 - ramp(t, of + .1, .3))
        if w > 2: c.drawRect(box(540 - w, 563, 540 + w, 568), fill("#ffffff", .9))
    c.restore(); still = t > min(pz, of); y = 1190 + (0 if still else math.sin(t * 17) * 4) + 70 * ss(ramp(t, of + .3, .6))
    for q in (-1, 1): limb(c, L, ((540 + q * 560, 1960), (540 + q * 470, 1560), (540 + q * 265, y + 70)), 170)
    with at(c, 540, y, 3.9): icon(c, "game", 0, 0, 1, t)
    for q in (-1, 1):
        j = 0 if still else math.sin(t * 15 + q) * 9; palm(c, L, 540 + q * 262, y + 96, 1.25, -q * 46, "fist", q)
        for col, w in ((mix(L["skin"], L["shade"], .4), 62), (L["skin"], 54)): c.drawLine(540 + q * 205, y + 40, 540 + q * (128 + j), y - 16 + j, line(col, w))
    c.restore(); vignette(c, .5 + .1 * o)


def chore(c, t, D, p, X):
    """Anh làm việc nhà (item dishes | trash); từ reveal máy lùi ra: cô đứng ngay sau lưng nhắc từng việc. t0 = nối tiếp cảnh trước"""
    t += p.get("t0", 0); a, b = X.pair; rv = p.get("reveal", NEVER); u = io(ramp(t, rv, .45)); it = p.get("item", "dishes"); T = TONES["night" if it == "trash" else "cold"]; z = lerp(1.42, 1.0, u) + .01 * math.sin(t); c.save(); fx = lerp(700, 540, u); c.translate(W / 2, 800); c.scale(z, z); c.translate(-fx, -lerp(900, 830, u)); L = X.look[b]; op, rd = X.mouth(b, t); kw = dict(m=mood("calm", "confused", u), yaw=.35 - .9 * u, op=op, rnd=rd, gaze=(.4 - 1.0 * u, .4 * (1 - u)))
    if it == "dishes":
        full(c, vgrad(0, 1500, T[0], T[1])); c.drawRRect(rr(470, 260, 640, 330, 20), fill(T[2])); [c.drawRRect(rr(490 + i * 308, 280, 292, 290, 10), fill(mix(T[2], "#ffffff", .08))) for i in (0, 1)]; glow(c, 760, 700, 700, "#ffd9a0", .35); stand(c, L, 650, 1560, 1.16, t, 1, 2, "hold", 0, .35, reach=(112 + math.sin(t * 9) * 16, -128 + math.cos(t * 9) * 8), pitch=.3 * (1 - u) + op * .1, **kw)
        c.drawRect(box(520, 1130, 2200, 1170), fill("#cfd6e8")); c.drawRect(box(540, 1170, 2200, 2600), fill("#56618c")); [c.drawRRect(rr(580 + i * 250, 1210, 220, 360, 12), line("#3f4870", 6)) for i in range(4)]; c.drawPath(path(("M", 930, 1130), ("L", 930, 1010), ("Q", 930, 960, 880, 960), ("Q", 846, 960, 846, 1000)), line("#e6ecf7", 20)); c.drawLine(846, 1006, 846 + math.sin(t * 20) * 2, 1132, line("#bfe4ff", 12, .8)); sy(c, "dish", 1030, 1084, 1.25, t); c.drawOval(box(760, 1070, 890, 1120), fill("#f4f7ff")); r = random.Random(2)
        for i in range(12): k = (t * .6 + r.random()) % 1; c.drawCircle(790 + r.uniform(-60, 110), 1120 - k * 190, r.uniform(8, 22) * (1 - k * .5), line("#e6f4ff", 4, .8 * (1 - k)))
    else:
        full(c, vgrad(0, 1560, "#1b2350", "#4a3f6b")); bench_city(c, "#20284f"); c.drawRect(box(-900, 1560, W + 900, 3400), fill("#1c1c33")); glow(c, 1000, 800, 560, "#ffd08a", .6); c.drawLine(1010, 1570, 1010, 800, line("#0f1228", 16)); c.drawRRect(rr(880, 1260, 210, 310, 18), fill("#3f8f6f")); c.drawRRect(rr(864, 1236, 242, 40, 16), fill("#357a5e")); stand(c, L, 620, 1580, 1.12, t, 1, 2, "hold", .35 * (1 - u), .1, freq=6, reach=(112, -60), pitch=op * .1, **kw); sy(c, "trash", 752, 1230 + math.sin(t * 6) * 5, 1.75, t); palm(c, L, 746, 1168, .44, 170, "fist")
    if u > 0:
        op, rd = X.mouth(a, t); stand(c, X.look[a], lerp(-300, 165, back(u, .8)), 1640, 1.22, t, 1, 0, "point", 0, .3, m=MOOD["frustrated"], yaw=.45, pitch=op * .1, op=op, rnd=rd, gaze=(.6, 0)); k = back(ramp(t, rv + .25, .3))
        if k > 0:
            with at(c, 330, 450, k * (1 + .04 * math.sin(t * 8))): c.drawPath(path(("M", -70, 70), ("L", -110, 150), ("L", 0, 90), "Z"), fill("#ffffff")); c.drawRRect(rr(-150, -100, 300, 196, 80), fill("#ffffff")); sy(c, "dish" if it == "dishes" else "trash", 0, 0, 1.25, t)
    c.restore(); vignette(c, .4)


def mindload(c, t, D, p, X):
    """Đầu lúc nào cũng phải nhớ: từng việc bật ra quanh đầu, quay càng lúc càng nhanh, đè xuống. who, items = [[icon, giây]], heavy 0–1 (thêm lớp việc nhỏ dày đặc), stop = giây đứng khựng"""
    who = p["who"]; I = p["items"]; hv = p.get("heavy", 0); N = len(I); ld = sum(t > q[1] for q in I) / N; c.save(); cam(c, t, D, "push", .12); full(c, vgrad(0, H, mix("#2f3868", "#191c3c", hv), "#0b0d1f")); cx, cy = W / 2, 640; glow(c, cx, cy + 120, 760, "#8f9dff", .25); tt = min(t, p.get("stop", NEVER)); op, rd = X.mouth(who, t); B = []
    for i, (k, q) in enumerate(I):
        u = back(ramp(t, q, .32))
        if u <= .01: continue
        if N <= 4: x, y = ((190, 700), (330, 330), (750, 330), (890, 700))[i]; x += 14 * math.sin(tt * 2 + i); y += 12 * math.cos(tt * 2.3 + i)
        else: g = i * 6.283 / N + .7 * tt; x, y = cx + math.cos(g) * 385, cy + math.sin(g) * 390
        B.append((y, x, k, u * lerp(1.18, .92, hv), i))
    r = random.Random(4)
    for i in range(int(34 * hv)): g, w, R = r.random() * 6.28, r.uniform(.5, 1.3), r.uniform(250, 620); g += tt * w * (1 if i % 2 else -1); sy_a(c, ("shirt", "water", "bolt", "cart", "calendar", "dish", "trash")[i % 7], cx + math.cos(g) * R, cy + 60 + math.sin(g) * R * 1.05, .5, math.sin(t * 2 + i) * 14, .55, t)
    for y, x, k, u, i in B: c.drawPath(path(("M", cx, 740), ("Q", (cx + x) / 2, (740 + y) / 2 - 60, x, y)), line("#8f9dff", 5, .45))
    for y, x, k, u, i in sorted(B):                                          # nửa dưới vòng quay đi SAU lưng, không che mặt
        if y > 700 and N > 4: chip(c, k, x, y, u * .85, t)
    person(c, X.look[who], cx, 850 + 26 * hv * ss(t / D), 1.28, t, mood(p.get("mood", "frustrated"), "sad", max(hv, ld * .5)), .22 * math.sin(tt * 2.2) * (1 - hv * .5), .08 + .3 * hv + op * .1, wob(t, 5) * 3, op, rd, (math.sin(tt * 2.6) * .8 * (1 - hv), .1 + .5 * hv), seed=0, tear=.8 * hv, shrug=-.3 * hv, light=("#8fb4ff", .2, 0))
    for y, x, k, u, i in sorted(B):
        if y <= 700 or N <= 4: chip(c, k, x, y, u * (1 + .05 * math.sin(t * 5 + i)), t)
    c.restore(); vignette(c, .45 + .2 * hv)


def sy_a(c, k, x, y, s, rot, a, t):
    with at(c, x, y, 1, 0, a): sy(c, k, 0, 0, s, t, rot)


def shift(c, t, D, p, X):
    """Hai nửa khung: cùng đi làm như nhau; từ giây rest anh về tới nhà là nghỉ, từ giây work cô bắt đầu ca thứ hai. rest, work (không có = cả hai còn ở sở)"""
    a, b = X.pair; c.save(); cam(c, t, D, "push", .05); full(c, fill("#0b0d1f"))
    for q, w, g in ((-1, a, p.get("work", NEVER)), (1, b, p.get("rest", NEVER))):
        u = io(ramp(t, g, .5)); cx = W / 2 + q * W / 4; c.save(); c.clipRect(box(-300 if q < 0 else W / 2, -300, W / 2 if q < 0 else W + 300, H + 300)); op, rd = X.mouth(w, t)
        for k, off in ((0, -u * H), (1, (1 - u) * H)):
            if abs(off) > H * .99: continue
            c.save(); c.translate(0, off)
            if k == 0:
                c.drawRect(box(-400, -400, W + 400, 1500), vgrad(0, 1500, "#8fa6c4", "#56648c")); c.drawRRect(rr(cx - 170, 330, 340, 330, 12), fill("#e6f0fb")); c.drawRect(box(cx - 4, 330, cx + 4, 660), fill("#56648c")); c.drawRect(box(-400, 1500, W + 400, 3000), fill("#333c58")); px = cx + q * 110; c.drawRRect(rr(px - 80, 1336, 160, 26, 10), fill("#2b3150")); c.drawLine(px, 1360, px, 1540, line("#2b3150", 18))
                sit(c, X.look[w], px, 1340, 1.08, t, -q, 0 if q < 0 else 2, "table", .3, 1, m=MOOD["normal"], yaw=.35, pitch=.3 + op * .1, op=op, rnd=rd, gaze=(.5, .5), light=("#bcd4ff", .22, -1)); dx = cx - q * 110; c.drawRRect(rr(dx - 150, 1214, 300, 26, 8), fill("#8a5c48")); [c.drawRect(box(dx + e - 9, 1240, dx + e + 9, 1540), fill("#5b3d33")) for e in (-122, 122)]
                c.drawPath(path(("M", dx - q * 60, 1214), ("L", dx - q * 96, 1096), ("L", dx - q * 84, 1096), ("L", dx - q * 44, 1214), "Z"), fill("#2b2f4a")); c.drawRRect(rr(dx - 64, 1204, 128, 10, 4), fill("#2b2f4a")); c.drawCircle(cx, 190, 80, fill("#f4efe6")); c.drawCircle(cx, 190, 80, line("#3d4373", 9)); m = t * 2.4; c.drawLine(cx, 190, cx + math.sin(m) * 56, 190 - math.cos(m) * 56, line("#2b2f4a", 6)); c.drawLine(cx, 190, cx + math.sin(m / 12) * 36, 190 - math.cos(m / 12) * 36, line("#2b2f4a", 9))
            elif q > 0:
                T = TONES["warm"]; c.drawRect(box(-400, -400, W + 400, 1500), vgrad(0, 1500, T[0], T[1])); c.drawRect(box(-400, 1500, W + 400, 3000), fill("#3f2638")); lamp(c, cx + 130, 620, T, 1); sofa(c, cx + 40, 1390, 560, T); sit(c, X.look[w], cx + 70, 1386, 1.16, t, -1, 2, "lap", -1.4, 1.15, m=MOOD["calm"], yaw=.2, pitch=.25, gaze=(.4, .4)); icon(c, "game", cx - 4, 1334, .78, t)
            else:
                T = TONES["cold"]; c.drawRect(box(-400, -400, W + 400, 1500), vgrad(0, 1500, T[0], T[1])); c.drawRect(box(-400, 1500, W + 400, 3000), fill("#11152b")); bend = .25 * math.sin(t * 5); stand(c, X.look[w], cx, 1500, 1.04, t, 1, 0, "carry", .35, bend, freq=7, m=MOOD["sad"], yaw=.2, pitch=.2 + op * .1, op=op, rnd=rd, gaze=(0, .3), tear=.3); basket(c, cx + bend * 40, 590, .95)
                for i, (kk, ex, ey) in enumerate((("dish", -155, 330), ("cart", 155, 330), ("trash", 0, 260))):
                    if t > g + .4 + i * .28: chip(c, kk, cx + ex, ey + math.sin(t * 4 + i) * 14, .78 * back(ramp(t, g + .4 + i * .28, .3)), t)
            c.restore()
        c.restore()
    c.drawRect(box(W / 2 - 6, -300, W / 2 + 6, H + 300), fill("#e6ecff", .9)); c.restore(); vignette(c, .35)


def mess(c, t, D, p, X):
    """Căn phòng qua mắt anh: quần áo, chai nước, hoá đơn, chén bẩn. clean = 1 đã gọn; who = cô về tới cửa, at = giây bước vào; him = anh ngồi sofa; sky, tone"""
    ok = p.get("clean", 0); T = TONES[p.get("tone", "warm" if ok else "night")]; c.save(); px = cam(c, t, D, "push", .08); z = 1 if ok else 1.22; c.translate(W / 2 + (0 if ok else lerp(130, -130, io(t / D))), 960); c.scale(z, z); c.translate(-W / 2, -1110); room(c, t, T, px, .9, p.get("sky", 0)); sofa(c, 660 if ok else W / 2, 1400, 760 if ok else 900, T)
    if not ok:
        for x, y, s, ro in ((330, 1290, 1.5, -24), (560, 1330, 1.35, 60), (780, 1280, 1.5, 18), (200, 1600, 1.6, 100), (880, 1640, 1.5, -50)): sy(c, "shirt", x, y, s, t, ro)
        for k, x, y, s, ro in (("water", 610, 1600, 1.1, 88), ("water", 720, 1570, 1.1, 4), ("water", 120, 1480, 1.1, 80), ("bolt", 990, 1500, 1, 20), ("bolt", 570, 1720, 1, -30), ("dish", 760, 1720, 1.4, 0)): sy(c, k, x, y, s, t, ro)
        basket(c, 420, 1730, 1.05); bowl(c, 90, 1700, .8, 0, t)
    else:
        c.save(); c.translate(-135, 0)
        c.drawRRect(rr(560, 1560, 330, 24, 12), fill("#a9713f")); [c.drawRect(box(x, 1580, x + 16, 1700), fill("#7d4f2a")) for x in (590, 844)]
        for q, col in ((-1, "#ff9fb0"), (0, GOLD), (1, "#ffc2cf")): c.drawLine(675, 1490, 675 + q * 34, 1410 + abs(q) * 14, line("#4f9a72", 6)); c.drawCircle(675 + q * 34, 1404 + abs(q) * 14, 22, fill(col))
        c.drawPath(path(("M", 648, 1484), ("L", 702, 1484), ("L", 692, 1562), ("L", 658, 1562), "Z"), fill("#e8eef6")); [c.drawRRect(rr(760, 1542 - i * 17, 96, 17, 6), fill(("#5b8def", "#e0697a", "#f4efe6")[i])) for i in range(3)]; c.restore()
        if p.get("him"): op, rd = X.mouth(p["him"], t); sit(c, X.look[p["him"]], 800, 1396, 1.3, t, -1, 2, "lap", .1, 1, m=MOOD["happy"], yaw=.5, op=op, rnd=rd, gaze=(.6, 0))
        for i in range(6): k = math.sin(math.pi * ((t * .5 + i / 6) % 1)); sy(c, "star", (300, 820, 560, 950, 430, 700)[i], (1250, 1160, 1500, 1330, 1620, 900)[i], .34 * k, t)
        if "who" in p: t0 = p.get("at", .1); u = io(ramp(t, t0, 1.0)); v = ss(ramp(t, t0 + 1.0, .5)); stand(c, {**X.look[p["who"]], **p.get("wear", {})}, lerp(-260, 270, u), 1690, 1.2, t, 1, 0, "side", .38 * (u < 1), .05, freq=7, m=mood("silent", "happy", v), yaw=.3 + .3 * math.sin(t * 2) * v, pitch=-.05, gaze=(.6 * math.sin(t * 2), -.1), op=.25 * math.sin(math.pi * ramp(t, t0 + .9, .7)))
    motes(c, t, T[3], 20, .3); vignette(c, .4); c.restore()


def handover(c, t, D, p, X):
    """Anh nhận việc phải nhớ về mình: từng biểu tượng bay từ phía trên đầu cô sang phía anh, mặt cô nhẹ dần. items = [[icon, giây]] (3 việc)"""
    G, M = girl_boy(X); sg = X.side[G]; I = p["items"]; T = TONES["warm"]; c.save(); px = cam(c, t, D, "push", .06); room(c, t, T, px, .9, 0, 8); dn = sum(ss(ramp(t, q[1], .7)) for q in I) / len(I)
    for w, q in ((G, sg), (M, -sg)): op, rd = X.mouth(w, t); g = w == G; person(c, X.look[w], W / 2 + q * 262, 1010, 1.05, t, mood("sad", "happy", dn * .8) if g else mood("regretful", "calm", dn), -q * .55, op * .1 - .1 * dn, q * 2, op, rd, (-q * .6, -.1), seed=0 if g else 2, light=(T[3], .3, -q))
    for i, (k, q) in enumerate(I):
        u = io(ramp(t, q, .75)); ox, oy = (i - 1) * 165, 560 - (i % 2) * 150; x = lerp(W / 2 + sg * 262, W / 2 - sg * 262, u) + ox; y = oy - 190 * math.sin(math.pi * u)
        if 0 < u < 1: [c.drawCircle(x + sg * j * 36, y + j * 8, 22 - j * 4, fill(GOLD, .7 - j * .12)) for j in (3, 4, 5)]
        chip(c, k, cl(x, 95, W - 95), y + math.sin(t * 3 + i) * 8, .95 + .25 * math.sin(math.pi * u), t)
    motes(c, t, T[3], 20, .35); vignette(c, .35); c.restore()


def homejob(c, t, D, p, X):
    """Anh tự làm việc nhà, không ai nhắc: item fridge (mở tủ lạnh, ghi đồ cần mua) | washer (bỏ đồ vào máy giặt). who"""
    L = X.look[p["who"]]; c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, 1500, "#f0d9b8", "#d9ac8c")); c.drawRect(box(-600, 1560, W + 600, 3400), fill("#a8755c")); glow(c, 200, 300, 900, "#fff3cf", .6); c.drawRRect(rr(70, 330, 300, 360, 14), fill("#fffaf0")); c.drawRect(box(90, 350, 350, 670), vgrad(350, 670, "#8fcdf0", "#e6f6ff")); c.drawRect(box(215, 350, 225, 670), fill("#fffaf0"))
    if p.get("item", "fridge") == "fridge":
        o = io(ramp(t, .05, .4)); c.drawRRect(rr(580, 470, 400, 1110, 30), fill("#dfe6ef")); c.drawRRect(rr(604, 496, 352, 1058, 18), vgrad(496, 1554, "#f4fbff", "#cfe6f5")); glow(c, 780, 900, 620, "#e6f6ff", .6 * o); [c.drawRect(box(604, y, 956, y + 12), fill("#a9c4d8")) for y in (760, 1000, 1240)]; sy(c, "water", 680, 702, 1.0, t); c.drawCircle(860, 728, 30, fill("#e2552f")); c.drawRRect(rr(660, 936, 110, 64, 10), fill("#8ccf7e")); bowl(c, 860, 1208, .62, 0, t); c.drawPath(path(("M", 980, 470), ("L", 980 + 150 * o, 420), ("L", 980 + 150 * o, 1640), ("L", 980, 1580), "Z"), fill("#c3cddb"))
        stand(c, L, 300, 1610, 1.2, t, 1, 2, "hold", 0, .3, reach=(104, -150), m=MOOD["calm"], yaw=.4, pitch=.2 + .25 * math.sin(t * 1.8), gaze=(.5, .4 * math.sin(t * 1.8)), light=("#e6f6ff", .3, 1)); nx, ny, ns = 478, 900, 1.15
        with at(c, nx, ny, ns, -6):
            c.drawRRect(rr(-64, -86, 128, 160, 10), fill("#fffaf0")); c.drawRRect(rr(-64, -86, 128, 22, 8), fill("#e0697a"))
            for i in range(4):
                v = ramp(t, .45 + i * .32, .25)
                if v > 0: c.drawCircle(-46, -42 + i * 28, 6, fill("#4fb3a5")); c.drawLine(-30, -42 + i * 28, -30 + 76 * v, -42 + i * 28, line("#8d93ad", 7))
        palm(c, L, 428, 985, .46, 60, "fist"); k = int(cl((t - .45) / .32, 0, 3)); v = ramp(t, .45 + k * .32, .25); hx, hy = nx + (-30 + 76 * v) * ns, ny + (-42 + k * 28) * ns; limb(c, L, ((366, 935), (520, 1120), (hx + 54, hy + 12)), 46); c.drawLine(hx, hy, hx + 34, hy - 50, line("#3b3f63", 9)); palm(c, L, hx + 56, hy + 20, .44, -40, "fist")
    else:
        c.drawRRect(rr(540, 900, 440, 680, 34), fill("#f4f7fb")); c.drawRRect(rr(540, 900, 440, 110, 34), fill("#dbe3ee")); c.drawCircle(620, 955, 22, fill("#8fa6c4")); [c.drawCircle(820 + i * 44, 955, 11, fill(("#4fb3a5", GOLD, ROSE)[i])) for i in range(3)]; c.drawCircle(760, 1270, 182, fill("#b9c6d6")); c.save(); z = skia.Path(); z.addCircle(760, 1270, 150); c.clipPath(z, skia.ClipOp.kIntersect, True); c.drawCircle(760, 1270, 160, fill("#3f6f9c")); c.translate(760, 1270); c.rotate(t * 260)
        for i in range(3): sy(c, "shirt", math.cos(i * 2.1) * 72, math.sin(i * 2.1) * 72, 1.0, t, i * 70); c.drawCircle(math.cos(i * 2.1 + 1) * 80, math.sin(i * 2.1 + 1) * 80, 34, fill(("#e0697a", "#f2d06b", "#8ccf7e")[i]))
        c.restore(); c.drawOval(box(640, 1150, 730, 1220), fill("#ffffff", .35)); r = random.Random(3)
        for i in range(8): c.drawCircle(700 + r.uniform(-60, 160), 880 - ((t * .5 + r.random()) % 1) * 260, r.uniform(10, 26), line("#ffffff", 4, .8))
        u = io(ramp(t, 0, .7)); x = lerp(60, 290, u); stand(c, L, x, 1610, 1.2, t, 1, 2, "hold", .35 * (u < 1), .25, freq=7, reach=(104, -100), m=MOOD["calm"], yaw=.4, pitch=.2, gaze=(.6, .3)); basket(c, x + 150, 1130, .92); palm(c, L, x + 120, 1068, .46, 100, "fist")
    motes(c, t, "#fff3cf", 18, .5); vignette(c, .25); c.restore()


# ---------- tập 8
def banquet(c, t, D, p, X):
    """Bàn tiệc nhìn thẳng: hai bạn – cô – anh – hai bạn. laugh = [giây bắt đầu cười, giây ngừng], mood_a/b → mood2_a/b từ turn, focus = mã người được máy đẩy vào, prize = giây điều anh kể bị ném lên bàn thành trò cười (nứt ở crack), tease = giây một người bạn định trêu chuyện đi làm, stop = giây cô đưa tay ngăn, tone, place, wear_a, wear_b"""
    X = mute(X) if p.get("mute") else X; a, b = X.pair; T = TONES[p.get("tone", "night")]; l0, l1 = p.get("laugh", [NEVER, NEVER]); lg = ss(ramp(t, l0, .25)) * (1 - ss(ramp(t, l1, .4))); tn = ramp(t, p.get("turn", D * .5), .7); s_ = p.get("stop", NEVER); sp = ss(ramp(t, s_, .35)); ts = ramp(t, p.get("tease", NEVER), .35); pz = p.get("prize", NEVER); LA = {**X.look[a], **p.get("wear_a", {})}; LB = {**X.look[b], **p.get("wear_b", {})}; c.save(); px = cam(c, t, D, p.get("cam", "push"), p.get("zoom", .10)); fo = p.get("focus")
    if fo: k = io(ramp(t, p.get("focus_at", 0), max(.6, D * .8))); z = 1 + .55 * k; c.translate(W / 2, 800); c.scale(z, z); c.translate(-lerp(W / 2, 690 if fo == b else 395, k), -800)
    room(c, t, T, px, .9, 0, 5, p.get("place", "restaurant"), 1560)
    for i, (x, y, s, k, yw) in enumerate(((80, 700, .72, "ban_nam2", .5), (1000, 700, .72, "ban_nu2", -.5), (225, 600, .68, "ban_nam", .35), (870, 600, .68, "ban_nu", -.35))):
        me = i == 2 and ts > 0; op = max(lg * (.35 + .5 * abs(math.sin(t * 9 + i * 1.7))), ts * (1 - sp) * abs(math.sin(t * 8)) * .7 if me else 0); person(c, EXTRA[k], x + px, y - lg * abs(math.sin(t * 6 + i)) * 14, s, t, mood("happy", "silent", sp * .7) if me else MOOD["happy"], yw, -.12 * lg, math.sin(t * 5 + i) * 5 * lg, op, 0, (yw, .1), seed=i + 3, dim=.06)
    back_ = sp * (1 - ss(ramp(t, s_ + p.get("hold", 2.6), .5))); op, rd = say(X, b, t); lb = lg * (1 - tn); low = p.get("mood2_b") in ("sad", "silent", "disappointed")
    person(c, LB, 700 + px, 790, .92, t, mood(p.get("mood_b", "happy"), p.get("mood2_b"), tn), -.25 + .15 * tn, .05 + .28 * tn * low, 2 * math.sin(t * 5) * lb, max(op, .45 * lb * abs(math.sin(t * 7))), rd, (-.4 * (1 - tn), .1 + .5 * tn * low), seed=2, light=(T[3], .25, 1)); op, rd = say(X, a, t)
    person(c, LA, 390 + px, 800 - lg * abs(math.sin(t * 6)) * 10, .92, t, mood(p.get("mood_a", "happy"), p.get("mood2_a"), tn), .28 - .9 * back_, op * .12 - .08 * lg, 3 * math.sin(t * 5) * lg, max(op, .55 * lg * abs(math.sin(t * 8))), rd, (.4 - .9 * back_, .1), seed=0, light=(T[3], .25, -1)); ty = 1110; c.drawRect(box(-600, ty, W + 600, 3400), vgrad(ty, 1900, "#8a4b40", "#3f2030")); c.drawRect(box(-600, ty, W + 600, ty + 16), fill("#b8705a"))
    for x, y, col in ((190, 1240, "#b4563f"), (880, 1250, "#7fb069"), (330, 1400, "#e2a13b"), (760, 1410, "#c8465c")): c.drawOval(box(x - 118, y - 34, x + 118, y + 40), fill("#f6f3ee")); c.drawOval(box(x - 80, y - 30, x + 80, y + 18), fill(col))
    [bowl(c, x, y, .7, .8, t + x, "#e9eef7") for x, y in ((60, 1370), (1010, 1380))]
    for x, y in ((110, 1180), (960, 1180)): c.drawRRect(rr(x - 26, y - 86, 52, 92, 10), fill("#fff8e8", .4)); c.drawRRect(rr(x - 22, y - 58, 44, 60, 8), fill("#ffbf3f", .95)); c.drawRRect(rr(x - 24, y - 76, 48, 20, 9), fill("#fffdf4"))
    if t > pz:
        u = ramp(t, pz, .35); cr = ss(ramp(t, p.get("crack", NEVER), .25)); yy = lerp(700, 1240, u * u) - 60 * math.sin(math.pi * ramp(t, pz + .35, .25)); full(c, fill("#05060f", .40 * ss(ramp(t, pz, .5)))); spot(c, W / 2, 1320, 200, "#ffe2a8", .45); glow(c, W / 2, yy, 260, ROSE, .5 * (1 - .6 * cr)); broken_heart(c, W / 2, yy, 92, cr * .9, dim=.35 * cr)
    k = back(ts) * (1 - sp) if ts > 0 else 0
    if k > .02:
        with at(c, 345, 300, k): c.drawPath(path(("M", -50, 60), ("L", -80, 130), ("L", 10, 80), "Z"), fill("#ffffff")); c.drawRRect(rr(-130, -90, 260, 170, 70), fill("#ffffff")); icon(c, "work", 0, -2, 1.1, t)
    if back_ > .02: hx, hy = lerp(300, 240, back_), lerp(1200, 880, back_); limb(c, LA, ((300, 1100), (190, 1180), (hx, hy + 40)), 84); palm(c, LA, hx, hy + 36, .92, -8, "open", -1)
    motes(c, t, T[3], 18, .3); vignette(c, .45); c.restore()


def lights(c, t, v=1.0, seed=2, y0=250, y1=1000, n=16, x0=-200, x1=1300):
    """Đèn phố lướt qua cửa kính."""
    r = random.Random(seed); w = x1 - x0
    for i in range(n): s = r.uniform(130, 420) * v; x = x0 + (r.random() * w + t * s) % w; y = r.uniform(y0, y1); z = r.uniform(16, 58); c.drawCircle(x, y, z, fill(("#ffcf7a", "#ff8a7a", "#8fb4ff", "#ffe9c0")[i % 4], r.uniform(.25, .6), z * .22))


def carbg(c, t, T, px=0.0):
    """Nền cận cảnh trong xe: cửa kính bên, đèn phố trôi, lưng ghế."""
    full(c, fill("#14131f")); c.save(); c.clipPath(path(("M", -300, 180), ("L", 1400, 180), ("L", 1400, 930), ("L", -300, 1000), "Z"), skia.ClipOp.kIntersect, True); full(c, vgrad(180, 950, mix(T[4], "#141938", .3), mix(T[5], "#3a3460", .3))); lights(c, t, .8, 6, 260, 880, 20, -300, 1400); c.restore(); c.drawRect(box(760 + px * 2, -300, 830 + px * 2, 1100), fill("#14131f")); c.drawRRect(rr(250 + px, 480, 580, 1600, 130), fill("#332c3e")); c.drawRRect(rr(350 + px, 330, 380, 300, 100), fill("#3d3549"))


def liftbg(c, t, T, px=0.0): full(c, vgrad(0, 1600, "#fff0d0", "#d9b184")); [c.drawLine(x + px, -300, x + px, 2200, line("#c99b68", 6, .5)) for x in (60, 360, 720, 1020)]; c.drawRRect(rr(-300, 1100, 1700, 34, 17), fill("#b98c5c")); glow(c, W / 2, 200, 800, "#fffaf0", .8)


def carout(c, t, D, p, X):
    """Xe chạy trong phố đêm (cảnh chuyển)."""
    c.save(); cam(c, t, D, "push", .06); full(c, vgrad(0, 1500, "#0f1433", "#3a3460")); c.drawCircle(820, 330, 64, fill("#e8eeff")); glow(c, 820, 330, 320, "#c9d6ff", .4); c.save(); c.translate(-(t * 120) % 300 - 300, -110); bench_city(c, "#1a2148"); c.restore(); c.drawRect(box(-600, 1400, W + 600, 3400), fill("#1a1b30"))
    for i in range(4): x = (i * 420 - t * 620) % 1680 - 300; c.drawLine(x, 1420, x, 760, line("#0c0e20", 14)); c.drawLine(x, 762, x + 90, 750, line("#0c0e20", 12)); glow(c, x + 95, 770, 330, "#ffd08a", .6)
    [c.drawRRect(rr((i * 300 - t * 900) % 1800 - 300, 1640, 170, 16, 8), fill("#ffe9c0", .5)) for i in range(6)]; y = 1500 + math.sin(t * 11) * 3; x = lerp(420, 600, io(t / D)); a, b = X.pair; c.drawOval(box(x - 400, 1580, x + 400, 1630), fill("#000000", .45, 14)); c.drawPath(path(("M", x + 360, y - 60), ("L", x + 1100, y - 160), ("L", x + 1100, y + 120), ("L", x + 360, y - 10), "Z"), P(Shader=skia.GradientShader.MakeLinear([(x + 360, 0), (x + 1000, 0)], [rgb("#fff3cf", .55), rgb("#fff3cf", 0)]), AntiAlias=True))
    c.drawPath(path(("M", x - 370, y + 40), ("L", x - 378, y - 70), ("Q", x - 370, y - 120, x - 250, y - 130), ("L", x - 170, y - 250), ("Q", x - 150, y - 280, x - 100, y - 280), ("L", x + 70, y - 278), ("Q", x + 120, y - 274, x + 190, y - 136), ("L", x + 320, y - 110), ("Q", x + 380, y - 90, x + 380, y - 20), ("L", x + 376, y + 40), "Z"), fill("#c94f5c"))
    for q in ((-222, -150, -34, -34), (-10, -10, 74, 152)): z = path(("M", x + q[0], y - 136), ("L", x + q[1], y - 250), ("L", x + q[2], y - 252), ("L", x + q[3], y - 136), "Z"); c.drawPath(z, fill("#ffdca0")); c.save(); c.clipPath(z, skia.ClipOp.kIntersect, True); w = b if q[0] > -50 else a; (person(c, X.look[b], x + 84, y - 192, .23, t, MOOD["silent"], .5, seed=2), person(c, X.look[a], x + 26, y - 186, .24, t, MOOD["normal"], .5, seed=0)) if q[0] > -50 else None; c.restore()
    c.drawRect(box(x - 230, y - 136, x + 160, y - 124), fill("#a33b48")); c.drawCircle(x + 366, y - 44, 22, fill("#fff6dc")); c.drawRRect(rr(x - 380, y - 70, 22, 46, 8), fill("#ff5a4a")); c.drawLine(x - 22, y - 130, x - 22, y + 30, line("#a33b48", 5))
    for q in (-230, 226):
        c.drawCircle(x + q, y + 46, 72, fill("#10111c"))
        with at(c, x + q, y + 46, 1, t * 900): c.drawCircle(0, 0, 42, fill("#b9c0d0")); [c.drawLine(0, 0, math.cos(i * 1.2566) * 38, math.sin(i * 1.2566) * 38, line("#6b7288", 9)) for i in range(5)]
    c.restore(); vignette(c, .5)


def carin(c, t, D, p, X):
    """Trong xe, nhìn qua kính lái: cô ghế phụ, anh cầm lái, đèn phố lướt qua. mood_a/b → mood2_a/b từ turn, away_a / away_b = giây quay mặt đi, touch = giây cô đặt tay lên tay anh, still 1 = xe đỗ, warm"""
    a, b = X.pair; tn = ramp(t, p.get("turn", D * .5), .5); mv = 0 if p.get("still") else 1; warm = p.get("warm", 0); c.save(); cam(c, t, D, "push", p.get("zoom", .08)); full(c, vgrad(0, 1400, mix("#141938", "#4a3350", warm), mix("#2a2f57", "#8a5560", warm))); lights(c, t + 9, .5 * mv, 4, 330, 760, 18); c.drawRect(box(-600, 900, W + 600, 3400), fill("#12131f")); tc = io(ramp(t, p.get("touch", NEVER), .7))
    for x in (300, 780): c.drawRRect(rr(x - 92, 470, 184, 190, 54), fill("#3a3346")); c.drawRRect(rr(x - 205, 690, 410, 900, 90), fill("#332c3e")); c.drawRRect(rr(x - 150, 730, 300, 800, 60), fill("#3f374c"))
    sw = (t * .8) % 1 if mv else .25
    for w, q, k in ((a, -1, "a"), (b, 1, "b")):
        op, rd = X.mouth(w, t); aw = io(ramp(t, p.get("away_" + k, NEVER), .6)); yw = lerp(-q * (.5 if op > .06 or q < 0 else .15), q * .6, aw); x = W / 2 + q * 240
        person(c, X.look[w], x, 780 + math.sin(t * 9 + q) * 2 * mv, .95, t, mood(p.get("mood_" + k, "silent"), p.get("mood2_" + k), tn), yw, op * .1 + .28 * aw + p.get("down_" + k, 0) * ss(tn), q * 2 * aw, op, rd, (-q * .5 * (1 - aw) + q * .6 * aw, .1 + .4 * aw), seed=0 if q < 0 else 2, light=("#ffcf8a", .12 + .30 * math.sin(math.pi * sw) * mv + .15 * warm, -1 if sw < .5 else 1), tear=p.get("tear_" + k, 0) * ss(tn), dim=.10 * (1 - warm)); c.drawLine(x + q * 150, 1020, x - q * 90, 1420, line("#1a1826", 30))      # dây an toàn
    c.drawPath(path(("M", -600, 1310), ("Q", W / 2, 1210, W + 600, 1310), ("L", W + 600, 3400), ("L", -600, 3400), "Z"), fill("#1b1a28")); c.drawPath(path(("M", -600, 1310), ("Q", W / 2, 1210, W + 600, 1310)), line("#34324a", 12)); L = X.look[b]; wx, wy = 800, 1350; ring = box(wx - 185, wy - 165, wx + 185, wy + 165); c.drawOval(ring, line("#0b0b14", 40)); c.drawOval(ring, line("#2c2b3d", 24)); c.drawRRect(rr(wx - 70, wy - 34, 140, 80, 30), fill("#2c2b3d")); [c.drawLine(wx + q * 60, wy, wx + q * 180, wy - 10, line("#2c2b3d", 24)) for q in (-1, 1)]
    rest = tc > 0; limb(c, L, ((1000, 1120), (1060, 1290), (wx + 186, wy - 50)), 92); palm(c, L, wx + 180, wy - 30, .8, -30, "fist"); hx, hy = (W / 2 + 60, 1400) if rest else (wx - 186, wy - 40); limb(c, L, ((630, 1130), (570, 1300), (hx + (40 if rest else -10), hy + 10)), 92); palm(c, L, hx + (30 if rest else 0), hy + 14, .8, -84 if rest else 30, "fist")
    if rest: F = X.look[a]; tx = lerp(330, 500, tc); limb(c, F, ((410, 1130), (330, 1370), (tx, 1376)), 80); palm(c, F, tx + 10, 1374, .84, 84, "flat", -1); glow(c, 570, 1380, 240, "#ffd9a0", .5 * tc)
    c.drawPath(path(("M", -200, -200), ("L", W + 200, -200), ("L", W + 200, 220), ("Q", W / 2, 150, -200, 220), "Z"), fill("#0c0c15")); c.drawRRect(rr(W / 2 - 130, 190, 260, 84, 34), fill("#1b1a28")); c.drawRRect(rr(W / 2 - 114, 202, 228, 60, 24), fill("#4a5078")); [c.drawPath(path(("M", W / 2 + q * 900, -200), ("L", W / 2 + q * 500, -200), ("L", W / 2 + q * 580, 1400), ("L", W / 2 + q * 900, 1400), "Z"), fill("#0c0c15")) for q in (-1, 1)]
    if mv: x = (t * 700) % 2600 - 700; c.drawPath(path(("M", x, 200), ("L", x + 180, 200), ("L", x - 40, 1300), ("L", x - 220, 1300), "Z"), fill("#ffe9c0", .07, 20))
    c.restore(); vignette(c, .5)


def secret(c, t, D, p, X):
    """Điều thầm kín trao cho người mình tin: tay anh đặt trái tim phát sáng vào tay cô. at = giây trao; own 1 = chỉ còn hai tay anh ôm trái tim (crack = giây nứt)"""
    a, b = X.pair; F, M = X.look[a], X.look[b]; own = p.get("own"); u = io(ramp(t, p.get("at", .4), .9)); cr = ss(ramp(t, p.get("crack", NEVER), .3)); c.save(); cam(c, t, D, "push", .14); T = TONES["dark" if own else "warm"]; full(c, vgrad(0, H, mix(T[0], "#000000", .25), mix(T[1], "#000000", .4))); br = math.sin(t * 2) * 6; x = 540 if own else lerp(740, 420, u); y = 800 + br - (0 if own else 90 * math.sin(math.pi * u)); beat = 1 + .05 * math.exp(-((t * 1.2 % 1 - .1) / .07) ** 2); glow(c, x, y, 720, "#ff9f8a", (.4 if own else .6) * (1 - .6 * cr))
    cup = lambda L, x0, q, w: (limb(c, L, ((540 + q * 900, 1700), (540 + q * 600, 1440), (x0, 1110 + br)), w), palm(c, L, x0 - q * 10, 1106 + br, 2.0, -q * 76, "flat", q))
    if own: cup(M, 780, 1, 210); cup(M, 300, -1, 210)
    else: cup(F, 270, -1, 180); cup(M, 840 + 200 * u, 1, 210)
    broken_heart(c, x, y + 60, 170 * beat, cr * .8, dim=.45 * cr); [c.drawCircle(x + math.cos(i * .9 + t) * (210 + 40 * (i % 3)), y + 40 + math.sin(i * .9 + t) * 190, 5 + 3 * math.sin(t * 6 + i), fill("#fff3cf", .8 * (1 - cr))) for i in range(9)]; c.restore(); motes(c, t, "#ffcf9a", 18, .35); vignette(c, .55)


def mask(c, t, D, p, X):
    """CAO TRÀO: anh cười chỉ là chiếc mặt nạ; giây drop nó hạ xuống, khuôn mặt thật phía sau đang đau. who, drop"""
    who = p["who"]; d = p.get("drop", .8); u = io(ramp(t, d, 1.1)); c.save(); cam(c, t, D, "push", .14); full(c, vgrad(0, H, "#2a2144", "#07080f"))
    for i, (x, y, s, k) in enumerate(((120, 480, .8, "ban_nam2"), (960, 460, .8, "ban_nu2"), (40, 900, .9, "ban_nu"), (1050, 900, .9, "ban_nam"))): g = .5 if x < 540 else -.5; person(c, EXTRA[k], x, y, s, t, MOOD["happy"], g, 0, math.sin(t * 5 + i) * 6, .35 + .5 * abs(math.sin(t * 8 + i)), 0, (g, 0), seed=i, dim=lerp(.45, .85, u))
    op, rd = X.mouth(who, t); L = X.look[who]; x, y, s = W / 2, 760, 1.55; person(c, L, x, y, s, t, mood("sad", "regretful", .3), .05, .15 + .2 * u + op * .08, 2, op, rd, (0, .3), seed=2, tear=.9 * ss(ramp(t, d + .7, .8)), light=("#9cb4ff", .25, 1)); mx, my, ro = lerp(x, x - 130, u), lerp(y + 20, 1300, u), lerp(0, -14, u); hx, hy = mx - 190, my + 400; limb(c, L, ((x - 340, 1260), (x - 520, 1640), (hx, hy)), 165)
    with at(c, mx, my, 1.6, ro):
        F_ = path(("M", -128, -60), ("C", -132, 60, -80, 168, 0, 172), ("C", 80, 168, 132, 60, 128, -60), ("C", 120, -190, -120, -190, -128, -60), "Z"); c.drawLine(-66, 110, -112, 262, line("#8a5c48", 18)); c.save(); c.translate(6, 10); c.drawPath(F_, fill("#000000", .3, 14)); c.restore(); c.drawPath(F_, fill("#fff3df")); [c.drawArc(box(q * 50 - 32, -46, q * 50 + 32, 18), 200, 140, False, line("#3b2523", 11)) for q in (-1, 1)]; [c.drawCircle(q * 76, 38, 22, fill("#ff9f9a", .6, 6)) for q in (-1, 1)]; c.drawPath(path(("M", -66, 56), ("Q", 0, 80, 66, 56), ("Q", 48, 134, 0, 134), ("Q", -48, 134, -66, 56), "Z"), fill("#8a2f3a")); c.drawPath(path(("M", -58, 61), ("Q", 0, 83, 58, 61), ("L", 50, 80), ("Q", 0, 98, -50, 80), "Z"), fill("#ffffff"))
    palm(c, L, hx, hy + 20, 1.4, 12, "fist"); c.restore(); vignette(c, .55)


# ---------- tập 9
def tablephone(c, t, D, p, X):
    """Chiếc điện thoại trên bàn, hai bàn tay (cô bên trái, anh bên phải). mode: grab (anh với tới, cô kéo về) · lay (cô mở khoá, đặt xuống) · pick (anh cầm lên, khựng ở stop) · putdown (anh đặt xuống) · push (anh đẩy trả, khoá đóng lại). at, dur"""
    G, B = girl_boy(X); F, M = X.look[G], X.look[B]; md = p["mode"]; g = p.get("at", .2); u = io(ramp(t, g, p.get("dur", .7))); v = io(ramp(t, g + .9, .6)); T = TONES[p.get("tone", "night")]; c.save(); cam(c, t, D, "push", .12); full(c, vgrad(0, H, mix(T[0], "#000000", .1), T[1])); c.drawRect(box(-600, 420, W + 600, 3400), vgrad(420, 1900, "#7a5348", "#3f2833")); [c.drawLine(-600, 600 + i * 210, W + 600, 570 + i * 210, line("#000000", 5, .12)) for i in range(7)]; glow(c, W / 2, 700, 900, T[3], .3)
    lk, lit, s, fh, mh = 1, 1, .62, None, None
    if md == "grab": x, y, ro = lerp(480, 300, v), 800, lerp(6, -12, v); fh = (x - 110, y + 190); mh = (lerp(1300, 760, u) + 70 * v, 860 - 20 * u)
    elif md == "lay": x, y, ro = lerp(120, 540, u), lerp(1100, 800, u), lerp(-30, 4, u); fh = (lerp(x - 110, -380, v), lerp(y + 190, 1200, v)); lk = 1 - ss(ramp(t, g + .55, .35)); s = lerp(.74, .62, u)
    elif md == "pick": k = p.get("stop", NEVER); r_ = io(ramp(min(t, k), g + .55, .8)); x, y, ro, s = lerp(540, 600, r_) + math.sin(t * 34) * 3 * (t > k), lerp(800, 700, r_), lerp(4, -8, r_), lerp(.62, .76, r_); mh = (lerp(1400, x + 190, u), y + 210); lk = 0
    elif md == "putdown": x, y, ro, s = lerp(640, 540, u), lerp(660, 800, u), lerp(-10, 5, u), lerp(.76, .62, u); mh = (lerp(x + 190, 1500, v), y + 210); lk = 0; lit = 1 - ss(ramp(t, g + .8, .5))
    else: x, y, ro = lerp(660, 400, u), 800, lerp(8, -5, u); mh = (lerp(x + 250, 1150, v), y + 110); fh = (lerp(-260, x - 120, io(ramp(t, g + .5, .6))), y + 190); lk = ss(ramp(t, g + .75, .35)); lit = .55 + .45 * lk
    with at(c, x + 16, y + 26, s, ro): c.drawRRect(rr(-300, -590, 600, 1190, 84), fill("#000000", .45, 30))
    if fh: limb(c, F, ((-460, 1560), (-200, 1370), (fh[0] - 30, fh[1] + 40)), 165)
    grip = mh and md in ("pick", "putdown")
    if grip: limb(c, M, ((1540, 1600), (1330, 1400), (mh[0] + 60, mh[1] + 50)), 195)
    phone(c, x, y, s, lambda q: private_ui(q, t, lk), ro, lit=max(.12, lit), g=.28)
    if md == "lay": z = math.sin(math.pi * ramp(t, g + .4, 1.3)); z > .02 and lock_icon(c, x, y, 1.7 * z, 1 - lk)
    if md == "push" and lk > 0: lock_icon(c, x, y, 1.6 * back(ramp(t, g + .75, .35)), 1 - lk)
    for h, L, q, w in ((fh, F, 1, 40), (mh if grip else None, M, -1, 46)):      # bốn ngón tựa lên mép máy, ngón cái ở dưới
        if not h: continue
        c.drawCircle(h[0] - q * 18, h[1] + 24, 92 if q > 0 else 106, fill(L["skin"]))
        for k in range(4): yy = h[1] - 110 + k * (w + 8); x2 = h[0] + q * (104 - 14 * (k == 3)); [c.drawLine(h[0] - q * 30, yy + 14, x2, yy, line(col, ww)) for col, ww in ((mix(L["skin"], L["shade"], .55), w + 6), (L["skin"], w))]; c.drawCircle(x2 + q * 4, yy, w * .28, fill("#ffe3d6", .8))
    if mh and not grip: limb(c, M, ((1540, 1400), (1290, 1180), (mh[0] + 90, mh[1] + 14)), 195); palm(c, M, mh[0] + 80, mh[1] + 10, 1.85, -86, "open" if md == "grab" else "flat")
    c.restore(); vignette(c, .5)


def privacy(c, t, D, p, X):
    """Trong máy có những ngăn riêng: công việc, gia đình, bạn bè; mỗi ngăn một ổ khoá. who, items = [[icon, giây]] (friends = hai người bạn)"""
    def ui(q):
        q.drawRect(skia.Rect.MakeWH(560, 1150), vgrad(0, 1150, "#232a4d", "#12131f"))
        for i, (k, g) in enumerate(p["items"]):
            u = back(ramp(t, g, .35), 1.2)
            if u <= .01: continue
            with at(q, 280, 250 + i * 290, u):
                q.drawRRect(rr(-236, -118, 472, 236, 44), fill(("#4a63b8", "#b0697f", "#5f94a8")[i % 3])); q.drawCircle(-120, 0, 84, fill("#ffffff", .95)); lock_icon(q, 130, -16, 1.0 * back(ramp(t, g + .2, .3)), 0)
                if k == "friends": [person(q, EXTRA[e], -120 + dx, -4, .20, t, MOOD["happy"], body=False, seed=j) for j, (e, dx) in enumerate((("ban_nu", -34), ("ban_nam", 34)))]
                else: sy(q, k, -120, 2, 1.1, t)
    c.save(); px = cam(c, t, D, "push", .06); room(c, t, TONES["night"], px, .6, 0, 9); held(c, t, dict(who=p["who"]), X, ui); c.restore(); motes(c, t, "#bcd0ff", 14, .25); vignette(c, .5)


def surveil(c, t, D, p, X):
    """Bị theo dõi từng bước: camera quay theo, vòng kính lúp soi cuộc gọi, vị trí, người gặp. who, items = [[icon, giây]] (icon: call pin friends)"""
    who = p["who"]; I = p["items"]; n = sum(t > q[1] for q in I); c.save(); cam(c, t, D, "push", .12); full(c, vgrad(0, H, "#1b2044", "#06070f")); c.drawRect(box(-600, 1400, W + 600, 3400), fill("#0b0c1a")); gx = W / 2 + math.sin(t * 1.3) * 50; gy = 1400; spot(c, gx, gy + 10, 210, "#ff8a7a", .20 + .1 * n)
    for i, (x, y) in enumerate(((70, 260), (1010, 230), (60, 800), (1020, 800))):
        u = back(ramp(t, .05 + i * .15, .3), 1); ty = gy - 600
        if u <= .01: continue
        ln = math.hypot(gx - x, ty - y)
        with at(c, x, y, 1, math.degrees(math.atan2(ty - y, gx - x))):
            c.scale(u, u); c.drawPath(path(("M", 60, -14), ("L", ln, -120), ("L", ln, 120), ("L", 60, 14), "Z"), P(Shader=skia.GradientShader.MakeLinear([(60, 0), (ln, 0)], [rgb("#ff5a5a", .42), rgb("#ff5a5a", .04)]), AntiAlias=True)); c.drawRRect(rr(-70, -44, 128, 88, 18), fill("#dfe4f2")); c.drawRRect(rr(50, -32, 34, 64, 8), fill("#3b3f63")); c.drawCircle(68, 0, 20, fill("#0c0d18")); c.drawCircle(68, 0, 9, fill("#ff4a4a", .6 + .4 * math.sin(t * 9 + i)))
    op, rd = X.mouth(who, t); stand(c, X.look[who], gx, gy, 1.02, t, 1, 0, "self", .22, -.1, freq=5, m=mood("confused", "sad", n / len(I)), yaw=.3 * math.sin(t * 3), pitch=.05 + .25 * n / len(I) + op * .1, op=op, rnd=rd, gaze=(math.sin(t * 3), 0), light=("#ff8a7a", .22, 0))
    for i, (k, g) in enumerate(I):
        u = back(ramp(t, g, .35))
        if u <= .01: continue
        x, y = ((215, 540), (865, 520), (215, 1110))[i % 3]
        with at(c, x + math.sin(t * 2 + i) * 10, y, u):
            c.drawLine(92, 92, 168, 168, line("#8a5c48", 34)); c.drawCircle(0, 0, 132, fill("#eef3ff", .96)); c.drawCircle(0, 0, 132, line("#c9a24a", 20))
            if k == "friends": [person(c, EXTRA[e], dx, 0, .32, t, MOOD["confused"], body=False, seed=j) for j, (e, dx) in enumerate((("ban_nam", -54), ("ban_nu2", 54)))]
            else: sy(c, k, 0, 0, 1.45, t)
            c.drawArc(box(-106, -106, 106, 106), 200, 50, False, line("#ffffff", 12, .8))
    c.restore(); vignette(c, .6)


def trust(c, t, D, p, X):
    """Lòng tin phải bấm nút mới sáng: ngón tay anh giữ nút thì trái tim sáng, nhả ra là tắt. who, press = [[giây bấm, giây nhả], …]"""
    M = X.look[p["who"]]; on = max(ss(ramp(t, a, .12)) * (1 - ss(ramp(t, b, .18))) for a, b in p["press"]); fl = on * (.9 + .1 * math.sin(t * 40)); c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, H, mix("#0a0b16", "#4a2a48", on), mix("#050610", "#231530", on))); hy = 520; glow(c, W / 2, hy, 900, "#ff8a8a", .75 * fl); c.drawPath(path(("M", W / 2, hy + 230), ("C", W / 2, 920, 330, 900, 350, 1150)), line(mix("#3b3f63", "#ff9f8a", fl * .7), 16)); draw_heart(c, W / 2, hy, 225, mix("#3a3550", ROSE, fl)); c.drawOval(box(W / 2 - 170, hy - 130, W / 2 - 80, hy - 60), fill("#ffffff", .12 + .3 * fl)); c.drawRRect(rr(W / 2 - 48, hy + 196, 96, 62, 14), fill("#5a628c"))
    for i in range(6): g = math.radians(200 + i * 28); c.drawLine(W / 2 + math.cos(g) * 310, hy + math.sin(g) * 310, W / 2 + math.cos(g) * 380, hy + math.sin(g) * 380, line("#ffe2c0", 12, fl))
    c.drawRRect(rr(150, 1200, 400, 170, 50), fill("#2b3052")); c.drawRRect(rr(150, 1200, 400, 60, 30), fill("#3b4270")); d = 26 * on; c.drawOval(box(246, 1152 + d, 454, 1242 + d), fill("#a3303f")); c.drawOval(box(246, 1128 + d, 454, 1214 + d), fill(mix("#c94f5c", "#ff7a7a", on))); hx, hb = 380, 1150 + d - (1 - on) * 120; limb(c, M, ((1480, 1560), (1200, 1330), (hx + 270, hb - 70)), 190); palm(c, M, hx + 270, hb - 80, 1.75, -100, "fist")
    for col, w in ((mix(M["skin"], M["shade"], .45), 60), (M["skin"], 52)): c.drawLine(hx + 150, hb - 96, hx - 10, hb, line(col, w))
    c.restore(); vignette(c, .5 + .25 * (1 - on))


# ---------- tập 10
def promo(c, t, D, p, X):
    """Tin vui trên điện thoại: huy hiệu ngôi sao đi lên, pháo giấy. who"""
    def ui(q):
        q.drawRect(skia.Rect.MakeWH(560, 1150), vgrad(0, 1150, "#4a63d8", "#8a5bc8")); glow(q, 280, 470, 420, "#fff3cf", .6); [q.drawRRect(rr(70 + i * 150, 1040 - (i + 1) * 80, 120, 80 * (i + 1) + 140, 12), fill("#ffffff", .22 + .12 * i)) for i in range(3)]
        with at(q, 280, lerp(700, 470, out(ramp(t, .1, .6))), back(ramp(t, .12, .4)) * (1 + .04 * math.sin(t * 6))): [q.drawPath(path(("M", s * 60, 90), ("L", s * 110, 230), ("L", s * 50, 200), ("L", s * 10, 220), "Z"), fill("#e0697a")) for s in (-1, 1)]; q.drawCircle(0, 0, 150, fill("#e5a52f")); q.drawCircle(0, 0, 124, fill("#fff3cf")); sy(q, "star", 0, 4, 1.75, t)
        r = random.Random(3)
        for i in range(34):
            k = (t * r.uniform(.3, .6) + r.random()) % 1
            with at(q, r.uniform(0, 560), k * 1150, 1, t * 200 + i * 40): q.drawRect(box(-9, -5, 9, 5), fill(("#ffd166", "#ff6f7d", "#4fd0c0", "#ffffff")[i % 4]))
    c.save(); px = cam(c, t, D, "push", .10); room(c, t, TONES["warm"], px, 1, 0, 8); held(c, t, dict(who=p["who"], enter=p.get("enter", True)), X, ui, glowc="#ffd9a0"); c.restore(); motes(c, t, "#ffe2c0", 20, .5); vignette(c, .35)


def climb(c, t, D, p, X):
    """Ba năm cố gắng: cô leo từng bậc, qua ba lá cờ, gần chạm tới ngôi sao. who, go = [từ, đến] (0–1)"""
    who = p["who"]; u = lerp(*p.get("go", [.1, .95]), io(ramp(t, 0, D * .85))); n, sx, sh = 12, 150, 118; X0, Y0 = -260, 1640; q = u * (n - 1); x, y = X0 + q * sx, Y0 - q * sh; mv = t < D * .85; c.save(); full(c, vgrad(0, H, "#262f66", "#c9788a")); r = random.Random(6); [c.drawCircle(r.random() * W, r.random() * 900, r.uniform(1.5, 4), fill("#ffffff", .5 + .4 * math.sin(t * 2 + i))) for i in range(40)]; c.translate(W / 2, 860); c.scale(.92, .92); c.translate(-x - 110, -y + 330); tx, ty = X0 + (n + .6) * sx, Y0 - (n - 1) * sh - 560; glow(c, tx, ty, 720, "#ffe2a8", .8); sy(c, "star", tx, ty, 2.6 + .1 * math.sin(t * 4), t)
    for i in range(n + 4): yy = Y0 - min(i, n - 1) * sh; c.drawRect(box(X0 + i * sx - 75, yy, X0 + i * sx + 3000, 6000), fill(mix("#4a4f8a", "#e09a8a", i / n))); c.drawRect(box(X0 + i * sx - 75, yy, X0 + i * sx + 75, yy + 12), fill("#ffffff", .35))
    for j, i in enumerate((3, 6, 9)): fx, fy = X0 + i * sx + 52, Y0 - i * sh; up = ss(cl((q - i + .6) / .8)); c.drawLine(fx, fy, fx, fy - 330, line("#f4efe6", 9)); yy = fy - lerp(110, 326, up); w = math.sin(t * 5 + j) * 10; c.drawPath(path(("M", fx, yy), ("Q", fx + 60, yy - 20 + w, fx + 124, yy + 10), ("L", fx + 100, yy + 42), ("L", fx + 124, yy + 80), ("Q", fx + 60, yy + 56 + w, fx, yy + 76), "Z"), fill(("#4fb3a5", "#f2a13b", "#ff6f7d")[j]))
    op, rd = X.mouth(who, t); stand(c, X.look[who], x, Y0 - (int(q) + ss(q - int(q))) * sh - abs(math.sin(math.pi * q)) * 26, .98, t, 1, 0, "swing" if mv else "side", .5 * mv, .3, freq=8, m=mood("calm", "happy", u), yaw=.4, pitch=-.15 + op * .1, op=op, rnd=rd, gaze=(.5, -.4), light=("#ffe2a8", .3, 1)); c.restore(); motes(c, t, "#ffe2c0", 26, .4); vignette(c, .35)


def balloons(c, t, D, p, X):
    """Từng ước mơ phải buông tay: bóng bay (icon) của cô lần lượt bay mất; từ reveal sáng phía anh: bóng của anh còn nguyên. who, other, items = [[icon, giây buông]], reveal"""
    who, ot = p["who"], p["other"]; I = p["items"]; pair = "reveal" in p; rv = ss(ramp(t, p.get("reveal", NEVER), .6)); lost = sum(ss(ramp(t, q[1], .5)) for q in I) / len(I); sg = X.side[who]; gy, S = 1420, .96; COL = ("#ff6f7d", "#f2b13b", "#3fbfae", "#8f9dff"); c.save(); cam(c, t, D, "push", .08); full(c, vgrad(0, H, mix("#3a4a8a", "#1a1f42", lost), mix("#c9889a", "#3a3458", lost)))
    for i in range(5): x, y = (i * 310 + t * 18) % 1400 - 160, 240 + i * 170; c.drawOval(box(x - 130, y - 30, x + 130, y + 30), fill("#ffffff", .10, 14))
    c.drawRect(box(-600, 1400, W + 600, 3400), fill("#1e1c36")); gap = 140 if pair else 190; R = 74 * S

    def bunch(x, f, items, own):
        hx, hy = x + f * R, gy - 632 * S
        for i, (k, g) in enumerate(items):
            u = max(0, t - g) if own else 0; bx = cl(hx + (i - (len(items) - 1) / 2) * gap, 110, 970) + math.sin(t * 1.3 + i) * 12 + u * 60 * math.sin(i * 2 + 1); by = 500 - (i % 2) * 150 + math.sin(t * 1.7 + i) * 10 - 340 * u * (1 + .5 * u); al = 1 - ramp(u, .9, .6)
            if by < -400 or al <= 0: continue
            ex, ey = (hx, hy) if u <= 0 else (bx - 10 + math.sin(t * 6) * 16, by + 330); c.drawPath(path(("M", bx, by + 96), ("Q", (bx + ex) / 2 + 14, (by + ey) / 2 + 60, ex, ey)), line("#f4efe6", 4, .8 * al))
            with at(c, bx, by, 1, math.sin(t * 1.5 + i) * 4, al): col = COL[i % 4]; c.drawPath(path(("M", 0, 104), ("C", -120, 40, -100, -104, 0, -104), ("C", 100, -104, 120, 40, 0, 104), "Z"), fill(col)); c.drawPath(path(("M", -11, 110), ("L", 11, 110), ("L", 0, 92), "Z"), fill(mix(col, "#000000", .2))); c.drawCircle(0, -6, 54, fill("#ffffff", .92)); sy(c, k, 0, -4, .68, t); c.drawOval(box(-66, -78, -44, -40), fill("#ffffff", .4))
    x1 = W / 2 + (sg * 250 if pair else -20); f1 = -sg
    if rv > .01:
        x2 = W / 2 - sg * 250; c.saveLayerAlpha(None, int(255 * rv)); glow(c, x2, 900, 620, "#ffd9a0", .35); bunch(x2, sg, [["work", 0], ["game", 0], ["house", 0]], False); o2, r2 = X.mouth(ot, t); stand(c, X.look[ot], x2, gy, S, t, sg, 2, "hold", 0, 0, reach=(74, -262), m=MOOD["silent"], yaw=.35, pitch=o2 * .1, op=o2, rnd=r2, gaze=(.6, 0)); c.restore()
    bunch(x1, f1, I, True); op, rd = X.mouth(who, t); em = ss(ramp(t, I[-1][1] + .3, .6)); stand(c, X.look[who], x1, gy, S, t, f1, 0, "hold", 0, .1 * em, reach=(lerp(74, 66, em), lerp(-262, -90, em)), m=mood("calm", "sad", lost), yaw=.35, pitch=lerp(-.25, .35, em) + op * .1, op=op, rnd=rd, gaze=(.5, lerp(-.6, .6, em)), tear=.8 * em, light=("#9cb4ff", .2, 0)); c.restore(); motes(c, t, "#dfe6ff", 16, .3); vignette(c, .4 + .15 * lost)


def daybreak(c, t, D, p, X):
    """Sang hôm sau: đêm chuyển sáng trên thành phố."""
    u = io(ramp(t, 0, D * .9)); s = day_sky(lerp(.12, .36, u)); c.save(); cam(c, t, D, "push", .06); full(c, vgrad(0, 1500, s[0], s[1])); x, y = 700, lerp(1500, 560, u); glow(c, x, y, 800, "#ffe08a", .7); c.drawCircle(x, y, 96, fill("#fff0b8")); [c.drawOval(box(q + t * 30 - 160, yy, q + t * 30 + 160, yy + 70), fill("#ffffff", .5 * u, 12)) for q, yy in ((200, 420), (820, 300), (500, 700))]; bench_city(c, mix("#171c3c", "#7f97b8", u)); c.drawRect(box(-600, 1560, W + 600, 3400), fill(mix("#101329", "#6f8399", u)))
    for bx, by in ((300, 560), (380, 610), (250, 640)): bx += t * 60; f = math.sin(t * 9 + by) * 8; c.drawPath(path(("M", bx - 26, by + f), ("Q", bx - 10, by - 16, bx, by), ("Q", bx + 10, by - 16, bx + 26, by + f)), line("#2b2f4a", 6, u))
    c.restore(); vignette(c, .3)


def lift(c, t, D, p, X):
    """Thang máy văn phòng: cửa mở, cô mặc đồ công sở bước vào. who, wear, open, at; out 1 = đứng trong thang, sau lưng là thành phố rực nắng"""
    L = {**X.look[p["who"]], **p.get("wear", {})}; o = io(ramp(t, p.get("open", .1), .6)); ot = p.get("out"); c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, 1500, "#dfe6ee", "#a9b6c8")); c.drawRect(box(-600, 1500, W + 600, 3400), fill("#8794a8")); x0, x1, y0, y1 = 210, 870, 330, 1500; c.drawRect(box(x0 - 40, y0 - 40, x1 + 40, y1), fill("#6f7d94")); c.save(); c.clipRect(box(x0, y0, x1, y1)); c.drawRect(box(x0, y0, x1, y1), vgrad(y0, y1, "#fff0d0", "#d9b184")); glow(c, W / 2, 480, 640, "#fff6dc", .8)
    if ot: c.save(); c.translate(0, -60); c.drawRect(box(x0, 0, x1, 1600), vgrad(300, 1500, "#8fcdf0", "#fff0c8")); bench_city(c, "#9db6d0"); c.restore(); glow(c, 700, 620, 620, "#fff0b8", .8); stand(c, L, W / 2, 1500, 1.12, t, 1, 0, "side", 0, 0, m=MOOD["happy"], yaw=.2, pitch=-.05, gaze=(.2, -.1), light=("#fff0b8", .3, 1))
    else: [c.drawLine(x, y0, x, y1, line("#c99b68", 4, .5)) for x in (375, 540, 705)]; c.drawRRect(rr(x0 + 20, 1060, x1 - x0 - 40, 22, 11), fill("#b98c5c"))
    c.restore(); w = (x1 - x0) / 2 * (1 - o); [(c.drawRect(box(m, y0, n, y1), fill("#b9c6d6")), c.drawLine(e, y0, e, y1, line("#8794a8", 5))) for m, n, e in ((x0, x0 + w, x0 + w), (x1 - w, x1, x1 - w))]; c.drawRRect(rr(955, 820, 70, 150, 16), fill("#6f7d94")); c.drawCircle(990, 862, 18, fill(GOLD)); c.drawCircle(990, 924, 18, fill("#dfe6ee")); c.drawRRect(rr(W / 2 - 70, 226, 140, 46, 12), fill("#3b3f63")); c.drawPath(path(("M", W / 2, 234), ("L", W / 2 + 20, 260), ("L", W / 2 - 20, 260), "Z"), fill(GOLD))
    if not ot: u = io(ramp(t, p.get("at", .5), 1.0)); x, y, s = lerp(-260, W / 2, u), lerp(1640, 1510, u), lerp(1.26, 1.12, u); stand(c, L, x, y, s, t, 1, 0, "side", .4 * (u < 1), 0, freq=7, m=mood("calm", "happy", u * .7), yaw=.25, pitch=-.06, gaze=(.4, -.1), light=("#fff0d0", .25, 1)); icon(c, "work", x - 14, y - 310 * s, .95, t)
    c.restore(); vignette(c, .25)


canh.PLACES.update(car=carbg, lift=liftbg)
canh.KINDS.update(pull=pull, mendheart=mendheart, muted=muted, leavedoor=leavedoor, gaming=gaming, gamepad=gamepad, chore=chore, mindload=mindload, shift=shift, mess=mess, handover=handover, homejob=homejob, banquet=banquet, carout=carout, carin=carin, secret=secret, mask=mask, tablephone=tablephone, privacy=privacy, surveil=surveil, trust=trust, promo=promo, climb=climb, balloons=balloons, daybreak=daybreak, lift=lift)
