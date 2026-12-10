"""Hiệu ứng âm tự tổng hợp (không tải file ngoài) cho clip Thủ Đức, trộn với giọng → am/giong_sfx.wav.
Tiếng tàu, xèo dầu, xe máy, chợ, chuông điện tử 2 nốt, tiếng 'pốp' khi biểu tượng bật lên. Mốc lấy từ am/moc.json (khớp file dựng).
"""
import json, re, sys, wave
from pathlib import Path
import numpy as np

D = Path(__file__).parent; SR = 48000
moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8")); T = {c["id"]: c for c in moc["cau"]}
rng = np.random.default_rng(3)


def tt(cid, tu, lan=1):
    k = 0
    for s, e, w in T[cid]["tu"]:
        if re.sub(r"[^\w]", "", w.lower()) == tu:
            k += 1
            if k == lan: return s
    raise KeyError(cid + tu)


def ts(c): return T[c]["s"]
def te(c): return T[c]["e"]


def doc_wav(p):
    with wave.open(str(p)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).mean(1)


def loc(x, lo=None, hi=None):
    """Lọc dải bằng FFT (đủ dùng cho hiệu ứng ngắn)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))


def vo(d, a=0.01, r=0.3):
    n = int(d * SR); e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e


def pop(d=0.12):
    t = np.arange(int(d * SR)) / SR; f = 700 * np.exp(-t * 18) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * 0.5


def xeo(d=1.2):
    n = rng.normal(0, 1, int(d * SR)); n = loc(n, 2500, 9000)
    cr = (rng.random(len(n)) < 0.002) * rng.normal(0, 3, len(n))           # tiếng lách tách
    x = (n * (0.6 + 0.4 * np.sin(np.arange(len(n)) / SR * 37)) + loc(cr, 1500, 8000)) * np.exp(-np.arange(len(n)) / SR * 1.5 / d)
    return x / np.abs(x).max() * 0.35 * vo(d, 0.02, 0.2)


def tau(d=2.2, vao=True):
    n = rng.normal(0, 1, int(d * SR)); r = loc(n, 40, 260); r /= np.abs(r).max()
    t = np.arange(len(n)) / SR; nhip = 0.75 + 0.25 * (np.sin(2 * np.pi * t * (5 if vao else 3)) > 0.6)
    gio = loc(rng.normal(0, 1, len(n)), 300, 2000); gio /= np.abs(gio).max()
    x = (r * nhip * 0.8 + gio * 0.25) * vo(d, 0.5, 0.8)
    if vao:                                                                  # tiếng phanh rít nhẹ cuối
        s = np.sin(2 * np.pi * np.cumsum(2600 + 120 * np.sin(t * 9)) / SR) * 0.06 * np.clip((t - d + 0.9) / 0.3, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
        x = x + s
    return x * 0.5


def xe_may(d):
    t = np.arange(int(d * SR)) / SR; x = np.zeros_like(t)
    for f0, ph in ((92, 0), (118, 1.3), (77, 2.1)):
        f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 0.4 * t + ph)); x += np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    x = loc(x + rng.normal(0, 0.2, len(t)), 60, 900); x /= np.abs(x).max()
    return x * 0.22 * vo(d, 0.8, 1.0)


def cho(d):
    x = np.zeros(int(d * SR))
    for k in range(int(d * 6)):                                             # nhiều 'giọng' mờ (nhiễu lọc dải giọng nói, bật tắt)
        s = int(rng.random() * (len(x) - SR // 2)); L = int(SR * (0.2 + 0.4 * rng.random()))
        g = loc(rng.normal(0, 1, L), 250 + 300 * rng.random(), 1400 + 900 * rng.random())
        t = np.arange(L) / SR; g *= np.sin(np.pi * t / t[-1]) * (0.6 + 0.4 * np.sin(2 * np.pi * (4 + 3 * rng.random()) * t))
        x[s:s + L] += g
    x /= np.abs(x).max(); return x * 0.18 * vo(d, 0.6, 0.8)


def chuong(f):
    t = np.arange(int(1.3 * SR)) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9)
    return x * np.exp(-t * 3.2) * 0.32 * vo(1.3, 0.004, 0.05)


def vao(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g


if __name__ == "__main__":
    giong = doc_wav(D / "am" / "giong.wav"); n = int((moc["dai"] + 0.5) * SR)
    fx = np.zeros(n)
    # mở đầu: tàu – dầu chiên – chợ, theo lời
    vao(fx, pop(), tt("h1", "ga") - 0.1); vao(fx, tau(1.4, False), tt("h1", "ga") - 0.15, 0.7)
    vao(fx, pop(), tt("h2", "cá") - 0.1); vao(fx, xeo(1.3), tt("h2", "cá") - 0.05, 0.8)
    vao(fx, pop(), tt("h3", "nhớ") - 0.1); vao(fx, cho(1.6), tt("h3", "nhớ") - 0.1, 1.0)
    # ga: xe máy, tàu vào, chuông 2 nốt
    t_xe = tt("g3", "xe") - 0.25; vao(fx, xe_may(ts("v1") - 0.6 - t_xe), t_xe)
    vao(fx, tau(2.4, True), tt("g4", "đoàn") - 0.3, 0.9)
    vao(fx, pop(), tt("g5", "gặp")); vao(fx, pop(), tt("g5", "dưới"))
    vao(fx, chuong(1318.5), te("g5") + 0.2); vao(fx, chuong(1046.5), te("g5") + 0.55)
    # Võ Văn Ngân: cá viên trượt vào que + xèo nhỏ dần, bong bóng tin nhắn
    for k in range(2):
        for j in range(4): vao(fx, pop(0.08), ts("v1") + 0.1 + k * 0.55 + j * 0.3 + 0.25, 0.6)
    vao(fx, xeo(2.2), ts("v1") + 0.05, 0.9)
    vao(fx, pop(), tt("v2", "ăn") - 0.05, 1.2)
    # chợ: bên trong có tiếng mua bán
    t_vao = tt("c5", "lại") - 0.05 + 0.6; vao(fx, cho(te("c6") - t_vao + 0.6), t_vao, 1.3)
    vao(fx, pop(), te("k2") + 0.3, 1.2)
    x = giong[:n] if len(giong) >= n else np.r_[giong, np.zeros(n - len(giong))]
    out = x + fx * 0.55
    out = out / max(1.0, np.abs(out).max() / 0.98)
    with wave.open(str(D / "am" / "giong_sfx.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    print("ok", round(len(out) / SR, 2), "s")
