"""Animation chữ nâng cao → MOV trong suốt. python chu_dong.py chu.json --ra chu.mov [--xem 0.2,0.5,1.5]
chu.json: {"khung":"1920x1080","fps":30,"dai":4,"chu":[{"kieu":"truot","dong":["SÁNG HƠN","*RÕ HƠN*"],"co":150,"x":960,"y":540,"neo":"m","t0":0.2,"t1":3.8}]}
*…* = từ khoá màu nhấn. Nhiều dòng tự xếp theo hộp chữ THẬT có dấu, khe 0,26 cao chữ. Tự co cho vừa khung (lề 6 %).
Kiểu: truot (trồi sau mặt nạ) · nay (nảy từng chữ) · go (gõ phím) · giai_ma (loạn số rồi hiện) · may_xeng (cuộn liền mạch như máy xèng)
  no_net (nhoè → nét, giãn chữ) · lat (lật 3D từng chữ) · viet_net (vẽ viền rồi đổ màu) · song (gợn sóng) · quet_sang (vệt sáng chạy qua) · bien_hinh ("tu" → "dong")
  chieu_sang (chữ xám nằm sẵn, luồng sáng rọi từ trái sang phải làm chữ bừng trắng có quầng — kiểu teaser nền đen; "tat":true = sáng xong tối lại)"""
import math, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_xuong"))
from lop2d import *
KIEU = ("truot", "nay", "go", "giai_ma", "may_xeng", "no_net", "lat", "viet_net", "song", "quet_sang", "bien_hinh", "chieu_sang")
@lru_cache(64)
def xep(dong, co, ten, rong, khe=.26):
    """→ danh sách ký tự (dòng, thứ tự, ký tự, x, chân chữ, nhấn?), rộng, cao, cỡ. x tính từ mép trái khối."""
    sach = [nfc(d) for d in dong]; tran = [d.replace("*", "") for d in sach]
    co = min(co_vua(d, co, rong, ten) for d in tran); f = phong(co, ten); kq = []; y = 0; day = None; W = max(rong_chu(d, co, ten) for d in tran)
    for i, (d, tr) in enumerate(zip(sach, tran)):
        b = f.getbbox(tr or "H", anchor="ls"); y = -b[1] if day is None else day + khe * cao_hoa(co, ten) - b[1]; day = y + b[3]; nh = False; j = 0
        for c in d:
            if c == "*": nh = not nh; continue
            if c != " ": kq.append((i, j, c, rong_chu(tr[:j+1], co, ten) - rong_chu(c, co, ten), y, nh, rong_chu(tr, co, ten)))
            j += 1
    return kq, W, day, co
def bien_doi(k, m, c, cx, cy, sx=1., sy=1., goc=0., a=1., nh=0.):
    """Vẽ mask m tâm (cx, cy) có co giãn/xoay/nhoè."""
    if a <= .003 or abs(sx) < .01 or abs(sy) < .01: return
    h, w = m.shape; L = int(max(w * abs(sx), h * abs(sy)) * 1.5 + 6 * nh + 8); co, si = math.cos(goc), math.sin(goc); fx, fy = cx - math.floor(cx), cy - math.floor(cy)
    M = np.float32([[sx * co, -sy * si, 0], [sx * si, sy * co, 0]]); M[:, 2] = np.float32([L / 2 + fx, L / 2 + fy]) - M[:, :2] @ np.float32([w / 2, h / 2])
    o = cv2.warpAffine(m, M, (L, L), flags=cv2.INTER_AREA if min(abs(sx), abs(sy)) < .6 else cv2.INTER_LINEAR)
    if nh > .3: o = cv2.GaussianBlur(o, (0, 0), nh)
    chong(k, to(o, c), math.floor(cx) - L / 2, math.floor(cy) - L / 2, a)
