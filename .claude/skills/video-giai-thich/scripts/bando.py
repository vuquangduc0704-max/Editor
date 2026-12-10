"""Bản đồ vệ tinh cho video giải thích 9:16 — ảnh vệ tinh tối, nghiêng 3D, mây, vùng tô sáng, khối nổi, tuyến phát sáng, ghim.

Nguồn: ảnh vệ tinh Esri World Imagery (ghi "Ảnh vệ tinh © Esri, Maxar"), ranh giới/tuyến © OpenStreetMap (ODbL).
Học từ clip mẫu kiểu C (08/12/2026) + bộ bản đồ clip TPHCM100Nam (27/11/2026).

Cách dùng (xem demo_c.py):
    nen = NenVeTinh(cache_dir); nen.chuan_bi([(13, bbox), (15, bbox2)])    # tải ô ảnh 1 lần, có cache
    cam = Cam(lon, lat, mpp=12, nghieng=0.55)                              # mét/px, độ nghiêng 0..1
    fr, P = ve_ban_do(nen, cam)                                            # P = hàm chiếu (lon, lat) → (x, y) màn hình
"""
import io, json, math, os, time, urllib.request, urllib.parse, concurrent.futures as CF
from pathlib import Path
import numpy as np, cv2

W, H = 1080, 1920
R = 6378137.0
UA = {"User-Agent": "Editor-video-giai-thich/1.0"}
URL_ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
NGUON_BAN_DO = "Ảnh vệ tinh © Esri, Maxar · Ranh giới, tuyến đường © OpenStreetMap"


# ---------------- toạ độ ----------------
def wpx(lon, lat, z):
    n = 256 * 2 ** z; s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


# ---------------- ảnh nền ----------------
class Muc:
    def __init__(self, z, img, px0, py0, kieu="toi"):
        self.z, self.px0, self.py0 = z, px0, py0
        self.res0 = 2 * math.pi * R / (256 * 2 ** z)
        a = img.astype(np.float32); g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
        if kieu == "toi":                                        # KIỂU C: xám xanh tối, khử màu ~70 %
            a = g + (a - g) * 0.30
            a = 255 * (a / 255) ** 1.25 * 0.62
            a[..., 2] *= 1.10; a[..., 1] *= 1.02; a[..., 0] *= 0.92
        elif kieu == "sang":                                     # kiểu ứng dụng bản đồ: sáng, màu tươi tự nhiên
            a = g + (a - g) * 1.12
            a = 255 * (a / 255) ** 0.92 * 1.04
        else:                                                    # KIỂU A: màu tự nhiên, hơi tối + tương phản
            a = g + (a - g) * 0.85
            a = 255 * (a / 255) ** 1.12 * 0.80
        self.img = np.clip(a, 0, 255).astype(np.uint8)


class NenVeTinh:
    def __init__(self, cache_dir=None, kieu="toi"):
        self.cache = Path(cache_dir or Path(os.environ.get("LOCALAPPDATA", Path.home())) / "video-giai-thich" / "tiles")
        self.cache.mkdir(parents=True, exist_ok=True); self.muc = []; self.kieu = kieu

    def _o(self, z, x, y):
        f = self.cache / f"{z}_{x}_{y}.jpg"
        if f.exists() and f.stat().st_size > 0: return f
        for k in range(5):
            try:
                r = urllib.request.urlopen(urllib.request.Request(URL_ESRI.format(z=z, x=x, y=y), headers=UA), timeout=60).read()
                f.write_bytes(r); return f
            except Exception:
                time.sleep(1 + k)
        return None

    def chuan_bi(self, cac_muc):
        """cac_muc = [(z, (lon0, lat0, lon1, lat1)), ...] — mỗi mức một vùng phủ đủ khung hình cần quay."""
        from PIL import Image
        for z, (lon0, lat0, lon1, lat1) in cac_muc:
            x0, y0 = wpx(lon0, lat1, z); x1, y1 = wpx(lon1, lat0, z)
            tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
            jobs = [(z, x, y) for y in range(ty0, ty1 + 1) for x in range(tx0, tx1 + 1)]
            print(f"  ve tinh z{z}: {len(jobs)} o", flush=True)
            with CF.ThreadPoolExecutor(6) as ex: files = list(ex.map(lambda a: self._o(*a), jobs))
            out = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256), (30, 34, 40))
            for (_, x, y), f in zip(jobs, files):
                if f is None: continue
                try: out.paste(Image.open(f).convert("RGB"), ((x - tx0) * 256, (y - ty0) * 256))
                except Exception: pass
            self.muc.append(Muc(z, np.asarray(out), tx0 * 256, ty0 * 256, self.kieu))
        self.muc.sort(key=lambda m: m.z)


