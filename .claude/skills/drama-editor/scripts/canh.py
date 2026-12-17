"""Các loại cảnh của Motion Storytelling. Mỗi cảnh: f(c, t, D, p, X): t = giây trong cảnh, D = độ dài, p = tham số đạo diễn, X = bối cảnh (nhân vật, miệng theo giọng).
Mốc trong tham số là giây tính từ đầu cảnh; đạo diễn ghi mốc bằng chữ trong lời ("@từ trưa") thì motion_story.py đổi sẵn ra giây."""
import math, random
import skia
from ve import *

TONES = {  # (tường trên, tường dưới, đồ vật, ánh đèn, trời trên, trời dưới)
    "night": ("#2a2f55", "#1b1e3c", "#3d4373", "#ffc27a", "#0d1230", "#33407a"), "cold": ("#232b4a", "#141930", "#333d66", "#9db6ff", "#0a0f26", "#26346a"),
    "dark": ("#161a33", "#0c0e1f", "#232844", "#7f97e0", "#070a1a", "#1a2450"), "warm": ("#8a5560", "#5b3650", "#a86a68", "#ffd79a", "#2a2350", "#b8687a"), "day": ("#c9b8a4", "#a38d83", "#b79b87", "#fff1cf", "#7db6dc", "#f6dcb4")}
GOLD, ROSE = "#ffd166", "#ff6f7d"
NEVER = 1e9
PLACES, WET = {}, [0]          # nền riêng cho cận cảnh (car, lift: canh_song.py); WET[0] = 1 → mưa ngoài cửa sổ (motion.json: "weather": "rain")


def blur_layer(c, k): c.saveLayer(None, P(ImageFilter=skia.ImageFilters.Blur(k, k)))
def full(c, paint): c.drawRect(skia.Rect.MakeLTRB(-500, -500, W + 500, H + 500), paint)


# ---------- nền
def motes(c, t, col="#ffffff", n=26, a=.35, seed=1):
    r = random.Random(seed)
    for i in range(n):
        x, y, z, v = r.random() * W, r.random() * H, r.uniform(1.5, 5), r.uniform(8, 26)
        c.drawCircle((x + wob(t, i) * 30) % W, (y - v * t) % H, z, fill(col, a * (.4 + .6 * abs(math.sin(t * .8 + i))), z * .5))


