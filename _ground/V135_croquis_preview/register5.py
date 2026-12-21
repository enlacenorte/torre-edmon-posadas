import cv2, numpy as np, json
b = r'c:\Proyecto Antigravity Edmon\_ground\V135_croquis_preview'
PXM = 300.0 / 0.0254 / 75.0
XS, YS = 3248.0, 2477.5
src = np.array([(2156, 1601), (2156, 2686), (1632, 3161)], float)   # tipo px
dst = np.array([(1988, 1688), (1975, 2747), (1473, 3208)], float)   # p2do px
# fit dst = s*src + t (no rotation)
A = []; B = []
for (sx, sy), (dx, dy) in zip(src, dst):
    A.append([sx, 1, 0]); B.append(dx)
    A.append([sy, 0, 1]); B.append(dy)
sol, res, *_ = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)
s, tx, ty = sol
print('scale', s, 'tx', tx, 'ty', ty, 'resid', res)
# p2do px -> meters: first map back to tipo px
def p2m(px, py):
    tx_ = (px - tx) / s; ty_ = (py - ty) / s
    X = 14.455 + (YS - ty_) / PXM
    Y = (XS - tx_) / PXM
    return X, Y
def m2p(X, Y):
    tx_ = XS - Y * PXM; ty_ = YS - (X - 14.455) * PXM
    return s * tx_ + tx, s * ty_ + ty
json.dump({'s': s, 'tx': tx, 'ty': ty, 'PXM': PXM, 'XS': XS, 'YS': YS}, open(b + r'\p2do_registration.json', 'w'))
im = cv2.imread(b + r'\p2do_300.png')
cores = {'escalera': (14.846, 19.83, 4.197, 6.744), 'asc_serv': (10.655, 12.941, 4.21, 6.744), 'asc_A': (18.979, 21.151, 7.893, 10.065), 'asc_B': (7.753, 9.924, 7.893, 10.065)}
for k, (x0, x1, y0, y1) in cores.items():
    a = m2p(x0, y0); c = m2p(x1, y1)
    cv2.rectangle(im, (int(a[0]), int(a[1])), (int(c[0]), int(c[1])), (0, 0, 255), 4)
# envelope x 0.56..28.35 y 0..17.3 and glazing y 14.38
for (x0, x1, y0, y1, col) in [(0.56, 28.35, 0.0, 14.38, (255, 0, 0)), (0.56, 28.35, 14.38, 17.3, (0, 160, 0))]:
    a = m2p(x0, y0); c = m2p(x1, y1)
    cv2.rectangle(im, (int(a[0]), int(a[1])), (int(c[0]), int(c[1])), col, 3)
r = cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE)
r = cv2.resize(r, None, fx=0.5, fy=0.5)
cv2.imwrite(b + r'\p2do_overlay_check.png', r)
