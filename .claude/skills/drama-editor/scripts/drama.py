#!/usr/bin/env python3
"""Kịch bản chữ → phim ngắn dọc. Chạy được bằng Python bất kỳ: tự chuyển sang môi trường riêng (E:/AI-Drama/.venv).

  drama.py audit                                 soát công cụ trên máy, ghi LEVEL cao nhất chạy được
  drama.py setup                                 cài môi trường + tải model miễn phí (~36 GB)
  drama.py run "<kịch bản | file.txt|.md|.docx>" [thêm file…]  [--id x] [--series "Tên"] [--aspect 9:16|16:9|3:4|1:1]
               [--mode motion|film] [--episode 1,3] [--max-level A|B|C] [--until script|bible|voice|storyboard|images|video|sound|preview|final] [--bgm emotional_piano|…] [--crf 18]
  drama.py resume <id> [--until …]               chạy tiếp; chặng đã xong và không đổi đầu vào thì bỏ qua
  drama.py status [id]
  drama.py redo <id> SH03 [SH05…] [--seed n]     làm lại riêng vài shot rồi dựng lại
  drama.py review <id> visual_continuity=PASS lip_visibility=FAIL --note "…"   ghi kết quả XEM THẬT vào qc_report
"""
import argparse, os, subprocess, sys, time, traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import CFG, SKILL, Project, dump, home, load, projects_root, run, sha, slug

VPY = home() / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
STAGES = ["script", "bible", "voice", "storyboard", "images", "video", "sound", "preview", "final"]
MODELS = [("opencv/face_recognition_sface", ["*2021dec.onnx", "LICENSE"]), ("opencv/face_detection_yunet", ["*2023mar.onnx", "LICENSE"]),
          ("SG161222/RealVisXL_V5.0", ["model_index.json", "scheduler/*", "tokenizer/*", "tokenizer_2/*", "unet/config.json", "unet/*.fp16.safetensors", "text_encoder/config.json", "text_encoder/model.fp16.safetensors", "text_encoder_2/config.json", "text_encoder_2/model.fp16.safetensors"]),
          ("madebyollin/sdxl-vae-fp16-fix", ["config.json", "diffusion_pytorch_model.safetensors"]), ("ByteDance/SDXL-Lightning", ["sdxl_lightning_8step_lora.safetensors"]),
          ("h94/IP-Adapter", ["models/image_encoder/config.json", "models/image_encoder/model.safetensors", "sdxl_models/ip-adapter-plus-face_sdxl_vit-h.safetensors"]),
          ("FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers", ["*.json", "*.safetensors", "tokenizer/*"])]


def setup():
    home().mkdir(parents=True, exist_ok=True)
    if not VPY.exists(): run([sys.executable, "-m", "venv", home() / ".venv"])
    pip = [str(VPY), "-m", "pip", "install", "-q"]; subprocess.run(pip + ["torch", "torchvision", "--index-url", "https://download.pytorch.org/whl/cu128"], check=True); subprocess.run(pip + ["-r", str(SKILL / "requirements.txt")], check=True)
    code = "import sys,json\nfrom huggingface_hub import snapshot_download as s\nfor r,p in json.loads(sys.argv[1]): print('OK',r,s(r,allow_patterns=p,cache_dir=sys.argv[2]),flush=True)"
    import json; subprocess.run([str(VPY), "-c", code, json.dumps(MODELS), str(home() / "models" / "hf" / "hub")], check=True)


