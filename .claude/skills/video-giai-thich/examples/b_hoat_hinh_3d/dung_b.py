"""DEMO KIỂU B — ghép khung 3D (Blender, canh_3d.py) + chữ to theo từng cụm từ + chip nhãn + tiêu đề màu + giọng + nhạc.
Bước: python dung_b.py --giong (nếu cần) → blender -b -P canh_3d.py → python dung_b.py [--thu]
"""
import json, sys
from pathlib import Path
SKILL = str(Path(__file__).resolve().parents[2] / "scripts")   # examples/<du_an>/ -> video-giai-thich/scripts
sys.path.insert(0, SKILL)
import numpy as np, cv2

D = Path(__file__).parent
LIME, VANG, CAM_, DO, XANH = (190, 235, 60), (255, 205, 40), (255, 140, 40), (255, 80, 70), (90, 170, 255)
_S = None


def S():
    global _S
    if _S is None:
        cv2.setNumThreads(1)
        import lop_chu as L
        moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
        shots = json.loads((D / "frames" / "shots.json").read_text(encoding="utf-8"))
        C = {c["id"]: c for c in moc["cau"]}
        B = lambda cid: max(0.0, C[cid]["s"] - 0.15)

        def tu(cid, chu):
            for s, e, w in C[cid]["tu"]:
                if chu in w.lower(): return s
            return C[cid]["s"]
        _S = dict(L=L, moc=moc, shots={i: (a, b) for i, a, b in shots}, B=B, tu=tu, cache={},
                  chu=L.ChuTo(moc, y=1590, co=100, cum=2), ten=L.TenKenh("BigBoss AI"))
    return _S


def o(k, fn):
    c = S()["cache"]
    if k not in c: c[k] = fn()
    return c[k]


def khung(id_, t_local):
    p = D / "frames" / id_
    n = len(list(p.glob("*.png"))) if ("n_" + id_) not in S()["cache"] else S()["cache"]["n_" + id_]
    S()["cache"]["n_" + id_] = n
    i = min(n, max(1, int(round(t_local * 30)) + 1))
    im = cv2.imread(str(p / f"{i:04d}.png"), cv2.IMREAD_COLOR)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)


def ba_khung(t):
    """Câu b8: ghép 3 hướng thành 3 cột (như mẫu '3 cách tiếp cận')."""
    s = S(); B, L = s["B"], s["L"]; t8 = t - B("b8")
    fr = np.zeros((1920, 1080, 3), np.float32); fr[:] = (6, 22, 10)
    for k, (id_, nhan, b_next) in enumerate((("s5", "1 · ĐI LÀM", "b6"), ("s6", "2 · GIA ĐÌNH", "b7"), ("s7", "3 · DU LỊCH", "b8"))):
        a0 = s["shots"][id_][0]
        src = khung(id_, (B(b_next) - a0) + t8)
        cw, ch = 330, 1000; x = 30 + k * (cw + 15); y = 430
        sc_ = ch / 1920; w2 = int(1080 * sc_); crop = cv2.resize(src, (w2, ch), interpolation=cv2.INTER_AREA)
        cx = (w2 - cw) // 2; tile = crop[:, cx:cx + cw]
        u = L.ease((t8 - 0.12 * k) / 0.35)
        if u <= 0: continue
        yy = int(y + (1 - u) * 120)
        reg = fr[yy:yy + ch, x:x + cw]; reg[:] = reg * (1 - u) + tile[:reg.shape[0]] * u
        cv2.rectangle(fr, (x, yy), (x + cw - 1, yy + ch - 1), tuple(c * u for c in (170, 230, 120)), 3, cv2.LINE_AA)
        im = o(("nh", k), lambda nhan=nhan: L.np_rgba(L.bong(L.chu_anh(nhan, L.F_DEN, 36, (235, 245, 225)), 8, 0.8)))
        fr = L.dan(fr, im, x + cw / 2, yy + ch + 24, a=u, neo="tc")
    return fr