# ---------------- camera ----------------
class Cam:
    """Tâm (lon, lat); mpp = mét/px trên mặt đất ở tâm; nghieng 0 (nhìn thẳng) .. 1 (rất nghiêng); xoay = độ."""
    def __init__(self, lon, lat, mpp, nghieng=0.0, xoay=0.0, cy=0.56):
        self.lon, self.lat, self.mpp, self.nghieng, self.xoay, self.cy = lon, lat, mpp, nghieng, xoay, cy

    @staticmethod
    def tron(a, b, u):
        """Nội suy 2 camera (zoom theo log)."""
        return Cam(a.lon + (b.lon - a.lon) * u, a.lat + (b.lat - a.lat) * u, math.exp(math.log(a.mpp) + (math.log(b.mpp) - math.log(a.mpp)) * u),
                   a.nghieng + (b.nghieng - a.nghieng) * u, a.xoay + (b.xoay - a.xoay) * u, a.cy + (b.cy - a.cy) * u)


# Mặt phẳng phẳng (flat) lớn hơn màn hình; phép chiếu phối cảnh đưa flat → màn hình.
FW, FH = 1700, 2700


def _homo(cam):
    """Ma trận flat→màn hình. nghiêng: cạnh trên flat thu hẹp + kéo về đường chân trời."""
    k = cam.nghieng
    cx, cy = W / 2, H * cam.cy
    top_y = cy - (FH / 2) * (1 - 0.72 * k)            # cạnh trên flat lên gần chân trời
    bot_y = cy + (FH / 2) * (1 - 0.05 * k)
    st = 1 - 0.62 * k; sb = 1 + 0.55 * k               # độ rộng cạnh trên/dưới
    src = np.float32([[0, 0], [FW, 0], [FW, FH], [0, FH]])
    dst = np.float32([[cx - FW / 2 * st, top_y], [cx + FW / 2 * st, top_y], [cx + FW / 2 * sb, bot_y], [cx - FW / 2 * sb, bot_y]])
    M = cv2.getPerspectiveTransform(src, dst)
    # phối cảnh làm tâm flat lệch xuống → dời lại để tâm camera đúng ở (cx, cy)
    c = cv2.perspectiveTransform(np.float32([[[FW / 2, FH / 2]]]), M)[0, 0]
    return np.float64([[1, 0, 0], [0, 1, cy - c[1]], [0, 0, 1]]) @ M


class Khung:
    """Kết quả 1 lần vẽ: flat (ảnh phẳng float) + các hàm chiếu."""
    def __init__(self, cam):
        self.cam = cam; self.M = _homo(cam)
        self.k = 1 / (cam.mpp / math.cos(math.radians(cam.lat)))     # px flat / m Mercator
        z = 20; self._x0, self._y0 = wpx(cam.lon, cam.lat, z); self._r = 2 * math.pi * R / (256 * 2 ** z)
        a = math.radians(cam.xoay); self._c, self._s = math.cos(a), math.sin(a)

    def flat(self, lon, lat):
        x, y = wpx(lon, lat, 20); dx, dy = (x - self._x0) * self._r * self.k, (y - self._y0) * self._r * self.k
        return FW / 2 + dx * self._c - dy * self._s, FH / 2 + dx * self._s + dy * self._c

    def flats(self, coords): return np.array([self.flat(lo, la) for lo, la in coords], np.float32)

    def man(self, pts):
        """flat → màn hình."""
        p = np.asarray(pts, np.float32).reshape(-1, 1, 2)
        return cv2.perspectiveTransform(p, self.M).reshape(-1, 2)

    def chieu(self, lon, lat): return tuple(self.man([self.flat(lon, lat)])[0])


