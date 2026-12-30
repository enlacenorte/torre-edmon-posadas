import numpy as np, cv2
from PIL import Image
OUTD = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa"
cro = np.load(OUTD + r"\pb_mask.npy").astype(np.uint8) * 255
mod = np.array(Image.open(OUTD + r"\modelo_mask_pb.png").convert("L")) < 128
SC, X0, X1, Y0, Y1 = 40, 4.0, 42.0, 0.0, 22.0
# submuestreo x2 para velocidad, ROI del nucleo/hall
step = 2
sub = mod[::step, ::step]; Hm, Wm = sub.shape
ys, xs = np.mgrid[0:Hm, 0:Wm]
X = X0 + xs * step / SC; Y = Y1 - ys * step / SC
roi = (X > 7) & (X < 25) & (Y > 3.2) & (Y < 15)
modd = cv2.dilate(sub.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
def score(s, sy, ox, oy):
    px = 702 + (20.065 + ox - X) * s; py = 535 + (Y - 8.979 + oy) * sy
    cw = cv2.remap(cro, px.astype(np.float32), py.astype(np.float32), cv2.INTER_NEAREST, borderValue=0) > 0
    cwd = cv2.dilate(cw.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    a = cw & roi; b = sub & roi
    return ((a & modd).sum() + (b & cwd).sum()) / max(1, a.sum() + b.sum())
best = (0, None)
for s in (32.0, 32.4, 32.78, 33.2, 33.6):
    for sy in (32.0, 32.4, 32.78, 33.2, 33.6):
        for ox in np.arange(-0.4, 0.41, 0.1):
            for oy in np.arange(-0.4, 0.41, 0.1):
                v = score(s, sy, ox, oy)
                if v > best[0]: best = (v, (s, sy, round(ox, 2), round(oy, 2)))
print(best)
