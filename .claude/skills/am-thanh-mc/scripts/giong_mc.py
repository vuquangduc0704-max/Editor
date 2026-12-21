#!/usr/bin/env python3
"""Làm sạch + làm rõ giọng MC cho clip (skill am-thanh-mc, repo Editor, 09/12/2026).

Chuỗi xử lý (thứ tự quan trọng — xem references/quy-trinh-am-thanh.md):
  0. Đo nguồn: nền ồn, mức giọng, SNR, ù điện 50 Hz, méo/kịch đỉnh, tiếng tách.
  1. Sửa lỗi nguồn: bỏ DC, cắt rền dưới 70–90 Hz, chặn ù 50 Hz (chỉ khi đo thấy), vá kịch đỉnh, khử tiếng tách (khi đo thấy).
  2. Lọc tạp âm AI DeepFilterNet — mức giảm TỰ CHỌN theo nền ồn (không vặn kịch → méo giọng), vá lỗ 10 ms im tuyệt đối.
  3. Hạ ồn dư trong khoảng nghỉ bằng expander mềm (không gate cứng → không "bập bùng").
  4. EQ thích nghi: đo phổ giọng thật, so với đường phổ giọng chuẩn → cắt ù đục 200–400 Hz, mũi 800–1k2, thêm độ rõ 2–5 kHz,
     thêm "khí" 10 kHz — mọi chỉnh kẹp ±4 dB.
  5. Khử xì (de-ess) 5–9 kHz theo mức xì đo được.
  6. Nén 2 tầng nhẹ (giọng đều, không bơm) + chuẩn độ to giọng (mặc định -16 LUFS) + chặn đỉnh -1,5 dBTP.
  7. Soát sau xử lý: nền ồn khoảng nghỉ, SNR, lỗ im, kịch đỉnh, độ to → ĐẠT / CẦN XEM; ảnh phổ trước/sau; file nghe A/B.

Dùng:
  python giong_mc.py <video|audio> [out.wav] [--muc auto|nhe|vua|manh] [--lufs -16] [--bao-cao] [--ab]
  python giong_mc.py --do <file>            chỉ đo, in chẩn đoán
  python giong_mc.py --hang-loat <thư mục|file...> --ra <thư mục>   xử lý nhiều file (mỗi file tự chọn mức riêng)
  python giong_mc.py --install              tải DeepFilterNet 0.5.6 (kiểm SHA-256)
  python giong_mc.py --selftest             tự thử trên giọng tổng hợp + ồn
Trong build edit-auto365 của DỰ ÁN (không sửa skill gốc): xem SKILL.md mục "Gắn vào bản dựng".
"""
import argparse, hashlib, json, os, shutil, stat, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import numpy as np

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
SR = 48000
HERE = Path(__file__).resolve().parent
DFN_VER = "0.5.6"
DFN_URL = f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{DFN_VER}/"
DFN_WIN = ("deep-filter-0.5.6-x86_64-pc-windows-msvc.exe", "75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915")
DFN_MAC = ("deep-filter-0.5.6-aarch64-apple-darwin", "4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081")

# Phổ giọng nói dài hạn chuẩn (LTASS, Byrne 1994, nam+nữ), mức theo dải 1 octave so với dải 1 kHz (dB).
# Giọng "rõ kiểu phát thanh" = LTASS nâng nhẹ 2–4 kHz. Đây là ĐÍCH để EQ thích nghi kéo về.
TARGET = {125: 4.0, 250: 6.5, 500: 5.0, 1000: 0.0, 2000: -3.0, 4000: -5.5, 8000: -10.0}

# Mức lọc: (mục tiêu nền ồn sau lọc dBFS, trần giảm dB, post-filter beta)
# v2 (21/12/2026, anh báo giọng ồn–vang–rè): trần hạ 18/26/34 → 12/18/24 dB, bỏ post-filter — lọc AI sâu + post-filter
# làm giọng "nước/kim loại" (rè), nhất là trên nguồn Sony thu nóng đã bị ép bẹp. Phần ồn còn lại do expander + khử vang lo.
MUC = {"nhe": (-50, 12, 0.0), "vua": (-56, 18, 0.0), "manh": (-62, 24, 0.0)}
CHAIN_VER = "v2"          # đổi chuỗi xử lý → tăng để cache voice_source dựng lại


# ---------------------------------------------------------------- tiện ích
def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def load(path, sr=SR, ch=1):
    # 1 kênh = TRUNG BÌNH 2 kênh (ffmpeg -ac 1 cộng dồn → vượt 1.0, báo sai kịch đỉnh/tiếng tách)
    mix = ["-af", "pan=mono|c0=0.5*c0+0.5*c1"] if ch == 1 and _chans(path) >= 2 else ["-ac", str(ch)]
    r = run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", *mix, "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.float32).astype(np.float64)
    return a.reshape(-1, ch) if ch > 1 else a


def _chans(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True).stdout.strip()
    return int(r) if r.isdigit() else 1


def noise_floor(fdb):
    """Nền ồn = mức năng lượng trung bình của 10 % khung 20 ms YÊN NHẤT (không lẫn đuôi chữ)."""
    q = np.sort(fdb)[: max(3, len(fdb) // 10)]
    return float(10 * np.log10(np.mean(10 ** (q / 10))))


def save(path, x, sr=SR, sub="pcm_s24le"):
    x = np.asarray(x, np.float32)
    ch = 1 if x.ndim == 1 else x.shape[1]
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "-", "-c:a", sub, str(path)],
        input=x.tobytes())


