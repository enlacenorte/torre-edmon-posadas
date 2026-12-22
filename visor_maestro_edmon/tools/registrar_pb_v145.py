import numpy as np, cv2, itertools
from PIL import Image
OUTD = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa"
cro = np.load(OUTD + r"\pb_mask.npy").astype(np.uint8) * 255
mod = np.array(Image.open(OUTD + r"\modelo_mask_pb.png").convert("L")) < 128
SC, X0, X1, Y0, Y1 = 40, 4.0, 42.0, 0.0, 22.0
Hm, Wm = mod.shape
ys, xs = np.mgrid[0:Hm, 0:Wm]
X = X0 + xs / SC; Y = Y1 - ys / SC
roi = (X > 7) & (X < 25) & (Y > 3.2) & (Y < 15)
modd = cv2.dilate(mod.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
def score(s, ox, oy, sy):
    px = 702 + (20.065 + ox - X) * s; py = 535 + (Y - 8.979 + oy) * sy
    cw = cv2.remap(cro, px.astype(np.float32), py.astype(np.float32), cv2.INTER_NEAREST, borderValue=0) > 0
    a = (cw & roi); b = (mod & roi)
    inter = (a & modd).sum() + (b & (cv2.dilate(cw.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)).sum()
    return inter / max(1, a.sum() + b.sum())
best = (0, None)
for s in np.arange(31.5, 34.6, 0.3):
    for sy in np.arange(31.5, 34.6, 0.3):
        for ox in np.arange(-0.4, 0.41, 0.1):
            for oy in np.arange(-0.4, 0.41, 0.1):
                sc = score(s, ox, oy, sy)
                if sc > best[0]: best = (sc, (round(s, 2), round(ox, 2), round(oy, 2), round(sy, 2)))
print(best)
