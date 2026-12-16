"""Phim đã duyệt → project CapCut (người dùng tạo sẵn, đang TRỐNG), tách lớp để chỉnh tay: từng cảnh sạch chữ · chữ kết · từng câu phụ đề · từng câu thoại · hiệu ứng · nền phòng · nhạc.
Các lớp tiếng cộng lại đúng bằng bản đã duyệt. Cần CapCut MCP đã đăng ký trong Claude Code; CapCut phải đang tắt."""
import json, re, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from common import Project, dump, ff, load, run
import motion_story as ms

PRO = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16"]


def mcp():
    cfg = json.loads((Path.home() / ".claude.json").read_text(encoding="utf-8")); cmd = next((s["capcut"]["command"] for s in [cfg.get("mcpServers", {}), *(p.get("mcpServers", {}) for p in cfg.get("projects", {}).values())] if "capcut" in s), None)
    if not cmd: raise RuntimeError("Chưa đăng ký CapCut MCP trong Claude Code")
    sys.path.insert(0, str(Path(cmd).parent.parent.parent / "src")); from capcut_mcp import edits; from capcut_mcp.draft import Draft; return edits, Draft


def card_layer(pid, part, i0, i1, out):
    """Vẽ thẻ kết: part = bg (hình, không chữ) | msg | ask (chữ, nền trong suốt)."""
    prj = Project(pid); S = prj.board["shots"]; i = len(S) - 1; S[i]["p"]["part"] = part; X = ms.Ctx(prj); a, s, c = ms._surface(prj); fps = prj.get("fps"); n = S[i]["frames"]; al = part != "bg"
    if al: S[i]["fx"] = []
    vf = f"fade=t=out:st={(n / fps) - .4 - i0 / fps:.3f}:d=0.4" + (":alpha=1" if al else "") if i1 == n else "null"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{prj.W}x{prj.H}", "-r", str(fps), "-i", "-", "-vf", ("unpremultiply=inplace=1," if al else "") + vf + ",scale=out_color_matrix=bt709", *(PRO if al else ["-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p"]), out], stdin=subprocess.PIPE)
    for k in range(i0, i1): c.clear(0 if al else 0xFF000000); (ms.draw(c, X, S[i], k / fps) if al else ms.frame(c, X, S, i, k / fps)); s.flushAndSubmit(); p.stdin.write(a.tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError("ffmpeg lỗi: " + out)


def sub_layer(pid, k, i0, i1, out):
    """Một câu phụ đề thành MOV trong suốt, đúng chỗ, đúng cỡ như bản duyệt."""
    import numpy as np
    prj = Project(pid); fps = prj.get("fps"); t = (i0 + i1) / 2 / fps; R = []                      # phụ đề đứng yên: in lên nền đen + nền trắng rồi suy ra độ trong (ass:alpha=1 của FFmpeg cho độ trong sai)
    for col in ("black", "white"):
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={col}:s={prj.W}x{prj.H}:r={fps},format=yuv444p", "-vf", f"setpts=PTS+{t:.5f}/TB,ass=subtitles/subtitles.ass:fontsdir=subtitles/fonts,format=rgb24", "-frames:v", "1", "-f", "rawvideo", "-"], cwd=prj.dir, capture_output=True)
        if r.returncode: raise RuntimeError(r.stderr.decode("utf-8", "replace")[-500:])
        R.append(np.frombuffer(r.stdout, np.uint8).reshape(prj.H, prj.W, 3).astype(np.float32))
    al = np.clip(1 - (R[1] - R[0]).mean(2) / 255, 0, 1); al[al < .012] = 0; rgb = np.where(al[..., None] > 0, R[0] / np.maximum(al, .012)[..., None], 0).clip(0, 255); x = np.dstack([rgb, al * 255]).round().astype(np.uint8).tobytes()
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{prj.W}x{prj.H}", "-r", str(fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709", *PRO, out], stdin=subprocess.PIPE); [q.stdin.write(x) for _ in range(i1 - i0)]; q.stdin.close()
    if q.wait(): raise RuntimeError("ffmpeg lỗi: " + out)


