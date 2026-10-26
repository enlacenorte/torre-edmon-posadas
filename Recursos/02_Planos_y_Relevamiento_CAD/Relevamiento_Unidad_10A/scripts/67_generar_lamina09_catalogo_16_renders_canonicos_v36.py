import os
from PIL import Image, ImageDraw, ImageFont

RENDERS_DIR = r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos\Renders_Canonicos_V36_Kimi31"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
LAMINAS_DIR = r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos"
OBSIDIAN_DIR = r"C:\Boveda Obsidian\Boveda Obsidian\01 - Proyectos\Torre Edmon Posadas"

def get_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

ITEMS = [
    ("01_fachada_entrada_edificio.jpg", "01. FACHADA DE ENTRADA (CALLE EN PENDIENTE 11%)", "Escalinata + Rampa Izq. · Acceso Vehicular Cota Inf. · Lindero Sur 1/3 Ancho · PB Doble Altura"),
    ("02_hall_entrada_y_ascensores.jpg", "02. HALL DE ENTRADA DOBLE ALTURA Y ASCENSORES", "H = 5,50 m · Piedra Misionera + Nogal Canaletto · 2 Ascensores Inox · Visual a Jardín"),
    ("03_area_social_departamento.jpg", "03. ÁREA SOCIAL INTEGRADA (13,60 × 6,18 m)", "Living + Comedor + Cocina · Ventanales Norte + Lateral · Lente 24 mm · Vista Río Paraná"),
    ("04a_vista_balcon_hacia_el_rio.jpg", "04a. VISTA DE BALCÓN HACIA EL RÍO PARANÁ", "Balcón 12,24 × 2,78 m (34 m²) · Cota +46 m · Costanera, Anfiteatro y Puente Internacional"),
    ("04b_vista_balcon_hacia_la_parrilla.jpg", "04b. VISTA DE BALCÓN HACIA LA PARRILLA GOURMET", "Parrilla Acero Inox / Dekton en Medianera Sur · Mesa Exterior 8 Pers. · Cero Obstáculo Norte"),
    ("05_vista_cocina_e_isla_calacatta.jpg", "05. COCINA GOURMET E ISLA CALACATTA (4 BANQUETAS)", "Alacena Nogal Punta a Punta (Sin Huecos) · Isla Cascada Calacatta · 4 Banquetas Desayunador"),
    ("06_vista_frontal_edificio_desde_anfiteatro.jpg", "06. VISTA DESDE EXPLANADA SUPERIOR ANFITEATRO", "Cono Street View · Lindero 3P a Izq. · Árbol Existente Junto a Medianera Sur · Gradas a Der."),
    ("07_vista_frontal_edificio_desde_costanera.jpg", "07. VISTA FRONTAL DESDE AV. COSTANERA POSADAS", "Damero Terracota/Crema · Bicisenda Verde · Boulevard Palmeras · Barranca Vegetada y Edmon"),
    ("08_vista_edificio_desde_embarcacion_rio.jpg", "08. VISTA DESDE EMBARCACIÓN EN EL RÍO PARANÁ", "Enfoque Teleobjetivo desde el Agua · Talud de Piedra Basáltica · Anfiteatro y Torre Edmon 15 Niveles"),
    ("09_vista_aerea_edificio_anfiteatro_costanera.jpg", "09. VISTA AÉREA DRONE (EDMON + ANFITEATRO + RÍO)", "Cota +120 m · Curva S de Costanera · Anfiteatro M. A. Ramírez · Puente San Roque González"),
    ("10_vista_aerea_terraza_piso14.jpg", "10. VISTA AÉREA DE LA TERRAZA ROOFTOP (PISO 14°)", "Coronamiento Cota +62 m · Piscina Infinita al Norte · Solárium · Gym Vidriado y S.U.M."),
    ("11_vista_desde_terraza_a_la_piscina.jpg", "11. VISTA DESDE TERRAZA A LA PISCINA INFINITA", "Borde Infinito Fundido con el Río Paraná (2,85 km) · Horizonte de Encarnación al Atardecer"),
    ("12_vista_desde_gym_hacia_terraza.jpg", "12. VISTA DESDE EL GYM DE TERRAZA (PISO 14°)", "Equipamiento Technogym Artis · Carpintería Abierta a Deck y Piscina Infinita · Vista Río"),
    ("13_vista_camastros_y_piscina.jpg", "13. VISTA DE CAMASTROS Y PISCINA INFINITA", "Loungers en Teca y Lino Belga al Ras del Agua · Reflejos Dorados · Baranda de Vidrio Laminado"),
    ("14_vista_sum_piso14.jpg", "14. VISTA DEL S.U.M. / QUINCHO SOCIAL EN PISO 14°", "Parrilla Gourmet + Isla Bar Calacatta + Mesa Nogal 12 Pers. · Expansión a Piscina Infinita"),
    ("15_vista_master_bedroom_departamento.jpg", "15. VISTA DE LA MASTER BEDROOM SUITE PRINCIPAL", "Suite 3,90 × 3,50 m · Cabecero Nogal Acanalado y Travertino · Balcón Privado al Río Paraná"),
]

