"""Phần dùng chung: cấu hình, thư mục dự án, trạng thái từng giai đoạn (resume), gọi FFmpeg."""
import hashlib, json, os, re, subprocess, sys, time, unicodedata
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
FONTS = SKILL.parent / "video-giai-thich" / "assets" / "fonts"
sys.path += [str(SKILL.parent / "video-giai-thich" / "scripts"), str(SKILL.parent / "am-thanh-mc" / "scripts")]
CFG = json.loads((SKILL / "config.json").read_text(encoding="utf-8"))
SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080), "3:4": (1080, 1440), "1:1": (1080, 1080)}
SUB = ["input", "script", "characters", "storyboard", "assets/images", "assets/video", "assets/voices", "assets/music", "assets/sfx",
       "timeline", "subtitles", "preview", "output", "logs", "qc"]


def home():
    """Nơi đặt môi trường Python + model AI: biến DRAMA_HOME, hoặc ứng viên đầu tiên có ổ đĩa trong config."""
    if os.environ.get("DRAMA_HOME"): return Path(os.environ["DRAMA_HOME"])
    c = [Path(os.path.expandvars(p)) for p in CFG["home"]]
    return next((p for p in c if p.exists()), next(p for p in c if Path(p.anchor).exists()))


def hf_cache(): return str(home() / "models" / "hf" / "hub")


def projects_root():
    """Biến DRAMA_PROJECTS → config "projects" (ổ đĩa có thật) → projects/drama trong repo."""
    if os.environ.get("DRAMA_PROJECTS"): return Path(os.environ["DRAMA_PROJECTS"])
    p = Path(CFG.get("projects") or "?"); return p if p.drive and Path(p.drive + "/").exists() else REPO / "projects" / "drama"


def load(p, default=None):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else default


def dump(p, d):
    """Ghi qua file tạm rồi đổi tên: bị ngắt giữa chừng không để lại JSON hỏng."""
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_name(p.name + ".tmp")
    t.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(t, p)


def sha(*a):
    h = hashlib.sha256()
    for x in a:
        if isinstance(x, Path): h.update(x.read_bytes() if x.exists() else b"-")
        else: h.update(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8"))
    return h.hexdigest()[:16]


def slug(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c)).lower()).strip("-")[:48] or "drama"


def run(cmd, **k):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
    if r.returncode: raise RuntimeError(f"{Path(str(cmd[0])).name} lỗi {r.returncode}: {(r.stderr or r.stdout)[-900:]}")
    return r


def ff(*a, stdin_bytes=None):
    c = ["ffmpeg", "-hide_banner", "-v", "error", "-y", *a]
    if stdin_bytes is None: return run(c)
    r = subprocess.run([str(x) for x in c], input=stdin_bytes, capture_output=True)
    if r.returncode: raise RuntimeError("ffmpeg lỗi: " + r.stderr.decode("utf-8", "replace")[-900:])


def duration(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())


class Project:
    def __init__(self, pid):
        self.id = pid; self.dir = projects_root() / pid
        self.opt = load(self.dir / "input" / "options.json", {})
        self.W, self.H = SIZES[self.get("aspect")]

    mode = property(lambda s: s.opt.get("mode", "film"))      # dự án cũ không ghi mode = phim AI
    def get(self, k): return self.opt.get(k, CFG[k])
    def p(self, *a): return self.dir.joinpath(*a)
    def rel(self, f): return Path(f).resolve().relative_to(self.dir.resolve()).as_posix()

    def make(self, text, opt):
        for s in SUB: self.p(s).mkdir(parents=True, exist_ok=True)
        self.p("input", "script.txt").write_text(text, encoding="utf-8"); dump(self.p("input", "options.json"), opt)
        self.opt = opt; self.W, self.H = SIZES[self.get("aspect")]

    script = property(lambda s: load(s.p("script", "structured_script.json")))
    bible = property(lambda s: load(s.p("characters", "character_bible.json")))
    voice = property(lambda s: load(s.p("assets", "voices", "voice.json")))
    board = property(lambda s: load(s.p("storyboard", "storyboard.json")))
    timeline = property(lambda s: load(s.p("timeline", "timeline.json")))

    def log(self, *a):
        m = " ".join(str(x) for x in a); print(m, flush=True)
        with open(self.p("logs", "run.log"), "a", encoding="utf-8") as f: f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + m + "\n")

    # --- checkpoint
    def state(self): return load(self.p("production_state.json"), {"project": self.id, "stages": {}})

    def mark(self, stage, **k):
        s = self.state(); s["stages"].setdefault(stage, {}).update(k, at=time.strftime("%Y-%m-%dT%H:%M:%S"))
        dump(self.p("production_state.json"), s)

    # --- sổ tư liệu
    def manifest(self, f, **k):
        mf = self.p("asset_manifest.json"); m = load(mf, {"assets": []}); r = self.rel(f)
        m["assets"] = [a for a in m["assets"] if a["file"] != r] + [{"file": r, **k}]
        m["assets"].sort(key=lambda a: a["file"]); dump(mf, m)
