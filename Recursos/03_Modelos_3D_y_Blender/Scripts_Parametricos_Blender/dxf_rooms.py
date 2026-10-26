"""Segmenta los ambientes de la Unidad A a partir del DXF y mide sus areas.

ADVERTENCIA: NO VALIDADO. La segmentacion no cierra correctamente porque los muros
del DWG son entidades HATCH y el recorte no las captura. Sirve como base para
reintentar, pero sus resultados actuales NO son utilizables.

Metodo: rasteriza los muros, cierra los huecos de puertas con un cierre morfologico
y etiqueta los recintos por componentes conexas.
"""
import math
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DXF = r"C:\Users\Administrator\Desktop\animacion edificio\Antigravity\kury_clean.dxf"
X0, X1 = 3904.0, 3924.0
Y0, Y1 = 336.0, 360.0
PPM = 20  # pixeles por metro

# capas que definen recintos (muros, tabiques, aberturas, carpinterias)
EXCLUDE = ("equip", "sanit", "texto", "dim", "cotas", "eje", "veget", "area",
           "superficie", "maquina", "cabina", "varios", "mobiliario", "hatch horm")


def is_wall(layer):
    low = layer.lower()
    return not any(k in low for k in EXCLUDE)

segs = []


def emit(t, layer, xs, ys):
    if t == "LINE" and len(xs) >= 2 and len(ys) >= 2:
        pts = [(xs[0], ys[0]), (xs[1], ys[1])]
    elif t == "LWPOLYLINE" and len(xs) >= 2:
        pts = list(zip(xs, ys))
    elif t == "HATCH" and len(xs) >= 3 and len(ys) >= 3:
        # los muros del DWG son HATCH: se toma su contorno como polilÃ­nea cerrada
        pts = list(zip(xs, ys))
        pts.append(pts[0])
    else:
        return
    if not all(X0 - 1 <= p[0] <= X1 + 1 and Y0 - 1 <= p[1] <= Y1 + 1 for p in pts):
        return
    if is_wall(layer):
        segs.append(pts)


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

print("segmentos de muro en la region:", len(segs))

W = int((X1 - X0) * PPM)
H = int((Y1 - Y0) * PPM)
img = Image.new("L", (W, H), 0)
dr = ImageDraw.Draw(img)


def T(p):
    return ((p[0] - X0) * PPM, (Y1 - p[1]) * PPM)


for pts in segs:
    pp = [T(p) for p in pts]
    if len(pp) >= 2:
        dr.line(pp, fill=255, width=2)

walls = img.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
arr = np.array(walls) > 127
free = ~arr

# etiquetado por BFS
Hh, Ww = free.shape
labels = np.zeros((Hh, Ww), dtype=np.int32)
cur = 0
areas = []
for sy in range(Hh):
    for sx in range(Ww):
        if free[sy, sx] and labels[sy, sx] == 0:
            cur += 1
            q = deque([(sy, sx)])
            labels[sy, sx] = cur
            n = 0
            minx = maxx = sx
            miny = maxy = sy
            while q:
                y, x = q.popleft()
                n += 1
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < Hh and 0 <= nx < Ww and free[ny, nx] and labels[ny, nx] == 0:
                        labels[ny, nx] = cur
                        q.append((ny, nx))
            areas.append((n / (PPM * PPM), (minx, maxx, miny, maxy), cur))

areas.sort(reverse=True)
print("\nrecintos detectados:", len(areas))
print("%8s  %-10s %-10s %-22s" % ("area m2", "ancho m", "fondo m", "centro (x,y) m"))
for a, (minx, maxx, miny, maxy), lab in areas[:16]:
    if a < 1.0:
        continue
    w = (maxx - minx + 1) / PPM
    h = (maxy - miny + 1) / PPM
    cx = X0 + (minx + maxx) / 2 / PPM
    cy = Y1 - (miny + maxy) / 2 / PPM
    print("%8.2f  %8.2f   %8.2f   (%.2f, %.2f)" % (a, w, h, cx, cy))

total = sum(a for a, _, _ in areas if a >= 1.0)
print("\nsuma de recintos >= 1 m2: %.2f m2" % total)

# guardar imagen de etiquetas para inspeccion
pal = np.zeros((Hh, Ww, 3), dtype=np.uint8)
rng = np.random.default_rng(7)
cols = rng.integers(40, 255, size=(cur + 2, 3))
lab_ok = labels >= 0
pal[lab_ok] = cols[labels[lab_ok]]
pal[arr] = (0, 0, 0)
Image.fromarray(pal).resize((W * 2, H * 2), Image.NEAREST).save(
    r"D:\Proyecto Deepseek Torre Edmon\relevamiento\dxf_recintos.png")
print("imagen guardada: dxf_recintos.png")