def ve_khoi(W, H, e, t):
    k = khung(W, H); ki = e.get("kieu", "truot"); t0, t1 = e.get("t0", 0), e.get("t1", 1e9)
    if ki not in KIEU: raise SystemExit(f"Không có kiểu '{ki}'. Có: {', '.join(KIEU)}")
    if t < t0 or t > t1: return k
    ten = e.get("font", "BeVietnamPro-Black.ttf"); ds, bw, bh, co = xep(tuple(e["dong"]), e.get("co", 140), ten, e.get("rong", W * .88), e.get("khe", .26))
    neo = e.get("neo", "m"); X0, Y0 = e.get("x", W / 2) - {"l": 0, "m": bw / 2, "r": bw}[neo], e.get("y", H / 2) - bh / 2; c1, c2 = e.get("mau", "#C4C9D1" if ki == "quet_sang" else TRANG), e.get("mau_nhan", DO)   # quét sáng cần chữ hơi xám mới thấy vệt
    n = len(ds); le = e.get("so_le", .035); u = t - t0; ch = cao_hoa(co, ten); ra = vao3((t - (t1 - .4)) / .4); troi = e.get("troi", 8) * em(u / max(.1, min(t1, t0 + 6) - t0))
    lech = lambda d: {"l": 0, "m": (bw - d[6]) / 2, "r": bw - d[6]}[neo]
    if ki == "bien_hinh":                                    # biến hình mượt giữa 2 khối chữ (nhoè + ngưỡng)
        ms = []
        for dong in (e["tu"], e["dong"]):
            q, w2, h2, c = xep(tuple(dong), co, ten, e.get("rong", W * .88)); g = khung(W, H)
            for d in q: chu(g, d[2], X0 + bw / 2 - w2 / 2 + (w2 - d[6]) / 2 + d[3], Y0 + bh / 2 - h2 / 2 + d[4], c, c2 if d[5] else c1, ten)
            ms.append(g)
        v = em((u - e.get("giu", .9)) / e.get("doi", .7))
        if v <= 0: o = ms[0] * ra3(u / .35)
        elif v >= 1: o = ms[1]
        else:
            z = co * .11 * math.sin(math.pi * v)**.7 + .3; m = cv2.GaussianBlur(ms[0][..., 3], (0, 0), z) * (1 - v) + cv2.GaussianBlur(ms[1][..., 3], (0, 0), z) * v
            m = np.clip((m - (.5 - .14 * math.sin(math.pi * v))) * (1.5 + z * .9) + .5, 0, 1); r = 14          # chảy dính như giọt mực rồi nặn thành chữ mới
            mc = [cv2.GaussianBlur(g[..., :3], (0, 0), r) / np.maximum(cv2.GaussianBlur(g[..., 3], (0, 0), r)[..., None], 1e-3) for g in ms]; C = np.clip(mc[0] * (1 - v) + mc[1] * v, 0, 1); o = np.dstack([C * m[..., None], m])
        return o * (1 - ra)
    if ki == "chieu_sang":
        g = khung(W, H)
        for d in ds: chu(g, d[2], X0 + lech(d) + d[3], Y0 + d[4], co, c2 if d[5] else c1, ten)
        D = e.get("quet", 1.3); mem = max(co * 1.3, bw * .16); dau = X0 - mem + (bw + 2 * mem) * em(u / D); xx = np.arange(W, dtype=np.float32); sg = 1 / (1 + np.exp(np.clip((xx - dau) / (mem * .22), -40, 40)))
        if e.get("tat"): duoi = X0 - mem + (bw + 2 * mem) * em((u - D * .75) / D); sg = sg / (1 + np.exp(np.clip((duoi - xx) / (mem * .22), -40, 40)))
        nong = np.exp(-((xx - dau + mem * .5) / mem)**2) * (1 if u < D else max(0, 1 - (u - D) / .4)); o = g * (.30 + .70 * sg)[None, :, None]      # quầng chỉ bám đầu luồng sáng
        z = nhoe(g[..., :3] * nong[None, :, None], (co * .05, co * .16, co * .4), (.5, .45, .3)) - g[..., :3] * nong[None, :, None]; o = cong(o, np.clip(z, 0, 1), .9)
        s = 1.05 - .05 * ra3(u / max(1.5, D * 1.6)); o = cv2.warpAffine(o, np.float32([[s, 0, (1 - s) * (X0 + bw / 2)], [0, s, (1 - s) * (Y0 + bh / 2)]]), (W, H)); return o * (kep(u / .35) * (1 - ra))
    for s, d in enumerate(ds):
        i, j, c, x, y, nh, _ = d; m, ox, oy = mask_chu(c, co, ten); col = c2 if nh else c1; h, w = m.shape; px, py = X0 + lech(d) + x - ox, Y0 + y - oy; cx, cy = px + w / 2, py + h / 2 - troi * .5; a = 1.; tt = u - s * le - i * .08
        if ki in ("truot", "quet_sang"):                     # trồi lên sau đường chân dòng: cắt đúng mép dòng, dấu nặng vẫn đủ
            v = ra5(tt / .6); dy = (1 - v) * ch * 1.5
            if v <= 0: continue
            g = to(m, col); cat = int(h - dy)
            if cat > 0: chong(k, g[:cat], px, py + dy - troi * .5)
        elif ki == "nay": v = lo_xo(tt / .7) if tt > 0 else 0; bien_doi(k, m, col, cx, cy + (1 - min(1, v)) * ch * .5, v, v, (1 - v) * .25, kep(tt / .12))
        elif ki == "no_net": v = ra3((u - i * .12) / .9); bien_doi(k, m, col, X0 + bw / 2 + (cx - X0 - bw / 2) * (1 + .18 * (1 - v)), cy, 1, 1, 0, v, (1 - v) * 22)
        elif ki == "song": v = ra5(tt / .5); bien_doi(k, m, col, cx, cy + (1 - v) * ch * .7 + math.sin(u * 4.2 - s * .55) * ch * .055 * math.exp(-max(0, u - 1) * .9), 1, 1, 0, v)
        elif ki == "lat":                                    # lật quanh trục ngang, có phối cảnh
            v = ra3(tt / .6)
            if v <= 0: continue
            g = (1 - v) * math.pi / 2; q = math.cos(g); p = .32 * math.sin(g); yy = h / 2 * q; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); L = 40
            dst = np.float32([[-w * p / 2, h / 2 - yy], [w + w * p / 2, h / 2 - yy], [w - w * p / 2, h / 2 + yy], [w * p / 2, h / 2 + yy]]) + L
            o = cv2.warpPerspective(m, cv2.getPerspectiveTransform(src, dst), (w + 2 * L, h + 2 * L), flags=cv2.INTER_AREA); chong(k, to(o, mau(col) * (.45 + .55 * v)), px - L, py - L - troi * .5, kep(tt / .1))
        elif ki == "go":
            if u >= s * e.get("nhip", .06): chong(k, to(m, col), px, py)
        elif ki == "giai_ma":
            if tt < 0: continue
            if tt < .42:
                r = random.Random(int(u * 18) * 991 + s); g, gx, gy = mask_chu(r.choice("0123456789#%&XZKHVN"), co, ten); bien_doi(k, g, c1, cx, Y0 + y - ch / 2, min(1, w / g.shape[1]), 1, 0, .55)
            else: v = kep((tt - .42) / .2); chong(k, to(m, mau(col) * v + mau(c2) * (1 - v)), px, py)
        elif ki == "may_xeng":                               # cuộn LIỀN MẠCH có nhoè rồi dừng êm; so le từng cột
            D = e.get("cuon", 1.1); v = ra5((u - j * .07) / D); con = (1 - v) * e.get("so_o", 9); ds2 = "0123456789" if c.isdigit() else "AEHKLMNORSTUV"
            buoc = 1.45 * ch; toc = 5 * (1 - v)**.8 * e.get("so_o", 9) / D * buoc / 30; dai = np.zeros((int(ch * 1.95), w + 8), np.float32); goc_y = dai.shape[0] - .42 * ch
            for q in range(int(con), int(con) + 3):
                kt = c if q == 0 else ds2[(s * 7 + q * 3) % len(ds2)]
                g, gx, gy = mask_chu(kt, co, ten); yy = goc_y - gy - (q - con) * buoc; xx = 4 + (ox if q == 0 else w / 2 - g.shape[1] / 2 + gx) - gx
                M = np.float32([[1, 0, xx], [0, 1, yy]]); dai = np.maximum(dai, cv2.warpAffine(g, M, dai.shape[::-1]) * (1 if q == 0 else kep(con * 5)))   # ô kế tắt hẳn khi dừng
            L = int(toc)
            if L > 2: dai = cv2.blur(dai, (1, L))
            if con > .01: vien = np.clip(np.minimum(np.arange(len(dai)), np.arange(len(dai))[::-1]) / (.22 * ch), 0, 1)[:, None]; dai = dai * (vien + (1 - vien) * kep(v * 12 - 11))
            chong(k, to(dai.astype(np.float32), col), px - 4, Y0 + y - goc_y, kep(u / .15))
        elif ki == "viet_net":
            b = cv2.copyMakeBorder((m * 255).astype(np.uint8), 4, 4, 4, 4, cv2.BORDER_CONSTANT); cs, _ = cv2.findContours(cv2.resize(b, None, fx=4, fy=4), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); g = np.zeros((b.shape[0] * 4, b.shape[1] * 4), np.uint8); v = em(tt / .9)
            for q in cs:
                p = q[:max(2, int(len(q) * v))]; cv2.polylines(g, [p], v >= 1, 255, 9, cv2.LINE_AA)
            g = cv2.resize(g, b.shape[::-1], interpolation=cv2.INTER_AREA).astype(np.float32) / 255; f = em((tt - .75) / .45)
            if v > 0: chong(k, to(np.maximum(g * (1 - f), b / 255. * f).astype(np.float32), col), px - 4, py - 4 - troi * .5)
    if ki == "go" and (u < n * e.get("nhip", .06) + .25 or int(u * 2) % 2 == 0):
        s = min(n - 1, max(0, int(u / e.get("nhip", .06)))); d = ds[s]; xx = X0 + lech(d) + d[3] + rong_chu(d[2], co, ten) + co * .06; k[int(Y0 + d[4] - ch):int(Y0 + d[4]), int(xx):int(xx + max(4, co * .05))] = (*mau(c2), 1)
    if ki == "quet_sang":
        v = (u - e.get("quet", 1.0)) / .9
        if 0 < v < 1: yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-((xx + yy * .35 - (X0 - .15 * bw + 1.45 * bw * em(v)) - .35 * Y0) / (co * .33))**2) * k[..., 3]; k[..., :3] += (k[..., 3:] - k[..., :3]) * g[..., None] * .95 
    if ra > 0: k = np.roll(k, -int(ra * 14), 0) * (1 - ra)
    return k
def ve(spec, t):
    k = khung(spec["W"], spec["H"])
    for e in spec["chu"]:
        g = ve_khoi(spec["W"], spec["H"], e, t)
        if e.get("bong", True) and g[..., 3].any(): g = bong(g)
        chong(k, g, 0, 0)
    return k
def soat(spec):
    for e in spec["chu"]:
        g = e.get("t1", spec["dai"]) - e.get("t0", 0)
        if g < 2.2: print(f"LƯU Ý: '{' '.join(e['dong'])}' chỉ hiện {g:.1f} s — cần ≥ 2,2 s để chữ đứng yên ≥ 1,2 s")
if __name__ == "__main__":
    s = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
    if s and s.exists(): q = json.loads(s.read_text(encoding="utf-8-sig")); q.setdefault("dai", 4); soat(q)
    chinh(__file__, __doc__, ve)
