"""Khớp màu nhiều clip theo một clip/khung chuẩn. khop <clip…> --chuan <clip|ảnh> --ra <thư mục>"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["do", "khop"]); P.add_argument("clip", nargs="+"); P.add_argument("--chuan", required=True); P.add_argument("--chuan-ct", help="công thức đã áp cho clip chuẩn")
    P.add_argument("--chuan-tu", type=float); P.add_argument("--chuan-den", type=float); P.add_argument("--tu", type=float); P.add_argument("--den", type=float)
    P.add_argument("--kieu", choices=["khac-canh", "cung-canh"], default="khac-canh"); P.add_argument("--manh", type=float, default=.8); P.add_argument("--n", type=int, default=8)
    P.add_argument("--ra"); P.add_argument("--xuat", action="store_true"); P.add_argument("--lut", action="store_true"); a = P.parse_args(); k = "canh" if a.kieu == "cung-canh" else "xam"
    R = M.lay_khung(a.chuan, a.n, a.chuan_tu, a.chuan_den)
    if a.chuan_ct: c0 = M.doc_ct(a.chuan_ct); d0 = M.do_file(a.chuan)["day_du"]; R = [M.ap(c0, x, d0) for x in R]
    D = M.thong_ke(R); o = [("CHUẨN " + Path(a.chuan).stem, R[len(R) // 2])]
    if a.viec == "khop" and not a.ra: raise SystemExit("cần --ra <thư mục>")
    for c in a.clip:
        K = M.lay_khung(c, a.n, a.tu, a.den); s = M.thong_ke(K); l = M.lech(s, D, k); ten = Path(c).stem; print(f"{ten}: lệch sáng {l['sang']}, màu {l['mau']}, bão hoà {l['bao_hoa']:+d} %", end="")
        if k == "xam" and min(s["do_tin"], D["do_tin"]) < .3: print("  [ít vùng xám: khớp màu kém tin, xem kỹ ảnh]", end="")
        if (s["phan_vi"]["50"] < .16) != (D["phan_vi"]["50"] < .16): print("  [một bên cảnh đêm, một bên ngày: đừng khớp]", end="")
        if a.viec == "do": print(); continue
        ct = M.khop(K, D, a.manh, k); ct["ten"] = f"khop_{ten}"; K2 = [M.ap(ct, x) for x in K]; l2 = M.lech(M.thong_ke(K2), D, k); print(f"  →  sáng {l2['sang']}, màu {l2['mau']}, bão hoà {l2['bao_hoa']:+d} %")
        g = Path(a.ra) / f"{ten}_khop"; M.ghi_json(ct, str(g) + ".json"); o += [(ten + " · GỐC", K[len(K) // 2]), (ten + " · ĐÃ KHỚP", K2[len(K) // 2])]
        if a.lut: M.ghi_cube(M.nuong(ct, 33), str(g) + ".cube", g.name)
        if a.xuat: print("   ", M.xuat(c, ct, str(g) + ".mp4"))
    if a.viec == "khop":
        b = []
        for j in range(1, len(o), 2): b += [o[0], o[j], o[j + 1]]
        print("Bảng so:", M.luoi(b, Path(a.ra) / "bang_khop.jpg"), "← MỞ RA XEM")
