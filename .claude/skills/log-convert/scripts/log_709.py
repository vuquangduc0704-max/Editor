"""Log/HLG → Rec.709 đúng profile. nhan-biet <clip…> | chuyen <clip…> [--profile auto|slog3|…] [--lut-hang x.cube] --ra <thư mục> | ds"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np
import os, re
SONY = {"s-log3": "slog3", "slog3": "slog3", "s-log2": "slog2", "slog2": "slog2", "hlg": "hlg", "rec709": "rec709", "rec2100-hlg": "hlg", "s-cinetone": "rec709", "still": "rec709", "movie": "rec709"}
def nhan(f):
    """→ (profile | 'rec709' | None, gamut | None, căn cứ)"""
    i = M.do_file(f); n = os.path.getsize(f); d = b""
    with open(f, "rb") as h: d = h.read(3 << 20); h.seek(max(0, n - (6 << 20))); d += h.read()
    for x in (Path(f).with_name(Path(f).stem + "M01.XML"), Path(f).with_suffix(".XML")):
        if x.exists(): d += x.read_bytes()
    g = re.search(rb'CaptureGammaEquation" value="([^"]+)"', d); p = re.search(rb'CaptureColorPrimaries" value="([^"]+)"', d)
    if g:
        a, b = g[1].decode().lower(), (p[1].decode().lower() if p else ""); k = next((v for t, v in SONY.items() if a.startswith(t)), None); q = "sgamut3cine" if "cine" in a + b and "gamut3" in b.replace("-", "") + a.replace("-", "") or "cine" in b else "sgamut3" if "gamut" in b else None
        return k, (q if k in ("slog3", "slog2") else None), f"Sony ghi trong file: {a} / {b or '?'}"
    if i["trc"] == "arib-std-b67": return "hlg", None, "nhãn video HLG"
    if i["trc"] == "smpte2084": return None, None, "HDR PQ: chưa hỗ trợ, cần xuất lại SDR"
    ap_ = any("apple" in str(v).lower() for v in i["tags"].values())
    if ap_ and i["prim"] == "bt2020" and i["trc"] in ("unknown", "reserved"): return "applelog", None, "iPhone ProRes BT.2020 không có đường cong → Apple Log"
    s = M.thong_ke(M.lay_khung(f, 6)); q = s["phan_vi"]; nghi = q["1"] > .10 and q["99"] < .80 and s["bao_hoa"] < .03 and i["bit"] >= 10
    if nghi: return None, None, f"NGHI LÀ LOG (đen {q['1']:.2f}, trắng {q['99']:.2f}, nhạt màu) nhưng file không ghi profile → hỏi người quay, truyền --profile"
    return "rec709", None, f"nhãn {i['trc']}, hình đủ tương phản (đen {q['1']:.2f}, trắng {q['99']:.2f})"
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["nhan-biet", "chuyen", "ds"]); P.add_argument("clip", nargs="*"); P.add_argument("--profile", default="auto"); P.add_argument("--gamut", choices=list(M.nen_log.GAMUT)); P.add_argument("--ev", type=float, default=0.0)
    P.add_argument("--lut-hang", help="LUT chính hãng (bắt buộc với DJI D-Log M)"); P.add_argument("--ra"); P.add_argument("--luc", type=float); P.add_argument("--xuat", action="store_true"); P.add_argument("--lut", action="store_true"); P.add_argument("--prores", action="store_true"); a = P.parse_args()
    if a.viec == "ds": [print(f"{k:9s} {v[2]:22s} gamut {v[1]}") for k, v in M.nen_log.PROFILE.items()]; print("dlogm     DJI D-Log M            cần --lut-hang (DJI không công bố công thức)"); raise SystemExit
    for c in a.clip:
        k, g, cc = nhan(c); print(f"{Path(c).name}: {M.nen_log.PROFILE[k][2] if k in M.nen_log.PROFILE else 'Rec.709 sẵn' if k == 'rec709' else 'CHƯA RÕ'}  ({cc})")
        if a.viec == "nhan-biet": continue
        if not a.ra: raise SystemExit("cần --ra <thư mục>")
        if a.lut_hang:
            if k == "rec709": print("  File này đã là Rec.709 → BỎ QUA, không áp LUT Log"); continue
            ct = {"ten": "log_lut_hang", "lut": str(Path(a.lut_hang).resolve())}; ct.update({"ev": a.ev} if a.ev else {})
        else:
            if a.profile.lower().replace("-", "") in ("dlogm",): raise SystemExit("D-Log M không có công thức công bố: tải LUT 'D-Log M to Rec.709' đúng đời máy trên trang DJI rồi truyền --lut-hang")
            if a.profile != "auto":
                if a.profile not in M.nen_log.PROFILE: raise SystemExit(f"profile không có: {a.profile} (xem lệnh ds)")
                if k and k != a.profile: raise SystemExit(f"  File ghi là {k}, không phải {a.profile} → dừng để khỏi hỏng màu")
                k = a.profile
            if k == "rec709": print("  Đã là Rec.709 → không cần chuyển"); continue
            if not k: print("  Chưa chắc profile → không tự chuyển"); continue
            ct = {"ten": f"log_{k}", "log": {"profile": k, **({"gamut": a.gamut or g} if a.gamut or g else {}), **({"ev": a.ev} if a.ev else {})}}
        M.dau_ra(c, ct, Path(a.ra) / f"{Path(c).stem}_709", t=a.luc, xuat_clip=a.xuat, lut=a.lut, prores=a.prores, truoc="LOG GỐC", sau="REC.709")
