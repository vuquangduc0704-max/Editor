"""Tách lớp cho CapCut từ dung_nguongoc.py (không sửa bản dựng): HÌNH từng cảnh (không chữ) / từng NHÃN 1 MOV trong suốt / THANH CHƯƠNG / NGUỒN / PHỤ ĐỀ / GIẤY CHUYỂN CẢNH."""
import json, math, re, subprocess, sys, unicodedata, multiprocessing as mp
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, str(Path(__file__).parent)); import dung_nguongoc as M
W, H, FPS = M.W, M.H, 30; DAI = M.MOC()["dai"]; N = int(round(DAI * FPS)); C = M.D.parent / "capcut"; C.mkdir(exist_ok=True)
REC = []; CH = [0]
def _ghi(key, *a): REC.append((key, a))
def nhan(fr, t, x, y, dong, kieu="vang", co=80, goc=-2, dai=99.0, **kw):
    dong = (dong,) if isinstance(dong, str) else tuple(dong)
    if 0 <= t <= dai + .2: _ghi((CH[0], "nhan", dong, kieu, co, goc), t, x, y, dai)
    return fr
def dau(fr, t, x, y, chu, co=64, goc=-8):
    if t >= 0: _ghi((CH[0], "dau", (chu,), "", co, goc), t, x, y, 99.0)
    return fr
G_nhan, G_dau, G_pop, G_tc = M.nhan, M.dau, M.pop, M.P.ThanhChuong.ve
def pop(fr, im, x, y, t, dai=99.0, neo="cc", s1=1.0):
    if im is M._K.get("kl"):
        if t >= 0: _ghi((CH[0], "kinh", ("KÍNH LÚP",), "", 0, 0), t, x, y, dai)
        return fr
    return G_pop(fr, im, x, y, t, dai, neo, s1)
def canh_hinh(k, t): CH[0] = k; return M.CANH[k](M.P.nen(), t)
def _moc(t):
    k = max(i for i in range(M.N) if t >= M.bat_dau(i)); b = M.bat_dau(k); u = (t - b) / .4
    return (k - 1, b - .01, u) if k and u < .5 else (k, t, u if k and u < 1 else None)
def _mo(t): return M.cl((DAI - t) / .35) if t > DAI - .35 else 1.0
def viec_hinh(i):
    cv2.setNumThreads(1); M.nhan, M.dau, M.pop = nhan, dau, pop
    t = i / FPS; k, tt, _ = _moc(t); REC.clear(); fr = canh_hinh(k, tt)
    return i, np.clip(fr * _mo(t), 0, 255).astype(np.uint8).tobytes(), list(REC)
