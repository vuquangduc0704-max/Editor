"""Motion Storytelling: thoại đã có giọng + bản đạo diễn (input/motion.json) → bảng cảnh → vẽ từng khung hình bằng Skia, chạy song song trên CPU.

input/motion.json (Claude viết, xem references/motion-storytelling.md):
{"place": "living_room", "names": {"C01": "Em"}, "look": {"C02": {"top": "#…"}},
 "shots": {"D001": [{"kind": "chat", "p": {…}, "kin": [{…}], "sfx": [["pop", "@từ trưa"]], "tr": "slide"}, {"at": "@nhưng vẫn", "kind": "story", …}], "END": [{"kind": "card", …}]}}
Mốc "@cụm từ", "@cụm từ+0.3", "@end-0.5" đổi ra giây thật theo giọng đọc. Câu không có trong shots thì máy tự chọn cảnh cơ bản."""
import json, os, re, subprocess, unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from common import CFG, SKILL, dump, ff, load, sha

ENGINE = [SKILL / "scripts" / f for f in ("ve.py", "ngat_chu.py", "canh.py", "canh_dien.py", "dang.py", "canh_doi.py", "canh_song.py", "motion_story.py")]
TR = dict(cut=0, fade=.4, slow=.9, snap=.2, slide=.42, up=.42, iris=.5, zoom=.4)


def norm(s): return re.sub(r"[^\w ]", "", unicodedata.normalize("NFC", s).lower()).split()


def when(s, words, t0, end):
    """"@từ trưa+0.2" → giây tuyệt đối. words = [[đầu, cuối, chữ]] tính từ t0."""
    m = re.fullmatch(r"@(.+?)([+-]\d*\.?\d+)?", s); key, off = norm(m[1]), float(m[2] or 0)
    if key == ["end"]: return end + off
    W = [(" ".join(norm(w[2])), w[0]) for w in words]
    for i in range(len(W)):
        if [x[0] for x in W[i:i + len(key)]] == key: return t0 + W[i][1] + off
    raise ValueError(f"motion.json: không thấy cụm “{m[1]}” trong lời: {' '.join(w[2] for w in words)}")


def resolve(x, f):
    if isinstance(x, str) and x.startswith("@"): return round(f(x), 3)
    if isinstance(x, list): return [resolve(i, f) for i in x]
    if isinstance(x, dict): return {k: resolve(v, f) for k, v in x.items()}
    return x


def auto(e, i, chars, beat, dur, words):
    """Câu chưa được đạo diễn: cảnh nói cơ bản, câu dài thì cắt sang người nghe ở giữa câu."""
    sp = e["character_id"]; other = next((c for c in chars if c != sp), None); tone = {"climax": "dark", "conflict": "night", "escalation": "cold", "realization": "night", "resolution": "warm", "ending": "warm"}.get(beat, "night")
    if e["type"] == "action" or sp not in chars: return [dict(kind="two", p=dict(tone=tone, gap=.2 if tone == "warm" else 1))]
    L = [dict(kind="talk", p=dict(who=sp, mood=e["emotion"], tone=tone, size=1.75 if beat == "climax" else 1.45, tear=.8 if e["emotion"] == "sad" else 0, **({"over": other} if other and i % 3 == 0 else {})), tr="cut")]
    if other and dur > 4.5:
        w = min(words[2:-2] or words[-1:], key=lambda w: abs(w[0] - dur * .6)); L.append(dict(_t=w[0], kind="two" if i % 2 else "talk", p=dict(who=other, mood="silent", tone=tone, down=.8) if i % 2 == 0 else dict(tone=tone, gap=.2 if tone == "warm" else 1), tr="cut"))
    return L


def ending(sc):
    ask = " ".join(x for x in (sc["question"], sc["cta"]) if x); a = min(5.4, 1.0 + .16 * len(sc["message"].split())) if sc["message"] else 0; b = min(3.5, 1.4 + .15 * len(ask.split())) if ask else 0; return ask, a, b


