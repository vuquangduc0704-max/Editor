"""Chỉnh màu điện ảnh theo look. ds | xem <clip> --ra X (bảng mọi look) | chinh <clip> --look ten --ra X"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
import json
BO = json.loads((Path(__file__).resolve().parents[1] / "bo_look.json").read_text(encoding="utf-8"))
def look(ten, dam=1.0):
    if ten not in BO: raise SystemExit(f"Không có look {ten}. Có: {', '.join(BO)}")
    ct = {k: v for k, v in BO[ten].items() if k != "dung_cho"}; ct["ten"] = ten; ct["manh"] = dam; return ct
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["ds", "xem", "chinh"]); P.add_argument("clip", nargs="?"); P.add_argument("--look", default="auto365_toi"); P.add_argument("--dam", type=float, default=.8, help="độ đậm 0..1")
    P.add_argument("--truoc", help="công thức chạy trước (sửa màu / log)"); P.add_argument("--them", help="json ghi đè tham số look"); P.add_argument("--chi", help="chỉ xem các look này, cách nhau dấu phẩy")
    P.add_argument("--ra"); P.add_argument("--luc", type=float); P.add_argument("--xuat", action="store_true"); P.add_argument("--lut", action="store_true"); P.add_argument("--prores", action="store_true"); a = P.parse_args()
    if a.viec == "ds": [print(f"{k:16s} {v['dung_cho']}") for k, v in BO.items()]; raise SystemExit
    if not a.clip or not a.ra: raise SystemExit("cần <clip> và --ra")
    tr = M.doc_ct(a.truoc) if a.truoc else {}; i = M.do_file(a.clip)
    if a.viec == "xem":
        g = M.doc_khung(a.clip, a.luc if a.luc is not None else i["giay"] / 2, 960, i); o = [("GỐC", g)] + [(k, M.ap(M.noi(tr, look(k, a.dam)), g, i["day_du"])) for k in (a.chi.split(",") if a.chi else BO)]
        print("Bảng look:", M.luoi(o, a.ra + "_cac_look.jpg"), "← MỞ RA XEM")
    else:
        l = look(a.look, a.dam)
        if a.them: l.update(json.loads(a.them))
        M.dau_ra(a.clip, M.noi(tr, l), a.ra, t=a.luc, xuat_clip=a.xuat, lut=a.lut, prores=a.prores)