def phu(t):
    """Chip + tiêu đề theo cảnh (khớp từng câu)."""
    s = S(); L, B, tu = s["L"], s["B"], s["tu"]
    r = []
    if t < B("b2"):
        r += [(o("c1", lambda: L.ChipNhan("KHÁCH HÀNG", y=200)), t - 0.1), (o("t1", lambda: L.TieuDeMau("3 VIDEO QUẢNG CÁO", LIME, y=270)), t - tu("b1", "ba"))]
    elif t < B("b3"):
        for k, (w, txt, mau) in enumerate((("xanh", "MÀU XANH", XANH), ("đỏ", "MÀU ĐỎ", DO), ("chữ", "ĐỔI CHỮ", LIME))):
            a = tu("b2", w); b = tu("b2", ("đỏ", "chữ", "@@")[k]) if k < 2 else 99
            if a - 0.05 <= t < b - 0.05:
                r += [(o(("c2", k), lambda k=k: L.ChipNhan(f"BẢN {k + 1}", y=200)), t - a), (o(("t2", k), lambda txt=txt, mau=mau: L.TieuDeMau(txt, mau, y=270)), t - a)]
    elif t < B("b4"):
        a = tu("b3", "ý")
        if t < a: r += [(o("t3a", lambda: L.TieuDeMau("BA VIDEO?", VANG, y=240)), t - B("b3"))]
        else: r += [(o("c3", lambda: L.ChipNhan("THỰC RA LÀ", y=200)), t - a), (o("t3b", lambda: L.TieuDeMau("1 Ý TƯỞNG · 3 BỘ ÁO", LIME, y=270)), t - a)]
    elif t < B("b5"):
        r += [(o("c4", lambda: L.ChipNhan("CÙNG 1 CHIẾC XE", y=200)), t - B("b4")), (o("t4", lambda: L.TieuDeMau("3 CÂU CHUYỆN", LIME, y=270)), t - tu("b4", "câu"))]
    elif t < B("b6"):
        r += [(o("c5", lambda: L.ChipNhan("HƯỚNG 1", y=200)), t - B("b5")), (o("t5", lambda: L.TieuDeMau("ĐI LÀM", VANG, y=270, co=84)), t - tu("b5", "đi"))]
    elif t < B("b7"):
        r += [(o("c6", lambda: L.ChipNhan("HƯỚNG 2", y=200)), t - B("b6")), (o("t6", lambda: L.TieuDeMau("GIA ĐÌNH", LIME, y=270, co=84)), t - tu("b6", "gia")),
              (o("c6b", lambda: L.ChipNhan("+6 MÓN ĐỒ", y=1180)), t - tu("b6", "chở"))]
    elif t < B("b8"):
        r += [(o("c7", lambda: L.ChipNhan("HƯỚNG 3", y=200)), t - B("b7")), (o("t7", lambda: L.TieuDeMau("DU LỊCH", CAM_, y=270, co=84)), t - tu("b7", "du"))]
    elif t < B("b9"):
        r += [(o("c8", lambda: L.ChipNhan("3 CÁCH TIẾP CẬN", y=200)), t - B("b8")), (o("t8", lambda: L.TieuDeMau("≠ 3 BẢNG MÀU", DO, y=270)), t - tu("b8", "chứ"))]
    else:
        a = tu("b9", "hãy")
        if t < a: r += [(o("c9", lambda: L.ChipNhan("ĐỪNG CHỈ HỎI", y=200)), t - B("b9")), (o("t9a", lambda: L.TieuDeMau("THÊM BẢN NÀO?", (200, 200, 200), y=270)), t - tu("b9", "làm"))]
        else: r += [(o("c9b", lambda: L.ChipNhan("HÃY HỎI", y=200)), t - a), (o("t9b", lambda: L.TieuDeMau("KỂ CÂU CHUYỆN GÌ?", LIME, y=270)), t - tu("b9", "mình"))]
    return r


def ve_khung(t):
    s = S(); B = s["B"]
    if B("b8") <= t < B("b9"):
        fr = ba_khung(t)
    else:
        moc_ = [("s1", 0), ("s2", B("b2")), ("s3", B("b3")), ("s4", B("b4")), ("s5", B("b5")), ("s6", B("b6")), ("s7", B("b7")), ("s9", B("b9"))]
        id_ = [i for i, a in moc_ if t >= a][-1]
        a0 = s["shots"][id_][0]; fr = khung(id_, t - a0)
        tc = t - a0                                                    # nảy nhẹ khi cắt cảnh
        if tc < 0.2:
            k = 1.04 - 0.04 * s["L"].ease(tc / 0.2); fr = cv2.resize(fr, None, fx=k, fy=k)[int(960 * k - 960):int(960 * k - 960) + 1920, int(540 * k - 540):int(540 * k - 540) + 1080]
    g = np.linspace(0, 1, 1920, dtype=np.float32)[:, None, None]       # tối nhẹ đáy để chữ to nổi
    fr = fr * (1 - 0.45 * np.clip((g - 0.7) / 0.3, 0, 1))
    for el, tl in phu(t): fr = el.ve(fr, tl)
    fr = s["chu"].ve(fr, t); fr = s["ten"].ve(fr)
    dai = s["moc"]["dai"]
    if t > dai - 0.4: fr = fr * max(0, (dai - t) / 0.4)
    return fr


if __name__ == "__main__":
    import dung
    moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
    if "--thu" in sys.argv:
        for k, c in enumerate(moc["cau"]):
            tt = (c["s"] + c["e"]) / 2
            cv2.imwrite(str(D / f"thu_{k:02d}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            print(k, f"{tt:.1f}s")
        sys.exit()
    dung.xuat(__file__, "ve_khung", dai=moc["dai"], ra=D.parent.parent / "ban_giao" / "Demo_B_hoat_hinh_3D_mot_chiec_xe.mp4",
              giong=D / "am" / "giong.wav", nhac=r"D:\Clip Ai\assets\music\_downloaded\mixkit_autofahren_136.mp3", so_tien_trinh=10, nhac_db=-19)
