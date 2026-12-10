import sys, json
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "scripts"))
import ban_do_duong as BD
from pathlib import Path
D = Path(sys.argv[1]) / "data"
du = BD.tai_osm((106.744, 10.828, 106.782, 10.870), D, chia=4)
dd = BD.duong_di(du, (106.7717, 10.8464), (106.7542, 10.8502), uu_tien={"Võ Văn Ngân": 0.25, "Kha Vạn Cân": 0.5})
N = du["nodes"]; idx = {}
for w in du["ways"]:
    for i in w["nd"]: idx.setdefault((N[i][0], N[i][1]) if i in N else None, set()).add(w["tags"].get("name", "?"))
from itertools import groupby
seq = [", ".join(sorted(idx.get(tuple(p), {"?"}))) for p in dd]
print([k for k, _ in groupby(seq)])
json.dump(dd, open(D / "duong_di.json", "w"))
print(len(dd))