def window(c, x, y, w, h, T, sky=0.0, seed=3):
    """sky 0 = đêm, .5 = hoàng hôn, 1 = trưa"""
    if sky < .5: a, b = mix(T[4], "#ff9a6b", sky * 2), mix(T[5], "#ffc98a", sky * 2)
    else: a, b = mix("#ff9a6b", "#6fb9ea", sky * 2 - 1), mix("#ffc98a", "#d8efff", sky * 2 - 1)
    R = skia.Rect.MakeXYWH(x, y, w, h); c.drawRRect(rr(x - 16, y - 16, w + 32, h + 32, 14), fill(T[2])); c.save(); c.clipRect(R); c.drawRect(R, vgrad(y, y + h, a, b)); r = random.Random(seed); X = x - 10
    # mặt trời lặn xuống, trăng nhô lên
    sy = lerp(y + h * 1.15, y + h * .2, sky); glow(c, x + w * .62, sy, 170, "#ffe9a8", .8 * cl(sky * 2)); c.drawCircle(x + w * .62, sy, 40, fill("#fff3cf", cl(sky * 3)))
    my = lerp(y + h * .18, y + h * .7, cl(sky * 2)); c.drawCircle(x + w * .28, my, 26, fill("#eef2ff", .95 * (1 - cl(sky * 2)))); glow(c, x + w * .28, my, 120, "#c9d6ff", .5 * (1 - cl(sky * 2)))
    while X < x + w:
        bw = r.uniform(50, 96); bh = r.uniform(.16, .5) * h; c.drawRect(skia.Rect.MakeXYWH(X, y + h - bh, bw, bh), fill(mix(mix("#141a3c", "#7c8fb3", sky), a, .25)))
        for i in range(int(bh // 34)):
            for j in range(int(bw // 24)):
                if r.random() < .42: c.drawRect(skia.Rect.MakeXYWH(X + 8 + j * 24, y + h - bh + 12 + i * 34, 10, 14), fill("#ffd58a", .85 * (1 - sky)))
        X += bw + 3
    c.restore(); c.drawLine(x + w / 2, y, x + w / 2, y + h, line(T[2], 12)); c.drawLine(x, y + h * .42, x + w, y + h * .42, line(T[2], 9))


def lamp(c, x, y, T, on=1.0, h=520):
    c.drawLine(x, y, x, y + h, line(mix(T[2], "#000000", .35), 12)); c.drawRRect(rr(x - 70, y + h - 8, 140, 16, 8), fill(mix(T[2], "#000000", .35)))
    c.drawPath(path(("M", x - 62, y - 130), ("L", x + 62, y - 130), ("L", x + 106, y + 14), ("L", x - 106, y + 14), "Z"), fill(mix(T[2], T[3], .25 + .7 * on)))
    if on > .01:
        glow(c, x, y - 30, 640, T[3], .5 * on); g = skia.GradientShader.MakeLinear([(0, y), (0, y + 700)], [rgb(T[3], .20 * on), rgb(T[3], 0)])
        c.drawPath(path(("M", x - 106, y + 14), ("L", x + 106, y + 14), ("L", x + 330, y + 700), ("L", x - 330, y + 700), "Z"), P(Shader=g, AntiAlias=True))


def plant(c, x, y, s, t, T):
    g = mix("#3f8f6f", T[1], .45)
    with at(c, x, y, s):
        for i in range(7):
            n = 230 - abs(i - 3) * 22; c.save(); c.rotate(-90 + (i - 3) * 22 + wob(t, i) * 1.6)
            c.drawPath(path(("M", 0, 0), ("C", n * .4, -44, n * .8, -30, n, 0), ("C", n * .8, 30, n * .4, 44, 0, 0), "Z"), fill(mix(g, "#ffffff", .06 * (i % 3)))); c.drawLine(10, 0, n * .9, 0, line(mix(g, "#000000", .3), 3)); c.restore()
        c.drawPath(path(("M", -64, -8), ("L", 64, -8), ("L", 48, 120), ("L", -48, 120), "Z"), fill(mix("#d98e6a", T[1], .3)))


def room(c, t, T, px=0.0, lampon=1.0, sky=0.0, blur=0, place="living_room", floor=1480):
    """px = máy quay trôi ngang; mỗi lớp trôi khác nhau nên có chiều sâu."""
    if blur: blur_layer(c, blur)
    if place in PLACES:
        PLACES[place](c, t, T, px)
        if blur: c.restore()
        return
    full(c, vgrad(0, floor, T[0], T[1])); c.drawRect(skia.Rect.MakeLTRB(-500, floor, W + 500, H + 500), fill(mix(T[1], "#000000", .28)))
    if place in ("restaurant", "cafe"):
        window(c, 130 + px * .3, 560, 820, 560, T, sky, 8)
        for i in range(4):
            x = 60 + i * 330 + px * .5; y = 330 + 40 * (i % 2); c.drawLine(x, -300, x, y, line("#1a1526", 6))
            c.drawPath(path(("M", x - 20, y), ("L", x + 20, y), ("L", x + 74, y + 74), ("L", x - 74, y + 74), "Z"), fill(mix(T[2], "#000000", .2))); glow(c, x, y + 84, 360, T[3], .55); c.drawCircle(x, y + 80, 22, fill("#fff3d6"))
    else:
        window(c, 610 + px * .3, 330, 380, 560, T, sky)
        if WET[0]:
            r = random.Random(7); c.save(); c.clipRect(skia.Rect.MakeXYWH(610 + px * .3, 330, 380, 560)); full(c, fill("#0d1230", .25))
            for i in range(46): x = 600 + r.random() * 460; y = 250 + (r.random() * 760 + t * r.uniform(900, 1300)) % 760; c.drawLine(x, y, x - 9, y + 62, line("#cfe0ff", 3.4, .55))
            for i in range(14): x = 620 + r.random() * 360; y = 330 + (r.random() * 560 + t * r.uniform(20, 70)) % 560; c.drawCircle(x, y, r.uniform(3, 6), fill("#e6f0ff", .6)); c.drawLine(x, y - 34, x, y, line("#cfe0ff", 2.4, .3))
            c.restore()
        for i, (x, y, w, h) in enumerate(((110, 420, 200, 260), (345, 500, 150, 190))):
            x += px * .3; c.drawRRect(rr(x, y, w, h, 8), fill(T[2])); c.drawRect(skia.Rect.MakeXYWH(x + 18, y + 18, w - 36, h - 36), fill(mix(T[0], T[3], .22 + .12 * i))); c.drawCircle(x + w * .55, y + h * .42, w * .17, fill(mix(T[3], T[2], .4)))
        lamp(c, 150 + px * .6, 900, T, lampon); plant(c, 965 + px * .7, 1360, 1.05, t, T)
    if blur: c.restore()


def sofa(c, x, y, w, T):
    col = mix(T[2], "#c97b6a", .28); dk = mix(col, "#000000", .22); c.drawRRect(rr(x - w / 2, y - 285, w, 340, 60), fill(dk))
    for i in (0, 1): c.drawRRect(rr(x - w / 2 + 48 + i * (w / 2 - 46), y - 262, w / 2 - 52, 270, 44), fill(mix(col, "#ffffff", .04)))
    c.drawRRect(rr(x - w / 2 + 20, y - 18, w - 40, 112, 36), fill(col)); c.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 34, y + 70, w - 68, 70), fill(dk))
    for q in (-1, 1): c.drawRRect(rr(x + q * (w / 2 - 26) - 56, y - 140, 112, 290, 50), fill(mix(col, "#000000", .1))); c.drawRRect(rr(x + q * (w / 2 - 90) - 12, y + 138, 24, 44, 8), fill("#15121f"))


def vignette(c, a=.55): full(c, P(Shader=skia.GradientShader.MakeRadial((W / 2, H * .44), 1250, [rgb("#000000", 0), rgb("#04050f", a)], [.45, 1]), AntiAlias=True))


def cam(c, t, D, kind="push", k=.06):
    """Máy quay: push / pull / drift. Trả về độ trôi ngang cho các lớp nền."""
    v = t / max(D, .1); u = io(v) * .5 + v * .5; z = 1 + k * u if kind == "push" else 1 + k * (1 - u) if kind == "pull" else 1 + k * .4
    c.translate(W / 2 + wob(t, 9, .5) * 5, H * .42 + wob(t, 4, .5) * 4); c.scale(z, z); c.translate(-W / 2, -H * .42); return (u - .5) * (60 if kind == "drift" else 24)


# ---------- chữ động
def kinetic(c, t, p):
    """p = {lines, at (giây từng dòng), hi (chỉ số dòng nhấn), y, size, out}. Từng từ bật lên; dòng nhấn to, vàng, co cho vừa bề ngang."""
    L = p["lines"]; A = p.get("at") or [.1 + .35 * i for i in range(len(L))]; hi = p.get("hi", [len(L) - 1]); width = p.get("width", 880); y = p.get("y", 330); cx = p.get("x", W / 2); fade = 1 - ramp(t, p.get("out", NEVER), .3)
    for i, s in enumerate(L):
        big = i in hi; s = s.upper() if big and p.get("upper", True) else s; w = "Black" if big else "Bold"; z = p.get("size", 62) * (2.3 if big else 1); z = min(z, width / max(1, tw(s, 100, w)) * 100)
        y += z * (1.22 if big else 1.05) + (0 if i == 0 else z * .16); x = cx - tw(s, z, w) / 2; t0 = A[min(i, len(A) - 1)]
        for j, q in enumerate(s.split()):
            u = ramp(t, t0 + j * .07, .32); n = tw(q, z, w)
            if u > 0:
                with at(c, x + n / 2, y + (1 - back(u, 1.3)) * 60, .82 + .18 * back(u)): text(c, q, 0, 0, z, p.get("color", GOLD) if big else "#ffffff", w, a=cl(u * 2) * fade, shadow=.55)
            x += n + tw(" ", z, w)


# ---------- nhân vật nói
def talk(c, t, D, p, X):
    """Cận / trung cảnh một người. who, mood → mood2 (đổi từ giây turn), tone, side, size, tear, over (vai người kia ở tiền cảnh), phone (ánh máy hắt lên), shrug, down (cúi mặt từ giây)"""
    who = p["who"]; L = {**X.look[who], **p.get("wear", {})}; T = TONES[p.get("tone", "night")]; s = p.get("size", 1.45); sd = p.get("side", X.side[who]); c.save(); px = cam(c, t, D, p.get("cam", "push"), p.get("zoom", .07))
    room(c, t, T, px, p.get("lamp", .8), p.get("sky", 0), 7, p.get("place", X.place)); op, rd = X.mouth(who, t); m = mood(p.get("mood", "normal"), p.get("mood2"), ramp(t, p.get("turn", D * .55), .5)); look = p.get("look", -sd)
    yw = look * .55 + wob(t, 3, .8) * .05
    if "gaze_turn" in p: yw = lerp(yw, -look * .35, io(ramp(t, p["gaze_turn"], .6)))
    nod = op * .10 + wob(t, 8) * .05 + p.get("pitch", 0) + .45 * io(ramp(t, p.get("down", NEVER), .6)); x = W / 2 + sd * p.get("off", 70); y = p.get("y", 790); glow(c, x + sd * 160, y, 760, T[3], .16)
    person(c, L, x + px * 1.4, y, s, t, m, yw, nod, wob(t, 5, .7) * 1.6 + p.get("tilt", 0), op, rd, (look * .5, .1 + .6 * nod), tear=p.get("tear", 0) * ss(ramp(t, p.get("tear_at", 0), 1.2)), seed=0 if L["long"] else 2,
           light=("#9cc4ff", .30, 0) if p.get("phone") else (T[3], .34 if p.get("tone", "night") in ("night", "warm", "day") else .2, sd), shrug=p.get("shrug", 0) * math.sin(math.pi * ramp(t, p.get("shrug_at", .3), 1.1)), dim=.10 if p.get("tone") == "dark" else 0)
    if p.get("gest"):
        from dang import gesture
        with at(c, x + px * 1.4, y, s): gesture(c, L, p["gest"], t, ramp(t, p.get("gest_at", -2), .45) * (1 - ramp(t, p.get("gest_end", NEVER), .4)))
    if p.get("over"): blur_layer(c, 9); person(c, X.look[p["over"]], W / 2 - sd * 430 + px * 3, 1120, 2.0, t, back_view=True, seed=5, dim=.55); c.restore()
    motes(c, t, T[3], 14, .25); vignette(c, p.get("vig", .5)); c.restore()


def two(c, t, D, p, X):
    """Hai người trên sofa. gap → gap2 (1 = hai đầu ghế, 0 = sát nhau, từ giây move_at); hug; phones {id: 1}; tone → tone2 (phòng ấm dần từ warm_at)."""
    a, b = X.pair; tn = p.get("tone", "night"); u = ss(ramp(t, p.get("warm_at", D * .2), 2.2)); T = tuple(mix(i, j, u) for i, j in zip(TONES[tn], TONES[p.get("tone2", tn)])); mv = p.get("move_at", D * .3); g = lerp(p.get("gap", 1), p.get("gap2", p.get("gap", 1)), io(ramp(t, mv, 1.5)))
    c.save(); px = cam(c, t, D, p.get("cam", "push"), p.get("zoom", .08)); c.translate(0, p.get("lift", -150)); room(c, t, T, px, p.get("lamp", .9), p.get("sky", 0)); y = 1400; sofa(c, W / 2 + px, y, 960, T); hug = p.get("hug", 0) * io(ramp(t, mv + .9, .8)); near = lerp(-.45, .6, 1 - g)
    for who, q, k in ((a, -1, "a"), (b, 1, "b")):
        op, rd = X.mouth(who, t); m = mood(p.get("mood_" + k, "silent"), p.get("mood2_" + k), ramp(t, p.get("warm_at", D * .4), .6)); ph = p.get("phones", {}).get(who, 0)
        figure(c, X.look[who], W / 2 + q * (132 + 155 * g) + px, y - 4, 1.42, t, -q, seed=0 if q < 0 else 2, phone=ph, lean=(1 - g) * .5 - .1, hug=hug if q > 0 else 0, legs=lerp(-.4, 1, g), m=m, yaw=near + op * .1, pitch=.3 * g * (op < .07) + op * .1 + .3 * ph, op=op, rnd=rd, gaze=(near, .3 * g), light=("#9cc4ff", .24, 0) if ph else None)
    motes(c, t, T[3], 22, .3); vignette(c, .45); c.restore()


# ---------- điện thoại
BZ, BW = 41, 372          # cỡ chữ + bề ngang tin nhắn
def bubble_h(s, size=BZ): return len(wrap(s, size, BW)) * size * 1.34 + 54


def bubble(c, x, y, s, me, t, t0, col=None, size=BZ, heart=False):
    u = ramp(t, t0, .36)
    if u <= 0: return
    L = wrap(s, size, BW); w = max(tw(q, size) for q in L) + 56; h = len(L) * size * 1.34 + 36; ox = -w if me else 0
    with at(c, x, y + h, back(u)):
        c.drawRRect(rr(ox, -h, w, h, 30), fill(col or ("#4f7cff" if me else "#343850")))
        for i, q in enumerate(L): text(c, q, ox + 28, -h + 17 + size * (1.0 + 1.34 * i), size, al="l")
        if heart and t > t0 + .8: draw_heart(c, ox + (14 if me else w - 14), -4, 25 * back(ramp(t, t0 + .8, .4), 3), ROSE)


def draw_heart(c, x, y, r, col, a=1.0):
    if r > .5: c.drawPath(path(("M", x, y + r), ("C", x - r * 1.7, y - r * .1, x - r * .9, y - r * 1.2, x, y - r * .35), ("C", x + r * .9, y - r * 1.2, x + r * 1.7, y - r * .1, x, y + r), "Z"), fill(col, a))


def dots(c, x, y, t, r=10, col="#aab0cc", gap=2.9):
    for i in range(3): k = max(0, math.sin(t * 5 - i * .8)); c.drawCircle(x + (i - 1) * r * gap, y - k * r * .9, r, fill(col, .55 + .45 * k))


def clock_at(k, t):
    """k = "21:40" hoặc [từ, đến, giây bắt đầu, giây xong]"""
    if isinstance(k, str): return k
    a, b, s, e = k; f = lambda q: int(q[:2]) * 60 + int(q[3:]); v = int(lerp(f(a), f(b), io(ramp(t, s, e - s)))); return f"{v // 60:02d}:{v % 60:02d}"


def chat_ui(c, t, p, X):
    me, you = p["who"], p["with"]; ck = p.get("clock"); c.drawRect(skia.Rect.MakeWH(560, 1150), vgrad(0, 1150, "#1c1f30", "#12131f")); y = 1030; place = []
    for m in reversed(p["msgs"]):                                            # xếp từ dưới lên, tin mới đẩy tin cũ lên
        y -= (bubble_h(m["text"]) + (40 if m.get("time") else 0)) * ss(ramp(t, m["at"], .3)); place.append((m, y))
    ty = ss(ramp(t, p.get("typing_at", NEVER), .3)) * (1 - ss(ramp(t, p.get("typing_end", NEVER), .2)))
    if ty: y0 = 76 * ty; place = [(m, y - y0) for m, y in place]
    for m, y in place:
        mine = m["from"] == me; bubble(c, 534 if mine else 26, y, m["text"], mine, t, m["at"], m.get("color"), heart=m.get("heart"))
        if m.get("time"): text(c, m["time"], 530 if mine else 32, y + bubble_h(m["text"]) + 14, 23, "#9aa0ba", "Bold", "r" if mine else "l", ramp(t, m["at"] + .2, .3))
    if ty > .5: c.drawRRect(rr(26, 966, 132, 62, 31), fill("#343850")); dots(c, 92, 1000, t, 9)
    c.drawRect(skia.Rect.MakeWH(560, 178), fill("#242841")); text(c, clock_at(ck, t) if ck else "", 84, 50, 26); r = ss(ramp(t, p["ring_at"], .4)) if "ring_at" in p else 0
    if r: glow(c, 92, 122, 110 * (1 + .1 * math.sin(t * 7)), ROSE, .6 * r)
    avatar(c, X.look[you], 92, 122, 38, ring=r, t=t); st = p.get("status", ""); text(c, X.name[you], 152, 120 if st else 134, 32, al="l"); text(c, st, 152, 154, 22, "#9aa0ba", "Bold", "l")
    c.drawRRect(rr(26, 1060, 508, 64, 32), fill("#2b2f48")); d = p.get("draft")
    if d:                                                                    # gõ rồi xoá: [chữ, gõ từ, gõ xong, xoá từ, xoá xong]
        s, a, b, e, f = d; n = len(s) * ramp(t, a, b - a) * (1 - ramp(t, e, f - e)); v = s[:round(n)]; text(c, v, 54, 1103, 30, al="l")
        if int(t * 2.2) % 2 == 0 or 0 < n < len(s): c.drawRect(skia.Rect.MakeXYWH(57 + tw(v, 30), 1076, 3, 34), fill("#8fb4ff"))
    else: text(c, "Nhắn tin…", 54, 1103, 28, "#767d9c", "Bold", "l")


def held(c, t, p, X, ui, u=1.0, glowc="#8fb4ff", s=1.02):
    """Điện thoại trượt lên trong tay người xem."""
    inn = 1 - back(ramp(t, 0, .5), .9) if p.get("enter", True) else 0; dy = inn * 1100
    from dang import grip_back, grip_front
    rot = wob(t, 2, .6) * 1.4 - 1.5; L = {**X.look[p["who"]], **p.get("wear", {})}; d = p.get("draft"); tap = 0
    if d: k = ss(ramp(t, d[1] - .3, .3)) * (1 - ss(ramp(t, d[4], .3))); on = d[1] < t < d[2] or d[3] < t < d[4]; tap = k * (.86 + (.14 * math.sin(t * 24) if on else 0))      # ngón cái gõ thật khi đang gõ / xoá
    with at(c, W / 2, 760 + dy, s, rot): grip_back(c, L)
    phone(c, W / 2, 760 + dy, s, ui, rot, glowc=glowc, g=.32)
    with at(c, W / 2, 760 + dy, s, rot): grip_front(c, L, tap)


def chat(c, t, D, p, X):
    """Màn hình chat. msgs: [{from, text, at, time, heart}], clock, sky [trời lúc đầu, lúc cuối] chạy theo clock, draft (gõ rồi xoá), ring_at (viền story hiện), big_clock"""
    T = TONES[p.get("tone", "cold")]; k = p.get("clock"); u = io(ramp(t, k[2], k[3] - k[2])) if isinstance(k, list) else 1; s0, s1 = p.get("sky", [0, 0]); sky = lerp(s0, s1, u); T = tuple(mix(a, b, sky * .8) for a, b in zip(T, TONES["day"]))
    c.save(); px = cam(c, t, D, p.get("cam", "push"), .05); room(c, t, T, px, (1 - sky) * p.get("lamp", .8), sky, 8, p.get("place", "living_room")); c.restore()
    c.save(); cam(c, t, D, p.get("cam", "push"), .05); big = p.get("big_clock") and k
    if big: c.translate(0, 100)
    held(c, t, p, X, lambda q: chat_ui(q, t, p, X), s=.86 if big else 1.02); c.restore(); motes(c, t, "#bcd0ff", 16, .25); vignette(c, .5)
    if big: text(c, clock_at(k, t), W / 2, 262, 150, "#ffffff", "Black", shadow=.6)


def party(c, t, w, h, X, star, k=None):
    """Bữa ăn vui trong story: đèn vàng, bạn bè, ly cụng nhau."""
    c.drawRect(skia.Rect.MakeWH(w, h), vgrad(0, h, "#f2994a", "#c8465c")); r = random.Random(4); k = k or w / 560; ty = h * .74
    for i in range(18): c.drawCircle(r.random() * w, r.random() * h * .6, r.uniform(14, 52), fill("#ffe2a0", .16 + .12 * math.sin(t * 2 + i), 6))
    for i in range(9): x = i * w / 8; y = 250 * k + 34 * math.sin(i * 2.1); c.drawLine(x, 0, x, y, line("#7c2d46", 3)); glow(c, x, y, 80, "#fff0b8", .7); c.drawCircle(x, y, 11, fill("#fff6d8"))
    fr = [dict(LOOK["female"], hair="#6b3a2a", shine="#95573f", top="#f7d26a", top2="#d8ae42"), dict(LOOK["male"], hair="#3a2a22", shine="#5d4536", top="#e8eef6", top2="#b9c6da")]
    for i, (x, dy, s, L) in enumerate(((-172, -400, .66, fr[0]), (172, -420, .66, fr[1]), (4, -340, .86, X.look[star]))):
        person(c, L, w / 2 + x * k, ty + (dy - abs(math.sin(t * 3.2 + i * 1.3)) * 14) * k, s * k, t, MOOD["happy"], yaw=(.4, -.4, .1)[i], tilt=math.sin(t * 2.4 + i) * 4, op=max(0, math.sin(t * 7 + i * 2)) * .7, seed=i + 3)
    c.drawRect(skia.Rect.MakeLTRB(0, ty, w, h), vgrad(ty, h, "#7a3340", "#4b1f30")); c.drawOval(skia.Rect.MakeXYWH(w / 2 - 140 * k, ty - 10 * k, 280 * k, 104 * k), fill("#2c1a26")); c.drawOval(skia.Rect.MakeXYWH(w / 2 - 120 * k, ty - 2 * k, 240 * k, 72 * k), fill("#e2552f"))
    for i in range(6): a = i * 1.05 + t * .5; c.drawCircle(w / 2 + math.cos(a) * 82 * k, ty + 32 * k + math.sin(a) * 19 * k, 13 * k, fill(("#ffd166", "#8ccf7e", "#ffe9d0")[i % 3]))
    for i in range(4): u = (t * .45 + i * .25) % 1; c.drawCircle(w / 2 + math.sin(u * 5 + i) * 30 * k + (i - 1.5) * 34 * k, ty - u * 170 * k, (12 + 30 * u) * k, fill("#ffffff", .18 * (1 - u), 12))
    hit = abs(math.sin(t * 1.6)) ** 6; gy = ty - 96 * k - 24 * hit * k; me = X.look[star]; sy = gy + (26 - 20 * hit) * k      # người đăng story tự nâng ly ở giữa
    c.drawLine(w / 2 + 96 * k, ty + 34 * k, w / 2 + 22 * k, sy + 26 * k, line(me["top2"], 46 * k))
    with at(c, w / 2, sy, k): c.drawRRect(rr(-27, -44, 54, 92, 12), fill("#fff8e8", .4)); c.drawRRect(rr(-23, -22, 46, 66, 9), fill("#ffbf3f", .95)); c.drawRRect(rr(-25, -38, 50, 20, 10), fill("#fffdf4")); c.drawCircle(26, 14, 25, fill(me["skin"])); [c.drawRRect(rr(2, -14 + j * 15, 30, 13, 6), fill(me["skin"])) for j in range(3)]
    for q in (-1, 1):
        mx = w / 2 + q * (124 - 62 * hit) * k; c.drawLine(mx + q * 150 * k, gy + 120 * k, mx + q * 34 * k, gy + 14 * k, line(fr[0 if q < 0 else 1]["top2"], 46 * k)); L = fr[0 if q < 0 else 1]; c.drawCircle(mx + q * 26 * k, gy + 8 * k, 25 * k, fill(L["skin"]))
        with at(c, mx, gy, k, q * (-8 - 10 * hit)): c.drawRRect(rr(-27, -44, 54, 92, 12), fill("#fff8e8", .4)); c.drawRRect(rr(-23, -22, 46, 66, 9), fill("#ffbf3f", .95)); c.drawRRect(rr(-25, -38, 50, 20, 10), fill("#fffdf4")); [c.drawRRect(rr(6 if q > 0 else -34, -14 + j * 15, 28, 13, 6), fill(L["skin"])) for j in range(3)]
    if hit > .6:
        for i in range(8): a = i * math.pi / 4; x, y = math.cos(a) * k, math.sin(a) * k; c.drawLine(w / 2 + x * 44, gy - 46 * k + y * 34, w / 2 + x * 84, gy - 46 * k + y * 68, line("#fff3c4", 5 * k, hit))


def story_ui(c, t, p, X, D):
    party(c, t, 560, 1150, X, p["star"]); c.drawRect(skia.Rect.MakeWH(560, 240), P(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 240)], [rgb("#000000", .6), rgb("#000000", 0)])))
    for i in range(3):
        x = 26 + i * 172; u = cl(t / max(D, .5) * 2.4 - i + .3); c.drawRRect(rr(x, 78, 160, 7, 3), fill("#ffffff", .35))
        if u > 0: c.drawRRect(rr(x, 78, 160 * u, 7, 3), fill("#ffffff"))
    avatar(c, X.look[p["star"]], 70, 140, 32, ring=1, t=t); text(c, X.name[p["star"]], 124, 136, 30, al="l"); text(c, p.get("ago", "Vừa xong"), 124, 168, 23, "#ffe9d8", al="l")


