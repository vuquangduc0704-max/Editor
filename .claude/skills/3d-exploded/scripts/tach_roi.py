"""Tách rời linh kiện (exploded view) + nhãn tiếng Việt có đường dẫn mảnh.
python tach_roi.py --dai 6 --ra tach.mp4 · file riêng: --mau-vat sp.glb (mỗi linh kiện 1 nhánh trong file) · --lap-lai: ráp lại ở cuối · --tach-nhan: nhãn ra MOV riêng
--tuan-tu: từng món ra lần lượt, máy lượn từ chính diện sang bên · --can-vao "Chip LED": tách xong đẩy máy vào sát món đó · --vo-kinh "Vỏ dẫn sáng": vỏ trong thấy ruột"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
import blender_chay as B
import nhan3d as N
a = B.tham_so(__doc__); N.tham_so(a); a.add_argument("--lap-lai", action="store_true"); a.add_argument("--huong", default="", help="x|y|z|toa (toả tròn); trống = trục dài nhất"); a.add_argument("--khe", type=float, default=.34)
a.add_argument("--tuan-tu", action="store_true"); a.add_argument("--can-vao", default=""); a.add_argument("--bat-den", action="store_true", help="dùng với --can-vao: chip LED của den_bi bật sáng khi máy tới nơi"); a.add_argument("--phuong", type=float); a.add_argument("--cao", type=float); a = a.parse_args(); s = dict(kieu="tach_roi", lap_lai=a.lap_lai, khe=a.khe, moc_tach=[.08, .46, .80], tuan_tu=a.tuan_tu, can_vao=a.can_vao, bat_den=a.bat_den)
for k in ("huong", "phuong", "cao"):
    if getattr(a, k): s[k] = getattr(a, k)
if a.lap_lai and a.can_vao: raise SystemExit("--lap-lai và --can-vao không dùng chung: tách 2 clip")
if a.tuan_tu: s["moc_tach"] = [.05, .52, .80]
an = a.dai * .76 if a.lap_lai else a.dai * .62 if a.can_vao else None      # nhãn rút đi trước khi ráp lại / đẩy cận
if a.mau_vat != "den_bi": a.mau_vat = str(Path(a.mau_vat).resolve())
B.chay(a, s, N.ghep(a, a.dai * (.50 if a.tuan_tu else .44) if not a.can_vao else a.dai * .40, t_an=an))
