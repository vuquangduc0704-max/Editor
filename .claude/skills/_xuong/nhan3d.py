"""Nhãn tiếng Việt cho cảnh 3D: đọc moc.json (toạ độ linh kiện theo khung), vẽ chấm + đường dẫn mảnh + chữ. KHÔNG mũi tên (luật của anh)."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lop2d import *
MO = "BeVietnamPro-Bold.ttf"
def tham_so(a):
    a.add_argument("--nhan", default="co", help="co | khong | file .json {\"tên linh kiện\": \"chữ mới\" hoặc \"\" để ẩn}")
    a.add_argument("--tach-nhan", action="store_true", help="hình sạch + nhãn riêng <ra>_nhan.mov (đưa vào CapCut tách lớp)")
def ghep(a, t_hien, tieu_de=None, chi_nhan=None, sole=True, xen=None, t_an=None):
    """→ hàm ghep(png, thư mục) cho blender_chay.chay. t_hien = giây nhãn bắt đầu; tieu_de = [(t0, t1, chữ)…]; t_an = giây nhãn rút đi (ráp lại / đẩy cận)."""
    doi = json.loads(Path(a.nhan).read_text(encoding="utf-8-sig")) if a.nhan not in ("co", "khong") else {}
    def lam(png, tam):
        if a.nhan == "khong" and not tieu_de: return png
        moc = {d["k"]: d for d in json.load(open(tam / "moc.json", encoding="utf-8"))}; W, H = map(int, a.khung.split("x")); doc = H > W; c_chu = "#17181B" if a.nen == "sang" else TRANG; u = min(W, H) / 1080
        ten = [] if a.nhan == "khong" else [t for t in next(iter(moc.values())) if t != "k" and doi.get(t, t) and (chi_nhan is None or t in chi_nhan)]
        cuoi = moc[max([f for f in moc if not t_an or (f - 1) / a.fps <= t_an] or [min(moc)])]; dung = doc and sole; ten.sort(key=lambda t: cuoi[t][1 if dung else 0]); rieng = a.tach_nhan and not a.xem; tt = lambda k: (k - 1) / a.fps
        co = int(32 * u); tran = (190 if tieu_de else 70) * u      # chừa chỗ cho tiêu đề
        def nhan(k, m, t):
            for i, n in enumerate(ten):
                v = ra5((t - t_hien - i * .09) / .55) * (1 - vao3((t - t_an) / .3) if t_an else 1)
                if v <= 0: continue
                s = doi.get(n, n).upper(); x, y, tren, duoi, trai, phai = m[n]; q = i % 2
                if dung:                                     # khung dọc: nhãn so le trái/phải
                    le = 48 * u; w = rong_chu(s, co, MO); c2 = co if w < W * .27 else int(co * W * .27 / w); w = rong_chu(s, c2, MO); xa = le if q else W - le - w; dau = xa + w + 14 * u if q else xa - 14 * u
                    x0 = trai + 4 * u if q else phai - 4 * u; hc(k, min(x0, x0 + (dau - x0) * v), y - 1, abs(dau - x0) * v, 2.5 * u, c_chu, .75); cham(k, x0, y, 5 * u, DO); chu(k, s, xa, y + cao_hoa(c2, MO) / 2, c2, c_chu, MO, a=v)
                else:                                        # khung ngang: so le trên/dưới, 2 tầng để không chạm nhau
                    tg = (i // 2) % 2; yy = (min(cuoi[z][2] for z in ten) - (70 + 62 * tg) * u) if q == 0 else (max(cuoi[z][3] for z in ten) + (84 + 62 * tg) * u); yy = min(H - 60 * u, max(tran, yy)); y0 = tren + 4 * u if q == 0 else duoi - 4 * u; ye = yy + 14 * u if q == 0 else yy - 14 * u - cao_hoa(co, MO)
                    hc(k, x - 1, min(y0, y0 + (ye - y0) * v), 2.5 * u, abs(ye - y0) * v, c_chu, .75); cham(k, x, y0, 5 * u, DO); w = rong_chu(s, co, MO); chu(k, s, min(max(x, w / 2 + 30 * u), W - w / 2 - 30 * u), yy, co, c_chu, MO, "m", v)
        def mot(p):
            f = int(p.stem[2:]); t = tt(f); k = khung(W, H); nhan(k, moc[f], t)
            for t0, t1, s in tieu_de or []:
                if t0 <= t < t1: v = ra5((t - t0) / .5) * (1 - vao3((t - t1 + .3) / .3)); s1 = co_vua(s, int(64 * u), W * .86); chu(k, s, W / 2, H * (.105 if not doc else .2) + (1 - v) * 20, s1, c_chu, neo="m", a=v)
            if a.nen != "sang": k = bong(k, 8, .5, 3)
            if xen: xen(k, t)
            if rieng: q = tam / "nhan"; q.mkdir(exist_ok=True); A = np.clip(k[..., 3:], 0, 1); o = np.dstack([np.where(A > 1e-4, k[..., :3] / np.maximum(A, 1e-4), 0), A]); Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(q / p.name, compress_level=1); return q / p.name
            im = np.asarray(Image.open(p).convert("RGBA"), np.float32) / 255; A = k[..., 3:]; nen = im.copy(); nen[..., :3] *= im[..., 3:]; o = k + nen * (1 - A); al = o[..., 3:]; o[..., :3] = np.where(al > 1e-4, o[..., :3] / np.maximum(al, 1e-4), 0)
            q = tam / "ghep"; q.mkdir(exist_ok=True); im2 = Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), "RGBA"); (im2 if a.nen == "trong" else im2.convert("RGB")).save(q / p.name, compress_level=1); return q / p.name
        for d in ("nhan", "ghep"):
            for f in (tam / d).glob("k_*.png"): f.unlink()
        with ThreadPoolExecutor(6) as ex: ds = list(ex.map(mot, png))
        if rieng:
            import blender_chay as B; r = Path(a.ra); print("NHÃN:", B.ra_video(ds, r.with_name(r.stem + "_nhan.mov"), a.fps)); return png
        return ds
    return lam
def hc(k, x, y, w, h, c, a): 
    if w > .5 and h > .5: chong(k, to(np.ones((max(1, round(h)), max(1, round(w))), np.float32), c), x, y, a)
def cham(k, x, y, r, c): m = hinh_tron_goc(max(2, round(2 * r)), max(2, round(2 * r)), r); chong(k, to(m, c), x - r, y - r)
