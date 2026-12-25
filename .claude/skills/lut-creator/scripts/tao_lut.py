"""LUT .cube. tao <công_thức.json…> --ra x.cube | gop a.cube b.cube --ra | tu-anh truoc.png sau.png --ra | doi x.cube --co 33 --ra | soat x.cube [--clip]"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
import cv2
def tu_anh(a, b, n=33):
    """Suy LUT từ cặp ảnh trước/sau cùng khung: đa thức bậc 2 + phần dư làm mượt nhiều tầng; vùng màu không có trong ảnh thì theo đa thức."""
    if a.shape != b.shape: b = cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    k = max(1, a.shape[1] // 960); a, b = (cv2.blur(x, (3, 3))[::k, ::k].reshape(-1, 3) for x in (a, b)); r = np.random.default_rng(0); j = r.permutation(len(a)); kt, h = j[:len(a) // 10], j[len(a) // 10:]
    F = lambda x: np.concatenate([np.ones((len(x), 1)), x, x ** 2, x[:, [0]] * x[:, [1]], x[:, [1]] * x[:, [2]], x[:, [0]] * x[:, [2]]], 1)
    o = r.random((3000, 3)); X, Y = np.vstack([F(a[h]) / np.sqrt(len(h)), F(o) * .15 / np.sqrt(3000)]), np.vstack([b[h] / np.sqrt(len(h)), o * .15 / np.sqrt(3000)]); w = np.linalg.lstsq(X, Y, rcond=None)[0]
    g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing="ij"); luoi = np.stack([R, G, B], -1); T = (F(luoi.reshape(-1, 3)) @ w).reshape(n, n, n, 3)
    du = b[h] - F(a[h]) @ w; q = np.clip(a[h] * (n - 1), 0, n - 1).round().astype(int); S = np.zeros((n, n, n, 3)); D = np.zeros((n, n, n)); np.add.at(S, (q[:, 2], q[:, 1], q[:, 0]), du); np.add.at(D, (q[:, 2], q[:, 1], q[:, 0]), 1)
    def mo(v, s):
        x = np.arange(-int(3 * s) - 1, int(3 * s) + 2); kx = np.exp(-x ** 2 / (2 * s * s)); kx /= kx.sum()
        for ax in range(3): v = np.apply_along_axis(lambda z: np.convolve(np.pad(z, len(x) // 2, mode="constant"), kx, "valid"), ax, v)
        return v
    E = np.zeros_like(S)
    for s in (5, 2.5, 1.2, .7):
        d = mo(D, s); u = d / (d + 1.5); E = E + (mo(S - E * D[..., None], s) / np.maximum(d, 1e-9)[..., None]) * u[..., None]
    L = dict(n=n, lo=0.0, hi=1.0, bang=np.clip(T + E, 0, 1)); e = np.abs(M.ap_lut(L, a[kt]) - b[kt]); return L, float(e.mean()), float(np.percentile(e, 95)), float((D > 0).mean())
def soat(L, log=False):
    """log=True: LUT nhận tín hiệu Log — màu thật trong Log rất nhạt (max−min < 0,2) nên chỉ xét vùng đó."""
    T = L["bang"]; r = []; n = L["n"]; x = np.linspace(0, 1, 256); y = M.luma(M.ap_lut(L, np.repeat((L["lo"] + x * (L["hi"] - L["lo"]))[:, None], 3, 1)))
    if not np.isfinite(T).all(): r.append("có giá trị hỏng (NaN)")
    if (np.diff(y) < -.002).any(): r.append("đảo tông trên thang xám")
    z = np.linspace(0, 1, n); B, G, R = np.meshgrid(z, z, z, indexing="ij"); I = np.stack([R, G, B]); that = I.max(0) - I.min(0) < (.22 if log else .72)        # màu gặp trong cảnh quay; góc neon thuần gãy nhẹ do hết gamut là bình thường
    O, O0 = M.oklab(T), M.oklab(L["lo"] + I.transpose(1, 2, 3, 0) * (L["hi"] - L["lo"])); that &= O0[..., 0] > .2      # đo theo mắt nhìn (OKLab), trừ độ cong sẵn có của lưới
    g = max((np.linalg.norm(np.diff(O, 2, axis=k) - np.diff(O0, 2, axis=k), axis=-1) * np.take(that, range(1, n - 1), axis=k)).max() for k in range(3))
    if g > (.14 if log else .06) * 32 / (n - 1): r.append(f"gãy màu cục bộ (bước nhảy {g:.2f}) → dễ sọc/bệt, giảm độ mạnh")
    k = M.ap_lut(L, np.repeat(np.linspace(.15, .85, 8)[:, None], 3, 1)); C = np.hypot(*M.oklab(k)[:, 1:].T).max()
    return r, dict(den=round(float(y[0]), 3), trang=round(float(y[-1]), 3), xam_am=round(float(C), 3), co=n)
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["tao", "gop", "tu-anh", "doi", "soat"]); P.add_argument("file", nargs="+"); P.add_argument("--ra"); P.add_argument("--co", type=int, default=33, choices=[17, 25, 33, 64, 65]); P.add_argument("--ten"); P.add_argument("--log", action="store_true", help="LUT nhận tín hiệu Log"); P.add_argument("--clip"); P.add_argument("--luc", type=float); a = P.parse_args()
    if a.viec == "soat": L = M.doc_cube(a.file[0])
    else:
        if not a.ra or not a.ra.lower().endswith(".cube"): raise SystemExit("cần --ra <tên>.cube")
        if a.viec == "tu-anh":
            if len(a.file) != 2: raise SystemExit("cần đúng 2 ảnh: trước, sau (cùng một khung)")
            L, tb, p95, phu = tu_anh(*[np.clip(M.doc_khung(f, 0, None), 0, 1) for f in a.file], a.co); print(f"Sai số trên điểm chưa học: trung bình {tb * 255:.1f}/255, 95 % dưới {p95 * 255:.1f}/255 · ảnh phủ {phu * 100:.0f} % không gian màu")
            if tb > .02: print("CHÚ Ý: sai số lớn → hai ảnh không cùng khung, hoặc màu được chỉnh theo vùng/mask (LUT không mang được)")
        else: L = M.nuong(M.noi(*[M.doc_ct(f) for f in a.file]), a.co)
        print("LUT:", M.ghi_cube(L, a.ra, a.ten or Path(a.ra).stem)); L = M.doc_cube(a.ra)
    loi, s = soat(L, a.log); print("Soát:", s, "→", "ĐẠT" if not loi else "CẦN XEM: " + "; ".join(loi))
    if a.clip:
        i = M.do_file(a.clip); g = M.doc_khung(a.clip, a.luc if a.luc is not None else i["giay"] / 2, 960, i); f = Path(a.ra or a.file[0]).with_suffix(""); print("Ảnh soát:", M.anh_soat([("GỐC", g), (f.name, M.ap_lut(L, np.clip(g, 0, 1)))], str(f) + "_soat.jpg"))
