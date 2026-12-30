import json, math
from pathlib import Path
P = Path(r"C:\Proyecto Antigravity Edmon\_ground\relevamiento_v100\osm_topografia_450m.json")
d = json.loads(P.read_text(encoding="utf-8"))
print(type(d), list(d)[:8] if isinstance(d, dict) else len(d))
els = d.get("elements", [])
print(len(els), {k: sum(1 for e in els if e["type"] == k) for k in ("node", "way", "relation")})
nodes = {e["id"]: (e["lat"], e["lon"]) for e in els if e["type"] == "node"}
import re
for e in els:
    t = e.get("tags", {})
    n = " ".join(str(v) for v in t.values()).lower()
    if re.search(r"anfi|legisl|represent|roque|diputad|escalin|amphi|theatre|museo|obelisc", n) or t.get("amenity") in ("theatre",) or t.get("leisure") == "stage":
        pts = [nodes[i] for i in e.get("nodes", []) if i in nodes] if e["type"] == "way" else ([(e["lat"], e["lon"])] if e["type"] == "node" else [])
        if not pts and "center" in e: pts = [(e["center"]["lat"], e["center"]["lon"])]
        if pts:
            la = sum(p[0] for p in pts) / len(pts); lo = sum(p[1] for p in pts) / len(pts)
            print(e["type"], e["id"], round(la, 6), round(lo, 6), len(pts), {k: v for k, v in t.items() if k in ("name", "highway", "building", "amenity", "leisure", "tourism", "man_made", "step_count")})
