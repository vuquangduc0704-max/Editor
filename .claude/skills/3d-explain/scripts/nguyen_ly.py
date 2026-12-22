"""Mô phỏng nguyên lý trên mặt cắt đèn bi (mô hình mẫu).
--loai cos_pha: dò tia THẬT LED → chóa elip → màn chắn → thấu kính; màn chắn dựng = cốt (không tia nào đi lên), hạ xuống = pha
--loai tan_nhiet: nhiệt lan chip LED → trụ đồng → cánh nhôm, quạt hút gió mát (xanh) qua khe cánh rồi đẩy gió nóng (cam) ra
python nguyen_ly.py --loai cos_pha --dai 8 --ra cos_pha.mp4 [--moc-bat 1.0 --moc-pha 4.4]   (giây, đặt đúng chữ MC đọc)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
import blender_chay as B
import nhan3d as N
a = B.tham_so(__doc__); N.tham_so(a); a.add_argument("--loai", default="cos_pha", choices=["cos_pha", "tan_nhiet"]); a.add_argument("--moc-bat", type=float); a.add_argument("--moc-pha", type=float); a.add_argument("--tieu-de", default="", help="vd. 'ĐÈN CỐT|ĐÈN PHA'; 'khong' = bỏ"); a = a.parse_args()
if a.mau_vat != "den_bi": raise SystemExit("3d-explain chạy trên mô hình mẫu đèn bi. Sản phẩm khác: viết thêm cảnh trong _xuong/canh3d.py.")
b, p = a.moc_bat if a.moc_bat is not None else a.dai * .12, a.moc_pha if a.moc_pha is not None else a.dai * .55; td = None
if a.loai == "cos_pha":
    x = (a.tieu_de or "ĐÈN CỐT – TIA BỊ CHẶN PHÍA TRÊN|ĐÈN PHA – MÀN CHẮN HẠ XUỐNG").split("|"); td = None if a.tieu_de == "khong" else [(b, p - .05, x[0]), (p, 1e9, x[-1])]; cn = {"Thấu kính", "Màn chắn cos / pha", "Chóa phản xạ", "Chip LED"}
else: x = a.tieu_de or "NHIỆT ĐI TỪ CHIP LED RA CÁNH NHÔM"; td = None if x == "khong" else [(.3, 1e9, x)]; cn = {"Chip LED", "Khối tản nhiệt", "Quạt làm mát", "Chóa phản xạ"}
B.chay(a, dict(kieu="nguyen_ly", loai=a.loai, moc_bat=b / a.dai, moc_pha=p / a.dai), N.ghep(a, .5, td, cn, sole=False))
