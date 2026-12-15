"""Cảnh thật (video YouTube giấy phép Creative Commons CC BY, được dùng lại khi ghi nguồn) → thẻ ảnh dán lên nền giấy.
python hinh_that.py = cắt sẵn khung hình 30 fps vào anh/khung/."""
import subprocess, sys
from pathlib import Path
D = Path(__file__).parent; KH = D / "anh" / "khung"
NG = {"pl": "Phường Phú Lợi", "mn": "Món ngon Quê Việt", "hn": "Hoàng Nhỏ TV", "ka": "Khúc Anh Hùng", "ch": "Cô hai Cà Mau", "ph": "Phường Phú Lợi"}
ID = {"pl": "qFtXdQiMuW4", "mn": "lsD66j0V488", "hn": "r_eEU0swfqk", "ka": "Z8lsyy3feG4", "ch": "pjYIk_DDv_w", "ph": "34rxu9GGUU8"}
# tên: (nguồn, giây bắt đầu, giây nguồn dùng, tốc độ, rộng, cao, khung cắt x0 y0 x1 y1 theo tỉ lệ)
F = (0, 0, 1, 1); HN = (.06, .12, .94, .88); CH = (.02, .13, .88, .99); V = (.06, 0, .94, 1)
C = {
 "bay_banh": ("ka", 14.1, 9.7, .97, 620, 350, F), "nhan_pia": ("pl", 36.6, 5.6, 1.5, 620, 350, F), "dia_banh": ("mn", 785.25, 2.8, .7, 620, 350, F),
 "day_tiem": ("pl", 264.35, 1.9, 1, 980, 560, (.1, .1, .9, .9)), "hai_nguoi_mua": ("pl", 276.92, 2.5, 1.2, 980, 560, F), "mo_hop": ("ph", 40.0, 2.2, 1, 980, 560, F), "nguoi_ban": ("pl", 309.32, 2.9, 1, 980, 560, F),
 "bien_tiem": ("pl", 129.48, 1.5, 1, 520, 300, F), "ke_tiem": ("pl", 133.5, 4, 1.4, 520, 300, F), "sieu_thi": ("ch", 493.5, 9, 3, 520, 300, CH),
 "lo_nay": ("hn", 618.2, 5, 1.2, 620, 350, HN), "ke_nhieu_hang": ("ph", 42.35, 2.0, .9, 980, 560, F),
 "banh_lo": ("pl", 108.4, 5.5, 1.15, 860, 484, F), "boc_that": ("hn", 1173.3, 9.6, 1, 760, 428, (.16, .16, .84, .84)), "mieng_banh": ("mn", 725.9, 4.0, 1, 760, 428, F),
 "tho_lam": ("pl", 87.8, 3.35, .9, 800, 440, V), "bot_nuoc": ("mn", 447.2, 1.6, 1, 470, 330, (.2, 0, 1, 1)), "bot_dau": ("mn", 449.0, 1.4, 1, 470, 330, (.15, 0, .95, 1)),
 "boc_bot": ("mn", 519.8, 2.15, 1, 800, 440, (.36, .47, .83, .95)), "can_1": ("hn", 508.5, 5, 3.2, 800, 440, HN), "cuon": ("hn", 517.5, 5, 4, 800, 440, HN), "can_2": ("hn", 445.6, 3.8, 2.4, 800, 440, HN),
 "la_bot": ("pl", 119.12, 2.6, 1, 800, 440, F), "lop_vo": ("ka", 54.7, 2.4, 1, 800, 440, F), "nuong": ("mn", 672.9, 1.9, 1.3, 800, 440, (.0, .0, .88, .88)), "be_doi": ("ka", 26.15, 2.9, 1, 800, 440, F),
 "tho_dong": ("pl", 70.6, 4.1, 1, 440, 470, (.2, 0, .76, 1)), "cam_banh": ("mn", 725.9, 4.1, 1, 440, 470, (.28, 0, .84, 1)),
 "boc_an": ("mn", 714.4, 4.8, .8, 420, 285, (.12, .0, .95, 1)), "boc_an2": ("mn", 725.9, 4.0, 1, 420, 285, (.1, .08, .95, 1)), "can_an": ("hn", 1190.6, 3.0, 1, 420, 285, HN), "mc_an": ("mn", 719.45, 3.4, 1, 420, 285, (.22, .02, .78, .72)),
}


