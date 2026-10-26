import os
import shutil
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_LAM_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\laminas_forenses"
os.makedirs(REPO_LAM_DIR, exist_ok=True)

shutil.copyfile(
    r"c:\Proyecto Antigravity Edmon\SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json",
    r"c:\Proyecto Antigravity Edmon\Recursos\06_Dossiers_y_Base_de_Conocimiento\SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json"
)
shutil.copyfile(
    r"c:\Proyecto Antigravity Edmon\SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json",
    os.path.join(OUT_DIR, "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json")
)

def get_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

folleto_dir = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Catalogo_Renders_Referencia_Folleto"
folleto_files = sorted(os.listdir(folleto_dir))
def find_ref(prefix):
    for f in folleto_files:
        if f.startswith(prefix):
            return os.path.join(folleto_dir, f)
    raise FileNotFoundError(prefix)

W, H = 2400, 1720
lam4 = Image.new("RGB", (W, H), (14, 17, 23))
draw4 = ImageDraw.Draw(lam4)

# Header
draw4.rectangle([0, 0, W, 92], fill=(22, 27, 36))
draw4.line([0, 92, W, 92], fill=(212, 175, 55), width=3)
draw4.text((35, 16), "LAMINA 04 (V3.3) — FOTOGRAMETRIA DEL LINDERO SUR, DESPEJE DEL LINDERO NORTE Y PERFIL DE COSTANERA", font=get_font(25, True), fill=(245, 238, 220))
draw4.text((35, 54), "Morfologia Real del Edificio Lindero Sur (PB Ladrillo + 3 Pisos Balcon Corrido) + Vivienda Norte separada por Acceso Vehicular y bajo el Piso 1° (0% Obstaculo)", font=get_font(17, False), fill=(180, 205, 230))

# ==============================================================================
# PANEL 1 (TOP-LEFT): FOTOGRAFIA REAL SUBIDA POR EL USUARIO + CROQUIS CATASTRAL
# ==============================================================================
p1_box = [25, 110, 795, 790]
draw4.rectangle(p1_box, fill=(24, 29, 38), outline=(212, 175, 55), width=2)
draw4.text((40, 120), "1. FOTOGRAMETRIA REAL DEL LINDERO IZQUIERDO SUR Y PENDIENTE DE LA CALLE", font=get_font(16, True), fill=(255, 215, 100))

im_photo_sur = Image.open(os.path.join(OUT_DIR, "foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg")).convert("RGB")
im_photo_sur.thumbnail((450, 365))
lam4.paste(im_photo_sur, (40, 152))

im_acta9 = Image.open(os.path.join(OUT_DIR, "zoom_acta_p9_relevamiento.jpg")).convert("RGB")
im_acta9.thumbnail((280, 365))
lam4.paste(im_acta9, (502, 152))

notes_p1 = [
    "RELEVAMIENTO DE LA FOTO REAL (LINDERO IZQUIERDO SUR — PARCELA 17):",
    "• Proporcion: Frente angosto ~8,0-8,3 m x ~11,5 m de alto (PB + 3 pisos = 4 niveles).",
    "• Planta Baja: Ladrillo visto terracota; porton de madera oscura de 4 hojas a izq.",
    "  y puerta peatonal retirada a der.; vereda en piedra laja negra en pendiente.",
    "• 1° Piso: Balcon corrido en voladizo con friso verde oliva claro envejecido, muro",
    "  blanco y 3 vanos con postigones/persianas de madera color cedro/marron.",
    "• 2° Piso: Balcon corrido verde oliva claro, muro blanco y 3 vanos con persianas blancas.",
    "• 3° Piso: Balcon corrido con baranda densa y alero/losa superior en voladizo.",
    "• A la derecha de la foto: Cae la pendiente pronunciada y la vivienda Norte queda abajo."
]
y_t = 505
for idx, line in enumerate(notes_p1):
    draw4.text((40, y_t), line, font=get_font(14, idx == 0), fill=(255, 220, 110) if idx == 0 else (225, 232, 240))
    y_t += 30

