"""Mỗi cảnh một công thức: canh.json → ảnh thử, clip đã chỉnh, LUT từng cảnh, clip so gốc | mới.
tung_canh.py can|xem|xuat canh.json --ra <thư mục>. Cú pháp canh.json: xem SKILL.md."""
import argparse, copy, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chinh_mau import M, look, np
FF = ["ffmpeg", "-v", "error", "-y"]


def run(c):
    r = subprocess.run(c, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode(errors="replace")[-900:])


def cong_thuc(k):
    ct = copy.deepcopy(look(k.get("look", "tu_nhien"), k.get("dam", 1)))
    ct.update(k.get("them", {}))
    for hue, doi in k.get("mau", {}).items():              # sửa đúng dải màu có sẵn trong look, dải chưa có thì thêm
        d = next((m for m in ct.setdefault("mau", []) if m["hue"] == float(hue)), None)
        if d is None: ct["mau"].append(d := {"hue": float(hue)})
        d.update(doi)
    ct["ten"] = k.get("ten", Path(k["file"]).stem); return ct


def do_canh(ks, xs, mats):
    """Vùng xám/tối chọn theo ảnh GỐC (cùng điểm trước và sau), da theo khuôn mặt."""
    g = M.oklab(np.concatenate([np.clip(x, 0, 1)[::4, ::4].reshape(-1, 3) for x in ks])); C = np.hypot(g[:, 1], g[:, 2]); L = g[:, 0]
    o = M.oklab(np.concatenate([np.clip(x, 0, 1)[::4, ::4].reshape(-1, 3) for x in xs])); r = {}
    for ten, m in (("xam", (C < .03) & (L > .3) & (L < .78)), ("trang", (C < .04) & (L > .82) & (L < .985)), ("toi", (C < .03) & (L > .12) & (L <= .3))):
        r[ten] = np.median(o[m, 1:], 0) if m.mean() > .02 else None
    q = [d for x, mm in zip(xs, mats) for f in mm[:1] for d in [M.diem_da(np.clip(x, 0, 1), f)] if len(d) > 30]
    if len(q) >= 2:
        q = np.concatenate(q); a = M.oklab(q); r["da"] = dict(sang=float(np.median(M.luma(q))), dam=float(np.median(np.hypot(a[:, 1], a[:, 2]))), goc=float(np.median(M.goc_da(q))))
    return r


def can(k, f, vong=5):
    """Gỡ ám ở vùng xám + tối, đưa da về 123° và khoảng sáng chung. Trả về cảnh đã cân + số đo trước, sau."""
    k = copy.deepcopy(k); i = M.do_file(f); ks = [M.doc_khung(f, t, 640, i) for t in np.linspace(k["tu"] + .1, k["den"] - .1, 5)]
    mats = [M.tim_mat(np.clip(x, 0, 1)) for x in ks]; dich = {"xam": np.array([-.002, .001]), "toi": np.array([-.004, -.003]), "trang": np.array([-.001, .003])}; dau = None; c = k.get("can", .85)
    for n in range(vong + 1):
        ct = cong_thuc(k); d = do_canh(ks, [M.ap(ct, x, i["day_du"]) for x in ks], mats); dau = dau or d
        if n == 0: dich = {x: dich[x] if d[x] is None else d[x] * (1 - c) + dich[x] * c for x in dich}    # can < 1: kính ướt, trời phản chiếu vốn có màu
        if n == vong: break
        t = {x: np.array(ct.get("tach_tong", {}).get(x, [0, 0]), float) for x in ("toi", "giua", "sang")}
        for vung, khoa in (("xam", ("giua",)), ("trang", ("sang",)), ("toi", ("toi",))):
            if d[vung] is not None:
                for x in khoa: t[x] = np.clip(t[x] + .8 * (dich[vung] - d[vung]), -.022, .022)
        k.setdefault("them", {})["tach_tong"] = {x: v.round(4).tolist() for x, v in t.items()}
        if "da" in d:
            a = d["da"]; m = next((x for x in ct.get("mau", []) if x["hue"] == 36), {}); s = m.get("sang", 0)
            s += .5 * (np.clip(a["sang"], .47, .70) - a["sang"]); x = m.get("xoay", 0) + .8 * (np.clip(a["goc"], 122, 125) - a["goc"]); b = m.get("bao_hoa", 1) * (np.clip(a["dam"], .050, .064) / a["dam"]) ** .8
            k.setdefault("mau", {}).setdefault("36", {}).update(sang=round(float(np.clip(s, -.04, .06)), 4), xoay=round(float(np.clip(x, -9, 9)), 2), bao_hoa=round(float(np.clip(b, .7, 1.2)), 3))
    return k, dau, d