def plan(prj):
    import storyboard
    sc = prj.script; vo = prj.voice; bib = {c["id"]: c for c in prj.bible["characters"]}; dr = load(prj.p("input", "motion.json"), {}) or {}; els, t_end, _ = storyboard.schedule(sc, vo, dr.get("pace")); ask, a, b = ending(sc); total = t_end + .35 + a + b + (.6 if a + b == 0 else 0); shots = []; D = dr.get("shots", {}); fps = prj.get("fps")
    for s in sc["scenes"]: s.pop("_span", None)
    bad = set(D) - {x["id"] for x in els} - {"END"}
    if bad: raise ValueError(f"motion.json có mã câu không tồn tại: {sorted(bad)}")
    cur = 0.0
    for i, x in enumerate(els):
        e = x["el"]; words = vo[e["id"]]["words"] if e["type"] != "action" else []; nxt = els[i + 1]["s"] - (dr.get("pace") or {}).get(els[i + 1]["id"], {}).get("lead", .12) if i + 1 < len(els) else t_end; L = D.get(e["id"]) or auto(e, i, list(bib), e["beat"], nxt - cur, words); st = []
        for j, h in enumerate(L): st.append(cur if j == 0 else x["s"] + h["_t"] if "_t" in h else when(h["at"], words, x["s"], x["e"]) - .08 if isinstance(h["at"], str) else x["s"] + h["at"])
        for j, h in enumerate(L):
            s = st[j]; f = lambda q, s=s: when(q, words, x["s"], x["e"]) - s
            shots.append(dict(scene=x["scene"], element=e["id"], start=s, kind=h["kind"], p=resolve(h.get("p", {}), f), kin=resolve(h.get("kin", []), f), fx=resolve(h.get("fx", []), f), sfx=resolve(h.get("sfx", []), f), tr=h.get("tr", "cut"), place=h.get("place") or dr.get("places", {}).get(x["scene"]), speaker=e["character_id"], emotion=e["emotion"], beat=e["beat"]))
        cur = nxt
    h = (D.get("END") or [{}])[0]; p = dict(dict(message=sc["message"], ask=ask, hi=[]), **h.get("p", {}))
    if ask: p["ask_at"] = round(a + .35, 3)
    shots.append(dict(scene=els[-1]["scene"], element=None, start=t_end, kind="card" if a + b else "two", p=p if a + b else dict(tone="warm", gap=0, hug=1), kin=h.get("kin", []), fx=h.get("fx", []), sfx=h.get("sfx", []), tr=h.get("tr", "fade"), speaker=None, emotion="calm", beat="ending"))
    for i, h in enumerate(shots):
        fa = round(h["start"] * fps); fb = round((shots[i + 1]["start"] if i + 1 < len(shots) else total) * fps)
        if fb - fa < 12: raise ValueError(f"Cảnh {h['kind']} của {h['element']} chỉ dài {fb - fa} khung: dời mốc at")
        who = [h["p"][k] for k in ("who",) if k in h["p"]] or list(bib)[:2]
        h.update(id=f"SH{i + 1:02d}", start=fa / fps, end=fb / fps, frames=fb - fa, framing=h["kind"].upper(), subjects=who, face_characters=[], location=h.get("place") or dr.get("place", "living_room"), camera_movement=h["p"].get("cam", "push"), transition=h["tr"],
                 visual_prompt=f"{h['kind']} {json.dumps(h['p'], ensure_ascii=False)}", dialogue_id=h["element"] if (h["element"] or "").startswith("D") else None, lip_sync="miệng vẽ theo âm lượng giọng thật", sound=dict(ambience=h.pop("place", None) or dr.get("place", "living_room"), sfx=h.pop("sfx")))
    order = ["id", "scene", "element", "start", "end", "kind"]
    b = dict(mode="motion", total=shots[-1]["end"], card_start=shots[-1]["start"], director_reviewed=bool(D), place=dr.get("place", "living_room"), weather=dr.get("weather"), names=dr.get("names", {}), score=dr.get("score", []), look=dr.get("look", {}), auto=[x["id"] for x in els if x["id"] not in D],
             dialogue=[dict(id=x["id"], type=x["el"]["type"], character=x["el"]["character_id"], start=round(x["s"], 3), end=round(x["e"], 3), beat=x["el"]["beat"], emotion=x["el"]["emotion"]) for x in els if x["el"]["type"] != "action"], shots=[{**{k: h[k] for k in order}, **h} for h in shots])
    dump(prj.p("storyboard", "storyboard.json"), b); storyboard.write_csv(prj, b)


