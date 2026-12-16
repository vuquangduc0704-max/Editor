"""Timeline → từng đoạn đã chỉnh màu (có kho) → ghép, in phụ đề, trộn tiếng → preview / final."""
import subprocess
import cv2, numpy as np
from common import CFG, FONTS, dump, duration, ff, load, sha

GRADE = dict(none="null", normal="eq=contrast=1.03:saturation=0.98", conflict="colorbalance=rs=-0.02:bs=0.035:bh=0.01,eq=contrast=1.05:saturation=0.86",
             climax="colorbalance=rs=-0.015:bs=0.03,eq=contrast=1.06:saturation=0.84,vignette=angle=PI/5.2", warm="colorbalance=rm=0.015:rh=0.035:bh=-0.035,eq=contrast=0.99:saturation=1.0")
TONE = dict(hook="normal", establish="normal", conflict="conflict", escalation="conflict", climax="climax", realization="normal", resolution="warm", ending="warm")


def timeline(prj):
    b = prj.board; lv = load(prj.p("assets", "levels.json")); fps = prj.get("fps"); luma = {}
    for s in b["shots"]:
        im = cv2.imread(str(prj.p("assets", "images", f"{s['id']}.png"))); luma[s["id"]] = float(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).mean())
    med = {sc: float(np.median([luma[s["id"]] for s in b["shots"] if s["scene"] == sc])) for sc in {s["scene"] for s in b["shots"]}}; clips = []
    for s in b["shots"]:
        g = float(np.clip((med[s["scene"]] / max(8, luma[s["id"]])) ** .35, .9, 1.14))      # kéo độ sáng về gần nhau trong cùng cảnh, không ép bằng nhau
        clips.append(dict(shot=s["id"], src=lv["files"][s["id"]], start=s["start"], end=s["end"], frames=s["frames"], grade="none" if lv.get("mode") == "motion" else TONE[s["beat"]], gamma=1.0 if lv.get("mode") == "motion" else round(g, 3), level=lv["per_shot"][s["id"]], transition=s["transition"]))
    for a, c in zip(clips, clips[1:]): assert abs(a["end"] - c["start"]) < 1e-6, "timeline hở"
    dump(prj.p("timeline", "timeline.json"), dict(fps=fps, size=[prj.W, prj.H], total=b["total"], frames=sum(c["frames"] for c in clips), video=clips, audio=[f"timeline/{x}.wav" for x in ("A1_nam", "A2_nu", "A3_dan", "A4_phong", "A5_khong_gian", "A6_hieu_ung", "A7_nhac")],
                                                   mix="timeline/mix.wav", subtitles="subtitles/subtitles.ass", dialogue=b["dialogue"]))


def segment(prj, c, fps):
    src = prj.p(c["src"]); out = prj.p("timeline", "seg", f"{c['shot']}.mp4"); key = sha(src, c["frames"], c["grade"], c["gamma"], CFG["video"]["skip"], prj.W, prj.H, fps, GRADE[c["grade"]]); side = out.with_suffix(".json")
    if out.exists() and (load(side, {}) or {}).get("key") == key: return out
    out.parent.mkdir(exist_ok=True); need = c["frames"] / fps; cut = CFG["video"]["skip"] / CFG["video"]["fps"] if c["level"] == "A" else 0; k = max(1.0, (need + .04) / (duration(src) - cut))      # bỏ vài khung đầu: AI video nhảy tương phản ngay sau ảnh khoá
    f = f"trim=start={cut:.4f},setpts={k:.4f}*(PTS-STARTPTS)," + (f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if c["level"] == "A" else f"fps={fps},")
    f += f"scale={prj.W}:{prj.H}:force_original_aspect_ratio=increase:flags=lanczos,crop={prj.W}:{prj.H}," + ("unsharp=5:5:0.45:5:5:0," if c["level"] == "A" else "") + f"{GRADE[c['grade']]},eq=gamma={c['gamma']},tpad=stop_mode=clone:stop_duration=1,format=yuv420p"
    ff("-i", src, "-vf", f, "-frames:v", c["frames"], "-r", fps, "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-video_track_timescale", "30000", out); dump(side, dict(key=key)); return out


def render(prj, final):
    t = prj.timeline; fps = t["fps"]; segs = [segment(prj, c, fps) for c in t["video"]]; lst = prj.p("timeline", "concat.txt"); lst.write_text("".join(f"file 'seg/{s.name}'\n" for s in segs), encoding="utf-8")
    fonts = prj.p("subtitles", "fonts"); fonts.mkdir(exist_ok=True)
    for f in FONTS.glob("BeVietnamPro-*.ttf"):
        if not (fonts / f.name).exists(): (fonts / f.name).write_bytes(f.read_bytes())
    vf = f"ass=subtitles/subtitles.ass:fontsdir=subtitles/fonts,fade=t=out:st={t['total'] - .4:.3f}:d=0.4"; out = prj.p("output", "final.mp4") if final else prj.p("preview", "preview.mp4"); tmp = out.with_name("_" + out.name)
    if not final: vf += f",scale={prj.W // 2}:{prj.H // 2}"
    c = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "timeline/concat.txt", "-i", "timeline/mix.wav", "-vf", vf, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow" if final else "veryfast", "-crf", str(prj.get("crf") if final else 26),
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(fps), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{t['total']:.4f}", "-movflags", "+faststart", str(tmp)]
    r = subprocess.run(c, cwd=prj.dir, capture_output=True, text=True, encoding="utf-8", errors="replace")      # cwd = dự án: tránh dấu ':' của ổ đĩa trong bộ lọc ass
    if r.returncode: raise RuntimeError("render lỗi: " + r.stderr[-900:])
    tmp.replace(out); return out
