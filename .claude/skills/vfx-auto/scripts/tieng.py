"""Tiếng hiệu ứng TỰ TỔNG HỢP (không dùng mẫu của ai → không vướng bản quyền). python tieng.py t.json --ra sfx.wav [--tach thư_mục]
t.json: {"dai":20.7,"tieng":[{"loai":"va","t":4.14,"manh":1}]} · t = lúc tiếng "trúng" (dang: lúc kết thúc).
Loại: vut (vụt qua, dai .45) · va (va trầm có đuôi) · dang (dâng lên, dai 1.6) · dien (điện xẹt, dai .6) · bat (đèn bật tách + ù nhẹ) · kim (kim loại lách cách khi tháo linh kiện) · ap (ù trầm nền, dai)"""
import argparse, json, sys, wave
from pathlib import Path
import numpy as np
SR = 48000
def quet(dai, f, rong, r):                                   # nhiễu trắng lọc quanh tần số f(u) thay đổi theo thời gian
    n = int(dai * SR); N, h = 2048, 512; x = r.normal(0, 1, n + 2 * N); o = np.zeros(n + 2 * N); w = np.hanning(N); fr = np.maximum(np.fft.rfftfreq(N, 1 / SR), 1)
    for i in range(0, n + N, h): u = min(1, max(0, (i - N / 2) / n)); o[i:i+N] += np.fft.irfft(np.fft.rfft(x[i:i+N] * w) * np.exp(-(np.log2(fr / f(u)) / rong)**2)) * w
    o = o[N // 2:N // 2 + n]; return o / (np.abs(o).max() + 1e-9)
def vut(e, r): d = e.get("dai", .45); u = np.arange(int(d * SR)) / (d * SR); g = np.exp(-((u - .5) / .19)**2); x = quet(d, lambda u: 500 * 2**(3.1 * np.exp(-((u - .5) / .25)**2)), .8, r) * g; p = np.clip(u * 1.4 - .2, 0, 1); p = p if e.get("huong", 1) < 0 else 1 - p; return np.stack([x * np.sqrt(1 - p * .85), x * np.sqrt(.15 + p * .85)], 1) * .55, d / 2
def va(e, r):
    d = e.get("dai", 1.8); t = np.arange(int(d * SR)) / SR; f = 36 + 95 * np.exp(-t * 22); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2); x = np.tanh(x * 1.8) * .8; n = quet(d, lambda u: 2600 * 2**(-4.2 * u**.5), 1.1, r) * np.exp(-t * 6) * .38; c = quet(d, lambda u: 3800, 1., r) * np.exp(-t * 95) * .5
    return np.stack([x + n + c, x + np.roll(n, 480) + c], 1) * .85, 0
def dang(e, r): d = e.get("dai", 1.6); u = np.arange(int(d * SR)) / (d * SR); x = quet(d, lambda u: 260 * 2**(4.6 * u), .7, r) * .6 + np.sin(2 * np.pi * np.cumsum(70 * 2**(2.1 * u)) / SR) * .28; x *= u**2.4 * np.minimum(1, (1 - u) * d / .012); return np.stack([x, np.roll(x, 260)], 1) * .5, d
def dien(e, r):
    d = e.get("dai", .6); n = int(d * SR); t = np.arange(n) / SR; g = np.repeat(r.random(int(d * 45) + 2) > .42, SR // 45)[:n].astype(float); g = np.convolve(g, np.ones(60) / 60, "same"); x = quet(d, lambda u: 5200, .9, r) * (np.abs(np.sin(2 * np.pi * 100 * t))**6 * .8 + .2) * g * np.minimum(1, (d - t) / .08); return np.stack([x, np.roll(x, 90) * .8], 1) * .32, 0
def bat(e, r): d = .9; t = np.arange(int(d * SR)) / SR; c = quet(d, lambda u: 2900, .8, r) * np.exp(-t * 160); h = (np.sin(2 * np.pi * 120 * t) + .5 * np.sin(2 * np.pi * 240 * t)) * np.exp(-t * 4) * .22 * np.minimum(1, t / .02); s = np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 7) * .07 * np.minimum(1, t / .01); x = c + h + s; return np.stack([x, x], 1) * .6, 0
def kim(e, r):
    d = .5; t = np.arange(int(d * SR)) / SR; g = e.get("cao", 1.) * r.uniform(.92, 1.08); x = sum(a * np.sin(2 * np.pi * f * g * t + r.random() * 6) * np.exp(-t * k) for f, a, k in ((1870, .5, 22), (3140, .4, 30), (4730, .3, 38), (6910, .18, 55))) + quet(d, lambda u: 5000, .8, r) * np.exp(-t * 130) * .7; p = r.uniform(.3, .7); return np.stack([x * (1 - p), x * p], 1) * .42 * np.minimum(1, t / .001)[:, None], 0
def ap(e, r): d = e.get("dai", 4.); t = np.arange(int(d * SR)) / SR; x = (np.sin(2 * np.pi * 41 * t) + .5 * np.sin(2 * np.pi * 61.5 * t + 1)) * (.8 + .2 * np.sin(t * 2)) * np.minimum(1, t / 1.) * np.minimum(1, (d - t) / .25); return np.stack([x, x], 1) * .3, 0
LOAI = {f.__name__: f for f in (vut, va, dang, dien, bat, kim, ap)}
def ghi(p, x): x = np.tanh(x * .95) / .95; w = wave.open(str(p), "wb"); w.setparams((2, 2, SR, 0, "NONE", "")); w.writeframes((np.clip(x, -1, 1) * 32000).astype("<i2").tobytes()); w.close()
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("spec"); a.add_argument("--ra", required=True); a.add_argument("--tach", help="xuất thêm từng tiếng 1 file (CapCut)"); a = a.parse_args(); s = json.loads(Path(a.spec).read_text(encoding="utf-8-sig")); o = np.zeros((int(s["dai"] * SR), 2))
    for i, e in enumerate(s["tieng"]):
        if e["loai"] not in LOAI: raise SystemExit(f"Không có tiếng '{e['loai']}'. Có: {', '.join(LOAI)}")
        x, moc = LOAI[e["loai"]](e, np.random.default_rng(i + 11)); x = x * e.get("manh", 1); j = int((e["t"] - moc) * SR); b = max(0, -j); j = max(0, j); n = min(len(x) - b, len(o) - j)
        if n > 0: o[j:j+n] += x[b:b+n]
        if a.tach: Path(a.tach).mkdir(parents=True, exist_ok=True); ghi(Path(a.tach) / f"{i+1:02d}_{e['loai']}_{max(0, e['t'] - moc):.2f}s.wav", x)
    ghi(a.ra, o); print("RA:", a.ra, f"đỉnh {np.abs(o).max():.2f}")
