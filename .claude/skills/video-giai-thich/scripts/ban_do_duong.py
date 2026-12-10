"""Bản đồ đường phố kiểu ứng dụng bản đồ (màu giống Google Maps) vẽ từ dữ liệu OpenStreetMap — dùng chung camera/nghiêng 3D với bando.py.

Không tải ô bản đồ Google (điều khoản Google cấm dùng ô ngoài API có key); thay vào đó tự vẽ từ OSM (ODbL, ghi "© OpenStreetMap")
theo bảng màu quen mắt: nền kem nhạt, đường chính vàng viền cam, đường nhỏ trắng viền xám, nhà xám nhạt, công viên xanh, sông xanh dương,
tên đường chữ xám viền trắng chạy theo hướng đường.

Dùng:
    du = tai_osm((lon0, lat0, lon1, lat1), cache_dir)               # gộp nhiều lần gọi API OSM (chia ô), có cache
    nen = NenDuong(); nen.chuan_bi(du, [(17, bbox_rong), (18, bbox_hep)])
    flat = bando.ve_nen_phang(nen, bando.Khung(cam))                  # y như ảnh vệ tinh → trộn 2 lớp tuỳ ý
    duong = duong_di(du, (lon, lat), (lon, lat))                      # đường đi ngắn nhất trên mạng đường OSM
"""
import heapq, json, math, time, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np, cv2

R = 6378137.0
UA = {"User-Agent": "Editor-video-giai-thich/1.0"}
NGUON = "Bản đồ © OpenStreetMap"

NEN = (245, 243, 238); NHA = (228, 225, 219); NHA_VIEN = (210, 206, 199); CAY = (200, 234, 196); NUOC = (166, 210, 248)
# loại đường: (bề rộng mét, màu lòng, màu viền)
KIEU = {
    "motorway": (30, (252, 210, 110), (226, 160, 60)), "trunk": (28, (252, 214, 120), (228, 166, 66)),
    "primary": (20, (253, 226, 147), (232, 186, 92)), "secondary": (16, (255, 236, 170), (232, 196, 110)),
    "tertiary": (13, (255, 255, 255), (206, 202, 196)), "residential": (9, (255, 255, 255), (214, 210, 204)),
    "unclassified": (9, (255, 255, 255), (214, 210, 204)), "service": (6, (255, 255, 255), (220, 216, 210)),
    "living_street": (7, (255, 255, 255), (214, 210, 204)), "pedestrian": (6, (250, 248, 244), (220, 216, 210)),
    "footway": (3, (250, 248, 244), (226, 222, 216)),
}
for k in list(KIEU):
    if k in ("motorway", "trunk", "primary", "secondary", "tertiary"): KIEU[k + "_link"] = (KIEU[k][0] * 0.6, KIEU[k][1], KIEU[k][2])
THU_TU = ["footway", "pedestrian", "service", "living_street", "unclassified", "residential", "tertiary_link", "tertiary",
          "secondary_link", "secondary", "primary_link", "primary", "trunk_link", "trunk", "motorway_link", "motorway"]


def wpx(lon, lat, z):
    n = 256 * 2 ** z; s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


# ---------------- tải dữ liệu ----------------
def tai_osm(bbox, cache_dir, chia=3):
    """bbox = (lon0, lat0, lon1, lat1) → {'nodes': {id: (lon, lat, tags)}, 'ways': [{'id','tags','nd':[ids]}]} (cache json)."""
    cache_dir = Path(cache_dir); cache_dir.mkdir(parents=True, exist_ok=True)
    f = cache_dir / ("osm_%.4f_%.4f_%.4f_%.4f.json" % bbox)
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    lon0, lat0, lon1, lat1 = bbox; nodes, ways = {}, {}
    for i in range(chia):
        for j in range(chia):
            b = (lon0 + (lon1 - lon0) * i / chia, lat0 + (lat1 - lat0) * j / chia, lon0 + (lon1 - lon0) * (i + 1) / chia, lat0 + (lat1 - lat0) * (j + 1) / chia)
            url = "https://api.openstreetmap.org/api/0.6/map?bbox=%.6f,%.6f,%.6f,%.6f" % b
            for k in range(4):
                try:
                    r = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()); break
                except Exception as e:
                    print("  osm loi", e); time.sleep(3 + 3 * k)
            else:
                raise RuntimeError("osm api")
            for n in r.iter("node"):
                tg = {t.get("k"): t.get("v") for t in n.iter("tag")}
                nodes[n.get("id")] = (float(n.get("lon")), float(n.get("lat")), tg)
            for w in r.iter("way"):
                ways[w.get("id")] = {"id": w.get("id"), "tags": {t.get("k"): t.get("v") for t in w.iter("tag")}, "nd": [x.get("ref") for x in w.iter("nd")]}
            print(f"  osm o {i},{j}: {len(nodes)} nut, {len(ways)} duong", flush=True); time.sleep(1)
    du = {"nodes": nodes, "ways": list(ways.values())}
    f.write_text(json.dumps(du, ensure_ascii=False), encoding="utf-8")
    return du


