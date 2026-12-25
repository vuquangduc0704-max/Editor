"""Máy quay điện ảnh quanh sản phẩm 3D. python may_quay.py --cu can_canh,luot_ngang,vong_cung,day_vao --dai 8 --ra phim.mp4
Cú máy: day_vao · lui_ra · luot_ngang · vong_cung · can_cau · can_canh · doi_net · dolly_zoom · he_sang (tối đen, vệt sáng vẽ dần đường viền). Thêm ":<phần>" để chia thời lượng (day_vao:2 = dài gấp đôi).
--nhac bai.mp3: tự dời mối cắt vào đúng phách. --tach-cu: mỗi cú 1 file (đưa vào CapCut từng cảnh)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
import blender_chay as B
import subprocess
a = B.tham_so(__doc__); a.add_argument("--cu", default="can_canh,luot_ngang,vong_cung,day_vao"); a.add_argument("--nhac"); a.add_argument("--tu-giay", type=float, default=0, help="điểm bắt đầu trong bài nhạc"); a.add_argument("--tach-cu", action="store_true"); a = a.parse_args()
ds = [(x.split(":")[0], float(x.split(":")[1]) if ":" in x else 1.) for x in a.cu.split(",")]; tong = sum(d for _, d in ds); moc = [0.]
for _, d in ds: moc.append(moc[-1] + d / tong * a.dai)
if a.nhac:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "reference-learning" / "scripts")); import hoc_mau as M
    nh = M.am_thanh(a.nhac, a.tu_giay, a.dai); print(f"Nhạc {nh['bpm']} BPM"); nh.get("mo_ho") and print("LƯU Ý: nhạc đảo phách, máy không chắc vị trí phách → nghe lại mối cắt, lệch thì chỉnh --tu-giay hoặc tự chia thời lượng"); ph = [p for p in nh["phach"] if .4 < p < a.dai - .4]
    for i in range(1, len(moc) - 1):
        if ph: moc[i] = min(ph, key=lambda p: abs(p - moc[i])); ph = [p for p in ph if p > moc[i] + .4]
print("Mối cắt (s):", [round(m, 2) for m in moc]); cu = [dict(cu=c, dai=moc[i+1] - moc[i]) for i, (c, _) in enumerate(ds)]
if a.mau_vat != "den_bi": a.mau_vat = str(Path(a.mau_vat).resolve())
ra = B.chay(a, dict(kieu="dien_anh", cu_may=cu))
if a.tach_cu and not a.xem:
    f = [round(m * (a.dai * a.fps - 1) / a.dai) + (i > 0) for i, m in enumerate(moc)]; f[0] = 1; f[-1] = round(a.dai * a.fps) + 1; png = sorted((ra.parent / f"_{ra.stem}_khung").glob("k_*.png"))
    for i in range(len(cu)):
        r = ra.with_name(f"{ra.stem}_{i+1:02d}_{cu[i]['cu']}{ra.suffix}"); q = png[max(f[i], 1) - 1:f[i+1] - 1]; lst = ra.parent / "_ds.txt"
        c = ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"] if ra.suffix == ".mov" else ["-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-start_number", str(int(q[0].stem[2:])), "-i", str(q[0].parent / "k_%04d.png"), "-frames:v", str(len(q)), *c, "-vf", "scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(r)], check=True); print("CÚ:", r)
