"""Cảnh đời sống + ẩn dụ cho tập 2–5 (tiền bạc, riêng tư, ranh giới, lắng nghe). Không dùng chữ. Cùng quy ước: f(c, t, D, p, X)."""
import copy, math, random
import skia
from ve import *
import canh
from canh import TONES, GOLD, ROSE, NEVER, full, motes, room, sofa, vignette, cam, avatar, draw_heart, held, window
from canh_dien import tiny_bubble, icon, day_sky, bowl, bench, scribble
from dang import sit, stand, palm, limb, gesture

F, M = LOOK["female"], LOOK["male"]
EXTRA = dict(ban_nu=dict(F, hair="#7a3f2c", shine="#a9674a", top="#f2b84b", top2="#cf932c"), ban_nu2=dict(F, hair="#1f2230", shine="#4a5070", top="#8f7bd0", top2="#6d5aae"), ban_nam=dict(M, hair="#3a2a22", shine="#5d4536", top="#d96b5b", top2="#ab4c40"), ban_nam2=dict(M, hair="#24222e", top="#e8eef6", top2="#b9c6da"),
             sep=dict(M, hair="#4b4f5c", shine="#7d8292", top="#2c3148", top2="#1d2134", inner="#f2d06b"), nu_khac=dict(F, hair="#4a2c24", shine="#7b5140", top="#f7c6cf", top2="#d99aa8"), nam_khac=dict(M, hair="#2a211d", top="#f4f4f8", top2="#c7cbda"))
def who_(X, k): return X.look.get(k) or EXTRA[k]
def say(X, k, t): return X.mouth(k, t) if k in X.look else (max(0, math.sin(t * 8 + len(k))) * .45 * (math.sin(t * 1.7 + len(k)) > -.2), 0)
def mute(X):
    """Cùng bối cảnh nhưng mọi người khép miệng: hình trong hồi tưởng không được nhép theo lời đang kể."""
    Y = copy.copy(X); Y.mouth = lambda who, t: (0.0, 0.0); return Y
def spot(c, x, y, w, col, a): c.drawOval(skia.Rect.MakeLTRB(x - w, y - w * .16, x + w, y + w * .16), fill(col, a, 18)); c.drawPath(path(("M", x - w * .22, -300), ("L", x + w * .22, -300), ("L", x + w, y), ("L", x - w, y), "Z"), P(Shader=skia.GradientShader.MakeLinear([(0, -300), (0, y)], [rgb(col, a * .9), rgb(col, a * .12)]), AntiAlias=True))


def sym(c, k, x, y, s=1.0, t=0.0):
    """Biểu tượng vẽ tay: house bulb rice parents check book coin gear ticket cup card + các icon cũ"""
    with at(c, x, y, s):
        if k == "house": c.drawPath(path(("M", -58, 0), ("L", 0, -54), ("L", 58, 0), "Z"), fill("#e0697a")); c.drawRect(skia.Rect.MakeXYWH(-42, -2, 84, 56), fill("#fff3df")); c.drawRRect(rr(-13, 16, 26, 38, 4), fill("#9a6246")); c.drawRect(skia.Rect.MakeXYWH(18, 8, 16, 16), fill("#7fb6e0"))
        elif k == "rice": bowl(c, 0, 6, .56, 1, t, "#6fa8dc"); c.drawCircle(0, -14, 26, fill("#fffdf6"))
        elif k == "parents":
            for q, h in ((-1, "#8b8f9c"), (1, "#a9a3ad")): c.drawPath(path(("M", q * 26 - 30, 54), ("C", q * 26 - 30, 10, q * 26 + 30, 10, q * 26 + 30, 54), "Z"), fill("#5f8f7c" if q < 0 else "#b4708a")); c.drawCircle(q * 26, -14, 25, fill(h)); c.drawCircle(q * 26, -7, 20, fill("#f0c6a6"))
            draw_heart(c, 0, -50, 16, ROSE)
        elif k == "bulb": glow(c, 0, -10, 90, "#ffe08a", .7); c.drawCircle(0, -14, 36, fill("#ffe08a")); c.drawRRect(rr(-17, 18, 34, 30, 7), fill("#8d93ad")); c.drawLine(-9, -10, 0, 4, line("#c98a2c", 5)); c.drawLine(9, -10, 0, 4, line("#c98a2c", 5))
        elif k == "check":
            c.drawRRect(rr(-42, -54, 84, 108, 10), fill("#fffaf0")); c.drawRRect(rr(-18, -64, 36, 20, 8), fill("#8d93ad"))
            for j in range(3): y0 = -24 + j * 28; c.drawPath(path(("M", -30, y0), ("L", -22, y0 + 8), ("L", -8, y0 - 10)), line("#c43c4e", 6)); c.drawLine(2, y0, 30, y0, line("#b9bccb", 7))
        elif k == "book": c.drawRRect(rr(-48, -38, 96, 76, 8), fill("#5b8def")); c.drawRect(skia.Rect.MakeXYWH(-40, -30, 80, 60), fill("#fffaf0")); c.drawLine(0, -34, 0, 34, line("#c9c6d4", 5)); [c.drawLine(q * 8, -14 + j * 18, q * 32, -14 + j * 18, line("#b9bccb", 5)) for q in (-1, 1) for j in (0, 1)]
        elif k == "coin": c.drawCircle(0, 0, 34, fill("#e5a52f")); c.drawCircle(0, 0, 25, fill("#ffd166")); c.drawCircle(0, 0, 10, fill("#e5a52f"))
        elif k == "ticket": c.drawRRect(rr(-52, -30, 104, 60, 10), fill("#e0697a")); [c.drawCircle(-18, j * 14, 4, fill("#ffffff", .8)) for j in (-1, 0, 1)]; c.drawCircle(18, 0, 13, fill("#fff3d6"))
        elif k == "cup": c.drawPath(path(("M", -28, -34), ("L", 28, -34), ("L", 20, 46), ("L", -20, 46), "Z"), fill("#f6efe2")); c.drawRect(skia.Rect.MakeXYWH(-25, -6, 50, 26), fill("#a9713f")); c.drawRRect(rr(-34, -46, 68, 16, 7), fill("#6b4a34"))
        elif k == "ear": draw_heart(c, 0, 0, 40, ROSE); c.drawArc(skia.Rect.MakeLTRB(-70, -50, 70, 50), -40, 80, False, line("#ffffff", 7, .8)); c.drawArc(skia.Rect.MakeLTRB(-70, -50, 70, 50), 140, 80, False, line("#ffffff", 7, .8))
        else: icon(c, k, 0, 0, 1, t)


def receipt(c, x, y, s, L, t, rot=0):
    """Hoá đơn cuộn dài, không chữ: chỉ vạch, hàng cuối đỏ."""
    with at(c, x, y, s, rot):
        n = max(90, L); z = [("M", -62, 0), ("L", 62, 0), ("L", 62, n)]; [z.append(("L", 62 - (i + 1) * 124 / 8, n + (12 if i % 2 == 0 else 0))) for i in range(8)]; c.save(); c.translate(6, 8); c.drawPath(path(*z, "Z"), fill("#000000", .25, 8)); c.restore(); c.drawPath(path(*z, "Z"), fill("#fffdf6")); y0 = 26
        while y0 < n - 46: c.drawLine(-46, y0, 2, y0, line("#b9bccb", 7)); c.drawLine(26, y0, 46, y0, line("#8d93ad", 7)); y0 += 26
        c.drawLine(-46, n - 24, -6, n - 24, line("#c43c4e", 10)); c.drawLine(16, n - 24, 46, n - 24, line("#c43c4e", 10))


def venue(c, t, T, px, place, sky=0.0):
    """Nền cảnh rộng: restaurant cafe street office hoặc phòng ở nhà."""
    if place == "street":
        full(c, vgrad(0, 1560, "#141a3c", "#4a3558")); bench_city(c, "#1c2248"); c.drawRect(skia.Rect.MakeLTRB(-600, 1560, W + 600, 3400), fill("#2b2338")); c.drawRRect(rr(60 + px * .4, 470, 960, 120, 18), fill("#c9574f")); [c.drawRect(skia.Rect.MakeXYWH(60 + px * .4 + i * 160, 470, 80, 120), fill("#fff3df")) for i in range(6)]
        for i in range(6): c.drawOval(skia.Rect.MakeXYWH(60 + px * .4 + i * 160, 560, 160, 60), fill("#c9574f" if i % 2 else "#fff3df"))
        for i in range(9): x = 40 + i * 125; y = 700 + 30 * math.sin(i * 2.2); c.drawLine(x, 600, x, y, line("#1a1526", 4)); glow(c, x, y, 150, "#ffcf7a", .55 + .1 * math.sin(t * 3 + i)); c.drawCircle(x, y, 13, fill("#fff3d6"))
    elif place == "office":
        full(c, vgrad(0, 1500, "#39435e", "#20273f")); c.drawRect(skia.Rect.MakeLTRB(-600, 1500, W + 600, 3400), fill("#171c30")); [window(c, 70 + i * 350 + px * .3, 330, 260, 420, TONES["cold"], .75, 3 + i) for i in range(3)]; [c.drawRect(skia.Rect.MakeXYWH(90 + i * 380, 60, 240, 22), fill("#e9f2ff")) or glow(c, 210 + i * 380, 80, 300, "#dfeaff", .35) for i in range(3)]
    else: room(c, t, T, px, .9, sky, 0, place, 1560)


