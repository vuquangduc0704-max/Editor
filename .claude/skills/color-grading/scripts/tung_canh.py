"""Mỗi cảnh một công thức: canh.json → ảnh thử, clip đã chỉnh, LUT từng cảnh, clip so gốc | mới.
tung_canh.py xem|xuat canh.json --ra <thư mục>. Cú pháp canh.json: xem SKILL.md."""
import argparse, copy, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from chinh_mau import M, look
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


def loc(i, co, ct=None, mem=0, tam=None, ten=""):
    v = f"scale={co[0]}:{co[1]}:force_original_aspect_ratio=increase:flags=area,crop={co[0]}:{co[1]},{M.loc_vao(i)}"
    if ct is None: return f"{v},{M.loc_ra(8)}"
    v += f",lut3d=file='{M.duong_loc(M.cube_tam(ct, i, tam, ten))}':interp=tetrahedral"
    if mem: v += (f",format=gbrp12le,split[a][b];[b]curves=all='0/0 0.55/0 0.85/0.55 1/0.8',gblur=sigma={26 * max(co) / 1920:.1f}[g];"
                  f"[a][g]blend=all_mode=screen:all_opacity={mem}")   # sáng mềm: chỉ vùng sáng toả nhẹ, chi tiết vẫn nét
    return f"{v},{M.loc_ra(8)}"


def main():
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["xem", "xuat"]); P.add_argument("canh"); P.add_argument("--ra", required=True); a = P.parse_args()
    J = json.loads(Path(a.canh).read_text(encoding="utf-8")); ra = Path(a.ra).resolve(); T = ra / "tam"; T.mkdir(parents=True, exist_ok=True)
    co, fps = J.get("khung", [1920, 1080]), J.get("fps", 25); o, ds = [], {"goc": [], "moi": []}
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