# ---------- bối cảnh cho người vẽ
class Ctx:
    def __init__(s, prj):
        import ve
        b = prj.board; s.look = {}; s.name = {}; s.side = {}; n = {}; s.place = b["place"]; s.wet = int(b.get("weather") == "rain"); s.t0 = 0.0
        alt = [dict(), dict(hair="#3b2620", shine="#6b4738", top="#8fb8a0", top2="#6b957e"), dict(hair="#151a26", top="#c9788a", top2="#a65a6d")]
        for c in prj.bible["characters"]: k = n.get(c["gender"], 0); n[c["gender"]] = k + 1; s.look[c["id"]] = {**ve.LOOK[c["gender"]], **alt[k % 3], **b["look"].get(c["id"], {})}; s.name[c["id"]] = b["names"].get(c["id"], c["name"]); s.side[c["id"]] = -1 if c["screen_side"] == "left" else 1
        ids = sorted(s.look, key=lambda c: s.side[c]); s.pair = (ids[0], ids[1 if len(ids) > 1 else 0]); s.env = []
        for d in b["dialogue"]:
            if d["character"] not in s.look: continue
            v = prj.voice[d["id"]]; raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(prj.p(v["file"])), "-ac", "1", "-ar", "12000", "-f", "f32le", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(raw, np.float32); m = len(a) // 200
            e = np.sqrt((a[:m * 200].reshape(m, 200) ** 2).mean(1)); e = np.convolve(e, [.25, .5, .25], "same"); e = np.clip((e / (np.percentile(e, 92) + 1e-6) - .12) / .88, 0, 1) ** .8 * .85
            r = np.zeros(m)
            for q in v["words"]:
                k = "".join(c for c in unicodedata.normalize("NFD", q[2].lower()) if c.isalpha()); r[int(q[0] * 60):int(q[1] * 60)] = 1 if re.search("[ou]", k) and not re.search("[aei]", k) else .5 if re.search("[ou]", k) else 0
            s.env.append((d["character"], d["start"], e, np.convolve(r, np.ones(7) / 7, "same")))

    def mouth(s, who, t):
        """(độ mở 0–1, độ tròn môi) của người này tại giây t trong cảnh; người không nói → miệng khép."""
        g = s.t0 + t
        for c, a, e, r in s.env:
            i = int((g - a) * 60)
            if c == who and 0 <= i < len(e): return float(e[i]), float(r[i])
        return 0.0, 0.0


def draw(c, X, h, t):
    import canh, canh_dien, canh_doi, canh_song
    canh.WET[0] = X.wet; X.t0 = h["start"]; n = c.save(); canh_dien.fx_under(c, t, h["fx"]); canh.KINDS[h["kind"]](c, t, h["end"] - h["start"], h["p"], X); c.restoreToCount(n); canh_dien.fx_over(c, t, h["fx"])
    for k in h["kin"]: canh.kinetic(c, t, k)


def frame(c, X, S, i, t):
    """Một khung của cảnh i; đầu cảnh thì trộn với cảnh trước theo kiểu chuyển."""
    import skia, ve
    h = S[i]; d = TR[h["tr"]] if i else 0
    if t >= d: draw(c, X, h, t); return
    p = S[i - 1]; u = ve.io(t / d); tp = p["end"] - p["start"] + t; k = h["tr"]; W, H = ve.W, ve.H
    if k in ("slide", "up", "snap"):
        bl = 26 * np.sin(np.pi * u); dx, dy = (W, 0) if k != "up" else (0, H); c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(bl if dx else .01, bl if dy else .01, skia.TileMode.kClamp)))
        for q, tt, o in ((p, tp, -u), (h, t, 1 - u)): c.save(); c.translate(dx * o, dy * o); c.clipRect(skia.Rect.MakeWH(W, H)); draw(c, X, q, tt); c.restore()
        c.restore(); return
    draw(c, X, p, tp); c.save()
    if k == "iris": z = skia.Path(); z.addCircle(W / 2, H * .42, 1250 * u); c.clipPath(z, skia.ClipOp.kIntersect, True); draw(c, X, h, t)
    else:
        c.saveLayerAlpha(None, int(255 * u))
        if k == "zoom": z = ve.lerp(1.35, 1, u); c.translate(W / 2, H * .42); c.scale(z, z); c.translate(-W / 2, -H * .42)
        draw(c, X, h, t); c.restore()
    c.restore()


def _surface(prj):
    import skia, ve
    a = np.zeros((prj.H, prj.W, 4), np.uint8); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(prj.W, prj.H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); c.scale(prj.W / ve.W, prj.H / ve.H); return a, s, c


