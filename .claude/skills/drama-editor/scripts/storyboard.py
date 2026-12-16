"""Thoại đã có thời lượng thật → lịch từng câu → cảnh quay (shot). Luật: trục 180°, hướng nhìn cố định, nhịp cắt theo lời chứ không theo chu kỳ,
không có lip-sync thì người ĐANG NÓI không lộ miệng chính diện (qua vai / sau lưng / nghiêng / mắt / người nghe / vật thể)."""
import csv, re
from characters import tag
from common import dump, sha

PLACE = {"living_room": "modest modern Vietnamese apartment living room, fabric sofa, wooden coffee table, potted plants",
         "bedroom": "small cozy Vietnamese apartment bedroom, plain bed linen, bedside lamp", "kitchen": "compact Vietnamese home kitchen with a small dining table",
         "cafe": "quiet Saigon coffee shop, wooden tables, plants, large window", "restaurant": "small Vietnamese restaurant, simple wooden tables",
         "office": "Vietnamese office, desks and computer screens", "car": "inside a parked car, city outside the windows",
         "balcony": "apartment balcony overlooking a Vietnamese city", "street": "Saigon street, small shops, motorbikes in soft background"}
LIGHT = {"day": "soft natural window light", "night": "night scene, dim room lit by one warm lamp, deep shadows"}
EXT_LIGHT = {"day": "overcast soft daylight", "night": "night scene, street lights bokeh"}
FACE = dict(normal="neutral attentive expression", happy="gentle smile", confused="puzzled uncertain expression", frustrated="tense frustrated expression",
            angry="angry stern expression", disappointed="disappointed hurt expression", sad="sad teary eyes", regretful="regretful lowered gaze", calm="calm soft expression")
REACT = dict(angry="startled hurt expression", frustrated="guilty uneasy expression", disappointed="guilty silent expression", sad="worried regretful expression",
             regretful="softening teary expression", happy="gentle smile", confused="silent doubtful expression", normal="attentive listening expression", calm="listening quietly, softened expression")
ACT = [("phone", r"điện thoại|tin nhắn|nhắn tin|màn hình", "looking down at a smartphone", "close-up of hands holding a smartphone, blurred dark screen"),
       ("door", r"cửa|bước vào|về nhà|bỏ đi|ra khỏi", "standing near the door", "close-up of a hand on a door handle"),
       ("cup", r"ly|cốc|tách|uống|cà phê|trà", "holding a cup", "close-up of hands around a coffee cup on a wooden table"),
       ("meal", r"ăn|mâm|cơm|bát", "sitting at the dinner table", "close-up of an untouched Vietnamese dinner on a table"),
       ("hand", r"nắm tay|ôm|chạm|tay", "reaching out a hand", "close-up of two hands gently touching on a sofa"),
       ("laptop", r"máy tính|laptop|làm việc", "working on a laptop", "close-up of hands on a laptop keyboard"),
       ("window", r"cửa sổ|nhìn ra|ban công", "standing by the window looking outside", "rain drops on a window at night")]
FRAMING = {"WIDE": "wide shot", "TWO": "medium two shot", "OTS": "over-the-shoulder shot", "MCU": "medium close-up", "CU": "close-up", "ECU": "extreme close-up of the eyes",
           "INSERT": "insert shot", "HIDE": "close-up, hand over mouth", "BACK": "medium shot from behind", "PROFILE": "medium close-up side profile", "POV": "point of view shot"}
STYLE = "candid film still from a realistic drama movie, 35mm, shallow depth of field"


def act(text):
    for k, rx, body, ins in ACT:
        if re.search(rf"\b({rx})\b", text.lower()): return k, body, ins
    return None, None, None