def bench_city(c, col):
    r = random.Random(5); x = -700
    while x < W + 700:
        w = r.uniform(90, 170); h = r.uniform(260, 620); c.drawRect(skia.Rect.MakeXYWH(x, 1560 - h, w + 2, h), fill(col)); [c.drawRect(skia.Rect.MakeXYWH(x + r.uniform(12, w - 26), 1590 - h + k * 66, 14, 18), fill("#ffd58a", .7)) for k in range(int(h // 70)) if r.random() < .5]; x += w


def dishes(c, x, y, kind, t):
    if kind == "noodle": [bowl(c, x + q * 100, y - 20, .72, 1, t + q, "#e9eef7" if q < 0 else "#6fa8dc") for q in (-1, 1)]
    elif kind == "coffee": [sym(c, "cup", x + q * 105, y - 46, .85, t) for q in (-1, 1)]
    elif kind == "fine":
        c.drawOval(skia.Rect.MakeLTRB(x - 96, y - 30, x + 96, y + 4), fill("#f6f3ee")); c.drawOval(skia.Rect.MakeLTRB(x - 56, y - 40, x + 56, y - 8), fill("#b4563f")); c.drawCircle(x + 26, y - 34, 11, fill("#7fb069"))
        for q in (-1, 1): c.drawLine(x + q * 138, y - 4, x + q * 138, y - 50, line("#dfe6f5", 5)); c.drawPath(path(("M", x + q * 138 - 24, y - 112), ("L", x + q * 138 + 24, y - 112), ("C", x + q * 138 + 22, y - 44, x + q * 138 - 22, y - 44, x + q * 138 - 24, y - 112), "Z"), fill("#e8f0ff", .35)); c.drawPath(path(("M", x + q * 138 - 22, y - 88), ("L", x + q * 138 + 22, y - 88), ("C", x + q * 138 + 18, y - 46, x + q * 138 - 18, y - 46, x + q * 138 - 22, y - 88), "Z"), fill("#a83246"))


def table2(c, t, D, p, X):
    """Hai người ngồi đối diện qua bàn. place (restaurant cafe street), a / b (trái / phải; có thể là ban_nu ban_nam nu_khac nam_khac), mood_a/b → mood2_a/b từ turn, food (fine coffee noodle), away_a / away_b (quay mặt đi từ giây), laugh,
    bill = [[giây, vị trí −1..1, độ dài]] hoá đơn trượt qua lại và dài ra, card (giây b rút thẻ trả, lấp lánh), hold (giây nắm tay), eat, phone_b / phone_a, tone"""
    a, b = p.get("a", X.pair[0]), p.get("b", X.pair[1]); T = TONES[p.get("tone", "warm" if p.get("place") != "restaurant" else "night")]; c.save(); px = cam(c, t, D, p.get("cam", "push"), p.get("zoom", .10)); venue(c, t, T, px, p.get("place", X.place), p.get("sky", 0)); c.translate(px, -70); ty, sy, S = 1262, 1370, 1.18; tn = ramp(t, p.get("turn", D * .5), .5); hd = io(ramp(t, p.get("hold", NEVER), .7)); lg = p.get("laugh", 0)
    c.drawOval(skia.Rect.MakeLTRB(60, 1588, 1020, 1640), fill("#000000", .3, 16)); wood = "#8a5c48" if p.get("place") != "street" else "#4f8fb5"
    for q, k, w in ((-1, "a", a), (1, "b", b)):
        x = W / 2 + q * 300; c.drawRRect(rr(x - 92 + q * 14, sy - 4, 184, 28, 10), fill(mix(wood, "#000000", .25))); c.drawLine(x - 66 + q * 14, sy + 20, x - 74 + q * 14, 1612, line(mix(wood, "#000000", .4), 15)); c.drawLine(x + 66 + q * 14, sy + 20, x + 74 + q * 14, 1612, line(mix(wood, "#000000", .4), 15)); 
        if p.get("place") != "street": c.drawRRect(rr(x + q * 96 - 11, sy - 250, 22, 270, 10), fill(mix(wood, "#000000", .3)))
        aw = io(ramp(t, p.get("away_" + k, NEVER), .5)); op, rd = say(X, w, t); pose = "phone" if p.get("phone_" + k) else "cross" if aw > .5 else "none" if hd > 0 else "eat" if p.get("eat") else "table"
        sit(c, who_(X, w), x, sy, S, t, -q, 0 if q < 0 else 2, pose, .25 * (1 - aw) + .15 * lg * math.sin(t * 5 + q), 1, m=mood(p.get("mood_" + k, "normal"), p.get("mood2_" + k), tn), yaw=lerp(.5, -.75, aw), pitch=.1 + op * .1 + .3 * aw, op=op if not lg else max(op, .5 * abs(math.sin(t * 6 + q))), rnd=rd, gaze=(lerp(.6, -.6, aw), .15), light=("#9cc4ff", .24, 0) if pose == "phone" else None)
    c.drawRect(skia.Rect.MakeXYWH(W / 2 - 16, ty, 32, 340), fill(mix(wood, "#000000", .35))); c.drawRRect(rr(W / 2 - 110, 1590, 220, 22, 11), fill(mix(wood, "#000000", .35))); c.drawRRect(rr(W / 2 - 238, ty, 476, 30, 14), fill(wood)); c.drawRRect(rr(W / 2 - 238, ty, 476, 11, 6), fill(mix(wood, "#ffffff", .2))); dishes(c, W / 2, ty, p.get("food", "fine"), t)
    if hd > 0:
        for q, w in ((1, b), (-1, a)): L = who_(X, w); hx = lerp(W / 2 + q * 180, W / 2 + q * 14, hd); limb(c, L, ((W / 2 + q * 232, ty - 92), (W / 2 + q * 200, ty - 4), (hx + q * 40, ty - 26)), 46); palm(c, L, hx + q * 44, ty - 26, .44, -q * 84, "flat", q)
        glow(c, W / 2, ty - 40, 260, "#ffd9a0", .5 * hd)
    B = p.get("bill", [])
    if B and t > B[0][0]:
        x0, l0 = B[0][1], 60
        for k, (g, xx, ln) in enumerate(B): u = io(ramp(t, g, .42)); x0, l0 = lerp(x0, xx, u), lerp(l0, ln, u)
        receipt(c, W / 2 + x0 * 150, ty - 62, 1.0, l0, t, 3 * math.sin(t * 2))
    ca = ramp(t, p.get("card", NEVER), .4)
    if ca > 0:
        x, y = W / 2 + 90, ty - 250 * back(ca); L = who_(X, b); limb(c, L, ((W / 2 + 232, ty - 120), (W / 2 + 220, ty - 60), (x + 34, y + 74)), 46); palm(c, L, x + 34, y + 70, .46, -30, "fist"); glow(c, x, y, 260, GOLD, .7)
        with at(c, x, y, 1.2, -12): c.drawRRect(rr(-64, -40, 128, 80, 12), vgrad(-40, 40, "#ffe08a", "#d99a2b")); c.drawRect(skia.Rect.MakeXYWH(-64, -20, 128, 16), fill("#6b4a1c", .7)); c.drawRRect(rr(-50, 10, 30, 18, 4), fill("#fff3d0"))
        for i in range(8): g = i * .785 + t; c.drawCircle(x + math.cos(g) * 120, y + math.sin(g) * 90, 5 + 3 * math.sin(t * 8 + i), fill("#fff6cf"))
    if lg: [draw_heart(c, W / 2 + math.sin(t * 2 + i * 2) * 150, 1000 - ((t * .35 + i / 5) % 1) * 420, 15, ROSE, .7 * math.sin(math.pi * ((t * .35 + i / 5) % 1))) for i in range(5 if p.get("hearts") else 0)]
    motes(c, t, T[3], 18, .3); vignette(c, p.get("vig", .4)); c.restore()


def thought(c, t, D, p, X):
    """Điều đang nghĩ / thấy / nhớ: khung lớn phía trên chiếu một cảnh khác, người nghĩ ở dưới. who, mood → mood2, panel = {kind, p, at, y (tâm cắt), z}, jealous / warm đổi màu viền"""
    who = p["who"]; q = p["panel"]; warm = p.get("glow", "#8f9dff"); c.save(); cam(c, t, D, "push", .08); full(c, vgrad(0, H, "#232850", "#0c0f22")); u = out(ramp(t, q.get("at", .1), .5)); op, rd = X.mouth(who, t); sd = X.side[who]
    person(c, X.look[who], W / 2 - sd * -60, 1180, 1.02, t, mood(p.get("mood", "disappointed"), p.get("mood2"), ramp(t, p.get("turn", D * .5), .5)), -sd * .3, -.42 * u + op * .1, wob(t, 5), op, rd, (-sd * .25, -.75 * u), seed=0 if X.look[who]["long"] else 2, tear=p.get("tear", 0), light=(warm, .3 * u, 0)); w, h = 860, 800
    for i in range(3): c.drawCircle(W / 2 - sd * -60 + sd * -(40 + i * 40), 985 - i * 24, 10 + i * 6, fill("#e6ecff", .8 * ramp(t, .05 + i * .07, .2)))
    with at(c, W / 2, 500, lerp(.5, 1, u), 0, cl(u * 1.5)):
        glow(c, 0, 0, 900, warm, .35); c.save(); c.clipRRect(rr(-w / 2, -h / 2, w, h, 90), skia.ClipOp.kIntersect, True); z = q.get("z", .86); c.scale(z, z); c.translate(-W / 2, -q.get("y", 1080)); canh.KINDS[q["kind"]](c, max(0, t - q.get("at", .1)) + q.get("t", 0), q.get("D", D), q["p"], mute(X)); c.restore(); c.drawRRect(rr(-w / 2, -h / 2, w, h, 90), line("#e6ecff", 10, .9))
    c.restore(); vignette(c, .4)


def wallet(c, t, D, p, X):
    """Tháng này đi chơi gần chục lần, lần nào cũng một người trả: tiền bay khỏi ví hoá thành món ăn, vé phim… ví xẹp dần. out = [giây đầu, giây cuối], n"""
    a, b = p.get("out", [.2, D * .8]); n = p.get("n", 9); K = ("rice", "cup", "ticket", "beer", "rice", "ticket", "cup", "rice", "beer", "ticket"); c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, H, "#2f3868", "#12152c")); glow(c, W / 2, 1000, 800, "#6f8cff", .25); g = [a + (b - a) * i / (n - 1) for i in range(n)]; left = sum(t < q for q in g) / n; fl = 1 - left; y = 1130
    for i, q in enumerate(g):
        u = ramp(t, q, .75)
        if u <= 0: continue
        col = i % 5; tx, ty = 150 + col * 195, 300 + (i // 5) * 215; x = lerp(W / 2, tx, out(u)); yy = lerp(y - 120, ty, out(u)) - 60 * math.sin(math.pi * u)
        if u < .6: c.save(); c.translate(x, yy); c.rotate(u * 220 + i * 30); c.drawRRect(rr(-62, -32, 124, 64, 8), fill("#7fb98a")); c.drawRRect(rr(-52, -23, 104, 46, 6), line("#4f8a62", 4)); c.drawCircle(0, 0, 14, fill("#4f8a62")); c.restore()
        else: k = back((u - .6) / .4); c.drawCircle(x, yy, 78 * k, fill("#ffffff", .95)); sym(c, K[i % 10], x, yy + 4, .92 * k, t)
    with at(c, W / 2, y, 1 + .02 * math.sin(t * 9) * left, -3 * fl):
        c.drawOval(skia.Rect.MakeLTRB(-330, 210, 330, 270), fill("#000000", .35, 18)); h = lerp(1, .55, fl); c.drawRRect(rr(-320, -150 * h, 640, 110, 34), fill("#5b3526"))
        for i in range(round(6 * left)): c.drawRRect(rr(-270 + i * 8, -190 * h + i * 12, 520, 120, 10), fill(mix("#7fb98a", "#5f9a70", i / 6)))
        c.drawPath(path(("M", -330, -110 * h), ("C", -200, -70 * h + 40 * fl, 200, -70 * h + 40 * fl, 330, -110 * h), ("L", 330, 200), ("C", 330, 230, 310, 240, 290, 240), ("L", -290, 240), ("C", -310, 240, -330, 230, -330, 200), "Z"), fill("#8a5436")); c.drawRRect(rr(-306, -60 * h + 30, 612, 246 - 30 * h, 22), line("#c08a5e", 5, .8)); c.drawRRect(rr(210, 30, 150, 74, 30), fill("#6b3f2a")); c.drawCircle(262, 67, 15, fill(GOLD))
    v = ramp(t, g[-1] + .35, .4)
    if v: mx = W / 2 + math.sin(t * 3) * 130; my = y - 190 - 80 * v + math.sin(t * 5) * 20; f = abs(math.sin(t * 22)); [c.drawOval(skia.Rect.MakeLTRB(mx + min(0, q * 34 * f), my - 18, mx + max(0, q * 34 * f), my + 14), fill("#d9d4e6", .9 * v)) for q in (-1, 1)]; c.drawLine(mx, my - 14, mx, my + 18, line("#8d86a3", 7, v))      # con ngài bay ra từ ví rỗng
    motes(c, t, "#aebcff", 16, .25); vignette(c, .45); c.restore()


def burden(c, t, D, p, X):
    """Gánh nặng: từng khối (icon) rơi xuống đè lên tay một người, người oằn dần. who, items = [[icon, giây]], mood"""
    who = p["who"]; L = X.look[who]; c.save(); n = sum(t > q[1] for q in p["items"]); sh = sum(12 * math.exp(-(t - q[1] - .28) * 9) for q in p["items"] if t > q[1] + .28); cam(c, t, D, "push", .08); c.translate(math.sin(t * 70) * sh * .5, abs(math.sin(t * 55)) * sh); full(c, vgrad(0, H, "#2b3260", "#0f1228")); spot(c, W / 2, 1500, 330, "#b9c8ff", .20); sq = sum(ss(ramp(t, q[1] + .28, .25)) for q in p["items"]); k = 1 - .055 * sq; op, rd = X.mouth(who, t); gy = 1480
    c.save(); c.translate(W / 2, gy); c.scale(1 + .015 * sq, k); stand(c, L, 0, 0, 1.12, t, 1, 2 if not L["long"] else 0, "carry", 0, .25 * math.sin(t * 2.2) * sq * .3, m=mood("frustrated", "sad", cl(sq / len(p["items"]))), yaw=.15, pitch=.1 + .12 * sq + op * .1, op=op, rnd=rd, gaze=(0, -.2 + .2 * sq), tear=.3 * (sq > 2.5)); c.restore(); base = gy - 940 * k
    for i, (ic, q) in enumerate(p["items"]):
        if t < q: continue
        u = ramp(t, q, .28); yy = lerp(-300, base - 82 - i * 168, u * u); w = 300 - i * 22
        with at(c, W / 2 + (i % 2 * 2 - 1) * 12 * (i > 0) + math.sin(t * 2.2) * 5 * i, yy, 1, math.sin(t * 2.2 + i) * 1.6 + (i % 2 * 2 - 1) * 2): c.drawRRect(rr(-w / 2 + 6, -76, w, 164, 22), fill("#000000", .3, 12)); c.drawRRect(rr(-w / 2, -82, w, 164, 22), fill(("#6c7bb8", "#8a6fb0", "#b0697f", "#5f94a8")[i % 4])); c.drawRRect(rr(-w / 2, -82, w, 46, 22), fill("#ffffff", .10)); c.drawCircle(0, 0, 70, fill("#ffffff", .94)); sym(c, ic, 0, 4, .9, t)
    motes(c, t, "#aebcff", 14, .25); vignette(c, .55); c.restore()


def shrink(c, t, D, p, X):
    """Hết tiền → thấy mình nhỏ đi: anh lộn túi rỗng ngoài phố lạnh, càng lúc càng bé trước ô cửa sáng nơi cô ngồi chờ. who, other, at (giây bắt đầu bé lại)"""
    u = io(ramp(t, p.get("at", .6), D - p.get("at", .6) - .3)); c.save(); cam(c, t, D, "push", .06); full(c, vgrad(0, 1560, "#10142e", "#2a2c55")); bench_city(c, "#171c3c"); c.drawRect(skia.Rect.MakeLTRB(-600, 1500, W + 600, 3400), fill("#1a1a30")); z = lerp(.9, 1.12, u)
    with at(c, 560, 640, z):
        glow(c, 0, 100, 1000, "#ffb865", .5); c.drawRRect(rr(-380, -420, 760, 860, 26), fill("#4a2f35")); c.save(); c.clipRRect(rr(-350, -390, 700, 800, 14), skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(-400, -400, 400, 450), vgrad(-400, 450, "#ffcf8a", "#d9805a")); [c.drawCircle(-260 + i * 130, -250 + 30 * (i % 2), 20, fill("#fff6dc")) or glow(c, -260 + i * 130, -250, 160, "#fff0b8", .5) for i in range(5)]
        person(c, X.look[p["other"]], 40, -20, 1.0, t, MOOD["normal"], -.5, .1, 4, gaze=(-.5, .1)); c.drawRect(skia.Rect.MakeLTRB(-400, 330, 400, 460), fill("#8a5436")); sym(c, "cup", -190, 290, 1.1, t); c.restore(); c.drawLine(0, -390, 0, 410, line("#4a2f35", 14))
    s = lerp(1.28, .60, u); op, rd = X.mouth(p["who"], t); spot(c, 400, 1500, 200 * s, "#9cb4ff", .14); stand(c, X.look[p["who"]], 400, 1500, s, t, 1, 2, "pockets", 0, .25 * u, m=mood("disappointed", "sad", u), yaw=.2, pitch=.2 + .5 * u + op * .1, op=op, rnd=rd, gaze=(.2, .6), light=("#ffb865", .3, 1)); q = ramp(t, .35, 1.3)
    if 0 < q < 1: x = 400 + 90 * s + q * 330; c.save(); c.translate(x, 1480 - abs(math.sin(q * 9)) * 120 * (1 - q)); c.rotate(q * 900); sym(c, "coin", 0, 0, .62); c.restore()
    motes(c, t, "#9cb4ff", 22, .35); vignette(c, .55); c.restore()


def noodle(c, t, D, p, X):
    """Cuối tháng ăn mì gói: một mình trong phòng tối, ngày trôi qua cửa sổ, vỏ hộp mì chồng cao dần; điện thoại sáng tim hẹn hò, anh gượng cười nhận lời. who, days [bắt đầu, xong], n, ping"""
    a, b = p.get("days", [.4, D * .6]); n = p.get("n", 5); u = ramp(t, a, b - a); pg = p.get("ping", NEVER); v = ss(ramp(t, pg + .15, .4)); L = X.look[p["who"]]; ph = (.0 + u * n) % 1; sky = .5 - .5 * math.cos(ph * 2 * math.pi) if 0 < u < 1 else 0; T = tuple(mix(x, y, sky * .5) for x, y in zip(TONES["dark"], TONES["day"])); c.save(); px = cam(c, t, D, p.get("cam", "pull"), .20); room(c, t, T, px, .25, sky, 0, "living_room", 1560); c.translate(0, -60); k = min(n, int(u * n + .001))
    with at(c, 250 + px, 560): c.drawRRect(rr(-120, -150, 240, 290, 14), fill("#f4efe6")); c.drawRRect(rr(-120, -150, 240, 62, 14), fill("#c9574f")); [c.drawRRect(rr(-98 + i % 5 * 41, -66 + i // 5 * 48, 30, 34, 6), fill("#cfc9d8")) for i in range(20)]; [(c.drawLine(-98 + i % 5 * 41, -64 + i // 5 * 48, -68 + i % 5 * 41, -34 + i // 5 * 48, line("#c43c4e", 7)), c.drawLine(-68 + i % 5 * 41, -64 + i // 5 * 48, -98 + i % 5 * 41, -34 + i // 5 * 48, line("#c43c4e", 7))) for i in range(20 - n, 20 - n + k)]
    c.drawOval(skia.Rect.MakeLTRB(170, 1575, 960, 1640), fill("#000000", .35, 16)); op, rd = X.mouth(p["who"], t); sit(c, L, 800, 1370, 1.2, t, -1, 2, "phone" if v > .5 else "eat", .5, 1, m=mood("sad", "calm", v), yaw=.45, pitch=.5 - .1 * v + op * .1, op=op, rnd=rd, gaze=(.5, .6), light=("#ff9fb0", .4 * v, 0) if v else ("#9db6ff", .2, -1)); c.drawRRect(rr(700, 1366, 190, 28, 10), fill("#4b3344")); [c.drawLine(x, 1390, x, 1612, line("#33232f", 14)) for x in (716, 874)]
    c.drawRRect(rr(190, 1262, 480, 28, 12), fill("#6b4a52")); [c.drawLine(x, 1290, x, 1612, line("#4b3344", 16)) for x in (222, 640)]
    def cup(x, y, full_): c.drawPath(path(("M", x - 52, y - 92), ("L", x + 52, y - 92), ("L", x + 38, y), ("L", x - 38, y), "Z"), fill("#e9674f")); c.drawRect(skia.Rect.MakeXYWH(x - 47, y - 62, 94, 22), fill("#ffd166")); c.drawOval(skia.Rect.MakeLTRB(x - 54, y - 102, x + 54, y - 82), fill("#fff3df" if full_ else "#5b2b28"))
    for i in range(k): cup(262 + (i % 2) * 112, 1262 - (i // 2) * 84 + (0 if t > a + (i + 1) * (b - a) / n + .15 else -30), False)
    cup(570, 1262, True); [c.drawPath(path(("M", 555 + i * 22, 1150), ("C", 575 + i * 22, 1110, 535 + i * 22, 1080, 558 + i * 22, 1030)), line("#ffffff", 9, .22 + .1 * math.sin(t * 2 + i), 5)) for i in range(2)]
    q = ramp(t, pg, .35)
    if q: x, y = 560, 1010 - 60 * back(q); glow(c, x, y, 330, "#ff9fb0", .6); tiny_bubble(c, x, y, 1.35 * back(q), "#e0697a", math.sin(t * 5) * 3, 1, 2)
    motes(c, t, T[3], 14, .25); c.restore(); vignette(c, .6)


def ring_pos(i, n=6): return ((200, 340), (880, 310), (925, 740), (850, 1170), (230, 1150), (155, 760))[i % 6]
FRIENDS = ("ban_nu", "ban_nam", "ban_nu2", "ban_nam2", "nu_khac", "nam_khac")


def whisper(c, t, D, p, X):
    """Cả nhóm bạn đều biết: avatar bạn bè bật lên quanh một người, tin nhắn chuyền tay nhau, ai cũng nhìn vào giữa. who, at [giây đầu, cuối]"""
    who = p["who"]; a, b = p.get("at", [.3, D * .7]); c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, H, "#2a2f5c", "#0c0f22")); op, rd = X.mouth(who, t); n = 6; g = [a + (b - a) * i / (n - 1) for i in range(n)]; k = sum(t > q for q in g); person(c, X.look[who], W / 2, 790, 1.12, t, mood("confused", "frustrated", ramp(t, b, .4)), math.sin(t * 2.4) * .45, op * .1, wob(t, 5) * 2, op, rd, (math.sin(t * 2.4), 0), seed=2)
    for i in range(k):                                                       # tin chuyền vòng quanh
        j = (i + 1) % n
        if j < k: u = (t * 1.1 + i * .37) % 1; (x, y), (xx, yy) = ring_pos(i), ring_pos(j); tiny_bubble(c, lerp(x, xx, u), lerp(y, yy, u) - 70 * math.sin(math.pi * u), .62 * math.sin(math.pi * u) ** .5, ("#4f7cff", "#e0697a", "#8f7bd0")[i % 3], 0, 1, i)
    for i in range(k): x, y = ring_pos(i); u = back(ramp(t, g[i], .3)); y += math.sin(t * 2 + i) * 7; avatar(c, EXTRA[FRIENDS[i]], x, y, 104 * u, bg=("#8db5bd", "#b8a4d6", "#e2b07a")[i % 3]); c.drawCircle(x, y, 106 * u, line("#ffffff", 8)); c.drawCircle(x + 76 * u, y - 76 * u, 22 * u, fill(ROSE)); c.drawCircle(x + 76 * u, y - 76 * u, 9 * u, fill("#ffffff"))
    vignette(c, .4); c.restore()


def private_ui(c, t, lock):
    """Khung chat riêng không chữ; lock 1 = khoá, 0 = bung."""
    c.drawRect(skia.Rect.MakeWH(560, 1150), vgrad(0, 1150, "#1c1f30", "#12131f")); c.drawRect(skia.Rect.MakeWH(560, 178), fill("#242841")); c.drawRRect(rr(150, 104, 170, 24, 12), fill("#8f96b8"))
    for i, (mine, y) in enumerate(((0, 250), (1, 400), (0, 550), (0, 690), (1, 840))): tiny_bubble(c, 400 if mine else 160, y, 1.45, "#4f7cff" if mine else "#3a3f5c", 0, 1, 2 if i == 3 else i % 2)
    lock_icon(c, 470, 112, .62, 1 - lock)


def lock_icon(c, x, y, s, op=0.0, col=GOLD):
    with at(c, x, y, s): c.save(); c.translate(-30 * op, -22 * op); c.rotate(-28 * op); c.drawPath(path(("M", -30, 0), ("L", -30, -26), ("C", -30, -74, 30, -74, 30, -26), ("L", 30, 0)), line("#dfe4f5", 15)); c.restore(); c.drawRRect(rr(-48, -8, 96, 78, 16), fill(col if op < .5 else "#c43c4e")); c.drawCircle(0, 26, 11, fill("#5b3526")); c.drawRRect(rr(-5, 28, 10, 24, 4), fill("#5b3526"))


def leak(c, t, D, p, X):
    """Chụp màn hình tin riêng rồi gửi vào nhóm: chớp máy ảnh, khoá bung, bản sao bay tới từng người bạn. shot (giây chụp); back = 1: thu hồi, bản sao bay về, khoá đóng lại."""
    s = p.get("shot", .6); bk = p.get("back"); c.save(); cam(c, t, D, "push", .06); full(c, vgrad(0, H, "#262c56", "#0d1024")); lk = ss(ramp(t, s + .7, .4)) if bk else 1 - back(ramp(t, s, .3)); held(c, t, dict(who=p["who"], enter=p.get("enter", False)), X, lambda q: private_ui(q, t, cl(lk)), s=.80); P0 = (W / 2, 760)
    for i in range(6):
        x, y = ((135, 330), (940, 310), (125, 720), (945, 700), (135, 1120), (930, 1240))[i]; d = s + .22 + i * .10; u = io(ramp(t, d, .5)); u = 1 - u if bk else u; av = 1 if bk else back(ramp(t, d - .15, .3)); e = EXTRA[FRIENDS[i]]; avatar(c, e, x, y, 82 * av, bg=("#8db5bd", "#b8a4d6", "#e2b07a")[i % 3]); c.drawCircle(x, y, 84 * av, line("#ffffff", 7, av))
        if .01 < u: X0, Y0 = lerp(P0[0], x, u), lerp(P0[1], y + 60, u) - 120 * math.sin(math.pi * u); c.save(); c.translate(X0, Y0); c.rotate((1 - u) * 50 * (i % 2 * 2 - 1)); z = lerp(.5, .30, u) * cl(u * 5); c.scale(z, z); c.drawRRect(rr(-150, -190, 300, 380, 24), fill("#fffaf0")); c.drawRRect(rr(-134, -174, 268, 348, 16), fill("#1c1f30")); tiny_bubble(c, -20, -90, 1.0, "#3a3f5c", k=0); tiny_bubble(c, 30, 10, 1.0, "#4f7cff", k=1); tiny_bubble(c, -20, 110, 1.0, "#3a3f5c", k=2); c.restore()
    f = t - s
    if 0 < f < .4 and not bk: full(c, fill("#ffffff", .9 * (1 - f / .4) ** 2))
    vignette(c, .4); c.restore()


def halfstory(c, t, D, p, X):
    """Chuyện kể một phía: tấm ảnh hai người cãi nhau bị xé đôi, nửa của người kể rơi vào bóng tối, bạn bè chỉ thấy nửa còn lại. hide (mã người bị giấu), cut (giây); back = 1: hai nửa ghép lại, cả hai dịu đi."""
    a, b = X.pair; bk = p.get("back"); u = io(ramp(t, p.get("cut", .8), .8)); u = 1 - u if bk else u; hd = p["hide"]; c.save(); cam(c, t, D, "push", .08); full(c, vgrad(0, H, "#2a2f5c", "#0d1024")); glow(c, W / 2, 640, 900, "#ffcf9a" if bk else "#8f9dff", .3); cy = 640; Z = [(W / 2 + (18 if i % 2 else -18), cy - 330 + i * 60) for i in range(12)]; calm = 1 - u if bk else 0
    for q, w in ((-1, a), (1, b)):
        h = w == hd; c.save(); c.translate(q * (20 * u + (80 * u if h else 0)), (560 * u * u if h else 0)); c.translate(W / 2 + q * 200, cy); c.rotate(q * (24 * u if h else 3 * u)); c.translate(-W / 2 - q * 200, -cy); z = skia.Path(); z.moveTo(*Z[0]); [z.lineTo(*k) for k in Z[1:]]; z.lineTo(W / 2 + q * 410, cy + 330); z.lineTo(W / 2 + q * 410, cy - 330); z.close(); c.drawPath(z, fill("#fffaf0")); c.save(); c.clipPath(z, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(W / 2 - 386, cy - 306, W / 2 + 386, cy + 306), vgrad(cy - 306, cy + 306, mix("#a8485a", "#e0a27c", calm), mix("#5b2b4a", "#b8687a", calm))); c.clipRect(skia.Rect.MakeLTRB(W / 2 - 386, cy - 306, W / 2 + 386, cy + 306)); L = X.look[w]; sm = X.mouth(w, t)
        person(c, L, W / 2 + q * 195, cy - 20, .88, t, mood("angry", "calm", calm), -q * .62, 0, 0, max(sm[0], (1 - calm) * (.3 + .5 * abs(math.sin(t * 9 + q)))), 0, (-q * .6, 0), seed=0 if q < 0 else 2)
        if calm < .5: scribble(c, W / 2 + q * 120, cy - 235, .8, t + q)
        c.restore(); c.restore()
        if h and u > 0: full(c, P(Shader=skia.GradientShader.MakeRadial((W / 2 + q * 300, 1330), 520, [rgb("#05060f", .92 * u), rgb("#05060f", 0)], [.3, 1]), AntiAlias=True))
    for i in range(3): v = back(ramp(t, .15 + i * .1, .3)); x = 540 + (i - 1) * lerp(240, 195, u) - (1 if hd == b else -1) * 175 * u; avatar(c, EXTRA[FRIENDS[i]], x, 1240, 84 * v, bg=("#8db5bd", "#b8a4d6", "#e2b07a")[i]); c.drawCircle(x, 1240, 86 * v, line("#ffffff", 7))
    vignette(c, .4); c.restore()


def accuse(c, t, D, p, X):
    """Ra đường vẫn bị bạn của người yêu chỉ trỏ: anh cúi đầu đi giữa hai hàng người. who, at (giây tay chỉ giơ lên)"""
    who = p["who"]; c.save(); cam(c, t, D, "push", .16); full(c, vgrad(0, 1500, "#34406e", "#8a6a86")); bench_city(c, "#2a3158"); c.drawRect(skia.Rect.MakeLTRB(-600, 1500, W + 600, 3400), fill("#23263f")); u = ramp(t, p.get("at", .6), .25); gy = 1500
    for i, (x, f, s) in enumerate(((60, 1, .86), (1020, -1, .86))): stand(c, EXTRA[("ban_nu2", "ban_nam2")[i]], x, gy - 30, s, t + i, f, i, "point" if u > .4 + i * .3 else "side", 0, .3 * u, m=MOOD["angry"], yaw=.5, op=.5 * abs(math.sin(t * 8 + i)) * u, dim=.25)
    op, rd = X.mouth(who, t); stand(c, X.look[who], lerp(500, 560, t / D), gy + 10, 1.06, t, 1, 2, "side", .22, .5 * u, freq=6, m=mood("normal", "sad", u), yaw=.2, pitch=.2 + .6 * u + op * .1, op=op, rnd=rd, gaze=(.1, .7 * u))
    for i, (x, f, s) in enumerate(((210, 1, 1.02), (900, -1, 1.02))): stand(c, EXTRA[("ban_nu", "ban_nam")[i]], x, gy + 70, s, t + i * 2, f, i + 2, "point" if u > .2 + i * .3 else "side", 0, .4 * u, m=MOOD["angry"], yaw=.5, op=.6 * abs(math.sin(t * 7 + i * 2)) * u)
    for i, (x, y) in enumerate(((300, 600), (790, 580), (115, 690), (975, 680))):
        v = back(ramp(t, p.get("at", .6) + .12 + i * .12, .28))
        if v > 0: 
            with at(c, x, y, v): c.drawPath(path(("M", -20, 50), ("L", (30 if x < 540 else -30), 110), ("L", 30, 50), "Z"), fill("#ffffff")); c.drawRRect(rr(-100, -60, 200, 124, 56), fill("#ffffff")); scribble(c, 0, 0, .8, t + i)
    vignette(c, .5); c.restore()


def monster(c, t, D, p, X):
    """Trong mắt bạn bè anh vẫn là con quỷ: con mắt khổng lồ, trong tròng mắt anh hoá quỷ; dưới đất anh thật nhỏ bé, buồn. who, at (giây hoá quỷ)"""
    who = p["who"]; L = X.look[who]; u = ss(ramp(t, p.get("at", D * .4), .6)); op_ = back(ramp(t, .1, .5), 1) * (1 - .9 * blink_at(t, p.get("at", D * .4))); c.save(); cam(c, t, D, "pull", .22); full(c, vgrad(0, H, "#1a1f42", "#07080f")); cx, cy = W / 2, 600; h = max(.04, op_); glow(c, cx, cy, 900, mix("#8f9dff", "#ff3b4e", u), .35); e = path(("M", cx - 470, cy), ("C", cx - 240, cy - 340 * h, cx + 240, cy - 340 * h, cx + 470, cy), ("C", cx + 240, cy + 310 * h, cx - 240, cy + 310 * h, cx - 470, cy), "Z"); c.drawPath(e, fill("#eef0ff")); c.save(); c.clipPath(e, skia.ClipOp.kIntersect, True); R = 238
    c.drawCircle(cx, cy, R + 16, fill("#2a2146")); c.save(); z = skia.Path(); z.addCircle(cx, cy, R); c.clipPath(z, skia.ClipOp.kIntersect, True); c.drawRect(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), vgrad(cy - R, cy + R, mix("#6b5bd0", "#7a0f22", u), mix("#3a2f7a", "#1a0208", u)))
    if u > 0: [c.drawPath(path(("M", cx - 170 + i * 68, cy + 250), ("Q", cx - 190 + i * 68 + math.sin(t * 7 + i) * 24, cy + 130, cx - 150 + i * 68, cy + 20 - 60 * math.sin(t * 5 + i * 2) ** 2), ("Q", cx - 110 + i * 68, cy + 140, cx - 110 + i * 68, cy + 250), "Z"), fill("#ff5a3c", .55 * u, 5)) for i in range(6)]
    person(c, dict(L, skin=mix(L["skin"], "#d9483f", .65 * u), shade=mix(L["shade"], "#7a1220", .7 * u), top=mix(L["top"], "#2a0a12", .8 * u)), cx, cy - 10, .92, t, mood("calm", "angry", u), 0, 0, 0, .55 * u * abs(math.sin(t * 6)), 0, seed=2)
    for q in (-1, 1): k = back(ramp(t, p.get("at", D * .4) + .25, .35)); k and c.drawPath(path(("M", cx + q * 40, cy - 150), ("C", cx + q * 70, cy - 210 * k - 10, cx + q * 120, cy - 215 * k, cx + q * 112, cy - 255 * k + 20), ("C", cx + q * 160, cy - 190 * k, cx + q * 130, cy - 120, cx + q * 96, cy - 108), "Z"), fill("#f3dcc0"))
    c.restore(); c.drawCircle(cx - 120, cy - 130, 34, fill("#ffffff", .85)); c.restore(); c.drawPath(e, line("#0d0b1c", 16)); [c.drawLine(cx + q * 94, cy - 250 * h + abs(q) * 22 * h, cx + q * 112, cy - 330 * h + abs(q) * 22 * h, line("#0d0b1c", 12)) for q in (-3, -2, -1, 0, 1, 2, 3)]
    op, rd = X.mouth(who, t); spot(c, cx, 1440, 190, "#9cb4ff", .22); stand(c, L, cx, 1440, .68, t, 1, 2, "side", 0, .1, m=mood("sad", "silent", .3), yaw=.1, pitch=-.35 + .8 * ss(ramp(t, D * .7, .8)), op=op, rnd=rd, gaze=(0, lerp(-.8, .6, ss(ramp(t, D * .7, .8))))); vignette(c, .6); c.restore()


def blink_at(t, a): return cl(1 - abs(t - a) / .16)


def keep(c, t, D, p, X):
    """Cùng giữ chuyện riêng: dây nối thành tim rồi khoá lại."""
    canh.threads(c, t, D, p, X); k = ramp(t, p.get("lock", D * .6), .4)
    if k > 0: c.save(); cam(c, t, D, "push", .06); glow(c, W / 2, 500, 260, GOLD, .6 * k); lock_icon(c, W / 2, 480, 1.5 * back(k), 1 - ss(ramp(t, p.get("lock", D * .6) + .35, .25)) if k < 1 else 1 - ss(ramp(t, p.get("lock", D * .6) + .35, .25))); c.restore()


def bed(c, t, D, p, X):
    """11 giờ đêm trên giường: phone = người cầm máy cười một mình, máy rung tin tới tấp; người kia nằm thức nhìn sang. phone (mã), pings [giây], col (màu tin)"""
    ph = p["phone"]; a, b = X.pair; T = TONES["dark"]; c.save(); px = cam(c, t, D, "push", .10); full(c, vgrad(0, 1300, "#1b2044", "#12152e")); window(c, 640 + px * .3, 210, 300, 360, T, 0, 4); cx, cy = 270 + px * .3, 390; c.drawCircle(cx, cy, 128, fill("#f4efe6")); c.drawCircle(cx, cy, 128, line("#3d4373", 14)); [c.drawLine(cx + math.sin(i * .5236) * 102, cy - math.cos(i * .5236) * 102, cx + math.sin(i * .5236) * 114, cy - math.cos(i * .5236) * 114, line("#4a4f6d", 7)) for i in range(12)]; c.drawLine(cx, cy, cx + math.sin(math.radians(330)) * 62, cy - math.cos(math.radians(330)) * 62, line("#2b2f4a", 12)); c.drawLine(cx, cy, cx + math.sin(t * .1) * 92, cy - math.cos(t * .1) * 92, line("#2b2f4a", 7)); c.drawCircle(cx, cy, 10, fill(ROSE))
    c.drawRRect(rr(-40, 640, 1160, 700, 70), fill("#4b3550")); [c.drawRRect(rr(-10 + i * 375, 670, 350, 400, 46), fill("#5b4262")) for i in range(3)]; [c.drawRRect(rr(60 + i * 490, 800, 470, 300, 90), fill("#cfd3ea")) for i in (0, 1)]; hit = min([abs(t - g - .1) for g in p.get("pings", [])] or [9]); bz = math.sin(t * 90) * 5 * (hit < .22)
    for q, w in ((-1, a), (1, b)):
        op, rd = X.mouth(w, t); me = w == ph; x = W / 2 + q * 235; person(c, X.look[w], x, 850, .92, t, MOOD["calm"] if me else mood("silent", p.get("mood", "disappointed"), ramp(t, .5, .6)), q * .12 if me else -q * .6, .42 if me else 0, q * -2, op, rd, (0, .8) if me else (-q * .8, .25), seed=0 if q < 0 else 2, light=("#9cc4ff", .55, 0) if me else ("#9cc4ff", .16, -q), dim=.22 if not me else .08)
    c.drawPath(path(("M", -400, 1190), ("C", 100, 1120, 300, 1180, 540, 1150), ("C", 800, 1120, 1000, 1180, 1500, 1150), ("L", 1500, 2600), ("L", -400, 2600), "Z"), fill("#59639a")); c.drawPath(path(("M", -400, 1190), ("C", 100, 1120, 300, 1180, 540, 1150), ("C", 800, 1120, 1000, 1180, 1500, 1150)), line("#8f98cc", 40)); [c.drawPath(path(("M", 180 + i * 240, 1240), ("Q", 150 + i * 250, 1500, 220 + i * 230, 1900)), line("#48518a", 9, .7)) for i in range(4)]
    x = W / 2 + (-1 if ph == a else 1) * 235; L = X.look[ph]
    with at(c, x + bz, 1210, .95): limb(c, L, ((188, -52), (232, 120), (72, 50)), 84); glow(c, 0, -80, 360, "#a9c6ff", .6); c.drawRRect(rr(-70, -130, 140, 260, 26), fill("#23242f")); c.drawRRect(rr(-64, -124, 128, 248, 22), fill("#3a3d4e")); c.drawRRect(rr(-52, -112, 46, 62, 16), fill("#23242f")); [c.drawCircle(-29, -96 + k * 28, 9, fill("#0c0d14")) for k in (0, 1)]; [c.drawRRect(rr(-88, -30 + k * 33, 74, 28, 14), fill(L["skin"])) for k in range(4)]; c.drawPath(path(("M", 78, 92), ("Q", 88, 20, 68, -34)), line(L["skin"], 32))
    for i, g in enumerate(p.get("pings", [])):
        u = ramp(t, g, 1.7)
        if 0 < u < 1: tiny_bubble(c, x + math.sin(u * 4 + i * 2) * 24 + (165 if i % 2 else -190), 1040 - 620 * out(u), .95 * back(ramp(t, g, .25)), p.get("col", "#f2a13b"), math.sin(t * 4 + i) * 6, 1 - ramp(u, .7, .3), i)
    motes(c, t, "#9db6ff", 14, .2); vignette(c, .6); c.restore()


def album(c, t, D, p, X):
    """Ảnh cũ rơi xuống bàn: quen nhau từ trước. items = [{a, b, at, near (0 xa–1 sát)}]"""
    c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, H, "#6a4a52", "#3a2a3c")); [c.drawLine(-300, 160 + i * 230, W + 300, 120 + i * 230, line("#000000", 5, .14)) for i in range(9)]; n = len(p["items"])
    for i, q in enumerate(p["items"]):
        u = ramp(t, q["at"], .35)
        if u <= 0: continue
        x, y, ro = ((350, 480, -9), (740, 640, 7), (520, 1020, -3))[i % 3]; s = lerp(1.6, 1, out(u)); BG = (("#8ec5e8", "#cfe8d0"), ("#f2b98a", "#e58a7a"), ("#8a7bd0", "#e08aa0"))[i % 3]
        with at(c, x, y, s, ro + (1 - out(u)) * 25, cl(u * 2)):
            c.drawRRect(rr(-218, -228, 452, 510, 12), fill("#000000", .35, 16)); c.drawRRect(rr(-226, -240, 452, 510, 12), fill("#fffaf0")); R = skia.Rect.MakeLTRB(-200, -214, 200, 196); c.drawRect(R, vgrad(-214, 196, *BG)); c.save(); c.clipRect(R); c.drawCircle(110, -140, 40, fill("#fff3cf", .9)); g = lerp(112, 78, q.get("near", 0)); [person(c, who_(X, q[k]), sg * g, -30, .58, t, MOOD["happy"], -sg * .3 * q.get("near", 0), 0, -sg * 8 * q.get("near", 0), seed=3 + sg) for k, sg in (("a", -1), ("b", 1))]; c.restore()
    vignette(c, .5); c.restore()


def line_(c, t, D, p, X):
    """Đâu là ranh giới: vạch sáng trên sàn giữa tình bạn và tình yêu. mode blur: bạn khác giới lấn dần, vạch chập chờn rồi tắt, người yêu chìm vào tối · mode draw: hai người nắm tay, vạch được vẽ lại, bạn vẫy chào ở bên kia. me (người giữa), love, friend, at"""
    me, lv, fr = p["me"], p["love"], p.get("friend", "ban_nu"); dr = p.get("mode") == "draw"; u = io(ramp(t, p.get("at", .8), D - p.get("at", .8) - .5)) if not dr else io(ramp(t, p.get("at", .5), .9)); c.save(); cam(c, t, D, "push" if dr else "pull", .12); full(c, vgrad(0, H, *(("#5b3f66", "#b8687a") if dr else ("#1c2148", "#080a18")))); c.drawRect(skia.Rect.MakeLTRB(-600, 1180, W + 600, 3400), fill("#3a2744" if dr else "#0d1024")); gy = 1430; S = 1.02; sgn = -1 if X.side[lv] < 0 else 1; px = lambda v: W / 2 + sgn * v
    x_me = 20 if dr else lerp(40, -60, u); x_lv = 225 if dr else lerp(250, 370, u); x_fr = -320 if dr else lerp(-380, -300, u); xl = -170 if dr else lerp(-150, 170, u); fl = 1 if dr else (1 - u) * (.55 + .45 * (math.sin(t * 23) > -.3)); k = u if dr else 1; A, B = (px(xl * .86), 1190), (px(xl * lerp(.86, 1.25, k)), lerp(1190, 1660, k))
    c.drawLine(*A, *B, line("#ffe9a8", 46, .45 * fl, 16)); c.drawLine(*A, *B, line("#fff6d8", 13, fl)); [spot(c, px(x), gy, 170, col, a) for x, col, a in ((x_lv, "#ffd9a0" if dr else "#9cb4ff", .3 if dr else .30 * (1 - .8 * u)), (x_me, "#ffd9a0", .28), (x_fr, "#ffd9a0", .22 if dr else .28))]
    for w, x, f, pose, m, seed, dm in ((fr, x_fr, sgn, "wave" if dr else "side", MOOD["happy"], 4, .05), (lv, x_lv, -sgn, "hold" if dr else "self", mood("sad", "calm", u) if dr else mood("silent", "sad", u), 0, 0 if dr else .55 * u), (me, x_me, sgn if dr else (-sgn if u > .18 else sgn), "hold" if dr else "side", mood("silent", "calm", u) if dr else mood("calm", "happy", u), 2, 0)):
        op, rd = say(X, w, t) if w in X.look or not dr else (0, 0); rc = ((x_lv - x_me) / 2 / S - 6, -70) if pose == "hold" else None; stand(c, who_(X, w), px(x), gy, S, t, f, seed, pose, 0, .1, reach=rc, m=m, yaw=.45, pitch=op * .1 + (.5 * u if w == lv and not dr else 0), op=op, rnd=rd, gaze=(.5, .1), dim=dm, tear=.6 * u if w == lv and not dr else 0)
    if not dr: [tiny_bubble(c, px(lerp(x_fr, x_me, .5)) + math.sin(t * 2 + i) * 60, 640 - ((t * .5 + i / 3) % 1) * 240, .7 * math.sin(math.pi * ((t * .5 + i / 3) % 1)), "#f2a13b", 0, 1, i) for i in range(3)]
    motes(c, t, "#ffe2c0" if dr else "#9db6ff", 20, .35); vignette(c, .4 if dr else .6); c.restore()


def hands(c, t, D, p, X):
    """Cận hai bàn tay trên mặt bàn. a (tay từ trái, đặt lên), b (tay từ phải, đang nắm), at; item phone = đưa điện thoại trả lại"""
    a, b = who_(X, p.get("a", X.pair[0])), who_(X, p.get("b", X.pair[1])); u = io(ramp(t, p.get("at", .4), .8)); T = TONES[p.get("tone", "warm")]; c.save(); cam(c, t, D, "push", .14); full(c, vgrad(0, H, mix(T[0], "#000000", .15), T[1])); glow(c, W / 2, 860, 900, T[3], .4); c.drawRect(skia.Rect.MakeLTRB(-600, 700, W + 600, 3400), vgrad(700, 1900, "#8a5c48", "#4b2f33")); [c.drawLine(-600, 860 + i * 190, W + 600, 830 + i * 190, line("#000000", 5, .12)) for i in range(6)]; br = math.sin(t * 2) * 4
    limb(c, b, ((1420, 1230), (1080, 1120), (800, 985 + br)), 210); palm(c, b, 812, 985 + br, 2.0, -100, "fist" if not p.get("item") else "flat", 1); hx, hy = lerp(-160, 372 if p.get("item") else 560, u), lerp(1180, 930, u) + br
    if p.get("item") == "phone": c.save(); c.translate(hx + 260, hy - 40); c.rotate(80); c.drawRRect(rr(-80, -150, 160, 300, 30), fill("#15161f")); c.drawRRect(rr(-70, -140, 140, 280, 22), fill("#2b3052")); c.restore()
    limb(c, a, ((-380, 1350), (-60, 1200), (hx - 20, hy)), 180); palm(c, a, hx - 30, hy, 1.9, 84, "flat", -1); [draw_heart(c, 560 + math.sin(t * 2 + i * 2) * 120, 760 - ((t * .4 + i / 4) % 1) * 420, 20, ROSE, .8 * u * math.sin(math.pi * ((t * .4 + i / 4) % 1))) for i in range(4)]; motes(c, t, T[3], 20, .35); vignette(c, .45); c.restore()


def walk(c, t, D, p, X):
    """Hai người nắm tay đi dạo lúc hoàng hôn. a, b (có thể là vai phụ), mood"""
    c.save(); cam(c, t, D, "pull", .08); c.translate(0, p.get("dy", 0)); sky = day_sky(.74); full(c, vgrad(0, 1560, sky[0], sky[1])); glow(c, 720, 1150, 700, "#ffcf8a", .7); c.drawCircle(720, 1180, 90, fill("#ffe9b8")); c.save(); c.translate(-(t * 34) % 400 - 200, 0); bench_city(c, "#7a4a66"); c.restore(); c.drawRect(skia.Rect.MakeLTRB(-600, 1560, W + 600, 3400), fill("#4b3350")); [c.drawRRect(rr((i * 300 - t * 150) % 1800 - 300, 1650, 150, 14, 7), fill("#ffd9a0", .25)) for i in range(6)]; S = p.get("s", 1.02); a, b = p.get("a", X.pair[0]), p.get("b", X.pair[1]); y = 1600
    for w, x, pose, r in ((b, 640, "hold", (-92, -64)), (a, 430, "hold", (112, -64))): op, rd = X.mouth(w, t) if w in X.look else (0, 0); stand(c, who_(X, w), x, y, S, t, 1, 0 if w == a else 2, pose, .36, .1, freq=5.2, reach=r, m=MOOD[p.get("mood", "calm")], yaw=.5 if w == a else -.35, op=op, rnd=rd, gaze=(.5 if w == a else -.5, 0), light=("#ffcf8a", .25, 1))
    motes(c, t, "#ffe2c0", 24, .45); vignette(c, .35); c.restore()


def rewind(c, t, D, p, X):
    """Tua ngược đúng 10 phút: kim phút lùi hai vạch, hình nhoè sọc."""
    c.save(); full(c, vgrad(0, H, "#2a2f5c", "#0d1024")); u = io(t / D); cx, cy = W / 2, 780; c.translate(cx, cy); z = 1 + .12 * math.sin(math.pi * u); c.scale(z, z); c.rotate(math.sin(t * 40) * .6); glow(c, 0, 0, 700, "#8f9dff", .4); c.drawCircle(0, 0, 330, fill("#f4efe6")); c.drawCircle(0, 0, 330, line("#3d4373", 28)); [c.drawLine(math.sin(i * .5236) * 268, -math.cos(i * .5236) * 268, math.sin(i * .5236) * 296, -math.cos(i * .5236) * 296, line("#4a4f6d", 12)) for i in range(12)]; m = -u * math.pi / 3; c.drawArc(skia.Rect.MakeLTRB(-240, -240, 240, 240), math.degrees(m) - 90, -math.degrees(m), True, fill("#6f7bb5", .3)); c.drawLine(0, 0, math.sin(m / 12 + 3.665) * 150, -math.cos(m / 12 + 3.665) * 150, line("#2b2f4a", 24)); c.drawLine(0, 0, math.sin(m) * 236, -math.cos(m) * 236, line("#2b2f4a", 14)); c.drawCircle(0, 0, 20, fill(ROSE)); c.restore()
    r = random.Random(int(t * 20)); [c.drawRect(skia.Rect.MakeXYWH(-10, r.random() * H, W + 20, r.uniform(4, 26)), fill("#ffffff", r.uniform(.04, .16))) for _ in range(9)]
    for i in (0, 1): x = 480 + i * 80; c.drawPath(path(("M", x + 40, 1230), ("L", x - 26, 1280), ("L", x + 40, 1330), "Z"), fill("#ffffff", .6 + .4 * math.sin(t * 14)))
    vignette(c, .5)


def scold(c, t, D, p, X):
    """Bị sếp la trước mặt mọi người: sếp khổng lồ chỉ tay, đồng nghiệp ngoái nhìn, cô nhỏ xíu cúi đầu. who, at"""
    who = p["who"]; u = back(ramp(t, p.get("at", .1), .5), .8); c.save(); cam(c, t, D, "push", .10); jab = abs(math.sin(t * 5.5)) ** 3; c.translate(math.sin(t * 60) * 5 * jab, 0); venue(c, t, TONES["cold"], 0, "office")
    for i, (x, k) in enumerate(((92, "ban_nu2"), (960, "ban_nam2"))): person(c, EXTRA[k], x, 1085, .42, t, MOOD["confused"], (.6 if x < 600 else -.6), 0, 0, 0, 0, (.7 if x < 600 else -.7, .2), seed=i + 3, dim=.3, body=True); c.drawRRect(rr(x - 120, 1215, 240, 26, 8), fill("#5b6690")); c.drawRect(skia.Rect.MakeXYWH(x - 106, 1241, 212, 800), fill("#333c58"))
    person(c, EXTRA["sep"], 700, lerp(1200, 560, u), 2.0, t, MOOD["angry"], -.5, .35, -4, .35 + .6 * abs(math.sin(t * 8)), 0, (-.6, .8), seed=2, light=("#ff6a5a", .25, 1)); L = EXTRA["sep"]; hx, hy = 520 - 30 * jab, 1010 + 24 * jab; limb(c, L, ((1010, 1350), (760, 1420), (hx + 60, hy - 10)), 150); palm(c, L, hx + 66, hy - 6, 1.5, -112, "fist"); c.drawLine(hx - 20, hy + 34, hx - 118, hy + 74, line(L["skin"], 40))
    op, rd = X.mouth(who, t); spot(c, 316, 1520, 150, "#dfeaff", .22); stand(c, X.look[who], 316, 1520, .74, t, 1, 0, "self", 0, -.25 - .1 * jab, m=mood("sad", "sad", 1), yaw=.25, pitch=.75 + op * .1, op=op, rnd=rd, gaze=(.2, .8), tear=.7); vignette(c, .5); c.restore()


def pointed(c, t, D, p, X):
    """Ai cũng chỉ bảo: những bàn tay khổng lồ chĩa vào một người; từ giây calm tất cả rút đi, còn lại một mình. who, at [đầu, cuối], calm"""
    who = p["who"]; a, b = p.get("at", [.2, 1.5]); cm = io(ramp(t, p.get("calm", NEVER), .8)); c.save(); cam(c, t, D, "push", .10); full(c, vgrad(0, H, "#2c3260", "#0b0e20")); op, rd = X.mouth(who, t); spot(c, W / 2, 1500, 360, "#b9c8ff", .12 + .12 * cm); L = X.look[who]; person(c, L, W / 2, 800, 1.1, t, mood("frustrated", "sad", max(cm, ramp(t, b, .5))), 0, .25 + .2 * cm + op * .1, wob(t, 5) * 2, op, rd, (math.sin(t * 2) * .5 * (1 - cm), .4), seed=0, tear=.6 * cm, dim=.12)
    P_ = ((-10, 420, 78, "sep"), (1090, 380, -78, "ban_nam2"), (-30, 860, 96, "ban_nu2"), (1110, 900, -96, "sep"), (190, 60, 158, "nam_khac"), (900, 40, -158, "ban_nam"), (40, 1290, 60, "ban_nam"), (1050, 1300, -60, "nu_khac"))
    for i, (x, y, ro, k) in enumerate(P_):
        u = back(ramp(t, a + (b - a) * i / 7, .25), 1) * (1 - cm); j = abs(math.sin(t * 6 + i)) * 16
        if u <= .01: continue
        with at(c, x, y, 1.15, ro): d = lerp(330, 0, u) - j; e = EXTRA[k]; c.translate(0, d); c.drawRRect(rr(-70, 40, 140, 700, 40), fill(e["top"])); c.drawRRect(rr(-74, 30, 148, 40, 16), fill(e["top2"])); palm(c, e, 0, 36, 1.35, 0, "fist"); c.drawLine(-26, -60, -26, -166, line(mix(e["skin"], e["shade"], .4), 42)); c.drawLine(-26, -60, -26, -166, line(e["skin"], 36)); c.drawRRect(rr(-38, -184, 24, 26, 9), fill("#ffe3d6", .9))
    vignette(c, .5); c.restore()


def graded(c, t, D, p, X):
    """Bị chấm điểm lần thứ hai: cô đứng giữa ánh đèn sân khấu, sếp giơ bảng X đỏ, rồi chính người yêu cũng giơ bảng X. who, other, a (giây bảng 1), b (giây bảng 2)"""
    who = p["who"]; a, b = p["a"], p["b"]; hb = cl(t - b) if t > b else 0; c.save(); sh = sum(16 * math.exp(-(t - q) * 8) for q in (a, b) if t > q); cam(c, t, D, "push", .14); c.translate(math.sin(t * 70) * sh, math.cos(t * 60) * sh * .6); full(c, vgrad(0, H, "#191d40", "#05060f")); [c.drawPath(path(("M", q * 620 + W / 2, -300), ("C", q * 520 + W / 2, 500, q * 470 + W / 2, 900, q * 560 + W / 2, 1500), ("L", q * 1200 + W / 2, 1500), ("L", q * 1200 + W / 2, -300), "Z"), fill("#5b1f36")) for q in (-1, 1)]; c.drawRect(skia.Rect.MakeLTRB(-600, 1180, W + 600, 3400), fill("#241a2e")); k = lerp(1, .78, ss(ramp(t, b, 1.2))); spot(c, W / 2, 1230, 300 * k, "#fff0c8", .40 * lerp(1, .6, ss(ramp(t, b, 1))))
    op, rd = X.mouth(who, t); stand(c, X.look[who], W / 2, 1230, 1.02 * k, t, 1, 0, "self", 0, .15, m=mood("disappointed", "sad", ramp(t, a, .5)), yaw=.05, pitch=.15 + .5 * ss(ramp(t, b + .3, .7)) + op * .1, op=op, rnd=rd, gaze=(0, .4), tear=.8 * ss(ramp(t, b, .6)))
    for x, w, g in ((170, "sep", a), (910, p["other"], b)):
        L = who_(X, w); u = back(ramp(t, g - .18, .3)); person(c, L, x, 1340, 1.05, t, back_view=True, seed=3, dim=.45); q = -1 if x < 540 else 1
        if u > .01:
            sx, sy = x - q * 120, lerp(1500, 850, u); limb(c, L, ((x - q * 190, 1620), (x - q * 250, 1400), (sx, sy + 190)), 96, mix(L["top"], "#0c1030", .3)); palm(c, L, sx, sy + 196, .9, 0, "fist"); c.drawLine(sx, sy + 190, sx, sy + 60, line("#8a5c48", 22))
            with at(c, sx, sy, 1, q * 5 + math.sin(t * 9) * 2 * math.exp(-(max(0, t - g)) * 3)): glow(c, 0, 0, 260, "#ff3b4e", .5); c.drawCircle(0, 0, 132, fill("#fffaf0")); c.drawCircle(0, 0, 132, line("#c43c4e", 14)); v = ramp(t, g, .12); w2 = ramp(t, g + .1, .12); c.drawLine(-60, -60, -60 + 120 * v, -60 + 120 * v, line("#d92f45", 34)); w2 and c.drawLine(60, -60, 60 - 120 * w2, -60 + 120 * w2, line("#d92f45", 34))
    vignette(c, .65); c.restore()


def sitdown(c, t, D, p, X):
    """Anh bước tới, ngồi xuống cạnh cô trên sofa; từ touch thì đặt tay lên vai. who (đang ngồi ôm mình), comes, at (giây bước vào; âm = đã ngồi sẵn), warm [đầu, dài]"""
    who, cm = p["who"], p["comes"]; a = p.get("at", .1); go = io(ramp(t, a, 1.0)); dn = io(ramp(t, a + 1.0, .5)); wv = p.get("warm", [a + 1.2, 1.5]); v = ss(ramp(t, *wv)); T = tuple(mix(i, j, v) for i, j in zip(TONES["dark"], TONES["warm"])); sgn = 1 if X.side[cm] > 0 else -1; c.save(); px = cam(c, t, D, "push", p.get("zoom", .14)); c.translate(0, -150); room(c, t, T, px, .35 + .6 * v, 0, 0); y = 1400; sofa(c, W / 2, y, 960, T); S = 1.42; tc = io(ramp(t, p.get("touch", NEVER), .6)); op, rd = X.mouth(who, t); nod = p.get("nod"); nd = .28 * math.sin((t - nod) * 7) * math.exp(-(t - nod) * .9) if nod is not None and t > nod else 0
    sit(c, X.look[who], W / 2 - sgn * 190, y - 4, S, t, sgn, 0, "self", .45 * (1 - .5 * tc), 1, m=mood("sad", "calm", v * .55), yaw=lerp(-.15, .5, max(dn * .4, tc)), pitch=lerp(.75, .25, v) + op * .1 + nd, op=op, rnd=rd, gaze=(lerp(0, .5, dn), lerp(.8, .2, v)), tear=.6 * (1 - .4 * v)); op, rd = X.mouth(cm, t); x1 = W / 2 + sgn * 205; kw = dict(m=mood("regretful", "calm", v), yaw=.55, pitch=.3 + op * .1, op=op, rnd=rd, gaze=(.6, .35))
    if dn <= 0: stand(c, X.look[cm], lerp(W / 2 + sgn * 900, x1, go), y + 270, S * .86, t, -sgn, 2, "side", .4 * (1 - ss(ramp(t, a + .75, .25))), .1, freq=8, **kw)
    else: sit(c, X.look[cm], x1 + sgn * 14 * dn, y - 4 - 150 * (1 - dn), S, t, -sgn, 2, "reach" if tc > .02 else "lap", lerp(-.6, .15, dn) + .3 * tc, lerp(.45, 1, dn), reach=(lerp(60, 168, tc), lerp(-60, -188, tc)), **kw)
    motes(c, t, T[3], 22, .3); vignette(c, .5 - .15 * v); c.restore()


def choice(c, t, D, p, X):
    """Hỏi: muốn anh nghe hay cùng tìm cách? Trên hai bàn tay ngửa, tim-lắng-nghe và bóng đèn lần lượt sáng. who, a, b (giây), syms (hai biểu tượng), mood → mood2, tone"""
    who = p["who"]; T = TONES[p.get("tone", "warm")]; c.save(); px = cam(c, t, D, "push", .06); room(c, t, T, px, .9, 0, 7); op, rd = X.mouth(who, t); x, y, s = W / 2, 720, 1.22; person(c, X.look[who], x, y, s, t, mood(p.get("mood", "calm"), p.get("mood2"), ramp(t, D * .5, .5)), -X.side[who] * .25, op * .1, wob(t, 5), op, rd, (-X.side[who] * .3, .1), seed=0 if X.look[who]["long"] else 2, light=(T[3], .3, 1))
    with at(c, x, y, s): gesture(c, X.look[who], "open", t, ramp(t, .1, .45))
    for q, k, g in zip((-1, 1), p.get("syms", ("ear", "bulb")), (p["a"], p["b"])): u = back(ramp(t, g, .4)); X0, Y0 = x + q * 350, 930 + math.sin(t * 2.4 + q) * 10; u > .01 and (glow(c, X0, Y0, 280, ROSE if q < 0 else GOLD, .6 * u), sym(c, k, X0, Y0, 1.9 * u, t))
    vignette(c, .4); c.restore()


def alone(c, t, D, p, X):
    """Về nhà chỉ muốn có người nghe: cô ngồi một góc sofa, chỗ bên cạnh trống và sáng nhẹ. who"""
    who = p["who"]; T = TONES["dark"]; sgn = -1 if X.side[who] < 0 else 1; c.save(); px = cam(c, t, D, p.get("cam", "pull"), .16); c.translate(0, -150); room(c, t, T, px, .5, 0, 0); sofa(c, W / 2, 1400, 960, T); op, rd = X.mouth(who, t); g = .5 + .5 * math.sin(t * 2); glow(c, W / 2 - sgn * 190, 1260, 420, "#ffd9a0", .35 + .2 * g); sit(c, X.look[who], W / 2 + sgn * 215, 1396, 1.42, t, -sgn, 0, "self", .3, 1, m=MOOD["sad"], yaw=.35, pitch=.35 + op * .1, op=op, rnd=rd, gaze=(.6, .4), tear=.5); motes(c, t, T[3], 18, .3); vignette(c, .6); c.restore()


canh.KINDS.update(table2=table2, thought=thought, wallet=wallet, burden=burden, shrink=shrink, noodle=noodle, whisper=whisper, leak=leak, halfstory=halfstory, accuse=accuse, monster=monster, keep=keep, bed=bed, album=album, line=line_, hands=hands, walk=walk, rewind=rewind, scold=scold, pointed=pointed, graded=graded, sitdown=sitdown, choice=choice, alone=alone)