def toa_do(du, w):
    N = du["nodes"]; return [(N[i][0], N[i][1]) for i in w["nd"] if i in N]


# ---------------- vẽ nền đường phố ----------------
class _Muc:
    def __init__(self, z, img, px0, py0):
        self.z, self.img, self.px0, self.py0 = z, img, px0, py0
        self.res0 = 2 * math.pi * R / (256 * 2 ** z)


class NenDuong:
    def __init__(self): self.muc = []

    def chuan_bi(self, du, cac_muc, cache_dir=None, nhan=True):
        for z, bb in cac_muc:
            f = Path(cache_dir) / ("duong_z%d_%.4f_%.4f_%.4f_%.4f.png" % ((z,) + tuple(bb))) if cache_dir else None
            x0, y0 = wpx(bb[0], bb[3], z); x1, y1 = wpx(bb[2], bb[1], z)
            px0, py0 = int(x0), int(y0)
            if f and f.exists():
                img = cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2RGB)
            else:
                img = ve_nen(du, z, px0, py0, int(x1 - x0), int(y1 - y0), nhan)
                if f: cv2.imwrite(str(f), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
            self.muc.append(_Muc(z, img, px0, py0))
        self.muc.sort(key=lambda m: m.z)


def ve_nen(du, z, px0, py0, w, h, nhan=True):
    res = 2 * math.pi * R / (256 * 2 ** z)                # m/px ở xích đạo; × cos(lat) = m/px thật
    lat_c = None
    img = np.full((h, w, 3), NEN, np.uint8)
    S = 4                                                  # subpixel shift=2
    def P(c):
        return np.round(np.array([wpx(lo, la, z) for lo, la in c], np.float64) - [px0, py0]) * 1
    def Pi(c): return np.round((np.array([wpx(lo, la, z) for lo, la in c]) - [px0, py0]) * S).astype(np.int32)
    vung = {"cay": [], "nuoc": [], "nha": []}; duong = {k: [] for k in KIEU}; ray = []; song = []
    for wy in du["ways"]:
        t = wy["tags"]; c = toa_do(du, wy)
        if len(c) < 2: continue
        if lat_c is None: lat_c = c[0][1]
        kin = wy["nd"][0] == wy["nd"][-1]
        if kin and (t.get("leisure") in ("park", "garden", "pitch", "playground") or t.get("landuse") in ("grass", "forest", "recreation_ground", "village_green", "meadow", "cemetery") or t.get("natural") in ("wood", "scrub", "grassland")):
            vung["cay"].append(Pi(c))
        elif kin and (t.get("natural") == "water" or t.get("landuse") in ("reservoir", "basin") or t.get("waterway") == "riverbank"):
            vung["nuoc"].append(Pi(c))
        elif t.get("waterway") in ("river", "canal", "stream"):
            song.append((Pi(c), 14 if t["waterway"] != "stream" else 5))
        elif kin and "building" in t:
            vung["nha"].append(Pi(c))
        elif t.get("highway") in KIEU and t.get("area") != "yes":
            duong[t["highway"]].append(Pi(c))
        elif t.get("railway") in ("subway", "light_rail", "rail"):
            ray.append(Pi(c))
    mpp = res * math.cos(math.radians(lat_c or 10.8))
    px = lambda m: max(1, int(round(m / mpp)))
    cv2.fillPoly(img, vung["cay"], CAY, cv2.LINE_AA, shift=2)
    cv2.fillPoly(img, vung["nuoc"], NUOC, cv2.LINE_AA, shift=2)
    for p, d in song: cv2.polylines(img, [p], False, NUOC, px(d), cv2.LINE_AA, shift=2)
    cv2.fillPoly(img, vung["nha"], NHA, cv2.LINE_AA, shift=2)
    if mpp < 1.5: cv2.polylines(img, vung["nha"], True, NHA_VIEN, 1, cv2.LINE_AA, shift=2)
    for k in THU_TU:                                       # viền trước, lòng sau (mỗi cấp)
        if not duong[k]: continue
        d, mau, vien = KIEU[k]
        cv2.polylines(img, duong[k], False, vien, px(d) + 2 + (2 if mpp < 1 else 0), cv2.LINE_AA, shift=2)
    for k in THU_TU:
        if not duong[k]: continue
        d, mau, vien = KIEU[k]
        cv2.polylines(img, duong[k], False, mau, px(d), cv2.LINE_AA, shift=2)
    for p in ray:                                          # đường sắt: nét xám có gạch
        cv2.polylines(img, [p], False, (150, 150, 158), px(4) + 2, cv2.LINE_AA, shift=2)
        cv2.polylines(img, [p], False, (236, 236, 240), max(1, px(4) - 1), cv2.LINE_AA, shift=2)
    if nhan: _ve_ten_duong(img, du, z, px0, py0, mpp)
    return img


def _ve_ten_duong(img, du, z, px0, py0, mpp):
    """Tên đường: chữ xám viền trắng, xoay theo đoạn thẳng dài nhất của mỗi tên (mỗi ~900 m một lần)."""
    from PIL import Image, ImageDraw, ImageFont
    fp = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "BeVietnamPro-Bold.ttf"
    co = int(np.clip(15 / mpp, 11, 30)); fo = ImageFont.truetype(str(fp), co)
    theo_ten = {}
    for wy in du["ways"]:
        t = wy["tags"]
        if t.get("highway") in ("primary", "secondary", "tertiary", "trunk", "motorway", "residential") and t.get("name"):
            if t["highway"] == "residential" and mpp > 0.8: continue
            theo_ten.setdefault(t["name"], []).append(toa_do(du, wy))
    pil = Image.fromarray(img); da = []
    for ten, cac in theo_ten.items():
        doan = []
        for c in cac:
            p = np.array([wpx(lo, la, z) for lo, la in c]) - [px0, py0]
            for a, b in zip(p[:-1], p[1:]):
                L = math.hypot(*(b - a))
                if L > 1: doan.append((L, a, b))
        doan.sort(key=lambda d: -d[0])
        for L, a, b in doan:
            m = (a + b) / 2
            if L * 1.0 < fo.getlength(ten) * 0.9: break
            if any(math.hypot(*(m - q)) < 900 / mpp for q in da): continue
            if not (40 < m[0] < img.shape[1] - 40 and 40 < m[1] < img.shape[0] - 40): continue
            goc = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
            if goc > 90: goc -= 180
            if goc < -90: goc += 180
            tw = int(fo.getlength(ten)) + 12; im = Image.new("RGBA", (tw, co + 14))
            ImageDraw.Draw(im).text((6, 2), ten, font=fo, fill=(92, 92, 100, 255), stroke_width=max(2, co // 6), stroke_fill=(255, 255, 255, 235))
            im = im.rotate(goc, Image.BICUBIC, expand=True)
            pil.alpha_composite(im, (int(m[0] - im.width / 2), int(m[1] - im.height / 2))) if pil.mode == "RGBA" else pil.paste(im, (int(m[0] - im.width / 2), int(m[1] - im.height / 2)), im)
            da.append(m)
            if len([q for q in da]) > 400: break
    img[:] = np.asarray(pil.convert("RGB"))


# ---------------- đường đi ----------------
def duong_di(du, a, b, uu_tien=None, cho_phep=("primary", "secondary", "tertiary", "residential", "unclassified", "trunk", "living_street",
                                 "primary_link", "secondary_link", "tertiary_link", "service", "pedestrian", "footway")):
    """Đường ngắn nhất (Dijkstra, có ưu tiên đường lớn) từ a tới b (lon, lat) → list (lon, lat). uu_tien = {"tên đường": hệ số < 1} để bám đúng tuyến kịch bản."""
    N = du["nodes"]; G = {}
    he = {"primary": 0.8, "secondary": 0.85, "trunk": 1.2, "tertiary": 0.95}
    for wy in du["ways"]:
        k = wy["tags"].get("highway")
        if k not in cho_phep: continue
        ids = [i for i in wy["nd"] if i in N]
        for u, v in zip(ids[:-1], ids[1:]):
            d = math.hypot((N[u][0] - N[v][0]) * math.cos(math.radians(N[u][1])), N[u][1] - N[v][1]) * (uu_tien or {}).get(wy["tags"].get("name"), he.get(k, 1.0) * (1.6 if uu_tien else 1.0))
            G.setdefault(u, []).append((v, d)); G.setdefault(v, []).append((u, d))
    gan = lambda p: min(G, key=lambda i: (N[i][0] - p[0]) ** 2 + (N[i][1] - p[1]) ** 2)
    s, e = gan(a), gan(b); D = {s: 0}; tr = {}; q = [(0, s)]
    while q:
        d, u = heapq.heappop(q)
        if u == e: break
        if d > D.get(u, 1e18): continue
        for v, w in G[u]:
            if d + w < D.get(v, 1e18): D[v] = d + w; tr[v] = u; heapq.heappush(q, (d + w, v))
    out = [e]
    while out[-1] != s: out.append(tr[out[-1]])
    return [(N[i][0], N[i][1]) for i in reversed(out)]


def diem_quan_an(du, gan_duong=None, kc=0.0004):
    """Các quán ăn/uống (amenity) có trong OSM, lọc trong khoảng kc (độ) quanh polyline gan_duong."""
    out = []
    for i, (lo, la, tg) in du["nodes"].items():
        if tg.get("amenity") in ("restaurant", "fast_food", "cafe", "food_court", "ice_cream") or tg.get("shop") in ("bakery", "beverages"):
            if gan_duong is None or min((lo - x) ** 2 + (la - y) ** 2 for x, y in gan_duong) < kc ** 2:
                out.append((lo, la, tg.get("name", ""), tg.get("amenity") or tg.get("shop")))
    return out
