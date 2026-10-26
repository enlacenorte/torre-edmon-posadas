"""Convierte los edificios de Encarnacion (OSM) a coordenadas locales del sitio."""
import json
import math
import os

SRC = r"D:\Proyecto Deepseek Torre Edmon\web\datos\osm_encarnacion.json"
OUT = r"D:\Proyecto Deepseek Torre Edmon\web\datos\encarnacion.json"

LAT0, LON0 = -27.35351, -55.8940528
M_LAT = 110574.0
M_LON = 111320.0 * math.cos(math.radians(LAT0))


def altura(t):
    for k in ("height", "building:height"):
        if k in t:
            try:
                return max(3.0, float(str(t[k]).replace("m", "").strip()))
            except ValueError:
                pass
    if "building:levels" in t:
        try:
            return max(3.0, float(t["building:levels"]) * 3.0)
        except ValueError:
            pass
    return 7.0


j = json.load(open(SRC, encoding="utf-8"))
edif = []
for e in j["elements"]:
    g = e.get("geometry") or []
    t = e.get("tags") or {}
    if len(g) < 3 or "building" not in t:
        continue
    pts = []
    for p in g:
        x = (p["lon"] - LON0) * M_LON
        z = -(p["lat"] - LAT0) * M_LAT
        pts.append([round(x, 1), round(z, 1)])
    # solo la margen paraguaya (norte del rio)
    if max(p[1] for p in pts) > -1700:
        continue
    edif.append({"p": pts, "h": round(altura(t), 1)})

json.dump({"edificios": edif}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
alt = sorted(e["h"] for e in edif)
print("edificios de Encarnacion:", len(edif))
print("altura: min %.1f  mediana %.1f  max %.1f" % (alt[0], alt[len(alt) // 2], alt[-1]))
print("torres >= 30 m:", sum(1 for a in alt if a >= 30))
print("guardado: %.0f KB" % (os.path.getsize(OUT) / 1024))
