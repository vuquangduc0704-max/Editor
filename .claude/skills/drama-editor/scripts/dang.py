"""Dáng người đúng động tác: tay có khuỷu, bàn tay có ngón, đứng / đi / chạy, khoanh tay, chống cằm, cầm máy, ôm. Toạ độ theo ve.person (gốc = giữa hai mắt)."""
import math
import skia
from ve import *


def limb(c, L, pts, w, col=None):
    """Cánh tay: vai → khuỷu → cổ tay, nét liền có viền tối để tách khỏi thân."""
    (a, b), (x, y), (u, v) = pts; ex, ey = .25 * a + .5 * x + .25 * u, .25 * b + .5 * y + .25 * v; q = lambda m, n, k: (lerp(m, ex, k), lerp(n, ey, k)); p = path(("M", a, b), ("L", *q(a, b, .62)), ("Q", ex, ey, *q(u, v, .62)), ("L", u, v)); col = col or L["top"]; c.drawPath(p, line(mix(L["top2"], "#000000", .18), w + 9)); c.drawPath(p, line(col, w))


def palm(c, L, x, y, s=1.0, rot=0, kind="open", flip=1):
    """Bàn tay, cổ tay ở gốc, ngón hướng lên (−y). open = xoè · flat = úp, ngón khép · fist = nắm"""
    sk, sh = L["skin"], L["shade"]
    with at(c, x, y, (s * flip, s), rot):
        if kind == "fist":
            c.drawRRect(rr(-40, -74, 80, 78, 32), fill(sk)); [c.drawLine(-22 + k * 20, -70, -22 + k * 20, -38, line(sh, 4, .7)) for k in range(3)]; c.drawPath(path(("M", 36, -22), ("Q", 20, -44, -12, -32)), line(sk, 24)); c.drawPath(path(("M", 34, -10), ("Q", 14, -30, -14, -20)), line(sh, 3.5, .7)); return
        F = ((-31, -70, -48, -128), (-11, -80, -15, -152), (11, -80, 17, -148), (31, -68, 46, -118)) if kind == "open" else ((-28, -70, -25, -124), (-9, -80, -8, -142), (10, -80, 10, -138), (28, -68, 26, -114))
        for a, b, u, v in F: c.drawLine(a, b, u, v, line(sh, 25)); c.drawLine(a, b, u, v, line(sk, 20.5))
        c.drawPath(path(("M", -26, 10), ("C", -48, -30, -46, -74, -34, -84), ("L", 34, -84), ("C", 48, -60, 46, -24, 26, 10), "Z"), fill(sk)); th = ((34, -28), (62, -52), (74, -90)) if kind == "open" else ((32, -30), (50, -52), (48, -88))
        c.drawPath(path(("M", *th[0]), ("Q", *th[1], *th[2])), line(sk, 25)); c.drawPath(path(("M", -18, -34), ("Q", 4, -22, 24, -44)), line(sh, 3.5, .5))


