"""Sửa màu gốc: cân bằng trắng, phơi sáng, chân đen, cứu vùng siêu trắng. do <clip> | chinh <clip> --ra X"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
def tinh(clip, a):
    k = M.lay_khung(clip, a.n, a.tu, a.den); s = M.thong_ke(k); ct = {"ten": "sua_mau"}; y = []
    p5, p50, p95 = (s["phan_vi"][q] for q in ("5", "50", "95")); dem = p50 < .16
    if a.diem:
        x0, y0, w, h = a.diem; i = M.do_file(clip); g = M.doc_khung(clip, a.luc if a.luc is not None else i["giay"] / 2, 960, i); H, W = g.shape[:2]
        v = g[int(y0 * H):max(int((y0 + h) * H), int(y0 * H) + 2), int(x0 * W):max(int((x0 + w) * W), int(x0 * W) + 2)].reshape(-1, 3)
        if np.median(v.max(1)) > .985 or np.median(M.luma(v)) < .1: raise SystemExit("Điểm chuẩn bị cháy hoặc quá tối: chọn chỗ xám/trắng còn chi tiết (0,3–0,9)")
        t = np.median(M.lin(v), 0); g_ = float(t @ M.W709) / t; ct["wb"] = (1 + (g_ - 1) * a.manh_wb).round(4).tolist(); y.append(f"cân trắng theo điểm anh chỉ: {M.ten_mau(np.median(M.oklab(v)[:, 1:], 0))}")
    elif not a.khong_wb:
        ab = np.array(s["trung_tinh"]); C = np.hypot(*ab)
        if dem and not a.ep: y.append("cảnh đêm: KHÔNG tự cân trắng (giữ màu đèn thật)")
        elif C < .006: y.append("trắng đã cân")
        elif s["do_tin"] < .35 and not a.ep: y.append(f"nghi {M.ten_mau(ab)} nhưng ít vùng xám (độ tin {s['do_tin']}) → không tự sửa, chỉ điểm trung tính bằng --diem")
        else: ct["wb"] = (1 + (M.gain_xam(ab) - 1) * min(1, .4 + s["do_tin"] / 2) * a.manh_wb).round(4).tolist(); y.append(f"{M.ten_mau(ab)} (độ tin {s['do_tin']}) → cân lại")
    if a.ev is not None: ct["ev"] = a.ev
    elif dem: y.append("cảnh đêm/studio tối: giữ phơi sáng")
    else:
        e = 2.4 * np.log2(np.clip(.44 / p50, .5, 2)) * .5; tran = 2.4 * np.log2(.93 / max(p95, .05)); e = float(np.clip(min(e, max(tran, 0)) if e > 0 else e, -.8, .8))
        if e < 0: e = max(e * .6, -.4) if p50 > .66 else 0.0                                       # xe trắng/tường trắng làm số đo cao: chỉ hạ khi dư sáng rõ
        if abs(e) > .08: ct["ev"] = round(e, 2); y.append(f"phơi sáng {e:+.2f} EV (giữa {p50:.2f}, sáng {p95:.2f})")
    if s["sieu_trang"] > .3: ct["vai"] = .86; y.append(f"{s['sieu_trang']} % điểm nằm ở vùng 100–109 %: nén mềm để lấy lại chi tiết trắng")
    q1 = s["phan_vi"]["1"]
    if q1 > .07 and not dem and not a.giu_den: ct["cong"] = [[0, 0], [round(q1, 3), round(.035 + (q1 - .07) * .3, 3)], [.42, .415], [1, 1]]; y.append(f"chân đen {q1:.2f} hơi mờ → hạ xuống")
    if s["chay_luma"] > 2 and s["sieu_trang"] < .3: y.append(f"CHÚ Ý: {s['chay_luma']} % cháy trắng thật, không cứu được bằng chỉnh màu")
    return ct, s, y
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["do", "chinh"]); P.add_argument("clip", nargs="+")
    P.add_argument("--n", type=int, default=8); P.add_argument("--tu", type=float); P.add_argument("--den", type=float); P.add_argument("--diem", type=lambda s: [float(x) for x in s.split(",")], help="vùng trung tính x,y,rộng,cao theo tỉ lệ 0..1")
    P.add_argument("--ev", type=float); P.add_argument("--manh-wb", type=float, default=1.0); P.add_argument("--khong-wb", action="store_true"); P.add_argument("--ep", action="store_true", help="vẫn cân trắng khi độ tin thấp/cảnh đêm"); P.add_argument("--giu-den", action="store_true")
    P.add_argument("--ra"); P.add_argument("--luc", type=float); P.add_argument("--xuat", action="store_true"); P.add_argument("--lut", action="store_true"); P.add_argument("--prores", action="store_true"); a = P.parse_args()
    for c in a.clip:
        ct, s, y = tinh(c, a); print(f"\n{Path(c).name}: sáng giữa {s['phan_vi']['50']}, cháy {s['chay_luma']} %, chết đen {s['chet']} %, {M.ten_mau(s['trung_tinh'])}, độ tin {s['do_tin']}"); [print("  -", x) for x in y]
        if a.viec == "chinh":
            if not a.ra: raise SystemExit("cần --ra")
            M.dau_ra(c, ct, a.ra if len(a.clip) == 1 else f"{a.ra}_{Path(c).stem}", t=a.luc, xuat_clip=a.xuat, lut=a.lut, prores=a.prores)
