"""Học màu từ video/ảnh mẫu → thư viện look. hoc <mẫu…> --ten X | ds | ap-dung <clip> --mau X --ra Y | so <clip> --mau X"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
import json
TV = Path(__file__).resolve().parents[1] / "thu_vien"
def bo_vien(c):                                            # bỏ dải đen trên/dưới, trái/phải của mẫu
    m = c.max(-1) > .06; h, d = m.mean(1) > .02, m.mean(0) > .02
    if h.sum() < 40 or d.sum() < 40: return None
    a, b = np.flatnonzero(h)[[0, -1]]; x, y = np.flatnonzero(d)[[0, -1]]; return c[a:b + 1, x:y + 1]
def nap(ten):
    f = TV / f"{ten}.json"
    if not f.exists(): raise SystemExit(f"Chưa học mẫu {ten}. Có: {', '.join(p.stem for p in TV.glob('*.json')) or 'chưa có'}")
    return json.loads(f.read_text(encoding="utf-8"))
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["hoc", "ds", "ap-dung", "so"]); P.add_argument("file", nargs="*"); P.add_argument("--ten"); P.add_argument("--mau"); P.add_argument("--manh", type=float, default=.65); P.add_argument("--n", type=int, default=24)
    P.add_argument("--tu", type=float); P.add_argument("--den", type=float); P.add_argument("--truoc"); P.add_argument("--nhan-xet", default="")
    P.add_argument("--ra"); P.add_argument("--luc", type=float); P.add_argument("--xuat", action="store_true"); P.add_argument("--lut", action="store_true"); P.add_argument("--prores", action="store_true"); a = P.parse_args()
    if a.viec == "ds":
        for p in sorted(TV.glob("*.json")): j = json.loads(p.read_text(encoding="utf-8")); print(f"{p.stem:28s} {j['mo_ta']}  {j.get('nhan_xet', '')}")
        raise SystemExit
    if not a.file: raise SystemExit("cần file")
    if a.viec == "hoc":
        if not a.ten: raise SystemExit("cần --ten")
        K = [x for f in a.file for x in (bo_vien(c) for c in M.lay_khung(f, a.n, a.tu, a.den)) if x is not None]
        if not K: raise SystemExit("Mẫu toàn khung đen")
        h = max(1, int(np.median([k.shape[0] for k in K]))); s = M.thong_ke(K); v = s["vung"]; q = s["phan_vi"]
        s["mo_ta"] = f"đen {q['5']:.2f} · giữa {q['50']:.2f} · sáng {q['95']:.2f} · bão hoà {s['bao_hoa']:.3f} · bóng {M.ten_mau(v['toi'])} · giữa {M.ten_mau(v['giua'])} · sáng {M.ten_mau(v['sang'])}"
        f = TV / f"{a.ten}.json"; cu = json.loads(f.read_text(encoding="utf-8")).get("nhan_xet", "") if f.exists() else ""; s["nhan_xet"] = a.nhan_xet or cu; s["so_khung"] = len(K); M.ghi_json(s, f); print(s["mo_ta"], "\nĐã lưu:", f)
        if a.ra: print("Bảng khung mẫu:", M.luoi([(str(j + 1), k) for j, k in enumerate(K[:12])], a.ra + "_mau.jpg", 4, 420), "← MỞ RA XEM, ghi --nhan-xet")
    else:
        D = nap(a.mau); c = a.file[0]; tr = M.doc_ct(a.truoc) if a.truoc else {}; i = M.do_file(c); K = [M.ap(tr, x, i["day_du"]) for x in M.lay_khung(c, 8, a.tu, a.den)]; s = M.thong_ke(K); print("Lệch so với mẫu:", M.lech(s, D, "ca"))
        if (s["phan_vi"]["50"] < .16) != (D["phan_vi"]["50"] < .16): print("CHÚ Ý: mẫu và clip khác hẳn bối cảnh sáng/tối → giảm --manh hoặc học mẫu cùng bối cảnh")
        if a.viec == "ap-dung":
            if not a.ra: raise SystemExit("cần --ra")
            ct = M.khop(K, D, a.manh, "ca"); ct["ten"] = f"hoc_{a.mau}"; print("Sau khi áp   :", M.lech(M.thong_ke([M.ap(ct, x) for x in K]), D, "ca")); M.dau_ra(c, M.noi(tr, ct), a.ra, t=a.luc, xuat_clip=a.xuat, lut=a.lut, prores=a.prores)