def gesture(c, L, g, t, u=1.0):
    """Tay cho cảnh cận/trung; vẽ SAU person, cùng hệ toạ độ. u = 0 buông → 1 đã giơ."""
    if u <= .01: return
    sh = 196 if L["long"] else 246; e = out(u); w = 92 if L["long"] else 108; b = wob(t, 6) * 5; low = 620
    arm = lambda q, ex, ey, hx, hy: limb(c, L, ((q * (sh - 30), 330), (ex, lerp(low, ey, e)), (hx, lerp(low + 150, hy, e))), w)
    if g == "open":                                                          # xoè hai tay "có gì đâu"
        for q in (-1, 1): hx, hy = q * (sh + 44), 372 + b; arm(q, q * (sh + 70), 640, hx, hy); palm(c, L, hx, lerp(low + 150, hy, e) - 18, .92, q * 34, "open", -q)
    elif g == "point":                                                       # một tay chìa về phía người kia
        q = 1; hx, hy = q * (sh + 30), 380 + b; arm(q, q * (sh + 60), 640, hx, hy); palm(c, L, hx, lerp(low + 150, hy, e) - 18, .86, q * 26, "open", -q)
    elif g == "chest":                                                       # đặt tay lên ngực
        hx, hy = 78, 462 + b * .5; arm(1, sh + 60, 650, hx, hy); palm(c, L, hx - 4, lerp(low + 150, hy, e), .86, -66, "flat")
    elif g == "wipe":                                                        # quệt nước mắt
        k = math.sin(min(1, u) * math.pi * 3) * 7; hx, hy = 112 + k, 122; arm(1, sh + 92, 560, hx, hy); palm(c, L, hx - 4, lerp(low + 150, hy, e) - 6, .70, -20, "fist")
    elif g == "phone":                                                       # cầm điện thoại, lưng máy quay về người xem
        hx, hy = 66, 470 + b; arm(1, sh + 60, 690, hx + 40, hy + 78); y = lerp(low + 190, hy, e)
        with at(c, hx, y, 1, -8): glow(c, 0, -120, 240, "#9cc4ff", .34); c.drawRRect(rr(-66, -112, 132, 250, 26), fill("#23242f")); c.drawRRect(rr(-60, -106, 120, 238, 22), fill("#3a3d4e")); c.drawRRect(rr(-48, -94, 46, 62, 16), fill("#23242f")); [c.drawCircle(-25, -78 + k * 28, 9, fill("#0c0d14")) for k in (0, 1)]; [c.drawRRect(rr(-82, -12 + k * 33, 74, 28, 14), fill(L["skin"])) or c.drawLine(-70, 17 + k * 33, -18, 17 + k * 33, line(L["shade"], 3, .6)) for k in range(4)]; c.drawPath(path(("M", 74, 112), ("Q", 84, 40, 64, -14)), line(L["skin"], 32))


def grip_back(c, L):
    """Phần tay SAU điện thoại (hệ toạ độ máy, gốc giữa máy): cẳng tay + lòng bàn tay."""
    c.drawPath(path(("M", 120, 620), ("L", 372, 560), ("L", 640, 1700), ("L", 300, 1760), "Z"), fill(L["top"])); c.drawLine(128, 632, 376, 572, line(L["top2"], 30)); c.drawPath(path(("M", 60, 420), ("L", 338, 160), ("C", 392, 220, 400, 430, 352, 590), ("L", 150, 640), "Z"), fill(mix(L["skin"], L["shade"], .35)))


def grip_front(c, L, tap=None, tips=True):
    """Phần tay TRƯỚC điện thoại: ngón cái tựa mép phải, bốn đầu ngón vòng sang mép trái. tap = 0–1 ngón cái với xuống ô gõ."""
    for k in range(4 if tips else 0): y = 150 + k * 76; c.drawRRect(rr(-330, y, 60, 64, 28), fill(mix(L["skin"], L["shade"], .22))); c.drawRRect(rr(-324, y + 4, 50, 54, 25), fill(L["skin"]))
    k = tap or 0; tx, ty = lerp(322, 176, k), lerp(262, 566, k); c.drawPath(path(("M", 368, 520), ("Q", lerp(362, 320, k), lerp(380, 520, k), tx, ty)), line(mix(L["skin"], L["shade"], .55), 78)); c.drawPath(path(("M", 370, 522), ("Q", lerp(364, 322, k), lerp(380, 520, k), tx, ty)), line(L["skin"], 70)); c.drawCircle(tx, ty - 4, 18, fill("#ffe3d6", .85))


