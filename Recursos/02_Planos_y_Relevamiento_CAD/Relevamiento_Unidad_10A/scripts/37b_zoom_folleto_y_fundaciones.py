import os
import fitz
from PIL import Image, ImageDraw

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
folleto_dir = None
for root, dirs, files in os.walk(r"c:\Proyecto Antigravity Edmon"):
    if any(f.startswith("01_ref_") or f.startswith("18_ref_") for f in files):
        folleto_dir = root
        break

print("Found folleto_dir:", folleto_dir)
all_files = sorted([f for f in os.listdir(folleto_dir) if f.endswith(".png") or f.endswith(".jpg")])
print("Files count:", len(all_files))

ext_selected = [f for f in all_files if any(f.startswith(p) for p in ("01_", "02_", "03_", "04_", "05_", "06_", "09_", "11_", "24_"))]
sheet_ext = Image.new("RGB", (1200, 900), (18, 18, 18))
draw_ext = ImageDraw.Draw(sheet_ext)
for idx, fname in enumerate(ext_selected[:9]):
    im = Image.open(os.path.join(folleto_dir, fname)).convert("RGB")
    im.thumbnail((380, 270))
    x = (idx % 3) * 400 + 10
    y = (idx // 3) * 300 + 25
    sheet_ext.paste(im, (x, y))
    draw_ext.text((x, y - 18), fname[:38], fill=(255, 220, 100))

sheet_ext.save(os.path.join(OUT_DIR, "zoom_folleto_exteriores_01_15.jpg"), quality=65)
print("Saved zoom_folleto_exteriores_01_15.jpg:", os.path.getsize(os.path.join(OUT_DIR, "zoom_folleto_exteriores_01_15.jpg")))

# 3. Render Figures 1, 2, 3, 5a/5b and page 13 of Informe Fundaciones
pdf_fund = r"c:\Proyecto Antigravity Edmon\Recursos\05_Documentacion_Legal_y_Folletos\Estudios_de_Suelo_e_Informes_Geotecnicos\Informe Fundaciones Edif de calle Beato R. Gonzalez y Costanera - Posadas.pdf"
doc = fitz.open(pdf_fund)
sheet_fund = Image.new("RGB", (1200, 850), (255, 255, 255))
draw_fund = ImageDraw.Draw(sheet_fund)
pages_to_render = [1, 2, 7, 8, 12] # 0-indexed: p2, p3, p8, p9, p13
for idx, pno in enumerate(pages_to_render):
    pix = doc[pno].get_pixmap(dpi=110)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    im.thumbnail((380, 400))
    x = (idx % 3) * 400 + 10
    y = (idx // 3) * 420 + 20
    sheet_fund.paste(im, (x, y))
    draw_fund.text((x, y - 16), f"Informe Fundaciones P.{pno+1}", fill=(180, 0, 0))

sheet_fund.save(os.path.join(OUT_DIR, "zoom_informe_fundaciones_figuras.jpg"), quality=65)
print("Saved zoom_informe_fundaciones_figuras.jpg:", os.path.getsize(os.path.join(OUT_DIR, "zoom_informe_fundaciones_figuras.jpg")))
