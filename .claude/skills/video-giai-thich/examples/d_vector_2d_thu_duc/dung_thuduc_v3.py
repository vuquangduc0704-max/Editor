"""Một buổi chiều ở Thủ Đức — v3: bản đồ kết hợp 2D + 3D (anh góp ý 10/12/2026), ảnh minh hoạ chỉ dùng ảnh thực tế gần đây.

3D: nhà cửa dựng khối từ dấu nhà OSM (building:levels nếu có, không có thì 2–5 tầng), mọc lên khi bay vào cảnh vệ tinh và hạ xuống khi về bản đồ 2D;
    cầu cạn metro nổi trên trụ, đoàn tàu chạy trên cao; ga Thủ Đức (xanh) và chợ Thủ Đức (cam) dựng khối riêng.
2D: bản đồ đường phố kiểu ứng dụng bản đồ, ghim, đường đi xanh, nhãn; hình vẽ 2D (xiên cá viên, ly nước, mặt tiền chợ có vòm nhọn, sạp: cân, giỏ, bàn tay)
    dán nổi trên bản đồ như sticker / thẻ.
Ảnh thật giữ lại (đều chụp gần đây): biển ga Thủ Đức (01/2025, CC0), từ cầu nhìn xuống cầu cạn (01/2025, CC0), cổng trường trên Võ Văn Ngân (2026, CC BY-SA 4.0).
Bỏ: ảnh mặt tiền chợ năm 2014, xe cá viên chụp ở Huế, sạp rau chụp ở Hội An (không đúng thời điểm/địa điểm) → thay bằng mô hình 3D + hình vẽ 2D.
"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts")); sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, cv2
import dung_thuduc as V
import dung_thuduc_v2 as M

D = Path(__file__).parent
W, H = 1080, 1920
ts, te, t_tu, cl, ez, eo = V.ts, V.te, V.t_tu, M.cl, M.ez, M.eo
GA, CHO = M.GA, M.CHO
_S3 = None


def S3():
    global _S3
    if _S3 is None:
        s = M.S(); BD = s["BD"]
        du = BD.tai_osm((106.744, 10.828, 106.782, 10.870), M.DATA, chia=4)
        N = du["nodes"]; X, Y, off, hm, kind, cen = [], [], [0], [], [], []
        ga_id, cho_id = "1047603045", "499426667"
        for w in du["ways"]:
            t = w["tags"]
            if "building" not in t or w["nd"][0] != w["nd"][-1]: continue
            c = [(N[i][0], N[i][1]) for i in w["nd"] if i in N]
            if len(c) < 4: continue
            lo = np.mean([p[0] for p in c[:-1]]); la = np.mean([p[1] for p in c[:-1]])
            if not (106.748 < lo < 106.778 and 10.839 < la < 10.859): continue
            for p in c[:-1]:
                x, y = BD.wpx(p[0], p[1], 20); X.append(x); Y.append(y)
            off.append(len(X))
            try: lv = float(t.get("building:levels", "nan"))
            except ValueError: lv = float("nan")
            r = (int(w["id"]) * 2654435761 % 1000) / 1000
            h = lv * 3.3 if lv == lv else 6.5 + 10 * r ** 1.6
            k = 1 if w["id"] == ga_id else 2 if w["id"] == cho_id else 0
            if k == 1: h = 17.0
            if k == 2: h = 13.0
            hm.append(h); kind.append(k); cen.append((lo, la))
        _S3 = dict(X=np.array(X), Y=np.array(Y), off=np.array(off), h=np.array(hm), kind=np.array(kind), cen=np.array(cen), cache={})
        cen = _S3["cen"]; k = math.cos(math.radians(10.85))
        _S3["dGA"] = np.hypot((cen[:, 0] - GA[0]) * k, cen[:, 1] - GA[1]) * 111320
        _S3["dCHO"] = np.hypot((cen[:, 0] - CHO[0]) * k, cen[:, 1] - CHO[1]) * 111320
        print("  nha 3D:", len(hm), flush=True)
    return _S3


# ---------------------------------------------------------------- chiếu nhanh (vector hoá)
def flat_vec(kh, X, Y):
    dx = (X - kh._x0) * kh._r * kh.k; dy = (Y - kh._y0) * kh._r * kh.k
    from bando import FW, FH
    return np.stack([FW / 2 + dx * kh._c - dy * kh._s, FH / 2 + dx * kh._s + dy * kh._c], 1)


def man_vec(kh, P):
    return cv2.perspectiveTransform(P.reshape(-1, 1, 2).astype(np.float64), kh.M).reshape(-1, 2)


def he_cao(kh):
    """Hệ số đổi mét chiều cao → px màn hình (theo độ nghiêng)."""
    return 0.18 + 1.05 * kh.cam.nghieng


def ve_nha_3d(fr, kh, nang, t, chi_dac_biet=False):
    """Dựng khối nhà. nang(i) → hệ số chiều cao 0..1 (mọc lên). Vẽ xa trước, gần sau."""
    s = S3(); X, Y, off = s["X"], s["Y"], s["off"]
    from bando import FW, FH
    F = flat_vec(kh, X, Y)
    ci = off[:-1]
    fx = np.add.reduceat(F[:, 0], ci) / np.diff(off); fy = np.add.reduceat(F[:, 1], ci) / np.diff(off)
    trong = (fx > -60) & (fx < FW + 60) & (fy > -60) & (fy < FH + 60)
    if chi_dac_biet: trong &= s["kind"] > 0
    ids = np.nonzero(trong)[0]
    if len(ids) == 0: return fr
    S = man_vec(kh, F)
    C = man_vec(kh, np.stack([fx[ids], fy[ids]], 1)); C2 = man_vec(kh, np.stack([fx[ids] + 1 / kh.cam.mpp, fy[ids]], 1))
    ppm = np.hypot(*(C2 - C).T) * he_cao(kh)
    hs = s["h"][ids] * np.array([nang(i) for i in ids]) * ppm
    chan = man_vec(kh, np.array([[FW / 2, 0.0]]))[0, 1] + 60      # bỏ nhà sát đường chân trời (lơ lửng)
    ok = (C[:, 1] > max(-200, chan)) & (C[:, 1] < H + 400) & (C[:, 0] > -200) & (C[:, 0] < W + 200) & (hs > 0.3)
    ids, C, hs = ids[ok], C[ok], hs[ok]
    thu_tu = np.argsort(C[:, 1])
    troi = np.array(M.TROI, np.float32)
    for j in thu_tu:
        i = ids[j]; b = S[off[i]:off[i + 1]]; h = hs[j]
        top = b - [0, h]; n = len(b)
        k = s["kind"][i]
        mai = (236, 234, 228) if k == 0 else (110, 170, 250) if k == 1 else (244, 140, 70)
        # mờ dần theo xa (gần chân trời)
        mu = cl((C[j, 1] - 120) / 700) if kh.cam.nghieng > 0.05 else 1.0
        mai = tuple(float(m) * (0.55 + 0.45 * mu) + float(tr) * (0.45 - 0.45 * mu) for m, tr in zip(mai, troi))
        for e in range(n):
            p0, p1 = b[e], b[(e + 1) % n]
            if p1[0] - p0[0] <= 0 and not (abs(p1[0] - p0[0]) < 1e-3): pass
            q = np.array([p0, p1, top[(e + 1) % n], top[e]])
            ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            sang = 0.62 + 0.22 * math.cos(ang - 0.6)
            cv2.fillPoly(fr, [np.round(q * 4).astype(np.int32)], tuple(c * sang for c in mai), cv2.LINE_AA, shift=2)
        cv2.fillPoly(fr, [np.round(top * 4).astype(np.int32)], mai, cv2.LINE_AA, shift=2)
        if h > 4:
            cv2.polylines(fr, [np.round(top * 4).astype(np.int32)], True, tuple(c * 0.78 for c in mai), 1, cv2.LINE_AA, shift=2)
    return fr


def ve_cau_can(fr, kh, s_tau, a=1.0, cao=12.0):
    """Cầu cạn metro nổi 3D quanh ga + trụ + đoàn tàu trên cao."""
    s = M.S(); mL = s.setdefault("metroL", M._dai(s["metro"]))
    if "s_ga" not in s:
        c = np.asarray(s["metro"]); s["s_ga"] = float(mL[np.argmin((c[:, 0] - GA[0]) ** 2 + (c[:, 1] - GA[1]) ** 2)])
    sg = s["s_ga"]
    pts = M._doan(s["metro"], mL, sg - 700, sg + 900, 140)
    F = np.array([kh.flat(*p) for p in pts]); Sx = man_vec(kh, F); Sx2 = man_vec(kh, F + [1 / kh.cam.mpp, 0])
    ppm = np.hypot(*(Sx2 - Sx).T) * he_cao(kh); hpx = cao * ppm * a
    top = Sx - np.stack([np.zeros_like(hpx), hpx], 1)
    for k in range(0, len(pts), 3):                                  # trụ (≈ 34 m một trụ)
        if -50 < Sx[k, 0] < W + 50 and -50 < Sx[k, 1] < H + 50:
            cv2.line(fr, tuple(np.round(Sx[k] * 4).astype(int)), tuple(np.round(top[k] * 4).astype(int)), (150, 150, 158), max(2, int(2.2 * ppm[k])), cv2.LINE_AA, shift=2)
    d = max(3, int(np.median(ppm) * 9))
    P = np.round(top * 4).astype(np.int32)
    cv2.polylines(fr, [P], False, (120, 124, 134), d + 4, cv2.LINE_AA, shift=2)
    cv2.polylines(fr, [P], False, (214, 216, 222), d, cv2.LINE_AA, shift=2)
    # đoàn tàu trên cầu
    if s_tau is not None:
        q = M._doan(s["metro"], mL, s_tau - 66, s_tau, 14)
        Fq = np.array([kh.flat(*p) for p in q]); Sq = man_vec(kh, Fq); Sq2 = man_vec(kh, Fq + [1 / kh.cam.mpp, 0])
        pq = np.hypot(*(Sq2 - Sq).T) * he_cao(kh)
        tq = Sq - np.stack([np.zeros(len(pq)), (cao + 3.2) * pq * a], 1)
        dt = max(3, int(np.median(pq) * 7))
        Pq = np.round(tq * 4).astype(np.int32)
        cv2.polylines(fr, [Pq], False, (40, 50, 70), dt + 5, cv2.LINE_AA, shift=2)
        cv2.polylines(fr, [Pq], False, (252, 252, 254), dt, cv2.LINE_AA, shift=2)
        cv2.polylines(fr, [np.round((tq + [0, dt * 0.15]) * 4).astype(np.int32)], False, (40, 110, 200), max(1, dt // 3), cv2.LINE_AA, shift=2)
    return fr


# ---------------------------------------------------------------- hình vẽ 2D (sticker / thẻ) dựng bằng bút của v1
def _giay():
    return V.S()["giay"].copy()


def sticker(kind):
    def mk():
        img = _giay(); v = V.Ve(img, V.Cam(540, 960, 1.0))
        if kind == "xien":
            V.xien(v, 500, 1110, 580, 800, 4, 40, u=4)
        elif kind == "ly":
            V.ly_nuoc(v, 540, 960, 1.7)
        cr = img[760:1160, 340:740]
        from PIL import Image, ImageDraw
        L = V.S()["L"]; im = Image.fromarray(cr).convert("RGBA")
        m = Image.new("L", (400, 400)); ImageDraw.Draw(m).ellipse((8, 8, 392, 392), fill=255); im.putalpha(m)
        ring = Image.new("RGBA", (400, 400)); ImageDraw.Draw(ring).ellipse((8, 8, 392, 392), outline=(255, 255, 255, 255), width=14)
        im.alpha_composite(ring); im = im.resize((230, 230), Image.LANCZOS)
        return L.np_rgba(L.bong(im, 12, 0.4, 8))
    return V.obj(("v3st", kind), mk)


def _the_tu_anh(img, y0, y1, ten, rong=820):
    from PIL import Image, ImageDraw
    L = V.S()["L"]; cr = Image.fromarray(img[y0:y1]).convert("RGBA")
    w = rong; h = int(cr.height * w / cr.width); cr = cr.resize((w, h), Image.LANCZOS)
    b = 18; out = Image.new("RGBA", (w + 2 * b, h + b + 70), (255, 255, 255, 255)); out.paste(cr, (b, b))
    m = Image.new("L", out.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, out.width - 1, out.height - 1), 28, fill=255)
    out.putalpha(m)
    ImageDraw.Draw(out).text((b + 6, h + b + 16), ten, font=L.font(L.F_DAM, 34), fill=V.MUC + (255,))
    return L.np_rgba(L.bong(out, 14, 0.4, 10))


def the_mat_tien(hl, ten="Mặt tiền chợ: dãy vòm cửa nhọn", rong=820):
    """Hình vẽ 2D mặt tiền chợ với dãy vòm nhọn; hl = độ sáng các đỉnh vòm."""
    k = round(hl, 2)
    def mk():
        img = _giay(); v = V.Ve(img, V.Cam(540, 960, 1.0))
        v.da_giac([(40, 1290), (40, 700), (300, 700), (540, 470), (780, 700), (1040, 700), (1040, 1290)], V.TRANG, day=6)
        v.hcn(250, 560, 830, 640, 10, V.DO, day=4)
        v.net([(20, 1290), (1060, 1290)], V.MUC, 8)
        for dx in (-400, -200, 0, 200, 400):
            sc = 1 if dx == 0 else 0.62
            vk = np.array(V.vom_nhon(540 + dx, 1250, 300 * sc, 330 * sc, 230 * sc), np.float32)
            v.da_giac(np.vstack([vk, vk[:1]]), (214, 196, 170) if dx else (236, 222, 196), vien=None, bong=False)
            v.net(vk, V.mix(V.MUC, V.CAM, k), 9 + 5 * k)
            if k > 0.05:
                tip = vk[np.argmin(vk[:, 1])]; v.tron(tip[0], tip[1], 14 + 10 * k, V.CAM, vien=None, bong=False)
        from PIL import Image, ImageDraw
        L = V.S()["L"]; a = Image.fromarray(img); d = ImageDraw.Draw(a)
        d.text((540, 600), "CHỢ THỦ ĐỨC", font=L.font(L.F_DEN, 44), fill=(255, 255, 255), anchor="mm")
        return _the_tu_anh(np.asarray(a), 420, 1330, ten, rong)
    return V.obj(("v3mt", k, ten, rong), mk)


def the_ben_trong(t, ten="Bên trong: cân, giỏ rau, bàn tay", rong=820, buoc=0.1):
    """Hình vẽ 2D sạp trong chợ (cân kim lay, giỏ rau, bàn tay nhấc giỏ) theo thời gian t."""
    tq = round(t / buoc) * buoc
    def mk(t=tq):
        img = _giay(); img[:] = (np.array((250, 228, 190), np.float32)[None, None] * 0.6 + img * 0.4).astype(np.uint8)
        vi = V.Ve(img, V.Cam(540, 960, 1.0))
        vi.hcn(-40, 1240, 1120, 1500, 20, (176, 128, 84), day=6)
        for k in range(4): vi.net([(-20, 1290 + k * 55), (1100, 1290 + k * 55)], (150, 104, 64), 4, bong=False)
        t_can = t_tu("c5", "cân") - 0.25; t_gio = t_tu("c5", "giỏ") - 0.2; t_tay = t_tu("c5", "bàn") - 0.15
        if t > t_can: V.can(vi, 300, 1260, 1.05 * V.bk((t - t_can) / 0.4), 0.35 * math.sin((t - t_can) * 3.2) * math.exp(-(t - t_can) * 0.35))
        if t > t_gio:
            nh = 260 * ez((t - t_tay - 0.5) / 1.0); V.gio(vi, 760, 1265 - nh, 1.35 * V.bk((t - t_gio) / 0.4))
            if t > t_tay: V.ban_tay(vi, 760, V.lerp(-200, 1265 - 1.35 * 198 - nh, eo((t - t_tay) / 0.5)), 1.0)
        return _the_tu_anh(img, 560, 1540, ten, rong)
    return V.obj(("v3bt", tq, ten, rong), mk)


# ---------------------------------------------------------------- đoạn chợ: ảnh thật (anh yêu cầu thêm ảnh thực tế, 10/12/2026)
NG_MT = "Ảnh 04/2014 · Bùi Thụy Đào Nguyên · Wikimedia Commons · CC BY-SA 3.0"
NG_SAP = "Ảnh 01/2014 · Richard Allaway · Flickr · CC BY 2.0"
_ANH = {}


def _anh_goc(ten, rong_max=1800):
    if ten not in _ANH:
        from PIL import Image
        a = Image.open(D / "anh" / f"{ten}.jpg").convert("RGB"); a.thumbnail((rong_max, rong_max), Image.LANCZOS)
        _ANH[ten] = np.asarray(a)
    return _ANH[ten]


def the_kb(ten, rong, cao, cx, cy, z, chu, nguon, goc=0.0):
    """Thẻ ảnh thật có zoom chậm (Ken Burns): cửa sổ cắt tâm (cx, cy) phân số, phóng z; khung trắng + chú thích + nguồn."""
    from PIL import Image, ImageDraw
    L = V.S()["L"]; a = _anh_goc(ten); h, w = a.shape[:2]
    ar = rong / cao
    cw = min(w, h * ar) / z; ch = cw / ar
    x0 = float(np.clip(cx * w - cw / 2, 0, w - cw)); y0 = float(np.clip(cy * h - ch / 2, 0, h - ch))
    M_ = np.float32([[rong / cw, 0, -x0 * rong / cw], [0, cao / ch, -y0 * cao / ch]])
    img = cv2.warpAffine(a, M_, (rong, cao), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    b = 18; out = Image.new("RGBA", (rong + 2 * b, cao + b + 100), (255, 255, 255, 255)); out.paste(Image.fromarray(img), (b, b))
    m = Image.new("L", out.size); ImageDraw.Draw(m).rounded_rectangle((0, 0, out.width - 1, out.height - 1), 26, fill=255); out.putalpha(m)
    d = ImageDraw.Draw(out)
    d.text((b + 6, cao + b + 12), chu, font=L.font(L.F_DEN, 36), fill=V.MUC + (255,))
    d.text((b + 6, cao + b + 62), nguon, font=L.font(L.F_DAM, 22), fill=(120, 118, 110, 255))
    if goc: out = out.rotate(goc, Image.BICUBIC, expand=True)
    return L.np_rgba(L.bong(out, 14, 0.4, 10)), (x0, y0, cw, ch, w, h, b)


def _diem_tren_the(info, px, py, rong, cao, X, Y, the_w, the_h):
    """Đổi điểm ảnh gốc (phân số) → toạ độ màn hình của thẻ đặt tâm (X, Y)."""
    x0, y0, cw, ch, w, h, b = info
    u = (px * w - x0) / cw * rong + b; v = (py * h - y0) / ch * cao + b
    return X - the_w / 2 + u, Y - the_h / 2 + v


def doan_cho(fr, t):
    """Bố cục đoạn chợ (c1–c6), ảnh thật làm chính, hình vẽ 2D làm điểm nhấn:
    c1 thẻ địa điểm có ảnh mặt tiền → c2–c4 ảnh mặt tiền lớn: toàn cảnh → zoom vào vòm cửa (đánh dấu đỉnh nhọn) → lùi ra "từ xa"
    → c5 ảnh sạp chợ, nhãn cân / giỏ rau / bàn tay bật theo lời → c6 ghép đôi "Từ xa | Lại gần"."""
    L = V.S()["L"]; pop = V.pop
    # c1: thẻ địa điểm
    tc1 = t_tu("c1", "chợ") - 0.1
    fr = pop(fr, M.obj("tdd_cho", lambda: M.the_dia_diem("Chợ Thủ Đức", ["Đường Kha Vạn Cân · Thủ Đức", "Ảnh 04/2014 · Bùi Thụy Đào Nguyên · CC BY-SA 3.0"], "cho_mat_tien")), W / 2, 1400, t - tc1, ts("c2") - tc1 - 0.15)
    # c2–c4: ảnh mặt tiền lớn, zoom chậm
    t2, t3, t4, t4e = ts("c2") - 0.05, ts("c3"), ts("c4"), te("c4") + 0.15
    if t2 - 0.01 < t < t4e + 0.31:
        tz_in, tz_out = t_tu("c3", "vòm") - 0.3, t4 - 0.1
        u_in = ez((t - tz_in) / 1.2); u_out = ez((t - tz_out) / 1.2); u_up = ez((t - (t_tu("c3", "nhọn") - 0.35)) / 0.9)
        k = u_in * (1 - u_out)
        z = 1.0 + 0.06 * cl((t - t2) / 3) + (0.8 - 0.2 * u_up) * k            # vòm cửa (z 1,8) → lia lên đỉnh mái nhọn (z 1,6)
        cx = 0.5 + (0.507 - 0.5) * k; cy = 0.5 + (0.62 + (0.33 - 0.62) * u_up - 0.5) * k
        rong, cao = 940, 640
        chu = "Từ xa: nhận ra chợ nhờ dáng cửa" if t > t4 - 0.1 else "Đỉnh mái nhọn phía trên vòm cửa" if t > t_tu("c3", "nhọn") else "Vòm cửa cao" if t > tz_in + 0.3 else "Chợ Thủ Đức nhìn từ đường Kha Vạn Cân"
        im, info = the_kb("cho_mat_tien", rong, cao, cx, cy, z, chu, NG_MT)
        X, Y = W / 2, 960
        if t > t2 + 0.2: fr = fr * (1 - 0.3 * cl((t - t2) / 0.4) * (1 - cl((t - t4e) / 0.3)))   # tối nền 3D cho ảnh nổi
        fr = pop(fr, im, X, Y, t - t2, t4e - t2)
        # đánh dấu đỉnh vòm nhọn đúng lúc đọc "nhọn ở đỉnh"
        tn = t_tu("c3", "nhọn") - 0.1
        if tn < t < t4 + 0.35:
            a = cl((t - tn) / 0.3) * (1 - cl((t - (t4 + 0.05)) / 0.3))
            x, y = _diem_tren_the(info, 0.503, 0.215, rong, cao, X, Y, im.shape[1], im.shape[0])
            r = 26 + 6 * math.sin((t - tn) * 6)
            if a > 0.05: cv2.circle(fr, (int(x), int(y)), int(r), (255, 140, 40), max(1, int(7 * a)), cv2.LINE_AA)
            fr = pop(fr, M.obj("chip_nhon", lambda: V.nhan_chip("ĐỈNH NHỌN", V.CAM, V.TRANG, 32)), x + 190, y + 90, t - tn, t4 + 0.05 - tn)
        fr = pop(fr, M.obj("chip_vom", lambda: V.nhan_chip("VÒM CỬA CAO", V.DO, V.TRANG, 34)), 250, 610, t - (t_tu("c3", "vòm") - 0.05), t4 - t_tu("c3", "vòm") - 0.35)
        fr = pop(fr, M.obj("chip_tuxa", lambda: V.nhan_chip("TỪ XA", V.MUC, V.TRANG, 36)), 190, 610, t - (t4 - 0.05), t4e - t4)
    # c5: ảnh sạp chợ thật + nhãn bật theo lời
    t5, t5e = t_tu("c5", "lại") - 0.05, te("c5") + 0.15
    if t5 - 0.01 < t < t5e + 0.31:
        z = 1.0 + 0.12 * cl((t - t5) / (t5e - t5))
        im, info = the_kb("cho_sap", 760, 560, 0.55, 0.55, z, "Lại gần: sạp hàng, cái cân, giỏ rau", NG_SAP + " · ảnh minh hoạ", 1.5)
        fr = fr * (1 - 0.3 * cl((t - t5) / 0.4) * (1 - cl((t - t5e) / 0.3)))
        fr = pop(fr, im, W / 2, 930, t - t5, t5e - t5)
        for k, (tu, ten, x, y, mau) in enumerate((("cân", "Cái cân", 250, 1330, V.CAM), ("giỏ", "Giỏ rau", 540, 1360, V.XANH), ("bàn", "Bàn tay lựa đồ", 830, 1330, V.DO))):
            tk = t_tu("c5", tu) - 0.12
            fr = pop(fr, M.obj(("chip5", ten), lambda ten=ten, mau=mau: V.nhan_chip(ten, mau, V.TRANG, 34)), x, y, t - tk, t5e - tk)
        fr = pop(fr, sticker_can(), 170, 560, t - (t_tu("c5", "cân") - 0.12), t5e - t_tu("c5", "cân"))
        fr = pop(fr, sticker_gio(), 910, 560, t - (t_tu("c5", "giỏ") - 0.12), t5e - t_tu("c5", "giỏ"))
    # c6: ghép đôi Từ xa | Lại gần
    t6 = ts("c6") - 0.05; dai6 = te("c6") - ts("c6") + 0.6
    if t6 - 0.01 < t < t6 + dai6 + 0.31:
        fr = fr * (1 - 0.3 * cl((t - t6) / 0.4))
        a1, _ = M.obj("c6a", lambda: the_kb("cho_mat_tien", 440, 520, 0.5, 0.55, 1.15, "Từ xa: vòm cửa", "Ảnh 04/2014 · CC BY-SA 3.0", -3))
        a2, _ = M.obj("c6b", lambda: the_kb("cho_sap", 440, 520, 0.55, 0.55, 1.05, "Lại gần: sạp hàng", "Ảnh 01/2014 · CC BY 2.0", 3))
        fr = pop(fr, a1, 300, 960, t - t6, dai6)
        fr = pop(fr, a2, 790, 1000, t - t6 - 0.3, dai6 - 0.3)
        fr = pop(fr, M.obj("c6_chu", lambda: V.nhan_chip("Hai khoảng cách · hai nét riêng", V.MUC, V.TRANG, 36)), W / 2, 1400, t - t_tu("c6", "hai", 2) + 0.1, 99)
    return fr


def _sticker_ve(key, ham):
    def mk():
        img = _giay(); v = V.Ve(img, V.Cam(540, 960, 1.0)); ham(v)
        cr = img[760:1160, 340:740]
        from PIL import Image, ImageDraw
        L = V.S()["L"]; im = Image.fromarray(cr).convert("RGBA")
        m = Image.new("L", (400, 400)); ImageDraw.Draw(m).ellipse((8, 8, 392, 392), fill=255); im.putalpha(m)
        ring = Image.new("RGBA", (400, 400)); ImageDraw.Draw(ring).ellipse((8, 8, 392, 392), outline=(255, 255, 255, 255), width=14)
        im.alpha_composite(ring); im = im.resize((200, 200), Image.LANCZOS)
        return L.np_rgba(L.bong(im, 12, 0.4, 8))
    return V.obj(("v3st2", key), mk)


def sticker_can(): return _sticker_ve("can", lambda v: V.can(v, 540, 1110, 1.0, 0.0))
def sticker_gio(): return _sticker_ve("gio", lambda v: V.gio(v, 540, 1100, 1.25))


# ---------------------------------------------------------------- khung hình
def ve_khung(t):
    s = M.S(); B, L = s["B"], V.S()["L"]
    cam, lam = M.camera(t); kh = B.Khung(cam)
    if lam <= 0.01: flat = B.ve_nen_phang(s["nd"], kh)
    elif lam >= 0.99: flat = B.ve_nen_phang(s["nv"], kh)
    else: flat = B.ve_nen_phang(s["nd"], kh) * (1 - lam) + B.ve_nen_phang(s["nv"], kh) * lam
    dd, Ldd = s["dd"], s["Ldd"]
    a_tau, a_ca, a_cho = t_tu("h1", "ga") - 0.1, t_tu("h2", "cá") - 0.1, t_tu("h3", "nhớ") - 0.1
    k1 = ts("k1") - 0.9; t_g1 = ts("g1"); t_v = ts("v1") - 0.7; t_c = ts("c1") - 0.4
    if t < te("h3") + 0.5:
        if t > a_ca: flat = M.net_dut(flat, kh, M._doan(dd, Ldd, 0, Ldd[-1] * 0.55 * ez((t - a_ca) / 0.8), 40), (110, 116, 130), 5)
        if t > a_cho: flat = M.net_dut(flat, kh, M._doan(dd, Ldd, Ldd[-1] * 0.55, Ldd[-1] * (0.55 + 0.45 * ez((t - a_cho) / 0.8)), 30), (110, 116, 130), 5)
    o_ga = t_g1 - 0.6 < t < t_v + 1.0
    if o_ga:
        am = ez((t - t_tu("g1", "metro") + 0.2) / 0.8) * (1 - ez((t - t_v) / 1.0))
        flat = B.duong_sang(flat, kh, s["metro"], (40, 150, 255), u=1, day=6, a=am * 0.8, glow=8)
        t_xe = t_tu("g3", "xe") - 0.3
        if t > t_xe: flat = M.ve_xe(flat, kh, t, t_xe)
    if t > t_v - 0.2:
        u = ez((t - t_v) / (t_c - t_v)) * 0.97 + 0.03 * ez((t - t_v) / 0.5) if t < t_c else 1.0
        flat = M.duong_dd(flat, kh, u)
    if t_c - 0.3 < t < k1 + 1.0:
        ak = ez((t - t_tu("c1", "kha") + 0.1) / 0.6) * (1 - ez((t - ts("c3")) / 1.0))
        for c in s["kvc"]: flat = B.duong_sang(flat, kh, c, (255, 190, 40), u=1, day=8, a=ak, glow=8)
    if t > k1 and t > ts("k2"):
        u4 = ez((t - ts("k2") - 0.1) / 1.6)
        flat = M.net_dut(flat, kh, [(CHO[0] + (M.DIEM4[0] - CHO[0]) * f, CHO[1] + (M.DIEM4[1] - CHO[1]) * f + 0.0012 * math.sin(math.pi * f)) for f in np.linspace(0, u4, 30)], (234, 120, 50), 7)
    fr = B.chieu_man(flat, kh, M.TROI)
    # ---------------- 3D: nhà mọc lên khi vào cảnh vệ tinh, hạ xuống khi về bản đồ 2D
    t_len = te("h3") + 0.9
    s3 = S3()
    if t > t_len and t < k1 + 2.4:
        tre = np.clip(s3["dGA"] / 900, 0, 2.5)                       # sóng mọc từ ga lan ra
        tre_c = np.clip(s3["dCHO"] / 900, 0, 2.5)
        def nang(i):
            u = ez((t - t_len - tre[i] * 0.9) / 0.9)
            if t > k1: u *= 1 - ez((t - k1 - tre_c[i] * 0.4) / 0.9)
            return u
        fr = ve_nha_3d(fr, kh, nang, t)
    if o_ga:
        a3 = ez((t - t_len) / 1.2) * (1 - ez((t - t_v) / 1.0))
        t_tau = t_tu("g4", "đoàn") - 0.3
        s_tau = (M.S().get("s_ga", 0) + 33 + 520 * (1 - eo((t - t_tau) / 2.3))) if t > t_tau else None
        if a3 > 0.01: fr = ve_cau_can(fr, kh, s_tau, a3)
    # ---------------- ghim + nhãn (2D)
    P = lambda ll: kh.chieu(*ll)
    ghim = M.ghim
    if t < te("h3") + 1.1 or t > k1:
        for ll, tt, mau, ic, ten in ((GA, a_tau, (66, 133, 244), "tau", "Ga Thủ Đức"), (s["CA"], a_ca, (240, 140, 40), "an", "Cá viên chiên · Võ Văn Ngân"),
                                     (CHO, a_cho, M.DO_GHIM, "cho", "Chợ Thủ Đức")):
            tl = t - tt if t < k1 else 9
            x, y = P(ll); fr = ghim(fr, x, y, tl, mau, ic)
            if tl > 0.3: fr = L.dan(fr, M.obj(("nbd", ten), lambda ten=ten: M.nhan_ban_do(ten, 32)), x, y + 8, a=cl((tl - 0.3) / 0.25), neo="tc")
        if t > k1 and t > t_tu("k2", "thêm") - 0.1:
            x, y = P(M.DIEM4); fr = ghim(fr, x, y, t - (t_tu("k2", "thêm") - 0.1), (150, 156, 168), "hoi", 1.15)
    if t_g1 - 0.3 < t < t_v:
        x, y = P(GA); fr = ghim(fr, x, y - 60, t - t_tu("g1", "ga"), (66, 133, 244), "tau")
    if t_v < t < t_c + 0.5:
        for k, (lo, la, ten, loai) in enumerate(s["quan"]):
            x, y = P((lo, la))
            if -50 < x < W + 50 and 150 < y < H: fr = ghim(fr, x, y - 20, t - (t_tu("v3", "gọi") - 0.1) - 0.08 * k, (240, 140, 40), "an", 0.7)
        x, y = P(M.TRUONG)
        if -50 < x < W + 50 and 150 < y < H:
            tl = t - (t_tu("v4", "trường") - 0.15); fr = ghim(fr, x, y - 30, tl, (90, 110, 200), "truong", 0.95)
            if tl > 0.3: fr = L.dan(fr, M.obj("nb_tr", lambda: M.nhan_ban_do("Trường ĐH Công nghệ Kỹ thuật", 28)), x, y - 20, a=cl((tl - 0.3) / 0.25), neo="tc")
    if t_c < t < k1:
        x, y = P(CHO); fr = ghim(fr, x, y - 70, t - t_tu("c1", "chợ"), M.DO_GHIM, "cho")
    # ---------------- thẻ, chữ
    pop = V.pop
    if t < te("h3") + 0.1:
        fr = L.dan(fr, M.tim_kiem(t), W / 2, 120, a=cl(t / 0.3) * (1 - cl((t - te("h3")) / 0.1)), neo="tc")
    if te("h3") - 0.1 < t < ts("g1") - 0.2:
        fr = pop(fr, M.obj("tdc", M._tieu_de_trang), W / 2, 330, t - te("h3") + 0.1, ts("g1") - te("h3") - 0.5)
    if t_g1 - 0.45 < t < t_v:
        fr = pop(fr, M.obj("td1", lambda: M.tieu_de_nen("1", "Ga Thủ Đức")), W / 2, 200, t - (t_g1 - 0.45), t_v - t_g1 + 0.1)
        fr = pop(fr, M.obj("tdd_ga3", lambda: M.the_dia_diem("Ga Thủ Đức", ["Ga trên cao · Metro số 1", "Ảnh 01/2025 · XxxNMTxxx · CC0"], "ga_bien2")),
                 W / 2, 1400, t - t_tu("g1", "ga"), ts("g2") - t_tu("g1", "ga") + 0.1)
        fr = pop(fr, M.obj("a_cau3", lambda: V.the_anh("ga_4", "Từ trên cầu nhìn xuống (01/2025)", "Ảnh: Xuanphuocle · Wikimedia Commons · CC0", 760, 520, -2.5)),
                 W / 2, 1000, t - (ts("g2") + 0.25), t_tu("g2", "hai", 2) - ts("g2") - 0.45)
        tg = t_tu("g2", "hai", 2)
        fr = pop(fr, M.obj("tren", lambda: V.nhan_chip("TRÊN CAO · TÀU METRO", (40, 110, 220), V.TRANG, 30, (20, 10))), 300, 560, t - tg, 99)
        fr = pop(fr, M.obj("duoi", lambda: V.nhan_chip("DƯỚI ĐƯỜNG · XE MÁY", V.XANH, V.TRANG, 30, (20, 10))), 780, 1300, t - tg - 0.2, 99)
        fr = pop(fr, M.obj("bb1", lambda: V.bong_bong("Gặp trên cầu…", 46, duoi="trai")), 330, 420, t - t_tu("g5", "gặp"), 99)
        fr = pop(fr, M.obj("bb2", lambda: V.bong_bong("…hay dưới đường?", 46, (255, 236, 210), duoi="phai")), 720, 1420, t - t_tu("g5", "dưới"), 99)
    if t_v - 0.1 < t < t_c:
        fr = pop(fr, M.obj("td2", lambda: M.tieu_de_nen("2", "Phố sinh viên Võ Văn Ngân")), W / 2, 200, t - (t_v - 0.1), t_c - t_v - 0.1)
        fr = pop(fr, M.obj("bien", lambda: V.bien_duong("Đ. VÕ VĂN NGÂN")), W / 2, 360, t - t_tu("v1", "võ"), t_tu("v2", "muốn") - t_tu("v1", "võ"))
        # sticker 2D: xiên cá viên + ly nước dán trên bản đồ 3D
        tx = t_tu("v2", "buổi") - 0.1
        fr = pop(fr, sticker("xien"), 300, 930, t - tx, te("v3") - tx + 0.2)
        fr = pop(fr, M.obj("nh_ca", lambda: V.nhan_chip("Cá viên chiên", V.CAM, V.TRANG, 34)), 300, 1080, t - tx - 0.2, te("v3") - tx)
        tl_ = t_tu("v3", "ly") - 0.15
        fr = pop(fr, sticker("ly"), 780, 1060, t - tl_, te("v3") - tl_ + 0.2)
        fr = pop(fr, M.obj("bb_an", lambda: V.bong_bong("Ăn gì rồi về không?", 62, duoi="trai")), W / 2, 420, t - (t_tu("v2", "ăn") - 0.05), te("v3") - t_tu("v2", "ăn") + 0.3)
        fr = pop(fr, M.obj("a_tr3", lambda: V.the_anh("ute", "Cổng trường trên Võ Văn Ngân (2026)", "Ảnh: Darklight786 · Wikimedia Commons · CC BY-SA 4.0", 640, 440, -3)),
                 W / 2, 1000, t - (t_tu("v4", "nhiều") - 0.1), te("v4") - t_tu("v4", "nhiều") + 0.2)
    if t_c - 0.1 < t < k1:
        fr = pop(fr, M.obj("td3", lambda: M.tieu_de_nen("3", "Những vòm cửa chợ Thủ Đức")), W / 2, 200, t - (t_c - 0.1), k1 - t_c)
        fr = pop(fr, M.obj("chip_cho", lambda: V.nhan_chip("Chợ Thủ Đức · Kha Vạn Cân", V.DO, V.TRANG, 38)), W / 2, 330, t - t_tu("c1", "kha"), k1 - t_tu("c1", "kha") - 0.2)
        fr = doan_cho(fr, t)
    if t > k1:
        fr = pop(fr, M.obj("td4", lambda: M.tieu_de_nen("4", "Điểm thứ tư")), W / 2, 200, t - (k1 + 0.6), 99)
        x, y = P(s["CA"])
        fr = pop(fr, M.obj("bb_k", lambda: V.bong_bong("“Ăn gì rồi về?”", 44, duoi="trai")), x + 60, y - 230, t - (t_tu("k1", "ăn") - 0.1), te("k1") - t_tu("k1", "ăn") + 0.3)
        if t > t_tu("k2", "thêm"):
            x, y = P(M.DIEM4)
            fr = pop(fr, M.obj("them", lambda: V.nhan_chip("+  Thêm điểm dừng", (66, 133, 244), V.TRANG, 34)), x, y + 60, t - t_tu("k2", "nào"), 99)
        if t > te("k2") + 0.3:
            fr = pop(fr, V.obj("cuoi", V.cau_cuoi), W / 2, 1640, t - te("k2") - 0.3, 99)
    fr = L.dan(fr, M.obj("nguon", M.nguon_anh), W / 2, H - 14, a=0.9, neo="bc")
    if "sub" not in s: s["sub"] = V.PhuDe(V.S()["moc"])
    fr = s["sub"].ve(fr, t)
    dai = V.S()["moc"]["dai"]
    if t > dai - 0.4: fr = fr * max(0, (dai - t) / 0.4)
    return fr


if __name__ == "__main__":
    import dung
    moc = json.loads((D / "am" / "moc.json").read_text(encoding="utf-8"))
    if "--thu" in sys.argv:
        import time
        ds = [float(x) for x in sys.argv[sys.argv.index("--thu") + 1].split(",")]
        for k, tt in enumerate(ds):
            t0 = time.time()
            cv2.imwrite(str(D / "thu" / f"v3_{k:02d}_{tt:05.1f}.jpg"), cv2.cvtColor(np.clip(ve_khung(tt), 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
            print(k, f"{tt:.1f}s", f"{time.time() - t0:.2f}s", flush=True)
        sys.exit()
    dung.xuat(__file__, "ve_khung", dai=moc["dai"], ra=D.parent / "ThuDuc_mot_buoi_chieu_v4_cho_anh_that.mp4",
              giong=D / "am" / "giong_sfx.wav", nhac=r"D:\Clip Ai\assets\music\_downloaded\mixkit_sounds_good_1077.mp3", nhac_db=-22, so_tien_trinh=10)
