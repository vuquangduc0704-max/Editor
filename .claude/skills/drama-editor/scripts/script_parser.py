"""Kịch bản chữ (TXT / MD / DOCX / gõ thẳng) → structured_script.json.

Giữ NGUYÊN VĂN lời thoại; mọi dòng không rỗng phải đi vào một chỗ nào đó (coverage), không dòng nào bị bỏ im lặng.
Cảm xúc/nhịp truyện suy bằng từ khoá chỉ là bản nháp ("*_source": "heuristic") để đạo diễn (Claude) duyệt lại."""
import re, unicodedata, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

EMOTIONS = ["normal", "happy", "confused", "frustrated", "angry", "disappointed", "sad", "regretful", "calm"]
EMO = [("angry", "giận|tức|quát|gắt|hét|lớn tiếng|phẫn nộ"), ("frustrated", "bực|khó chịu|cáu|bất lực|gắt gỏng|mất kiên nhẫn"),
       ("disappointed", "thất vọng|chán|hụt hẫng|lạnh nhạt|lạnh lùng"), ("regretful", "hối hận|ân hận|xin lỗi|áy náy|hối lỗi"),
       ("sad", "buồn|khóc|nghẹn|rưng|tủi|đau|nước mắt"), ("confused", "ngạc nhiên|bối rối|khó hiểu|ngơ|thắc mắc|ngập ngừng|lúng túng"),
       ("happy", "vui|cười|hạnh phúc|hào hứng|rạng rỡ"), ("calm", "bình tĩnh|nhẹ nhàng|điềm|dịu|ấm áp|chậm rãi|trầm")]
TXT = [("regretful", r"xin lỗi|anh sai|em sai|đáng lẽ"), ("angry", r"im đi|quá đáng|đủ rồi|cút"),
       ("disappointed", r"thất vọng|lần nào cũng|chưa bao giờ|không cần nữa|lại quên"), ("sad", r"mệt rồi|một mình|cô đơn|không ai|buồn")]
HEAT = dict(normal=1, calm=1, happy=1, confused=2, regretful=3, sad=3, frustrated=3, disappointed=3, angry=4)
BEATS = ["hook", "establish", "conflict", "escalation", "climax", "realization", "resolution", "ending"]
BEAT_VI = [("hook", "hook|mở đầu|móc"), ("establish", "thiết lập|giới thiệu|establish|bối cảnh câu chuyện"), ("escalation", "leo thang|escalation|đẩy cao"),
           ("climax", "cao trào|climax|đỉnh điểm"), ("conflict", "mâu thuẫn|xung đột|conflict"), ("realization", "nhận ra|realization|thức tỉnh"),
           ("resolution", "giải quyết|resolution|hoá giải|hóa giải"), ("ending", "kết|ending|outro")]
META = {"title": r"tiêu đề|tên tập|tên phim|title|tựa đề|(?:kịch bản|tập)\s*\d*", "theme": "chủ đề|theme|đề tài", "message": "thông điệp(?: cuối)?(?: clip| phim| video)?|bài học|message", "mood": "cảm xúc|tâm trạng",
        "cta": "cta|kêu gọi", "question": "câu hỏi|câu hỏi mở", "target": "thời lượng|duration", "cast": "nhân vật|diễn viên|characters?",
        "place": "bối cảnh|địa điểm|location", "time": "thời gian|time"}
NARR = r"lời dẫn|người dẫn|dẫn truyện|narrator|narration|vo|voice[- ]?over|thuyết minh|lời bình"
PLACES = [("cafe", r"cà ?phê|cafe|coffee|quán nước"), ("restaurant", r"nhà hàng|quán ăn|quán nhậu|quán"), ("bedroom", r"phòng ngủ|giường"),
          ("kitchen", r"bếp|bàn ăn"), ("living_room", r"phòng khách|sofa|căn hộ|nhà|phòng"), ("office", r"công sở|văn phòng|công ty|office"),
          ("car", r"trong xe|ô tô|xe hơi"), ("balcony", r"ban công|sân thượng"), ("street", r"đường|phố|vỉa hè|hẻm|công viên|ngoài trời")]
FEMALE = r"\b(nữ|vợ|chị|cô|mẹ|bà|con gái|bạn gái|người yêu nữ|nàng)\b"
MALE = r"\b(nam|chồng|chú|bố|ba|ông|con trai|bạn trai|chàng)\b"
N_F = set("lan mai linh trang hương hoa ngọc thảo vy my nhi hà thu hằng nga phương yến trinh quyên diệp ly chi uyên như trâm hân oanh thủy thuỷ nhung huyền".split())
N_M = set("nam minh hùng tuấn dũng khoa long huy đức sơn quân hải phong kiên thành trung cường hoàng bình tùng việt đạt duy phúc tâm khánh nhân quang".split())


