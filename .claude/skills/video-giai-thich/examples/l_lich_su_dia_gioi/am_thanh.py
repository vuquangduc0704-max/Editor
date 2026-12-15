"""Hiệu ứng âm tự tổng hợp (giấy, pốp, tích tắc, dấu, gắp thú) + nhạc (hạ ở câu đố và câu hỏi tên hiệu)."""
import sys, subprocess, wave
from pathlib import Path
import numpy as np
D = Path(__file__).parent; sys.path.insert(0, str(D)); import dung_nguongoc as K
SR = 48000; rng = np.random.default_rng(5); ts, te, tt = K.ts, K.te, K.tt
DAI = K.MOC()["dai"]; n = int((DAI + .5) * SR); fx = np.zeros(n)
NHAC = str(D / "nhac_goc.mp3")   # Mixkit "Midnight Funk" — miễn phí, chưa dùng
def loc(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), len(x))
def tg(d): return np.arange(int(d * SR)) / SR
def pop(): t = tg(.12); return np.sin(2 * np.pi * np.cumsum(700 * np.exp(-t * 18) + 180) / SR) * np.exp(-t * 30) * .5
def tich(f=2400): t = tg(.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 120) * .5
def dau(): t = tg(.35); return np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t * 9) + 50) / SR) * np.exp(-t * 14) * .9 + loc(rng.normal(0, 1, len(t)), 200, 2500) * np.exp(-t * 40) * .25
def giay(d=.45):
    t = tg(d); x = loc(rng.normal(0, 1, len(t)), 1500, 9000) * np.sin(np.pi * t / d) ** 1.5 * (.6 + .4 * np.abs(np.sin(t * 60))); return x / np.abs(x).max() * .22
def chuong(f=1318.5): t = tg(.9); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)) * np.exp(-t * 5) * .26
def may(d=.6): t = tg(d); return np.sign(np.sin(2 * np.pi * np.cumsum(160 + 60 * t / d) / SR)) * .05 * np.sin(np.pi * t / d)
def v(x, t, g=1.0):
    i = int(t * SR); j = min(n, i + len(x))
    if 0 <= i < j: fx[i:j] += x[:j - i] * g
for k in range(1, 6): v(giay(), K.bat_dau(k), 1.1)
for t in (.45, .7): v(dau(), t, .5)
for k in range(4): v(tich(2400 if k % 2 else 1900), te("h1") + k * .48, .9)
v(chuong(), ts("h2") - .1); v(may(), ts("h2") - .1)
v(giay(.6), ts("s1") + .2, 1.2); v(chuong(1568), tt("s3", "chợ"), .6)
for a in (("h1", "chưa"), ("h2", "sài"), ("h2", "trăm"), ("s1", "một"), ("s1", "nguyễn"), ("s4", "quận"), ("t1", "thủ"), ("t1", "đức"), ("t1", "đâu"), ("t2", "tạ"),
          ("t2", "thủ"), ("t3", "người"), ("t5", "bia"), ("t5", "bài"), ("t5", "giống"), ("b1", "câu"), ("b2", "đức"), ("b2", "tên"), ("q2", "chính"), ("q2", "huyện"), ("q3", "chín"), ("q4", "thủ"),
          ("p1", "hai"), ("p2", "phường"), ("p2", "một"), ("p3", "anh"), ("p4", "danh")): v(pop(), tt(*a), .9)
v(pop(), ts("s4") + .15, .9); v(giay(.5), tt("t3", "đặt"), .9)
for a in (("s4", "trước"), ("t4", "lạ"), ("t5", "khác"), ("b3", "bàn"), ("q2", "ba"), ("q4", "giữ"), ("p1", "thành")): v(dau(), tt(*a), .75)
for k in range(12): v(tich(3000), ts("q2") + k * .1, .35)
v(giay(.5), tt("q2", "ba") - .1, 1.1); v(giay(.5), tt("p1", "hợp") - .1, 1.1)
for k in range(5): v(pop(), ts("p4") + .18 * k, .5)
v(chuong(), te("p4") + .2, .7); v(chuong(1760), te("p4") + .4, .7)
with wave.open(str(D / "am" / "giong.wav")) as w: g = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
x = np.zeros(n); x[:min(n, len(g))] = g[:n]; k = 1 / max(1, np.abs(x + fx * .5).max() / .98)
def ghi(ten, y, ch=1):
    with wave.open(str(D / "am" / ten), "wb") as w: w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
ghi("giong_sfx.wav", (x + fx * .5) * k); ghi("giong_tach.wav", x * k); ghi("sfx_tach.wav", fx * .5 * k)
r = subprocess.run(["ffmpeg", "-v", "error", "-i", NHAC, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
m = np.frombuffer(r, np.float32).reshape(-1, 2)[:n].copy(); t = np.arange(len(m)) / SR; e = np.ones(len(m))
for a, b in ((te("h1") + .05, ts("h2") - .1), (te("b2") + .05, ts("b3") - .05)): e = np.minimum(e, np.clip(np.maximum((a - t) / .1, (t - b) / .06), .12, 1))
ghi("nhac.wav", m * e[:, None], 2); print("ok", DAI)
