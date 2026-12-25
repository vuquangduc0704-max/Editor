"""Chỉnh màu riêng từng vùng, vùng bám theo chủ thể. luoi <clip> --luc s --ra X | xem / lam / lop <clip> --vung v.json --ra X
v.json: {"luc": giây đọc toạ độ, "vung": [{"kieu":"elip","x","y","rx","ry","xoay"} | {"kieu":"hop","x","y","w","h"} | {"kieu":"da_giac","diem":[[x,y]…]} | {"kieu":"mat"}],
 "mem": .03, "dao": false, "bam": true, "trong": công thức, "ngoai": công thức}   (toạ độ 0..1 theo khung; "trong"/"ngoai" thêm khoá "vung" để lọc tiếp theo màu)"""
import argparse, subprocess, sys, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np, cv2

def ve(v, w, h, A=None, mat=None):
    """Mặt nạ 0..1 cỡ w×h; A = biến đổi 2×3 (pixel) của khung hiện tại so với khung mồi."""
    m = np.zeros((h, w), np.float32)
    for r in v["vung"]:
        k = r["kieu"]
        if k == "mat":
            if mat is None: continue
            x, y, a, b = mat; g = np.linspace(0, 2 * np.pi, 48); P = np.stack([x + a / 2 + np.cos(g) * a * .72, y + b * .58 + np.sin(g) * b * .85], 1)
        elif k == "elip":
            g = np.linspace(0, 2 * np.pi, 72); q = np.radians(r.get("xoay", 0)); X, Y = np.cos(g) * r["rx"] * w, np.sin(g) * r["ry"] * h; P = np.stack([r["x"] * w + X * np.cos(q) - Y * np.sin(q), r["y"] * h + X * np.sin(q) + Y * np.cos(q)], 1)
        elif k == "hop": x, y, a, b = r["x"] * w, r["y"] * h, r["w"] * w, r["h"] * h; P = np.array([[x, y], [x + a, y], [x + a, y + b], [x, y + b]])
        elif k == "da_giac": P = np.array(r["diem"], float) * [w, h]
        else: raise SystemExit(f"kiểu vùng lạ: {k}")
        if A is not None and k != "mat": P = P @ A[:, :2].T + A[:, 2]
        cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
    s = v.get("mem", .03) * max(w, h) / 2
    if mat is not None and all(r["kieu"] == "mat" for r in v["vung"]): s = min(s, mat[3] * .14)      # mặt nhỏ mà viền mềm rộng thì mất tác dụng ngay giữa mặt
    if s > .3: m = cv2.GaussianBlur(m, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
    return 1 - m if v.get("dao") else m
def _xam(f, tu, den, rong=640):
    i = M.do_file(f); w = min(rong, i["w"]) // 2 * 2; h = round(i["h"] * w / i["w"] / 2) * 2; cat = (["-ss", str(tu)] if tu else []) + (["-t", str(den - (tu or 0))] if den else [])
    p = subprocess.Popen(["ffmpeg", "-v", "error", *cat, "-i", str(f), "-map", "0:v:0", "-vf", f"scale={w}:{h}:flags=area,format=bgr24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); K = []
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3: K.append(np.frombuffer(b, np.uint8).reshape(h, w, 3))
    p.wait(); return i, K, w, h
def _bam(K, moi, v, w, h):
    """Bám phẳng (dời + xoay + phóng) bằng điểm nét trong vùng, đi tới và lùi từ khung mồi. → [A], danh sách khung bám yếu"""
    G = [cv2.cvtColor(k, cv2.COLOR_BGR2GRAY) for k in K]; N = len(G); A = [None] * N; I = np.float64([[1, 0, 0], [0, 1, 0]]); A[moi] = I; yeu = []; v0 = {**v, "mem": 0, "dao": False}
    for buoc in (1, -1):
        j = moi; pts = None
        while 0 <= j + buoc < N:
            if pts is None or len(pts) < 40: pts = cv2.goodFeaturesToTrack(G[j], 260, .01, 6, mask=(ve(v0, w, h, A[j]) > .5).astype(np.uint8) * 255)
            B = None
            if pts is not None and len(pts) >= 6:
                q, s1, _ = cv2.calcOpticalFlowPyrLK(G[j], G[j + buoc], pts, None, winSize=(21, 21), maxLevel=3); z, s2, _ = cv2.calcOpticalFlowPyrLK(G[j + buoc], G[j], q, None, winSize=(21, 21), maxLevel=3)
                ok = (s1.ravel() == 1) & (s2.ravel() == 1) & (np.abs(z - pts).reshape(-1, 2).max(1) < .7)
                if ok.sum() >= 6:
                    B, inl = cv2.estimateAffinePartial2D(pts[ok].reshape(-1, 2), q[ok].reshape(-1, 2), method=cv2.RANSAC, ransacReprojThreshold=1.5); pts = q[ok][inl.ravel() == 1].reshape(-1, 1, 2) if B is not None else None
            if B is None: yeu.append(j + buoc); B = I; pts = None
            A[j + buoc] = B @ np.vstack([A[j], [0, 0, 1]]); j += buoc
    return A, yeu
def _mat(K):
    N = len(K); b = max(1, N // 400 + 2); t, r = [], []
    for j in range(0, N, b):
        m = M.tim_mat(K[j][..., ::-1] / 255.0, .6)
        if m:
            x = np.array(m[0][:4], float) if not r else min((np.array(q[:4], float) for q in m), key=lambda q: np.hypot(*(q[:2] + q[2:] / 2 - r[-1][:2] - r[-1][2:] / 2)))
            t.append(j); r.append(x)
    if not t: raise SystemExit("Không thấy khuôn mặt trong clip")
    R = np.stack([np.interp(np.arange(N), t, np.array(r)[:, k]) for k in range(4)], 1); s = min(9, max(1, N // 2 * 2 - 1)) | 1; e = np.pad(R, ((s // 2, s // 2), (0, 0)), "edge")
    lo = max(np.diff([-1, *t, N]).max() - b, 0); return np.stack([np.convolve(e[:, k], np.ones(s) / s, "valid") for k in range(4)], 1), int(lo)
def tinh_mat_na(f, v, tu=None, den=None):
    i, K, w, h = _xam(f, tu, den); N = len(K)
    if not N: raise SystemExit("Không đọc được khung nào")
    if N > 6000: raise SystemExit("Clip quá dài cho bám vùng: cắt đoạn cần chỉnh bằng --tu/--den")
    co_mat = any(r["kieu"] == "mat" for r in v["vung"]); hinh = any(r["kieu"] != "mat" for r in v["vung"]); A = [None] * N; Z = [None] * N
    if co_mat:
        Z, lo = _mat(K)
        if lo > i["fps"]: print(f"  CHÚ Ý: có đoạn ~{lo / i['fps']:.1f}s không thấy mặt, vùng đang nội suy")
    if hinh and v.get("bam", True):
        moi = int(np.clip(round((v.get("luc", tu or 0) - (tu or 0)) * i["fps"]), 0, N - 1)); A, yeu = _bam(K, moi, v, w, h)
        if yeu: print(f"  CHÚ Ý: bám yếu {len(yeu)}/{N} khung (quanh giây {min(yeu) / i['fps'] + (tu or 0):.1f}) → soát kỹ hoặc cắt đoạn")
    return i, (ve(v, w, h, A[j], Z[j]) for j in range(N)), N, w, h
def _doc_v(v):
    v = M.json.loads(Path(v).read_text(encoding="utf-8")) if isinstance(v, (str, Path)) else v
    for k in ("trong", "ngoai"):
        if isinstance(v.get(k), str): v[k] = M.doc_ct(v[k])
    return v
def lam(f, v, ra, tu=None, den=None, lop=False):
    """lop=False: clip đã chỉnh. lop=True: MOV ProRes 4444 chỉ có vùng 'trong' (nền trong suốt) để đặt chồng lên clip gốc trong CapCut."""
    v = _doc_v(v); M.kiem_ghi(f, ra); i, G, N, w, h = tinh_mat_na(f, v, tu, den); d = Path(ra).parent; a, b = M.cube_tam(v.get("ngoai") or {}, i, d, "_ng"), M.cube_tam(v.get("trong") or {}, i, d, "_tr")
    cat = (["-ss", str(tu)] if tu else []) + (["-t", str(den - (tu or 0))] if den else []); L = lambda c: f"lut3d=file='{M.duong_loc(c)}':interp=tetrahedral"; m = f"[1:v]scale={i['w']}:{i['h']}:flags=bicubic"
    if lop: fc = f"[0:v]{M.loc_vao(i)},{L(b)},zscale=matrixin=gbr:rangein=full:matrix=709:range=limited,format=yuv444p10le[b];{m},format=gray10le[m];[b][m]alphamerge,format=yuva444p10le[o]"; mh = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16"]
    else: fc = f"[0:v]{M.loc_vao(i)},split[x][y];[x]{L(a)},format=gbrp16le[a];[y]{L(b)},format=gbrp16le[b];{m},format=gray16le,format=gbrp16le[m];[a][b][m]maskedmerge,{M.loc_ra(i['bit'])}[o]"; mh = M.ma_hoa(i, ra)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *cat, "-i", str(f), "-f", "rawvideo", "-pix_fmt", "gray16le", "-s", f"{w}x{h}", "-r", f"{i['fps']:.6f}", "-i", "-", "-filter_complex", fc, "-map", "[o]", *([] if lop else ["-map", "0:a?", "-c:a", "copy"]), "-fps_mode", "passthrough", *mh, *M.NHAN, str(ra)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    loi = []; th = threading.Thread(target=lambda: loi.append(p.stderr.read())); th.start()
    try:
        for x in G: p.stdin.write((np.clip(x, 0, 1) * 65535).astype(np.uint16).tobytes())
        p.stdin.close()
    except (BrokenPipeError, OSError): pass
    p.wait(); th.join(); a.unlink(missing_ok=True); b.unlink(missing_ok=True)
    if p.returncode: raise SystemExit("Xuất lỗi: " + loi[0].decode(errors="replace")[-600:])
    return ra
def xem(f, v, ra, tu=None, den=None, o=4):
    v = _doc_v(v); i, G, N, w, h = tinh_mat_na(f, v, tu, den); ch = {int(N * (k + .5) / o) for k in range(o)}; r = []
    for j, m in enumerate(G):
        if j not in ch: continue
        t = (tu or 0) + j / i["fps"]; g = M.doc_khung(f, t, 960, i); m = cv2.resize(m, (g.shape[1], g.shape[0]))[..., None]; kq = M.ap(v.get("ngoai") or {}, g, i["day_du"]) * (1 - m) + M.ap(v.get("trong") or {}, g, i["day_du"]) * m
        r += [(f"{t:.1f}s · GỐC", g), ("VÙNG", g * (.25 + .75 * m) + np.array([.35, 0, 0]) * (1 - m)), ("SAU", kq)]
    return M.luoi(r, ra + "_vung.jpg")
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["luoi", "xem", "lam", "lop"]); P.add_argument("clip"); P.add_argument("--vung"); P.add_argument("--ra", required=True); P.add_argument("--luc", type=float, default=0); P.add_argument("--tu", type=float); P.add_argument("--den", type=float); a = P.parse_args()
    if a.viec == "luoi":
        g = np.ascontiguousarray(M.doc_khung(a.clip, a.luc, 1600)); H, W = g.shape[:2]
        for k in range(1, 20): c = (1, .85, 0) if k % 2 == 0 else (.5, .5, .5); cv2.line(g, (W * k // 20, 0), (W * k // 20, H), c, 1); cv2.line(g, (0, H * k // 20), (W, H * k // 20), c, 1)
        for k in range(1, 10): g = M.chu(g, f".{k}", W * k // 10 + 3, 2, 18); g = M.chu(g, f".{k}", 3, H * k // 10 + 2, 18)
        print("Lưới toạ độ:", M.ghi_anh(g, a.ra + "_luoi.jpg"), "← đọc toạ độ 0..1")
    elif not a.vung: raise SystemExit("cần --vung")
    elif a.viec == "xem": print("Ảnh soát:", xem(a.clip, a.vung, a.ra, a.tu, a.den), "← MỞ RA XEM")
    else: print("Xong:", lam(a.clip, a.vung, a.ra + (".mov" if a.viec == "lop" else ".mp4"), a.tu, a.den, a.viec == "lop"))
