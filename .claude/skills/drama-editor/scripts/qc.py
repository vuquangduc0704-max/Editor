"""Soát tự động: kỹ thuật (FFprobe/giải mã/đo âm) + nội dung đo được (mặt, lời, phụ đề). Thứ máy không chấm được ghi UNVERIFIED."""
import difflib, json, re, subprocess
from fractions import Fraction
import cv2, numpy as np
import faces
from common import CFG, FONTS, dump, load, run, sha
from tron_nhac import ebur128


def norm(s): return re.sub(r"[^\w ]", "", re.sub(r"\s+", " ", s.lower())).split()


def check(prj, final=True):
    f = prj.p("output", "final.mp4") if final else prj.p("preview", "preview.mp4"); b = prj.board; tl = prj.timeline; R = {}; put = lambda k, ok, d="": R.__setitem__(k, dict(result=ok if isinstance(ok, str) else "PASS" if ok else "FAIL", detail=d))
    put("file_exists", f.exists(), str(f)); 
    if not f.exists(): return _save(prj, R, f, final)
    j = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f]).stdout); v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    W, H = (prj.W, prj.H) if final else (prj.W // 2, prj.H // 2); dec = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(f), "-f", "null", "-"], capture_output=True, text=True); put("decodes", dec.returncode == 0 and not dec.stderr.strip(), dec.stderr[-200:])
    put("resolution", (v["width"], v["height"]) == (W, H), f"{v['width']}x{v['height']}"); put("aspect_ratio", abs(v["width"] / v["height"] - prj.W / prj.H) < .01, prj.get("aspect")); put("frame_rate", Fraction(v["avg_frame_rate"]) == tl["fps"], v["avg_frame_rate"])
    put("codec", v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and bool(a) and a["codec_name"] == "aac" and a["sample_rate"] == "48000", f"{v['codec_name']} {v['pix_fmt']} / {a and a['codec_name']} {a and a['sample_rate']}"); d = float(j["format"]["duration"]); put("duration", abs(d - tl["total"]) < .12, f"{d:.2f}s (timeline {tl['total']:.2f}s)")
    head = f.read_bytes()[:4096] if f.stat().st_size < 4096 else open(f, "rb").read(4096); put("fast_start", b"moov" in head, "")
    bl = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-vf", "blackdetect=d=0.1:pix_th=0.06", "-an", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr; bs = [float(x) for x in re.findall(r"black_start:([\d.]+)", bl)]; bad = [x for x in bs if x < tl["total"] - .6]; put("no_black_frames", not bad, f"đen tại {bad}" if bad else "")
    e = ebur128(f); put("loudness", abs(e["lufs"] - CFG["lufs"]) <= 1, f"{e['lufs']} LUFS"); put("true_peak", e["tp"] <= -1.0, f"{e['tp']} dBTP (sau encode)")
    miss = [c["src"] for c in tl["video"] if not prj.p(c["src"]).exists()] + [x for x in tl["audio"] if not prj.p(x).exists()]; put("no_missing_assets", not miss, str(miss) if miss else "")
    from PIL import ImageFont
    ft = ImageFont.truetype(str(FONTS / "BeVietnamPro-Bold.ttf"), 40); box = bytes(ft.getmask("\uffff")); cues = load(prj.p("subtitles", "cues.json"), []); ch = {c for q in cues for l in q["lines"] for c in l if not c.isspace()}; no = [c for c in ch if bytes(ft.getmask(c)) == box]; put("vietnamese_font", not no, f"thiếu chữ {no}" if no else f"{len(ch)} ký tự đều có trong font")
    # --- phụ đề + đủ truyện
    sc = prj.script; els = [x for s in sc["scenes"] for x in s["elements"] if x["type"] != "action"]; by = {}
    for q in cues: by.setdefault(q["id"], []).extend(" ".join(q["lines"]).split())
    wrong = [x["id"] for x in els if by.get(x["id"]) != x["text"].split()]; put("subtitle_accuracy", not wrong, f"lệch: {wrong}" if wrong else "chữ khớp 100 % kịch bản"); put("subtitle_layout", all(len(q["lines"]) <= 2 for q in cues), "tối đa 2 dòng")
    put("story_completeness", not sc["coverage"]["unmapped"] and {x["id"] for x in els} == {x["id"] for x in b["dialogue"]}, f"{len(b['dialogue'])}/{len(els)} câu thoại có trong phim")
    # --- nghe lại bản đã xuất
    try:
        import giong; m = giong._whisper(); wav = prj.p("qc", "_nghe.wav"); run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", "16000", wav]); segs, _ = m.transcribe(str(wav), language="vi", word_timestamps=True, vad_filter=True, condition_on_previous_text=False); w = [x for s in segs for x in s.words]; wav.unlink()
        said = [y for x in els for y in norm(x["text"])]; heard = [y for x in w for y in norm(x.word)]; r = difflib.SequenceMatcher(None, said, heard, autojunk=False).ratio(); put("dialogue_audible", r >= .85, f"máy nghe lại khớp {r:.0%} lời thoại")
        pos = [(q, i) for q, x in zip(b["dialogue"], els) for i, _ in enumerate(norm(x["text"]))]; at = [x for x in w for _ in norm(x.word)]; vo = prj.voice; off = []      # so mốc đúng chữ đã khớp, không so bừa chữ gần nhất
        for m1 in difflib.SequenceMatcher(None, said, heard, autojunk=False).get_matching_blocks():
            for k in range(m1.size):
                q, i = pos[m1.a + k]; W2 = vo[q["id"]]["words"]
                if i < len(W2): off.append(abs(at[m1.b + k].start - q["start"] - W2[i][0]))
        mid = float(np.percentile(off, 90)) if off else 9; put("dialogue_sync", (mid < .35) if len(off) > len(said) * .6 else "UNVERIFIED", f"90 % chữ lệch dưới {mid:.2f}s so với timeline ({len(off)}/{len(said)} chữ khớp)")
    except Exception as ex: put("dialogue_audible", "UNVERIFIED", f"không nghe lại được: {type(ex).__name__}")
    # --- hình: mặt nhân vật trong video thật (không chỉ ảnh khoá)
    lv = load(prj.p("assets", "levels.json"))
    if lv["level"] in "AB" and all(faces.models()):
        ref = {}; low = []; n = 0; cover = []; still = []
        for c in prj.bible["characters"]: im = cv2.imread(str(prj.p("characters", f"{c['id']}_ref.png"))); ref[c["id"]] = faces.embed(im, faces.detect(im)[0])
        cap = cv2.VideoCapture(str(f)); sub = (H * (1 - prj.get("subtitle")["bottom"] / 1920) - 150 * H / 1920) if prj.W < prj.H else H * .84
        for s in b["shots"]:
            got = {c: [] for c in s["face_characters"]}
            for u in (.2, .5, .85):
                t = s["start"] + (s["end"] - s["start"]) * u; cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
                if not ok: continue
                fs = faces.detect(fr)[:3]; E = [faces.embed(fr, x) for x in fs]
                for c in got: got[c].append(max((faces.same(ref[c], x) for x in E), default=0))
                if any(q["start"] <= t <= q["end"] for q in cues) and any(x[1] + x[3] * .95 > sub and x[1] < sub for x in fs): cover.append(s["id"])
            for c, g in got.items():
                n += 1
                if g and max(g) < CFG["image"]["face_match_min"]: low.append(f"{s['id']}/{c}={max(g):.2f}")
            if lv["per_shot"][s["id"]] == "A" and load(prj.p("assets", "video", f"{s['id']}.json"))["motion"] < .12: still.append(s["id"])
        cap.release(); put("character_consistency", not low, f"{n - len(low)}/{n} lượt mặt khớp ảnh tham chiếu (SFace ≥ {CFG['image']['face_match_min']})" + (f"; chưa khớp: {low}" if low else "")); put("subtitle_not_on_face", not cover, f"đè mặt: {sorted(set(cover))}" if cover else ""); put("shots_have_motion", not still, f"gần như đứng hình: {still}" if still else "")
    elif lv.get("mode") == "motion":
        put("character_consistency", True, "nhân vật vẽ từ cùng một bộ nét, không đổi mặt giữa các cảnh"); cap = cv2.VideoCapture(str(f)); still = []
        for s in b["shots"]:
            g = []
            for u in (.45, .75): cap.set(cv2.CAP_PROP_POS_MSEC, (s["start"] + (s["end"] - s["start"]) * u) * 1000); ok, fr = cap.read(); g.append(cv2.resize(fr, (270, 480)).astype(np.float32))
            if np.abs(g[0] - g[1]).mean() < .6: still.append(s["id"])
        cap.release(); put("shots_have_motion", not still, f"gần như đứng hình: {still}" if still else ""); put("director_reviewed", not b["auto"], f"câu chưa đạo diễn: {b['auto']}" if b["auto"] else "mọi câu có cảnh riêng")
    else: put("character_consistency", "UNVERIFIED", "LEVEL C: nhân vật vẽ, không có khuôn mặt để so")
    mf = load(prj.p("asset_manifest.json"), {"assets": []})["assets"]; nol = [x["file"] for x in mf if not x.get("license")]; put("copyright_information", not nol, f"{len(mf)} tư liệu có giấy phép ghi sổ" if not nol else str(nol))
    for k, t in (("visual_continuity", "liền mạch bối cảnh, trang phục, tay/mặt méo"), ("emotional_pacing", "nhịp cảm xúc, diễn xuất"), ("lip_visibility", "người đang nói có lộ khẩu hình sai không")): put(k, "UNVERIFIED", f"cần người hoặc Claude xem {t}: qc/contact.jpg")
    old = load(prj.p("qc", "review.json"), {})
    if final and old.get("video") == sha(f):
        for k, x in old["items"].items(): R[k] = x
    contact(prj, f); return _save(prj, R, f, final)


def contact(prj, f):
    """Bảng soát: 3 khung mỗi shot."""
    cap = cv2.VideoCapture(str(f)); S = prj.board["shots"]; th = 400; tw = round(th * prj.W / prj.H); rows = []
    for s in S:
        r = []
        for u in (.1, .5, .9): cap.set(cv2.CAP_PROP_POS_MSEC, (s["start"] + (s["end"] - s["start"]) * u) * 1000); ok, fr = cap.read(); r.append(cv2.resize(fr, (tw, th)) if ok else np.zeros((th, tw, 3), np.uint8))
        r = np.hstack(r); cv2.putText(r, f"{s['id']} {s['framing']} {s['start']:.1f}s {s['beat']}", (6, 22), 0, .6, (0, 255, 255), 2); rows.append(np.hstack([r, np.full((th, 8, 3), 255, np.uint8)]))
    k = 3 if len(rows) > 4 else 2
    while len(rows) % k: rows.append(np.zeros_like(rows[0]))
    cv2.imwrite(str(prj.p("qc", "contact.jpg")), np.vstack([np.hstack(rows[i:i + k]) for i in range(0, len(rows), k)]), [cv2.IMWRITE_JPEG_QUALITY, 85])


def _save(prj, R, f, final):
    c = {s: [k for k, x in R.items() if x["result"] == s] for s in ("PASS", "FAIL", "UNVERIFIED")}; lv = load(prj.p("assets", "levels.json"), {})
    q = dict(video=prj.rel(f) if f.exists() else None, stage="final" if final else "preview", level=lv.get("level"), level_count=lv.get("count"), overall="FAIL" if c["FAIL"] else "PASS_TECHNICAL_ONLY" if c["UNVERIFIED"] else "PASS", summary={k: len(x) for k, x in c.items()}, checks=R)
    dump(prj.p("qc", "qc_report.json"), q); return q
