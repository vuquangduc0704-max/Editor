"""Soát công cụ bằng cách CHẠY/ĐO thật, không tin tài liệu. Trạng thái: AVAILABLE / MISSING / NOT CONFIGURED / AUTHENTICATION REQUIRED / NOT SUPPORTED."""
import importlib.util as iu, os, platform, re, shutil, subprocess, sys
from pathlib import Path
import images, videogen
from common import CFG, REPO, FONTS, home, projects_root

KEYS = dict(fal="FAL_KEY", kling="KLING_API_KEY", runway="RUNWAY_API_KEY", heygen="HEYGEN_API_KEY", google_veo="GOOGLE_API_KEY", openai="OPENAI_API_KEY", minimax="MINIMAX_API_KEY", elevenlabs="ELEVENLABS_API_KEY", replicate="REPLICATE_API_TOKEN",
            pexels="PEXELS_API_KEY", pixabay="PIXABAY_API_KEY")


def _env():
    e = dict(os.environ); f = REPO / "OpenMontage" / ".env"
    if f.exists():
        for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(\S+)", l)
            if m: e.setdefault(m[1], m[2])
    return e


def _v(cmd):
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=40, encoding="utf-8", errors="replace"); return (r.stdout or r.stderr).strip().splitlines()[0][:110] if r.returncode == 0 else None
    except Exception: return None


def _stt():
    """Giải mã thử một đoạn lặng: có thư viện chưa chắc đã chạy (PyAV mới từng làm faster-whisper hỏng)."""
    try:
        import tempfile
        from faster_whisper import decode_audio
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.wav"; subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", "0.2", str(f)], check=True); decode_audio(str(f))
        return "AVAILABLE", "faster-whisper: mốc từng chữ + soát lời"
    except Exception as e: return "MISSING", f"faster-whisper không chạy: {type(e).__name__} {e}"[:110]


def scan():
    o = {}; put = lambda k, st, d="": o.__setitem__(k, dict(status=st, detail=d)); mod = lambda m: iu.find_spec(m) is not None
    for k in ("ffmpeg", "ffprobe"): v = _v([k, "-version"]); put(k, "AVAILABLE" if v else "MISSING", v or "winget install Gyan.FFmpeg")
    flt = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout if shutil.which("ffmpeg") else ""; miss = [x for x in ("ass", "rubberband", "minterpolate", "ebur128", "colorbalance") if f" {x} " not in flt]
    put("ffmpeg_filters", "MISSING" if miss else "AVAILABLE", "thiếu: " + ", ".join(miss) if miss else "ass, rubberband, minterpolate, ebur128, colorbalance"); put("python", "AVAILABLE", f"{platform.python_version()} {sys.executable}")
    for k, c in (("git", "git"), ("node", "node"), ("powershell", "powershell")): w = shutil.which(c); put(k, "AVAILABLE" if w else "MISSING", (w or ("chỉ cần cho Remotion/HyperFrames, skill này không dùng" if k == "node" else "")))
    g = _v(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]); put("gpu", "AVAILABLE" if g else "MISSING", g or ""); cuda = False
    if mod("torch"):
        import torch; cuda = torch.cuda.is_available()
    put("torch_cuda", "AVAILABLE" if cuda else "MISSING", "" if cuda else "drama.py setup")
    try:
        import ctypes
        class M(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("p", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "tauvwxy"]
        m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); ram = m.t / 2 ** 30
    except Exception: ram = 0
    put("ram", "AVAILABLE" if ram >= 30 else "NOT SUPPORTED", f"{ram:.0f} GB (AI video cần ≥ 32 GB)"); root = projects_root(); free = lambda p: shutil.disk_usage(Path(p).anchor).free / 2 ** 30; put("disk", "AVAILABLE" if free(root) > 5 else "NOT SUPPORTED", f"dự án {Path(root).anchor} còn {free(root):.0f} GB, model {home().anchor} còn {free(home()):.0f} GB")
    put("image_generation_local", "AVAILABLE" if cuda and images.installed() else "MISSING", images.BASE); put("video_generation_local", "AVAILABLE" if cuda and ram >= 30 and videogen.installed() else "MISSING", videogen.REPO_ID)
    from faces import models; put("face_consistency_check", "AVAILABLE" if all(models()) else "MISSING", "YuNet + SFace")
    put("tts_vi", ("AVAILABLE" if CFG["ALLOW_CLOUD_TTS"] else "NOT CONFIGURED") if mod("edge_tts") else "MISSING", "edge-tts HoaiMy + NamMinh (cần mạng; gửi lời thoại lên Microsoft)"); put("speech_to_text", *_stt())
    put("lip_sync", "MISSING", "chưa có engine: giấu miệng người nói bằng góc máy"); put("docx_parser", "AVAILABLE", "có sẵn (zip + XML)"); put("fonts_vi", "AVAILABLE" if list(FONTS.glob("BeVietnamPro-*.ttf")) else "MISSING", str(FONTS))
    e = _env(); put("openmontage", "AVAILABLE" if (REPO / "OpenMontage" / "tools").exists() else "MISSING", "có mã nguồn; công cụ trả phí bên trong cần API key")
    for k, n in KEYS.items(): put("api_" + k, "NOT CONFIGURED" if e.get(n) else "AUTHENTICATION REQUIRED", (f"có {n} nhưng skill không tự gọi dịch vụ trả phí" if e.get(n) else f"chưa có {n}"))
    return o


_C = None
def level(cap="A"):
    global _C; _C = _C or scan(); ok = lambda *k: all(_C[x]["status"] == "AVAILABLE" for x in k)
    if not ok("ffmpeg", "ffprobe", "ffmpeg_filters", "tts_vi", "fonts_vi"): return "D"
    best = "A" if ok("image_generation_local", "video_generation_local", "face_consistency_check") else "B" if ok("image_generation_local", "face_consistency_check") else "C"; return max(best, cap)