def inputs(prj, st):
    """Dấu vân tay đầu vào của từng chặng. Sửa tay storyboard.json thì chỉ các chặng SAU nó chạy lại."""
    p = prj.p; o = {k: v for k, v in prj.opt.items() if k in ("aspect", "fps", "subtitle", "target_seconds")}; M = prj.mode == "motion"; mo = [p("input", "motion.json"), "motion"] if M else []; eng = __import__("motion_story").ENGINE if M else []; sc, bi, vo, sb = p("script", "structured_script.json"), p("characters", "character_bible.json"), p("assets", "voices", "voice.json"), p("storyboard", "storyboard.json")
    voices = [(c["id"], c["voice"]) for c in (prj.bible or {"characters": []})["characters"]]; chars = [{k: c.get(k) for k in ("id", "age", "gender", "appearance", "screen_side", "seed")} for c in (prj.bible or {"characters": []})["characters"]]
    return {"script": [p("input", "script.txt")], "bible": [sha([(c["id"], c["name"], c["gender"], c["description"]) for c in (prj.script or {}).get("characters", [])]), prj.opt.get("series")], "voice": [sc, voices, *(["nen", (SKILL / "scripts" / "voice.py").read_text(encoding="utf-8"), (load(p("input", "motion.json"), {}) or {}).get("voice", {})] if M else [])], "storyboard": [sc, vo, chars, o, *mo], "images": [sb, chars, o, *eng] if M else [sb, chars, prj.get("max_level"), o, CFG["image"]], "video": [sb, vo, *eng] if M else [p("assets", "images", "images.json"), sb, CFG["video"]],
            "sound": [sb, vo, prj.get("bgm_style"), *([(SKILL / "scripts" / "sound.py").read_text(encoding="utf-8")] if M else [])], "preview": [sb, p("timeline", "mix.wav"), p("assets", "asset_stamp.json"), sc, o, *([(SKILL / "scripts" / "subs.py").read_text(encoding="utf-8")] if M else [])], "final": [p("preview", "preview.mp4"), prj.get("crf")]}[st]


OUT = dict(script="script/structured_script.json", bible="characters/character_bible.json", voice="assets/voices/voice.json", storyboard="storyboard/storyboard.json", images="assets/images/images.json", video="assets/levels.json", sound="timeline/mix.wav", preview="preview/preview.mp4", final="output/final.mp4")


def stage(prj, st):
    if st == "script":
        import script_parser as sp
        d = sp.parse(prj.p("input", "script.txt").read_text(encoding="utf-8"), prj.opt.get("source", "inline")); dump(prj.p("script", "structured_script.json"), d); c = d["coverage"]; prj.log(f"  {len(d['characters'])} nhân vật, {len(d['scenes'])} cảnh, {c['mapped']}/{c['input_lines']} dòng đã nhận")
        for x in d["characters"]:
            if "guess" in x["gender_source"] or "CHECK" in x["gender_source"]: prj.log(f"  ! giới của {x['name']} là suy đoán ({x['gender']}): kiểm lại trong structured_script.json")
    elif st == "bible": import characters; characters.build(prj)
    elif st == "voice": import voice; voice.build(prj)
    elif st == "storyboard":
        import storyboard, motion_story; (motion_story.plan if prj.mode == "motion" else storyboard.build)(prj); b = prj.board; lo, hi = prj.script["target_seconds"] or prj.get("target_seconds") if len(prj.script["target_seconds"] or [0, 0]) == 2 else (prj.script["target_seconds"][0] * .9, prj.script["target_seconds"][0] * 1.1)
        t = b["total"]; note = "trong mục tiêu" if lo <= t <= hi else f"DÀI hơn mục tiêu {lo:.0f}–{hi:.0f}s: nên rút gọn thoại hoặc chấp nhận thời lượng này (không tự cắt câu nào)" if t > hi else f"ngắn hơn mục tiêu {lo:.0f}–{hi:.0f}s"
        prj.log(f"  {len(b['shots'])} shot, {t:.1f}s — {note}"); dump(prj.p("production_plan.json"), dict(duration=t, duration_note=note, shots=len(b["shots"]), level_planned="C (Motion Storytelling)" if prj.mode == "motion" else __import__("capabilities").level(prj.get("max_level")), bgm=prj.get("bgm_style"), aspect=prj.get("aspect"), cost="0 đồng: model chạy trên máy, giọng Edge và nhạc Mixkit miễn phí", stages=STAGES))
    elif st == "images" and prj.mode == "motion":
        import motion_story; motion_story.posters(prj); prj.log("  xem duyệt:", prj.p("storyboard", "sheet.jpg"))
        if prj.board["auto"]: prj.log("  ! câu chưa đạo diễn, đang dùng cảnh cơ bản:", " ".join(prj.board["auto"]))
    elif st == "images":
        import capabilities as cp
        dump(prj.p("capabilities.json"), cp.scan()); lv = cp.level(prj.get("max_level")); prj.log("  LEVEL", lv)
        if lv == "D": raise RuntimeError("LEVEL D – BLOCKED: thiếu công cụ bắt buộc, xem capabilities.json")
        import assets; assets.build_images(prj)
    elif st == "video":
        import assets, motion_story; (motion_story.render if prj.mode == "motion" else assets.build_video)(prj); dump(prj.p("assets", "asset_stamp.json"), {f.name: sha(f) for f in sorted(prj.p("assets", "video").glob("SH*.mp4"))})
    elif st == "sound": import sound; prj.log("  ", sound.build(prj))
    elif st == "preview":
        import qc, render, subs; subs.build(prj); render.timeline(prj); prj.log("  ", render.render(prj, False)); q = qc.check(prj, False); prj.log("  QC preview:", q["overall"], q["summary"], *[f"{k}: {x['detail']}" for k, x in q["checks"].items() if x["result"] == "FAIL"])
    else:
        import qc, render; q = load(prj.p("qc", "qc_report.json")); hard = [k for k, x in q["checks"].items() if x["result"] == "FAIL" and k not in ("character_consistency", "subtitle_not_on_face", "shots_have_motion", "dialogue_audible")]
        if hard: raise RuntimeError(f"Preview hỏng {hard}: chưa render final")
        prj.log("  ", render.render(prj, True)); q = qc.check(prj, True); prj.log("  QC final:", q["overall"], q["summary"]); [prj.log("   FAIL", k, x["detail"]) for k, x in q["checks"].items() if x["result"] == "FAIL"]


