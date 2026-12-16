"""Phụ đề: chữ lấy nguyên từ kịch bản, mốc từ giọng thật. Xuất SRT + ASS (ASS để in vào hình)."""
import re
from common import FONTS, dump


JOIN = set("nhưng mà vì nên để thì và hay hoặc lại nếu khi lúc của với không như đang là tại vẫn mỗi cùng rồi còn".split())


def chunks(words, size, lines, comma=False):
    """Gom chữ thành khối ≤ `lines` dòng × `size` ký tự, ngắt ở dấu câu khi được."""
    out = []; S = [[]]
    for w in words:                                                          # mỗi câu một nhóm; câu một chữ ("Ủa?") đi cùng câu sau nếu nói liền
        if S[-1] and S[-1][-1][2][-1] in ".?!…" and (len(S[-1]) >= 2 or w[0] - S[-1][-1][1] > .3): S.append([])
        S[-1].append(w)
    fits = lambda q: len(wrap([x[2] for x in q], size)) <= lines
    def cost(q, i):                                                          # ngắt sau chữ i−1: dấu phẩy > quãng nghỉ > trước từ nối > cho đều
        n = q[i][2].lower().strip(",.?!"); return abs(i / len(q) - .5) * 2 - 1.2 * (q[i - 1][2][-1] in ",;:") - .6 * (q[i][0] - q[i - 1][1] > .12) - .7 * (n in JOIN) + 3 * (min(i, len(q) - i) < 2)
    def split(q):
        if len(q) < 4 or fits(q) and not (comma and any(x[2][-1] == "," for x in q[3:-2]) and len(q) > 6): return [q]
        i = min(range(1, len(q)), key=lambda i: cost(q, i)); return split(q[:i]) + split(q[i:])
    for q in S: out += split(q)
    return [q for q in out if q]


def wrap(ws, size):
    L = [""]
    for w in ws:
        if L[-1] and len(L[-1]) + 1 + len(w) > size: L.append(w)
        else: L[-1] = (L[-1] + " " + w).strip()
    if len(L) == 2 and len(L[1]) < len(L[0]) * .45:                                                    # cân hai dòng
        a = " ".join(L).split(); i = min(range(1, len(a)), key=lambda i: abs(len(" ".join(a[:i])) - len(" ".join(a[i:])))); b = [" ".join(a[:i]), " ".join(a[i:])]
        if max(map(len, b)) <= size: L = b
    return L


def pill(lines, size, W, bottom):
    from PIL import ImageFont
    f = ImageFont.truetype(str(FONTS / "BeVietnamPro-Bold.ttf"), 200); k = size / sum(f.getmetrics()); w = max(f.getlength(l) for l in lines) * k + size * 1.0; h = size * len(lines) + size * .5; x, y = (W - w) / 2, bottom - size * len(lines) - size * .25; r = size * .42; q = r * .45
    a, b, c, d = (round(v) for v in (x, y, x + w, y + h)); r, q = round(r), round(q)
    return (rf"{{\an7\pos(0,0)\bord0\shad0\1c&H1E0D0B&\1a&H48&\p1}}m {a + r} {b} l {c - r} {b} b {c - q} {b} {c} {b + q} {c} {b + r} l {c} {d - r} b {c} {d - q} {c - q} {d} {c - r} {d} l {a + r} {d} b {a + q} {d} {a} {d - q} {a} {d - r} l {a} {b + r} b {a} {b + q} {a + q} {b} {a + r} {b}")


def tc(t, ass=False):
    k = round(t * (100 if ass else 1000)); u = 100 if ass else 1000; s, f = divmod(k, u)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}.{f:02d}" if ass else f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d},{f:03d}"