# ---------- cả dáng
def upper(c, L, t, face, seed, pose, lean, reach=None, amp=1.0, freq=13.0, **k):
    """Thân + đầu + tay từ hông (0, 0), đang quay mặt về +x. pose: lap phone cross self umbrella swing reach"""
    F = L["long"]; w = 68 if F else 82; yw = k.pop("yaw", 0) * face; gz = k.pop("gaze", (0, 0)); tl = k.pop("tilt", 0) * face; W1 = 42; far = mix(L["top2"], "#000000", .15)
    H = lambda x, y, a=0, kd="fist": palm(c, L, x, y, .40, a, kd)
    with at(c, 0, 0, 1, lean * 8):
        if pose == "swing": a = math.sin(t * freq) * 70 * amp; c.drawPath(path(("M", 10, -216), ("Q", 10 - a * .5, -130, 40 - a, -92)), line(far, W1))
        if pose == "umbrella" and reach: limb(c, L, ((20, -212), (66, -120), reach), W1 - 2, far); palm(c, L, *reach, .36, 80, "flat")
        c.drawPath(path(("M", -w, -6), ("C", -w - 14, -120, -w - 4, -226, -w + 20, -252), ("C", -20, -276, 20, -276, w - 20, -252), ("C", w + 4, -226, w + 10, -120, w, -6), "Z"), fill(L["top"]))
        with at(c, 0, -338, (.44 * face, .44)): person(c, L, 0, 0, 1, t, seed=seed, body=False, yaw=yw, gaze=(gz[0] * face, gz[1]), tilt=tl, **k)
        s0 = (-w + 34, -212)
        if pose == "phone":
            limb(c, L, (s0, (-28, -66), (84, -132)), W1); c.save(); c.translate(104, -162); c.rotate(16); c.drawRRect(rr(-15, -40, 32, 72, 8), fill("#14151f")); c.restore(); palm(c, L, 88, -128, .36, 40, "fist")
        elif pose in ("cross", "self"):                                        # khoanh tay / tự ôm mình cho ấm
            y = -128 if pose == "cross" else -146; c.drawPath(path(("M", w - 16, -206), ("Q", w + 20, -120, -6, y + 12)), line(far, W1)); limb(c, L, (s0, (-w + 2, -70), (w - 22, y)), W1); palm(c, L, w - 24, y, .36, 82, "flat")
        elif pose == "umbrella": limb(c, L, (s0, (-6, -70), (66, -176)), W1); palm(c, L, 64, -170, .42, 10, "fist")
        elif pose == "side": a = math.sin(t * freq) * 46 * amp; limb(c, L, (s0, (-w + 22, -110), (-w + 46 + a, -26)), W1); palm(c, L, -w + 46 + a, -28, .38, 176, "flat")
        elif pose == "point": j = math.sin(t * 7) * 5; limb(c, L, (s0, (10, -190), (132 + j, -214)), W1); palm(c, L, 130 + j, -214, .42, 84, "fist"); c.drawLine(156 + j, -222, 196 + j, -226, line(L["skin"], 11))
        elif pose == "wave": a = math.sin(t * 8) * 14; limb(c, L, (s0, (-w - 46, -190), (-w - 34 + a, -330)), W1); palm(c, L, -w - 34 + a, -328, .46, a, "open")
        elif pose in ("hold", "reach") and reach: limb(c, L, (s0 if reach[0] > -40 else (w - 60, -206), ((s0[0] + reach[0]) / 2, max(-60, reach[1] + 46)), reach), W1); palm(c, L, *reach, .38, 92 if reach[0] > 0 else -92, "flat")
        elif pose == "none": pass
        elif pose == "carry": [limb(c, L, ((q * (w - 30), -214), (q * (w + 62), -330), (q * 62, -560)), W1) or palm(c, L, q * 62, -552, .44, -q * 6, "flat", q) for q in (1, -1)]
        elif pose == "pockets":
            for q in (1, -1): c.drawPath(path(("M", q * (w - 22), -18), ("L", q * (w + 34), 16), ("L", q * (w - 6), 40), "Z"), fill("#f4f1ea")); limb(c, L, ((q * (w - 26), -212), (q * (w + 58), -96), (q * (w + 22), -10)), W1); palm(c, L, q * (w + 20), -14, .36, 180 - q * 20, "fist")
        elif pose == "table": limb(c, L, (s0, (-w + 22, -70), (104, -106)), W1); palm(c, L, 100, -106, .38, 88, "flat")
        elif pose == "eat":
            e = .5 + .5 * math.sin(t * 3.2); hx, hy = lerp(112, 74, e), lerp(-128, -258, e); limb(c, L, (s0, (10, -60), (hx, hy)), W1); palm(c, L, hx, hy, .38, 20, "fist"); [c.drawLine(hx - lerp(44, 34, e) + q * 4, hy - lerp(46, -18, e), hx + lerp(58, 10, e) + q * 9, hy + lerp(24, -66, e), line("#e8b57a", 4.5)) for q in (0, 1)]
        elif pose == "swing": a = math.sin(t * freq) * 70 * amp; limb(c, L, (s0, (-w + 20 + a * .4, -110), (-10 + a, -96)), W1); H(-10 + a, -92, 60)
        else: limb(c, L, (s0, (-w + 8, -40), (64, -40)), W1); palm(c, L, 60, -40, .38, 86, "flat")