def go(prj, until=None):
    for st in STAGES:
        if st == "final" and not CFG["AUTO_RENDER_FINAL"] and until != "final": break
        h = sha(*inputs(prj, st)); s = prj.state()["stages"].get(st, {})
        if s.get("status") == "done" and s.get("hash") == h and prj.p(OUT[st]).exists(): print(f"[{st}] đã xong, bỏ qua")
        else:
            prj.log(f"[{st}]"); t0 = time.time(); o = prj.p(OUT[st])
            if st in ("script", "bible", "storyboard") and o.exists(): (prj.p("logs") / f"{st}_{time.strftime('%Y%m%d_%H%M%S')}.json").write_bytes(o.read_bytes())      # bản cũ (có thể đã sửa tay) cất lại
            prj.mark(st, status="running", attempts=s.get("attempts", 0) + 1, error=None)
            try: stage(prj, st)
            except BaseException as e:
                prj.mark(st, status="failed", error=f"{type(e).__name__}: {e}"[:600]); open(prj.p("logs", "error.log"), "a", encoding="utf-8").write(traceback.format_exc()); prj.log(f"!! dừng ở [{st}]: {e}"); return 1
            prj.mark(st, status="done", hash=sha(*inputs(prj, st)), seconds=round(time.time() - t0, 1))
        if st == until: break
    return 0


