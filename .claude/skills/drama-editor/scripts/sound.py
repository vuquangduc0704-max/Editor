"""Âm thanh 7 lớp: A1 nam · A2 nữ · A3 thuyết minh · A4 nền phòng · A5 không gian · A6 hiệu ứng · A7 nhạc. Nhạc Mixkit (giấy phép ghi trong trang), còn lại tự tổng hợp."""
import html, json, re, urllib.request
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter, sosfilt
from common import CFG, dump, home, load
import tron_nhac as tn

SR = 48000
STYLE = dict(emotional_piano=["instrument/piano", "mood/sad", "mood/melancholic", "mood/reflective", "mood/tender"], cinematic_ambient=["ambient", "cinematic", "mood/atmospheric", "mood/calm"], soft_suspense=["mood/suspenseful", "mood/mysterious"],
             psychological_tension=["mood/tension", "mood/anxious"], emotional_resolution=["mood/hopeful", "mood/tender"])
DROP = r"horror|fright|happy|fun|joy|wedding|ambition|upbeat|holiday|action|jazz|corporate|trap|hip|edm|house|funk|rock|children|christmas|comedy|pop|techno|dubstep|reggae|latin|disco|country|metal|r ?& ?b"


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r: return r.read()


def pick_music(prj, need, style=None):
    """Một bài chưa dùng ở phim khác (kho chung nhac_da_dung.json), đủ dài, đúng thể loại."""
    style = style or prj.get("bgm_style"); d = prj.p("assets", "music"); sel = d / ("selected.json" if style == prj.get("bgm_style") else f"selected_{style}.json"); m = load(sel)
    if m and (d / m["file"]).exists() and m["style"] == style: return d / m["file"]
    used_f = home() / "nhac_da_dung.json"; used = load(used_f, {}); cand = []
    for pg in STYLE[style]:
        try: t = get(f"https://mixkit.co/free-stock-music/{pg}/").decode("utf-8", "replace")
        except Exception as e: prj.log("  Mixkit không mở được", pg, type(e).__name__); continue
        for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            try: g = json.loads(html.unescape(b)).get("@graph", [])
            except ValueError: continue
            for it in (x for n in g if n.get("@type") == "ItemList" for x in n.get("itemListElement", [])):
                it = it.get("item", it); mm = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", it.get("duration", "")); L = int(mm[1] or 0) * 60 + int(mm[2] or 0) if mm else 0
                if "Free License" in it.get("copyrightNotice", "") and L >= min(need, 60) and not re.search(DROP, (it.get("genre", "") + " " + it["name"]).lower()) and used.get(it["url"], prj.id) == prj.id: cand.append({**it, "sec": L, "page": pg})
    if not cand: return None
    hit = {}; [hit.setdefault(c["url"], set()).add(c["page"]) for c in cand]; first = STYLE[style][0]; taken = {load(q)["file"] for q in d.glob("selected*.json")}; cand = [c for c in cand if "mixkit_" + c["url"].rsplit("/", 1)[1] not in taken] or cand
    it = max(cand, key=lambda c: (len(hit[c["url"]]) + .5 * (first in hit[c["url"]])))                      # bài hợp nhiều tâm trạng nhất, ưu tiên đúng nhạc cụ
    f = d / ("mixkit_" + it["url"].rsplit("/", 1)[1]); f.write_bytes(get(it["url"])); used[it["url"]] = prj.id; dump(used_f, used)
    dump(sel, dict(file=f.name, style=style, title=it["name"]))
    prj.manifest(f, type="music", source_url=it["url"], author=it.get("byArtist"), title=it["name"], license=it["copyrightNotice"], license_url=it.get("license"),
                 restrictions="Dùng trong video được; không bán lại file nhạc. Vẫn có thể bị Content ID nhận nhầm.", ai=False)
    prj.log("  nhạc:", it["name"], "-", it.get("byArtist")); return f


def noise(n, lo, hi, seed): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), np.random.default_rng(seed).normal(0, 1, n))