# 1. Build Audit Sheet 3 (03, 04a, 14, 15) < 55 KB
audit3_items = [ITEMS[2], ITEMS[3], ITEMS[14], ITEMS[15]]
W_a, H_a = 800, 480
canvas_a = Image.new("RGB", (W_a, H_a), (18, 22, 28))
draw_a = ImageDraw.Draw(canvas_a)
f_a = get_font(13, True)
tw, th = 380, 212
for idx, (fn, title, sub) in enumerate(audit3_items):
    r = idx // 2
    c = idx % 2
    x = 12 + c * (tw + 14)
    y = 10 + r * (th + 24)
    p = os.path.join(RENDERS_DIR, fn)
    if os.path.exists(p):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        canvas_a.paste(im, (x, y + 18))
    draw_a.text((x, y), title[:44], fill=(240, 205, 120), font=f_a)

audit3_path = os.path.join(BRAIN_DIR, "v36_renders_audit_sheet_3.jpg")
canvas_a.save(audit3_path, "JPEG", quality=52, optimize=True)
print("Audit sheet 3 size:", os.path.getsize(audit3_path))

# 2. Build Master Catalog Plate 09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png (3200 x 2320)
W, H = 3200, 2320
plate = Image.new("RGB", (W, H), (14, 18, 24))
draw = ImageDraw.Draw(plate)

f_h1 = get_font(38, True)
f_h2 = get_font(20, False)
f_badge = get_font(18, True)
f_card_t = get_font(18, True)
f_card_s = get_font(14, False)

# Header bar
draw.rectangle([0, 0, W, 130], fill=(20, 26, 36))
draw.rectangle([0, 126, W, 130], fill=(212, 175, 55))
draw.text((48, 24), "TORRE EDMON POSADAS · LÁMINA 09: CATÁLOGO MAESTRO DE 16 RENDERS CANÓNICOS (V3.6)", fill=(245, 247, 250), font=f_h1)
draw.text((48, 76), "Dirección Arquitectónica y Prompts Maestros: Kimi K2.5 / 3.1 Multimodal · Fideicomiso Costa Posadas (PB Doble Altura + 13 Pisos Tipo + Piso 14° Terraza Rooftop)", fill=(185, 195, 210), font=f_h2)

# Right badge
draw.rounded_rectangle([W - 580, 28, W - 48, 102], radius=10, fill=(30, 42, 58), outline=(212, 175, 55), width=2)
draw.text((W - 555, 42), "AUDITORÍA V3.6 · 16 / 16 VISTAS VERIFICADAS", fill=(212, 175, 55), font=f_badge)
draw.text((W - 555, 70), "Morfología Real Costanera, Anfiteatro, Linderos e Interiores", fill=(220, 228, 238), font=f_card_s)

# 4x4 Grid
cols, rows = 4, 4
margin_x, margin_y = 44, 154
gap_x, gap_y = 28, 26
card_w = (W - 2 * margin_x - (cols - 1) * gap_x) // cols  # ~757
card_h = (H - margin_y - 70 - (rows - 1) * gap_y) // rows # ~504
img_h = card_h - 76

for idx, (fn, title, sub) in enumerate(ITEMS):
    r = idx // cols
    c = idx % cols
    x = margin_x + c * (card_w + gap_x)
    y = margin_y + r * (card_h + gap_y)

    # Card background
    draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=10, fill=(24, 30, 40), outline=(55, 68, 88), width=2)
    p = os.path.join(RENDERS_DIR, fn)
    if os.path.exists(p):
        im = Image.open(p).convert("RGB").resize((card_w - 8, img_h - 4), Image.Resampling.LANCZOS)
        plate.paste(im, (x + 4, y + 4))

    # Label area
    ly = y + img_h + 6
    draw.text((x + 14, ly), title, fill=(242, 208, 108), font=f_card_t)
    draw.text((x + 14, ly + 28), sub, fill=(195, 205, 220), font=f_card_s)

# Footer
fy = H - 52
draw.rectangle([0, fy, W, H], fill=(20, 26, 36))
draw.text((48, fy + 14), "PROYECTO TORRE EDMON · POSADAS, MISIONES, ARGENTINA · RELEVAMIENTO CAD + DRONE + STREET VIEW + COSTANERA REAL (V3.6) · KIMI 3.1 ARCHVIZ PIPELINE", fill=(165, 178, 195), font=f_card_s)

out_png_brain = os.path.join(BRAIN_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png")
out_png_laminas = os.path.join(LAMINAS_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png")
out_png_renders = os.path.join(RENDERS_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png")

plate.save(out_png_brain, "PNG", optimize=True)
plate.save(out_png_laminas, "PNG", optimize=True)
plate.save(out_png_renders, "PNG", optimize=True)
print("Saved PNG plate:", out_png_laminas, os.path.getsize(out_png_laminas))

# Save < 55 KB preview for visual inspection
prev = plate.resize((1280, 928), Image.Resampling.LANCZOS)
prev_path = os.path.join(BRAIN_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36_preview.jpg")
for q in [55, 48, 42, 36, 30]:
    prev.save(prev_path, "JPEG", quality=q, optimize=True)
    if os.path.getsize(prev_path) < 55000:
        break
print("Preview size:", os.path.getsize(prev_path))
