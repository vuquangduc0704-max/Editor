"""Soát màu bản dựng trước khi giao: cháy/chết, vượt chuẩn, ám màu, da MC, lệch màu giữa hai cảnh liền nhau, nhãn màu. <clip> --ra X"""
import argparse, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); sys.path.insert(1, str(Path(__file__).resolve().parents[2] / "skin-tone/scripts")); import mau as M, numpy as np, mau_da as D
def moi_cat(f, i):
    w, h = 96, 54; r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:v:0", "-vf", f"scale={w}:{h}:flags=area,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True); a = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3).astype(np.float32) / 255
    d = np.abs(np.diff(a, axis=0)).mean((1, 2, 3)); H = np.stack([np.histogram(x @ M.W709.astype(np.float32), 24, (0, 1))[0] for x in a]) / (w * h); dh = np.abs(np.diff(H, axis=0)).sum(1) / 2; c = [0]
    for k in range(len(d)):
        q = np.median(d[max(0, k - 8):k + 9])
        if d[k] > .07 and d[k] > 3.5 * q + .02 and (dh[k] > .12 or d[k] > .14) and k + 1 - c[-1] >= max(3, i["fps"] * .2): c.append(k + 1)
    return c + [len(a)], a
def soat(f, bo=()):
    i = M.do_file(f); C, a = moi_cat(f, i); fps = i["fps"]; R = []; loi = []; nhac = []; gop = {}
    if i["bit"] and (i["range"] == "pc"): loi.append((None, "file gắn thang ĐẦY ĐỦ (pc) → CapCut/TikTok dễ hiện sai tương phản, xuất lại thang tv"))
    if i["matran"] not in ("bt709",) and not i["rgb"]: (loi if i["matran"].startswith("bt2020") else nhac).append((None, f"nhãn ma trận màu là {i['matran']}" + (", không phải Rec.709" if i["matran"] != "unknown" else ": thiếu nhãn, trình phát có thể hiện lệch màu")))
    if i["trc"] in ("arib-std-b67", "smpte2084"): loi.append((None, "file HDR: cần chuyển Rec.709 trước khi giao"))
    for s, e in zip(C, C[1:]):
        t0, t1 = s / fps, e / fps; d = t1 - t0; K = [M.doc_khung(f, min(t0 + d * x, t1 - .6 / fps), 640, i) for x in ((.5,) if d < .5 else (.2, .5, .8))]; q = M.thong_ke(K); m = q["phan_vi"]; dem = m["50"] < .16; r = dict(t0=round(t0, 2), t1=round(t1, 2), **q); R.append((r, K[len(K) // 2])); L = []
        if m["99"] < .03: nhac.append((t0, f"khung đen {d:.1f}s")); r["den"] = True; continue
        if not dem and q["chay_luma"] > 8: (L if q["chay_luma"] > 18 else gop.setdefault("cháy trắng 8–18 % (xe trắng, trời trắng thường gặp; xem nắp ca-pô còn khối không)", [])).append(f"cháy trắng {q['chay_luma']:.0f} % khung hình" if q["chay_luma"] > 18 else t0)
        if not dem and q["chet"] > 15: (L if q["chet"] > 35 else gop.setdefault("mất chi tiết vùng tối 15–35 % (nền đen cố ý thì bỏ qua)", [])).append(f"mất chi tiết vùng tối {q['chet']:.0f} %" if q["chet"] > 35 else t0)
        if q["sieu_trang"] > 1: gop.setdefault("điểm sáng vượt 100 %, bị cắt khi phát", []).append(t0)
        if m["5"] > .14 and m["95"] < .82: nhac.append((t0, "hình mờ, thiếu tương phản (hoặc còn là Log)"))
        if q["bao_hoa_p90"] > .20: nhac.append((t0, f"màu rực (bão hoà {q['bao_hoa_p90']:.2f})"))
        c = np.hypot(*q["trung_tinh"])
        if c > .02 and q["do_tin"] > .4 and not dem: L.append(f"{M.ten_mau(q['trung_tinh'])} toàn cảnh")
        g = M.doc_khung(f, (t0 + t1) / 2, 1920, i); mt = [x for x in M.tim_mat(g, .85) if x[3] > 60]
        if mt and len(p := M.diem_da(g, mt[0])) > 120:
            z = D.so(p); r["goc_da"] = round(z["goc"], 1); r["sang_da"] = round(z["sang"], 2); n = [x for x in D.nhan_xet(z) if x != "da tự nhiên"]
            if abs(z["goc"] - 123) > 10: L.append("màu da MC lệch: " + ", ".join(n))
            elif n:
                for x in n: gop.setdefault("da MC: " + x.rsplit(" ", 1)[0] if "°" in x else "da MC: " + x, []).append(t0)
        loi += [(t0, x) for x in L]
    for (x, _), (y, _) in zip(R, R[1:]):
        if x.get("den") or y.get("den") or x["phan_vi"]["50"] < .16 or y["phan_vi"]["50"] < .16: continue
        dm = np.hypot(*(np.array(x["trung_tinh"]) - y["trung_tinh"])); ds = abs(x["phan_vi"]["50"] - y["phan_vi"]["50"])
        if dm > .018 and min(x["do_tin"], y["do_tin"]) > .35: loi.append((y["t0"], f"hai cảnh liền nhau lệch tông màu ({M.ten_mau(x['trung_tinh'])} → {M.ten_mau(y['trung_tinh'])}): khớp bằng /color-match"))
        if ds > .34: gop.setdefault("nhảy sáng mạnh so với cảnh trước", []).append(y["t0"])
    if "goc_da" in str(R):
        g = [(x["t0"], x["goc_da"]) for x, _ in R if "goc_da" in x]; q = np.median([v for _, v in g]); nhac += [(t, f"da MC khác các cảnh còn lại {v - q:+.0f}°") for t, v in g if abs(v - q) > 7]
    nhac += [(None, f"{k}: " + ", ".join(gio(t) for t in v)) for k, v in gop.items()]
    return i, R, loi, nhac
def gio(t): return "cả clip" if t is None else f"{int(t // 60)}:{t % 60:04.1f}"
if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("clip", nargs="+"); P.add_argument("--ra", required=True); a = P.parse_args(); hong = 0
    for f in a.clip:
        i, R, loi, nhac = soat(f); hong += bool(loi); ra = a.ra if len(a.clip) == 1 else f"{a.ra}_{Path(f).stem}"; k = lambda x: -1 if x[0] is None else x[0]
        print(f"\n{Path(f).name}: {len(R)} cảnh · {'CẦN SỬA' if loi else 'ĐẠT'} ({len(loi)} lỗi, {len(nhac)} chỗ nên xem)"); [print(f"  LỖI  {gio(t):>8}  {x}") for t, x in sorted(loi, key=k)]; [print(f"  xem  {gio(t):>8}  {x}") for t, x in sorted(nhac, key=k)]
        M.ghi_json(dict(file=str(f), dat=not loi, loi=[[gio(t), x] for t, x in sorted(loi, key=k)], nen_xem=[[gio(t), x] for t, x in sorted(nhac, key=k)], canh=[r for r, _ in R]), ra + "_soat.json"); x = {t for t, _ in loi}
        for j in range(0, len(R), 40): print("Bảng cảnh:", M.luoi([(("LỖI " if r["t0"] in {round(z, 2) for z in x if z is not None} else "") + gio(r["t0"]), g) for r, g in R[j:j + 40]], f"{ra}_bang{j // 40 + 1}.jpg", 5, 380))
    raise SystemExit(1 if hong else 0)
