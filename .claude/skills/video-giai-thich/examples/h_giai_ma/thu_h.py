"""Ảnh thử các lớp kiểu H (giải mã dòng tiền). Chạy: python thu_h.py <ảnh_nền.jpg> <ra.jpg>"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import numpy as np, cv2
from PIL import Image
import phong_cach_giai_ma as G, lop_chu as L
ANH = sys.argv[1]
anh = np.asarray(Image.open(ANH).convert("RGB"))
def cover(a):
    h, w = a.shape[:2]; k = max(1080 / w, 1920 / h); a = cv2.resize(a, (int(w * k) + 1, int(h * k) + 1)); y = (a.shape[0] - 1920) // 2; x = (a.shape[1] - 1080) // 2
    return a[y:y + 1920, x:x + 1080]
nen = G.nen_broll(cover(anh))
kc = G.Kicker("05/2026 · thử đổi chủ cùng nhà xưởng"); td = G.TieuDeSerif(["Nợ *đi theo*", "nhà máy"])
so = G.SoDem(182000, mo_ta="tỷ đồng nợ và nghĩa vụ bên mua nhận", phu="cứ 1 đồng giá bán *gần 14 đồng nợ*", y=560)
xu = G.ChongXu(); the = G.the_anh(anh, 380, 300); dau = G.ConDau("BÁN"); dau2 = G.ConDau("MUA", G.XANH_LA, goc=-6)
luoi = G.LuoiO(nhan="DÂY CHUYỀN · 2025"); cot = G.CotSoSanh([100, 5], [G.DO, G.CYAN], ["nợ cũ · đi theo\nnhà máy", "nợ mới · ở lại\nvới hãng"])
tso = G.TheSoToi("05/2026", "~13.310 tỷ", "giá bán hai nhà máy")
dtg = G.DongThoiGian([(400, "chuyển nhượng", "05/2026"), (1200, "bên mua", ""), (2000, "thuê lại", ""), (2800, "vay mới", "30/11")], [(400, 760, tso)])
chk = G.CheckSoTron(["Giá gia công khi hai bên công bố", "Ngày chiếc xe đầu tiên tới khách", "Ngày nhà máy mới ra xe đầu tiên"])
lt = G.TheLichTrinh("đầu 2027", "UAE"); lt2 = G.TheLichTrinh("cuối 2027 – đầu 2028", "Mỹ · Châu Âu", G.CYAN); chip = G.Chip("xe tự lái cấp 4"); chip2 = G.Chip("kế hoạch cũ: nửa cuối 2026", G.DO, dac=False, gach=True)
def fr(i):
    f = nen.copy()
    if i == 0: f = kc.ve(f, 2); f = td.ve(f, 2); f = so.ve(f, 2); f = xu.ve(f, 2.5)
    if i == 1: f = kc.ve(f, 0.3); f = td.ve(f, 0.35)
    if i == 2: f = G.Kicker("cùng một tuần").ve(f, 2); f = G.bat_the(f, the, 110, 600, 1); f = G.bat_the(f, the, 560, 600, 1); f = dau.ve(f, 1, 300, 690); f = dau2.ve(f, 0.12, 760, 690); f = G.TieuDeSerif(["Ai đang giữ", "*khoản nợ?*"], y=1100).ve(f, 2)
    if i == 3: f = G.TieuDeSerif(["Cứ *100 chỗ,*", "~67 chỗ có xe"]).ve(f, 2); f = luoi.ve(f, 1.0)
    if i == 4: f = G.TieuDeSerif(["Nợ cũ *đi,*", "nợ mới *ở lại*"]).ve(f, 2); f = cot.ve(f, 1.6)
    if i == 5: f = dtg.ve(f, 1, cx=1300, z=0.45); f = G.vach_do(f, 540, 1150, 1920)
    if i == 6: f = dtg.ve(f, 1, cx=400, z=1.0)
    if i == 7:
        f = np.full_like(f, 30); f[:] = (20, 40, 70); f = G.cung_bay(f, (900, 900), (180, 700), 1.0); f = G.cung_bay(f, (900, 900), (300, 450), 0.6, G.CYAN)
        f = G.ghim(f, 900, 900, "Hải Phòng", 1); f = G.ghim(f, 180, 700, "UAE · đầu 2027", 1); f = lt.ve(f, 1, 90, 1250); f = lt2.ve(f, 1, 90, 1350); f = chip2.ve(f, 1, 100, 1460)
    if i == 8: f = G.TieuDeSerif(["Hiệu chuẩn = *chỉnh từng*", "cảm biến"]).ve(f, 2); f = G.xe_cam_bien(f, 540, 1100, (1, 1, 1)); f = chip.ve(f, 1, 110, 560)
    if i == 9: f = G.TieuDeSerif(["Bán nhà,", "rồi *thuê lại* để ở"]).ve(f, 2); f = G.so_do_nha(f, 540, 900, (1, 0.8, 0))
    if i == 10: f = G.TieuDeSerif(["Hãy nhìn *ba thứ*"]).ve(f, 2); f = chk.ve(f, 3, [0, 0.5, 1])
    if i == 11: f = G.cta_kenh(f, 1.8, "kenh.demo")
    return np.clip(f, 0, 255).astype(np.uint8)
fs = [cv2.resize(fr(i), (360, 640)) for i in range(12)]
sheet = np.vstack([np.hstack(fs[r * 6:(r + 1) * 6]) for r in range(2)])
Image.fromarray(sheet).save(sys.argv[2], quality=88); print("ok")