def nfc(s): return unicodedata.normalize("NFC", s)


def read_source(a):
    """a = đường dẫn file hoặc chính kịch bản."""
    a = a.strip().strip('"')
    if "\n" not in a and len(a) < 400:
        p = Path(a)
        if p.suffix.lower() in (".txt", ".md", ".docx"):
            if not p.exists(): raise FileNotFoundError(f"Không thấy file kịch bản: {p}")
            if p.suffix.lower() == ".docx": return _docx(p), str(p)
            b = p.read_bytes()
            for enc in ("utf-8-sig", "utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1258"):
                try: return nfc(b.decode(enc)), str(p)
                except UnicodeError: pass
            raise ValueError("Không đọc được bảng mã file: lưu lại dạng UTF-8")
        if p.suffix.lower() in (".doc", ".pdf"): raise ValueError("Chỉ nhận TXT, MD, DOCX hoặc chữ dán thẳng")
    return nfc(a), "inline"


def _docx(p):
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(p) as z:
        raw = z.read("word/document.xml")
    if b"<!DOCTYPE" in raw[:2000]: raise ValueError("DOCX có DOCTYPE lạ, không mở")
    out = []
    for par in ET.fromstring(raw).iter(w + "p"):
        out.append("".join((e.text or "") if e.tag == w + "t" else "\n" if e.tag == w + "br" else " " if e.tag == w + "tab" else "" for e in par.iter()))
    return nfc("\n".join(out))


def emotion(hint, text):
    for e, rx in EMO:
        if hint and re.search(rx, hint.lower()): return e, "script"
    for e, rx in TXT:
        if re.search(rx, text.lower()): return e, "heuristic"
    if text.count("!") >= 1: return "frustrated", "heuristic"
    if text.rstrip().endswith("?"): return "confused", "heuristic"
    return "normal", "heuristic"


def gender(name, desc):
    d = desc.lower(); n = name.lower()
    for src, s in (("script", d), ("name", n)):
        f, m = re.search(FEMALE, s), re.search(MALE, s)
        if src == "name" and n in ("anh", "em"): return ("male" if n == "anh" else "female"), "pronoun"
        if src == "name" and n.split()[-1] in N_F | N_M: break
        if f or m: return ("female" if f and (not m or f.start() < m.start()) else "male"), src
    last = n.split()[-1]
    if last in N_F: return "female", "guess_from_name"
    if last in N_M: return "male", "guess_from_name"
    return None, "unknown"


def place(s):
    for k, rx in PLACES:
        if re.search(rx, s.lower()): return k
    return None


EPISODE = r"(?im)^[ \t#*]*kịch bản\s*\d+\s*[:.\-–—]"


def split_episodes(text):
    """Một file chứa nhiều "Kịch bản 1: …", "Kịch bản 2: …" → danh sách kịch bản riêng (giữ nguyên chữ)."""
    at = [m.start() for m in re.finditer(EPISODE, text)]
    if len(at) < 2: return [text]
    return [text[a:b].strip() + "\n" for a, b in zip(at, at[1:] + [len(text)])]


def _clean(l):
    l = re.sub(r"^\s*(#{1,6}|[-•+>]|\d+[.)])\s+", "", l.strip())
    return l.strip()