def story(c, t, D, p, X):
    """Story đang chạy trên điện thoại. who = người xem, star = người đăng; có chat thì mở story từ ảnh đại diện trong chat tại giây open."""
    o = p.get("open", 0); u = io(ramp(t, o, .45)); ch = p.get("chat")

    def ui(q):
        if ch and u < 1: chat_ui(q, t, ch, X)
        if u > 0 or not ch:
            q.save()
            if ch: z = skia.Path(); z.addCircle(92, 122, 38 + 1250 * u); q.clipPath(z, skia.ClipOp.kIntersect, True)
            story_ui(q, max(0, t - o), p, X, max(.5, D - o)); q.restore()
    v = u if ch else 1; c.save(); px = cam(c, t, D, "push", .08); room(c, t, TONES[p.get("tone", "cold")], px, .35, 0, 8); glow(c, W / 2, 800, 1000, "#ff9a55", .45 * v); held(c, t, dict(p, enter=bool(ch) and p.get("enter", True)), X, ui, glowc=mix("#8fb4ff", "#ffa25e", v), s=1.02 + .04 * v); vignette(c, .5); c.restore()


def portal(c, t, D, p, X):
    """Tương phản: một mình trong phòng tối (who), phía trên là cuộc vui khổng lồ của người kia (star)."""
    c.save(); cam(c, t, D, p.get("cam", "pull"), .12); full(c, vgrad(0, H, "#10142b", "#080a18")); u = io(ramp(t, .1, .7)); w, h = 780, 760; x, y = W / 2 - w / 2, 170; glow(c, W / 2, y + h / 2, 1000, "#ff9a55", .5 * u)
    with at(c, W / 2, y + h / 2, lerp(.2, 1, u)): c.translate(-W / 2, -y - h / 2); c.save(); c.clipRRect(rr(x, y, w, h, 54), skia.ClipOp.kIntersect, True); c.translate(x, y - 60); party(c, t, w, 960, X, p["star"], 1.06); c.restore(); c.drawRRect(rr(x, y, w, h, 54), line("#fff0d8", 7, .9))
    fy = 1310; c.drawOval(skia.Rect.MakeXYWH(W / 2 - 330, fy + 170, 660, 80), fill("#ff9a55", .16 * u, 26)); c.drawRRect(rr(W / 2 - 170, fy - 6, 300, 190, 26), fill("#262c50"))
    figure(c, X.look[p["who"]], W / 2 - 30, fy, .88, t, 1, m=MOOD["sad"], phone=1, yaw=.25, pitch=.75, gaze=(.2, .8), light=("#9cc4ff", .24, 0)); motes(c, t, "#ffb27a", 20, .3); vignette(c, .5); c.restore()