def ambience(key, n):
    """Nền phòng + không gian theo địa điểm, tổng hợp từ nhiễu lọc (không lấy file ngoài)."""
    t = np.arange(n) / SR; room = noise(n, 40, 260, 1) * .010; a = np.zeros(n)
    if key in ("cafe", "restaurant"):
        for s in range(5): a += noise(n, 250 + 90 * s, 900 + 260 * s, 10 + s) * np.clip(.5 + .5 * np.sin(2 * np.pi * (.7 + .33 * s) * t + s) * np.sin(2 * np.pi * (2.9 + s * .4) * t), 0, 1) * .010
    elif key in ("street", "balcony", "car"):
        a = noise(n, 50, 500, 20) * (.6 + .4 * np.sin(2 * np.pi * .11 * t)) * (.05 if key == "street" else .02)
    elif key == "office": a = noise(n, 90, 400, 30) * .012
    else:
        tick = np.zeros(n); tick[(np.arange(0.4, n / SR, 1.0) * SR).astype(int)] = 1; a = lfilter(np.exp(-np.arange(900) / 120) * np.sin(2 * np.pi * 2600 * np.arange(900) / SR), [1], tick) * .006
    return room, a


def sfx(kind, dur=None):
    if kind == "rain":
        n = int((dur or 4) * SR); x = np.arange(n) / SR; a = noise(n, 900, 7500, 21) * .030 + noise(n, 120, 700, 22) * .028; r = np.random.default_rng(5); k = r.integers(0, max(1, n - 400), int(len(x) / SR * 26)); d = np.zeros(n); d[k] = r.uniform(.3, 1, len(k)); a += lfilter(np.exp(-np.arange(300) / 45) * np.sin(np.arange(300) * .42), [1], d) * .018; return a * np.clip(np.minimum(x / 1.0, (x[-1] - x) / 1.4), 0, 1)
    if kind == "heart":                                                   # tim đập, dồn dần
        n = int((dur or 3) * SR); a = np.zeros(n + SR); q = 0.0
        while q < n / SR:
            for o, g in ((0, 1), (.22, .65)): i = int((q + o) * SR); y = np.arange(int(.22 * SR)) / SR; w = np.sin(2 * np.pi * (62 * y - 70 * y ** 2)) * np.exp(-y * 18) * .34 * g; a[i:i + len(w)] += w[:max(0, len(a) - i)]
            q += .92
        return a[:n]
    if kind == "riser": n = int((dur or 1.6) * SR); x = np.arange(n) / n; return (noise(n, 400, 5000, 31) * .07 + np.sin(2 * np.pi * np.cumsum(90 + 260 * x ** 2) / SR) * .05) * x ** 2.2
    if kind == "drone": n = int((dur or 5) * SR); x = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * x + np.sin(x * (.7 + i * .2)) * 1.5) for i, f in enumerate((55, 82.4, 110.3, 130.8))) * .020 * np.clip(np.minimum(x / (.6 * x[-1]), (x[-1] - x) / .25), 0, 1)
    if kind == "boom": y = np.arange(int(1.4 * SR)) / SR; return np.sin(2 * np.pi * (70 * y - 18 * y ** 2)) * np.exp(-y * 3.4) * .55 + noise(len(y), 50, 500, 32) * np.exp(-y * 7) * .3
    if kind == "crack": y = np.arange(int(.9 * SR)) / SR; a = noise(len(y), 700, 6500, 33); r = np.random.default_rng(6); e0 = sum(np.where(y > q, np.exp(-(y - q) * 70), 0) for q in (0, .05, .09, .17, .30, .36, .52)); return a * e0 * .20 + noise(len(y), 50, 300, 34) * np.exp(-y * 4) * .35
    if kind == "drop": y = np.arange(int(.5 * SR)) / SR; return np.sin(2 * np.pi * (700 * y + 1500 * y ** 2)) * np.exp(-y * 17) * .22 + np.sin(2 * np.pi * 1900 * y) * np.exp(-y * 26) * .05
    if kind == "breath": n = int(1.1 * SR); x = np.arange(n) / n; return noise(n, 500, 2600, 35) * np.sin(np.pi * x) ** 2 * .035
    if kind == "steps": a = np.zeros(int(1.1 * SR)); [a.__setitem__(slice(int(i * .16 * SR), int(i * .16 * SR) + 3600), noise(3600, 150, 2600, 50 + i) * np.exp(-np.arange(3600) / 500) * .20) for i in range(6)]; return a
    if kind == "shimmer": y = np.arange(int(2.2 * SR)) / SR; return sum(np.where(y > i * .09, np.sin(2 * np.pi * f * (y - i * .09)) * np.exp(-(y - i * .09) * 3.2), 0) for i, f in enumerate((1046, 1318, 1568, 2093, 2637))) * .022
    e = lambda d, k: np.exp(-np.arange(int(d * SR)) / SR * k); t = lambda d: np.arange(int(d * SR)) / SR
    if kind == "phone": a = np.sin(2 * np.pi * 165 * t(.28)) * np.sign(np.sin(2 * np.pi * 27 * t(.28))) * .10; return np.concatenate([a, np.zeros(int(.12 * SR)), a])
    if kind == "door": return noise(int(.5 * SR), 60, 700, 5) * e(.5, 14) * .22
    if kind == "cup": return (np.sin(2 * np.pi * 2350 * t(.35)) + .6 * np.sin(2 * np.pi * 3710 * t(.35))) * e(.35, 22) * .07
    if kind == "pop": x = t(.16); return np.sin(2 * np.pi * (420 * x + 1900 * x ** 2)) * e(.16, 26) * .16
    if kind == "ting": x = t(.7); return (np.sin(2 * np.pi * 1318 * x) + .5 * np.sin(2 * np.pi * 1976 * x)) * e(.7, 8) * .06
    if kind == "whoosh": x = t(.5); return noise(len(x), 300, 3200, 7) * np.sin(np.pi * x / .5) ** 2 * .10
    if kind == "thud": x = t(.4); return np.sin(2 * np.pi * (95 * x - 60 * x ** 2)) * e(.4, 13) * .5 + noise(len(x), 80, 900, 8) * e(.4, 45) * .25
    if kind == "paper": x = t(.28); return noise(len(x), 1500, 7000, 9) * e(.28, 15) * .10
    if kind == "tick": x = t(.05); return np.sin(2 * np.pi * 2400 * x) * e(.05, 110) * .14
    if kind == "clock": a = np.zeros(int(1.6 * SR)); [a.__setitem__(slice(int(i * .1 * SR), int(i * .1 * SR) + int(.05 * SR)), sfx("tick")[:int(.05 * SR)] * (1 if i % 2 else .7)) for i in range(15)]; return a
    if kind == "key":
        a = np.zeros(int(1.05 * SR))
        for i in range(8): q = int((i * .12 + .03 * (i * 7 % 3)) * SR); a[q:q + 1200] += noise(1200, 900, 5000, i) * np.exp(-np.arange(1200) / 160) * .13
        return a
    if kind == "crowd": x = t(2.6); return sum(noise(len(x), 260 + 90 * k, 1000 + 250 * k, 40 + k) * np.clip(np.sin(2 * np.pi * (1.7 + .6 * k) * x + k), 0, 1) for k in range(5)) * np.sin(np.pi * x / 2.6) ** .6 * .035 + np.pad(sfx("cup"), (int(.5 * SR), len(x) - int(.5 * SR) - len(sfx("cup")))) * .9
    return np.zeros(1)