def sit(c, L, x, y, s, t, face=1, seed=0, pose="lap", lean=0.0, legs=1.0, **k):
    """Ngồi; (x, y) = mép ghế. yaw/gaze tính THEO hướng ngồi: + = nhìn về phía trước mặt."""
    F = L["long"]; leg = "#5b6b94" if F else "#2b3047"; leg2 = mix(leg, "#000000", .22); shoe = "#f4efe6" if F else "#d9dde6"
    with at(c, x, y, (s * face, s)):
        for dx, col in ((-34, leg2), (22, leg)): c.drawPath(path(("M", dx - 8, -18), ("L", dx + 96 * legs, -6), ("L", dx + 104 * legs, 196)), line(col, 62)); c.drawRRect(rr(dx + 104 * legs - (32 if legs > 0 else 72), 204, 104, 38, 19), fill(shoe if col == leg else mix(shoe, "#000000", .25)))
        upper(c, L, t, face, seed, pose, lean, **k)


def stand(c, L, x, y, s, t, face=1, seed=0, pose="swing", walk=0.0, lean=0.0, freq=13.0, **k):
    """Đứng / đi / chạy (walk 0 → 1); (x, y) = mặt đất dưới chân."""
    F = L["long"]; leg = "#5b6b94" if F else "#2b3047"; shoe = "#f4efe6" if F else "#d9dde6"; A, B = 178, 170; bob = abs(math.sin(t * freq)) * 22 * walk
    with at(c, x, y, (s * face, s)):
        hip = -(A + B + 22) - bob
        for i, dx in ((1, -14), (0, 16)):
            p = t * freq + i * math.pi; a = .62 * walk * math.sin(p) + (.06 if i == 0 else -.06); b = 1.25 * walk * max(0, math.cos(p)); kx, ky = dx + A * math.sin(a), hip + A * math.cos(a); fx, fy = kx + B * math.sin(a - b), ky + B * math.cos(a - b); col = leg if i == 0 else mix(leg, "#000000", .22)
            c.drawPath(path(("M", dx, hip - 14), ("L", kx, ky), ("L", fx, fy)), line(col, 60))
            with at(c, fx, fy, 1, math.degrees(-(a - b)) * .6): c.drawRRect(rr(-32, -8, 104, 38, 19), fill(shoe if i == 0 else mix(shoe, "#000000", .25)))
        with at(c, 0, hip + 10): upper(c, L, t, face, seed, pose, lean, amp=min(1, walk * 1.4), freq=freq, **k)


CLOSED = (.2, .1, 1.0, .85)


