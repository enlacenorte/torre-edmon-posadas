import cv2, numpy as np, json
b = r'c:\Proyecto Antigravity Edmon\_ground\V135_croquis_preview'
def green(path):
    im = cv2.imread(path)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (45, 150, 120), (80, 255, 255))
    return im, m
def orange(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv, (5, 150, 150), (22, 255, 255))
tim, tg = green(r'C:\Proyecto Antigravity Edmon\_ground\V109\croquis_digitalizados\png_300dpi\PLANTA TIPO SIN PISO_300dpi.png')
pim, pg = green(b + r'\p2do_300.png')
print('tipo green px', int(tg.sum() / 255), 'p2do green px', int(pg.sum() / 255), tim.shape, pim.shape)
# phase correlation on green masks (same scale assumption)
f1 = np.float32(tg); f2 = np.float32(pg)
(dx, dy), resp = cv2.phaseCorrelate(f1, f2)
print('phase shift tipo->p2do', dx, dy, resp)
# refine with matchTemplate on big component bboxes
def comps(m, minarea=4000):
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    return sorted([tuple(st[i][:4]) + (int(st[i][4]),) for i in range(1, n) if st[i][4] > minarea], key=lambda r: -r[4])[:12]
print('tipo comps', comps(tg)); print('p2do comps', comps(pg))
