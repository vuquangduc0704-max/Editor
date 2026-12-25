"""Hậu kỳ trên hình đã dựng: hiệu ứng trước/sau sản phẩm, cú va theo phách, chuyển cảnh vụt nhoè, quầng sáng. python hau_ky.py hk.json --ra x.mp4 [--xem 1,4.2,8.3]
hk.json: {"vao":"ghep.mp4","mat_na":[{"file":"A_mat.mov","t0":0}],"quang":0.5,"toi_goc":0.25,
  "va":[{"t":4.14,"manh":1,"loe":0.8}],          cú va: chớp + rung + giật zoom + tách màu, tắt dần ~0,4 s
  "vut":[{"t":6.21,"huong":1,"doc":false}],      vụt nhoè qua mối cắt ở t (khung trước trượt đi, khung sau trượt tới)
  "fx":[{"kieu":"khoi","lop":"sau",…}]}           mọi kiểu của hieu_ung.py; "lop":"sau" = nằm SAU sản phẩm (cần mat_na: skill 3d-* thêm --mat-na)
Chữ/nhãn KHÔNG đưa vào đây: chồng sau để chữ không bị rung, nhoè. File ra không có tiếng."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
import hieu_ung as HU
from lop2d import *
_S = {}
def _nap(s): cv2.setNumThreads(1); _S.update(s)
def mot(viec):
    i, raw, mraw = viec; s = _S; W, H, t = s["W"], s["H"], i / s["fps"]; o = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    m = cv2.resize(np.frombuffer(mraw, np.uint8).reshape(s["mh"], s["mw"]), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)[..., None] / 255 if mraw else None
    sp = dict(W=W, H=H, dai=s["dai"]); sau = [e for e in s.get("fx", []) if e.get("lop") == "sau"]; truoc = [e for e in s.get("fx", []) if e.get("lop") != "sau"]
    if sau and m is not None: k = HU.ve({**sp, "fx": sau}, t) * (1 - m); o = o * (1 - k[..., 3:] * (k[..., 3:] > 0) * .55) + k[..., :3]     # khói/sáng phía sau: vừa che nhẹ vừa phát sáng
    if s.get("quang"): b = np.clip(o - .74, 0, 1) * 2.2; o = o + nhoe(b, (6, 24, 80), (.55, .45, .35)) * s["quang"] * np.clip(1 - o, 0, 1)      # quầng chỉ lan ra vùng tối hơn, không làm cháy chi tiết trong vùng sáng
    if truoc: k = HU.ve({**sp, "fx": truoc}, t); o = o * (1 - np.clip(k[..., 3:], 0, 1)) + k[..., :3] if any(e["kieu"] == "khoi" for e in truoc) else o + k[..., :3] * (1 - .85 * np.clip(o, 0, 1))
    dx = dy = 0.; z = 1.; tm = loe = 0.
    for e in s.get("va", []):
        q = t - e["t"] + .5 / s["fps"]
        if 0 <= q < .7: g = e.get("manh", 1) * math.exp(-q * 7); dx += 20 * g * math.sin(q * 71 + 1); dy += 15 * g * math.sin(q * 93 + 2); z += .055 * g; tm += 9 * g; loe += e.get("loe", .7) * math.exp(-q * 13)
    nh = 0; doc = False
    for e in s.get("vut", []):
        q = t - e["t"] + .5 / s["fps"]; h = e.get("huong", 1); A = .15; B = .24
        if -A <= q < 0: u = (q + A) / A; d = -h * W * .42 * u**2.4; nh = max(nh, W * .30 * u**1.6)
        elif 0 <= q < B: u = q / B; d = h * W * .30 * (1 - u)**3; nh = max(nh, W * .26 * (1 - u)**2.6)
        else: continue
        doc = e.get("doc", False); dy, dx = (dy + d * H / W, dx) if doc else (dy, dx + d)
    if abs(dx) + abs(dy) > .05 or z != 1: o = cv2.warpAffine(o, np.float32([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2 + dy]]), (W, H), flags=cv2.INTER_CUBIC if nh < 4 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if nh > 3: n = int(nh * (H / W if doc else 1)); o = cv2.blur(o, (1, n) if doc else (n, 1)); o = cv2.blur(o, (1, n // 3 + 1) if doc else (n // 3 + 1, 1))
    if tm > .6: q = int(round(tm)); o[..., 0] = np.roll(o[..., 0], q, 1); o[..., 2] = np.roll(o[..., 2], -q, 1)
    if loe > .01: o = o + loe * np.array([.95, .97, 1.], np.float32) * (.35 + .65 * np.clip(o * 1.6, 0, 1))
    if s.get("toi_goc"): o = o * s["_goc"]
    o = np.where(o > .8, .8 + .2 * np.tanh((o - .8) / .2), o)      # gập vùng cháy cho mềm
    return (np.clip(o, 0, 1) * 255 + .5 + s["_ro"]).clip(0, 255).astype(np.uint8).tobytes()
def ong_doc(f, vf, n): return subprocess.Popen(["ffmpeg", "-v", "fatal", "-i", str(f), "-vf", vf, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "gray" if "alphaextract" in vf else "rgb24", "-"], stdout=subprocess.PIPE)
def main():
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("spec"); a.add_argument("--ra", required=True); a.add_argument("--xem"); a = a.parse_args(); s = json.loads(Path(a.spec).read_text(encoding="utf-8-sig"))
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,avg_frame_rate,nb_read_packets", "-of", "json", s["vao"]], capture_output=True, text=True, check=True).stdout)["streams"][0]
    p, q = map(int, d["avg_frame_rate"].split("/")); W, H, n, fps = d["width"], d["height"], int(d["nb_read_packets"]), p / q; s.update(W=W, H=H, fps=fps, dai=n / fps, mw=W // 2, mh=H // 2); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - W / 2) / W, (y - H / 2) / H) * 1.42
    s["_goc"] = (1 - s.get("toi_goc", 0) * np.clip((r - .45) / .55, 0, 1)**2)[..., None]; s["_ro"] = (np.random.default_rng(3).random((H, W, 1)).astype(np.float32) - .5) * .9      # khử sọc chuyển sắc vùng tối (dưới 1 mức sáng, không phải grain)
    chi = sorted({min(n - 1, round(float(v) * fps)) for v in a.xem.split(",")}) if a.xem else None
    def viec():
        v = ong_doc(s["vao"], f"scale={W}:{H}", n); ms = [(round(e.get("t0", 0) * fps), ong_doc(e["file"], f"alphaextract,scale={s['mw']}:{s['mh']}", n)) for e in s.get("mat_na", [])]
        for i in range(n):
            raw = v.stdout.read(W * H * 3); mr = b""
            for f0, o in ms:
                if i >= f0: mr = o.stdout.read(s["mw"] * s["mh"]) or mr
            if len(raw) < W * H * 3: break
            if chi is None or i in chi: yield i, raw, mr if len(mr) == s["mw"] * s["mh"] else b""
            if chi and i >= chi[-1]: break
        for o in [v, *(o for _, o in ms)]: o.kill(); o.wait()
    with get_context("spawn").Pool(so_luong(), _nap, (s,)) as pool:
        if chi:
            ds = [np.frombuffer(b, np.uint8).reshape(H, W, 3) for b in pool.imap(mot, viec())]; w, h = 800, round(800 * H / W); im = Image.new("RGB", (w * 3, h * -(-len(ds) // 3)))
            for j, f in enumerate(ds): im.paste(Image.fromarray(f).resize((w, h)), (j % 3 * w, j // 3 * h))
            ra = Path(a.ra).with_suffix(".jpg"); im.save(ra, quality=92); print("ẢNH SOÁT:", ra); return
        e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(d["avg_frame_rate"]), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-pix_fmt", "yuv420p", a.ra], stdin=subprocess.PIPE); dem = 0
        for b in pool.imap(mot, viec()): e.stdin.write(b); dem += 1
        e.stdin.close()
        if e.wait() or dem != n: raise SystemExit(f"Hậu kỳ lỗi: {dem}/{n} khung")
    print(f"RA: {a.ra} ({n} khung, {W}x{H})")
if __name__ == "__main__": main()