def build(prj, name):
    edits, Draft = mcp(); d = Draft.open(name); data = d.data
    if any(t.get("segments") for t in data["tracks"]): raise RuntimeError(f"Project “{name}” đã có nội dung: dừng, không ghi đè")
    if not prj.p("output", "final.mp4").exists(): raise RuntimeError("Chưa có bản final đã duyệt")
    b = prj.board; S = b["shots"]; fps = prj.get("fps"); C = prj.p("capcut"); C.mkdir(exist_ok=True); cue = load(prj.p("subtitles", "cues.json")); fr = lambda t: round(t * fps); pid = prj.id; L = S[-1]; card = L["kind"] == "card"; n = L["frames"]; ask = L["p"].get("ask_at") if card else None
    slug = lambda s: "_".join(re.findall(r"\w+", s))[:40]; hinh, chu, sub, jobs = [], [], [], []
    for i, h in enumerate(S, 1):
        f = C / f"canh_{i:02d}_{h['kind']}.mp4"; hinh.append((f, fr(h["start"]), h["frames"]))
        if not (card and h is L): shutil.copy2(prj.p("assets", "video", f"{h['id']}.mp4"), f)
    if card:
        jobs.append((card_layer, pid, "bg", 0, n, str(hinh[-1][0]))); q = fr(ask) if ask and ask < 900 else n; s0 = fr(L["start"])
        if L["p"].get("message"): f = C / "chu_ket_thong_diep.mov"; jobs.append((card_layer, pid, "msg", 0, q, str(f))); chu.append((f, s0, q))
        if q < n: f = C / "chu_ket_cau_hoi.mov"; jobs.append((card_layer, pid, "ask", q, n, str(f))); chu.append((f, s0 + q, n - q))
    for k, c in enumerate(cue, 1): i0, i1 = fr(c["start"]), fr(c["end"]); f = C / f"phu_de_{k:02d}_{slug(' '.join(c['lines']))}.mov"; jobs.append((sub_layer, pid, k, i0, i1, str(f))); sub.append((f, i0, i1 - i0))
    with ProcessPoolExecutor(8) as ex: [j.result() for j in [ex.submit(*x) for x in jobs]]
    data["tracks"] = []; data["canvas_config"] = dict(data.get("canvas_config") or {}, width=prj.W, height=prj.H, ratio="original"); data["fps"] = float(fps)

    def track(kind, ten): data["tracks"].append(dict(attribute=0, flag=0, id=edits.guid(), is_default_name=False, name=ten, segments=[], type=kind)); return len(data["tracks"]) - 1
    for ten, ds in (("HÌNH (từng cảnh, không chữ)", hinh), ("CHỮ KẾT", chu), ("PHỤ ĐỀ", sub)):
        if ds: tr = track("video", ten); [edits.add_clip(data, str(f), start=a / fps, duration=m / fps, source_start=0.0, track_index=tr, volume=0.0) for f, a, m in ds]
    G = {c["id"]: c["gender"] for c in prj.bible["characters"]}; P = {k: C / f"{k}.wav" for k in ("giong_nam", "giong_nu", "thuyet_minh", "hieu_ung", "nen_phong", "nhac")}
    for k, f in zip(P, ("A1_nam", "A2_nu", "A3_dan", "A6_hieu_ung", "A4_phong", "A7_nhac")): shutil.copy2(prj.p("timeline", f"{f}.wav"), P[k])
    for ten, k, ok in (("GIỌNG NỮ", "giong_nu", lambda q: G.get(q) == "female"), ("GIỌNG NAM", "giong_nam", lambda q: G.get(q) == "male"), ("THUYẾT MINH", "thuyet_minh", lambda q: q == "NARRATOR")):
        ds = [q for q in b["dialogue"] if ok(q["character"])]
        if ds: tr = track("audio", ten); [edits.add_clip(data, str(P[k]), start=max(0, fr(q["start"]) - 1) / fps, duration=(fr(q["end"]) + 2 - max(0, fr(q["start"]) - 1)) / fps, source_start=max(0, fr(q["start"]) - 1) / fps, track_index=tr) for q in ds]
        else: P[k].unlink()
    for ten, k in (("HIỆU ỨNG", "hieu_ung"), ("NỀN PHÒNG", "nen_phong"), ("NHẠC", "nhac")): edits.add_clip(data, str(P[k]), start=0.0, duration=fr(b["total"]) / fps, track_index=track("audio", ten))
    out = d.save()["saved"]; miss = [m["path"] for g in ("videos", "audios") for m in data["materials"][g] if not Path(m["path"]).exists()]
    prj.log("  CapCut:", out); [prj.log("   ", t["type"], t["name"], len(t["segments"])) for t in data["tracks"]]; prj.log("   thiếu file:", miss or "không"); return check(prj, name)


def check(prj, name):
    """Ghép lại mọi track như CapCut rồi so với bản đã duyệt: hình (12 thời điểm) + tổng tiếng."""
    import numpy as np, tron_nhac as tn
    _, Draft = mcp(); D = Draft.open(name).data; M = {m["id"]: m["path"] for g in ("videos", "audios") for m in D["materials"][g]}; fps = prj.get("fps"); W, H = prj.W, prj.H; worst = 0; N = round(prj.board["total"] * fps)

    def img(p, t, al): r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t - .004):.4f}", "-i", p, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba" if al else "rgb24", "-"], capture_output=True).stdout; return np.frombuffer(r, np.uint8).reshape(H, W, -1).astype(np.float32)
    for f in [round(N * (i + .5) / 14) for i in range(14)]:
        z = None
        for tr in D["tracks"]:
            for s in tr["segments"] if tr["type"] == "video" else []:
                a, m = (round(s["target_timerange"][k] * fps / 1e6) for k in ("start", "duration"))
                if a <= f < a + m: x = img(M[s["material_id"]], (f - a) / fps, z is not None); z = x if z is None else z * (1 - x[..., 3:] / 255) + x[..., :3] * x[..., 3:] / 255
        e = (np.abs(z - img(str(prj.p("output", "final.mp4")), f / fps, False)).mean(2) > 40).mean(); worst = max(worst, e)
    y = np.zeros((int(prj.board["total"] * tn.SR) + tn.SR, 2))
    for tr in D["tracks"]:
        for s in tr["segments"] if tr["type"] == "audio" else []:
            x = tn.load(M[s["material_id"]]); a, m, q = (round(v * tn.SR / 1e6) for v in (s["target_timerange"]["start"], s["target_timerange"]["duration"], s["source_timerange"]["start"])); x = x[q:q + m]; y[a:a + len(x)] += x
    mix = tn.load(prj.p("timeline", "mix.wav")); y = y[: len(mix)]; d = 10 * np.log10(((y - mix[: len(y)]) ** 2).mean() / (mix ** 2).mean() + 1e-12); r = dict(hinh_lech_toi_da=f"{worst:.4%}", tieng_lech_dB=round(float(d), 1), LUFS=round(float(tn.integrated(y)), 1), dinh=round(float(20 * np.log10(np.abs(y).max())), 1)); prj.log("   soát so với bản duyệt:", r); return r
