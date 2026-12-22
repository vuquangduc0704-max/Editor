"""Học video mẫu → công thức dựng, so bản nháp với công thức, áp công thức vào nhạc mới.
  python hoc_mau.py hoc mau.mp4 --ten teaser_den --ra thu_muc      → thu_vien/teaser_den.json + bảng khung hình từng cảnh (.jpg) + tóm tắt (.md)
  python hoc_mau.py so-sanh nhap.mp4 --mau teaser_den              → chỗ nào lệch mẫu, nên sửa gì
  python hoc_mau.py ap-dung --mau teaser_den --nhac bai.mp3 --dai 20 [--tu-giay 12] --ra khung.json   → danh sách cảnh, mối cắt đúng phách
  python hoc_mau.py danh-sach
Đo được: nhịp cắt, chuyển động máy, màu, nhạc. KHÔNG đo được: kiểu chữ, bố cục, ý kể chuyện → Claude xem bảng khung hình rồi ghi vào mục "nhan_xet"."""
import argparse, json, math, re, subprocess, sys
from pathlib import Path
import cv2, numpy as np
KHO = Path(__file__).resolve().parent.parent / "thu_vien"; SR = 22050
def tin(p):
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)], capture_output=True, text=True, encoding="utf-8", check=True).stdout); v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None); r = dict(dai=float(d["format"]["duration"]), tieng=any(s["codec_type"] == "audio" for s in d["streams"]))
    if v:
        a, b = map(int, v["avg_frame_rate"].split("/")); w, h = v["width"], v["height"]; xoay = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
        if xoay in (90, 270): w, h = h, w
        r.update(w=w, h=h, fps=a / b)
    return r