def schedule(script, voice, pace=None):
    """Đặt từng phần tử lên trục thời gian. Nghỉ theo cảm xúc + hồi truyện, không ép giọng."""
    pace = pace or {}; t = 0.25; out = []; prev = None                # pace (đạo diễn): {id: {before, after, dur}} thay hẳn quãng nghỉ tự động
    for si, s in enumerate(script["scenes"]):
        own = "before" in pace.get(s["elements"][0]["id"], {})                # đạo diễn đã định quãng nghỉ đầu cảnh → không chèn thêm
        if si and not own: t += 0.45
        has_open = own or s["elements"][0]["type"] == "action"
        pad = 0 if (si == 0 or has_open) else 1.3                       # cảnh mới: hình bối cảnh vào trước lời
        s0 = t - 0.25 if si == 0 else t; t += pad
        for e in s["elements"]:
            if e["type"] == "action":
                q = pace.get(e["id"], {}); t += q.get("before", 0); d = q.get("dur") or min(3.4, max(1.8, 1.3 + .07 * len(e["text"].split())))
                if not out and not q.get("dur"): d = min(d, 2.2)                             # hook: vào chuyện nhanh
                out.append(dict(id=e["id"], scene=s["id"], s=t, e=t + d, el=e)); t += d; prev = None; continue
            v = voice[e["id"]]; gap = 0 if prev is None else .18 if prev["character_id"] == e["character_id"] else .28
            if e["beat"] == "climax" and prev: gap += .55               # khoảng lặng trước câu đắt nhất
            if e["beat"] == "realization": gap += .25
            q = pace.get(e["id"], {}); t += q.get("before", gap); out.append(dict(id=e["id"], scene=s["id"], s=t, e=t + v["duration"], el=e)); t += v["duration"] + q.get("after", v["rest"] + (.7 if e["beat"] == "climax" else 0))
            prev = e
        s["_span"] = (s0, t)
    end = " ".join(x for x in (script["message"], script["question"], script["cta"]) if x)
    tail = min(6.0, 1.6 + .28 * len(end.split())) if end else 1.2
    return out, t, t + tail


