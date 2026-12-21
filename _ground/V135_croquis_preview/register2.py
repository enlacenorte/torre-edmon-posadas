import cv2, numpy as np
b = r'c:\Proyecto Antigravity Edmon\_ground\V135_croquis_preview'
def masks(path):
    im = cv2.imread(path); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    g = cv2.inRange(hsv, (40, 120, 100), (85, 255, 255))
    o = cv2.inRange(hsv, (5, 140, 140), (22, 255, 255))
    return im, g, o
def bbox(m, minarea=300):
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    keep = [i for i in range(1, n) if st[i][4] >= minarea]
    xs0 = min(st[i][0] for i in keep); ys0 = min(st[i][1] for i in keep)
    xs1 = max(st[i][0] + st[i][2] for i in keep); ys1 = max(st[i][1] + st[i][3] for i in keep)
    return xs0, ys0, xs1, ys1
T = r'C:\Proyecto Antigravity Edmon\_ground\V109\croquis_digitalizados\png_300dpi\PLANTA TIPO SIN PISO_300dpi.png'
for name, p in (('tipo', T), ('p2do', b + r'\p2do_300.png')):
    im, g, o = masks(p)
    print(name, 'green bbox', bbox(g), 'orange bbox', bbox(o), 'orange px', int(o.sum() / 255))
    # exterior green columns: components of square-ish size
    n, lab, st, cen = cv2.connectedComponentsWithStats(g)
    sq = [tuple(map(int, st[i][:4])) for i in range(1, n) if 1500 < st[i][4] < 9000 and 0.5 < st[i][2] / st[i][3] < 2.0]
    print(name, 'n square-ish green', len(sq))
    print(sorted(sq)[:40])