def cat(ten):
    g, s, d, v, w, h, (a, b, c, e) = C[ten]; out = KH / ten; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.jpg"): f.unlink()
    loc = (f"setpts=(PTS-STARTPTS)/{v},fps=30,crop=iw*{c - a}:ih*{e - b}:iw*{a}:ih*{b},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},"
           "eq=contrast=1.04:saturation=1.08,unsharp=5:5:0.5")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", str(D / "anh" / "vid" / (ID[g] + ".mp4")), "-an", "-vf", loc, "-q:v", "2", str(out / "%04d.jpg")], check=True)


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: list(ex.map(cat, sys.argv[1:] or C))
    for t in C: print(t, len(list((KH / t).glob("*.jpg"))), end=" · ")
else:
    from functools import lru_cache
    import numpy as np, cv2
    from PIL import Image, ImageDraw
    from khung_cat_dan import *

    @lru_cache(None)
    def _ds(ten): return sorted((KH / ten).glob("*.jpg"))
    @lru_cache(60)
    def _anh(p): return cv2.imdecode(np.fromfile(str(p), np.uint8), 1)[..., ::-1].astype(np.float32)

    def _vien(w, h, nguon):
        """Khung giấy trắng + băng keo + nhãn nguồn; phần hình để trống."""
        b = 14; im = Image.new("RGBA", (w + 2 * b, h + 2 * b), (252, 250, 244, 255)); im = L.bong(im, 14, .42, 8); ox, oy = (im.width - w) // 2, (im.height - h) // 2
        tr = Image.new("RGBA", im.size); d = ImageDraw.Draw(tr)
        for x in (ox + 26, ox + w - 136): d.rectangle((x, oy - 30, x + 110, oy + 6), fill=(246, 222, 140, 215))
        c = L.chu_anh("Video: " + nguon + " · CC BY", P.F_DEN, 17, TRANG); d.rounded_rectangle((ox + 8, oy + h - 34, ox + 24 + c.width, oy + h - 8), 6, fill=(20, 20, 20, 165)); tr.alpha_composite(c, (ox + 16, oy + h - 30))
        return np.asarray(im).astype(np.float32), np.asarray(tr).astype(np.float32), ox, oy

    def that(fr, t, ds, x, y, het=99.0):
        """Dãy cảnh thật [(tên, giây vào)…] trong cùng một thẻ tại (x, y); cảnh đầu bật vào, các cảnh sau cắt thẳng + nhích zoom."""
        if t < ds[0][1] or t > het + .18: return fr
        k = max(i for i, (_, t0) in enumerate(ds) if t >= t0); ten, t0 = ds[k]; fs = _ds(ten); v = _anh(fs[min(int((t - t0) * 30), len(fs) - 1)]); h, w = v.shape[:2]
        z = 1 + .05 * (1 - ez((t - t0) / .35)) + .012 * (t - t0)                # ảnh nhích nhẹ, không đứng yên
        v = cv2.warpAffine(v, np.float32([[z, 0, w / 2 * (1 - z)], [0, z, h / 2 * (1 - z)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        nen, tr, ox, oy = obj(("vien", w, h, C[ten][0]), lambda: _vien(w, h, NG[C[ten][0]])); im = nen.copy(); im[oy:oy + h, ox:ox + w, :3] = v; im[oy:oy + h, ox:ox + w, 3] = 255
        a = tr[..., 3:] / 255; im[..., :3] = im[..., :3] * (1 - a) + tr[..., :3] * a; im[..., 3] = np.maximum(im[..., 3], tr[..., 3])
        return pop(fr, im, x, y, t - ds[0][1], dai=het - ds[0][1])