# ---------- ẩn dụ
def dayring(c, t, D, p, X):
    """Vòng một ngày quanh người nói: items = [[chữ, phần 0–1, màu, giây]]; gap_label/gap_at = phần mỏng còn thừa."""
    who = p["who"]; c.save(); cam(c, t, D, "push", .05); full(c, vgrad(0, H, "#2a3262", "#12152c")); cx, cy, R = W / 2, 780, 330; glow(c, cx, cy, 720, "#6f8cff", .25); c.drawCircle(cx, cy, R, line("#ffffff", 92, .08))
    c.save(); z = skia.Path(); z.addCircle(cx, cy, R - 56); c.clipPath(z, skia.ClipOp.kIntersect, True); c.drawCircle(cx, cy, R, fill("#3d4781")); op, rd = X.mouth(who, t)
    person(c, X.look[who], cx, cy - 10, 1.12, t, MOOD[p.get("mood", "frustrated")], X.side[who] * -.45, op * .1, wob(t) * 2, op, rd, seed=2, shrug=.5 * math.sin(math.pi * ramp(t, .6, 1.2))); c.restore(); a = -90; tags = []
    for s, part, col, t0 in p["items"]:
        u = io(ramp(t, t0, .7)); q = line(col, 92); q.setStrokeCap(P.kButt_Cap)
        if u > 0: c.drawArc(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), a, max(.1, 360 * part * u - 2), False, q)
        tags.append((s, math.radians(a + 180 * part), ramp(t, t0 + .35, .35), col)); a += 360 * part
    for s, m, u, col in tags:
        if u > 0 and s.startswith("icon:"):
            from canh_dien import icon
            with at(c, cx + math.cos(m) * R, cy + math.sin(m) * R, back(u) * (1 + .05 * math.sin(t * 5 + m))): c.drawCircle(0, 0, 92, fill("#ffffff")); icon(c, s[5:], 0, 0, 1.05, t)
        elif u > 0:
            n = tw(s, 46, "Black") + 60
            with at(c, cl(cx + math.cos(m) * R, n / 2 + 50, W - n / 2 - 50), cy + (math.sin(m) if n < 320 else .68) * R, back(u)): c.drawRRect(rr(-n / 2, -44, n, 90, 45), fill("#ffffff")); text(c, s, 0, 16, 46, mix(col, "#000000", .5), "Black")
    u = ramp(t, p.get("gap_at", NEVER), .4)
    if u > 0 and "gap_who" in p:
        m = math.radians((a + 270) / 2); gx, gy = cx + math.cos(m) * R, cy + math.sin(m) * R - 130; v = 0 if p.get("gap_keep") else ss(ramp(t, p["gap_at"] + .35, .5)); k = back(u, 2) * lerp(1, .55, v); c.drawLine(gx, gy + 40, gx, cy + math.sin(m) * R, line(ROSE, 7, 1 - .6 * v)); glow(c, gx, gy, 200, ROSE, .6 * u * (1 - v)); avatar(c, X.look[p["gap_who"]], gx, gy, 74 * k, bg=mix("#e0697a", "#4a4f6d", v)); c.drawCircle(gx, gy, 75 * k, fill("#2a3262", .45 * v))
    elif u > 0: m = math.radians((a + 270) / 2); gx, gy = cx + math.cos(m) * R, cy + math.sin(m) * R; glow(c, gx, gy, 160 * (1 + .12 * math.sin(t * 6)), ROSE, .9 * u); c.drawCircle(gx, gy, 24 * back(u, 3), fill(ROSE)); c.drawLine(gx, gy - 34, gx, gy - 34 - 80 * out(u), line(ROSE, 7)); text(c, p["gap_label"], gx, gy - 140, 64, ROSE, "Black", a=u, shadow=.4)
    motes(c, t, "#aebcff", 18, .25); vignette(c, .4); c.restore()


