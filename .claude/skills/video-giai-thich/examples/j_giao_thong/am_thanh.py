"""Hiệu ứng âm tự tổng hợp cho clip kẹt xe Thủ Đức → am/giong_sfx.wav; nhạc nền ngắt trước câu chốt → am/nhac_cat.wav.
Xe máy, phanh, còi, tiếng đồng hồ tua, 'pốp' khi chữ bật, chuông đèn xanh, tiếng đóng dấu. Mốc lấy từ am/moc.json (khớp file dựng).
"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

D = Path(__file__).parent; SR = 48000
moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8")); T = {c["id"]: c for c in moc["cau"]}
rng = np.random.default_rng(5)
NHAC = str(D / "nhac.mp3")   # đặt nhạc nền (giấy phép miễn phí) cạnh file


def tt(cid, tu, lan=1):
    k = 0
    for s, e, w in T[cid]["tu"]:
        if re.sub(r"[^\w]", "", w.lower()).startswith(tu):
            k += 1
            if k == lan: return s
    raise KeyError(cid + tu)


def ts(c): return T[c]["s"]
def te(c): return T[c]["e"]


def doc_wav(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()), w.getframerate()


def loc(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


def vo(d, a=0.01, r=0.3):
    n = int(d * SR); e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e


def pop(d=0.12):
    t = np.arange(int(d * SR)) / SR; f = 700 * np.exp(-t * 18) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.5


def xe_may(d):
    t = np.arange(int(d * SR)) / SR; x = np.zeros_like(t)
    for f0, ph in ((92, 0), (118, 1.3), (77, 2.1)):
        f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 0.4 * t + ph)); x += np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    x = loc(x + rng.normal(0, 0.2, len(t)), 60, 900); x /= np.abs(x).max()
    return x * 0.22 * vo(d, 0.6, 0.6)


def phanh(d=0.7):
    t = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * np.cumsum(2900 + 260 * np.sin(t * 23) - 600 * t) / SR) * 0.10
    x += loc(rng.normal(0, 1, len(t)), 1500, 6000) * 0.05
    return x * vo(d, 0.03, 0.25)


def coi(d=0.35, f=420):
    t = np.arange(int(d * SR)) / SR
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * t)) * 0.5
    return loc(x, 200, 3000) * 0.13 * vo(d, 0.01, 0.05)


def tich(n=8, nhanh=0.06):
    out = np.zeros(int((n * nhanh + 0.1) * SR))
    for k in range(n):
        tk = np.arange(int(0.025 * SR)) / SR; c = np.sin(2 * np.pi * 3200 * tk) * np.exp(-tk * 260) * 0.35
        i = int(k * nhanh * SR); out[i:i + len(c)] += c
    return out


def chuong(f=1318.5):
    t = np.arange(int(1.0 * SR)) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
    return x * np.exp(-t * 4) * 0.28 * vo(1.0, 0.004, 0.05)


def dong_dau():
    t = np.arange(int(0.35 * SR)) / SR
    x = np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 9) + 50) / SR) * np.exp(-t * 14) * 0.9
    return x + loc(rng.normal(0, 1, len(t)), 200, 2500) * np.exp(-t * 40) * 0.25


def vut(d=0.6):
    n = rng.normal(0, 1, int(d * SR)); t = np.arange(len(n)) / SR
    x = loc(n, 400, 5000) * np.sin(np.pi * t / d) ** 2
    return x / np.abs(x).max() * 0.16


def pho(d):
    """Ồn đường phố: xe máy nhiều chiếc + còi lác đác."""
    x = xe_may(d) * 1.2 + xe_may(d) * 0.8
    for k in range(int(d / 1.6)):
        vao_(x, coi(0.18 + 0.2 * rng.random(), 380 + 140 * rng.random()), rng.random() * (d - 0.5), 0.6)
    return x


def vao_(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g


if __name__ == "__main__":
    g, sr = doc_wav(D / "am" / "giong.wav"); giong = g.mean(1)
    n = int((moc["dai"] + 0.5) * SR); fx = np.zeros(n); v = lambda x, t, gg=1.0: vao_(fx, x, t, gg)
    # mở đầu: xe chạy → tua đồng hồ lùi → phanh sau xe buýt → còi → tua tới → đóng dấu
    v(xe_may(ts("h3") + 1.2), 0.0, 0.9)
    v(tich(10, 0.05), tt("h2", "sớm"), 0.8)
    v(phanh(), ts("h3") + 0.55, 1.0)
    v(tich(14, 0.04), tt("h3", "tới"), 0.8)
    v(coi(0.25), tt("h3", "kẹt"), 0.9); v(coi(0.4, 380), tt("h3", "kẹt") + 0.32, 0.8)
    v(dong_dau(), tt("h3", "tới") + 0.5, 1.0)
    # bản đồ
    v(vut(0.8), ts("g1") - 0.4, 1.0)
    v(pho(te("g3") - ts("g2")) * 0.5, ts("g2"), 0.8)
    v(pop(), tt("g3", "quốc"), 1.0); v(pop(), tt("g3", "phạm"), 1.0)
    v(vut(0.7), ts("q1") - 0.4, 0.9)
    v(pho(ts("p1") - ts("q2")), ts("q2"), 0.9)
    v(pop(), tt("q3", "đoạn"), 1.0); v(coi(0.3), tt("q4", "nhích"), 0.9); v(dong_dau(), tt("q4", "nhích"), 0.7)
    v(vut(0.7), ts("p1") - 0.4, 0.9)
    v(pho(ts("d1") - ts("p2")), ts("p2"), 0.8)
    v(pop(), tt("p2", "thủ"), 1.0); v(pop(), tt("p2", "gò"), 1.0); v(pop(), tt("p3", "phan"), 1.0)
    v(chuong(1318.5), tt("p4", "xanh"), 1.0)
    # ví dụ minh hoạ: chuông mỗi lần đèn xanh, pốp bộ đếm
    sys.path.insert(0, str(D)); import dung_ketxe as K
    for a0, a1, g0, g1 in K._chu_ky(): v(chuong(1174.7), g0, 0.8); v(xe_may(1.2) * 0.6, g0, 0.7)
    v(pop(), tt("d2", "bốn"), 1.0); v(pop(), tt("d2", "ba"), 1.0); v(pop(), tt("d3", "dư"), 1.0)
    v(dong_dau(), tt("d4", "xếp"), 0.7); v(chuong(1318.5), tt("d5", "đèn"), 0.9); v(dong_dau(), tt("d5", "đứng"), 0.8)
    # kết
    v(vut(0.7), ts("k1") - 0.4, 0.9); v(xe_may(1.0) * 0.7, tt("k1", "chút") - 0.4, 0.8); v(pop(), tt("k3", "điểm"), 1.1)
    x = giong[:n] if len(giong) >= n else np.r_[giong, np.zeros(n - len(giong))]
    out = x + fx * 0.5; out = out / max(1.0, np.abs(out).max() / 0.98)
    with wave.open(str(D / "am" / "giong_sfx.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    # nhạc: ngắt từ đầu câu chốt tới hết câu, vào lại đúng lúc đóng dấu
    tam = D / "am" / "nhac_goc.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", NHAC, "-ac", "2", "-ar", str(SR), str(tam)], check=True)
    m, _ = doc_wav(tam)
    c0, c1 = ts("h3") - 0.05, tt("h3", "tới") + 0.5
    tg = np.arange(len(m)) / SR
    env = np.clip(np.maximum((c0 - tg) / 0.08, (tg - c1) / 0.05), 0, 1)
    m = m * env[:, None]
    with wave.open(str(D / "am" / "nhac_cat.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes())
    print("ok", round(len(out) / SR, 2), "s; nhac cat", round(c0, 2), "->", round(c1, 2))