def build(prj):
    sc = prj.script; vo = prj.voice; bib = {c["id"]: c for c in prj.bible["characters"]}; els, t_end, total = schedule(sc, vo)
    shots = []; spans = {s["id"]: s.pop("_span") for s in sc["scenes"]}

    def add(scene, s, e, kind, subj, speaker, emo, el, body="", ins="", beat=None, note=""):
        if e - s < .5 and shots: shots[-1]["end"] = e; return
        shots.append(dict(scene=scene["id"], start=s, end=e, framing=kind, subjects=subj, speaker=speaker, emotion=emo, element=el["id"] if el else None,
                          beat=beat or (el["beat"] if el else "establish"), _body=body, _ins=ins, _scene=scene, note=note))

    for si, scene in enumerate(sc["scenes"]):
        mine = [x for x in els if x["scene"] == scene["id"]]; here = []
        for x in mine:
            c = x["el"]["character_id"]
            if c in bib and c not in here: here.append(c)
        for x in mine:                                                  # nhân vật được nhắc tên trong hành động cũng có mặt
            for c in bib.values():
                if c["name"].lower() in x["el"]["text"].lower() and x["el"]["type"] == "action" and c["id"] not in here: here.append(c["id"])
        here = here or list(bib)[:2]; cur = spans[scene["id"]][0]; stop = spans[scene["id"]][1]; used = []
        for i, x in enumerate(mine):
            e = x["el"]; nxt = mine[i + 1]["s"] if i + 1 < len(mine) else stop
            if i == 0 and x["s"] - cur > .9 and e["type"] != "action":
                add(scene, cur, x["s"] + .25, "WIDE", here[:2], None, "normal", None, note="J-cut: lời vào trước khi đổi hình"); cur = x["s"] + .25
            k, body, ins = act(e["text"]) if e["type"] == "action" else (None, None, None)
            if e["type"] == "action":
                who = [c["id"] for c in bib.values() if c["name"].lower() in e["text"].lower()] or here[:2]
                add(scene, cur, nxt, "MCU" if len(who) == 1 else "TWO", who[:2], None, "normal", e, body or "", ins or ""); cur = nxt; continue
            sp = e["character_id"]; other = next((c for c in here if c != sp), None); L = nxt - cur; beat = e["beat"]
            words = vo[e["id"]]["words"]; n = max(1, -int(-L // 4.6))
            cuts = [cur]
            for j in range(1, n):                                       # câu dài: cắt ở đầu cụm từ, ưu tiên sau dấu câu
                want = cur + L * j / n; off = x["s"]
                c = min(((abs(off + w[0] - want) - (.9 if p[2][-1] in ",.?!;:…" else 0), off + w[0]) for p, w in zip(words, words[1:])), default=(0, want))[1]
                if c - cuts[-1] > 1.1 and nxt - c > 1.1: cuts.append(c)
            # phản ứng người nghe sau câu nặng (L-cut: lời còn chạy, hình đã sang người nghe)
            if other and e["emotion"] in ("sad", "angry", "disappointed", "regretful") and len(cuts) == 1 and L > 3.0: cuts.append(x["e"] - min(.9, (x["e"] - x["s"]) * .35))
            cuts.append(nxt)
            for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
                if sp == "NARRATOR": opts = [("MCU", here[:1]), ("INSERT", []), ("WIDE", here[:2]), ("BACK", here[-1:])]
                elif not other: opts = [("PROFILE", [sp]), ("BACK", [sp]), ("INSERT", []), ("ECU", [sp])]
                elif j > 0: opts = [("CU", [other]), ("OTS", [sp, other])]
                elif beat == "climax": opts = [("ECU" if prj.W > prj.H else "HIDE", [sp]), ("PROFILE", [sp])]      # khung dọc: cận mắt thành toàn trán → che miệng bằng tay
                elif beat in ("hook", "conflict", "establish"): opts = [("OTS", [sp, other]), ("PROFILE", [sp]), ("MCU", [other]), ("TWO", here[:2])]
                elif beat == "escalation": opts = [("PROFILE", [sp]), ("CU", [other]), ("OTS", [sp, other])]
                elif beat == "realization": opts = [("CU", [other]), ("INSERT", []), ("BACK", [sp])]
                else: opts = [("TWO", here[:2]), ("OTS", [sp, other]), ("INSERT", [])]
                o = min(opts, key=lambda o: (used[-3:].count(o) * 2 + used.count(o), opts.index(o))); used.append(o)
                add(scene, a, b, o[0], o[1], sp, e["emotion"], e, note="L-cut: người nghe phản ứng" if j else "")
            cur = nxt
    s = sc["scenes"][-1]; last = els[-1]["el"] if els else None
    who = list(dict.fromkeys(c for x in shots[-4:] for c in x["subjects"]))[:2]
    add(s, t_end, total, "WIDE" if shots and shots[-1]["framing"] == "TWO" else "TWO", who, None, "calm", None, beat="ending", note="Khung kết: thông điệp / câu hỏi / CTA")

    fps = prj.get("fps"); seed0 = int(sha(prj.id), 16) % 10 ** 6
    for i, h in enumerate(shots):
        h["id"] = f"SH{i + 1:02d}"; a, b = round(h["start"] * fps), round((shots[i + 1]["start"] if i + 1 < len(shots) else total) * fps)
        h.update(start=a / fps, end=b / fps, frames=b - a, seed=seed0 + i * 17)
        _describe(h, bib, prj)
        for k in [k for k in h if k.startswith("_")]: del h[k]
    order = ["id", "scene", "element"]
    shots = [{**{k: h[k] for k in order}, **h} for h in shots]
    b = dict(total=shots[-1]["end"], card_start=shots[-1]["start"], director_reviewed=False,
             dialogue=[dict(id=x["id"], type=x["el"]["type"], character=x["el"]["character_id"], start=round(x["s"], 3), end=round(x["e"], 3), beat=x["el"]["beat"], emotion=x["el"]["emotion"])
                       for x in els if x["el"]["type"] != "action"], shots=shots)
    dump(prj.p("storyboard", "storyboard.json"), b); write_csv(prj, b)


def _describe(h, bib, prj):
    """Prompt tiếng Anh cho ảnh + chuyển động. Cỡ cảnh, hướng nhìn, hành động đứng TRƯỚC ngoại hình (phần đầu prompt nặng ký nhất,
    ngoại hình đã có ảnh tham chiếu giữ). Đạo diễn (Claude) nên viết lại theo đúng nội dung từng câu."""
    sc = h["_scene"]; k = h["framing"]; emo = h["emotion"]; S = [bib[c] for c in h["subjects"]]; sp = h["speaker"]
    light = (EXT_LIGHT if sc["int_ext"] == "EXT" else LIGHT)[sc["time"]]; loc = PLACE[sc["location_key"]]; body = h["_body"]; faces = []
    to = lambda c: "right" if c["screen_side"] == "left" else "left"; sex = lambda c: "woman" if c["gender"] == "female" else "man"
    still = "eyes stay open, lips stay closed, subtle breathing"
    if k == "OTS":
        a, c = S; faces = [c["id"]]; mo = f"The {sex(c)} in focus listens without speaking, {still}, small head movement; the blurred person in front stays still"
        who = f"over-the-shoulder shot, blurred back of a {sex(a)}'s head and shoulder in the near foreground, {sex(c)} sitting opposite, {REACT[emo]}, looking to the {to(c)}, lips closed, {tag(c)}"
    elif k in ("TWO", "WIDE") and len(S) == 2:
        l, r = sorted(S, key=lambda c: c["screen_side"]); faces = [l["id"], r["id"]]; mo = f"Both people stay silent, {still}, small natural gestures"
        who = f"{sex(l)} and {sex(r)}, two people {body or 'sitting side by side with distance between them, both looking down, tense silence'}, {'wide shot from across the room' if k == 'WIDE' else 'medium two shot'}, left: {tag(l)}, right: {tag(r)}"
    elif k == "INSERT" or not S:
        who = h["_ins"] or ("close-up of two hands resting apart on a sofa" if sc["location_key"] in ("living_room", "bedroom") else "close-up of two cups on a table between two people"); mo = "Tiny natural hand movement"
    elif k == "HIDE":
        c = S[0]; faces = [c["id"]]; who = f"close-up of a {sex(c)} with head bowed, both hands pressed against {'her' if c['gender'] == 'female' else 'his'} mouth, {FACE[emo]}, eyes lowered, {tag(c)}"; mo = "Hands stay over the mouth, eyes stay open and glisten, shoulders tremble slightly"
    elif k == "BACK": who = f"medium shot from behind, {sex(S[0])} seen from the back, face hidden, standing by the window, {tag(S[0])}"; mo = "Stands still, shoulders rise slightly with breathing, hair moves a little"
    elif k == "ECU":                                                     # ảnh sinh ở cỡ cận mặt, images.py cắt đúng vùng mắt để miệng ra ngoài khung
        c = S[0]; who = f"extreme close-up of a {sex(c)}'s face, {FACE[emo]}, gaze lowered to the {to(c)}, {tag(c)}"; mo = "Eyes stay open and glisten, brows tense slightly, gaze shifts down then up"
    else:
        c = S[0]; listen = sp is not None and c["id"] != sp; faces = [c["id"]]; ex = REACT[emo] if listen else FACE[emo]; mo = f"The {sex(c)} is silent, {still}, small head movement"
        if k == "PROFILE": who = f"side profile view of a {sex(c)} in profile, head turned to the {to(c)}, {ex}, {body or 'looking at someone off screen'}, {tag(c)}"; mo = f"The {sex(c)} in profile breathes, looks away, {still}"
        else: who = f"{FRAMING[k]}, {sex(c)} {body or 'looking to the ' + to(c) + ' at someone off screen'}, {ex}, lips closed, three-quarter view, {tag(c)}"
        if body: mo = f"The {sex(c)} keeps {body}, silent, {still}"
    cam = {"climax": "Very slow push in", "hook": "Slow push in", "ending": "Slow pull back"}.get(h["beat"], "Locked-off camera with slight handheld sway")
    h.update(face_characters=faces, location=sc["location_key"], location_text=sc["location"], time=sc["time"], lighting=light, camera_angle="eye level", camera_movement=cam.lower(),
             action=mo, expression=FACE[emo] if S else "", visual_prompt=f"{who}, {light}, {loc}, {STYLE}", motion_prompt=f"{mo}. {cam}. Realistic live-action film.",
             prompt_source="auto", transition="hard_cut", dialogue_id=h["element"] if (h["element"] or "").startswith("D") else None,
             reference_assets=[f"characters/{c}_ref.png" for c in faces or (h["subjects"] if k == "ECU" else [])], lip_sync="none: miệng người nói được giấu bằng góc máy",
             sound=dict(ambience=sc["location_key"], sfx=[a for a in [_sfx(h["_body"])] if a]))


def _sfx(body): return next((k for k, _, b, _ in ACT if b == body and k in ("phone", "door", "cup")), None) if body else None


def write_csv(prj, b):
    f = ["id", "scene", "start", "end", "frames", "framing", "subjects", "speaker", "dialogue_id", "beat", "emotion", "camera_movement", "transition", "visual_prompt"]
    with open(prj.p("storyboard", "shot_list.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, f, extrasaction="ignore"); w.writeheader()
        for h in b["shots"]: w.writerow({**h, "subjects": "+".join(h["subjects"])})