def mov(ra, ds, ve):
    """ds: danh sách khung; ve(fr, i) vẽ lên nền → suy alpha từ nền đen/trắng."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-threads", "2", str(ra)], stdin=subprocess.PIPE)
    for i in ds:
        a0 = ve(np.zeros((H, W, 3), np.float32), i); a1 = ve(np.full((H, W, 3), 255, np.float32), i)
        a = np.clip(1 - (a1 - a0).mean(2) / 255, 0, 1); c = np.where(a[..., None] > 1e-3, a0 / np.maximum(a[..., None], 1e-3), 0) * _mo(i / FPS)
        p.stdin.write(np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0
def viec_lop(v):
    cv2.setNumThreads(1); loai, ra, i0, i1, x = v
    if loai == "nhan":
        key, rec = x; _, kind, dong, kieu, co, goc = key
        def ve(fr, i):
            t, xx, yy, dai = rec[i]
            if kind == "nhan": return G_nhan(fr, t, xx, yy, dong, kieu, co, goc, dai)
            if kind == "dau": return G_dau(fr, t, xx, yy, dong[0], co, goc)
            return G_pop(fr, M.obj("kl", M.kinh_lup), xx, yy, t, dai)
    elif loai == "chuong":
        ve = lambda fr, i: G_tc(M.obj(("tc", x), lambda: M.P.ThanhChuong("Nguồn gốc quận Thủ Đức", M.CH[x], x + 1, M.N)), fr, 9 if x else i / FPS)
    elif loai == "nguon": ve = lambda fr, i: M.nguon(fr, 9, x)
    elif loai == "sub":
        s = M.PB.PhuDeVienDen(M.moc_sub(), ["thủ", "đức", "tạ", "dương", "minh", "nguyễn", "liên", "phong", "chợ", "quận", "huyện", "phường", "linh", "chiểu"], y=1425, co=56, toi_da=6)
        ve = lambda fr, i: s.ve(fr, i / FPS)
    else:
        g = M.L.np_rgba(M.P.giay_xe(1400, H + 80, M.VANG, 5, bien=16)); b = M.bat_dau(x)
        ve = lambda fr, i: M.dan(fr, g, 540 + (.5 - (i / FPS - b) / .4) * 2 * 1300, H / 2)
    mov(ra, range(i0, i1), ve); return ra.name
def slug(s): return re.sub(r"[^A-Za-z0-9]+", "_", unicodedata.normalize("NFD", s.replace("Đ", "D").replace("đ", "d")).encode("ascii", "ignore").decode()).strip("_")[:28] or "hoi"
if __name__ == "__main__":
    ts, te, tt = M.ts, M.te, M.tt
    giua = [M.bat_dau(k) + .2 for k in range(1, 6)]
    CAT = [(0, "hai tấm bảng"), (ts("h2") - .1, "cuốn sách"), (giua[0], "lật sách + câu thơ"), (ts("s4") + .15, "trục 1909 - 1997"), (giua[1], "nền hỏi THỦ ĐỨC"), (ts("t2") + .1, "ông Tạ + sạp chợ"),
           (ts("t4") - .15, "nền chi tiết lạ"), (ts("t5") - .05, "bia mộ + bài vị"), (giua[2], "hai chữ, câu hỏi"), (ts("b2") - .1, "ông Tạ"), (giua[3], "bảng quận"), (ts("q2") - .2, "ngày + nghị định"),
           (tt("q2", "chia") - .1, "bản đồ tách 3"), (giua[4], "bản đồ ghép TP"), (ts("p2") - .15, "phường trên quận cũ"), (ts("p3") - .15, "kết điểm danh")]
    f0 = [math.ceil(a * FPS - 1e-6) for a, _ in CAT] + [N]
    nh = {}; lop = []
    with mp.get_context("spawn").Pool(12) as pool:
        j = -1; p = None
        for i, b, rec in pool.imap(viec_hinh, range(N), chunksize=4):
            if j + 1 < len(CAT) and i == f0[j + 1]:
                if p: p.stdin.close(); assert p.wait() == 0
                j += 1; ra = C / f"canh_{j + 1:02d}_{slug(CAT[j][1])}.mp4"; lop.append(dict(nhom="hinh", file=ra.name, i0=f0[j], i1=f0[j + 1]))
                p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", str(ra)], stdin=subprocess.PIPE)
            p.stdin.write(b)
            for z, (key, a) in enumerate(rec):
                nh.setdefault(key, dict(z=z, r={}))["r"][i] = a
        p.stdin.close(); assert p.wait() == 0; print("hình", len(CAT), flush=True)
        viec = []
        for n, (key, v) in enumerate(sorted(nh.items(), key=lambda q: (min(q[1]["r"]), q[1]["z"])), 1):
            I = sorted(v["r"]); assert I[-1] - I[0] + 1 == len(I), (key, "đứt quãng")
            ra = C / f"nhan_{n:02d}_{slug(' '.join(key[2]))}.mov"; viec.append(("nhan", ra, I[0], I[-1] + 1, (key, v["r"])))
            lop.append(dict(nhom="nhan", file=ra.name, i0=I[0], i1=I[-1] + 1, chu=" / ".join(key[2]), z=v["z"]))
        cg = [0] + [math.ceil(g * FPS - 1e-6) for g in giua] + [N]
        for k in range(6): ra = C / f"chuong_{k + 1}.mov"; viec.append(("chuong", ra, cg[k], cg[k + 1], k)); lop.append(dict(nhom="chuong", file=ra.name, i0=cg[k], i1=cg[k + 1]))
        s0 = None; a = 0; n = 0
        for i in range(N + 1):
            s = "#" if i == N else (lambda m: M.nguon_cua(m[0], m[1]))(_moc(i / FPS))
            if s != s0:
                if s0: n += 1; ra = C / f"nguon_{n}.mov"; viec.append(("nguon", ra, a, i, s0)); lop.append(dict(nhom="nguon", file=ra.name, i0=a, i1=i))
                s0, a = s, i
        for k in range(1, 6):
            b = M.bat_dau(k); i0, i1 = math.ceil(b * FPS - 1e-6), math.ceil((b + .4) * FPS - 1e-6); ra = C / f"giay_chuyen_{k}.mov"; viec.append(("giay", ra, i0, i1, k)); lop.append(dict(nhom="giay", file=ra.name, i0=i0, i1=i1))
        ra = C / "phu_de.mov"; viec.append(("sub", ra, 0, N, None)); lop.append(dict(nhom="sub", file=ra.name, i0=0, i1=N))
        viec.sort(key=lambda v: v[2] - v[3])
        for q in pool.imap_unordered(viec_lop, viec): pass
    json.dump(dict(n=N, lop=lop), open(C / "lop.json", "w", encoding="utf8"), ensure_ascii=False, indent=1); print("lớp", len(lop), {g: sum(l["nhom"] == g for l in lop) for g in ("hinh", "nhan", "chuong", "nguon", "giay", "sub")})
