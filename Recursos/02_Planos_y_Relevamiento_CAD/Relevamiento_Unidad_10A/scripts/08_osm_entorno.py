"""Consulta OpenStreetMap (Overpass) alrededor de la Torre Edmon: calles, anfiteatro, costanera, río.
Calcula rumbos desde el punto del edificio. Salida: ../data/osm_entorno.json
"""
import json, math, sys, urllib.request, urllib.parse
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
LAT, LON = -27.35351, -55.8940528  # coordenada de la bóveda (planta_tipo_grounding.json)
R = 350
q = f"""[out:json][timeout:60];
(
  way(around:{R},{LAT},{LON})["highway"]["name"];
  nwr(around:600,{LAT},{LON})["name"~"Anfiteatro|Ram[ií]rez|Paraguayo|Costanera",i];
  nwr(around:600,{LAT},{LON})["leisure"~"park"];
  nwr(around:{R},{LAT},{LON})["building"];
);
out tags center geom;"""
req = urllib.request.Request("https://overpass-api.de/api/interpreter",
                             data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "torre-edmon-relevamiento"})
data = json.load(urllib.request.urlopen(req, timeout=90))
json.dump(data, open(ROOT / "data" / "osm_entorno.json", "w", encoding="utf-8"), ensure_ascii=False)

def brg(lat, lon):
    dy = (lat - LAT) * 111320; dx = (lon - LON) * 111320 * math.cos(math.radians(LAT))
    return round(math.hypot(dx, dy)), round((math.degrees(math.atan2(dx, dy)) + 360) % 360)

for el in data["elements"]:
    t = el.get("tags", {})
    name = t.get("name")
    if not name and "building" in t: continue
    if "geometry" in el:
        pts = el["geometry"]
        near = min(pts, key=lambda p: brg(p["lat"], p["lon"])[0])
        d, b = brg(near["lat"], near["lon"])
        a = brg(pts[0]["lat"], pts[0]["lon"]); z = brg(pts[-1]["lat"], pts[-1]["lon"])
        # rumbo de la calle (dirección del eje)
        dy = (pts[-1]["lat"] - pts[0]["lat"]) * 111320; dx = (pts[-1]["lon"] - pts[0]["lon"]) * 111320 * math.cos(math.radians(LAT))
        ax = round((math.degrees(math.atan2(dx, dy)) + 360) % 180)
        print(f"{el['type']:8s} {name or t.get('leisure') or t.get('building')!s:40s} hw={t.get('highway','-'):12s} más cercano {d:4d} m @ {b:3d}°  eje {ax:3d}°/{ax+180}°")
    elif "center" in el:
        d, b = brg(el["center"]["lat"], el["center"]["lon"])
        print(f"{el['type']:8s} {name!s:40s} centro {d} m @ {b}°")
# edificio más cercano al punto
blds = [el for el in data["elements"] if "building" in el.get("tags", {}) and "geometry" in el]
blds.sort(key=lambda el: brg(sum(p['lat'] for p in el['geometry'])/len(el['geometry']), sum(p['lon'] for p in el['geometry'])/len(el['geometry']))[0])
for el in blds[:3]:
    g = el["geometry"]; c = (sum(p['lat'] for p in g)/len(g), sum(p['lon'] for p in g)/len(g))
    print("building cercano", el["tags"], "centro", brg(*c))