def build(prj):
    b = prj.board; vo = prj.voice; S = prj.get("subtitle"); kw = {e["id"]: e["keywords"] for s in prj.script["scenes"] for e in s["elements"]}; cues = []
    esc = lambda s: s.replace("\\", "/").replace("{", "(").replace("}", ")"); M = b.get("mode") == "motion"; S = {**S, **prj.get("subtitle_motion")} if M else S; u = min(prj.W, prj.H) / 1080; size = round(S["size"] * u); wide = S["max_chars"] if prj.W < prj.H * 1.2 else 40
    for d in b["dialogue"]:
        C = chunks(vo[d["id"]]["words"], wide, S["max_lines"], M)
        for i, c in enumerate(C):
            s = d["start"] + c[0][0] - .04; e = d["start"] + C[i + 1][0][0] - .04 if i + 1 < len(C) else max(d["end"] + .15, s + .7)
            cues.append(dict(start=max(0, round(s, 3)), end=round(e, 3), lines=wrap([w[2] for w in c], wide), id=d["id"]))
    for a, n in zip(cues, cues[1:]): a["end"] = min(a["end"], n["start"])
    y = S["keyword_color"]; y = f"&H{y[4:6]}{y[2:4]}{y[:2]}&"; ev = []
    for c in cues:
        t = r"\N".join(esc(l) for l in c["lines"])
        for k in kw.get(c["id"], []): t = re.sub(r"(?:\s|\\N)+".join(map(re.escape, esc(k).split())), lambda m: rf"{{\c{y}}}{m[0]}{{\r}}", t, flags=re.I)
        if M: ev.append(f"Dialogue: 0,{tc(c['start'], 1)},{tc(c['end'], 1)},Sub,,0,0,0,,{pill(c['lines'], size, prj.W, prj.H - round(S['bottom'] * prj.H / 1920))}")      # nền bo tròn: chữ đọc được trên mọi hình
        ev.append(f"Dialogue: 1,{tc(c['start'], 1)},{tc(c['end'], 1)},Sub,,0,0,0,,{t}")
    sc = prj.script; cs = b["card_start"] + .35; ce = b["total"] - .3; y0 = round(prj.H * .60)
    card = [("Msg", sc["message"])] + [("Ask", x) for x in (sc["question"], sc["cta"]) if x]
    for st, tx in card if b.get("mode") != "motion" else []:              # motion: thẻ kết đã vẽ trong cảnh
        if tx:
            L = wrap(tx.split(), 22 if wide < 30 else 44); ev.append(f"Dialogue: 1,{tc(cs, 1)},{tc(ce, 1)},{st},,0,0,0,,{{\\an8\\pos({prj.W // 2},{y0})\\fad(350,350)}}" + r"\N".join(map(esc, L))); y0 += round((size * 1.34 if st == "Msg" else size * 1.14) * len(L) + 26 * u); cs += .7
    bot = round(S["bottom"] * prj.H / 1920) if prj.W < prj.H else round(70 * u)
    sty = lambda n, z, c, f="Be Vietnam Pro", bd=-1: f"Style: {n},{f},{z},{c},&H00FFFFFF,&H00101010,&H78000000,{bd},0,0,0,100,100,0,0,1,{3.2 * u:.1f},{2 * u:.1f},2,{round(90 * u)},{round(90 * u)},{bot},163"
    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {prj.W}", f"PlayResY: {prj.H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            sty("Sub", size, "&H00FFFFFF"), sty("Msg", round(size * 1.14), "&H00FFFFFF"), sty("Ask", round(size * .9), y.replace("&H", "&H00", 1).rstrip("&")), "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    prj.p("subtitles", "subtitles.ass").write_text("\n".join(head + ev) + "\n", encoding="utf-8-sig")
    prj.p("subtitles", "subtitles.srt").write_text("\n".join(f"{i}\n{tc(c['start'])} --> {tc(c['end'])}\n" + "\n".join(c["lines"]) + "\n" for i, c in enumerate(cues, 1)), encoding="utf-8")
    dump(prj.p("subtitles", "cues.json"), cues)
