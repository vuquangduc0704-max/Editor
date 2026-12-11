"""Chuẩn bị dữ liệu tuyến cho clip kẹt xe Thủ Đức (từ OSM đã tải trong data/) → data/tuyen.json.

- ql13: Quốc lộ 13 (Hiệp Bình) → cầu Bình Triệu 2 → Xô Viết Nghệ Tĩnh → ngã tư Hàng Xanh
- pvd : Phạm Văn Đồng (Thủ Đức, gần Gigamall) → cầu Bình Lợi → Gò Vấp tới giao lộ Phan Văn Trị
- pvt : các đoạn Phan Văn Trị quanh giao lộ (xe đường bên nhập vào)
- nhap_ql13: các nhánh đường nối vào QL13 (xe nhập vào ở mỗi giao lộ)
- hem: đường đi của các chấm xe từ hẻm ra trục lớn (Dijkstra ngược từ 2 điểm đích, ưu tiên trục lớn)
"""
import heapq, json, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import ban_do_duong as BD

D = Path(__file__).parent / "data"
du = BD.tai_osm((106.675, 10.795, 106.775, 10.875), D, chia=9)
N = du["nodes"]
print("nodes", len(N), "ways", len(du["ways"]))

CHO = {"primary", "secondary", "tertiary", "residential", "unclassified", "trunk", "living_street", "primary_link", "secondary_link",
       "tertiary_link", "trunk_link", "service"}


def kc(a, b): return math.hypot((a[0] - b[0]) * math.cos(math.radians(10.83)), a[1] - b[1]) * 111320


def ten(w): return w["tags"].get("name", "")


# ---------------- giao lộ Phạm Văn Đồng × Phan Văn Trị
pvd_n, pvt_n = set(), set()
for w in du["ways"]:
    if not w["tags"].get("highway"): continue
    if ten(w) == "Phạm Văn Đồng": pvd_n.update(w["nd"])
    if ten(w) == "Phan Văn Trị": pvt_n.update(w["nd"])
chung = [i for i in pvd_n & pvt_n if i in N]
print("giao PVD x PVT:", [(N[i][0], N[i][1]) for i in chung][:6])
if chung:
    GL = (sum(N[i][0] for i in chung) / len(chung), sum(N[i][1] for i in chung) / len(chung))
else:                                   # không chung nút (cầu vượt / hầm) → điểm gần nhau nhất
    a = [i for i in pvd_n if i in N]; b = [i for i in pvt_n if i in N]
    best = min(((kc(N[x], N[y]), x, y) for x in a[::2] for y in b[::2]))
    print("khong chung nut, gan nhat (m):", round(best[0], 1)); GL = ((N[best[1]][0] + N[best[2]][0]) / 2, (N[best[1]][1] + N[best[2]][1]) / 2)
print("GL", GL)

# ---------------- tuyến
ql13 = BD.duong_di(du, (106.7233, 10.8584), (106.7113, 10.8016),
                   uu_tien={"Quốc lộ 13": 0.15, "Cầu Bình Triệu 2": 0.15, "Xô Viết Nghệ Tĩnh": 0.2, "Ngã tư Hàng Xanh": 0.2})
pvd = BD.duong_di(du, (106.7280, 10.8305), GL, uu_tien={"Phạm Văn Đồng": 0.12, "Cầu Bình Lợi": 0.15})
print("ql13 diem", len(ql13), "dai m", round(sum(kc(a, b) for a, b in zip(ql13, ql13[1:]))))
print("pvd diem", len(pvd), "dai m", round(sum(kc(a, b) for a, b in zip(pvd, pvd[1:]))))
pvt = [BD.toa_do(du, w) for w in du["ways"] if ten(w) == "Phan Văn Trị" and w["tags"].get("highway")]
pvt = [c for c in pvt if c and min(kc(p, GL) for p in c) < 700]