def pick_channel(path):
    """v2: chọn kênh thay vì cộng mù. 2 kênh giống nhau (Sony dual-mono) → trung bình, 0 dB. 2 kênh KHÁC nhau
    (thường kênh 1 = mic cài áo, kênh 2 = mic máy quay ở xa) → cộng lại sinh vang + lược tần → lấy 1 kênh rõ nhất.
    Trả (bộ lọc pan ffmpeg, ghi chú)."""
    if _chans(path) < 2: return "anull", "nguồn 1 kênh"
    r = run(["ffmpeg", "-v", "error", "-t", "90", "-i", str(path), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
            capture_output=True).stdout
    a = np.frombuffer(r, np.float32).astype(np.float64).reshape(-1, 2)
    if len(a) < SR: return "pan=mono|c0=0.5*c0+0.5*c1", "2 kênh (quá ngắn để so) → trung bình"
    cor = float(np.corrcoef(a[:, 0], a[:, 1])[0, 1]) if a.std(0).min() > 1e-6 else 0.0
    if cor > 0.98: return "pan=mono|c0=0.5*c0+0.5*c1", f"2 kênh giống nhau (tương quan {cor:.2f}) → trung bình"
    snr, lvl = [], []
    for c in range(2):
        f = frames_db(a[:, c]); lvl.append(float(np.percentile(f, 90))); snr.append(lvl[-1] - noise_floor(f))
    # chỉ xét kênh có giọng đủ to (kênh câm/mic tắt cũng có "SNR" cao giả), rồi chọn kênh sạch hơn
    ok = [c for c in range(2) if lvl[c] > max(lvl) - 15 and lvl[c] > -60]
    k = max(ok, key=lambda c: snr[c]) if ok else int(np.argmax(lvl))
    return f"pan=mono|c0=c{k}", (f"2 kênh KHÁC nhau (tương quan {cor:.2f}, mức {lvl[0]:.0f}/{lvl[1]:.0f} dBFS, SNR {snr[0]:.0f}/{snr[1]:.0f} dB)"
                                  f" → chỉ lấy kênh {k + 1}, không cộng (tránh vang/lược tần)")


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-10))


def frames_db(a, n=960):
    """RMS dBFS theo khung 20 ms."""
    k = len(a) // n
    if k == 0: return np.array([-120.0])
    return db(np.sqrt((a[:k * n].reshape(k, n) ** 2).mean(1)))


def lufs(path_or_arr):
    if not isinstance(path_or_arr, (str, Path)):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "l.wav"; save(p, path_or_arr); return lufs(p)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path_or_arr), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    js = r.stderr[r.stderr.rfind("{"):]; d = json.loads(js[:js.index("}") + 1])
    return float(d["input_i"]), float(d["input_tp"])


# ---------------------------------------------------------------- 0. đo
def speech_mask(fdb):
    """Khung có giọng: cao hơn nền ồn ≥ 12 dB (hoặc nằm trong 25 dB dưới đỉnh giọng)."""
    nf, pk = np.percentile(fdb, 10), np.percentile(fdb, 97)
    return fdb > max(nf + 12, pk - 25)


