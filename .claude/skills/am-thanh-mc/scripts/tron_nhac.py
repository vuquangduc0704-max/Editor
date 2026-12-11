#!/usr/bin/env python3
"""Trộn nhạc nền dưới giọng MC: duck theo giọng có nhìn trước + chuẩn độ to bản mix cuối (skill am-thanh-mc, 11/12/2026).

Học từ OpenMontage (skills/creative/sound-design.md, tools/audio/audio_mixer.py, tools/analysis/audio_energy.py) — viết lại
bằng numpy/scipy/ffmpeg, KHÔNG import OpenMontage. Khác bản gốc ở chỗ: mức nhạc đặt theo LU ĐO ĐƯỢC so với giọng
(không đặt volume cố định), duck có nhìn trước (nhạc hạ TRƯỚC chữ đầu), giữ duck qua khoảng nghỉ ngắn (không "bơm"),
chuẩn độ to bằng đo BS.1770 + hạn đỉnh thật (true peak, lấy mẫu x4) thay vì loudnorm 1 lượt (loudnorm động có thể làm bơm).

Chuỗi:
  1. Đọc giọng (wav/mp4 — nên là file đã qua giong_mc.py) + nhạc, đưa về 48 kHz stereo.
  2. Chọn đoạn nhạc: nhạc dài hơn clip → tìm cửa sổ "đều và đủ năng lượng" (trung bình − 0,5 × độ lệch loudness từng giây,
     bỏ intro lặng); ngắn hơn → nối vòng, hoà âm 1,5 s ở chỗ nối.
  3. Khoét nhạc dải 2–4 kHz (mặc định -3 dB tâm 3 kHz) — nhường "dải nghe rõ chữ" cho giọng.
  4. Tìm vùng MC nói (RMS 20 ms so nền ồn), lấp khoảng nghỉ < --giu giây (không bơm giữa các chữ), nới trước --truoc giây.
  5. Đặt mức nhạc theo LU: khi nói = giọng − --duoi LU (mặc định 20), nghỉ dài/không lời = giọng − --nghi LU (mặc định 10).
     Đường gain làm mượt bất đối xứng: hạ nhanh (--xuong), lên chậm (--len). Fade vào/ra nhạc.
  6. Cộng giọng + nhạc (+ SFX nếu có) → đưa tổng về --lufs (mặc định -14) → hạn đỉnh thật ≤ --tp (mặc định -1,5 dBTP).
  7. Soát bằng ffmpeg ebur128 (đo độc lập): LUFS, đỉnh thật, LRA; đo lại khoảng cách nhạc dưới giọng khi nói / khi nghỉ.

Dùng:
  python tron_nhac.py <giọng> <nhạc> [-o mix.wav] [--lufs -14] [--tp -1.5] [--duoi 20] [--nghi 10] [--stem] [--video clip.mp4]
  python tron_nhac.py --selftest
Ra: <out>.wav (48 kHz stereo 24-bit) · <out>.json (số đo) · --stem → <out>_giong.wav + <out>_nhac.wav (cùng mức gain như bản mix,
   để đặt thành 2 track CapCut) · --video → <out>.mp4 (giữ hình, thay tiếng bằng bản mix).
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.signal import lfilter, resample_poly
from scipy.ndimage import maximum_filter1d, minimum_filter1d

if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
SR = 48000
STEP = 480  # 10 ms — bước của đường gain


# ---------------------------------------------------------------- đọc / ghi
def load(path, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "2", "-ar", str(SR)]
    if dur: cmd += ["-t", f"{dur:.3f}"]
    raw = subprocess.run(cmd + ["-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)


def save(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(path)],
                   input=np.asarray(x, np.float32).tobytes(), check=True)


# ---------------------------------------------------------------- đo độ to (ITU-R BS.1770-4, 48 kHz)
_K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585])
_K2 = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def kweight(x):
    return lfilter(*_K2, lfilter(*_K1, x, axis=0), axis=0)


def block_power(x, win=0.4, hop=0.1):
    """Công suất K-weighted (tổng các kênh) theo khối win giây, bước hop giây → (thời điểm giữa khối, công suất)."""
    k = kweight(x); p = (k ** 2).sum(axis=1)
    W, H = int(win * SR), int(hop * SR)
    if len(p) < W: return np.array([len(p) / 2 / SR]), np.array([p.mean() if len(p) else 0.0])
    c = np.concatenate([[0.0], np.cumsum(p)])
    st = np.arange(0, len(p) - W + 1, H)
    return (st + W / 2) / SR, (c[st + W] - c[st]) / W


def L(pw):
    return -0.691 + 10 * np.log10(np.maximum(pw, 1e-12))


def integrated(x):
    """Độ to tích hợp có cổng (tuyệt đối -70 LUFS, tương đối -10 LU)."""
    _, pw = block_power(x)
    pw = pw[L(pw) > -70]
    if not len(pw): return -70.0
    pw = pw[L(pw) > L(pw.mean()) - 10]
    return float(L(pw.mean()))


def true_peak(x):
    return float(20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-12))


def ebur128(path):
    """Đo độc lập bằng ffmpeg: I (LUFS), LRA (LU), đỉnh thật (dBTP)."""
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = e[e.rfind("Summary:"):]
    get = lambda key: float(s.split(key)[1].split()[0])
    return {"lufs": get("I:"), "lra": get("LRA:"), "tp": get("Peak:")}


# ---------------------------------------------------------------- nhạc nền
def pick_offset(music, dur):
    """Cửa sổ nhạc dài `dur` "đều + đủ năng lượng": max(trung bình − 0,5·độ lệch) loudness từng giây; bỏ intro lặng."""
    t, pw = block_power(music, 1.0, 1.0)
    lv = np.maximum(L(pw), -60)
    n = int(np.ceil(dur)); last = int(np.floor(len(music) / SR - dur))
    if last <= 0 or len(lv) < n: return 0.0
    best, bi = -1e9, 0
    for i in range(min(last, len(lv) - n) + 1):
        w = lv[i:i + n]; sc = w.mean() - 0.5 * w.std()
        if sc > best: best, bi = sc, i
    return float(bi)


def bed(music, n, offset, xf=1.5):
    m = music[int(offset * SR):]
    out = m.copy(); X = int(xf * SR)
    while len(out) < n:  # nối vòng có hoà âm (giống e365.music_bed)
        r = np.linspace(0, 1, X)[:, None]
        out = np.concatenate([out[:-X], out[-X:] * (1 - r) + music[:X] * r, music[X:]])
    return out[:n]


def peaking(f0, gain_db, q=1.0):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return np.array(b) / a[0], np.array(a) / a[0]


# ---------------------------------------------------------------- vùng giọng + đường gain
def speech_regions(voice, hold=1.2, pre=0.12, post=0.15, min_len=0.15):
    """Mặt nạ MC nói theo khung 10 ms. Ngưỡng = max(nền ồn + 6, p90 − 25) dB, không quá p90 − 6."""
    mono = voice.mean(axis=1); n = len(mono) // STEP
    fr = mono[: n * STEP].reshape(n, STEP)
    d = 10 * np.log10((fr ** 2).mean(axis=1) + 1e-12)
    noise = 10 * np.log10(np.mean(10 ** (np.sort(d)[: max(3, n // 10)] / 10)))
    p90 = np.percentile(d, 90)
    thr = min(max(noise + 6, p90 - 25), p90 - 6)
    m = d > thr
    g = int(hold * 100)  # lấp khoảng nghỉ ngắn hơn hold
    if g > 1: m = minimum_filter1d(maximum_filter1d(m.astype(np.uint8), g), g).astype(bool)
    # bỏ vùng quá ngắn (tiếng cạch)
    edges = np.flatnonzero(np.diff(np.concatenate([[0], m.astype(np.int8), [0]])))
    for s, e in zip(edges[::2], edges[1::2]):
        if e - s < int(min_len * 100): m[s:e] = False
    # nới: nhạc hạ TRƯỚC chữ đầu (pre) và chờ một chút sau chữ cuối (post)
    a, b = int(pre * 100), int(post * 100)
    out = m.copy()
    for k in range(1, a + 1): out[:-k] |= m[k:]
    for k in range(1, b + 1): out[k:] |= m[:-k]
    return out, {"noise_db": round(float(noise), 1), "thr_db": round(float(thr), 1)}


def gain_curve(mask, g_speech, g_rest, t_down=0.08, t_up=0.6):
    """Gain (dB) theo khung 10 ms, làm mượt bất đối xứng: hạ nhanh t_down, lên chậm t_up."""
    tgt = np.where(mask, g_speech, g_rest).astype(float)
    ad, au = 1 - np.exp(-0.01 / t_down), 1 - np.exp(-0.01 / t_up)
    out = np.empty_like(tgt); cur = tgt[0]
    for i, v in enumerate(tgt):
        cur += (v - cur) * (ad if v < cur else au); out[i] = cur
    return out


def to_samples(curve_db, n):
    t = (np.arange(len(curve_db)) + 0.5) * STEP
    return 10 ** (np.interp(np.arange(n), t, curve_db) / 20)


# ---------------------------------------------------------------- hạn đỉnh thật
def tp_limit(x, ceil_db, look=0.005, rel=0.08):
    """Limiter nhìn trước theo đỉnh thật (lấy mẫu x4). Chỉ chạm vào đỉnh vượt trần."""
    ceil = 10 ** (ceil_db / 20)
    os = np.abs(resample_poly(x, 4, 1, axis=0)).max(axis=1)
    pk = os[: len(x) * 4].reshape(-1, 4).max(axis=1)
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-12))
    if need.min() >= 1.0: return x, 0.0
    L_ = int(look * SR)
    g = minimum_filter1d(need, 2 * L_ + 1)                 # hạ trước đỉnh L_ mẫu
    a = 1 - np.exp(-1 / (rel * SR)); out = np.empty_like(g); cur = 1.0
    for i, v in enumerate(g):                               # nhả chậm
        cur = v if v < cur else cur + (v - cur) * a; out[i] = cur
    out = np.convolve(out, np.ones(L_) / L_, mode="same")   # mượt cạnh
    out = np.minimum(out, g)
    return x * out[:, None], float(20 * np.log10(out.min()))


# ---------------------------------------------------------------- trộn
def mix(voice_path, music_path, out, lufs=-14.0, tp=-1.5, duoi=20.0, nghi=10.0, giu=1.2, truoc=0.12, xuong=0.08, len_=0.6,
        khoet=3.0, bat_dau="auto", vao=0.3, ra=1.5, sfx=None, stem=False, video=None, quiet=False):
    say = (lambda *a: None) if quiet else print
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    voice = load(voice_path); n = len(voice); dur = n / SR
    music = load(music_path)
    off = pick_offset(music, dur) if bat_dau == "auto" else float(bat_dau)
    m = bed(music, n, off)
    if khoet > 0: m = lfilter(*peaking(3000, -khoet, 0.9), m, axis=0)
    mask, sd = speech_regions(voice, giu, truoc)
    fm = np.repeat(mask, STEP)[:n]
    if len(fm) < n: fm = np.concatenate([fm, np.zeros(n - len(fm), bool)])
    if not fm.any(): raise SystemExit("Không tìm thấy giọng trong file giọng.")
    V = integrated(voice[fm]) if fm.sum() > 0.4 * SR else integrated(voice)   # độ to giọng lúc nói
    M = integrated(m)                                                          # độ to nhạc (đã khoét)
    gs, gr = V - duoi - M, V - nghi - M
    curve = gain_curve(mask, gs, gr, xuong, len_)
    g = to_samples(curve, n)
    t = np.arange(n) / SR
    g *= np.clip(t / max(vao, 1e-3), 0, 1) * np.clip((dur - t) / max(ra, 1e-3), 0, 1)
    md = m * g[:, None]
    total = voice + md
    if sfx: s = load(sfx, dur); total[: len(s)] += s
    # chuẩn độ to → hạn đỉnh thật → chỉnh lại (2 vòng)
    G = 0.0; lim = 0.0
    y = total
    for _ in range(3):
        d = lufs - integrated(y); G += d; y = total * 10 ** (G / 20)
        y, lim = tp_limit(y, tp - 0.1)
        if abs(lufs - integrated(y)) < 0.2: break
    save(out, y)
    gain = 10 ** (G / 20)
    # đo lại: nhạc dưới giọng bao nhiêu khi nói / khi nghỉ dài (khối 400 ms)
    tv, pv = block_power(voice * gain); _, pm = block_power(md * gain)
    fi = np.clip((tv * 100).astype(int), 0, len(mask) - 1)
    raw_mask, _ = speech_regions(voice, 0.0, 0.0)          # vùng nói thật (không lấp, không nới)
    sp = raw_mask[fi] & (L(pv) > L(pv).max() - 30)
    longrest = ~maximum_filter1d(raw_mask.astype(np.uint8), 201).astype(bool)   # cách chữ gần nhất ≥ 1 s
    inner = (tv > vao + 0.5) & (tv < dur - ra - 0.5)
    gap_s = float(L(pv[sp].mean()) - L(pm[sp].mean())) if sp.any() else None
    rest = longrest[fi] & inner
    lv_v = L(pv[sp].mean()) if sp.any() else None
    gap_r = float(lv_v - L(pm[rest].mean())) if (rest.any() and lv_v is not None) else None
    r = {"giong": str(voice_path), "nhac": str(music_path), "ra": str(out), "dai_s": round(dur, 2), "nhac_bat_dau_s": off,
         "giong_luc_noi_lufs_goc": round(V, 1), "nhac_lufs_goc": round(M, 1), "gain_nhac_khi_noi_db": round(gs, 1),
         "gain_nhac_khi_nghi_db": round(gr, 1), "do_giong": sd, "ty_le_vung_noi": round(float(mask.mean()), 2),
         "gain_tong_db": round(G, 2), "limiter_sau_nhat_db": round(lim, 2),
         "nhac_duoi_giong_khi_noi_lu": None if gap_s is None else round(gap_s, 1),
         "nhac_duoi_giong_khi_nghi_dai_lu": None if gap_r is None else round(gap_r, 1),
         "do_ffmpeg": ebur128(out)}
    e = r["do_ffmpeg"]
    ok = abs(e["lufs"] - lufs) <= 0.5 and e["tp"] <= tp + 0.2 and (gap_s is None or abs(gap_s - duoi) <= 2.5)
    r["ket_qua"] = "ĐẠT" if ok else "CẦN NGHE LẠI"
    if stem:
        save(out.with_name(out.stem + "_giong.wav"), voice * gain)
        save(out.with_name(out.stem + "_nhac.wav"), md * gain)
    if video:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(out), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-t", f"{dur:.3f}", "-movflags", "+faststart", str(out.with_suffix(".mp4"))], check=True)
    out.with_suffix(".json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    say(f"{out.name}: {e['lufs']} LUFS · đỉnh thật {e['tp']} dBTP · LRA {e['lra']} LU · nhạc dưới giọng khi nói "
        f"{r['nhac_duoi_giong_khi_noi_lu']} LU (đích {duoi}) · khi nghỉ dài {r['nhac_duoi_giong_khi_nghi_dai_lu']} LU (đích {nghi}) · "
        f"nhạc từ giây {off:.0f} · vùng nói {r['ty_le_vung_noi']:.0%} → {r['ket_qua']}")
    return r


# ---------------------------------------------------------------- tự thử
def selftest():
    rng = np.random.default_rng(1); dur = 20; t = np.arange(dur * SR) / SR
    # "giọng": hài âm 140 Hz bật theo cụm chữ, nghỉ 0,4 s (ngắn) và 3 s (dài) — đủ để thấy duck giữ và nhả
    env = np.zeros_like(t)
    for s, e in [(1, 3.5), (3.9, 6.5), (9.5, 13), (13.3, 16.5)]: env[(t >= s) & (t < e)] = 1
    env = np.convolve(env, np.ones(480) / 480, "same")
    v = sum(np.sin(2 * np.pi * 140 * k * t) / k for k in range(1, 12)) * env * 0.2 * (1 + 0.3 * np.sin(2 * np.pi * 4 * t))
    v += rng.normal(0, 1e-4, len(t))
    mus = rng.normal(0, 0.1, (40 * SR, 2)); mus = lfilter([1], [1, -0.95], mus, axis=0) * 0.05
    with tempfile.TemporaryDirectory() as d:
        save(Path(d) / "v.wav", np.stack([v, v], 1)); save(Path(d) / "m.wav", mus)
        r = mix(Path(d) / "v.wav", Path(d) / "m.wav", Path(d) / "o.wav", quiet=True)
    e = r["do_ffmpeg"]
    ok = abs(e["lufs"] + 14) <= 0.5 and e["tp"] <= -1.3 and abs(r["nhac_duoi_giong_khi_noi_lu"] - 20) <= 2.5 \
        and r["nhac_duoi_giong_khi_nghi_dai_lu"] is not None and abs(r["nhac_duoi_giong_khi_nghi_dai_lu"] - 10) <= 3
    print("SELFTEST", "ĐẠT" if ok else "LỖI", f"{e['lufs']} LUFS, {e['tp']} dBTP, nhạc dưới giọng {r['nhac_duoi_giong_khi_noi_lu']} LU khi nói,"
          f" {r['nhac_duoi_giong_khi_nghi_dai_lu']} LU khi nghỉ dài")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("giong", nargs="?", help="file giọng MC (wav/mp4; nên là file ra của giong_mc.py)")
    ap.add_argument("nhac", nargs="?", help="file nhạc nền")
    ap.add_argument("-o", "--out", dest="out", help="file ra .wav (mặc định <giọng>_mix.wav)")
    ap.add_argument("--lufs", type=float, default=-14.0, help="độ to bản mix cuối (mặc định -14: TikTok/Reels/YouTube)")
    ap.add_argument("--tp", type=float, default=-1.5, help="trần đỉnh thật dBTP (mặc định -1,5)")
    ap.add_argument("--duoi", type=float, default=20.0, help="nhạc thấp hơn giọng bao nhiêu LU khi MC nói (luật skill: 18–22)")
    ap.add_argument("--nghi", type=float, default=10.0, help="nhạc thấp hơn giọng bao nhiêu LU ở khoảng nghỉ dài / đoạn không lời")
    ap.add_argument("--giu", type=float, default=1.2, help="khoảng nghỉ ngắn hơn (giây) vẫn giữ nhạc ở mức duck — chống bơm")
    ap.add_argument("--truoc", type=float, default=0.12, help="nhạc bắt đầu hạ trước chữ đầu bao nhiêu giây")
    ap.add_argument("--xuong", type=float, default=0.08, help="hằng số thời gian hạ nhạc (giây)")
    ap.add_argument("--len", dest="len_", type=float, default=0.6, help="hằng số thời gian nhạc lên lại (giây)")
    ap.add_argument("--khoet", type=float, default=3.0, help="cắt nhạc dải 2–4 kHz bao nhiêu dB (0 = tắt)")
    ap.add_argument("--bat-dau", default="auto", help="giây bắt đầu lấy nhạc, hoặc auto (cửa sổ đều + đủ năng lượng)")
    ap.add_argument("--vao", type=float, default=0.3, help="fade vào nhạc (giây)")
    ap.add_argument("--ra-fade", dest="ra", type=float, default=1.5, help="fade ra nhạc (giây)")
    ap.add_argument("--sfx", help="bus SFX đã đặt sẵn (wav, cùng mốc giờ với giọng) — cộng vào trước khi chuẩn độ to")
    ap.add_argument("--stem", action="store_true", help="ghi thêm <ra>_giong.wav + <ra>_nhac.wav cùng mức gain (track CapCut)")
    ap.add_argument("--video", help="ghép bản mix vào video này → <ra>.mp4")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest: sys.exit(0 if selftest() else 1)
    if not (a.giong and a.nhac): ap.error("cần <giọng> <nhạc> (hoặc --selftest)")
    out = Path(a.out) if a.out else Path(a.giong).with_name(Path(a.giong).stem + "_mix.wav")
    r = mix(a.giong, a.nhac, out, a.lufs, a.tp, a.duoi, a.nghi, a.giu, a.truoc, a.xuong, a.len_, a.khoet, a.bat_dau, a.vao, a.ra,
            a.sfx, a.stem, a.video)
    sys.exit(0 if r["ket_qua"] == "ĐẠT" else 2)


if __name__ == "__main__":
    main()