# ---------- tiếng ----------
def am_thanh(p, tu=0., dai=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(tu), *(["-t", str(dai)] if dai else []), "-i", str(p), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]; x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32)
    n, hop = 1024, 256; k = (len(x) - n) // hop
    if k < 200: return dict(bpm=None, phach=[], doan=[])
    S = np.empty((k, n // 2 + 1), np.float32); w = np.hanning(n).astype(np.float32)
    for i in range(0, k, 4000): j = np.arange(i, min(k, i + 4000)); S[j] = np.abs(np.fft.rfft(x[j[:, None] * hop + np.arange(n)] * w, axis=1))
    L = np.log1p(20 * S); F = np.clip(L[1:] - L[:-1], 0, None); fr = SR / hop; f = np.fft.rfftfreq(n, 1 / SR); tram = F[:, f < 180].mean(1); o = F.mean(1) + .8 * tram; g = np.ones(int(fr * .8)) / int(fr * .8); o = np.clip(o - np.convolve(o, g, "same"), 0, None); o /= o.std() + 1e-9
    m = len(o); tu_tq = lambda v: np.fft.irfft(np.abs(np.fft.rfft(v, 2 * m))**2)[:m] / np.arange(m, 0, -1); tr = np.clip(tram - np.convolve(tram, g, "same"), 0, None); tr /= tr.std() + 1e-9; A = tu_tq(o) + 2 * tu_tq(tr); ung = np.arange(70, 180, .1); lag = lambda q: np.interp(60 * fr / ung * q, np.arange(m), A); diem = (lag(1) + .6 * lag(2) + .4 * lag(4) + .3 * lag(8)) * np.exp(-.5 * (np.log2(ung / 122) / .6)**2); bpm = ung[diem.argmax()]
    t = np.arange(m) / fr; tot = (-1, 0, bpm)                 # tinh chỉnh nhịp + pha: tổng độ gõ tại lưới phách lớn nhất
    for b in np.arange(bpm - .6, bpm + .61, .05):
        T = 60 / b; G = np.arange(0, t[-1], T)
        for ph in np.arange(0, T, .012):
            v = np.interp(G + ph, t, o).mean()
            if v > tot[0]: tot = (v, ph, b)
    _, ph, bpm = tot; T = 60 / bpm; G = np.arange(0, t[-1], T); khac = [np.interp(G + q, t, o).mean() for q in np.arange(0, T, .012) if .2 * T < abs(q - ph) < .8 * T]; mo_ho = bool(max(khac) > .8 * tot[0])      # nhạc đảo phách: 2 vị trí phách mạnh gần bằng nhau
    phach = [round(float(v) + n / SR, 3) for v in np.arange(ph, t[-1], 60 / bpm)]; cs = np.r_[0, np.cumsum(x.astype(np.float64)**2)]; j = np.arange(0, len(x), SR // 2); lo, hi = np.clip(j - SR // 2, 0, len(x)), np.clip(j + SR // 2, 0, len(x)); e = np.sqrt((cs[hi] - cs[lo]) / (hi - lo)); db = 20 * np.log10(e + 1e-6); a, b = np.percentile(db, [10, 95]); muc = np.clip((db - a) / max(3, b - a), 0, 1); nhay = np.convolve(db, [1, 1, 0, -1, -1], "same") / 2
    return dict(bpm=round(float(bpm), 1), phach=phach, nang_luong=[round(float(v), 2) for v in muc], cao_trao=round(float(np.argmax(nhay[2:-2]) + 2) / 2, 1) if len(nhay) > 6 else None, ro_nhip=round(float(tot[0]), 2), mo_ho=mo_ho)
def lufs(p):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr; m = re.findall(r"I:\s+(-?[\d.]+) LUFS", s); return float(m[-1]) if m else None
# ---------- hình ----------
def doc_hinh(p, i, canh=256):
    k = canh / max(i["w"], i["h"]); w, h = (max(2, round(i[x] * k / 2) * 2) for x in ("w", "h")); fps = min(30, i["fps"]); c = ["ffmpeg", "-v", "error", "-i", str(p), "-an", "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    b = subprocess.run(c, capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3), fps
def moi_cat(F, fps):
    """Cắt = khác biệt màu + sáng nhảy vọt so với 0,5 s xung quanh. Loé sáng 1–3 khung rồi quay lại cảnh cũ không tính là cắt."""
    Hs = []
    for f in F: q = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); H = cv2.calcHist([q], [0, 2], None, [12, 12], [0, 180, 0, 256]); Hs.append(cv2.normalize(H, None, 1, 0, cv2.NORM_L1).ravel())
    Hs = np.array(Hs); G = np.array([cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (32, 32), interpolation=cv2.INTER_AREA) for f in F], np.float32) / 255
    kc = lambda a, b: np.abs(Hs[a] - Hs[b]).sum() / 2 + 1.6 * np.abs(G[a] - G[b]).mean(); d = np.array([0] + [kc(i - 1, i) for i in range(1, len(F))]); r = int(fps * .25) + 1; cat = []
    for i in range(1, len(F)):
        lc = np.r_[d[max(1, i - r):i], d[i+1:i + r + 1]]
        if d[i] < .20 or d[i] < 2.6 * (np.median(lc) + .02) or d[i] < d[max(1, i - 3):i + 4].max(): continue
        if any(i + j < len(F) and kc(i - 1, i + j) < .35 * d[i] for j in (2, 3, 4)): continue
        if not cat or i - cat[-1] >= max(3, fps * .12): cat.append(i)
    return [0, *cat, len(F)]
def may_quay(F, fps):
    """Chuyển động máy từ điểm đặc trưng: phóng %/s, lia % bề ngang/s, rung; tốc độ hình để nhận speed ramp."""
    b = max(1, round(fps / 12)); I = list(range(0, len(F) - b, b)); Z, X, Y, V = [], [], [], []
    for i in I:
        a, c = (cv2.cvtColor(F[j], cv2.COLOR_BGR2GRAY) for j in (i, i + b)); p = cv2.goodFeaturesToTrack(a, 120, .01, 6)
        if p is None or len(p) < 10: continue
        q, s, _ = cv2.calcOpticalFlowPyrLK(a, c, p, None, winSize=(21, 21)); s = s.ravel() == 1
        if s.sum() < 10: continue
        V.append(np.median(np.linalg.norm((q - p)[s], axis=-1))); M, _ = cv2.estimateAffinePartial2D(p[s], q[s], ransacReprojThreshold=1.5)
        if M is None: continue
        h, w = a.shape; t = M @ [w / 2, h / 2, 1] - [w / 2, h / 2]; Z.append(math.hypot(M[0, 0], M[1, 0]) - 1); X.append(t[0] / w); Y.append(t[1] / w)
    if len(Z) < 2: return dict(kieu="không rõ", phong=0, ngang=0, doc=0, rung=0, ramp=1)
    k = fps / b; z, x, y = (float(np.median(v)) * k * 100 for v in (Z, X, Y)); ru = float(np.std(np.diff(X)) + np.std(np.diff(Y))) * k * 100; V = np.array(V); ramp = float((np.percentile(V, 90) + .4) / (np.percentile(V, 15) + .4)) if len(V) >= 6 and np.percentile(V, 90) > 2.5 else 1.
    ki = "phóng vào" if z > 2.5 and z > abs(x) * .5 else "lùi ra" if z < -2.5 and -z > abs(x) * .5 else "lia/lướt ngang" if abs(x) > 3 and abs(x) >= abs(y) else "nâng/hạ máy" if abs(y) > 3 else "gần như đứng yên"
    return dict(kieu=ki, phong=round(z, 1), ngang=round(x, 1), doc=round(y, 1), rung=round(ru, 1), ramp=round(ramp, 1))
def mau_sac(F):
    q = np.concatenate([cv2.resize(f, (48, 48), interpolation=cv2.INTER_AREA).reshape(-1, 3) for f in F]); L = cv2.cvtColor(q[None], cv2.COLOR_BGR2LAB)[0].astype(np.float32); y = L[:, 0] / 2.55; s = np.hypot(L[:, 1] - 128, L[:, 2] - 128)
    return dict(sang=round(float(y.mean()), 1), toi=round(float(np.percentile(y, 5)), 1), choi=round(float(np.percentile(y, 95)), 1), dam=round(float(s.mean()), 1), am=round(float((L[:, 2] - 128).mean()), 1))
def bang_mau(F, n=5):
    q = np.concatenate([cv2.resize(f, (32, 32), interpolation=cv2.INTER_AREA).reshape(-1, 3) for f in F]).astype(np.float32); cv2.setRNGSeed(1); _, l, c = cv2.kmeans(q, n, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS); d = np.bincount(l.ravel(), minlength=n) / len(l); return [["#%02X%02X%02X" % tuple(int(v) for v in c[i][::-1]), round(float(d[i]), 2)] for i in np.argsort(-d)]
def phan_tich(p):
    i = tin(p)
    if "w" not in i: raise SystemExit("File không có hình")
    if i["dai"] > 600: raise SystemExit("Clip dài hơn 10 phút — cắt đoạn cần học trước (ffmpeg -ss … -t …)")
    F, fps = doc_hinh(p, i); c = moi_cat(F, fps); canh = []
    for a, b in zip(c, c[1:]): canh.append(dict(t=round(a / fps, 2), dai=round((b - a) / fps, 2), may=may_quay(F[a + 1:b - 1] if b - a > 5 else F[a:b], fps), mau=mau_sac(F[np.linspace(a, b - 1, min(4, b - a)).astype(int)])))
    D = np.array([x["dai"] for x in canh]); lay = F[np.linspace(0, len(F) - 1, 60).astype(int)]; r = dict(nguon=Path(p).name, khung=f"{i['w']}x{i['h']}", fps=round(i["fps"], 2), dai=round(i["dai"], 2), so_canh=len(canh), canh_tb=round(float(D.mean()), 2), canh_giua=round(float(np.median(D)), 2), canh_ngan=round(float(D.min()), 2), canh_dai=round(float(D.max()), 2), cat_moi_phut=round(60 * (len(D) - 1) / i["dai"], 1))
    q = [sum(i["dai"] * k / 4 <= x["t"] < i["dai"] * (k + 1) / 4 for x in canh) for k in range(4)]; r["canh_theo_phan_tu"] = q; ks = [x["may"]["kieu"] for x in canh]; r["may_quay"] = {k: round(float(sum(d for d, z in zip(D, ks) if z == k) / D.sum()), 2) for k in sorted(set(ks), key=lambda k: -ks.count(k))}; r["ty_le_speed_ramp"] = round(float(np.mean([x["may"]["ramp"] > 4 for x in canh])), 2); r["mau"] = mau_sac(lay); r["bang_mau"] = bang_mau(lay)
    if i["tieng"]:
        a = am_thanh(p); r["lufs"] = lufs(p); r["bpm"] = a["bpm"]; r["phach_mo_ho"] = a.get("mo_ho", False)
        if a["bpm"] and len(c) > 3:
            P = np.array(a["phach"]); ct = np.array(c[1:-1]) / fps; T = 60 / a["bpm"]; nua = np.sort(np.r_[P, P + T / 2]); w = .07; r["cat_dung_phach"] = round(float(np.mean([np.abs(nua - x).min() < w for x in ct])), 2); r["cat_dung_phach_ngau_nhien"] = round(min(1, 2 * w / (T / 2)), 2)
        r["cao_trao"], r["nang_luong"] = a.get("cao_trao"), a.get("nang_luong")
    r["canh"] = canh; return r, F, fps, c
def bang_khung(p, r, ra):
    """Khung giữa mỗi cảnh ở độ nét đủ đọc chữ (tối đa 40 cảnh)."""
    from PIL import Image, ImageDraw, ImageFont
    cs = r["canh"]; cs = [cs[i] for i in sorted(set(np.linspace(0, len(cs) - 1, min(40, len(cs))).astype(int)))]; W, H = map(int, r["khung"].split("x")); w = 240 if H > W else 400; h = round(w * H / W); cot = 8 if H > W else 5; s = Image.new("RGB", (cot * (w + 8), -(-len(cs) // cot) * (h + 34)), "#1A1B1F"); d = ImageDraw.Draw(s); f = ImageFont.truetype(str(KHO.parent.parent / "typo-lower-third/fonts/BeVietnamPro-Bold.ttf"), 14)
    cap = cv2.VideoCapture(str(p))
    for i, c in enumerate(cs):
        cap.set(cv2.CAP_PROP_POS_MSEC, (c["t"] + c["dai"] * .55) * 1000); ok, im = cap.read(); x, y = i % cot * (w + 8), i // cot * (h + 34)
        if ok: s.paste(Image.fromarray(im[..., ::-1]).resize((w, h)), (x, y + 26))
        d.text((x + 4, y + 4), f"{c['t']:.1f}s · {c['dai']:.1f}s · {c['may']['kieu']}", "#FFFFFF", f)
    s.save(ra, quality=88); return ra
def tom_tat(r):
    m = r["mau"]; s = [f"# Công thức: {r.get('ten', r['nguon'])}", f"- Khung {r['khung']}, {r['dai']} s, {r['so_canh']} cảnh; mỗi cảnh giữa {r['canh_giua']} s (ngắn {r['canh_ngan']}, dài {r['canh_dai']}); {r['cat_moi_phut']} mối cắt/phút", f"- Số cảnh theo 4 phần tư clip: {r['canh_theo_phan_tu']}", "- Máy quay (theo thời lượng): " + ", ".join(f"{k} {v:.0%}" for k, v in r["may_quay"].items()) + f"; cảnh có speed ramp {r['ty_le_speed_ramp']:.0%}", f"- Màu: sáng TB {m['sang']}, vùng tối {m['toi']}, vùng chói {m['choi']}, độ đậm {m['dam']}, ấm(+)/lạnh(−) {m['am']}; bảng màu " + ", ".join(f"{c} {v:.0%}" for c, v in r["bang_mau"])]
    if r.get("bpm"): s.append(f"- Nhạc ~{r['bpm']} BPM, {r['lufs']} LUFS, năng lượng nhảy mạnh nhất ở {r['cao_trao']} s" + (f"; {r['cat_dung_phach']:.0%} mối cắt rơi đúng phách/nửa phách (ngẫu nhiên đã được {r['cat_dung_phach_ngau_nhien']:.0%})" if 'cat_dung_phach' in r else ''))
    if r.get("nhan_xet"): s += ["", "## Nhận xét khi xem hình", *(f"- **{k}:** {v}" for k, v in r["nhan_xet"].items())]
    return "\n".join(s) + "\n"
def mo(ten): 
    p = KHO / f"{ten}.json"
    if not p.exists(): raise SystemExit(f"Chưa có công thức '{ten}'. Đang có: {', '.join(x.stem for x in sorted(KHO.glob('*.json'))) or '(trống)'}")
    return json.loads(p.read_text(encoding="utf-8"))
def so_sanh(n, m):
    ds = []; them = lambda ten, a, b, nguong, cao, thap: ds.append((ten, a, b, "đạt" if abs(a - b) <= nguong else cao if a > b else thap))
    them("Độ dài cảnh giữa (s)", n["canh_giua"], m["canh_giua"], max(.2, m["canh_giua"] * .25), "nhịp chậm hơn mẫu: cắt ngắn cảnh", "nhịp dồn hơn mẫu: cho vài cảnh thở"); them("Mối cắt/phút", n["cat_moi_phut"], m["cat_moi_phut"], max(4, m["cat_moi_phut"] * .25), "cắt nhiều hơn mẫu", "cắt ít hơn mẫu: thêm cảnh")
    dy = lambda r: round(100 * r["may_quay"].get("gần như đứng yên", 0)); them("Máy đứng yên (%)", dy(n), dy(m), 20, "hình tĩnh hơn mẫu: thêm đẩy máy/lướt", "máy động hơn mẫu: thêm cảnh đứng")
    for k, t, ng, c, h in (("sang", "Độ sáng", 7, "sáng hơn mẫu: hạ phơi", "tối hơn mẫu: nâng phơi"), ("toi", "Vùng tối", 5, "đen chưa sâu: hạ vùng tối", "đen bị bết: nâng vùng tối"), ("dam", "Độ đậm màu", 5, "màu gắt hơn mẫu", "màu nhạt hơn mẫu"), ("am", "Ấm (+) / lạnh (−)", 5, "ấm hơn mẫu", "lạnh hơn mẫu")): them(t, n["mau"][k], m["mau"][k], ng, c, h)
    if n.get("lufs") is not None: them("Độ to (LUFS, đích −14)", n["lufs"], -14., 1, "to quá", "nhỏ quá")
    if n.get("cat_dung_phach") is not None and m.get("cat_dung_phach") is not None: them("Cắt đúng phách (%)", round(100 * n["cat_dung_phach"]), round(100 * m["cat_dung_phach"]), 15, "bám phách hơn mẫu (tốt)", "cắt lệch phách: dời mối cắt")
    return ds
def ap_dung(m, nhac, dai, tu):
    a = am_thanh(nhac, tu, dai); P = [0.] + [p for p in a["phach"] if p > .25]; T = 60 / a["bpm"]; Q = sorted(set(P + [round(p + T / 2, 3) for p in P if p > 0])); t, i, kq = 0., 0, []; cs = [c for c in m["canh"] if c["dai"] >= .25 and c["may"]["kieu"] != "không rõ"] or m["canh"]; k = max(1., min(1.6, .35 / max(.05, m["canh_giua"])))
    while t < dai - .3:                                      # giữ thứ tự dài–ngắn và cú máy của mẫu theo VỊ TRÍ trong clip
        c = cs[min(len(cs) - 1, int(t / dai * len(cs)))] if len(cs) > dai / m["canh_tb"] else cs[i % len(cs)]; d = min([q for q in Q if q > t + max(.2, T * .45)] or [dai], key=lambda q: abs(q - (t + c["dai"] * k))); d = dai if dai - d < .35 else d
        kq.append(dict(so=i + 1, t0=round(t, 3), t1=round(min(d, dai), 3), cu_may=c["may"]["kieu"], speed_ramp=c["may"]["ramp"] > 4, sang=c["mau"]["sang"], source="")); t = d; i += 1
    return dict(mau=m["ten"], nhac=Path(nhac).name, bpm=a["bpm"], cao_trao=a["cao_trao"], dai=dai, canh=kq)
def main():
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("viec", choices=["hoc", "so-sanh", "ap-dung", "danh-sach"]); a.add_argument("video", nargs="?"); a.add_argument("--ten"); a.add_argument("--mau"); a.add_argument("--nhac"); a.add_argument("--dai", type=float, default=20); a.add_argument("--tu-giay", type=float, default=0); a.add_argument("--ra", default="."); a = a.parse_args()
    if a.viec == "danh-sach":
        for p in sorted(KHO.glob("*.json")): r = json.loads(p.read_text(encoding="utf-8")); print(f"{p.stem}: {r['dai']} s, {r['so_canh']} cảnh, cảnh giữa {r['canh_giua']} s, {r.get('bpm')} BPM, {r['khung']}")
    elif a.viec == "hoc":
        ten = a.ten or re.sub(r"\W+", "_", Path(a.video).stem)[:40]; r, *_ = phan_tich(a.video); r = {"ten": ten, **r}; cu = KHO / f"{ten}.json"
        r["nhan_xet"] = json.loads(cu.read_text(encoding="utf-8")).get("nhan_xet", {}) if cu.exists() else {}; KHO.mkdir(exist_ok=True); cu.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8"); ra = Path(a.ra); ra.mkdir(parents=True, exist_ok=True); (ra / f"{ten}.md").write_text(tom_tat(r), encoding="utf-8"); print(tom_tat(r)); print("CÔNG THỨC:", cu); print("BẢNG KHUNG:", bang_khung(a.video, r, ra / f"{ten}_khung.jpg"))
    elif a.viec == "so-sanh":
        n = phan_tich(a.video)[0]
        if n.get("phach_mo_ho"): print("LƯU Ý: nhạc đảo phách, máy không chắc vị trí phách → bỏ qua dòng 'Cắt đúng phách', nghe tiếng trống đầu ô nhịp để chốt")
        for t, x, y, k in so_sanh(n, mo(a.mau)): print(f"{t:26s} nháp {x:>7}  mẫu {y:>7}  → {k}")
    else:
        r = ap_dung(mo(a.mau), a.nhac, a.dai, a.tu_giay); p = Path(a.ra); p = p / "khung_dung.json" if p.suffix != ".json" else p; p.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8"); print(f"{len(r['canh'])} cảnh theo nhạc {r['bpm']} BPM →", p)
if __name__ == "__main__": main()