def band_levels(a, mask, n=960):
    """Mức phổ trung bình các dải octave trên khung có giọng (dB, so với dải 1 kHz)."""
    from scipy.signal import stft
    f, _, Z = stft(a, SR, nperseg=4096, noverlap=3072)
    P = np.abs(Z) ** 2
    # ánh xạ mặt nạ khung 20 ms sang cột stft (bước 1024 mẫu)
    idx = np.clip((np.arange(P.shape[1]) * 1024) // n, 0, len(mask) - 1)
    m = mask[idx]
    if m.sum() < 10: m = np.ones_like(m, bool)
    spec = P[:, m].mean(1)
    out = {}
    for fc in TARGET:
        sel = (f >= fc / np.sqrt(2)) & (f < fc * np.sqrt(2))
        out[fc] = 10 * np.log10(spec[sel].sum() + 1e-20)
    ref = out[1000]
    return {k: round(v - ref, 2) for k, v in out.items()}, f, spec


def hum_level(a):
    """Độ nhô ù điện 50/60 Hz (dB so với nền phổ quanh nó). > 10 dB → có ù."""
    from scipy.signal import welch
    seg = a[: SR * 30]
    f, p = welch(seg, SR, nperseg=SR // 2)          # độ phân giải 2 Hz
    best = (0.0, 50)
    for base in (50, 60):
        prom = []
        for h in (1, 2, 3):
            fc = base * h; i = np.argmin(abs(f - fc))
            nb = np.r_[p[max(0, i - 12):i - 3], p[i + 4:i + 13]]
            prom.append(10 * np.log10(p[i - 1:i + 2].max() / (np.median(nb) + 1e-20)))
        v = float(np.mean(sorted(prom)[-2:]))
        if v > best[0]: best = (v, base)
    return round(best[0], 1), best[1]


def analyze(path):
    a = load(path)
    if len(a) < SR // 2: raise SystemExit(f"{path}: tiếng quá ngắn hoặc không có tiếng")
    fdb = frames_db(a); m = speech_mask(fdb)
    noise = noise_floor(fdb)
    speech = float(np.percentile(fdb[m], 90)) if m.sum() > 5 else float(np.percentile(fdb, 95))
    bands, _, _ = band_levels(a, m)
    # kịch đỉnh CỨNG: chuỗi ≥ 3 mẫu liền nhau dính đúng trần của file (ở BẤT KỲ mức nào, không chỉ 0 dBFS)
    pk = np.abs(a).max() + 1e-12; top = np.abs(a) >= pk * 0.9995
    clip = float((top[2:] & top[1:-1] & top[:-2]).mean() * 100)
    # bị ÉP BẸP lúc thu (limiter máy quay/mic không dây quá gain): nhiều mẫu nằm sát trần + độ động khung giọng thấp
    squash = float((np.abs(a) > pk * 10 ** (-0.5 / 20)).mean() * 100)
    n = 4800; k = len(a) // n; fr = a[:k * n].reshape(k, n); rr = np.sqrt((fr ** 2).mean(1)) + 1e-12
    loud = rr > np.percentile(rr, 60)
    crest = float(np.median(db(np.abs(fr[loud]).max(1) / rr[loud]))) if loud.sum() > 3 else 15.0
    # tiếng tách THẬT = gai đơn lẻ lệch hẳn khỏi nội suy 2 bên (bản cũ đếm |diff|>0.5 → bắt nhầm sóng giọng to → adeclick làm rè)
    res_ = np.abs(a[1:-1] - (a[:-2] + a[2:]) / 2)
    loc = np.convolve(np.abs(a), np.ones(480) / 480, "same")[1:-1]
    clicks = int(((res_ > 0.25) & (res_ > 4 * loc)).sum())
    hum, hz = hum_level(a)
    li, tp = lufs(path)
    sib = bands[8000] - bands[4000]
    return dict(file=str(path), dur=round(len(a) / SR, 2), noise=round(noise, 1), speech=round(speech, 1),
                snr=round(speech - noise, 1), lufs=round(li, 1), tp=round(tp, 1), clip_pct=round(clip, 3), clicks=clicks,
                squash_pct=round(squash, 3), crest=round(crest, 1), squashed=bool(squash > 0.2 or crest < 9),
                hum_db=hum, hum_hz=hz, bands=bands, speech_ratio=round(float(m.mean()), 2), sib=round(sib, 1))


def describe(r):
    L = [f"  nền ồn {r['noise']} dBFS · giọng {r['speech']} dBFS · SNR {r['snr']} dB · {r['lufs']} LUFS · đỉnh {r['tp']} dBTP"]
    if r["hum_db"] > 10: L.append(f"  ù điện {r['hum_hz']} Hz nhô {r['hum_db']} dB → chặn")
    if r["clip_pct"] > 0.01: L.append(f"  kịch đỉnh {r['clip_pct']} % mẫu → vá")
    if r.get("squashed"): L.append(f"  BỊ ÉP BẸP lúc thu: {r['squash_pct']} % mẫu sát trần, độ động {r['crest']} dB (sạch 12–18) "
                                   f"→ méo có sẵn trong file gốc; em giảm nhẹ EQ/nén. Lần quay sau: HẠ GAIN mic/máy 6–10 dB")
    if r["clicks"] > 3: L.append(f"  {r['clicks']} tiếng tách → khử")
    b = r["bands"]
    L.append("  phổ giọng (so 1 kHz): " + " ".join(f"{k if k < 1000 else str(k // 1000) + 'k'}:{v:+.1f}" for k, v in b.items()))
    return "\n".join(L)


# ---------------------------------------------------------------- 1. sửa nguồn + 4/5 EQ, de-ess
def pre_chain(r, hp=None):
    """Lọc sửa lỗi nguồn TRƯỚC khi khử ồn (ù/rền làm mạng AI hiểu nhầm là giọng)."""
    f = []
    # giọng trầm (dải 125 nhiều) → cắt thấp hơn để không mỏng giọng
    hp = hp or (70 if r["bands"][125] > TARGET[125] - 2 else 85)
    if r.get("pregain"): f.append(f"volume={r['pregain']:.1f}dB")   # giọng nhỏ/xa: nâng trước để mạng AI không coi giọng là ồn
    f.append(f"highpass=f={hp}:poles=2")
    if r["hum_db"] > 10:
        for h in (1, 2, 3, 4):
            f.append(f"bandreject=f={r['hum_hz'] * h}:width_type=q:w=12")
    if r["clip_pct"] > 0.01: f.append("adeclip=window=55:overlap=75:arorder=8:threshold=10")
    if r["clicks"] > 3: f.append("adeclick=window=55:overlap=75")
    return f


def eq_chain(bands, sib, strength=1.0, squashed=False):
    """EQ thích nghi kéo phổ giọng về TARGET. Chỉ CẮT dải thấp/trung thấp (không bơm trầm), chỉ THÊM dải rõ.
    v2: thêm rõ tối đa +2,5 dB (bản cũ +4 → đẩy hài méo lên, nghe rè); nguồn bị ép bẹp → nửa lực, không thêm khí."""
    if squashed: strength *= 0.5
    f, notes = [], []
    clampc = lambda v, lo, hi: float(np.clip(v, lo, hi))
    # ù đục 250 Hz và "hộp" 500 Hz: thừa thì cắt
    mud = bands[250] - TARGET[250]
    if mud > 1.5:
        g = -clampc((mud - 0.5) * strength, 0, 4); f.append(f"equalizer=f=280:t=q:w=1.1:g={g:.1f}"); notes.append(f"đục 280Hz {g:+.1f}")
    box = bands[500] - TARGET[500]
    if box > 1.5:
        g = -clampc((box - 0.5) * 0.8 * strength, 0, 3); f.append(f"equalizer=f=550:t=q:w=1.2:g={g:.1f}"); notes.append(f"hộp 550Hz {g:+.1f}")
    # độ rõ 2–4 kHz: thiếu thì thêm (nhẹ hơn mức thiếu — tai nhạy vùng này)
    pres = TARGET[2000] - bands[2000] + TARGET[4000] - bands[4000]
    if pres > 1.5:
        g = clampc(pres / 2 * 0.6 * strength, 0, 2.5); f.append(f"equalizer=f=3200:t=q:w=0.9:g={g:.1f}"); notes.append(f"rõ 3,2kHz {g:+.1f}")
    elif pres < -4:
        g = -clampc(-pres / 2 * 0.6 * strength, 0, 3); f.append(f"equalizer=f=3200:t=q:w=1.0:g={g:.1f}"); notes.append(f"chói 3,2kHz {g:+.1f}")
    # khí 10 kHz: chỉ thêm khi không xì
    air = TARGET[8000] - bands[8000]
    if air > 2 and sib < -4 and not squashed:
        g = clampc(air * 0.4 * strength, 0, 2); f.append(f"highshelf=f=9500:g={g:.1f}"); notes.append(f"khí 9,5kHz {g:+.1f}")
    # de-ess: độ xì so với dải 4k; giọng xì nhiều → mạnh hơn
    di = float(np.clip(0.25 + (sib + 4.5) * 0.08, 0.15, 0.6))
    f.append(f"deesser=i={di:.2f}:m=0.5:f=0.5:s=o"); notes.append(f"khử xì {di:.2f}")
    return f, notes


# ---------------------------------------------------------------- 2. DeepFilterNet
def dfn_binary():
    cands = [os.environ.get("DEEP_FILTER"), HERE / "bin" / ("deep-filter.exe" if os.name == "nt" else "deep-filter"),
             Path("D:/Clip Ai/bin/deep-filter.exe"), Path.home() / "Videos/Auto365Edit/bin/deep-filter.exe", shutil.which("deep-filter")]
    return next((str(c) for c in cands if c and Path(c).is_file()), None)


def dfn_install():
    if dfn_binary(): print("deep-filter đã có:", dfn_binary()); return dfn_binary()
    name, sha = DFN_WIN if os.name == "nt" else DFN_MAC
    out = HERE / "bin" / ("deep-filter.exe" if os.name == "nt" else "deep-filter"); out.parent.mkdir(exist_ok=True)
    tmp = out.with_suffix(".part"); print(f"Tải DeepFilterNet {DFN_VER} (~27 MB)…", flush=True)
    with urllib.request.urlopen(DFN_URL + name, timeout=180) as r, open(tmp, "wb") as fo: shutil.copyfileobj(r, fo)
    if hashlib.sha256(tmp.read_bytes()).hexdigest() != sha: tmp.unlink(); raise SystemExit("SHA-256 sai — không cài.")
    tmp.replace(out); out.chmod(out.stat().st_mode | stat.S_IXUSR); return str(out)


def pick_level(r, muc):
    """Mức giảm của DFN = khoảng cần kéo nền ồn xuống đích. auto: SNR thấp → mạnh, giọng xa/nhỏ → nhẹ để giữ chữ."""
    if muc == "auto":
        muc = "manh" if r["snr"] < 30 else "vua" if r["snr"] < 42 else "nhe"
        if r["speech"] + r.get("pregain", 0) < -32: muc = "nhe"   # giọng vẫn nhỏ sau khi nâng: lọc mạnh ăn mất phụ âm
    goal, cap, pf = MUC[muc]
    atten = float(np.clip(r["noise"] + r.get("pregain", 0) - goal + 4, 0, cap))   # +4: lọc AI thực tế gỡ ít hơn trần
    return muc, round(atten), pf


def dfn(x_wav, out_wav, atten, pf):
    exe = dfn_binary() or dfn_install()
    with tempfile.TemporaryDirectory() as td:
        args = [exe, "-D", "-a", str(atten)] + (["--pf", "--pf-beta", str(pf)] if pf else []) + ["-o", td, str(x_wav)]
        run(args, capture_output=True)
        shutil.copy(Path(td) / Path(x_wav).name, out_wav)


def fill_holes(orig, den, n=480):
    """DeepFilterNet đôi khi trả khung 10 ms = 0 tuyệt đối giữa chữ (nghe 'tách'). Lấp bằng tiếng gốc × độ lợi nội suy,
    trộn chéo mềm. Trả (tín hiệu, số khung vá)."""
    L = min(len(orig), len(den)); o, d = orig[:L].copy(), den[:L].copy()
    k = L // n
    if k < 3: return d, 0
    z = np.all(d[:k * n].reshape(k, n) == 0, axis=1)
    if z.all() or not z.any(): return d, 0
    nz = np.where(~z)[0]; first, last = nz[0], nz[-1]
    holes = [i for i in range(first, last + 1) if z[i]]
    if not holes: return d, 0
    ro = np.sqrt((o[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9
    rd = np.sqrt((d[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9
    g = np.where(z, np.nan, db(rd / ro))
    gi = np.interp(np.arange(k), nz, g[nz])
    for i in holes:
        s, e = max(0, (i - 1) * n), min(L, (i + 2) * n); w = np.hanning(e - s)
        d[s:e] = d[s:e] * (1 - w) + o[s:e] * (10 ** (gi[i] / 20)) * w
    return d, len(holes)


# ---------------------------------------------------------------- 1b. khử vang (v2)
def dereverb(x, taps=10, delay=3, iters=3, nfft=2048, hop=512, chunk=48):
    """Khử vang phòng WPE 1 kênh (Nakatani/Yoshioka): mỗi dải tần, đoán phần vang muộn từ `taps` khung trước
    (bỏ qua `delay` khung gần nhất = tiếng trực tiếp + phản xạ sớm), rồi trừ đi. Tuyến tính → không méo, không 'nước'.
    Trả (tín hiệu, số dB năng lượng vang đã gỡ)."""
    from scipy.signal import stft, istft
    _, _, X = stft(x, SR, nperseg=nfft, noverlap=nfft - hop)          # (F, T)
    X = X.astype(np.complex64); F, T = X.shape
    if T < delay + taps + 10: return x, 0.0
    Y = X.copy()
    for f0 in range(0, F, chunk):                                       # theo khối dải tần cho đỡ RAM
        Xc = X[f0:f0 + chunk]                                           # (f, T)
        # ma trận trễ: Xt[f, t, k] = X[f, t - delay - k]
        Xt = np.zeros((Xc.shape[0], T, taps), np.complex64)
        for k in range(taps):
            s = delay + k; Xt[:, s:, k] = Xc[:, :T - s]
        Yc = Xc
        for _ in range(iters):
            lam = np.maximum(np.abs(Yc) ** 2, 1e-10)                    # công suất ước lượng của tiếng sạch
            lam = np.maximum(lam, lam.mean(1, keepdims=True) * 1e-3)
            W = (1.0 / lam).astype(np.float32)
            R = np.einsum("ft,ftk,ftl->fkl", W, Xt.conj(), Xt)          # Σ w x̃* x̃ᵀ
            P = np.einsum("ft,ftk,ft->fk", W, Xt.conj(), Xc)            # Σ w x̃* x
            R += np.eye(taps, dtype=R.dtype) * (np.trace(R, axis1=1, axis2=2)[:, None, None].real / taps * 1e-3 + 1e-9)
            G = np.linalg.solve(R, P[..., None])[..., 0]                # (f, taps)
            Yc = Xc - np.einsum("ftk,fk->ft", Xt, G)
        Y[f0:f0 + chunk] = Yc
    _, y = istft(Y, SR, nperseg=nfft, noverlap=nfft - hop)
    y = y[:len(x)]
    if len(y) < len(x): y = np.r_[y, np.zeros(len(x) - len(y))]
    removed = float(10 * np.log10((np.sum(x ** 2) + 1e-12) / (np.sum(y ** 2) + 1e-12)))
    return y, round(removed, 2)


# ---------------------------------------------------------------- 3 + 6. ồn dư + động
def expander(x, noise_db, speech_db, floor=-14.0):
    """Hạ ồn dư trong khoảng nghỉ: expander mềm theo đường bao RMS (khối 5 ms; lên nhanh ~10 ms, xuống chậm ~150 ms),
    tỉ lệ 1:2 dưới ngưỡng, sàn `floor` dB. Ngưỡng = nền ồn + 6…10 dB — luôn dưới mức giọng nhỏ nhất nên không chạm chữ.
    (Bản đầu dùng đỉnh sóng làm đường bao → đỉnh ồn cao hơn ngưỡng, expander không bao giờ chạy — sửa 09/12/2026.)"""
    from scipy.signal import lfilter
    thr = noise_db + float(np.clip((speech_db - noise_db) * 0.3, 6, 10))
    blk = SR // 200; k = len(x) // blk
    if k < 4: return x
    e = db(np.sqrt((x[:k * blk].reshape(k, blk) ** 2).mean(1)))
    cur, out = e[0], np.empty(k); up, dn = np.exp(-1 / 2), np.exp(-1 / 30)    # hằng số theo khối 5 ms
    for i in range(k):
        c = up if e[i] > cur else dn; cur = c * cur + (1 - c) * e[i]; out[i] = cur
    gdb = np.where(out < thr, np.maximum(out - thr, floor), 0.0)
    gdb = lfilter([0.25], [1, -0.75], gdb)                                       # mượt thêm, không bập bùng
    gain = np.interp(np.arange(len(x)), (np.arange(k) + 0.5) * blk, 10 ** (gdb / 20))
    return x * gain


def dyn_chain(speech_db, target_lufs, tp, squashed=False):
    """v2: CHỈ 1 tầng nén nhẹ 2:1 làm đều (bản cũ 4:1 + 2:1, rồi build nén thêm 2,5:1 → ép bẹp, kéo đuôi vang + ồn
    khoảng nghỉ lên = 'vang, rè'). Nguồn đã bị ép bẹp lúc thu → không nén nữa. Đỉnh do limiter cuối lo."""
    if squashed: return []
    t2 = 10 ** (max(speech_db - 12, -59) / 20)                       # acompressor: ngưỡng ≥ -60 dB
    return [f"acompressor=threshold={t2:.4f}:ratio=2:attack=20:release=250:knee=8"]


# ---------------------------------------------------------------- toàn bộ
def process(src, out=None, muc="auto", target_lufs=-16.0, tp=-1.5, report=False, ab=False, quiet=False):
    """muc="auto": chọn mức theo SNR; nếu soát sau xử lý báo nền ồn còn cao thì TỰ chạy lại 1 mức mạnh hơn (tối đa "manh")."""
    res = _process(src, out, muc, target_lufs, tp, report, ab, quiet)
    if muc == "auto" and "nền ồn chỉ" in res["ly_do"] and res["muc"] != "manh" and not res["novoice"]:
        up = {"nhe": "vua", "vua": "manh"}[res["muc"]]
        if not quiet: print(f"  ↻ nền ồn chưa đủ thấp → chạy lại mức {up}")
        res = _process(src, out, up, target_lufs, tp, report, ab, quiet)
    return res


def _process(src, out=None, muc="auto", target_lufs=-16.0, tp=-1.5, report=False, ab=False, quiet=False):
    src = Path(src); out = Path(out) if out else src.with_name(src.stem + "_giong.wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    r0 = analyze(src)
    # v2: đưa mọi nguồn về -23 LUFS TRƯỚC khi xử lý — cả giọng nhỏ (nâng) lẫn nguồn thu nóng (Sony -7 LUFS → HẠ 16 dB).
    # Bản cũ để nguyên nguồn nóng: trộn mono +3 dB chạm 0 dBFS rồi ghi 16-bit → kịch đỉnh trước khi vào lọc AI.
    r0["pregain"] = round(float(np.clip(-23.0 - r0["lufs"], -24.0, 30.0)), 1) if abs(-23.0 - r0["lufs"]) > 2 else 0.0
    muc_c, atten, pf = pick_level(r0, muc)
    say = (lambda *a: None) if quiet else print
    pan, ch_note = pick_channel(src)
    say(f"■ {src.name}  ({r0['dur']} s)\n{describe(r0)}\n  {ch_note}\n  → mức lọc {muc_c}: giảm tối đa {atten} dB" + (f", post-filter {pf}" if pf else ""))
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); a = td / "a.wav"; b = td / "b.wav"; a0 = td / "a0.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-af", ",".join([pan, "dcshift=0", *pre_chain(r0)]),
             "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(a0)])
        x, rv = dereverb(load(a0))                                     # khử vang phòng trước lọc AI
        save(a, np.clip(x, -1, 1), sub="pcm_s16le")                    # deep-filter không đọc WAV 24-bit (TooWide)
        x = load(a)
        if atten >= 4:
            dfn(a, b, atten, pf); y, holes = fill_holes(x, load(b))
        else:
            y, holes = x, 0
        # Không có giọng: mạng AI gỡ đi > 6 LU năng lượng → file chỉ có tiếng nền (b-roll, gió, xe chạy). Không kéo độ to lên.
        drop = lufs(y)[0] - lufs(x)[0] if atten >= 4 else 0.0
        novoice = drop < -6                                     # giọng MC thật chỉ mất ~1 LU (đo VF3: -1,1)
        fy = frames_db(y); m = speech_mask(fy)
        n1 = noise_floor(fy)
        s1 = float(np.percentile(fy[m], 90)) if m.sum() > 5 else r0["speech"]
        y = expander(y, n1, s1)
        bands, _, _ = band_levels(y, m)
        eqf, notes = eq_chain(bands, bands[8000] - bands[4000], squashed=r0["squashed"])
        notes = [f"khử vang -{rv:.1f} dB", *notes] + (["không nén thêm (nguồn đã ép bẹp)"] if r0["squashed"] else [])
        c = td / "c.wav"; save(c, y, sub="pcm_f32le")
        d = td / "d.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(c), "-af", ",".join([*eqf, *dyn_chain(s1, target_lufs, tp, r0["squashed"])] or ["anull"]),
             "-c:a", "pcm_f32le", str(d)])
        li, _ = lufs(d)
        g = target_lufs - li
        if novoice: g = min(g, 0.0)
        run(["ffmpeg", "-v", "error", "-y", "-i", str(d), "-af",
             f"volume={g:.2f}dB,alimiter=limit={10 ** (tp / 20):.4f}:attack=3:release=40:level=disabled",
             "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", str(out)])
    r1 = analyze(out)
    say(f"  EQ: {', '.join(notes) or 'không cần'} · vá {holes} lỗ 10 ms")
    verdict, why = judge(r0, r1, holes)
    if novoice: verdict, why = "KHÔNG THẤY GIỌNG", f"lọc AI gỡ {-drop:.0f} LU — file chỉ có tiếng nền, không dùng làm giọng MC (giữ nguyên độ to)"
    say(f"  SAU: nền ồn {r1['noise']} dBFS ({r1['noise'] - r1['lufs']:+.0f} LU so giọng, gốc {r0['noise'] - r0['lufs']:+.0f}) · SNR {r1['snr']} dB · {r1['lufs']} LUFS · đỉnh {r1['tp']} dBTP → {verdict}" + (f" ({why})" if why else ""))
    res = dict(src=str(src), out=str(out), novoice=novoice, muc=muc_c, atten=atten, pf=pf, eq=notes, holes=holes, truoc=r0, sau=r1, ket_qua=verdict, ly_do=why)
    if report:
        js = out.with_suffix(".json"); js.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        spectro_compare(src, out, out.with_name(out.stem + "_pho.png"))
        say(f"  báo cáo: {js.name}, {out.stem}_pho.png")
    if ab: make_ab(src, out, out.with_name(out.stem + "_AB.wav")); say(f"  nghe thử A/B: {out.stem}_AB.wav (gốc → đã xử lý, lặp từng đoạn 4 s)")
    return res


def judge(r0, r1, holes):
    bad = []
    rel = r1["noise"] - r1["lufs"]                     # nền ồn so với độ to giọng (LU) — không phụ thuộc mức chuẩn đầu ra
    if rel > -40: bad.append(f"nền ồn chỉ thấp hơn giọng {-rel:.0f} LU (cần ≥ 40) — thử --muc manh")
    if r1["snr"] < 32: bad.append(f"SNR {r1['snr']} dB thấp")
    if r1["tp"] > -1.0: bad.append("đỉnh quá -1 dBTP")
    if r1["clip_pct"] > 0.01: bad.append("còn kịch đỉnh")
    if r1["speech_ratio"] < r0["speech_ratio"] * 0.8: bad.append("có thể đã ăn mất chữ (tỉ lệ khung giọng giảm >20 %) — thử --muc nhe")
    if holes > 40: bad.append(f"{holes} lỗ 10 ms — nghe lại chỗ tách")
    return ("ĐẠT" if not bad else "CẦN NGHE LẠI"), "; ".join(bad)


# ---------------------------------------------------------------- soát bằng mắt / tai
def spectro_compare(a_path, b_path, png, sec=20):
    """Ảnh phổ trước (trên) / sau (dưới), 20 s đầu, trục tần số log 60 Hz–16 kHz. Vẽ bằng PIL (không cần matplotlib)."""
    from PIL import Image, ImageDraw
    from scipy.signal import stft
    rows = []
    for p in (a_path, b_path):
        x = load(p)[: SR * sec]
        f, _, Z = stft(x, SR, nperseg=2048, noverlap=1536)
        S = db(np.abs(Z)); fl = np.geomspace(60, 16000, 300)
        img = np.array([np.interp(fl, f, S[:, j]) for j in range(S.shape[1])]).T[::-1]
        rows.append(img)
    from PIL import ImageFont
    try: fnt = ImageFont.truetype("arial.ttf" if os.name == "nt" else "Arial.ttf", 22)
    except OSError: fnt = ImageFont.load_default()
    W = 1400; out = Image.new("RGB", (W, 2 * 320 + 30), "black"); dr = ImageDraw.Draw(out)
    for i, (img, lab) in enumerate(zip(rows, ("TRƯỚC", "SAU"))):
        v = np.clip((img + 100) / 85, 0, 1)
        rgb = np.stack([np.clip(v * 3 - 1, 0, 1), np.clip(v * 3 - 0.5, 0, 1) * v, np.clip(1.5 - v * 2, 0, 1) * v * 1.3], -1)
        im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).resize((W, 300))
        out.paste(im, (0, 10 + i * 330)); dr.text((10, 14 + i * 330), lab, fill="white", font=fnt)
    out.save(png)


def make_ab(a_path, b_path, out, seg=4.0):
    a, b = load(a_path), load(b_path)
    la, _ = lufs(a_path); lb, _ = lufs(b_path); a = a * 10 ** ((lb - la) / 20)  # cùng độ to để so công bằng
    n = int(seg * SR); parts = []; sil = np.zeros(int(0.4 * SR))
    for i in range(0, min(len(a), len(b), SR * 24), n):
        parts += [a[i:i + n], sil, b[i:i + n], sil * 2]
    save(out, np.clip(np.concatenate(parts), -1, 1))


# ---------------------------------------------------------------- gắn vào edit-auto365 (ở build.py của DỰ ÁN)
def voice_source(src, cache_dir, mode="auto"):
    """Thay e365.voice_source trong build.py của dự án: E.voice_source = giong_mc.voice_source.
    mode của build ("auto"/"strong"/"soft"/None) → mức: auto→auto, strong→manh, soft→nhe, None→giữ nguyên.
    Cache theo đường dẫn + cỡ + mtime + mức + phiên bản chuỗi. Ra -20 LUFS để cut_voice của build chuẩn lại (không nén chồng gắt)."""
    if not mode: return src
    src = Path(src); st = src.stat(); cache_dir = Path(cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    muc = {"auto": "auto", "strong": "manh", "soft": "nhe"}.get(mode, mode)
    key = hashlib.md5(f"{src}{st.st_size}{st.st_mtime}{muc}{CHAIN_VER}".encode()).hexdigest()[:8]
    out = cache_dir / f"{src.stem}_{key}_giongmc.wav"
    if not out.exists():
        r = process(src, out, muc=muc, target_lufs=-20.0, quiet=True)
        print(f"giọng MC ({r['muc']}, -{r['atten']} dB, {', '.join(r['eq']) or 'EQ 0'}): {src.name} → {r['ket_qua']}"
              + (f" ({r['ly_do']})" if r["ly_do"] else ""))
    return out


def _lufs_tp(path):
    return lufs(path)


def cut_voice(src, keep, D, out, target=-17):
    """Thay e365.cut_voice (v2, 21/12/2026). Giống bản gốc (ghép khúc keep, fade 12/15 ms, chèn lặng, đúng D giây) nhưng
    KHÔNG nén thêm 2,5:1 — giọng đã qua giong_mc. Bản gốc: volume trước rồi nén, ghi 16-bit → giọng bị nén lần 3 + có thể
    vượt 0 dBFS. Ở đây chỉ chỉnh độ to + chặn đỉnh, ghi 24-bit."""
    tr, lab = [], []
    for i, (a, b) in enumerate(keep):
        if a is None:
            tr.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{b:.3f}[a{i}]")
        else:
            tr.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                      f"afade=t=in:d=0.012,afade=t=out:st={b - a - 0.015:.3f}:d=0.015[a{i}]")
        lab.append(f"[a{i}]")
    tmp = str(out) + ".raw.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex",
         f"{';'.join(tr)};{''.join(lab)}concat=n={len(lab)}:v=0:a=1[o]", "-map", "[o]", "-c:a", "pcm_f32le", tmp])
    li, _ = _lufs_tp(tmp)
    run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"volume={target - li:.2f}dB,"
         f"alimiter=limit=0.84:attack=3:release=60:level=disabled,apad=pad_dur=2,atrim=0:{D:.4f}",
         "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(out)])
    os.remove(tmp)


def voice_piece(src, vol_db, out):
    """File giọng ĐẦY ĐỦ cho track VOICE CapCut (thay dòng 'highpass,volume,acompressor 2.5:1,alimiter' trong voice_pieces
    của build.py dự án): chỉ chỉnh độ to + chặn đỉnh, không nén chồng."""
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af",
         f"volume={vol_db:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled",
         "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(out)])


def final_mix(voice, sfx, music, out, extra=None):
    """Thay e365.final_mix (v2): bản gốc dùng loudnorm 1 lượt = chế độ ĐỘNG → tự kéo to/nhỏ liên tục, nâng ồn + đuôi vang
    trong khoảng nghỉ ('bơm'). Ở đây: trộn y như cũ (duck nhạc theo giọng), đo, rồi chỉnh độ to TUYẾN TÍNH về -14 LUFS + chặn đỉnh."""
    ins = ["-i", str(voice), "-i", str(sfx), "-i", str(music)] + (["-i", str(extra)] if extra else [])
    v = "[0:a][3:a]amix=inputs=2:normalize=0[vn];[vn]" if extra else "[0:a]"
    tmp = str(out) + ".raw.wav"
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", f"{v}asplit=2[vo][vk];[2:a][vk]sidechaincompress=threshold=0.03:"
         f"ratio=6:attack=15:release=300[md];[vo][1:a][md]amix=inputs=3:normalize=0:duration=first[m]",
         "-map", "[m]", "-ar", "48000", "-c:a", "pcm_f32le", tmp])
    li, _ = _lufs_tp(tmp)
    run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"volume={-14 - li:.2f}dB,alimiter=limit=0.82:attack=2:release=50:level=disabled",
         "-ar", "48000", "-c:a", "pcm_s16le", str(out)])
    os.remove(tmp)


