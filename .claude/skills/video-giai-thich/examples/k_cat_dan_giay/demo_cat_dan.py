"""Demo kiểu I 'cắt dán giấy' (~12 s, không tiếng) — thử đủ đồ vật + chuyển động.
Chạy: python demo_cat_dan.py <ra.mp4>   (nội dung minh hoạ, chữ tự đặt, không phải số liệu thật)."""
import sys, subprocess
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import phong_cach_cat_dan as P, lop_chu as L

W, H, FPS, DAI = P.W, P.H, 30, 12.0
VUNG = {"A": [(560, 760), (900, 700), (980, 960), (860, 1240), (600, 1180), (520, 960)],
        "B": [(300, 1040), (520, 960), (600, 1180), (560, 1360), (330, 1320)],
        "C": [(120, 700), (560, 760), (520, 960), (300, 1040), (160, 940)]}
CH = [P.ThanhChuong("Vì sao chọn khu này?", t, i + 1, 4, kenh="Kênh địa phương") for i, t in enumerate(["Câu hỏi", "Khu đất", "Ngày khai trương", "Hỏi bạn"])]
BD = P.BanDoGiay(VUNG, [("Quận B", 440, 1180), ("Quận C", 300, 840)], [[(150, 1360), (500, 1060), (820, 820)]], "A")
N1 = P.Nhan(["QUẬN A?"], "vang", 110, -4, phu="hơn 10 năm trước"); N2 = P.Nhan(["ĐẠI SIÊU THỊ", "đầu tiên"], "do", 80, -3)
DAU = P.ConDauVien("ĐẦU TIÊN"); GAP = P.GapThu(); O = P.Nhan(["~3,1 HA"], "do", 96, -5)
LICH = P.LichBoc(); DH = P.DongHoLat(28, 12, 2015); TRUC = P.TrucThoiGian([2011, 2013, 2015], y=1320)
BL = P.Nhan(["BÌNH LUẬN", "NHA!"], "vang", 100, -3, phu="hãy kể trong"); NG = P.Nguon("Nội dung minh hoạ · Bản đồ © OpenStreetMap contributors")
GHIM = P.ghim_do(); BONG = P.bong_noi(); NQ = P.nguoi_que(330)


def ve(t):
    fr = P.nen()
    if t < 3.0:
        fr = CH[0].ve(fr, t); fr = BD.ve(fr, t); fr = L.dan(fr, GHIM, 760, 960, a=P._u(t, 0.5, 0.2), neo="bc")
        fr = N1.ve(fr, t - 0.4, 560, 560); fr = N2.ve(fr, t - 1.3, 420, 1300); fr = DAU.ve(fr, t - 2.0, 760, 1400)
    elif t < 6.0:
        u = t - 3.0; fr = CH[1].ve(fr, 1)
        fr = P.vung_sang(fr, u, 540, 520, 1500); fr = L.dan(fr, NQ, 330, 1500, neo="bc")
        fr = GAP.ve(fr, u, 640, 1050, vat=O.im, t_len=2.3)
        fr = L.dan(fr, P.nhan_minh_hoa(), 930, 1540, neo="cc")
    elif t < 9.5:
        u = t - 6.0; fr = CH[2].ve(fr, 1)
        fr = LICH.ve(fr, u, 540, 640, 2015, nam_truoc=2026, t_lat=0.6)
        fr = DH.ve(fr, u - 1.0, 540, 1000); fr = TRUC.ve(fr, u - 0.3, 2011, 2015, t_bay=0.6, d_bay=2.0, noi_bat=2015)
    else:
        u = t - 9.5; fr = CH[3].ve(fr, 1); fr = BD.ve(fr, 1, a=0.6)
        fr = BL.ve(fr, u, 540, 1000); fr = L.dan(fr, BONG, 760, 1300, a=P._u(u, 0.6, 0.2), neo="cc")
    fr = NG.ve(fr, 1)
    return np.clip(fr, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    ra = sys.argv[1] if len(sys.argv) > 1 else "demo_cat_dan.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", ra], stdin=subprocess.PIPE)
    for i in range(int(DAI * FPS)): p.stdin.write(ve(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("Xong:", ra)
