import os
import fitz
from PIL import Image

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
pdf_fund = r"c:\Proyecto Antigravity Edmon\Recursos\05_Documentacion_Legal_y_Folletos\Estudios_de_Suelo_e_Informes_Geotecnicos\Informe Fundaciones Edif de calle Beato R. Gonzalez y Costanera - Posadas.pdf"
doc = fitz.open(pdf_fund)

# Page 2 (index 1) has Fig 1 and Fig 2 (cross section of building on barranca)
pix2 = doc[1].get_pixmap(dpi=160)
im2 = Image.frombytes("RGB", [pix2.width, pix2.height], pix2.samples)
# Crop around the two figures
w2, h2 = im2.size
crop2 = im2.crop((int(w2*0.08), int(h2*0.20), int(w2*0.92), int(h2*0.92)))
crop2.thumbnail((950, 950))
crop2.save(os.path.join(OUT_DIR, "zoom_fundaciones_corte_barranca_fig1_fig2.jpg"), quality=65)

# Page 3 (index 2) has Fig 3 (topographic contour plan of site & barranca)
pix3 = doc[2].get_pixmap(dpi=180)
im3 = Image.frombytes("RGB", [pix3.width, pix3.height], pix3.samples)
w3, h3 = im3.size
crop3 = im3.crop((int(w3*0.10), int(h3*0.18), int(w3*0.90), int(h3*0.72)))
crop3.thumbnail((950, 950))
crop3.save(os.path.join(OUT_DIR, "zoom_fundaciones_topografia_fig3.jpg"), quality=68)

# Compress zoom_folleto_exteriores_01_15.jpg under 55KB
im_ext = Image.open(os.path.join(OUT_DIR, "zoom_folleto_exteriores_01_15.jpg"))
im_ext.thumbnail((960, 720))
im_ext.save(os.path.join(OUT_DIR, "zoom_folleto_exteriores_small.jpg"), quality=55)

for fn in ("zoom_fundaciones_corte_barranca_fig1_fig2.jpg", "zoom_fundaciones_topografia_fig3.jpg", "zoom_folleto_exteriores_small.jpg"):
    print(fn, os.path.getsize(os.path.join(OUT_DIR, fn)))