def papers(c, t, D, p, X):
    """Giấy rơi dồn lên người nói: title, items = [[chữ, giây tích]]"""
    who = p["who"]; sd = X.side[who]; T = TONES["cold"]; c.save(); px = cam(c, t, D, "push", .05); room(c, t, T, px, .5, 0, 8); op, rd = X.mouth(who, t)
    person(c, X.look[who], W / 2, 590, 1.25, t, mood(p.get("mood", "frustrated")), -sd * .45, op * .12, wob(t, 5) * 2, op, rd, (-sd * .4, 0), seed=2, light=(T[3], .18, sd), shrug=.9 * math.sin(math.pi * ramp(t, D * .55, 1.0))); r = random.Random(6); I = p["items"]
    for i in range(15):
        e = out(ramp(t, .1 + i * D * .04, .5)); y1 = 1330 - (i // 5) * 90 + r.uniform(-30, 60); r1 = r.uniform(-22, 22)
        if e <= 0: continue
        with at(c, lerp(-40 if i % 2 else W + 40, 110 + (i * 367 % 860), e ** 2), lerp(-320, y1, e), .9, r1 + (1 - e) * 60):
            c.drawRRect(rr(-128, -158, 260, 330, 8), fill("#000000", .25, 12)); c.drawRRect(rr(-130, -165, 260, 330, 8), fill("#e9e4da")); c.drawRect(skia.Rect.MakeXYWH(-92, -128, 120, 22), fill("#7f88b8"))
            for k in range(5): c.drawLine(-92, -60 + k * 42, 92 - 50 * (k % 2), -60 + k * 42, line("#c6c2d4", 9))
    u = ramp(t, p.get("sheet_at", .3), .45)
    if u > 0:
        n = 190 + len(I) * 92
        with at(c, W / 2, lerp(2300, 1080, back(u, 1)), 1.0, -3 + wob(t) * .8):
            c.drawRRect(rr(-330, -124, 668, n, 16), fill("#000000", .35, 22)); c.drawRRect(rr(-334, -134, 668, n, 16), fill("#fffaf0")); text(c, p["title"], 0, -50, 62, "#c43c4e", "Black"); c.drawLine(-280, -22, 280, -22, line("#c43c4e", 5))
            for k, (s, a) in enumerate(I):
                yy = 42 + k * 88; c.drawRRect(rr(-280, yy - 32, 48, 48, 10), line("#4b5072", 5)); text(c, s, -206, yy + 8, 44, "#2c3050", "Bold", "l"); v = ramp(t, a, .28)
                if v > 0: c.drawPath(path(("M", -272, yy - 10), ("L", -258, yy + 6), ("L", -258 + 34 * v, yy + 6 - 46 * v)), line("#c43c4e", 9))
    vignette(c, .4); c.restore()


def put_down(c, t, D, p, X):
    """Im lặng: tay đặt điện thoại xuống bàn, màn hình tắt, phòng tối lại."""
    d = p.get("at", .9); u = io(ramp(t, .15, d)); off = ss(ramp(t, d + .1, .35)); c.save(); cam(c, t, D, "push", .1); full(c, vgrad(0, H, mix("#6a4a52", "#2b2438", off), mix("#4b3344", "#17131f", off)))
    for i in range(9): c.drawLine(-300, 160 + i * 230, W + 300, 120 + i * 230, line("#000000", 5, .16))
    c.drawCircle(190, 470, 138, fill("#000000", .25, 20)); c.drawArc(skia.Rect.MakeXYWH(270, 410, 100, 100), -90, 180, False, line("#cfc7ba", 24)); c.drawCircle(180, 455, 128, fill(mix("#e9e2d6", "#8f8a9c", off))); c.drawCircle(180, 455, 98, fill("#4a2c26"))
    s = lerp(1.15, .86, u); x, y = W / 2 + 30, lerp(760, 900, u); lv = io(ramp(t, d + .3, .7)); c.drawRRect(rr(x - 290 * s, y - 540 * s, 620 * s, 1200 * s, 80), fill("#000000", .3 + .25 * u, lerp(70, 16, u)))
    from dang import grip_back, grip_front; L = X.look[p["who"]]; rot = lerp(-4, 7, u)
    with at(c, x + lv * 620, y + lv * 560, s, rot + lv * 12): grip_back(c, L)
    phone(c, x, y, s, lambda q: chat_ui(q, 9, p["chat"], X) if p.get("chat") else story_ui(q, t, p, X, D), lerp(-4, 7, u), lit=1 - off, glowc="#8fb4ff" if p.get("chat") else "#ffa25e", g=.4)
    with at(c, x + lv * 620, y + lv * 560, s, rot + lv * 12): grip_front(c, L, tips=lv < .02)
    vignette(c, .45 + .25 * off); c.restore()


def wait(c, t, D, p, X):
    """Chờ: người nhỏ xíu giữa khoảng trống, ba chấm "đang nhập" khổng lồ mãi không thành lời, máy lùi dần. comes + comes_at: người kia bước tới ngồi cạnh, trời ấm lên."""
    ca = p.get("comes_at", NEVER); v = io(ramp(t, ca, 1.3)); lone = "comes" not in p; c.save(); u = io(t / D); z = lerp(1.35, .95, u) if lone else lerp(1.0, 1.25, u); full(c, vgrad(0, H, mix("#0e1330", "#7a4a63", v), mix("#2c3768", "#e09a7c", v))); r = random.Random(2)
    for i in range(60): c.drawCircle(r.random() * W, r.random() * 1100, r.uniform(1, 3.4), fill("#ffffff", (.3 + .5 * abs(math.sin(t + i))) * (1 - .7 * v)))
    c.translate(W / 2, 1180); c.scale(z, z); c.translate(-W / 2, -1330); mx, my = (890, 800) if lone else (800, 560); glow(c, mx, my, 420, mix("#c9d6ff", "#ffd9a0", v), .5); c.drawCircle(mx, my, 92 if not lone else 70, fill(mix("#e8eeff", "#ffe7bd", v))); r = random.Random(5); x = -700
    while x < W + 700: bw = r.uniform(90, 170); bh = r.uniform(120, 420); c.drawRect(skia.Rect.MakeXYWH(x, 1560 - bh, bw + 2, bh), fill(mix("#161d42", "#8f5868", v))); x += bw
    if lone:
        with at(c, W / 2 - 40, 800, back(ramp(t, .2, .5))): c.drawPath(path(("M", -120, 70), ("L", -150, 160), ("L", -40, 92), "Z"), fill("#48548f")); c.drawRRect(rr(-210, -95, 420, 190, 95), fill("#48548f")); dots(c, 0, 14, t, 28, "#dfe6ff", 3.4)
    c.drawRect(skia.Rect.MakeLTRB(-900, 1560, W + 900, 3200), fill(mix("#0b0f24", "#50334c", v))); lx = 130; c.drawLine(lx, 1566, lx, 900, line("#0b0f24", 14)); c.drawLine(lx, 900, lx + 90, 880, line("#0b0f24", 12)); glow(c, lx + 96, 900, 420, "#ffd08a", .6); c.drawOval(skia.Rect.MakeXYWH(lx + 60, 878, 74, 26), fill("#fff0cf"))
    c.drawOval(skia.Rect.MakeXYWH(W / 2 - 420, 1548, 840, 50), fill("#000000", .4, 16))
    for yy in (1180, 1250): c.drawRRect(rr(250, yy, 580, 40, 12), fill("#7a5348"))
    for x in (270, 784): c.drawRect(skia.Rect.MakeXYWH(x, 1180, 26, 386), fill("#2a1f2c"))
    c.drawRRect(rr(230, 1366, 620, 36, 12), fill("#94665a")); a = p["who"]; opa, rda = X.mouth(a, t)
    figure(c, X.look[a], 390, 1366, .92, t, 1, m=mood(p.get("mood", "sad"), "calm", ramp(t, ca + .9, .6)), phone=1 if v < .5 else 0, yaw=.2 + .4 * v, pitch=.6 * (1 - v), op=opa, rnd=rda, gaze=(.4, .6 * (1 - v)), light=("#9cc4ff", .24 * (1 - v), 0))
    if v > 0: op, rd = X.mouth(p["comes"], t); figure(c, X.look[p["comes"]], lerp(1300, 690, v), 1366 - abs(math.sin(v * 9)) * 12 * (1 - v), .92, t, -1, seed=2, m=MOOD["regretful"], yaw=.5, pitch=op * .1, op=op, rnd=rd, gaze=(.5, .1))
    c.restore(); vignette(c, .5 * (1 - .4 * v))


def strike(c, t, D, p, X):
    """Người nói + một chữ lớn bị gạch bỏ: word, word_at, strike_at."""
    talk(c, t, D, dict(p, size=p.get("size", 1.4), y=p.get("y", 700)), X); u = ramp(t, p.get("word_at", .3), .35); s = p["word"]; z = min(280, 880 / tw(s, 100, "Black") * 100); f = 1 - ramp(t, p.get("out", D - .25), .25)
    if u > 0:
        n = tw(s, z, "Black"); v = out(ramp(t, p["strike_at"], .3))
        with at(c, W / 2, 1230, .7 + .3 * back(u), -4):
            text(c, s, 0, z * .36, z, "#ffffff", "Black", a=cl(u * 2) * f, shadow=.8)
            if v > 0: c.drawLine(-n / 2 - 40, 14, -n / 2 - 40 + (n + 80) * v, -14, line(ROSE, 34, f))


def threads(c, t, D, p, X):
    """Hai người quay vào nhau, hai đầu sợi dây chạy lại thành trái tim. Cho câu "thống nhất", "cùng nhau"."""
    a, b = X.pair; T = TONES["warm"]; c.save(); cam(c, t, D, "push", .06); full(c, vgrad(0, H, "#4a2f55", "#b8607a")); glow(c, W / 2, 760, 900, "#ffcf9a", .4); d = p.get("dur", 1.8); u = io(ramp(t, .2, d))
    for who, q in ((a, -1), (b, 1)): op, rd = X.mouth(who, t); person(c, X.look[who], W / 2 + q * lerp(345, 225, u), 1010, 1.12, t, mood("silent", "calm", u), -q * .62, op * .1, q * lerp(0, -5, u), op, rd, (-q * .6, 0), seed=0 if q < 0 else 2, light=(T[3], .35, -q))
    R = 15.5; N = 60; heart = [(W / 2 + 16 * math.sin(k) ** 3 * R, 470 - (13 * math.cos(k) - 5 * math.cos(2 * k) - 2 * math.cos(3 * k) - math.cos(4 * k)) * R) for k in (math.pi * (1 + i / N) for i in range(2 * N + 1))]; n = int(N * u); h = skia.Path()
    for side in (heart[:n + 1], heart[::-1][:n + 1]):
        if len(side) > 1:
            h.moveTo(*side[0])
            for q in side[1:]: h.lineTo(*q)
    c.drawPath(h, line("#ffd9c9", 30, .35, 12)); c.drawPath(h, line("#fff3ea", 12)); v = ramp(t, .2 + d, .4)
    if v > 0: draw_heart(c, W / 2, 470, 120 * back(v, 2) * (1 + .03 * math.sin(t * 6)), ROSE)
    motes(c, t, "#ffe2c0", 26, .4); vignette(c, .35); c.restore()


def hug(c, t, D, p, X):
    """Bước lại gần rồi ôm thật, phòng ấm dần. at = giây bắt đầu bước tới, dur"""
    from dang import embrace
    a, b = X.pair; u = ramp(t, p.get("at", .2), p.get("dur", 1.5)); v = ss(u); T = tuple(mix(i, j, v) for i, j in zip(TONES[p.get("tone", "night")], TONES["warm"])); c.save(); px = cam(c, t, D, p.get("cam", "push"), .10); room(c, t, T, px, .9, 0, 6); glow(c, W / 2, 900, 900, "#ffc98f", .30 * v)
    if X.look[b]["long"] and not X.look[a]["long"]: a, b = b, a; c.translate(W, 0); c.scale(-1, 1)       # cô luôn là người tựa vào anh, dù đứng bên nào
    embrace(c, X.look[a], X.look[b], W / 2, p.get("y", 760), p.get("s", 1.22), t, u, (T[3], .26, 1)); motes(c, t, T[3], 22, .3); vignette(c, .4); c.restore()


def card(c, t, D, p, X):
    """Kết: hai người sát nhau trong phòng ấm; message → ask (từ ask_at) + choices. hi = cụm tô vàng."""
    k0 = p.get("ask_at", NEVER); sw = ss(ramp(t, k0 - .45, .35)); part = p.get("part")      # part: bg = bỏ chữ, msg / ask = chỉ chữ (tách lớp cho CapCut)
    if part in (None, "bg"): q = p.get("scene"); KINDS[q["kind"]](c, t + q.get("t", 0), D + q.get("t", 0), q["p"], X) if q else hug(c, t + 9, D + 9, dict(at=-9, y=1010, s=1.02, cam="pull"), X)
    if part in (None, "bg"): c.drawRect(skia.Rect.MakeWH(W, H), P(Shader=skia.GradientShader.MakeLinear([(0, 300), (0, 1150)], [rgb("#1d1230", .93), rgb("#1d1230", 0)])))
    msg = p.get("message", ""); low = msg.lower(); pos = k = 0; y = 300; z = 56
    if sw < 1 and part in (None, "msg"):
        for s in wrap(msg, z, 880):
            x = W / 2 - tw(s, z) / 2
            for q in s.split():
                j = low.index(q.lower(), pos); pos = j + len(q); g = any(low.find(h.lower()) <= j < low.find(h.lower()) + len(h) for h in p.get("hi", []) if h.lower() in low); u = ramp(t, .35 + k * .075, .4); k += 1
                text(c, q, x, y + (1 - out(u)) * 26, z, GOLD if g else "#ffffff", al="l", a=u * (1 - sw), shadow=.5); x += tw(q + " ", z)
            y += 80
    if sw > 0 and part in (None, "ask"):
        L = wrap(p["ask"], 62, 880, "Black")
        for i, s in enumerate(L): u = ramp(t, k0 + i * .14, .4); text(c, s, W / 2, 320 + i * 90 + (1 - back(u)) * 40, 62, GOLD, "Black", a=cl(u * 1.6), shadow=.5)
        for i, s in enumerate(p.get("choices", [])[:2]):
            u = ramp(t, k0 + .8 + i * .18, .4)
            if u > 0:
                with at(c, W / 2 + (i - .5) * 430, 320 + len(L) * 90 + 30, back(u) * (1 + .02 * math.sin(t * 4 + i * 2))): c.drawRRect(rr(-190, -52, 380, 104, 52), fill((ROSE, "#4fb3a5")[i])); text(c, s, 0, 15, 42, w="Black")


KINDS = dict(hug=hug, talk=talk, two=two, chat=chat, story=story, portal=portal, dayring=dayring, papers=papers, put_down=put_down, wait=wait, strike=strike, threads=threads, card=card)
