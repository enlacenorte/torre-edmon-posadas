import numpy as np, cv2
from PIL import Image
OUTD = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa"
cro = np.load(OUTD + r"\pb_mask.npy")            # 1 = negro del croquis (200 dpi, recorte 20,60..560,340)
mod = np.array(Image.open(OUTD + r"\modelo_mask_pb.png").convert("L")) < 128
SC, X0, X1, Y0, Y1 = 40, 4.0, 42.0, 0.0, 22.0
s = 32.78
Hm, Wm = mod.shape
ys, xs = np.mgrid[0:Hm, 0:Wm]
X = X0 + xs / SC; Y = Y1 - ys / SC
px = 702 + (20.065 + 0.1 - X) * 32.0; py = 535 + (Y - 8.979 + 0.1) * 33.2
mapx = px.astype(np.float32); mapy = py.astype(np.float32)
cw = cv2.remap(cro.astype(np.uint8) * 255, mapx, mapy, cv2.INTER_NEAREST, borderValue=0) > 0
cw = cv2.dilate(cw.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
img = np.full((Hm, Wm, 3), 255, np.uint8)
img[mod & cw] = (0, 0, 0)
img[cw & ~mod] = (230, 40, 40)      # rojo: pared del croquis que el modelo no tiene
img[mod & ~cw] = (60, 90, 230)      # azul: pared del modelo que el croquis no tiene
# grilla cada 1 m con etiquetas cada 5
for x in range(int(X0), int(X1) + 1):
    u = int((x - X0) * SC); img[:, u:u + 1] = np.minimum(img[:, u:u + 1], 215 if x % 5 else 150)
for y in range(int(Y0), int(Y1) + 1):
    v = int((Y1 - y) * SC); img[v:v + 1, :] = np.minimum(img[v:v + 1, :], 215 if y % 5 else 150)
crop = img[int((Y1 - 17) * SC):int((Y1 - 3) * SC), int((5 - X0) * SC):int((40 - X0) * SC)]
for x in range(5, 41, 5): cv2.putText(crop, str(x), (int((x - 5) * SC) + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
for y in range(3, 18, 2): cv2.putText(crop, str(y), (2, int((17 - y) * SC) - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
Image.fromarray(crop).save(OUTD + r"\diff_pb.png")
print("ok", crop.shape, "rojo", int((cw & ~mod).sum()), "azul", int((mod & ~cw).sum()))

