"""Sản phẩm xoay 360° lặp liền vòng / ảnh sản phẩm 2,5D.
python xoay.py --mau-vat sp.glb --dai 6 --khung 1080x1920 --ra xoay.mp4      (--nen trong --ra xoay.mov: nền trong suốt cho CapCut)
python xoay.py --mau-vat anh_da_tach_nen.png --ra sp.mp4                     (ảnh: chỉ nghiêng ±9°, vì ảnh không có mặt sau)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
import blender_chay as B
def tach_nen_trang(p, ra, cat=""):
    """Ảnh nền trắng → PNG trong suốt: loang màu trắng từ mép ảnh vào (trắng nằm TRONG sản phẩm được giữ)."""
    import cv2, numpy as np
    from PIL import Image
    im = Image.open(p)
    if cat: c = [float(v) for v in cat.split(",")]; im = im.crop((int(c[0] * im.width), int(c[1] * im.height), int(c[2] * im.width), int(c[3] * im.height)))
    if im.mode in ("RGBA", "LA") and np.asarray(im.convert("RGBA"))[..., 3].min() < 250: im = im.convert("RGBA")
    else:
        a = np.asarray(im.convert("RGB")).copy(); h, w = a.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8); vien = [(x, y) for x in range(0, w, 8) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 8) for x in (0, w - 1)]; n = 0
        for q in vien:
            if a[q[1], q[0]].min() > 228 and not m[q[1] + 1, q[0] + 1]: cv2.floodFill(a, m, q, 0, (7,) * 3, (7,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8)); n += 1
        if not n: raise SystemExit("Ảnh không có nền trắng để tách — gửi PNG đã tách nền.")
        k = 255 - m[1:-1, 1:-1]; k = cv2.GaussianBlur(cv2.erode(k, np.ones((3, 3), np.uint8)), (0, 0), .8); im = Image.fromarray(np.dstack([np.asarray(im.convert("RGB")), k]))
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()); im.save(ra); return str(ra)
a = B.tham_so(__doc__); a.add_argument("--vong", type=float, default=1, help="số vòng xoay"); a.add_argument("--goc-dau", type=float, default=-35); a.add_argument("--cao", type=float, default=None, help="độ cao máy (độ)"); a.add_argument("--day", type=float, default=.6, help="vật chiếm bao nhiêu khung")
a.add_argument("--cat", default="", help="ảnh: cắt lấy phần sản phẩm, tỉ lệ trái,trên,phải,dưới (bỏ logo góc ảnh), vd. 0,0.2,1,1"); a = a.parse_args(); s = dict(kieu="san_pham", vong=a.vong, goc_dau=a.goc_dau, day=a.day, san=a.nen != "trong")
if a.cao is not None: s["cao"] = a.cao
if Path(a.mau_vat).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"): Path(a.ra).parent.mkdir(parents=True, exist_ok=True); a.mau_vat = tach_nen_trang(a.mau_vat, Path(a.ra).resolve().with_name(Path(a.ra).stem + "_tach.png"), a.cat)
elif a.mau_vat != "den_bi": a.mau_vat = str(Path(a.mau_vat).resolve())
B.chay(a, s)
