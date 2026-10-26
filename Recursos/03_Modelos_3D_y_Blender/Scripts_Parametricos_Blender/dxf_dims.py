"""Extrae las cotas (DIMENSION) del DXF por streaming y las reporta con su ubicacion.
Permite validar las cotas de ambientes contra las que dibujo el proyectista.
"""
import math

DXF = r"C:\Users\Administrator\Desktop\animacion edificio\Antigravity\kury_clean.dxf"

dims = []
with open(DXF, "r", encoding="utf-8", errors="replace") as f:
    pend = None
    t = None
    d = {}
    for raw in f:
        s = raw.strip()
        if pend is None:
            pend = s
            continue
        code, val = pend, s
        pend = None
        if code == "0":
            if t == "DIMENSION":
                dims.append(d)
            t, d = val, {"layer": "0"}
            continue
        if t != "DIMENSION":
            continue
        if code == "8":
            d["layer"] = val
        elif code in ("13", "14", "10", "11", "23", "24", "20", "21", "50", "42", "3", "2"):
            d.setdefault(code, []).append(val)
    if t == "DIMENSION":
        dims.append(d)


def fl(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


rows = []
for d in dims:
    g = lambda k: fl(d.get(k, [None])[0])
    p1 = (g("13"), g("23"))
    p2 = (g("14"), g("24"))
    meas = g("42")
    if None not in p1 and None not in p2:
        L = math.dist(p1, p2)
        ang = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0])) % 180
    else:
        L, ang = None, None
    if meas is None:
        meas = L
    rows.append((meas, ang, p1, p2, d.get("layer", "0")))

rows = [r for r in rows if r[0] is not None]
rows.sort(key=lambda r: r[0])

print("cotas encontradas:", len(rows))
print("%8s %6s  %-24s %-24s %s" % ("cota", "ang", "p1", "p2", "capa"))
for meas, ang, p1, p2, lay in rows:
    print("%8.3f %6.1f  (%9.3f,%8.3f)  (%9.3f,%8.3f)  %s" % (
        meas, ang, p1[0], p1[1], p2[0], p2[1], lay))

print("\n--- valores unicos ---")
vals = sorted({round(r[0], 3) for r in rows})
print(", ".join("%.3f" % v for v in vals))
