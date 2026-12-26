"""So sánh và chỉnh màu từng cảnh. Mặc định chỉ giữ các bước kỹ thuật đã truyền."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "_mau"))
import mau as M
import numpy as np

BO = json.loads((ROOT / "bo_look.json").read_text(encoding="utf-8"))


def look(ten, dam=1.0):
    if not 0 <= dam <= 1:
        raise SystemExit("--dam phải từ 0 đến 1")
    if ten == "tu_nhien" or dam == 0:
        return {}
    if ten not in BO:
        raise SystemExit(f"Không có look {ten}. Có: tu_nhien, {', '.join(BO)}")
    return dict({k: v for k, v in BO[ten].items() if k != "dung_cho"}, ten=ten, manh=dam)


def review(a, base, info):
    # Each row shows the same instant, so lighting changes are visible across rows.
    duration = info["giay"]
    times = [a.luc if a.luc is not None else duration / 2]
    if a.viec == "soat" and not info["anh"] and a.luc is None:
        last = max(0, duration - 1 / (info["fps"] or 25) - .001)
        times = sorted({min(last, duration * p) for p in (.1, .5, .9)})
    names = a.chi.split(",") if a.chi else list(BO) if a.viec == "xem" else []
    names = [n.strip() for n in names if n.strip() != "tu_nhien"]
    cells, report = [], []
    for t in times:
        raw = M.doc_khung(a.clip, t, 640, info)
        variants = [("GỐC", raw)]
        if base or a.viec == "soat":
            variants.append(("TỰ NHIÊN", M.ap(base, raw, info["day_du"])))
        for name in names:
            recipe = M.noi(base, look(name, a.dam))
            variants.append((name, M.ap(recipe, raw, info["day_du"])))
        for label, rgb in variants:
            cells.append((f"{t:.2f}s {label}", rgb))
            if a.viec == "soat":
                y = M.luma(rgb)
                report.append(dict(time=t, variant=label,
                    luma_p05_p50_p95=np.percentile(y, [5,50,95]).round(4).tolist(),
                    near_black_pct=round(float((y <= .02).mean()*100), 3),
                    near_white_pct=round(float((y >= .98).mean()*100), 3)))
    if a.viec == "soat":
        M.ghi_json(report, a.ra + "_do.json")
        print(M.luoi(cells, a.ra + "_soat.jpg", cot=len(variants), rong=420))
    else:
        print(M.luoi(cells, a.ra + "_cac_look.jpg"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("viec", choices=["ds", "xem", "soat", "chinh"])
    p.add_argument("clip", nargs="?")
    p.add_argument("--look", default="tu_nhien", choices=["tu_nhien", *BO])
    p.add_argument("--dam", type=float, default=.35, help="Độ đậm look 0..1")
    p.add_argument("--truoc", help="Công thức nền đã duyệt")
    p.add_argument("--them", help="JSON thông số riêng cho cảnh")
    p.add_argument("--chi", help="Các look so sánh, cách nhau bằng dấu phẩy")
    p.add_argument("--ra")
    p.add_argument("--luc", type=float)
    for flag in ("xuat", "lut", "prores"):
        p.add_argument("--" + flag, action="store_true")
    a = p.parse_args()
    if a.viec == "ds":
        print("tu_nhien         Giữ màu nền, không thêm look")
        for k, v in BO.items():
            print(f"{k:16s} {v['dung_cho']}")
        return
    if not a.clip or not a.ra:
        p.error("cần <clip> và --ra")
    if not 0 <= a.dam <= 1:
        p.error("--dam phải từ 0 đến 1")
    base = M.doc_ct(a.truoc) if a.truoc else {}
    if a.viec != "chinh":
        if a.them or a.look != "tu_nhien" or a.xuat or a.lut:
            p.error("Dùng --chi để so sánh, chinh để chỉnh hoặc xuất")
        review(a, base, M.do_file(a.clip))
        return
    style = look(a.look, a.dam)
    if a.them and a.dam:
        custom = json.loads(a.them)
        if not isinstance(custom, dict) or "manh" in custom:
            p.error("Dùng JSON đối tượng và --dam để đặt độ đậm")
        style.update(custom, manh=a.dam)
    recipe = M.noi(base, style) or {"ten": "tu_nhien"}
    M.dau_ra(a.clip, recipe, a.ra, t=a.luc, xuat_clip=a.xuat, lut=a.lut, prores=a.prores)


if __name__ == "__main__":
    main()