def ve_nen_phang(nen, kh):
    """Ảnh vệ tinh trên mặt phẳng flat theo camera."""
    cam = kh.cam; tgt = cam.mpp / math.cos(math.radians(cam.lat))
    ung = []
    for L in nen.muc:
        s = L.res0 / tgt                                  # px flat / px ảnh
        cx, cy = wpx(cam.lon, cam.lat, L.z); cx -= L.px0; cy -= L.py0
        r = math.hypot(FW, FH) / 2 / s
        trong = cx - r >= 0 and cy - r >= 0 and cx + r <= L.img.shape[1] and cy + r <= L.img.shape[0]
        ung.append((L, s, cx, cy, trong))
    tot = [u for u in ung if u[4] and u[1] <= 2.0] or [u for u in ung if u[4]] or ung[:1]
    L, s, cx, cy, _ = max(tot, key=lambda u: u[0].z)
    a = math.radians(cam.xoay); c, sn = math.cos(a) * s, math.sin(a) * s
    # flat = R*s*(img - c) + FW/2
    M = np.float32([[c, -sn, FW / 2 - (c * cx - sn * cy)], [sn, c, FH / 2 - (sn * cx + c * cy)]])
    src = L.img
    if s < 0.75: src = cv2.GaussianBlur(src, (0, 0), 0.45 / s)
    return cv2.warpAffine(src, M, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


# ---------------- may ----------------
_MAY = None
def _may_tex(seed=3):
    global _MAY
    if _MAY is None:
        rng = np.random.default_rng(seed); acc = np.zeros((512, 512), np.float32)
        for o, w in [(4, 1.0), (8, 0.5), (16, 0.28), (32, 0.14), (64, 0.07)]:
            n = cv2.resize(rng.random((o, o)).astype(np.float32), (512, 512), interpolation=cv2.INTER_CUBIC); acc += n * w
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        _MAY = np.clip((acc - 0.52) * 3.2, 0, 1) ** 1.2
    return _MAY


def may_tren_dat(flat, kh, mat_do=0.35, seed=5):
    """Mảng mây mỏng nằm trên mặt đất (quay theo bản đồ), như mẫu."""
    tex = _may_tex(seed); sc = max(0.3, min(3.0, 18 / kh.cam.mpp))
    m = cv2.resize(tex, (int(FW * 1.0), int(FH * 1.0)))
    m = cv2.GaussianBlur(m, (0, 0), 6) * mat_do
    return flat * (1 - m[..., None]) + 235 * m[..., None]


def may_bay_vao(fr, t, dai=1.6):
    """Mở đầu: mây trắng dày phủ kín rồi tan ra + phóng to (máy bay xuyên mây)."""
    if t >= dai: return fr
    u = t / dai; tex = _may_tex(11)
    sc = 1 + 1.8 * u ** 1.5
    m = cv2.resize(tex, (int(W * sc), int(W * sc)))
    y0 = (m.shape[0] - H) // 2 if m.shape[0] > H else 0
    m = cv2.resize(m, (W, H)) if m.shape[0] < H else m[max(0, y0):max(0, y0) + H, (m.shape[1] - W) // 2:(m.shape[1] - W) // 2 + W]
    m = cv2.GaussianBlur(m, (0, 0), 14)
    phu = np.clip(0.55 + m * 0.9, 0, 1) * (1 - u) ** 1.6
    return fr * (1 - phu[..., None]) + 228 * phu[..., None]


# ---------------- lớp trên bản đồ ----------------
def _da_giac(g):
    from shapely.geometry import Polygon, MultiPolygon
    return list(g.geoms) if isinstance(g, MultiPolygon) else [g] if isinstance(g, Polygon) else []


def to_vung(flat, kh, g, mau=(70, 150, 255), a=0.5, vien=(220, 240, 255), day=4, sang=1.0):
    """Tô vùng (shapely Polygon/MultiPolygon) trên flat: lớp màu trong suốt + viền sáng phát quang."""
    if a <= 0: return flat
    m = np.zeros((FH, FW), np.uint8); v = np.zeros((FH, FW), np.uint8)
    for p in _da_giac(g):
        pts = np.round(kh.flats(p.exterior.coords) * 4).astype(np.int32)
        cv2.fillPoly(m, [pts], 255, cv2.LINE_AA, shift=2); cv2.polylines(v, [pts], True, 255, day, cv2.LINE_AA, shift=2)
    mf = m.astype(np.float32)[..., None] / 255 * a * 0.75; vf = v.astype(np.float32) / 255
    flat = flat * (1 - mf) + np.array(mau, np.float32) * mf * 1.15 + flat * mf * 0.25
    gl = cv2.GaussianBlur(vf, (0, 0), 9) * 1.8 * sang
    flat = flat + np.array(vien, np.float32) * np.clip(gl * a, 0, 1)[..., None] * 0.7
    k = (vf * a)[..., None]
    return np.clip(flat * (1 - k) + np.array(vien, np.float32) * k, 0, 255)


def duong_sang(flat, kh, coords, mau=(90, 255, 140), u=1.0, day=7, a=1.0, glow=12):
    """Tuyến (list (lon, lat)) phát sáng, vẽ dần theo u (0..1)."""
    if u <= 0 or a <= 0: return flat
    pts = kh.flats(coords)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; L = seg[-1] * min(1, u)
    n = int(np.searchsorted(seg, L))
    if n < len(pts):
        p0, p1 = pts[n - 1], pts[n]; f = (L - seg[n - 1]) / max(1e-6, seg[n] - seg[n - 1]); pts = np.vstack([pts[:n], p0 + (p1 - p0) * f])
    m = np.zeros((FH, FW), np.uint8)
    cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], False, 255, day, cv2.LINE_AA, shift=2)
    mf = m.astype(np.float32) / 255; gl = cv2.GaussianBlur(mf, (0, 0), glow) * 2.6
    c = np.array(mau, np.float32)
    flat = flat + c * np.clip(gl * a, 0, 1)[..., None] * 0.85
    k = (mf * a)[..., None]
    return np.clip(flat * (1 - k) + (c * 0.55 + 255 * 0.45) * k, 0, 255)


