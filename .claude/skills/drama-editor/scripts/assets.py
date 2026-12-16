"""Sản xuất hình: ảnh tham chiếu nhân vật → ảnh khoá từng shot → video từng shot. Có kho theo nội dung: sửa shot nào chỉ làm lại shot đó."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
import capabilities, characters, images, motion, videogen
from common import CFG, dump, load, sha

HERE = Path(__file__).parent


def worker(prj, name, jobs):
    """Chạy trong tiến trình riêng (hết việc là trả VRAM). Lỗi thì thử lại có giới hạn; phần đã xong không làm lại."""
    f = prj.p("logs", f"{name}_jobs.json"); dump(f, jobs); err = ""
    for k in range(1 + CFG["retries"]):
        p = subprocess.Popen([sys.executable, str(HERE / f"{name}.py"), str(f)], stdout=subprocess.PIPE, stderr=open(prj.p("logs", f"{name}.err"), "w", encoding="utf-8"), text=True, encoding="utf-8", errors="replace")
        try:
            for l in p.stdout: prj.log(l.rstrip())
        except BaseException: p.kill(); raise                              # bị ngắt thì không để tiến trình con giữ GPU
        if p.wait() == 0: return True
        err = prj.p("logs", f"{name}.err").read_text(encoding="utf-8", errors="replace")[-700:]; prj.log(f"  {name} lỗi lần {k + 1}:", err)
    return False


def dims(prj):
    r = prj.W / prj.H; return (768, 1344) if r < .65 else (896, 1152) if r < .9 else (1024, 1024) if r < 1.2 else (1344, 768)


def vdims(prj):
    v = CFG["video"]; a, b = v["width"], v["height"]; r = prj.W / prj.H
    return (a, b) if r < .65 else (b, a) if r > 1.2 else (704, 928) if r < .9 else (768, 768)


def build_images(prj):
    level = capabilities.level(prj.get("max_level")); b = prj.board; bib = prj.bible; w, h = dims(prj); I = prj.p("assets", "images"); V = prj.p("assets", "video")
    if level in "AB":
        jobs = [dict(out=str(prj.p("characters", f"{c['id']}_ref.png")), w=1024, h=1024, seed=c["seed"], n=4, refs=[], faces=1, side=None,
                     prompt=f"head and shoulders portrait of one {characters.tag(c)}, {c['appearance']['accessory']}, neutral expression, facing camera, plain light grey background, soft studio light, realistic photo, natural skin texture")
                for c in bib["characters"] if not c.get("reference_locked")]
        for j in jobs: j["key"] = sha(j["prompt"], j["seed"])
        ok = worker(prj, "images", jobs) if jobs else True
        if ok:
            for c in bib["characters"]: c["reference"] = f"characters/{c['id']}_ref.png"
            dump(prj.p("characters", "character_bible.json"), bib); characters.save_series(prj)
            R = {c["id"]: prj.p("characters", f"{c['id']}_ref.png") for c in bib["characters"]}; side = {c["id"]: c["screen_side"] for c in bib["characters"]}
            for r in R.values(): prj.manifest(r, type="image", source_url="máy này (images.py)", author="AI", license=images.LICENSE, restrictions="Nhân vật hư cấu do AI tạo", ai=True)
            jobs = []
            for s in b["shots"]:
                eye = s["framing"] == "ECU"; F = sorted(s["subjects"] if eye else s["face_characters"], key=lambda c: side[c]); refs = [str(R[c]) for c in F]
                jobs.append(dict(out=str(I / f"{s['id']}.png"), prompt=s["visual_prompt"], negative=s.get("negative_prompt", ""), w=w, h=h, seed=s["seed"], refs=refs, expect=refs, n=CFG["image"]["candidates"] if F else 2,
                                 eyes=eye, faces=len(F), side=side[F[0]] if len(F) == 1 else None, key=sha(s["visual_prompt"], s.get("negative_prompt", ""), s["seed"], *[R[c] for c in F], w, h, eye, CFG["image"])))
            ok = worker(prj, "images", jobs)
        if not ok: prj.log("!! Tạo ảnh AI hỏng → hạ xuống LEVEL C"); level = "C"
    if level == "C":
        sc = {s["id"]: s for s in prj.script["scenes"]}
        for s in b["shots"]:
            if s["framing"] and not (load(I / f"{s['id']}.json", {}) or {}).get("ai"):
                cv2.imwrite(str(I / f"{s['id']}.png"), motion.draw(s, bib, sc[s["scene"]], (prj.W, prj.H))); dump(I / f"{s['id']}.json", dict(key=sha(s), ai=False, drawn=True))
    for s in b["shots"]:
        a = load(I / f"{s['id']}.json", {}); prj.manifest(I / f"{s['id']}.png", type="image", source_url="máy này", author="AI" if a.get("ai") else "vẽ bằng lập trình", license=a.get("license", "tự tạo"), restrictions="", ai=bool(a.get("ai")))
    dump(I / "images.json", dict(level=level, sha={s["id"]: sha(I / f"{s['id']}.png") for s in b["shots"]}))


def build_video(prj):
    I = prj.p("assets", "images"); V = prj.p("assets", "video"); b = prj.board; level = load(I / "images.json")["level"]
    clip = {}; bad = set(); files = {}
    if level == "A":
        vw, vh = vdims(prj); v = CFG["video"]; jobs = []
        for s in b["shots"]:
            n = int(np.ceil((s["end"] - s["start"]) * v["fps"])) + 2 + v["skip"]; n = min(v["max_frames"], (n + 2) // 4 * 4 + 1)
            jobs.append(dict(out=str(V / f"{s['id']}.mp4"), image=str(I / f"{s['id']}.png"), prompt=s["motion_prompt"], frames=n, seed=s["seed"], w=vw, h=vh, key=sha(I / f"{s['id']}.png", s["motion_prompt"], n, s["seed"], vw, vh)))
        worker(prj, "videogen", jobs)
        for j in jobs:
            sid = Path(j["out"]).stem
            if Path(j["out"]).exists() and (load(Path(j["out"]).with_suffix(".json"), {}) or {}).get("key") == j["key"]:
                k = load(Path(j["out"]).with_suffix(".json"))["face_keep"]
                if k is not None and k < v["reject_below"]: bad.add(sid); prj.log(f"  ! {sid}: video AI làm biến dạng mặt ({k}) → thay bằng ảnh khoá + máy quay ảo (LEVEL B)")
                else: clip[sid] = "A"
    for s in b["shots"]:
        out = V / (f"{s['id']}_B.mp4" if s["id"] in bad else f"{s['id']}.mp4"); files[s["id"]] = prj.rel(out)      # giữ bản AI bị loại để đối chiếu
        if s["id"] not in clip:
            lv = level if level in "BC" else "B"; mv = "pull" if "pull" in s["camera_movement"] else "push" if "push" in s["camera_movement"] else "sway"; k = sha(I / f"{s['id']}.png", mv, s["frames"], prj.W, lv)
            if (load(out.with_suffix(".json"), {}) or {}).get("key") != k or not out.exists():
                motion.animate(cv2.imread(str(I / f"{s['id']}.png")), out, s["frames"] + 2, prj.get("fps"), (prj.W, prj.H), mv, lv == "B"); dump(out.with_suffix(".json"), dict(key=k, ai=False, camera_only=True))
            clip[s["id"]] = lv
        prj.manifest(out, type="video", source_url="máy này", author="AI" if clip[s["id"]] == "A" else "máy quay ảo", license=videogen.LICENSE if clip[s["id"]] == "A" else "tự tạo từ ảnh của shot", restrictions="", ai=clip[s["id"]] == "A")
    n = {l: list(clip.values()).count(l) for l in "ABC"}
    dump(prj.p("assets", "levels.json"), dict(level=max((l for l in "ABC" if n[l]), key=lambda l: n[l]), per_shot=clip, count=n, files=files, rejected=sorted(bad))); prj.log("  LEVEL theo shot:", n)
