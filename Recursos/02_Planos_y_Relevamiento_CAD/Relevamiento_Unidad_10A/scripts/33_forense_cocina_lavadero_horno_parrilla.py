import os
import json
import ezdxf
import fitz
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REC = Path(r"c:\Proyecto Antigravity Edmon\Recursos")
OUT_ART = Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
DXF_PATH = REC / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "kury_clean.dxf"
PDF_A05 = REC / "02_Planos_y_Relevamiento_CAD" / "Planos_Kuri_Oficiales_PDF" / "PLANTA_TIPO_OFICIAL_A05.pdf"

def get_font(size, bold=False):
    for name in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        p = Path(r"C:\Windows\Fonts") / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

# 1. Create visual comparison sheet of Kitchen + Lavadero + Horno + Salida Independiente a Balcón + Parrilla
foll_dir = REC / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto"
kuri_int = REC / "04_Fotografia_Dron_y_Renders" / "Renders_Oficiales_Kuri_UltraHD" / "Interiores"
res_dir = Path(r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos")

# Render high-res crop of A-05 PDF around Kitchen + Lavadero + Parrilla (both Unidad A and B)
doc = fitz.open(str(PDF_A05))
page = doc[0]
pix = page.get_pixmap(dpi=300)
img_a05_full = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
W, H = img_a05_full.size
# In A-05, bottom half is Social + Kitchen + Lavadero + Balcon con Parrilla
# Let's crop the center-bottom region containing Kitchen A, Lavadero A, Parrilla A, Parrilla B, Lavadero B, Kitchen B
crop_a05_cocina = img_a05_full.crop((int(W * 0.22), int(H * 0.42), int(W * 0.78), int(H * 0.90)))
crop_a05_cocina.thumbnail((900, 900), Image.Resampling.LANCZOS)
crop_a05_cocina.save(OUT_ART / "zoom_a05_cocina_lavadero_parrilla.jpg", "JPEG", quality=78)

# Also crop colored brochure plan (01_ref_fachada_general_barranca_costanera.png) around Kitchen + Lavadero + Parrilla
img_col = Image.open(foll_dir / "01_ref_fachada_general_barranca_costanera.png").convert("RGB")
Wc, Hc = img_col.size
crop_col_cocina = img_col.crop((int(Wc * 0.18), int(Hc * 0.35), int(Wc * 0.82), int(Hc * 0.96)))
crop_col_cocina.thumbnail((900, 900), Image.Resampling.LANCZOS)
crop_col_cocina.save(OUT_ART / "zoom_folleto_cocina_lavadero_parrilla.jpg", "JPEG", quality=78)

# Create comparison sheet of:
# - Our render 17_render_unidad10a_cocina_integrada_isla_calacatta.png
# - Folleto 16, 17, 18, 19
# - Kuri Int 01, 02, 03, 04
panels = [
    ("RENDER 17 ACTUAL (CON ERRORES)", res_dir / "17_render_unidad10a_cocina_integrada_isla_calacatta.png"),
    ("FOLLETO 17: Living y Cocina c/Isla", foll_dir / "17_ref_interior_living_y_cocina_isla_marmol.png"),
    ("FOLLETO 18: Isla, Anafe, Horno y Lavadero", foll_dir / "18_ref_interior_cocina_isla_anafe_y_banquetas.png"),
    ("FOLLETO 19: Perspectiva Cocina -> Salida a Balcón/Parrilla", foll_dir / "19_ref_interior_cocina_perspectiva_balcon_rio.png"),
    ("KURI INT 01: Cocina + Columna Horno + Puerta Lavadero", kuri_int / "Int Kuri 01.png"),
    ("KURI INT 02: Cocina + Salida Indep. Balcón + Parrilla", kuri_int / "Int Kuri 02.png"),
    ("KURI INT 03: Vista Isla -> Comedor -> Ventanal Lateral", kuri_int / "Int Kuri 03.png"),
    ("KURI INT 04: Vista Balcón Parrilla + Puerta Cocina", kuri_int / "Int Kuri 04.png"),
    ("KURI INT 07: Detalle Cocina / Lavadero / Balcón", kuri_int / "Int Kuri 07.png"),
]

sheet = Image.new("RGB", (1350, 960), (16, 20, 28))
draw = ImageDraw.Draw(sheet)
f_lbl = get_font(14, True)

for idx, (title, p) in enumerate(panels):
    r = idx // 3
    c = idx % 3
    x0 = 15 + c * 445
    y0 = 15 + r * 315
    if p.exists():
        im = Image.open(p).convert("RGB")
        im.thumbnail((430, 270), Image.Resampling.LANCZOS)
        sheet.paste(im, (x0, y0 + 28))
    color = (255, 110, 110) if idx == 0 else (255, 220, 110)
    draw.text((x0, y0 + 4), title, fill=color, font=f_lbl)

sheet.save(OUT_ART / "sheet_audit_cocina_kuri_vs_render17.jpg", "JPEG", quality=72)
print("Saved visual sheets:",
      os.path.getsize(OUT_ART / "zoom_a05_cocina_lavadero_parrilla.jpg"),
      os.path.getsize(OUT_ART / "zoom_folleto_cocina_lavadero_parrilla.jpg"),
      os.path.getsize(OUT_ART / "sheet_audit_cocina_kuri_vs_render17.jpg"))

# 2. Extract exact DXF geometry in the Kitchen + Lavadero + Parrilla zone of Unidad A (X: 3915..3923, Y: 1363..1374)
# Wait! Let's check what Y range the 3900 floor plan is in kury_clean.dxf!
dxf = ezdxf.readfile(str(DXF_PATH))
msp = dxf.modelspace()

inserts_kitchen = []
for e in msp.query("INSERT"):
    ip = e.dxf.insert
    # Check both Y around 340..365 and Y around 1360..1385
    if 3907 <= ip.x <= 3937:
        inserts_kitchen.append({
            "name": e.dxf.name,
            "layer": e.dxf.layer,
            "x": round(ip.x, 3),
            "y": round(ip.y, 3),
            "xscale": round(getattr(e.dxf, "xscale", 1.0), 3),
            "yscale": round(getattr(e.dxf, "yscale", 1.0), 3),
            "rotation": round(getattr(e.dxf, "rotation", 0.0), 1),
        })

print(f"Total inserts in X=3907..3937: {len(inserts_kitchen)}")
with open(OUT_ART / "dxf_inserts_3900.json", "w", encoding="utf-8") as f:
    json.dump(inserts_kitchen, f, ensure_ascii=False, indent=2)
