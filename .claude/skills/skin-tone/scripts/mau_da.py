"""Màu da MC: đo theo khuôn mặt, đưa về dải tự nhiên mà không đổi nước da. do <clip> | chinh <clip> --ra X"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
GOC, CHO = 123.0, 4.0                                      # đường tông da trên vectorscope, biên cho phép (độ)
def do_da(clip, n, tu=None, den=None, tr=None):
    i = M.do_file(clip); P_, co = [], 0; anh = None
    for t in M.moc(i, n, tu, den):
        g = M.doc_khung(clip, t, 1920, i); g = M.ap(tr, g, i["day_du"]) if tr else g; m = [x for x in M.tim_mat(g) if x[3] > 42]
        if m:
            p = M.diem_da(g, m[0])
            if len(p) > 60: co += 1; P_.append(p[np.random.default_rng(0).choice(len(p), min(1500, len(p)), replace=False)]); anh = anh or (t, m[0])
    return (np.concatenate(P_) if P_ else None), co, anh
def so(p):
    o = M.oklab(np.clip(p, 0, 1)); m = np.median(o, 0); return dict(goc=float(np.median(M.goc_da(p))), sang=float(np.median(M.luma(p))), bao_hoa=float(np.hypot(m[1], m[2])), hue=float(np.degrees(np.arctan2(m[2], m[1])) % 360))
def nhan_xet(s):
    r = []; d = s["goc"] - GOC
    if abs(d) > CHO: r.append(f"da ngả {'xanh/vàng' if d > 0 else 'đỏ/hồng'} {abs(d):.0f}°")
    if s["bao_hoa"] > .105: r.append("da quá đậm màu")
    if s["bao_hoa"] < .03: r.append("da nhợt")
    if s["sang"] < .30: r.append("mặt tối")
    if s["sang"] > .80: r.append("mặt gần cháy")
    return r or ["da tự nhiên"]
def cong_thuc(p, manh=.8, sang=True):
    s = so(p); d = s["goc"] - GOC; ct = {"ten": "mau_da"}; m = {"hue": round(s["hue"], 1), "rong": 32, "sat_max": round(max(.075, s["bao_hoa"] * 1.7), 3)}      # môi, viền áo đỏ, logo đậm hơn da → không đụng
    if abs(d) > CHO:
        muc = GOC + np.sign(d) * CHO * .5; thu = np.arange(-24, 24.5, .5); q = p[::max(1, len(p) // 800)]
        e = [abs(np.median(M.goc_da(M.ap({"mau": [{**m, "xoay": x}]}, q))) - muc) for x in thu]; m["xoay"] = round(float(thu[int(np.argmin(e))]) * manh, 1)
    C = s["bao_hoa"]; muc = min(max(C, .034), .098); m["bao_hoa"] = round(1 + (muc / C - 1) * manh, 3)
    if sang and s["sang"] < .30: m["sang"] = round(min(.05, (.34 - s["sang"]) * .5) * manh, 3)
    if any(k in m and m[k] not in (0, 1) for k in ("xoay", "bao_hoa", "sang")): ct["mau"] = [m]
    return ct, s
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["do", "chinh"]); P.add_argument("clip", nargs="+"); P.add_argument("--n", type=int, default=8); P.add_argument("--tu", type=float); P.add_argument("--den", type=float); P.add_argument("--manh", type=float, default=.8)
    P.add_argument("--truoc", help="công thức sửa màu/look chạy trước"); P.add_argument("--giu-sang", action="store_true"); P.add_argument("--theo-mat", action="store_true", help="chỉ chỉnh trong vùng mặt + cổ bám theo MC (cảnh có gỗ, da ghế, đất cùng tông)")
    P.add_argument("--ra"); P.add_argument("--luc", type=float); P.add_argument("--xuat", action="store_true"); P.add_argument("--lut", action="store_true"); P.add_argument("--prores", action="store_true"); a = P.parse_args(); tr = M.doc_ct(a.truoc) if a.truoc else {}
    for c in a.clip:
        p, co, anh = do_da(c, a.n, a.tu, a.den, tr)
        if p is None: print(f"{Path(c).name}: không thấy khuôn mặt đủ lớn → không chỉnh"); continue
        ct, s = cong_thuc(p, a.manh, not a.giu_sang); print(f"{Path(c).name}: mặt ở {co}/{a.n} khung · góc da {s['goc']:.0f}° (chuẩn {GOC:.0f}±{CHO:.0f}) · sáng {s['sang']:.2f} · đậm {s['bao_hoa']:.3f} → {', '.join(nhan_xet(s))}")
        if a.viec == "do": continue
        if not a.ra: raise SystemExit("cần --ra")
        if "mau" not in ct: print("  Da đã trong dải tự nhiên → để nguyên"); continue
        s2 = so(M.ap(ct, p)); print(f"  Sau chỉnh: góc {s2['goc']:.0f}°, sáng {s2['sang']:.2f}, đậm {s2['bao_hoa']:.3f}"); ra = a.ra if len(a.clip) == 1 else f"{a.ra}_{Path(c).stem}"; t = a.luc if a.luc is not None else anh[0]
        i = M.do_file(c); g = M.doc_khung(c, t, 1920, i); b0 = M.ap(tr, g, i["day_du"]); x, y, w, h = map(float, anh[1][:4]); H, W = g.shape[:2]
        if a.luc is None: X = slice(max(0, int(x - w)), min(W, int(x + 2 * w))); Y = slice(max(0, int(y - h * .6)), min(H, int(y + h * 1.7))); M.anh_soat([("MẶT · TRƯỚC", b0[Y, X]), ("MẶT · SAU", M.ap(ct, b0)[Y, X])], ra + "_mat.jpg", 620)
        if a.theo_mat:
            v = {"vung": [{"kieu": "mat"}], "mem": .03, "trong": M.noi(tr, ct), "ngoai": tr or {}}; print("Vùng:", M.ghi_json(v, ra + "_vung.json"), "→ chạy /color-mask lam với file này")
            if a.xuat:
                sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "color-mask/scripts")); import vung_mau; print("Clip:", vung_mau.lam(c, v, ra + ".mp4"))
        else: M.dau_ra(c, M.noi(tr, ct), ra, t=t, xuat_clip=a.xuat, lut=a.lut, prores=a.prores)