# ==============================================================================
# PANEL 2 (TOP-CENTER): PERFIL TRANSVERSAL BARRANCA + AV. COSTANERA TIPO PASEO (7 FRANJAS)
# ==============================================================================
p2_box = [815, 110, 1605, 790]
draw4.rectangle(p2_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((830, 120), "2. PERFIL TRANSVERSAL VERIFICADO: BARRANCA + AV. COSTANERA TIPO PASEO (7 FRANJAS)", font=get_font(15, True), fill=(255, 215, 100))

draw4.rectangle([830, 155, 1590, 520], fill=(16, 22, 32), outline=(60, 75, 95), width=1)
draw4.polygon([(840, 185), (890, 185), (990, 390), (840, 390)], fill=(42, 78, 50), outline=(95, 175, 110))
draw4.line([(880, 185), (918, 235), (895, 275), (945, 325), (925, 355), (985, 390)], fill=(235, 215, 140), width=3)
draw4.text((845, 165), "Corona Barranca + Escalera Zig-Zag", font=get_font(13, True), fill=(255, 225, 120))

draw4.rectangle([990, 384, 1035, 395], fill=(175, 175, 180), outline=(210, 210, 215))
draw4.rectangle([1035, 388, 1150, 398], fill=(55, 60, 68), outline=(120, 130, 140))
draw4.rectangle([1150, 382, 1220, 395], fill=(48, 105, 58), outline=(110, 195, 120))
draw4.line([1170, 382, 1170, 305], fill=(120, 90, 60), width=4)
draw4.ellipse([1147, 285, 1193, 318], fill=(55, 155, 75), outline=(110, 215, 130))
draw4.line([1200, 382, 1200, 275], fill=(190, 200, 215), width=2)
draw4.ellipse([1193, 270, 1207, 280], fill=(255, 240, 150))

draw4.rectangle([1220, 388, 1330, 398], fill=(55, 60, 68), outline=(120, 130, 140))
draw4.rectangle([1330, 383, 1370, 395], fill=(35, 165, 85), outline=(120, 240, 160))
draw4.rectangle([1370, 383, 1445, 395], fill=(195, 195, 200), outline=(230, 230, 235))
draw4.line([1445, 383, 1445, 362], fill=(220, 225, 235), width=3)
draw4.polygon([(1445, 395), (1500, 455), (1445, 455)], fill=(105, 88, 70), outline=(175, 150, 120))
draw4.rectangle([1500, 455, 1585, 505], fill=(28, 95, 165), outline=(100, 185, 255))

draw4.text((982, 402), "1.Pequeña", font=get_font(12, True), fill=(210, 220, 235))
draw4.text((982, 416), "vereda Sur", font=get_font(12, False), fill=(210, 220, 235))
draw4.text((1048, 402), "2.Estac.+", font=get_font(12, True), fill=(210, 220, 235))
draw4.text((1048, 416), "Doble Via", font=get_font(12, False), fill=(210, 220, 235))
draw4.text((1140, 432), "3.Boulevard Palmeras", font=get_font(12, True), fill=(150, 235, 165))
draw4.text((1140, 446), "+ Luz en Altura", font=get_font(12, False), fill=(150, 235, 165))
draw4.text((1235, 402), "4.Doble Via", font=get_font(12, True), fill=(210, 220, 235))
draw4.text((1315, 332), "5.Bicisenda Verde +", font=get_font(12, True), fill=(120, 245, 165))
draw4.text((1315, 346), "Vereda 3m + Baranda", font=get_font(12, False), fill=(235, 240, 245))
draw4.text((1410, 462), "6.Talud tierra/piedras (>=1,5m)", font=get_font(12, True), fill=(235, 195, 145))
draw4.text((1502, 432), "7.Rio Parana", font=get_font(13, True), fill=(120, 205, 255))

notes_p2 = [
    "SECUENCIA TRANSVERSAL REAL DE LA AV. COSTANERA (SUR -> NORTE):",
    "1) Pie de barranca natural (con llegada de la escalera en zig-zag) + Pequeña vereda Sur.",
    "2) Espacio para estacionamiento + Primera calzada automotor de doble via.",
    "3) Pequeño boulevard central con especies forestales (predominantemente palmeras) y luminarias altas.",
    "4) Segunda calzada automotor de doble via.",
    "5) Vereda paseo mucho mas amplia: Senda de bicicletas verde + ~3,00 m de vereda + barandas.",
    "6) Talud de tierra y piedras de al menos 1,50 m de desnivel hacia abajo hasta el Rio Parana."
]
y_t = 532
for idx, line in enumerate(notes_p2):
    draw4.text((830, y_t), line, font=get_font(14, idx == 0), fill=(255, 215, 100) if idx == 0 else (225, 232, 240))
    y_t += 33

# ==============================================================================
# PANEL 3 (TOP-RIGHT): VOLUMETRIA REAL Y RETIRO DEL ACCESO VEHICULAR (07_ref, 11_ref, 05_ref, 27_ref)
# ==============================================================================
p3_box = [1625, 110, 2375, 790]
draw4.rectangle(p3_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((1640, 120), "3. FUELLE DEL ACCESO VEHICULAR Y DESPEJE TOTAL DEL PISO 1° (07_ref / 11_ref)", font=get_font(15, True), fill=(255, 215, 100))

im_v07 = Image.open(find_ref("07_ref_")).convert("RGB")
im_v07.thumbnail((350, 210))
lam4.paste(im_v07, (1640, 152))

im_v05 = Image.open(find_ref("05_ref_")).convert("RGB")
im_v05.thumbnail((350, 210))
lam4.paste(im_v05, (2005, 152))

im_v11 = Image.open(find_ref("11_ref_")).convert("RGB")
im_v11.thumbnail((350, 200))
lam4.paste(im_v11, (1640, 372))

im_v27 = Image.open(find_ref("27_ref_")).convert("RGB")
im_v27.thumbnail((350, 200))
lam4.paste(im_v27, (2005, 372))

notes_p3 = [
    "• POR QUE LA VIVIENDA NORTE NO OBSTACULIZA AL PISO 1° NI ESTA CERCA DE LOS BALCONES:",
    "  1) Separacion Horizontal (ver 07_ref y 11_ref arriba izq.): El fuste de balcones termina en el",
    "     portico central 414; hacia la derecha (Norte) se extiende en PB el volumen bajo de la Entrada",
    "     de Vehiculos (~5,5 m de ancho). La vivienda Norte linda con esa entrada vehicular, quedando",
    "     SEPARADA unos 5,5 m hacia el Norte respecto de los balcones de la torre.",
    "  2) Desnivel Altimetrico: Por la pendiente descendente de la calle y la PB de Doble Altura de",
    "     Torre Edmon, el techo de la vivienda Norte queda MUY POR DEBAJO del balcon del Piso 1°."
]
y_t = 580
for idx, line in enumerate(notes_p3):
    draw4.text((1640, y_t), line, font=get_font(13, idx == 0), fill=(160, 245, 185) if idx == 0 else (225, 232, 240))
    y_t += 28

# ==============================================================================
# BOTTOM PANEL (Full-Width): ALZADO URBANO V3.3 CON MORFOLOGIA EXACTA DEL LINDERO SUR Y DESPEJE DEL LINDERO NORTE
# ==============================================================================
p4_box = [25, 810, 2375, 1695]
draw4.rectangle(p4_box, fill=(19, 24, 33), outline=(212, 175, 55), width=2)
draw4.text((42, 822), "4. ALZADO URBANO V3.3: MORFOLOGIA REAL DEL EDIFICIO LINDERO SUR + FUELLE VEHICULAR Y VIVIENDA NORTE BAJA (SIN OBSTACULO AL PISO 1°)", font=get_font(18, True), fill=(255, 220, 110))

# Paste photo of South Neighbor + official entrance render 09_ref on the right for visual verification
im_p_small = Image.open(os.path.join(OUT_DIR, "foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg")).convert("RGB")
im_p_small.thumbnail((455, 340))
lam4.paste(im_p_small, (1895, 875))
draw4.text((1895, 1222), "Fotografia Real Subida: Edificio Lindero Sur (PB ladrillo + porton", font=get_font(13, True), fill=(255, 215, 100))
draw4.text((1895, 1240), "madera + 3 pisos balcones verde oliva) y pendiente hacia el Norte", font=get_font(13, False), fill=(220, 230, 240))

im_acc09 = Image.open(find_ref("09_ref_")).convert("RGB")
im_acc09.thumbnail((455, 340))
lam4.paste(im_acc09, (1895, 1275))
draw4.text((1895, 1622), "Render Oficial 09_ref: Balcones retirados de la entrada vehicular", font=get_font(13, True), fill=(255, 215, 100))
draw4.text((1895, 1640), "(fuelle horizontal de ~5,5 m entre los balcones y la vivienda Norte)", font=get_font(13, False), fill=(220, 230, 240))

# ------------------------------------------------------------------------------
# PRECISION ARCHITECTURAL ELEVATION V3.3 (X: 60 to 1860)
# Steep street slope from South (X=180, Y=1405) down to North cliff edge (X=1420, Y=1535 -> 130 px drop!)
# ------------------------------------------------------------------------------
def street_y(x):
    if x <= 180:
        return 1405
    if x >= 1420:
        return 1535
    return int(1405 + (x - 180) * (130.0 / 1240.0))

draw4.polygon([(160, street_y(160)), (1420, street_y(1420)), (1420, 1665), (160, 1665)], fill=(32, 36, 44))
draw4.line([(160, street_y(160)), (1420, street_y(1420))], fill=(255, 200, 90), width=4)
draw4.text((175, street_y(175) + 14), "CALLE BEATO ROQUE GONZALEZ EN PENDIENTE PRONUNCIADA DESCENDENTE (SUR -> NORTE) --->", font=get_font(14, True), fill=(255, 215, 110))

# 1) EDIFICIO DEL LINDERO IZQUIERDO SUR (MORFOLOGIA FIEL A LA FOTO SUBIDA: X = 215 to 440 -> 225 px = 8,30 m)
#    PB (Ladrillo visto + porton madera 4 hojas + puerta) + 3 Pisos de Balcones Corridos (friso verde oliva claro, muro blanco, 3 vanos) + Alero superior
x_s1, x_s2 = 215, 440
y_s_base_l = street_y(x_s1)
y_s_base_r = street_y(x_s2) # ~1432
y_s_pb_top = y_s_base_l - 48 # 1361

# Ground floor (PB) in exposed terracotta brick (ladrillo visto)
draw4.polygon([(x_s1, y_s_pb_top), (x_s2, y_s_pb_top), (x_s2, y_s_base_r), (x_s1, y_s_base_l)], fill=(142, 74, 52), outline=(190, 110, 80), width=2)
# 4-panel dark wood garage door on left (X: 230 to 360) with top louver strip
draw4.rectangle([230, y_s_pb_top + 8, 360, y_s_base_l + 4], fill=(72, 46, 32), outline=(45, 28, 18), width=2)
draw4.rectangle([232, y_s_pb_top + 10, 358, y_s_pb_top + 18], fill=(175, 165, 150)) # top ventilation slats
for gx in [262, 295, 327]:
    draw4.line([(gx, y_s_pb_top + 18), (gx, y_s_base_l + 4)], fill=(42, 25, 15), width=2)
# Recessed dark wood pedestrian entrance door on right (X: 382 to 422)
draw4.rectangle([382, y_s_pb_top + 10, 422, y_s_base_r - 2], fill=(58, 38, 26), outline=(35, 22, 14), width=2)

# 3 Upper Floors of Continuous Cantilevered Balconies (1° Piso, 2° Piso, 3° Piso — each 46 px high)
for fl_idx in range(3):
    yf_bot = y_s_pb_top - fl_idx * 46
    yf_top = yf_bot - 46
    # White back wall
    draw4.rectangle([x_s1 + 4, yf_top, x_s2 - 2, yf_bot], fill=(232, 234, 230), outline=(185, 190, 185), width=1)
    # 3 symmetric openings (left window, center balcony door, right window)
    # Floor 1 (fl_idx=0): brown wood shutters; Floor 2 (fl_idx=1): white shutters; Floor 3 (fl_idx=2): darker recessed openings
    shutter_col = (128, 78, 42) if fl_idx == 0 else ((215, 220, 218) if fl_idx == 1 else (95, 85, 75))
    for vx, vw in [(230, 52), (298, 58), (372, 52)]:
        draw4.rectangle([vx, yf_top + 10, vx + vw, yf_bot - 12], fill=shutter_col, outline=(70, 60, 50), width=1)
        draw4.line([(vx + vw//2, yf_top + 10), (vx + vw//2, yf_bot - 12)], fill=(45, 40, 35), width=1)
    # Continuous cantilevered balcony slab fascia in weathered olive-moss green (#9CA47E)
    draw4.rectangle([x_s1 - 3, yf_bot - 12, x_s2 + 2, yf_bot], fill=(154, 162, 124), outline=(115, 122, 92), width=2)
    # Metal railing above the olive slab fascia
    draw4.rectangle([x_s1 - 2, yf_bot - 24, x_s2 + 1, yf_bot - 12], fill=None, outline=(165, 170, 165), width=1)
    step_r = 6 if fl_idx == 2 else 12
    for rx in range(x_s1 + 2, x_s2, step_r):
        draw4.line([(rx, yf_bot - 24), (rx, yf_bot - 12)], fill=(155, 160, 155), width=1)

# Top cantilevered roof overhang slab in weathered olive green
y_s_roof = y_s_pb_top - 3 * 46
draw4.rectangle([x_s1 - 4, y_s_roof - 12, x_s2 + 2, y_s_roof], fill=(158, 166, 128), outline=(115, 122, 92), width=2)

# Party wall South line
draw4.line([(x_s2, y_s_roof - 20), (x_s2, y_s_base_r + 12)], fill=(255, 105, 105), width=3)
draw4.text((48, y_s_roof - 52), "1. EDIFICIO LINDERO SUR (Morfologia Real de la Foto):", font=get_font(14, True), fill=(255, 195, 100))
draw4.text((48, y_s_roof - 32), "PB ladrillo visto + porton madera 4 hojas | 3 pisos de", font=get_font(13, True), fill=(235, 240, 248))
draw4.text((48, y_s_roof - 14), "balcones corridos verde oliva, muros blancos y persianas", font=get_font(13, False), fill=(210, 220, 235))

# 2) TORRE EDMON (Frente total = 21,00 m: X = 440 to 1070)
#    CRITICAL GEOMETRIC SPLIT (per 07_ref, 09_ref, 11_ref and user's Point 2):
#    - Tower Shaft + 13 Floors of Balconies occupy X = 440 to 905 (~15,50 m: over Left Ramp + Double-Height Hall + Portal 414)!
#    - Low Ground-Floor Vehicular Entrance Volume occupies X = 905 to 1070 (~5,50 m: extending to the North party wall X=1070)!
#    This creates a ~5,50 m HORIZONTAL BUFFER between the Tower's Balconies (ending at X=905/945) and the North Neighbor House (starting at X=1070)!
x_ed_south = 440
x_tower_north = 905
x_balc_north = 950 # North projection of balconies ends at X=950 (120 px = 4,0 m / 5,5 m BEFORE the North neighbor at X=1070!)
x_ed_north = 1070 # North party wall of the low vehicular entrance

y_hall = y_s_base_r - 6 # 1426 (Esplanade level of Main Hall, reached by the 7 steps)
y_pb_top = y_hall - 76 # 1350 (Top of Double-Height Ground Floor / Slab of Piso 1°!)
y_p13_top = y_pb_top - 13 * 30 # 960
y_roof_top = y_p13_top - 46 # 914

# Draw Tower Shaft (X: 440 to 905, Y: 960 to 1350)
draw4.rectangle([x_ed_south, y_p13_top, x_tower_north, y_pb_top], fill=(42, 52, 68), outline=(215, 222, 235), width=2)

# Draw the 13 Identical Apartment Floors (Pisos 1° to 13°) with North balconies ending at X = x_balc_north (950)
for p in range(1, 14):
    yp_bot = y_pb_top - (p - 1) * 30
    yp_top = yp_bot - 30
    draw4.line([(x_ed_south, yp_top), (x_tower_north, yp_top)], fill=(120, 135, 160), width=1)
    # White balcony slab & glass railing projecting to x_balc_north (950)
    draw4.rectangle([x_tower_north, yp_top + 18, x_balc_north, yp_bot], fill=(238, 240, 246), outline=(185, 195, 210), width=1)
    draw4.rectangle([x_tower_north, yp_top + 8, x_balc_north, yp_top + 18], fill=(85, 165, 210), outline=(160, 220, 255), width=1)
    if p in (1, 5, 10, 13):
        lbl = f"Piso {p}° — Balcones 100% despejados sobre vivienda Norte" if p == 1 else f"Piso {p}° (Planta Tipo Igual)"
        draw4.text((452, yp_top + 6), lbl, font=get_font(12, p in (1, 10)), fill=(160, 245, 185) if p == 1 else ((255, 225, 110) if p == 10 else (185, 200, 220)))

# Top Rooftop Level (Piso 14°: Terraza con SUM, Piscina Infinita y Gym al Rio Parana)
draw4.rectangle([x_ed_south, y_roof_top, x_tower_north, y_p13_top], fill=(65, 52, 38), outline=(255, 215, 90), width=3)
draw4.rectangle([455, y_roof_top + 8, 795, y_p13_top - 4], fill=(45, 85, 115), outline=(212, 175, 55), width=2)
draw4.rectangle([795, y_p13_top - 18, x_balc_north, y_p13_top], fill=(30, 155, 225), outline=(150, 230, 255), width=2)
draw4.text((450, y_roof_top - 22), "TOPE SUPERIOR (PISO 14°): TERRAZA CON S.U.M., PISCINA INFINITA Y GYM (Vista Frontal al Rio Parana)", font=get_font(14, True), fill=(255, 225, 100))
draw4.text((465, y_roof_top + 14), "GYM + S.U.M. / QUINCHO EN AZOTEA", font=get_font(13, True), fill=(245, 240, 225))
draw4.text((805, y_roof_top + 14), "Piscina Infinita", font=get_font(12, True), fill=(130, 225, 255))

# Double-Height Ground Floor (PB de Doble Altura: X = 440 to 905, Y = y_pb_top=1350 to y_hall=1426)
draw4.polygon([(x_ed_south, y_hall), (x_tower_north, y_hall), (x_tower_north, street_y(x_tower_north)), (x_ed_south, street_y(x_ed_south))], fill=(95, 95, 102), outline=(160, 165, 175))
draw4.rectangle([x_ed_south, y_pb_top, x_tower_north, y_hall], fill=(35, 70, 98), outline=(210, 220, 230), width=2)
for col_x in [495, 560, 625, 690]:
    draw4.rectangle([col_x, y_pb_top, col_x + 14, y_hall], fill=(195, 185, 170))
draw4.text((452, y_pb_top + 8), "PB DOBLE ALTURA (HALL DE ACCESO / LOBBY)", font=get_font(13, True), fill=(255, 235, 160))

# Left Ramp + Glass Railing + Preserved Tree (X: 440 to 680)
draw4.polygon([(440, street_y(440)), (680, y_hall), (680, street_y(680)), (440, street_y(440) + 12)], fill=(145, 140, 132), outline=(220, 210, 190), width=2)
draw4.rectangle([440, y_hall - 26, 680, y_hall], fill=(85, 165, 205), outline=(190, 235, 255), width=2)
draw4.ellipse([505, y_pb_top - 20, 610, y_hall - 28], fill=(45, 120, 65), outline=(105, 195, 125), width=2)
draw4.line([(557, y_hall - 28), (557, y_hall)], fill=(115, 80, 50), width=6)

# Center Staircase (7 steps) + Concrete Portal N° 414 (X: 680 to 905)
draw4.rectangle([680, y_pb_top + 14, 905, y_hall], fill=(175, 170, 160), outline=(245, 225, 150), width=3)
draw4.rectangle([698, y_pb_top + 26, 888, y_hall], fill=(28, 62, 88), outline=(212, 175, 55), width=2)
y_st_bot = street_y(905)
for s in range(6):
    ys = y_hall + int(s * (y_st_bot - y_hall) / 5.0)
    draw4.line([(680, ys), (905, ys)], fill=(220, 220, 225), width=2)
draw4.text((685, y_st_bot + 18), "Escalinata Central N° 414", font=get_font(13, True), fill=(255, 225, 110))

# Low Vehicular Entrance Volume on the Right/North (X: 905 to 1070 = ~5,50 m wide, sitting LOWER on the slope!)
y_veh_bot_l = street_y(905) # ~1481
y_veh_bot_r = street_y(1070) # ~1498
y_veh_top = y_veh_bot_l - 48 # ~1433 (Notice: y_veh_top=1433 is 83 px BELOW y_pb_top=1350!)
draw4.polygon([
    (905, y_veh_top),
    (1070, y_veh_top + 10),
    (1070, y_veh_bot_r),
    (905, y_veh_bot_l)
], fill=(28, 32, 40), outline=(175, 185, 200), width=2)
draw4.line([(988, y_veh_top + 5), (988, (y_veh_bot_l + y_veh_bot_r)//2)], fill=(130, 140, 155), width=2)
draw4.text((912, y_veh_top + 14), "Entrada Vehiculos", font=get_font(13, True), fill=(255, 195, 110))
draw4.text((912, y_veh_top + 32), "(Mas abajo en PB)", font=get_font(12, False), fill=(210, 220, 235))

# Party Wall North at X = 1070 (between Vehicular Entrance and North Neighbor House)
draw4.line([(1070, y_veh_top - 15), (1070, y_veh_bot_r + 12)], fill=(255, 105, 105), width=3)

# 3) VIVIENDA DEL LINDERO NORTE (X: 1070 to 1245 -> ~6,0 m wide, MUCH LOWER on the slope AND SEPARATED from balconies by the Vehicular Entrance!)
#    Notice: Street at X=1070..1245 is at Y = 1498..1517!
#    The slab of Piso 1° balconies is up at Y = y_pb_top = 1350 (150 to 167 px above the street here!).
#    The low house on the North boundary rises only ~72 px above its low ground level (top of roof at Y = 1425, which is 75 px BELOW the Piso 1° balcony slab Y = 1350!).
y_n_l = street_y(1070) # 1498
y_n_r = street_y(1245) # 1517
y_house_eave = y_n_l - 58 # 1440 (90 px BELOW Piso 1° balcony slab at 1350!)
y_house_ridge = y_house_eave - 18 # 1422 (Still 72 px BELOW Piso 1° balcony slab at 1350!)

draw4.polygon([
    (1070, y_house_eave),
    (1245, y_house_eave),
    (1245, y_n_r),
    (1070, y_n_l)
], fill=(128, 78, 56), outline=(230, 185, 125), width=2)
draw4.line([(1070, y_house_eave + 28), (1245, y_house_eave + 28)], fill=(165, 130, 105), width=1)
# Low terracotta tiled roof
draw4.polygon([(1066, y_house_eave), (1157, y_house_ridge), (1249, y_house_eave)], fill=(165, 72, 48), outline=(240, 190, 130), width=2)
for wx in [1092, 1172]:
    draw4.rectangle([wx, y_house_eave + 6, wx + 42, y_house_eave + 22], fill=(42, 48, 58), outline=(215, 195, 165), width=1)
    draw4.rectangle([wx, y_house_eave + 34, wx + 42, y_house_eave + 54], fill=(42, 48, 58), outline=(215, 195, 165), width=1)

# Draw GREEN VISUAL SIGHTLINE from Piso 1° Balcony (X=950, Y=1335) passing HIGH OVER the North house roof (Y=1422)!
draw4.line([(x_balc_north, y_pb_top - 12), (1780, y_pb_top - 12)], fill=(100, 250, 150), width=3)
# Draw DOUBLE-HEADED DIMENSION ARROW showing the Horizontal Separation (X=950 to X=1070) & Vertical Clearance (Y=1350 to Y=1422)
draw4.line([(x_balc_north, 1385), (1070, 1385)], fill=(255, 220, 100), width=3)
draw4.line([(x_balc_north, 1375), (x_balc_north, 1395)], fill=(255, 220, 100), width=2)
draw4.line([(1070, 1375), (1070, 1395)], fill=(255, 220, 100), width=2)
draw4.text((954, 1362), "<-- Separacion ~5,5m -->", font=get_font(11, True), fill=(255, 225, 110))

draw4.text((975, y_pb_top - 34), "VISUAL LIBRE DESDE PISO 1° (Techo vecino queda muy abajo y no obstaculiza)", font=get_font(13, True), fill=(120, 255, 165))

draw4.text((1085, 1358), "2. VIVIENDA LINDERO NORTE:", font=get_font(14, True), fill=(255, 195, 100))
draw4.text((1085, 1378), "• Mas baja que el Piso 1° (0% obstaculo visual).", font=get_font(13, True), fill=(160, 245, 185))
draw4.text((1085, 1396), "• Separada de los balcones por el ancho", font=get_font(13, False), fill=(230, 238, 245))
draw4.text((1085, 1412), "  de la entrada de vehiculos (~5,5 m).", font=get_font(13, False), fill=(230, 238, 245))

# 4) PASAJE / CALLE ROCHA (X: 1245 to 1355 -> PASANDO LA ULTIMA VIVIENDA, EN EL EXTREMO FINAL SOBRE EL BARRANCO)
y_rocha = street_y(1300)
draw4.rectangle([1245, y_rocha - 16, 1355, y_rocha], fill=(85, 125, 85), outline=(160, 240, 160), width=2)
draw4.line([(1320, y_rocha - 62), (1320, y_rocha - 18)], fill=(150, 245, 160), width=2)
draw4.text((1285, y_rocha - 98), "Pasaje / Calle Rocha", font=get_font(13, True), fill=(150, 245, 160))
draw4.text((1285, y_rocha - 80), "(Extremo s/ barranco)", font=get_font(12, False), fill=(220, 240, 225))

# 5) BARRANCA + ESCALERA EN ZIG-ZAG + PASEO COSTANERA (X: 1355 to 1860)
y_cliff_top = street_y(1355)
y_cost_base = 1648
draw4.polygon([
    (1355, y_cliff_top),
    (1455, 1555),
    (1560, 1602),
    (1655, y_cost_base),
    (1860, y_cost_base),
    (1860, 1678),
    (1355, 1678)
], fill=(42, 82, 52), outline=(110, 195, 125), width=2)

zz_points = [(1355, y_cliff_top), (1425, 1548), (1395, 1570), (1495, 1598), (1465, 1618), (1585, 1635), (1655, y_cost_base)]
draw4.line(zz_points, fill=(255, 220, 110), width=4)
for px, py in zz_points:
    draw4.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 240, 150))
draw4.text((1445, 1500), "Escalera en Zig-Zag a Costanera", font=get_font(14, True), fill=(255, 220, 110))

draw4.rectangle([1655, y_cost_base - 8, 1785, y_cost_base], fill=(90, 95, 105), outline=(180, 190, 205))
draw4.rectangle([1745, y_cost_base - 9, 1765, y_cost_base], fill=(35, 165, 85))
draw4.polygon([(1785, y_cost_base), (1810, y_cost_base + 24), (1785, y_cost_base + 24)], fill=(115, 92, 70))
draw4.rectangle([1810, y_cost_base + 18, 1865, y_cost_base + 32], fill=(28, 105, 180), outline=(120, 200, 255))

lam4_art = os.path.join(OUT_DIR, "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png")
lam4_repo = os.path.join(REPO_LAM_DIR, "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png")
lam4.save(lam4_art)
lam4.save(lam4_repo)

prev4 = lam4.copy()
prev4.thumbnail((820, 585))
prev4.save(os.path.join(OUT_DIR, "preview_lamina4_v33_corregida.jpg"), quality=52)
print("Guardada preview_lamina4_v33_corregida.jpg:", os.path.getsize(os.path.join(OUT_DIR, "preview_lamina4_v33_corregida.jpg")))