def chieu_man(flat, kh, troi=(24, 32, 50)):
    """Đưa flat lên màn hình + bầu trời tối phía trên (đường chân trời mờ)."""
    fr = cv2.warpPerspective(flat, kh.M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(float(c) for c in troi))
    k = kh.cam.nghieng
    if k > 0.02:
        top = kh.man([[0, 0], [FW, 0]])[:, 1].mean()
        yy = np.arange(H, dtype=np.float32)[:, None]
        f = np.clip((yy - (top - 10)) / (260 * (0.4 + k)), 0, 1) ** 1.3          # mờ dần lên chân trời
        sky = np.array(troi, np.float32)
        fr = fr * f[..., None] + sky * (1 - f[..., None])
    return fr


def khoi_noi(fr, kh, g, cao=60, mau=(214, 170, 90), a=1.0, u=1.0, dut=True):
    """Khối nổi 3D (vùng vàng như mẫu): mặt đáy chiếu xuống, mặt trên đẩy lên 'cao' px, tường nối 2 mặt, viền đứt."""
    if a <= 0: return fr
    h = cao * ease(u)
    lay = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    for p in _da_giac(g):
        bot = kh.man(kh.flats(p.exterior.coords)); top = bot - [0, h]
        n = len(bot)
        for i in range(n - 1):                                  # tường
            q = np.array([bot[i], bot[i + 1], top[i + 1], top[i]])
            if (q[1, 0] - q[0, 0]) * 1 >= -1e9:
                cv2.fillPoly(lay, [np.round(q * 4).astype(np.int32)], tuple(float(c) * 0.62 for c in mau), cv2.LINE_AA, shift=2)
                cv2.fillPoly(al, [np.round(q * 4).astype(np.int32)], 0.92, cv2.LINE_AA, shift=2)
        cv2.fillPoly(lay, [np.round(top * 4).astype(np.int32)], tuple(float(c) for c in mau), cv2.LINE_AA, shift=2)
        cv2.fillPoly(al, [np.round(top * 4).astype(np.int32)], 0.62, cv2.LINE_AA, shift=2)
    k = (al * a)[..., None]
    g2 = fr.mean(axis=2, keepdims=True) / 255
    fr = fr * (1 - k) + lay * (0.55 + 0.6 * g2) * k
    for p in _da_giac(g):                                       # viền đứt trên mặt trên
        top = kh.man(kh.flats(p.exterior.coords)) - [0, h]
        seg = np.r_[0, np.cumsum(np.hypot(*np.diff(top, axis=0).T))]
        buoc = 18 if dut else 1e9
        for s0 in np.arange(0, seg[-1], buoc * 2 if dut else seg[-1] + 1):
            s1 = min(seg[-1], s0 + (buoc if dut else seg[-1]))
            i0, i1 = np.searchsorted(seg, s0), np.searchsorted(seg, s1)
            pts = top[max(0, i0 - 1):i1 + 1]
            if len(pts) >= 2: cv2.polylines(fr, [np.round(pts * 4).astype(np.int32)], False, (255, 230, 150), 3, cv2.LINE_AA, shift=2)
    return fr