def embrace(c, la, lb, x, y, s, t, u=1.0, light=None):
    """Ôm thật (trung cảnh): cô tựa đầu vào vai anh, anh cúi áp má lên tóc cô, tay anh vòng sau lưng cô, tay cô ôm quanh hông anh. u: 0 đứng đối diện → 1 ôm chặt. la = người bên trái."""
    m = io(ramp(u, 0, .62)); h = io(ramp(u, .34, .66)); g = (1 - m) * 215; br = math.sin(t * 1.7) * 3; sw = math.sin(t * .9) * 1.3 * h; rub = math.sin(t * 2.1) * 13 * h; ma = tuple(lerp(i, j, h) for i, j in zip(MOOD["sad"], CLOSED)); mb = tuple(lerp(i, j, h) for i, j in zip(MOOD["regretful"], CLOSED))
    with at(c, x, y, s, sw):
        bx = 96 + g; ax = -88 - g                                                  # tâm đầu hai người
        c.drawPath(path(("M", ax - 10, 420), ("Q", 0, 560, lerp(ax + 60, 150, h), lerp(700, 470, h))), line(mix(la["top2"], "#000000", .2), 84))       # tay xa của cô, khuất sau thân anh
        c.drawPath(path(("M", bx - 46, 130), ("L", bx - 52, 260), ("L", bx + 66, 260), ("L", bx + 52, 100), "Z"), fill(mix(lb["skin"], lb["shade"], .6)))
        c.drawPath(path(("M", bx - 60, 222 + br), ("C", bx - 150, 250, bx - 176, 330, bx - 178, 470), ("L", bx - 170, 1500), ("L", bx + 196, 1500), ("C", bx + 214, 900, bx + 206, 480, bx + 172, 330), ("C", bx + 150, 258, bx + 100, 236 + br, bx + 62, 212 + br), "Z"), fill(lb["top"])); c.drawPath(path(("M", bx + 120, 420), ("C", bx + 128, 700, bx + 126, 1000, bx + 130, 1500)), line(lb["top2"], 6, .8))
        c.drawPath(path(("M", bx - 66, 196 + br), ("L", bx + 70, 196 + br), ("L", bx + 92, 250 + br), ("L", bx - 40, 268 + br), "Z"), fill(mix(lb["top"], "#ffffff", .1)))
        person(c, lb, bx - 4, lerp(-10, -34, h), 1, t, mb, -.62, .1 + .22 * h, lerp(0, -13, h), gaze=(-.6, .5), seed=2, body=False, light=light)
        hy = lerp(62, 128, h); c.drawPath(path(("M", ax - 56, hy + 190), ("C", ax - 150, hy + 214, ax - 176, hy + 300, ax - 170, 520), ("C", ax - 158, 760, ax - 168, 1000, ax - 176, 1500), ("L", ax + 150, 1500), ("C", ax + 138, 900, ax + 142, 520, ax + 118, hy + 270), ("C", ax + 100, hy + 220, ax + 70, hy + 200, ax + 44, hy + 190), "Z"), fill(la["top"]))
        hand_a = (lerp(ax + 40, 168, h), lerp(770, 668, h) + rub * .3); limb(c, la, ((ax - 66, 440), (lerp(ax - 100, -70, h), lerp(690, 790, h)), hand_a), 84); palm(c, la, hand_a[0] - 4, hand_a[1], .80, lerp(170, 78, h), "flat")
        person(c, la, ax + lerp(0, 16, h), hy, 1, t, ma, .62, .08 + .1 * h, lerp(0, 15, h), gaze=(.6, -.2), seed=0, body=False, light=light, tear=.35 * (1 - h))
        hand_b = (lerp(bx - 30, -112, h), lerp(800, 500, h) + rub); limb(c, lb, ((bx + 124, 318), (lerp(bx + 150, 120, h), lerp(640, 668, h)), hand_b), 102); palm(c, lb, hand_b[0] + 4, hand_b[1], .92, lerp(190, -74, h), "flat", -1)
