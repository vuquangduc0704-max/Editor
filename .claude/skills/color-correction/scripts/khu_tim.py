"""Khử ám TÍM trên kính/thân xe đen phản chiếu trời. lut --ra X | xem <clip> --ra X | lam <clip...> --ra <thư mục>
Chỉ kéo dải hue 220-325° về trung tính, giữ độ sáng; đỏ, da, trời xanh, lá không đổi; tím đậm chỉ giảm nhẹ."""
import argparse, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_mau")); import mau as M, numpy as np


def khu(c, manh=.92):
    c = np.asarray(c, np.float64); mx, mn = c.max(-1), c.min(-1); d = np.where(mx > mn, mx - mn, 1)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = 60 * np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4))
    s = np.where(mx > 0, (mx - mn) / np.where(mx > 0, mx, 1), 0)
    k = manh * M.muot(h, 220, 240) * (1 - M.muot(h, 300, 325)) * (1 - .7 * M.muot(s, .30, .55))
    return c + (M.luma(c)[..., None] - c) * k[..., None]


def ghi_lut(f, manh, n=33):
    q = np.linspace(0, 1, n); b, g, r = np.meshgrid(q, q, q, indexing="ij")
    f = Path(f); f.parent.mkdir(parents=True, exist_ok=True)
    dong = [f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in khu(np.stack([r, g, b], -1), manh).reshape(-1, 3)]
    f.write_text(f'TITLE "khu_tim"\nLUT_3D_SIZE {n}\n' + "\n".join(dong) + "\n", encoding="ascii", newline="\n"); return f


def so_khung(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(f)], capture_output=True, text=True)
    return r.stdout.strip().strip(",")


def lam(vao, ra, lut):
    # Cùng số khung, fps, tiếng: đổi đường dẫn trong CapCut là khớp, không phải đụng thông số clip.
    if ra.exists(): raise SystemExit(f"Đã có {ra}, không ghi đè")
    ra.parent.mkdir(parents=True, exist_ok=True)
    ma = ["-c:v", "hevc_nvenc", "-preset", "p6", "-cq", "16"] if M.co_nvenc() else ["-c:v", "libx265", "-crf", "16", "-preset", "medium"]
    loc = f"scale=in_color_matrix=bt709:in_range=tv,format=gbrp,lut3d={lut.name}:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    r = subprocess.run(["ffmpeg", "-v", "error", "-n", "-i", str(vao), "-map", "0:v:0", "-map", "0:a?", "-c:a", "copy", "-fps_mode", "passthrough", "-vf", loc, *ma,
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-tag:v", "hvc1", str(ra)], cwd=lut.parent)
    a, b = so_khung(vao), so_khung(ra) if ra.exists() else "0"; tot = r.returncode == 0 and a == b
    print("OK" if tot else "LỖI", ra, f"{a}/{b} khung", flush=True); return tot


if __name__ == "__main__":
    P = argparse.ArgumentParser(); P.add_argument("viec", choices=["lut", "xem", "lam"]); P.add_argument("clip", nargs="*"); P.add_argument("--ra", required=True)
    P.add_argument("--luc", type=float); P.add_argument("--manh", type=float, default=.92, help="0..1"); a = P.parse_args()
    if a.viec == "lut": print(ghi_lut(a.ra if a.ra.endswith(".cube") else a.ra + ".cube", a.manh)); raise SystemExit
    if not a.clip: P.error("cần <clip>")
    if a.viec == "xem":
        o = []
        for c in a.clip:
            i = M.do_file(c); g = M.doc_khung(c, a.luc if a.luc is not None else i["giay"] / 2, 960, i); o += [(f"{Path(c).stem} GỐC", g), ("KHỬ TÍM", np.clip(khu(g, a.manh), 0, 1))]
        print(M.luoi(o, a.ra + "_khu_tim.jpg", cot=2, rong=840), "← MỞ RA XEM"); raise SystemExit
    with tempfile.TemporaryDirectory() as t:
        lut = ghi_lut(Path(t) / "khu_tim.cube", a.manh); ok = [lam(Path(c).resolve(), Path(a.ra).resolve() / (Path(c).stem + ".mp4"), lut) for c in a.clip]
    raise SystemExit(0 if all(ok) else 1)
