"""Extrae la planta de la Unidad A desde el DXF y la exporta para Three.js.

Coordenadas locales: x = este (0 en la fachada oeste), z = sur (0 en el muro trasero).
Salida: web/datos/interior_A.json
"""
import json
import math
import os

DXF = r"C:\Users\Administrator\Desktop\animacion edificio\Antigravity\kury_clean.dxf"
OUT = r"D:\Proyecto Deepseek Torre Edmon\web\datos\interior_A.json"

# recorte de la Unidad A en coordenadas del CAD
CX0, CX1 = 3908.0, 3922.40
CY0, CY1 = 340.80, 358.60

# origen local: esquina (oeste, muro trasero)
OX, OY = 3908.38, 358.34

WALL_LAYERS = (
    "mamposter", "-muros", "hatch muros", "revoque", "durlock", "placar",
    "abertura", "carpinter", "cielorraso", "estructura", "--03", "0.3", "0.4",
    "0.2", "0.5", "0.05", "..estr", "--ladrillo", "--b75", "--revoqie",
)
SKIP_LAYERS = ("equip", "sanit", "texto", "dim", "cotas", "eje", "veget",
               "area", "superficie", "maquina", "cabina", "varios", "aa equipos")


def want(layer):
    low = layer.lower()
    if any(k in low for k in SKIP_LAYERS):
        return False
    return any(k in low for k in WALL_LAYERS)


segs = []


def emit(t, layer, xs, ys):
    if t == "LINE" and len(xs) >= 2 and len(ys) >= 2:
        pts = [(xs[0], ys[0]), (xs[1], ys[1])]
    elif t == "LWPOLYLINE" and len(xs) >= 2:
        pts = list(zip(xs, ys))
    else:
        return
    if not all(CX0 - 0.5 <= p[0] <= CX1 + 0.5 and CY0 - 0.5 <= p[1] <= CY1 + 0.5 for p in pts):
        return
    if not want(layer):
        return
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.12:
            continue
        # local: x este, z sur
        ax, az = a[0] - OX, OY - a[1]
        bx, bz = b[0] - OX, OY - b[1]
        segs.append((round(ax, 3), round(az, 3), round(bx, 3), round(bz, 3), layer))


with open(DXF, "r", encoding="utf-8", errors="replace") as f:
    pend = None
    t = None
    layer = "0"
    xs, ys = [], []
    for raw in f:
        s = raw.strip()
        if pend is None:
            pend = s
            continue
        code, val = pend, s
        pend = None
        if code == "0":
            if t:
                emit(t, layer, xs, ys)
            t, layer, xs, ys = val, "0", [], []
            continue
        if code == "8":
            layer = val
        elif code in ("10", "11"):
            try:
                xs.append(float(val))
            except ValueError:
                pass
        elif code in ("20", "21"):
            try:
                ys.append(float(val))
            except ValueError:
                pass
    if t:
        emit(t, layer, xs, ys)

# deduplicar
uniq = {}
for a, b, c, d, lay in segs:
    key = (round(a, 2), round(b, 2), round(c, 2), round(d, 2))
    rkey = (round(c, 2), round(d, 2), round(a, 2), round(b, 2))
    if key in uniq or rkey in uniq:
        continue
    uniq[key] = (a, b, c, d, lay)

segs = list(uniq.values())
xs = [v for s in segs for v in (s[0], s[2])]
zs = [v for s in segs for v in (s[1], s[3])]

out = {
    "unidad": "A",
    "origen_cad": [OX, OY],
    "ancho": round(max(xs) - min(xs), 2),
    "profundidad": round(max(zs) - min(zs), 2),
    "alto": 2.60,
    "segmentos": [[s[0], s[1], s[2], s[3], s[4]] for s in segs],
}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print("segmentos:", len(segs))
print("extension: %.2f x %.2f m" % (out["ancho"], out["profundidad"]))
print("guardado:", OUT, "%.0f KB" % (os.path.getsize(OUT) / 1024))

from collections import Counter
c = Counter(s[4] for s in segs)
for k, v in c.most_common(12):
    print("   %-28s %d" % (k, v))