def main():
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("audit"); sub.add_parser("setup"); r = sub.add_parser("run"); r.add_argument("script", nargs="+"); r.add_argument("--id"); r.add_argument("--series"); r.add_argument("--aspect", choices=["9:16", "16:9", "3:4", "1:1"]); r.add_argument("--max-level", choices=list("ABC")); r.add_argument("--mode", choices=["motion", "film"], default=CFG["mode"]); r.add_argument("--episode", default=""); r.add_argument("--bgm"); r.add_argument("--crf", type=int); r.add_argument("--until", choices=STAGES)
    e = sub.add_parser("resume"); e.add_argument("id"); e.add_argument("--until", choices=STAGES); s = sub.add_parser("status"); s.add_argument("id", nargs="?"); d = sub.add_parser("redo"); d.add_argument("id"); d.add_argument("shots", nargs="+"); d.add_argument("--seed", type=int); v = sub.add_parser("review"); v.add_argument("id"); v.add_argument("items", nargs="+"); v.add_argument("--note", default="")
    k = sub.add_parser("capcut", help="đưa phim đã duyệt vào project CapCut trống, tách lớp"); k.add_argument("id"); k.add_argument("project")
    a = ap.parse_args()
    if a.cmd == "setup": return setup()
    if VPY.exists() and Path(sys.executable).resolve() != VPY.resolve() and Path(sys.prefix).resolve() != (home() / ".venv").resolve(): return subprocess.run([str(VPY), __file__, *sys.argv[1:]]).returncode
    if a.cmd == "audit":
        import capabilities as cp
        for k, x in cp.scan().items(): print(f"{x['status']:<24}{k:<26}{x['detail']}")
        print("LEVEL cao nhất chạy được:", cp.level()); return
    if a.cmd == "run":
        import script_parser as sp
        rc = 0; todo = []; ep = {int(n) for n in a.episode.split(",") if n}
        for x in a.script:
            t, src = sp.read_source(x); E = sp.split_episodes(t); todo += [(e, src) for n, e in enumerate(E, 1) if not ep or n in ep]
            if len(E) > 1: print(f"File có {len(E)} kịch bản" + (f", làm số {sorted(ep)}" if ep else ""))
        if not todo: sys.exit("Không có kịch bản nào khớp --episode")
        for i, (t, src) in enumerate(todo, 1):
            base = a.id or slug((a.series + "-" if a.series else "") + sp.parse(t)["title"]); pid = base if len(todo) == 1 or not a.id else f"{base}-{i:02d}"; prj = Project(pid); old = prj.p("input", "script.txt")
            if old.exists() and old.read_text(encoding="utf-8") != t and not a.id: pid = f"{base}-{sha(t)[:4]}"; prj = Project(pid)                  # cùng tên, khác nội dung → dự án mới, không ghi đè
            o = {k: v for k, v in dict(mode=a.mode, aspect=a.aspect, max_level=a.max_level, bgm_style=a.bgm, crf=a.crf, series=a.series, source=src).items() if v is not None}; prj.make(t, {**prj.opt, **o}); print("Dự án:", prj.dir); rc |= go(prj, a.until)
        return rc
    if a.cmd == "status":
        for d in sorted(projects_root().glob("*/production_state.json")):
            if a.id in (None, d.parent.name): s = load(d)["stages"]; print(d.parent.name, " ".join(f"{k}={s.get(k, {}).get('status', '-')}" for k in STAGES))
        return
    prj = Project(a.id)
    if not prj.p("input", "script.txt").exists(): sys.exit(f"Không có dự án {a.id}")
    if a.cmd == "resume": return go(prj, a.until)
    if a.cmd == "capcut": import capcut; capcut.build(prj, a.project); return
    if a.cmd == "redo":
        b = prj.board; ids = {x["id"] for x in b["shots"]}
        if set(a.shots) - ids: sys.exit(f"Không có shot {set(a.shots) - ids}")
        for x in b["shots"]:
            if x["id"] in a.shots: x["seed"] = a.seed if a.seed is not None else x["seed"] + 5003
        dump(prj.p("storyboard", "storyboard.json"), b); return go(prj)
    f = prj.p("output", "final.mp4"); R = load(prj.p("qc", "review.json"), {}); it = R["items"] if R.get("video") == sha(f) else {}
    for x in a.items:
        k, _, val = x.partition("=")
        if val not in ("PASS", "FAIL"): sys.exit("Chỉ nhận PASS hoặc FAIL")
        it[k] = dict(result=val, detail="đã xem bằng mắt: " + a.note)
    dump(prj.p("qc", "review.json"), dict(video=sha(f), items=it)); import qc; q = qc.check(prj, True); print(q["overall"], q["summary"])


if __name__ == "__main__": sys.exit(main())