# ---------------- các nhánh nhập vào QL13 (đoạn Hiệp Bình, trước cầu)
ql_set = set()
for w in du["ways"]:
    if ten(w) == "Quốc lộ 13" and w["tags"].get("highway"): ql_set.update(w["nd"])
nhap = []
for w in du["ways"]:
    k = w["tags"].get("highway")
    if k not in ("secondary", "tertiary", "residential", "unclassified") or ten(w) == "Quốc lộ 13": continue
    ids = [i for i in w["nd"] if i in N]
    if len(ids) < 3: continue
    for end in (0, -1):
        if ids[end] in ql_set and 10.826 < N[ids[end]][1] < 10.858:
            c = [(N[i][0], N[i][1]) for i in (ids if end == -1 else ids[::-1])]
            if sum(kc(a, b) for a, b in zip(c, c[1:])) > 250: nhap.append(c)
nhap.sort(key=lambda c: -c[-1][1]); print("nhanh nhap QL13:", len(nhap))

# ---------------- chấm xe từ hẻm: Dijkstra ngược từ 2 đích, trục lớn rẻ hơn
G = {}
he = {"trunk": 0.35, "primary": 0.45, "secondary": 0.7, "tertiary": 0.85}
for w in du["ways"]:
    k = w["tags"].get("highway")
    if k not in CHO: continue
    ids = [i for i in w["nd"] if i in N]
    for u, v in zip(ids[:-1], ids[1:]):
        d = kc(N[u], N[v]) * he.get(k, 1.0) * (0.3 if ten(w) in ("Quốc lộ 13", "Phạm Văn Đồng") else 1.0)
        G.setdefault(u, []).append((v, d)); G.setdefault(v, []).append((u, d))


def gan(p): return min(G, key=lambda i: (N[i][0] - p[0]) ** 2 + (N[i][1] - p[1]) ** 2)


def dij(src):
    Dd = {src: 0.0}; tr = {}; q = [(0.0, src)]
    while q:
        d, u = heapq.heappop(q)
        if d > Dd.get(u, 1e18): continue
        for v, w in G[u]:
            if d + w < Dd.get(v, 1e18): Dd[v] = d + w; tr[v] = u; heapq.heappush(q, (d + w, v))
    return Dd, tr


DQ = gan((106.7136, 10.8262))           # QL13 ngay trước cầu Bình Triệu
DP = gan((106.7160, 10.8262))           # PVĐ trước cầu Bình Lợi
dq, tq = dij(DQ); dp, tp = dij(DP)
res = set()
for w in du["ways"]:
    if w["tags"].get("highway") in ("residential", "living_street", "service", "unclassified"):
        for i in w["nd"]:
            if i in N and 106.712 < N[i][0] < 106.765 and 10.826 < N[i][1] < 10.868: res.add(i)
res = sorted(res); random.seed(7); random.shuffle(res)
hem = []
for i in res:
    if len(hem) >= 170: break
    a, b = dq.get(i, 1e18), dp.get(i, 1e18)
    if min(a, b) > 9000: continue
    gq = min(kc(N[i], c) for c in ql13[::4]); gp = min(kc(N[i], c) for c in pvd[::2] if c[0] > 106.713) if any(c[0] > 106.713 for c in pvd) else 1e9
    tr, dich, nhan = (tq, DQ, "ql13") if gq <= gp else (tp, DP, "pvd")
    p = [i]
    while p[-1] != dich: p.append(tr[p[-1]])
    c = [(round(N[j][0], 6), round(N[j][1], 6)) for j in p]
    if len(c) > 3: hem.append({"duong": c, "toi": nhan})
print("hem:", len(hem), sum(h["toi"] == "ql13" for h in hem), "ve QL13")

# cầu + nhãn
cau = [BD.toa_do(du, w) for w in du["ways"] if ten(w) in ("Cầu Bình Triệu 2", "Cầu Bình Triệu 1")]
out = dict(GL=GL, ql13=ql13, pvd=pvd, pvt=pvt, nhap=nhap, hem=hem, cau=cau)
(D / "tuyen.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print("ok")