def parse(text, source="inline"):
    d = dict(title="", source=source, language="vi", theme="", mood="", message="", cta="", question="", target_seconds=None, characters=[], scenes=[])
    chars = {}; desc = {}; scene = None; beat = None; cast_mode = False; pend = {}; lines = text.splitlines(); mapped = []; nd = [0, 0]

    def new_scene(head):
        nonlocal scene
        low = head.lower()
        scene = dict(id=f"S{len(d['scenes']) + 1:02d}", heading=head, location=head, location_key=place(head) or pend.get("place") or "living_room",
                     location_source="script" if place(head) else "default",
                     time="night" if re.search(r"đêm|tối|khuya|night", low + pend.get("time", "")) else "day",
                     int_ext="EXT" if re.search(r"\bngoại\b|\bext\b", low) else "INT", elements=[])
        d["scenes"].append(scene)

    def add(kind, txt, ln, who=None, hint=""):
        if scene is None: new_scene(pend.get("place_text", ""))
        kw = re.findall(r"\*\*(.+?)\*\*", txt); txt = re.sub(r"\*\*|__", "", txt).strip()
        if kind != "action" and re.fullmatch(r"[“\"”].*[”\"“]", txt, re.S) and len(re.findall(r"[“”\"]", txt)) == 2: txt = txt[1:-1].strip()      # ngoặc kép bao ngoài là dấu dẫn lời, không phải lời
        e, es = emotion(hint, txt) if kind != "action" else ("normal", "none")
        nd[kind == "action"] += 1
        scene["elements"].append(dict(id=(f"A{nd[1]:03d}" if kind == "action" else f"D{nd[0]:03d}"), type=kind, character_id=who, text=txt,
                                      direction=hint, emotion=e, emotion_source=es, beat=beat, beat_source="script" if beat else None,
                                      keywords=kw, src_line=ln))

    for ln, raw in enumerate(lines, 1):
        l = _clean(raw)
        if not l or re.fullmatch(r"[-=_*~\s]{3,}", l): continue
        plain = re.sub(r"\*\*|__", "", l).strip(); low = plain.lower(); role = None
        m = re.match(r"^[\[(]?\s*(cảnh|phân cảnh|scene)\s*\d*\b[\s:.\-–—]*(.*)$", low)
        if m or re.match(r"^(nội|ngoại|int|ext)\b[\s.:\-–—/]", low):
            new_scene(plain.strip("[]()")); cast_mode = False; role = "scene"; h = re.sub(r"^[\s:.\-–—]+", "", m.group(2)) if m else ""      # "Cảnh 3 – Cao trào (25–45s)": tên cảnh chính là nhãn hồi
            beat = next((k for k, rx in BEAT_VI if re.match(rf"({rx})\b", h)), None)
        if not role:
            b = re.match(r"^[\[(]?(?:\d+[:.]\d+\s*[-–]\s*\d+[:.]\d+\s*)?([^:\])]{2,40})[\])]?\s*:?$", low)
            if b and (raw.strip().startswith(("#", "[", "**")) or plain.isupper() or plain.endswith(":")) and not plain.endswith((".", "?", "!")):
                k = next((k for k, rx in BEAT_VI if re.match(rf"^({rx})\b", b.group(1).strip())), None)
                if k: beat = k; role = "beat"; cast_mode = False
        if not role:
            m = re.match(r"^([^:]{1,40}?)\s*(?:[(\[]([^)\]]*)[)\]])?\s*:\s*(.*)$", plain)
            if m:
                key, par, val = m.group(1).strip(), (m.group(2) or "").strip(), m.group(3).strip()
                mk = next((k for k, rx in META.items() if re.fullmatch(rx, key.lower())), None)
                if mk == "cast":
                    cast_mode = True; role = "cast"
                    for c in re.split(r"[;]|,(?![^(]*\))", val):
                        c = c.strip(" .")
                        if c: n = re.split(r"\s*[(–-]", c)[0].strip(); desc[n.lower()] = c; chars.setdefault(n.lower(), n)
                elif mk == "place": pend["place"] = place(val); pend["place_text"] = val; role = "meta"
                elif mk == "time": pend["time"] = val.lower(); role = "meta"
                elif mk == "target":
                    n = [int(x) for x in re.findall(r"\d+", val)]; d["target_seconds"] = n[:2] or None; role = "meta"
                elif mk: d[mk] = re.sub(r"\*\*", "", val or d[mk]); pend["open"] = mk if not val else None; role = "meta"; cast_mode = False
                elif re.fullmatch(NARR, key.lower()) and val: add("narration", l.split(":", 1)[1], ln, "NARRATOR", par); role = "narration"; cast_mode = False
                elif cast_mode and scene is None: desc[key.lower()] = plain; chars.setdefault(key.lower(), key); role = "cast"
                elif len(key.split()) <= 4 and val and not re.search(r"[.!?]", key):
                    chars.setdefault(key.lower(), key); add("dialogue", re.sub(r"^\*\*\s*", "", l.split(":", 1)[1].strip()) if l.count("**") % 2 == 0 and not l.startswith("**") else re.sub(r"^\s*\*\*\s*", "", l.split(":", 1)[1]), ln, key.lower(), par)
                    role = "dialogue"; cast_mode = False
        if not role and cast_mode and scene is None:
            n = re.split(r"\s*[,(–-]", plain)[0].strip(); desc[n.lower()] = plain; chars.setdefault(n.lower(), n); role = "cast"
        if not role and pend.get("open"):
            k = pend["open"]; pend["open"] = None; role = "meta"
            if k == "place": pend["place"] = place(plain); pend["place_text"] = plain
            elif k == "time": pend["time"] = plain.lower()
            else: d[k] = plain
        if not role:                                                       # nhãn đứng riêng một dòng, không có dấu hai chấm: "Chủ đề" ↵ "Sự ưu tiên…"
            k = next((k for k, rx in META.items() if k in ("theme", "mood", "message", "question", "place", "time", "title") and re.fullmatch(rx, low)), None)
            if k: pend["open"] = k; role = "meta"
        if not role and not d["title"] and not d["scenes"] and ln == next(i for i, x in enumerate(lines, 1) if x.strip()) and len(plain) < 90 \
                and (raw.strip().startswith("#") or not plain.endswith((".", "!", "?"))): d["title"] = plain; role = "title"
        if not role and scene and scene["elements"] and re.fullmatch(r"[“\"].+[”\"]", plain):      # "Nữ nhẹ nhàng lên tiếng:" ↵ “…” → lời thoại của người đó; tin nhắn trên màn hình thì vẫn là hành động
            a = scene["elements"][-1]; w = next((k for k in chars if re.match(rf"{re.escape(k)}\b", a["text"].lower())), None)
            if w and a["type"] == "action" and re.search(r"(nói|tiếng|hỏi|đáp|trả lời|bảo|thì thầm)\s*:$", a["text"].lower()): add("dialogue", plain, ln, w); role = "dialogue"
        if not role: add("action", plain.strip("()[]*_"), ln); role = "action"
        mapped.append((ln, role))

    els = [e for s in d["scenes"] for e in s["elements"]]
    if not els: raise ValueError("Kịch bản không có nội dung")
    if not any(e["type"] != "action" for e in els):           # văn xuôi không lời thoại → thuyết minh
        for i, e in enumerate(els, 1):
            e.update(type="narration", character_id="NARRATOR", id=f"D{i:03d}"); e["emotion"], e["emotion_source"] = emotion("", e["text"])
    # nhân vật
    ids = {}
    for k, name in chars.items():
        if k not in {e["character_id"] for e in els} and k not in desc: continue
        g, gs = gender(name, desc.get(k, "")); ids[k] = f"C{len(ids) + 1:02d}"
        d["characters"].append(dict(id=ids[k], name=name, gender=g, gender_source=gs, description=desc.get(k, "")))
    for i, c in enumerate(d["characters"]):
        if not c["gender"]:
            used = {x["gender"] for x in d["characters"] if x["gender"]}; c["gender"] = "female" if "female" not in used else "male"; c["gender_source"] = "default_CHECK"
    for e in els:
        if e["character_id"] in ids: e["character_id"] = ids[e["character_id"]]
    d["scenes"] = [s for s in d["scenes"] if s["elements"]]
    for i, s in enumerate(d["scenes"], 1): s["id"] = f"S{i:02d}"
    _beats(els)
    d["title"] = d["title"] or (els[0]["text"][:48])
    climax = next((e for e in els if e["beat"] == "climax"), None)
    d["analysis"] = dict(conflict=[e["id"] for e in els if e["beat"] in ("conflict", "escalation")], climax=climax and climax["id"],
                         resolution=[e["id"] for e in els if e["beat"] in ("realization", "resolution")], reviewed_by_director=False)
    total = [i for i, x in enumerate(lines, 1) if _clean(x) and not re.fullmatch(r"[-=_*~\s]{3,}", _clean(x))]
    d["coverage"] = dict(input_lines=len(total), mapped=len(mapped), unmapped=sorted(set(total) - {a for a, _ in mapped}),
                         roles={r: sum(1 for _, x in mapped if x == r) for r in {x for _, x in mapped}})
    return d


