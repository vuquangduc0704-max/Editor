"""Tách rời linh kiện (exploded view) + nhãn tiếng Việt có đường dẫn mảnh.
python tach_roi.py --dai 6 --ra tach.mp4 · file riêng: --mau-vat sp.glb (mỗi linh kiện 1 nhánh trong file) · --lap-lai: ráp lại ở cuối · --tach-nhan: nhãn ra MOV riêng"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
import blender_chay as B
import nhan3d as N
a = B.tham_so(__doc__); N.tham_so(a); a.add_argument("--lap-lai", action="store_true"); a.add_argument("--huong", default="", help="x|y|z|toa (toả tròn); trống = trục dài nhất"); a.add_argument("--khe", type=float, default=.34)
a.add_argument("--phuong", type=float); a.add_argument("--cao", type=float); a = a.parse_args(); s = dict(kieu="tach_roi", lap_lai=a.lap_lai, khe=a.khe, moc_tach=[.08, .46, .80])
for k in ("huong", "phuong", "cao"):
    if getattr(a, k): s[k] = getattr(a, k)
if a.lap_lai and a.nhan != "khong": print("LƯU Ý: có --lap-lai thì nên --tach-nhan hoặc --nhan khong (nhãn không tự ẩn khi ráp lại)")
if a.mau_vat != "den_bi": a.mau_vat = str(Path(a.mau_vat).resolve())
B.chay(a, s, N.ghep(a, a.dai * .44))