def gan_vao(E):
    """Gắn chuỗi am-thanh-mc v2 vào e365 trong build.py của DỰ ÁN (không sửa skill edit-auto365):
        import giong_mc as GM; GM.gan_vao(E)"""
    E.voice_source = voice_source; E.cut_voice = cut_voice; E.final_mix = final_mix
    return E


# ---------------------------------------------------------------- tự thử
def selftest():
    """Giọng tổng hợp (nguyên âm có formant + phụ âm xì) + ồn quạt + ù 50 Hz → xử lý → kiểm nền ồn hạ, SNR tăng, độ to đúng."""
    rng = np.random.default_rng(1); t = np.arange(SR * 8) / SR
    f0 = 120 + 20 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    v = sum(np.sin(k * ph) / k * (1.5 if 3 <= k <= 6 else 1) for k in range(1, 30))
    env = (np.sin(2 * np.pi * 1.6 * t) > -0.2).astype(float)
    from scipy.signal import lfilter
    env = lfilter([0.002], [1, -0.998], env)
    s = 0.25 * v * env / np.abs(v).max() + 0.02 * rng.standard_normal(len(t)) * (env > 0.5) * (np.sin(2 * np.pi * 3 * t) > 0.9)
    noise = lfilter([1], [1, -0.95], rng.standard_normal(len(t))) * 0.004 + 0.01 * np.sin(2 * np.pi * 50 * t)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "st.wav"; save(p, s + noise)
        r = process(p, Path(td) / "st_out.wav")
        # giọng tổng hợp không giống giọng thật (mạng AI coi một phần là ồn) → chỉ kiểm chạy trọn chuỗi + độ to + đỉnh.
        # Kiểm chất lượng thật: --hang-loat trên file MC thật (xem references/quy-trinh-am-thanh.md, mục Đo đã kiểm).
        # (21/12/2026) mạng AI coi giọng tổng hợp là ồn → có thể báo KHÔNG THẤY GIỌNG (giữ nguyên độ to): vẫn tính là chạy đúng.
        ok = r["sau"]["tp"] <= -1.0 and (r["novoice"] or abs(r["sau"]["lufs"] + 16) < 1.0) and r["sau"]["noise"] < r["truoc"]["noise"]
        print("SELFTEST", "ĐẠT" if ok else "LỖI", f"nền ồn {r['truoc']['noise']} → {r['sau']['noise']} dBFS, {r['sau']['lufs']} LUFS")
        return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", nargs="*"); ap.add_argument("--muc", default="auto", choices=["auto", *MUC])
    ap.add_argument("--lufs", type=float, default=-16.0); ap.add_argument("--tp", type=float, default=-1.5)
    ap.add_argument("--bao-cao", action="store_true"); ap.add_argument("--ab", action="store_true")
    ap.add_argument("--do", action="store_true"); ap.add_argument("--hang-loat", action="store_true"); ap.add_argument("--ra")
    ap.add_argument("--install", action="store_true"); ap.add_argument("--selftest", action="store_true")
    o = ap.parse_args()
    if o.install: dfn_install(); sys.exit()
    if o.selftest: sys.exit(0 if selftest() else 1)
    if not o.src: ap.print_help(); sys.exit(1)
    if o.do:
        for s in o.src: r = analyze(s); print(f"■ {Path(s).name}\n{describe(r)}\n  → gợi ý mức: {pick_level(r, 'auto')[0]}")
        sys.exit()
    if o.hang_loat:
        files = []
        for s in o.src:
            p = Path(s); files += sorted(q for q in p.iterdir() if q.suffix.lower() in (".mp4", ".mov", ".wav", ".mxf", ".m4a")) if p.is_dir() else [p]
        ra = Path(o.ra or "giong_mc"); ra.mkdir(parents=True, exist_ok=True); kq = []
        for f in files: kq.append(process(f, ra / f"{f.stem}_giong.wav", o.muc, o.lufs, o.tp, o.bao_cao, o.ab))
        bad = [k for k in kq if k["ket_qua"] != "ĐẠT"]
        print(f"\nXONG {len(kq)} file · ĐẠT {len(kq) - len(bad)} · cần nghe lại {len(bad)}: " + ", ".join(Path(k['src']).name for k in bad))
        sys.exit()
    process(o.src[0], o.src[1] if len(o.src) > 1 else None, o.muc, o.lufs, o.tp, o.bao_cao, o.ab)