def _beats(els):
    """Chưa có nhãn hồi trong kịch bản → chia nháp: cao trào = câu nóng nhất trong khoảng 40–88 % truyện."""
    if any(e["beat"] for e in els):
        last = None
        for e in els:
            e["beat"] = e["beat"] or last or "hook"; e["beat_source"] = e["beat_source"] or "heuristic"; last = e["beat"]
        top = [e for e in els if e["beat"] == "climax" and e["type"] != "action"]
        for e in els:                                                      # cả hồi ghi "Cao trào": chỉ câu cuối là đỉnh, các câu trước leo thang
            if e["beat"] == "climax" and top and e is not top[-1]: e["beat"] = "escalation"
        return
    sp = [e for e in els if e["type"] != "action"]; n = len(sp)
    if n == 0: return
    zone = range(int(n * .4), max(int(n * .4) + 1, -int(-n * .88 // 1)))
    c = max(zone, key=lambda i: (HEAT[sp[i]["emotion"]] + ("!" in sp[i]["text"]) * .5, i))
    for i, e in enumerate(sp):
        if i == c and n > 2: b = "climax"
        elif i == 0: b = "hook"
        elif i < c: b = "establish" if i / c < .35 else "conflict" if i / c < .7 else "escalation"
        else: k = (i - c) / max(1, n - 1 - c); b = "realization" if k <= .4 and n - c > 2 else "resolution" if i < n - 1 or n - c <= 3 else "ending"
        e["beat"] = b
    nxt = "ending"
    for e in reversed(els):
        if e["type"] == "action": e["beat"] = nxt if nxt != "climax" else "escalation"
        nxt = e["beat"]; e["beat_source"] = "heuristic"