def _clip(pid, i, i0, i1, f):
    from common import Project
    prj = Project(pid); S = prj.board["shots"]; X = Ctx(prj); fps = prj.get("fps"); a, s, c = _surface(prj)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{prj.W}x{prj.H}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-threads", "2", f], stdin=subprocess.PIPE)
    for n in range(i0, i1): c.clear(0xFF000000); frame(c, X, S, i, n / fps); s.flushAndSubmit(); p.stdin.write(a.tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError(f"ffmpeg lỗi khi ghi {f}")
    return f


def _poster(pid, i):
    import cv2
    from common import Project
    prj = Project(pid); S = prj.board["shots"]; X = Ctx(prj); h = S[i]; D = h["end"] - h["start"]; a, s, c = _surface(prj); R = []
    for u in (.15, .6, .95): c.clear(0xFF000000); frame(c, X, S, i, max(D * u, TR[h["tr"]] + .01)); s.flushAndSubmit(); R.append(a[:, :, :3].copy())
    cv2.imwrite(str(prj.p("assets", "images", f"{h['id']}.png")), R[1]); return i, [cv2.resize(r, (270, 480), interpolation=cv2.INTER_AREA) for r in R]


def workers(): return max(2, min(14, (os.cpu_count() or 4) // 2))


def posters(prj):
    """3 khung mỗi cảnh → storyboard/sheet.jpg để duyệt trước khi dựng cả phim (vài giây)."""
    import cv2
    if abs(prj.W / prj.H - 9 / 16) > .01: raise RuntimeError("Motion Storytelling hiện chỉ dựng khung dọc 9:16")
    S = prj.board["shots"]
    with ProcessPoolExecutor(workers()) as ex: R = dict(ex.map(_poster, [prj.id] * len(S), range(len(S))))
    rows = []
    for i, h in enumerate(S): r = np.hstack(R[i]); cv2.putText(r, f"{h['id']} {h['element']} {h['kind']} {h['start']:.1f}-{h['end']:.1f}", (8, 24), 0, .62, (0, 255, 255), 2); rows.append(np.hstack([r, np.full((480, 8, 3), 255, np.uint8)]))
    while len(rows) % 3: rows.append(np.zeros_like(rows[0]))
    cv2.imwrite(str(prj.p("storyboard", "sheet.jpg")), np.vstack([np.hstack(rows[i:i + 3]) for i in range(0, len(rows), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    for h in S: prj.manifest(prj.p("assets", "images", f"{h['id']}.png"), type="image", source_url="máy này (canh.py)", author="vẽ bằng lập trình", license="tự tạo", restrictions="", ai=False)
    dump(prj.p("assets", "images", "images.json"), dict(level="C", mode="motion", sha={h["id"]: sha(prj.p("assets", "images", f"{h['id']}.png")) for h in S}))


def render(prj):
    """Chỉ vẽ lại cảnh đã đổi (hoặc cảnh liền trước đổi, vì có chuyển cảnh). Cảnh dài chia khúc để các nhân CPU cùng làm."""
    b = prj.board; S = b["shots"]; V = prj.p("assets", "video"); files = {}; jobs = []; todo = {}; fps = prj.get("fps"); base = [*ENGINE, *([b["weather"]] if b.get("weather") else []), b["names"], b["look"], b["place"], b["dialogue"], prj.voice, prj.W, prj.H, fps]
    for i, h in enumerate(S):
        f = V / f"{h['id']}.mp4"; files[h["id"]] = prj.rel(f); pv = {k: S[i - 1][k] for k in ("start", "end", "kind", "p", "kin", "fx")} if i and TR[h["tr"]] else None; k = sha({k: h[k] for k in ("start", "end", "kind", "p", "kin", "fx", "tr")}, pv, *base)
        if f.exists() and (load(f.with_suffix(".json"), {}) or {}).get("key") == k: continue
        cut = list(range(0, h["frames"], 60)) + [h["frames"]]; cut = cut[:-2] + cut[-1:] if len(cut) > 2 and cut[-1] - cut[-2] < 20 else cut; todo[i] = (f, k, [str(V / f"_{h['id']}_{n:02d}.mp4") for n in range(len(cut) - 1)])
        jobs += [(prj.id, i, x, y, g) for x, y, g in zip(cut, cut[1:], todo[i][2])]
    if jobs:
        with ProcessPoolExecutor(workers()) as ex:
            for n, _ in enumerate(ex.map(_clip, *zip(*jobs)), 1):
                if n % 10 == 0 or n == len(jobs): prj.log(f"  vẽ {n}/{len(jobs)} khúc")
    for i, (f, k, parts) in todo.items():
        lst = V / "_ghep.txt"; lst.write_text("".join(f"file '{Path(q).name}'\n" for q in parts), encoding="utf-8"); ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f); dump(f.with_suffix(".json"), dict(key=k, ai=False, mode="motion")); lst.unlink(); [Path(q).unlink() for q in parts]
    for h in S: prj.manifest(prj.p(files[h["id"]]), type="video", source_url="máy này (canh.py)", author="vẽ bằng lập trình", license="tự tạo", restrictions="", ai=False)
    dump(prj.p("assets", "levels.json"), dict(level="C", mode="motion", per_shot={h["id"]: "C" for h in S}, count=dict(A=0, B=0, C=len(S)), files=files, rejected=[])); prj.log(f"  Motion Storytelling: {len(S)} cảnh, vẽ mới {len(todo)}")
