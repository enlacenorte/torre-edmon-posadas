"""Convierte datos OSM a coordenadas locales en metros para Three.js.

Centro: el edificio. x = este, z = sur (Three.js usa -z como norte).
Salida: web/datos/barrio.json
"""
import json
import math
import os

SRC = r"D:\Proyecto Deepseek Torre Edmon\web\datos\osm_posadas.json"
OUT = r"D:\Proyecto Deepseek Torre Edmon\web\datos\barrio.json"

LAT0, LON0 = -27.35351, -55.8940528
RADIO = 650.0

M_PER_DEG_LAT = 110574.0
M_PER_DEG_LON = 111320.0 * math.cos(math.radians(LAT0))


def to_local(lat, lon):
    """x = este (m), z = sur (m)."""
    x = (lon - LON0) * M_PER_DEG_LON
    z = -(lat - LAT0) * M_PER_DEG_LAT
    return x, z


def height_of(tags):
    h = tags.get("height")
    if h:
        try:
            return max(2.5, float(str(h).replace("m", "").strip()))
        except ValueError:
            pass
    lv = tags.get("building:levels")
    if lv:
        try:
            return max(2.5, float(lv) * 3.0)
        except ValueError:
            pass
    b = tags.get("building", "")
    if b in ("house", "garage", "garages", "shed", "hut", "cabin"):
        return 3.2
    if b in ("apartments", "residential"):
        return 9.0
    return 4.0


def main():
    j = json.load(open(SRC, encoding="utf-8"))
    edificios, vias, areas = [], [], []

    for e in j["elements"]:
        g = e.get("geometry") or []
        t = e.get("tags") or {}
        if len(g) < 2:
            continue
        pts = [to_local(p["lat"], p["lon"]) for p in g]

        if "building" in t and len(pts) >= 3:
            # descarta el edificio propio (esta en el centro)
            cx = sum(p[0] for p in pts) / len(pts)
            cz = sum(p[1] for p in pts) / len(pts)
            if math.hypot(cx, cz) < 14:
                continue
            edificios.append({
                "p": [[round(x, 1), round(z, 1)] for x, z in pts],
                "h": round(height_of(t), 1),
                "n": t.get("name", ""),
                "b": t.get("building", "yes"),
            })
        elif "highway" in t:
            vias.append({
                "p": [[round(x, 1), round(z, 1)] for x, z in pts],
                "k": t.get("highway"),
                "n": t.get("name", ""),
            })
        elif any(k in t for k in ("leisure", "landuse", "natural", "amenity")) and len(pts) >= 3:
            areas.append({
                "p": [[round(x, 1), round(z, 1)] for x, z in pts],
                "k": t.get("leisure") or t.get("landuse") or t.get("natural") or t.get("amenity"),
                "n": t.get("name", ""),
            })

    # filtro por radio
    def dentro(item):
        for x, z in item["p"]:
            if math.hypot(x, z) <= RADIO:
                return True
        return False

    edificios = [b for b in edificios if dentro(b)]
    vias = [v for v in vias if dentro(v)]
    areas = [a for a in areas if dentro(a)]

    out = {
        "centro": {"lat": LAT0, "lon": LON0},
        "edificios": edificios,
        "vias": vias,
        "areas": areas,
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("edificios:", len(edificios))
    print("vias:", len(vias))
    print("areas:", len(areas))
    print("guardado:", OUT, "%.0f KB" % (os.path.getsize(OUT) / 1024))

    # estadisticas utiles para la escena
    alturas = sorted(b["h"] for b in edificios)
    print("alturas: min %.1f  mediana %.1f  max %.1f" % (alturas[0], alturas[len(alturas)//2], alturas[-1]))
    altos = [b for b in edificios if b["h"] >= 12]
    print("edificios de 12 m o mas:", len(altos))
    for b in sorted(altos, key=lambda x: -x["h"])[:8]:
        cx = sum(p[0] for p in b["p"]) / len(b["p"])
        cz = sum(p[1] for p in b["p"]) / len(b["p"])
        print("   %.1f m  (%6.1f, %6.1f)  %s" % (b["h"], cx, cz, b["n"] or b["b"]))


if __name__ == "__main__":
    main()
