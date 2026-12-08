"""Lấy hình học tuyến Metro số 1 + nhà ga + ranh phường Bến Thành từ OpenStreetMap (© OpenStreetMap contributors, ODbL)."""
import json, time, urllib.request, urllib.parse
from pathlib import Path
D = Path(__file__).parent
UA = {"User-Agent": "Editor-map-tool/1.0"}

def overpass(q):
    for url in ["https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass-api.de/api/interpreter"]:
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(), headers=UA), timeout=180)
            return json.load(r)
        except Exception as e:
            print("overpass loi", url, e)
    raise RuntimeError("overpass")

q = """[out:json][timeout:120];
(relation["route"~"subway|light_rail|train"]["name"~"Bến Thành|Ben Thanh|Tuyến số 1|Line 1",i](10.6,106.6,10.95,106.9););
out body; >; out skel qt;
node["railway"="station"]["station"~"subway|light_rail"](10.6,106.6,10.95,106.9);
out body;
node["public_transport"="station"]["subway"="yes"](10.6,106.6,10.95,106.9);
out body;"""
r = overpass(q)
(D / "metro_raw.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
els = r["elements"]
rels = [e for e in els if e["type"] == "relation"]
for e in rels: print("REL", e["id"], e["tags"].get("name"), e["tags"].get("route"), len(e["members"]))
sts = {e["id"]: e for e in els if e["type"] == "node" and e.get("tags", {}).get("name")}
for e in sts.values(): print("GA", e["id"], e["lat"], e["lon"], e["tags"].get("name"), e["tags"].get("station"), e["tags"].get("railway"))

