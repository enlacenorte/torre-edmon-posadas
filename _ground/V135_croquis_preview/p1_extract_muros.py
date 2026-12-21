#!/usr/bin/env python3
"""p1_extract_muros.py - extrae muros del croquis PLANTA 2DO PISO.pdf (P1) como rectangulos en metros locales.
Registro: _ground/V135_croquis_preview/p2do_registration.json (escala 0,974 vs PLANTA TIPO)."""
import cv2, json, numpy as np
from pathlib import Path

B = Path(r"C:\Proyecto Antigravity Edmon\_ground\V135_croquis_preview")
OUT = Path(r"C:\Proyecto Antigravity Edmon\visor_maestro_edmon\canon\muros_p1_2do_piso.json")
reg = json.loads((B / "p2do_registration.json").read_text())
s, tx, ty, PXM, XS, YS = reg["s"], reg["tx"], reg["ty"], reg["PXM"], reg["XS"], reg["YS"]

def p2m(px, py):
    a = (px - tx) / s; b = (py - ty) / s
    return 14.455 + (YS - b) / PXM, (XS - a) / PXM

im = cv2.imread(str(B / "p2do_300.png"))
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
orange = cv2.inRange(hsv, (4, 120, 140), (24, 255, 255))
red = cv2.bitwise_or(cv2.inRange(hsv, (0, 200, 170), (3, 255, 255)), cv2.inRange(hsv, (176, 200, 170), (180, 255, 255)))
green = cv2.inRange(hsv, (40, 100, 90), (85, 255, 255))
mask = cv2.bitwise_or(orange, cv2.dilate(red, np.ones((5, 5), np.uint8)))
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
# los nucleos (hueco, con puertas S) y columnas los construye el builder: excluirlos de la mascara de muros
def m2p(X, Y):
    a = XS - Y * PXM; b = YS - (X - 14.455) * PXM
    return s * a + tx, s * b + ty
for (xa, xb, ya, yb) in [(18.979, 21.151, 7.893, 10.065), (7.753, 9.924, 7.893, 10.065), (10.655, 12.941, 4.21, 6.744), (14.846, 19.83, 4.197, 6.744)]:
    p1 = m2p(xa - 0.02, ya - 0.02); p2 = m2p(xb + 0.02, yb + 0.02)
    mask[int(min(p1[1], p2[1])):int(max(p1[1], p2[1])), int(min(p1[0], p2[0])):int(max(p1[0], p2[0]))] = 0

# recorte al sobre de la torre (X 0.40..28.50, Y -0.10..14.60) en px
corners = []
for X, Y in [(0.40, -0.10), (28.50, 14.60)]:
    a = XS - Y * PXM; b = YS - (X - 14.455) * PXM
    corners.append((s * a + tx, s * b + ty))
x0p, x1p = sorted([corners[0][0], corners[1][0]]); y0p, y1p = sorted([corners[0][1], corners[1][1]])
env = np.zeros_like(mask); env[int(y0p):int(y1p), int(x0p):int(x1p)] = 255
mask = cv2.bitwise_and(mask, env)

CELL = 5
H, W = mask.shape
gh, gw = H // CELL, W // CELL
grid = cv2.resize(mask, (gw, gh), interpolation=cv2.INTER_AREA) > 100
# elimina ruido
n, lab, st, _ = cv2.connectedComponentsWithStats(grid.astype(np.uint8), connectivity=8)
for i in range(1, n):
    if st[i][4] < 6:
        grid[lab == i] = False

# rectangulos por barrido de filas con fusion vertical
rects = []; active = {}
for r in range(gh + 1):
    runs = []
    if r < gh:
        row = grid[r]; c = 0
        while c < gw:
            if row[c]:
                c0 = c
                while c < gw and row[c]: c += 1
                runs.append((c0, c))
            else:
                c += 1
    new_active = {}
    for (c0, c1) in runs:
        if (c0, c1) in active:
            new_active[(c0, c1)] = active[(c0, c1)]
        else:
            new_active[(c0, c1)] = r
    for key, r0 in active.items():
        if key not in new_active:
            rects.append((key[0], key[1], r0, r))
    active = new_active

out = []
for c0, c1, r0, r1 in rects:
    pxa, pxb = c0 * CELL, c1 * CELL; pya, pyb = r0 * CELL, r1 * CELL
    X0, Y0 = p2m(pxa, pya); X1, Y1 = p2m(pxb, pyb)
    xa, xb = sorted([X0, X1]); ya, yb = sorted([Y0, Y1])
    if (xb - xa) * (yb - ya) < 0.004:
        continue
    out.append([round(xa, 3), round(xb, 3), round(ya, 3), round(yb, 3)])
OUT.write_text(json.dumps({
    "id": "MUROS_P1_2DO_PISO", "origen": "PLANTA 2DO PISO.pdf (croquis 21/12/2026)", "unidad": "m locales torre (X oeste->este, Y sur->norte)",
    "metodo": "mascara HSV naranja/rojo/verde + barrido de rectangulos (celda 5px@300dpi)", "registro_escala": s,
    "cantidad": len(out), "rects": out}, indent=0))
print("rects", len(out), "->", OUT)

# QA overlay
qa = im.copy()
for xa, xb, ya, yb in out:
    a = (XS - yb * PXM, YS - (xb - 14.455) * PXM); b = (XS - ya * PXM, YS - (xa - 14.455) * PXM)
    p1 = (int(s * a[0] + tx), int(s * a[1] + ty)); p2 = (int(s * b[0] + tx), int(s * b[1] + ty))
    cv2.rectangle(qa, p1, p2, (255, 0, 255), 2)
qa = cv2.resize(cv2.rotate(qa, cv2.ROTATE_90_CLOCKWISE), None, fx=0.5, fy=0.5)
cv2.imwrite(str(B / "p2do_muros_qa.png"), qa)