def ease(u): u = min(max(u, 0.0), 1.0); return 1 - (1 - u) ** 3


def toi_vien(fr):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H * 0.55) / (H * 0.75)) ** 2
    return fr * np.clip(1.05 - 0.45 * d, 0.55, 1)[..., None]


_VIEN = None
def hoan_thien(fr, toi_tren=0.0):
    """Tối viền + dải tối trên cùng (để tiêu đề nổi) như mẫu."""
    global _VIEN
    if _VIEN is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx - W / 2) / (W * 0.8)) ** 2 + ((yy - H * 0.55) / (H * 0.75)) ** 2
        v = np.clip(1.05 - 0.45 * d, 0.55, 1)
        top = np.clip(yy / 520, 0, 1) ** 0.8
        _VIEN = (v, top)
    v, top = _VIEN
    fr = fr * v[..., None]
    fr = fr * (top * 0.55 + 0.45)[..., None] + np.array((20, 28, 44), np.float32) * ((1 - top) * 0.55)[..., None]
    return fr


# ---------------- OpenStreetMap ----------------
def nominatim(**p):
    url = "https://nominatim.openstreetmap.org/" + p.pop("_dich", "search") + "?" + urllib.parse.urlencode(p)
    for k in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90)); time.sleep(1.2); return r
        except Exception as e:
            print("  nominatim loi", e); time.sleep(3 + 3 * k)
    raise RuntimeError("nominatim")


def vung_osm(osm_id, cache_dir):
    """Ranh giới 1 relation OSM (vd. 'R19260503') → shapely; có cache geojson."""
    from shapely.geometry import shape
    f = Path(cache_dir) / f"{osm_id}.geojson"
    if not f.exists():
        r = nominatim(_dich="lookup", osm_ids=osm_id, format="geojson", polygon_geojson=1, polygon_threshold=0.00005)
        f.write_text(json.dumps(r), encoding="utf-8")
    return shape(json.loads(f.read_text(encoding="utf-8"))["features"][0]["geometry"])


def overpass(q):
    for url in ["https://overpass.private.coffee/api/interpreter", "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]:
        for k in range(2):
            try:
                r = urllib.request.urlopen(urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(), headers=UA), timeout=180)
                return json.load(r)
            except Exception as e:
                print("  overpass loi", url, e); time.sleep(4)
    raise RuntimeError("overpass")


def tuyen_osm(rel_id, cache_dir):
    """Tuyến (route relation OSM) → (danh sách điểm (lon, lat) nối liền, [(tên ga, lon, lat)]); có cache."""
    f = Path(cache_dir) / f"tuyen_{rel_id}.json"
    if not f.exists():
        try:      # API chính OSM (ổn định hơn Overpass)
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://api.openstreetmap.org/api/0.6/relation/{rel_id}/full.json", headers=UA), timeout=120))
        except Exception as e:
            print("  osm api loi", e); r = overpass(f"[out:json][timeout:120];relation({rel_id});out body;>;out body qt;")
        f.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    r = json.loads(f.read_text(encoding="utf-8")); els = r["elements"]
    nodes = {e["id"]: e for e in els if e["type"] == "node"}; ways = {e["id"]: e for e in els if e["type"] == "way"}
    rel = next(e for e in els if e["type"] == "relation" and e["id"] == rel_id)
    chuoi = []
    for m in rel["members"]:
        if m["type"] != "way" or m.get("role") not in ("", "forward", "backward"): continue
        w = ways.get(m["ref"])
        if not w: continue
        pts = [(nodes[n]["lon"], nodes[n]["lat"]) for n in w["nodes"] if n in nodes]
        if not chuoi: chuoi = pts; continue
        d = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
        opts = [(d(chuoi[-1], pts[0]), chuoi, pts), (d(chuoi[-1], pts[-1]), chuoi, pts[::-1]),
                (d(chuoi[0], pts[0]), chuoi[::-1], pts), (d(chuoi[0], pts[-1]), chuoi[::-1], pts[::-1])]
        _, a, b = min(opts, key=lambda o: o[0]); chuoi = a + b[1:]
    ga = []
    for m in rel["members"]:
        if m["type"] == "node" and m["ref"] in nodes and "stop" in m.get("role", ""):
            n = nodes[m["ref"]]; ga.append((n.get("tags", {}).get("name", ""), n["lon"], n["lat"]))
    return chuoi, ga
