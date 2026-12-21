import cv2, numpy as np
b = r'c:\Proyecto Antigravity Edmon\_ground\V135_croquis_preview'
PXM = 300.0 / 0.0254 / 75.0
XS, YS = 3248.0, 2477.5
def xy2px(X, Y):
    return XS - Y * PXM, YS - (X - 14.455) * PXM
T = cv2.imread(r'C:\Proyecto Antigravity Edmon\_ground\V109\croquis_digitalizados\png_300dpi\PLANTA TIPO SIN PISO_300dpi.png', 0)
P = cv2.imread(b + r'\p2do_300.png', 0)
cores = {'escalera': (14.85, 19.83, 4.20, 6.74), 'asc_serv': (10.66, 12.94, 4.21, 6.74), 'asc_A': (18.98, 21.15, 7.89, 10.07), 'asc_B': (7.75, 9.92, 7.89, 10.07)}
for k, (x0, x1, y0, y1) in cores.items():
    pxa, pya = xy2px(x0, y0); pxb, pyb = xy2px(x1, y1)
    xa, xb = int(min(pxa, pxb)) - 30, int(max(pxa, pxb)) + 30
    ya, yb = int(min(pya, pyb)) - 30, int(max(pya, pyb)) + 30
    tpl = T[ya:yb, xa:xb]
    # restrict search to broad window
    res = cv2.matchTemplate(P, tpl, cv2.TM_CCOEFF_NORMED)
    mn, mx, mnl, mxl = cv2.minMaxLoc(res)
    print(k, 'tpl', tpl.shape, 'best', round(mx, 3), 'at', mxl, 'offset(dx,dy)=', (mxl[0] - xa, mxl[1] - ya))
