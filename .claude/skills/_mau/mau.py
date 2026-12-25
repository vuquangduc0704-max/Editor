"""Bộ máy màu dùng chung cho 9 skill màu. Mọi chỉnh sửa là một CÔNG THỨC (json) → tính bằng số thực → nướng thành LUT .cube → ffmpeg áp lên clip.
Công thức (mọi khoá đều tuỳ chọn, chạy đúng thứ tự này; nhiều bước → danh sách công thức):
 log {profile, gamut, ev} | lut "file.cube" | wb [r,g,b] nhân tuyến tính | ev | cong [[x,y]…] đường cong RGB, giu_mau 0..1 = chạy theo độ sáng, không làm đậm màu | tuong_phan, truc
 toi/giua/sang [r,g,b] cộng nhẹ theo vùng | tach_tong {toi,giua,sang:[a,b]} OKLab | giu_da 0..1 | bao_hoa | rung
 mau [{hue,rong,sat_max,xoay,bao_hoa,sang}] theo dải màu | vung {hue,rong,sat_min,sang_min,sang_max} chỉ áp trong dải | manh 0..1"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np, cv2
DAY = Path(__file__).resolve().parent; SKILLS = DAY.parent
sys.path.insert(0, str(DAY)); import nen_log
DMIN, DMAX = 0.0, 1.10                                    # phủ vùng siêu trắng 100–109 % của Sony. MIN phải = 0: lut3d của ffmpeg bỏ qua DOMAIN_MIN (thử 25/12/2026: hình tối đi 8 %)
W709 = np.array([.2126, .7152, .0722])
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")

# ------------------------------------------------------------ không gian màu
_M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
_M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .4072426305, -.4328050]])
_M1i, _M2i = np.linalg.inv(_M1), np.linalg.inv(_M2)
def lin(c): return np.sign(c) * np.abs(c) ** 2.4
def ma(l): return np.sign(l) * np.abs(l) ** (1 / 2.4)
def oklab(c): return np.cbrt(lin(np.asarray(c, np.float64)) @ _M1.T) @ _M2.T
def tu_oklab(o): return ma((o @ _M2i.T) ** 3 @ _M1i.T)
def luma(c): return np.asarray(c) @ W709
def muot(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def dai_hue(h, tam, rong):                                 # h, tam, rong: độ. 1 ở trong ±rong/2, tan về 0 ở ±rong
    d = np.abs((h - tam + 180) % 360 - 180); return 1 - muot(d, rong / 2, rong)
def goc_da(c):                                             # góc trên vectorscope (Cb, Cr); đường tông da = 123°
    y = luma(c); return np.degrees(np.arctan2((c[..., 0] - y) / 1.5748, (c[..., 2] - y) / 1.8556)) % 360
def mat_na_da(c):
    o = oklab(np.clip(c, 0, 1)); C = np.hypot(o[..., 1], o[..., 2])
    return dai_hue(np.degrees(np.arctan2(o[..., 2], o[..., 1])), 52, 34) * muot(C, .015, .035) * (1 - muot(C, .15, .20)) * muot(o[..., 0], .25, .38)

def pchip(px, py, x):
    px, py = np.asarray(px, float), np.asarray(py, float); h = np.diff(px); d = np.diff(py) / h; m = np.zeros_like(px)
    for i in range(1, len(px) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    m[0], m[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(px, x) - 1, 0, len(h) - 1); t = (x - px[i]) / h[i]; t2, t3 = t * t, t ** 3
    y = (2*t3 - 3*t2 + 1) * py[i] + (t3 - 2*t2 + t) * h[i] * m[i] + (3*t2 - 2*t3) * py[i+1] + (t3 - t2) * h[i] * m[i+1]
    return np.where(x < px[0], py[0] + (x - px[0]) * m[0], np.where(x > px[-1], py[-1] + (x - px[-1]) * m[-1], y))

def vao_gamut(c):                                          # màu vượt 0..1: giảm bão hoà về xám cùng độ sáng thay vì cắt từng kênh
    y = luma(np.clip(c, 0, 1))[..., None]; d = c - y     # đo trên màu đã kẹp: xanh dương thuần vượt gamut có luma âm, lấy thẳng sẽ hoá đen
    with np.errstate(divide="ignore", invalid="ignore"):
        k = np.where(d > 0, (1 - y) / d, np.where(d < 0, -y / d, np.inf)).min(-1, keepdims=True)
    return y + d * np.clip(k, 0, 1)

# ------------------------------------------------------------ áp công thức
KHOA = {"giu_mau", "log", "lut", "wb", "ev", "vai", "cong", "tuong_phan", "truc", "toi", "giua", "sang", "tach_tong", "giu_da", "bao_hoa", "rung", "mau", "vung", "manh", "ten", "ghi_chu", "do"}
def ap(ct, c, day_du=False):
    if isinstance(ct, (list, tuple)):
        for x in ct: c = ap(x, c, day_du); day_du = False
        return c
    la = set(ct) - KHOA
    if la: raise SystemExit(f"Công thức có khoá lạ: {sorted(la)}")
    c = np.asarray(c, np.float64)
    if "log" in ct: g = ct["log"]; c = nen_log.sang_709(c, g["profile"], g.get("gamut"), g.get("ev", 0), day_du)
    goc = c; da = mat_na_da(goc) * ct.get("giu_da", 0) if ct.get("giu_da") else 0
    if ct.get("lut"): c = ap_lut(doc_cube(ct["lut"]), c)
    if "wb" in ct or ct.get("ev"):
        if "wb" in ct:                                     # điểm gần cháy đã mất tỉ lệ kênh màu thật: đưa về xám trước, kẻo trắng ngả hồng/vàng
            w = (muot(c.max(-1), .90, 1.0) * muot(c.min(-1), .70, .90))[..., None]; g = np.asarray(ct["wb"], float); c = c * (1 - w) + ma(lin(luma(c)[..., None]) / g) * w
        c = ma(lin(c) * np.asarray(ct.get("wb", (1, 1, 1))) * 2.0 ** ct.get("ev", 0))
    v = ct.get("vai", .88 if (ct.get("ev", 0) > 0 or max(ct.get("wb", (1,))) > 1.02) else None)      # bo mềm vùng sáng khi đẩy sáng
    if v:
        M = max(1.0, float(np.max(ma(lin(np.ones(3) * ct.get("sieu_trang", 1.0)) * np.asarray(ct.get("wb", (1, 1, 1))) * 2.0 ** ct.get("ev", 0)))))
        if ct.get("vai"): M = max(M, 1.09)
        if M > 1.001:
            s = (M - v) / (1 - v); u = np.clip((c - v) / (M - v), 0, 1); c = np.where(c > v, v + (1 - v) * s * u / (1 + (s - 1) * u), c)
    if ct.get("cong"): p = ct["cong"]; c = np.minimum(c, 1.0); f = lambda x: pchip([a[0] for a in p], [a[1] for a in p], x); g = ct.get("giu_mau", 0); y = np.maximum(luma(c), 1e-4)[..., None]; c = f(c) * (1 - g) + (vao_gamut(c * f(y) / y) * g if g else 0)
    if ct.get("tuong_phan", 1) != 1:
        k, p = ct["tuong_phan"], ct.get("truc", .42); x = np.clip(c, 0, 1)
        c = np.where(x < p, p * (x / p) ** k, 1 - (1 - p) * ((1 - x) / (1 - p)) ** k)
    if any(x in ct for x in ("toi", "giua", "sang")):
        y = np.clip(luma(c), 0, 1)[..., None]
        for x, w in (("toi", (1 - y) ** 3 * muot(y, 0, .06)), ("giua", 4 * y * (1 - y)), ("sang", y ** 3 * (1 - muot(y, .94, 1)))):
            if x in ct: c = c + w * np.asarray(ct[x])
    if any(x in ct for x in ("tach_tong", "bao_hoa", "rung", "mau")):
        o = oklab(np.clip(c, 0, 1)); L, ab = o[..., 0], o[..., 1:].copy()
        C = np.hypot(ab[..., 0], ab[..., 1]); h = np.degrees(np.arctan2(ab[..., 1], ab[..., 0])) % 360
        k = 1 + (np.asarray(ct.get("bao_hoa", 1)) - 1) * (1 - .6 * da)
        if ct.get("rung"): k = k * (1 + ct["rung"] * (1 - muot(C, .03, .16)) * muot(C, .004, .02))
        for m in ct.get("mau", []):
            w = dai_hue(h, m["hue"], m.get("rong", 40)) * muot(C, .01, .035)
            if m.get("sat_max"): w = w * (1 - muot(C, m["sat_max"] * .75, m["sat_max"] * 1.15))
            k = k * (1 + (m.get("bao_hoa", 1) - 1) * w); L = L + m.get("sang", 0) * w
            r = np.radians(m.get("xoay", 0) * w); x, z = ab[..., 0].copy(), ab[..., 1].copy()
            ab = np.stack([x * np.cos(r) - z * np.sin(r), x * np.sin(r) + z * np.cos(r)], -1)
        ho = np.clip(c, 0, 1); ho = 1 - muot(ho.max(-1) - ho.min(-1), .50, .95); k = np.where(np.asarray(k) > 1, 1 + (k - 1) * ho, k)      # màu đã rực (logo đỏ, đèn hậu): không đẩy thêm, khỏi bệt
        ab = ab * np.asarray(k)[..., None]
        t = ct.get("tach_tong", {}); giu = muot(L, .06, .24) * (1 - muot(L, .93, 1.0)) * (1 - muot(goc.max(-1), .95, 1.0)) * (1 - da) * ho   # đen tuyền + trắng tinh không bị nhuộm
        wt = 1 - muot(L, .25, .60); ws = muot(L, .55, .90)
        for x, w in (("toi", wt), ("giua", 1 - wt - ws), ("sang", ws)):
            if x in t: ab = ab + (w * giu)[..., None] * np.asarray(t[x], float)
        l = (np.concatenate([L[..., None], ab], -1) @ _M2i.T) ** 3 @ _M1i.T; l = l / np.maximum(l.max(-1, keepdims=True), 1.0); c = ma(np.maximum(vao_gamut(l), 0))      # nén gamut trong ánh sáng tuyến tính: làm sau gamma thì âm −0,001 hoá −0,056, gãy màu
    w = ct.get("manh", 1.0)
    if ct.get("vung"):
        q = ct["vung"]; o = oklab(np.clip(goc, 0, 1)); C = np.hypot(o[..., 1], o[..., 2]); m = np.ones(C.shape)
        if "hue" in q: m = m * dai_hue(np.degrees(np.arctan2(o[..., 2], o[..., 1])), q["hue"], q.get("rong", 40))
        if q.get("sat_min"): m = m * muot(C, q["sat_min"] * .6, q["sat_min"] * 1.4)
        if q.get("sat_max"): m = m * (1 - muot(C, q["sat_max"] * .8, q["sat_max"] * 1.2))
        if "sang_min" in q: m = m * muot(luma(goc), q["sang_min"] - .06, q["sang_min"] + .06)
        if "sang_max" in q: m = m * (1 - muot(luma(goc), q["sang_max"] - .06, q["sang_max"] + .06))
        w = (w * m)[..., None]
    if not np.isscalar(w) or w != 1: c = goc + (c - goc) * w
    return vao_gamut(c) if set(ct) - {"ten", "ghi_chu", "do"} else c

# ------------------------------------------------------------ LUT .cube
def nuong(ct, n=33, lo=0.0, hi=1.0, day_du=False):
    if hi <= 1: ct = [{k: v for k, v in x.items() if k != "vai"} for x in (ct if isinstance(ct, list) else [ct])]      # .cube cho CapCut không thấy vùng 100–109 % nên không hạ trắng
    g = np.linspace(lo, hi, n); b, gg, r = np.meshgrid(g, g, g, indexing="ij")
    return dict(n=n, lo=lo, hi=hi, bang=np.clip(ap(ct, np.stack([r, gg, b], -1), day_du), 0, 1))          # bang[b, g, r]
def ghi_cube(L, f, ten="LUT"):
    f = Path(f); f.parent.mkdir(parents=True, exist_ok=True); t = re.sub(r'[^\x20-\x7e]|"', "", ten) or "LUT"
    with open(f, "w", newline="\n", encoding="ascii") as o:
        o.write(f'TITLE "{t}"\nLUT_3D_SIZE {L["n"]}\nDOMAIN_MIN {L["lo"]:.6f} {L["lo"]:.6f} {L["lo"]:.6f}\nDOMAIN_MAX {L["hi"]:.6f} {L["hi"]:.6f} {L["hi"]:.6f}\n')
        o.writelines("%.6f %.6f %.6f\n" % tuple(x) for x in L["bang"].reshape(-1, 3))
    return f
def doc_cube(f):
    n = n1 = None; lo, hi, d = 0.0, 1.0, []
    for s in Path(f).read_text(encoding="utf-8", errors="replace").splitlines():
        s = s.strip()
        if not s or s[0] == "#": continue
        k = s.split()
        if k[0] == "LUT_3D_SIZE": n = int(k[1])
        elif k[0] == "LUT_1D_SIZE": n1 = int(k[1])
        elif k[0] in ("DOMAIN_MIN", "DOMAIN_MAX"):
            if len(set(map(float, k[1:4]))) != 1: raise SystemExit(f"{f}: DOMAIN khác nhau từng kênh, chưa hỗ trợ")
            if k[0] == "DOMAIN_MIN": lo = float(k[1])
            else: hi = float(k[1])
        elif k[0] == "LUT_3D_INPUT_RANGE": lo, hi = float(k[1]), float(k[2])
        elif re.match(r"[-+.\d]", k[0]): d.append([float(x) for x in k[:3]])
    if n1: raise SystemExit(f"{f}: đây là LUT 1D, cần LUT 3D")
    if not n or len(d) != n ** 3: raise SystemExit(f"{f}: thiếu dữ liệu ({len(d)} dòng, cần {n ** 3 if n else '?'})")
    return dict(n=n, lo=lo, hi=hi, bang=np.array(d).reshape(n, n, n, 3))
def ap_lut(L, c):                                          # nội suy tứ diện như ffmpeg/Resolve
    n, T = L["n"], L["bang"]; x = np.clip((np.asarray(c) - L["lo"]) / (L["hi"] - L["lo"]), 0, 1) * (n - 1)
    i = np.minimum(x.astype(int), n - 2); f = x - i; tt = np.argsort(-f, -1, kind="stable"); fs = np.take_along_axis(f, tt, -1)
    p = i.copy(); lay = lambda q: T[q[..., 2], q[..., 1], q[..., 0]]
    r = lay(p) * (1 - fs[..., :1])
    for k in range(3):
        p = p + (np.arange(3) == tt[..., k:k+1]); w = fs[..., k:k+1] - (fs[..., k+1:k+2] if k < 2 else 0); r = r + lay(p) * w
    return r

# ------------------------------------------------------------ clip
def do_file(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True)
    if r.returncode: raise SystemExit(f"Không đọc được {f}: {r.stderr.decode(errors='replace')[-200:]}")
    j = json.loads(r.stdout); s = j["streams"][0]; t = {**j["format"].get("tags", {}), **s.get("tags", {})}
    a, b = map(int, s.get("avg_frame_rate", "0/1").split("/")); xoay = next((abs(int(d.get("rotation", 0))) for d in s.get("side_data_list", []) if "rotation" in d), 0)
    w, h = s["width"], s["height"]
    return dict(file=str(f), w=h if xoay % 180 else w, h=w if xoay % 180 else h, fps=a / b if b and a else 0, giay=float(j["format"].get("duration", 0) or 0),
                pix=s.get("pix_fmt", ""), bit=10 if "10" in s.get("pix_fmt", "") else 12 if "12" in s.get("pix_fmt", "") else 8, day_du=s.get("color_range") == "pc" or "yuvj" in s.get("pix_fmt", ""),
                matran=s.get("color_space", "unknown"), trc=s.get("color_transfer", "unknown"), prim=s.get("color_primaries", "unknown"), range=s.get("color_range", "unknown"),
                codec=s["codec_name"], tags=t, anh=j["format"]["format_name"] in ("image2", "png_pipe", "jpeg_pipe", "webp_pipe", "bmp_pipe", "tiff_pipe"), rgb=s.get("pix_fmt", "").startswith(("rgb", "bgr", "gbr", "pal")))
def loc_vao(i):                                            # YUV → RGB số thực, KHÔNG cắt siêu trắng
    if i["rgb"]: return "format=gbrpf32le"
    m = {"bt709": "709", "bt2020nc": "2020_ncl", "smpte170m": "170m", "bt470bg": "470bg"}.get(i["matran"]) or ("470bg" if i["anh"] or i["h"] < 720 and i["w"] < 1280 else "709")
    return f"zscale=matrixin={m}:rangein={'full' if i['day_du'] else 'limited'}:matrix=gbr:range=full,format=gbrpf32le"
def doc_khung(f, t=0.0, rong=960, i=None):
    i = i or do_file(f); w = min(rong or i["w"], i["w"]) // 2 * 2; h = round(i["h"] * w / i["w"] / 2) * 2
    lenh = ["ffmpeg", "-v", "error", *([] if i["anh"] else ["-ss", f"{max(t, 0):.3f}"]), "-i", str(f), "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area,{loc_vao(i)}", "-f", "rawvideo", "-"]
    r = subprocess.run(lenh, capture_output=True); a = np.frombuffer(r.stdout, np.float32)
    if a.size != w * h * 3: raise SystemExit(f"Không đọc được khung {t:.2f}s của {f}: {r.stderr.decode(errors='replace')[-200:]}")
    return a.reshape(3, h, w)[[2, 0, 1]].transpose(1, 2, 0).astype(np.float64)
def moc(i, n=8, tu=None, den=None):
    if i["anh"]: return [0.0]
    a = tu or 0.0; b = min(den or i["giay"], i["giay"]); d = b - a
    return [a + d * (k + .5) / n for k in range(n)]
def lay_khung(f, n=8, tu=None, den=None, rong=480):
    i = do_file(f); return [doc_khung(f, t, rong, i) for t in moc(i, n, tu, den)]

def co_nvenc():
    global _NV
    try: return _NV
    except NameError: _NV = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True).returncode == 0; return _NV
def ma_hoa(i, ra):
    if Path(ra).suffix.lower() == ".mov" and i.get("prores"): return ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"]
    m = i["bit"] > 8
    if co_nvenc(): return ["-c:v", "hevc_nvenc" if m else "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "17", "-b:v", "0", "-pix_fmt", "p010le" if m else "yuv420p"] + (["-tag:v", "hvc1"] if m else [])
    return ["-c:v", "libx265" if m else "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p10le" if m else "yuv420p"] + (["-tag:v", "hvc1"] if m else [])
NHAN = ["-color_range", "tv", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709"]
def loc_ra(bit): return f"zscale=matrixin=gbr:rangein=full:matrix=709:range=limited:dither=error_diffusion,format={'yuv420p10le' if bit > 8 else 'yuv420p'},setparams=range=tv:colorspace=bt709:color_trc=bt709:color_primaries=bt709"
def duong_loc(p): return str(Path(p).resolve()).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
def cube_tam(ct, i, thu_muc, ten="_tam", n=65): return ghi_cube(nuong(ct, n, DMIN, DMAX, i["day_du"]), Path(thu_muc) / f"{ten}_{os.getpid()}.cube")
def kiem_ghi(nguon, ra):
    if Path(nguon).resolve() == Path(ra).resolve(): raise SystemExit("Không ghi đè file gốc: đổi --ra sang tên khác")
    Path(ra).parent.mkdir(parents=True, exist_ok=True)
def xuat(f, ct, ra, tu=None, den=None, prores=False):
    """Áp công thức lên cả clip (hoặc đoạn tu–den): giữ cỡ, fps, số khung, tiếng; gắn nhãn Rec.709."""
    kiem_ghi(f, ra); i = do_file(f); i["prores"] = prores
    if i["anh"]:
        c = np.clip(ap(ct, doc_khung(f, 0, None, i), i["day_du"] and not i["rgb"]), 0, 1); ghi_anh(c, ra); return ra
    L = cube_tam(ct, i, Path(ra).parent)
    try:
        cat = (["-ss", str(tu)] if tu else []) + (["-t", str(den - (tu or 0))] if den else [])
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", *cat, "-i", str(f), "-map", "0:v:0", "-map", "0:a?", "-vf",
                            f"{loc_vao(i)},lut3d=file='{duong_loc(L)}':interp=tetrahedral,{loc_ra(10 if prores else i['bit'])}", "-fps_mode", "passthrough", *ma_hoa(i, ra), *NHAN, "-c:a", "copy", "-movflags", "+faststart+write_colr", str(ra)], capture_output=True)
    finally: L.unlink(missing_ok=True)
    if r.returncode: raise SystemExit("Xuất lỗi: " + r.stderr.decode(errors="replace")[-600:])
    return ra

# ------------------------------------------------------------ đo
QS = (1, 5, 10, 25, 50, 75, 90, 95, 99)
def diem(khung, n=60000, hat=1):
    p = np.concatenate([np.asarray(k).reshape(-1, 3) for k in khung]); r = np.random.default_rng(hat)
    return p[r.choice(len(p), min(n, len(p)), replace=False)]
def trung_tinh(p, da_bo=True):
    """Tìm cụm điểm gần xám nhất → (a, b) OKLab, độ tin 0..1. Chỉ là ước lượng: xe/tường màu nhạt đánh lừa được."""
    c = np.clip(p, 0, 1); o = oklab(c); ok = (o[:, 0] > .35) & (c.max(1) < .975) & (o[:, 0] < .97)
    if da_bo: ok &= mat_na_da(c) < .3
    ab = o[ok, 1:]
    if len(ab) < 200: return np.zeros(2), 0.0
    tam = np.zeros(2)
    for r in (.075, .05, .035, .03, .03):
        w = np.exp(-((ab - tam) ** 2).sum(1) / (2 * (r / 1.6) ** 2)); moi = (ab * w[:, None]).sum(0) / max(w.sum(), 1e-9)
        tam = tam + np.clip(moi - tam, -.03, .03)
    gan = (np.hypot(*(ab - tam).T) < .02).mean() * ok.mean()
    return tam, float(np.clip(gan / .25, 0, 1))
def thong_ke(khung):
    p = diem(khung); c = np.clip(p, 0, 1); o = oklab(c); Y = luma(c); C = np.hypot(o[:, 1], o[:, 2]); L = o[:, 0]; da = mat_na_da(c)
    wt = 1 - muot(L, .25, .60); ws = muot(L, .55, .90); giu = muot(L, .06, .24) * (c.max(1) < .985)
    def tb(w, ab): return [float(x) for x in (ab * w[:, None]).sum(0) / max(w.sum(), 1e-6)] if w.sum() > 60 else [0.0, 0.0]
    tt, tin = trung_tinh(p); xam = np.exp(-((o[:, 1:] - tt) ** 2).sum(1) / (2 * .03 ** 2)); v = {}
    for ten, w in (("toi", wt), ("giua", 1 - wt - ws), ("sang", ws)): v[ten] = tb(w * giu, o[:, 1:]); v[ten + "_xam"] = tb(w * giu * xam, o[:, 1:])
    return dict(tb_lin=[round(float(x), 5) for x in lin(c[c.max(1) < .97]).mean(0)] if (c.max(1) < .97).any() else [.18] * 3, phan_vi={str(q): round(float(x), 4) for q, x in zip(QS, np.percentile(Y, QS))}, bao_hoa=round(float(C.mean()), 4), bao_hoa_p90=round(float(np.percentile(C, 90)), 4),
                vung={k: [round(a, 4) for a in x] for k, x in v.items()}, trung_tinh=[round(float(x), 4) for x in tt], do_tin=round(tin, 2),
                chay=round(float((p.max(1) >= .995).mean()) * 100, 2), chay_luma=round(float((luma(p) >= .99).mean()) * 100, 2), chet=round(float((Y <= .004).mean()) * 100, 2),
                sieu_trang=round(float((p.max(1) > 1.01).mean()) * 100, 2), da=round(float((da > .5).mean()) * 100, 1))
def ten_mau(ab):
    C = float(np.hypot(*ab))
    if C < .006: return "không ám"
    h = np.degrees(np.arctan2(ab[1], ab[0])) % 360
    t = next(x for g, x in ((20, "hồng"), (50, "đỏ cam"), (85, "vàng cam"), (115, "vàng"), (165, "xanh lá"), (215, "xanh lơ"), (285, "xanh dương"), (335, "tím hồng"), (361, "hồng")) if h < g)
    return ("ám nhẹ " if C < .015 else "ám rõ " if C < .035 else "ám nặng ") + t

def gain_xam(ab, dich=(0, 0), L=.72):
    """Hệ số R, G, B tuyến tính đưa màu xám đang ám `ab` về `dich`, giữ nguyên độ sáng."""
    a, b = (lin(tu_oklab(np.array([L, *x]))) for x in (ab, dich)); g = b / a; return g * float(a @ W709) / float((a * g) @ W709)
def khop(khung, dich, manh=.8, kieu="xam", vong=5):
    """Công thức đưa thống kê của `khung` về `dich` (thong_ke). kieu "xam" (khác nội dung): cân trắng theo cụm xám + tông sáng, không nhuộm từng vùng.
    "canh" (hai máy cùng quay một cảnh): cân trắng theo trung bình cảnh rồi như "ca". "ca" (học look): thêm màu riêng vùng tối, giữa, sáng."""
    p = diem(khung, 40000)[None]; st = thong_ke(p); ct = {}
    if kieu == "xam":
        tin = min(st["do_tin"], dich["do_tin"], .6) / .6; a, b = np.array(st["trung_tinh"]), np.array(dich["trung_tinh"])
        if np.hypot(*(b - a)) > .004: ct["wb"] = gain_xam(a, a + (b - a) * manh * tin).round(4).tolist(); st = thong_ke(ap(ct, p))
    if kieu == "canh":                                      # cùng cảnh: chênh lệch chủ yếu do cân trắng máy quay → gỡ trong ánh sáng tuyến tính trước
        g = np.array(dich["tb_lin"]) / np.array(st["tb_lin"]); g = np.clip(g / float((np.array(st["tb_lin"]) * g) @ W709) * float(np.array(st["tb_lin"]) @ W709), .5, 2); ct["wb"] = (1 + (g - 1) * manh).round(4).tolist(); st = thong_ke(ap(ct, p)); kieu = "ca"
    xs, ys = [0.0], [0.0]
    for q in ("5", "25", "50", "75", "95"):
        x, y = st["phan_vi"][q], dich["phan_vi"][q]; y = x + (y - x) * manh * (.7 if kieu == "xam" else 1)      # khác nội dung: phân bố sáng vốn khác nhau, chỉ kéo một phần
        if x < xs[-1] + .03 or x > .93: continue
        dx = x - xs[-1]; y = float(np.clip(y, ys[-1] + .5 * dx, ys[-1] + 1.8 * dx)); y = min(y, x + .02 + .5 * x, .985)      # không nâng đen thành sữa, không bẻ gãy tông
        xs.append(x); ys.append(max(y, ys[-1] + .004, 1 - 1.35 * (1 - x)))                                                 # đoạn lên trắng dốc ≤ 1,35: dốc hơn thì trắng loang màu
    xs.append(1.0); ys.append(1.0)
    ct["cong"] = [[round(a, 4), round(b, 4)] for a, b in zip(xs, ys)]; ct["bao_hoa"] = 1.0
    if kieu == "xam": ct["giu_mau"] = .8
    if kieu == "ca": ct["tach_tong"] = {k: [0.0, 0.0] for k in ("toi", "giua", "sang")}; ct["giu_da"] = .5
    dau = st["vung"]
    for _ in range(vong):
        s2 = thong_ke(ap(ct, p)); muc = st["bao_hoa"] + (dich["bao_hoa"] - st["bao_hoa"]) * manh * (.4 if kieu == "xam" else 1)
        ct["bao_hoa"] = round(float(np.clip(ct["bao_hoa"] * (muc / max(s2["bao_hoa"], 1e-4)) ** .7, *((.93, 1.07) if kieu == "xam" else (.6, 1.5)))), 3)
        for k in ct.get("tach_tong", ()):
            a = np.array(dau[k]); v = np.array(ct["tach_tong"][k]) + .8 * (a + (np.array(dich["vung"][k]) - a) * manh - np.array(s2["vung"][k])); n = np.hypot(*v)
            ct["tach_tong"][k] = [round(float(x), 4) for x in v * min(1, .04 / max(n, 1e-9))]
    return ct
def lech(a, b, kieu="xam"):
    s = np.mean([abs(a["phan_vi"][q] - b["phan_vi"][q]) for q in ("5", "25", "50", "75", "95")]) * 100
    m = np.hypot(*(np.array(a["trung_tinh"]) - b["trung_tinh"])) * 100 if kieu == "xam" else np.mean([np.hypot(*(np.array(a["vung"][k]) - b["vung"][k])) for k in ("toi", "giua", "sang")]) * 100
    return dict(sang=round(float(s), 1), mau=round(float(m), 2), bao_hoa=round((a["bao_hoa"] / max(b["bao_hoa"], 1e-4) - 1) * 100))

# ------------------------------------------------------------ mặt
_FD = None
def tim_mat(c, nguong=.75):
    """c RGB 0..1 → [(x, y, w, h, 5 mốc)] theo pixel ảnh."""
    global _FD
    h, w = c.shape[:2]; s = 640 / max(h, w); s = min(s, 1.0) if max(h, w) > 640 else 1.0
    im = cv2.resize((np.clip(c, 0, 1)[..., ::-1] * 255).astype(np.uint8), (max(32, int(w * s)), max(32, int(h * s))), interpolation=cv2.INTER_AREA)
    if _FD is None:
        d = np.frombuffer((DAY / "data/face_detection_yunet_2023mar.onnx").read_bytes(), np.uint8)      # đọc bằng Python: đường dẫn có dấu vẫn chạy
        _FD = cv2.FaceDetectorYN.create("onnx", d, np.zeros(0, np.uint8), (320, 320), .6)
    _FD.setInputSize((im.shape[1], im.shape[0])); _FD.setScoreThreshold(nguong); r = _FD.detect(im)[1]
    return [] if r is None else sorted([(*(x[:4] / s), (x[4:14] / s).reshape(5, 2)) for x in r], key=lambda m: -m[2] * m[3])
def diem_da(c, mat):
    """Điểm da thật trong khuôn mặt: elip giữa mặt, bỏ mắt/miệng/tóc/bóng đổ bằng cách giữ khối giữa theo độ sáng và màu."""
    x, y, w, h = mat[:4]; H, W = c.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    m = ((xx - x - w / 2) / (w * .36)) ** 2 + ((yy - y - h * .53) / (h * .36)) ** 2 < 1
    p = c[m]
    if len(p) < 60: return p[:0]
    o = oklab(np.clip(p, 0, 1)); C = np.hypot(o[:, 1], o[:, 2]); L = o[:, 0]; a, b = np.percentile(L, (25, 88)); g = goc_da(p); tam = np.median(g[(L > a) & (L < b)])
    ok = (L > a) & (L < b) & (C > .01) & (np.abs((g - tam + 180) % 360 - 180) < 25) & (p.max(1) < .985); return p[ok]

# ------------------------------------------------------------ ảnh soát
def ghi_anh(c, f):
    f = Path(f); f.parent.mkdir(parents=True, exist_ok=True); b = (np.clip(c, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
    ok, d = cv2.imencode(f.suffix if f.suffix.lower() in (".png", ".jpg", ".jpeg") else ".jpg", b, [cv2.IMWRITE_JPEG_QUALITY, 93])
    f.write_bytes(d.tobytes()); return f
def _font(co):
    from PIL import ImageFont
    for p in [*sorted((SKILLS / "typo-lower-third/fonts").glob("BeVietnamPro-Bold*")), *sorted((DAY.parents[1] / "assets/fonts").glob("BeVietnamPro-Bold*")), Path("C:/Windows/Fonts/segoeuib.ttf"), Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")]:
        if p.exists(): return ImageFont.truetype(str(p), co)
    return ImageFont.load_default(co)
def chu(c, dong, x=12, y=8, co=20):
    from PIL import Image, ImageDraw
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k, s in enumerate(dong if isinstance(dong, (list, tuple)) else [dong]): d.text((x, y + k * int(co * 1.45)), s, font=_font(co), fill="white", stroke_width=2, stroke_fill="black")
    return np.asarray(im) / 255.0
def do_thi(c, w, h=190):
    """Waveform RGB (trái) + vectorscope có đường tông da (phải)."""
    vs = h; ww = w - vs - 6; o = np.full((h, w, 3), .07); s = cv2.resize(np.asarray(c, np.float32), (ww // 3, 200), interpolation=cv2.INTER_AREA)
    for k in range(3):
        g = np.zeros((h, ww // 3)); y = np.clip((1.05 - s[..., k]) / 1.1 * h, 0, h - 1).astype(int); np.add.at(g, (y, np.broadcast_to(np.arange(ww // 3), y.shape)), 1)
        o[:, k * (ww // 3):(k + 1) * (ww // 3)] += (np.minimum(g / 4, 1) ** .6)[..., None] * (np.eye(3)[k] * .75 + .15)
    for v in (0, .5, 1): o[int((1.05 - v) / 1.1 * h) - 1, :ww] = .32
    p = np.clip(s.reshape(-1, 3), 0, 1); y = luma(p); u, v = (p[:, 2] - y) / 1.8556, (p[:, 0] - y) / 1.5748; g = np.zeros((vs, vs))
    np.add.at(g, (np.clip(vs / 2 - v * vs * 1.15, 0, vs - 1).astype(int), np.clip(vs / 2 + u * vs * 1.15, 0, vs - 1).astype(int)), 1)
    V = np.repeat((np.minimum(g / 5, 1) ** .5)[..., None], 3, -1).copy(); a = np.radians(123)
    cv2.line(V, (vs // 2, vs // 2), (int(vs / 2 + np.cos(a) * vs * .48), int(vs / 2 - np.sin(a) * vs * .48)), (.95, .6, .3), 1); cv2.circle(V, (vs // 2, vs // 2), 4, (.4, .4, .4), 1)
    o[:, -vs:] = np.maximum(o[:, -vs:], V); return np.clip(o, 0, 1)
def anh_soat(cot, ra, rong=760):
    """cot: [(nhãn, khung RGB)] → ảnh cạnh nhau kèm đồ thị."""
    r = []
    for nhan, c in cot:
        h = int(c.shape[0] * rong / c.shape[1]); im = cv2.resize(np.clip(c, 0, 1), (rong, h), interpolation=cv2.INTER_AREA); r.append(np.vstack([chu(im, nhan), do_thi(c, rong)]))
    H = max(x.shape[0] for x in r); r = [np.vstack([x, np.zeros((H - x.shape[0], rong, 3))]) for x in r]
    k = np.zeros((H, 8, 3)); g = []
    for x in r: g += [x, k]
    return ghi_anh(np.hstack(g[:-1]), ra)
def luoi(o, ra, cot=3, rong=640):
    """o: [(nhãn, khung)] → bảng nhiều ô."""
    r = []
    H = max(int(c.shape[0] * rong / c.shape[1]) for _, c in o)
    for n, c in o:
        h = int(c.shape[0] * rong / c.shape[1]); im = chu(cv2.resize(np.clip(c, 0, 1), (rong, h), interpolation=cv2.INTER_AREA), n); r.append(np.vstack([im, np.zeros((H - h, rong, 3))]))
    while len(r) % cot: r.append(np.zeros((H, rong, 3)))
    return ghi_anh(np.vstack([np.hstack(r[k:k + cot]) for k in range(0, len(r), cot)]), ra)

# ------------------------------------------------------------ json + dòng lệnh chung
def doc_ct(f):
    f = Path(f)
    if f.suffix.lower() == ".cube": return {"lut": str(f.resolve())}
    j = json.loads(f.read_text(encoding="utf-8"))
    for x in j if isinstance(j, list) else [j]:
        if x.get("lut") and not Path(x["lut"]).is_absolute(): x["lut"] = str((f.parent / x["lut"]).resolve())
    return j
def ghi_json(d, f): f = Path(f); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n"); return f
def noi(*b):
    r = []
    for x in b: r += x if isinstance(x, list) else [x] if x else []
    return r[0] if len(r) == 1 else r
def dau_ra(clip, ct, goc, xem=True, t=None, xuat_clip=False, lut=False, prores=False, truoc="GỐC", sau="SAU CHỈNH"):
    """Ghi <goc>.json (công thức) + <goc>_soat.jpg; tuỳ chọn <goc>.cube (CapCut/Resolve/Premiere) và <goc>.mp4|mov."""
    goc = str(goc); print("Công thức:", ghi_json(ct, goc + ".json"))
    i = do_file(clip); g = doc_khung(clip, t if t is not None else i["giay"] / 2, 960, i)
    if xem: print("Ảnh soát :", anh_soat([(truoc, g), (sau, ap(ct, g, i["day_du"]))], goc + "_soat.jpg"), "← MỞ RA XEM")
    if lut: print("LUT      :", ghi_cube(nuong(ct, 33), goc + ".cube", Path(goc).name))
    if xuat_clip: print("Clip     :", xuat(clip, ct, goc + (Path(clip).suffix if i["anh"] else ".mov" if prores else ".mp4"), prores=prores))
def them_co(ap_):
    ap_.add_argument("--ra", required=True, help="đường dẫn gốc của file ra, không đuôi"); ap_.add_argument("--luc", type=float, help="giây dùng cho ảnh soát")
    ap_.add_argument("--xuat", action="store_true", help="xuất cả clip đã chỉnh"); ap_.add_argument("--lut", action="store_true", help="xuất thêm .cube"); ap_.add_argument("--prores", action="store_true")