def scored(prj, b, voice, V, n):
    """Nhạc viết theo đường cảm xúc: score = [{style, from, to, under, rest, swell, fin, fout}]. from/to = mã câu, "D006.end", "END" hoặc kèm "+giây"; under/rest = thấp hơn giọng mấy LU;
    swell = mốc nhạc phải dâng: tự chọn đoạn trong bài có chỗ dâng rơi đúng mốc đó."""
    T = {d["id"]: (d["start"], d["end"]) for d in b["dialogue"]}
    for h in b["shots"]:
        if h["element"] and h["element"] not in T: T[h["element"]] = (h["start"], max(x["end"] for x in b["shots"] if x["element"] == h["element"]))
    T["END"] = (b["card_start"], b["total"]); T["START"] = (0, 0); mus = np.zeros((n, 2)); names = []

    def tm(s): m = re.fullmatch(r"(\w+)(\.end)?([+-][\d.]+)?", s); return T[m[1]][1 if m[2] else 0] + float(m[3] or 0)
    mask, _ = tn.speech_regions(voice, 1.2, .15)
    for s in b["score"]:
        a, z = tm(s["from"]), min(b["total"], tm(s["to"])); L = int((z - a) * SR); i = int(a * SR); f = pick_music(prj, z - a, s["style"])
        if not f: continue
        m = tn.load(f); e = np.sqrt(np.convolve((m.mean(1) ** 2)[::480], np.ones(200) / 200, "same")); e /= e.max(); st = next((k for k, q in enumerate(e) if q > .12), 0) * 480      # bỏ đoạn dạo đầu quá nhỏ
        if "swell" in s and len(m) > L + SR:
            w = int((tm(s["swell"]) - a) * 100); c = range(0, (len(m) - L) // 480, 50); st = max(c, key=lambda k: e[k + w:k + w + 600].mean() - .9 * e[k:k + max(w, 50)].mean() + .4 * (e[k:k + 100].mean() < .5) - 2 * (e[k + L // 480 - 700:k + L // 480 - 200].mean() < .6 * e[k:k + L // 480].mean())) * 480      # không chọn đoạn rơi vào đuôi bài đang tắt dần
        m = tn.bed(m[st:], L, 0.0); m = lfilter(*tn.peaking(3000, -3, .9), m, axis=0); M = tn.integrated(m); mk = np.asarray(mask)[i // 480: i // 480 + L // 480 + 1]; g = tn.to_samples(tn.gain_curve(mk, V - s.get("under", 17) - M, V - s.get("rest", 9) - M, .15, .8), L); x = np.arange(L) / SR
        seg = m * (g * np.clip(x / s.get("fin", .8), 0, 1) * np.clip((x[-1] - x) / s.get("fout", 1.2), 0, 1))[:, None]; mus[i:i + L] += seg[: n - i]; names.append(f.name)
    return mus, names


def build(prj):
    b = prj.board; vo = prj.voice; n = int(b["total"] * SR); G = {c["id"]: c["gender"] for c in prj.bible["characters"]}; bus = {k: np.zeros(n) for k in ("A1_nam", "A2_nu", "A3_dan", "A4_phong", "A5_khong_gian", "A6_hieu_ung")}
    for d in b["dialogue"]:
        w = tn.load(prj.p(vo[d["id"]]["file"])).mean(1); i = int(d["start"] * SR); k = "A3_dan" if d["character"] == "NARRATOR" else "A1_nam" if G[d["character"]] == "male" else "A2_nu"; w = w[: n - i]; bus[k][i:i + len(w)] += w
    sc = {}
    for h in b["shots"]: sc.setdefault(h["scene"], [h["start"], h["end"], h["location"]])[1] = h["end"]
    for s, e, loc in sc.values():
        s = max(0, s - .4); i, m = int(s * SR), min(n, int(e * SR)) - int(s * SR); r, a = ambience(loc, m); f = np.clip(np.minimum(np.arange(m), np.arange(m)[::-1]) / (.4 * SR), 0, 1)      # tiếng cảnh sau vào sớm 0,4 s
        bus["A4_phong"][i:i + m] += r * f; bus["A5_khong_gian"][i:i + m] += a * f
    for h in b["shots"]:
        for q in h["sound"]["sfx"]: k, at, dur = (q, .25, None) if isinstance(q, str) else (*q, None)[:3]; w = sfx(k, dur); i = int(max(0, h["start"] + at) * SR); w = w[: n - i]; bus["A6_hieu_ung"][i:i + len(w)] += w
    st = lambda x: np.repeat(x[:, None], 2, 1); voice = st(bus["A1_nam"] + bus["A2_nu"] + bus["A3_dan"]); V = tn.integrated(voice); amb = st(bus["A4_phong"] + bus["A5_khong_gian"] + bus["A6_hieu_ung"]); mus = np.zeros((n, 2)); f = None if b.get("score") else pick_music(prj, b["total"])
    if b.get("score"): mus, f = scored(prj, b, voice, V, n)
    elif f:
        m = tn.load(f); m = tn.bed(m, n, 0.0); m = lfilter(*tn.peaking(3000, -3, .9), m, axis=0); M = tn.integrated(m); mask, _ = tn.speech_regions(voice, 1.2, .15)
        c = tn.gain_curve(mask, V - prj.get("bgm_under_voice_lu") - M, V - prj.get("bgm_rest_lu") - M, .1, .8); t = (np.arange(len(c)) + .5) / 100
        for d in b["dialogue"]:                                            # cao trào: ngắt nhạc trước câu đắt nhất, trả lại chậm
            if d["beat"] == "climax": c = c - 40 * np.clip((t - d["start"] + .9) / .7, 0, 1) * np.clip((d["end"] + 1.9 - t) / 1.3, 0, 1)
        g = tn.to_samples(c, n); tt = np.arange(n) / SR; mus = m * (g * np.clip(tt / .8, 0, 1) * np.clip((n / SR - tt) / 1.8, 0, 1))[:, None]
    if prj.mode == "motion":                                                  # lời luôn trên hết: nền phòng thật khẽ, hiệu ứng tự lùi 9 dB khi có người nói
        mk = np.asarray(tn.speech_regions(voice, .35, .05)[0]); bus["A6_hieu_ung"] = tn.tp_limit(st(bus["A6_hieu_ung"]), V + 9)[0][:, 0]      # tiếng rầm không được ép cả bản trộn
        bus["A4_phong"] = (bus["A4_phong"] + bus["A5_khong_gian"]) * .4; bus["A5_khong_gian"] = np.zeros(n); bus["A6_hieu_ung"] = bus["A6_hieu_ung"] * tn.to_samples(tn.gain_curve(mk, -9.0, 0.0, .03, .25), n)[:n]; amb = st(bus["A4_phong"] + bus["A6_hieu_ung"])
    tot = voice + amb + mus; g = 0.0; y = tot
    for _ in range(4): g += CFG["lufs"] - tn.integrated(y); y, lim = tn.tp_limit(tot * 10 ** (g / 20), CFG["true_peak"] - .1)
    k = 10 ** (g / 20); tn.save(prj.p("timeline", "mix.wav"), y)
    if prj.mode == "motion": q = np.abs(tot).max(1); j = np.abs(tot).argmax(1); a = np.arange(n); k = np.where(q > 1e-6, y[a, j] / np.where(q > 1e-6, tot[a, j], 1), k)      # đường gain gồm cả bộ chặn đỉnh → các lớp cộng lại đúng bằng mix
    for name, x in bus.items(): tn.save(prj.p("timeline", f"{name}.wav"), st(x * k))
    tn.save(prj.p("timeline", "A7_nhac.wav"), mus * np.reshape(k, (-1, 1))); prj.manifest(prj.p("timeline", "mix.wav"), type="sfx+mix", source_url="sound.py", author="tự tổng hợp", license="tự tạo (nền phòng, không gian, hiệu ứng)", restrictions="", ai=False)
    return dict(gain_db=round(g, 2), limiter_db=round(lim, 2), music=f if isinstance(f, list) else f.name if f else None)
