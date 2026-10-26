"""Auditoria metrica del DXF por streaming (memoria minima).
Extrae segmentos de la Unidad A y reporta los ejes de muros largos para
verificar las cotas del modelo (frente social, profundidad de balcon, etc.).
"""
import math

DXF = r"C:\Users\Administrator\Desktop\animacion edificio\Antigravity\kury_clean.dxf"
X0, X1 = 3890.0, 3950.0
Y0, Y1 = 330.0, 372.0

segs = []


def emit(etype, layer, xs, ys):
    if etype == "LINE":
        if len(xs) >= 2 and len(ys) >= 2:
            pts = [(xs[0], ys[0]), (xs[1], ys[1])]
        else:
            return
    elif etype == "LWPOLYLINE":
        pts = list(zip(xs, ys))
        if len(pts) < 2:
            return
    else:
        return
    if all(X0 <= p[0] <= X1 and Y0 <= p[1] <= Y1 for p in pts):
        segs.append((layer, pts))


with open(DXF, "r", encoding="utf-8", errors="replace") as f:
    pend = None
    etype = None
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
            if etype:
                emit(etype, layer, xs, ys)
            etype, layer, xs, ys = val, "0", [], []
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
    if etype:
        emit(etype, layer, xs, ys)

print("segmentos en la region:", len(segs))

rows = []
for layer, pts in segs:
    for a, b in zip(pts[:-1], pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 0.8:
            continue
        ang = math.degrees(math.atan2(dy, dx)) % 180
        rows.append((L, ang, a, b, layer))

rows.sort(reverse=True)
print("\n--- 20 segmentos mas largos ---")
for L, ang, a, b, layer in rows[:20]:
    print("L=%7.3f  ang=%6.1f  (%9.3f,%8.3f)-(%9.3f,%8.3f)  %s" % (L, ang, a[0], a[1], b[0], b[1], layer))

horiz = [r for r in rows if r[1] < 1.5 or r[1] > 178.5]
vert = [r for r in rows if 88.5 < r[1] < 91.5]

print("\n--- horizontales mas largas (fachada / balcon) ---")
for L, ang, a, b, layer in horiz[:10]:
    print("  L=%7.3f m   y=%8.3f   x %8.3f .. %8.3f   %s" % (L, a[1], min(a[0], b[0]), max(a[0], b[0]), layer))

print("\n--- verticales mas largas (medianeras / laterales) ---")
for L, ang, a, b, layer in vert[:10]:
    print("  L=%7.3f m   x=%8.3f   y %8.3f .. %8.3f   %s" % (L, a[0], min(a[1], b[1]), max(a[1], b[1]), layer))

xs = [p[0] for _, pts in segs for p in pts]
ys = [p[1] for _, pts in segs for p in pts]
print("\nextension de la region: %.3f x %.3f m" % (max(xs) - min(xs), max(ys) - min(ys)))