def loc(i, co, ct=None, mem=0, tam=None, ten=""):
    v = f"scale={co[0]}:{co[1]}:force_original_aspect_ratio=increase:flags=area,crop={co[0]}:{co[1]},{M.loc_vao(i)}"
    if ct is None: return f"{v},{M.loc_ra(8)}"
    v += f",lut3d=file='{M.duong_loc(M.cube_tam(ct, i, tam, ten))}':interp=tetrahedral"
    if mem: v += (f",format=gbrp12le,split[a][b];[b]curves=all='0/0 0.55/0 0.85/0.55 1/0.8',gblur=sigma={26 * max(co) / 1920:.1f}[g];"
                  f"[a][g]blend=all_mode=screen:all_opacity={mem}")   # sáng mềm: chỉ vùng sáng toả nhẹ, chi tiết vẫn nét
    return f"{v},{M.loc_ra(8)}"


def main():
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["can", "xem", "xuat"]); P.add_argument("canh"); P.add_argument("--ra", required=True); a = P.parse_args()
    J = json.loads(Path(a.canh).read_text(encoding="utf-8")); ra = Path(a.ra).resolve(); T = ra / "tam"; T.mkdir(parents=True, exist_ok=True)
    co, fps = J.get("khung", [1920, 1080]), J.get("fps", 25); o, ds = [], {"goc": [], "moi": []}
    if a.viec == "can":                                    # ghi file mới, không đè bản anh đã chỉnh tay
        in_ = lambda d: " ".join(f"{x} {np.round(v, 3).tolist()}" for x, v in d.items() if x != "da" and v is not None) + (" da {sang:.2f}/{dam:.3f}/{goc:.0f}°".format(**d["da"]) if "da" in d else "")
        for n, k in enumerate(J["canh"]):
            if k.get("khoa"): continue                     # "khoa": true = cảnh bằng chứng, không tự cân
            J["canh"][n], d0, d1 = can(k, str(Path(J.get("goc", "")) / k["file"])); print(k["file"], "|", in_(d0), "→", in_(d1), flush=True)
        M.ghi_json(J, ra / "canh_can.json"); print("Đã ghi", ra / "canh_can.json"); return
    ENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "18", "-b:v", "0"] if M.co_nvenc() else ["-c:v", "libx264", "-crf", "16"]
    for n, k in enumerate(J["canh"]):
        f = str(Path(J.get("goc", "")) / k["file"]); i = M.do_file(f); ct = cong_thuc(k); ten = f"{n + 1:02d}_{Path(f).stem}"; mem = k.get("mem", J.get("mem", 0))
        loai = {"goc": loc(i, co), "moi": loc(i, co, ct, mem, T, ten)}
        for x, v in loai.items():
            if a.viec == "xem":
                p = T / f"{ten}_{x}.png"; run([*FF, "-ss", f"{(k['tu'] + k['den']) / 2:.3f}", "-i", f, "-frames:v", "1", "-filter_complex", v, str(p)]); o.append((f"{ten} {'GỐC' if x == 'goc' else 'MỚI'}", M.doc_khung(str(p), 0, 960)))
            else:
                p = T / f"{ten}_{x}.mp4"; run([*FF, "-ss", f"{k['tu']:.3f}", "-t", f"{k['den'] - k['tu']:.3f}", "-i", f, "-an", "-filter_complex", v, "-r", str(fps), "-pix_fmt", "yuv420p", *ENC, *M.NHAN, str(p)]); ds[x].append(p)
        if a.viec == "xuat": M.ghi_json(ct, ra / "tung_canh" / f"{ten}.json"); M.ghi_cube(M.nuong(ct, 33), ra / "tung_canh" / f"{ten}.cube", ten)
        print(ten, ct.get("ev", 0), flush=True)
    for p in T.glob("*.cube"): p.unlink()
    if a.viec == "xem": print(M.luoi(o, str(ra / "bang_goc_moi.jpg"), 4, 480), "← MỞ RA XEM"); return
    for x, v in ds.items():
        l = T / f"{x}.txt"; l.write_text("".join(f"file '{p.name}'\n" for p in v), encoding="utf-8")
        run([*FF, "-f", "concat", "-safe", "0", "-i", str(l), "-c", "copy", "-movflags", "+faststart+write_colr", str(ra / f"{x}.mp4")])
    xep = "vstack" if co[0] > co[1] else "hstack"
    run([*FF, "-i", str(ra / "goc.mp4"), "-i", str(ra / "moi.mp4"), "-filter_complex", f"[0:v][1:v]{xep},scale=iw/2:ih/2", "-pix_fmt", "yuv420p", *ENC, *M.NHAN, "-movflags", "+faststart+write_colr", str(ra / "so_sanh.mp4")])
    print("Xong:", ra / "moi.mp4", "|", ra / "so_sanh.mp4 (gốc trước, mới sau)")


if __name__ == "__main__": main()
