"""Extrae las paredes (negro) del croquis PLANTA BAJA y las registra contra el modelo usando los 3 nucleos de ascensor como anclas.
Salida: canon/muros_pb_croquis_v145.json y capturas_qa/pb_registro.png"""
import json, numpy as np, cv2, pymupdf
PDF = r"C:\Torre_Edmon_Studio\Croquis nuevo\PLANTA BAJA.pdf"
DPI = 200
d = pymupdf.open(PDF)[0]
pm = d.get_pixmap(dpi=DPI, clip=pymupdf.Rect(20, 60, 560, 340))
img = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.h, pm.w, pm.n)[:, :, :3]
cv2.imwrite(r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa\pb_full200.png", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
mask = (gray < 55).astype(np.uint8)
# limpiar ruido
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(mask, 8)
comp = sorted([(st[i, cv2.CC_STAT_AREA], i, tuple(st[i, :4])) for i in range(1, n)], reverse=True)[:25]
for a, i, b in comp: print(a, i, b)
np.save(r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa\pb_mask.npy", mask)
print(img.shape)
