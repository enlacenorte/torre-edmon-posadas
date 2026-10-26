import os
import shutil
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_LAM_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\laminas_forenses"
os.makedirs(REPO_LAM_DIR, exist_ok=True)

# Sync updated JSON to Dossiers and Artifact dir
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
draw4.text((35, 16), "LAMINA 04 (V3.1 CORREGIDA) — ALZADO URBANO EN PENDIENTE, MEDIANERAS, VOLUMETRIA REAL Y PERFIL DE COSTANERA", font=get_font(25, True), fill=(245, 238, 220))
draw4.text((35, 54), "TORRE EDMON: PB Doble Altura + 13 Plantas Iguales de Semipisos + Terraza Superior (Piso 14: SUM, Piscina Infinita y Gym al Rio Parana) | 7 Correcciones Incorporadas", font=get_font(17, False), fill=(180, 205, 230))

# ==============================================================================
# TOP ROW: 3 PANELS (1: Catastro/Croquis, 2: Seccion Transversal Barranca + Costanera Paseo, 3: Vistas Reales)
# ==============================================================================

# Panel 1 (Top-Left): Catastro y Croquis de Relevamiento
p1_box = [25, 110, 775, 790]
draw4.rectangle(p1_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((40, 120), "1. CATASTRO, MEDIANERAS Y PASAJE ROCHA EN EL EXTREMO DEL BARRANCO", font=get_font(16, True), fill=(255, 215, 100))

im_acta9 = Image.open(os.path.join(OUT_DIR, "zoom_acta_p9_relevamiento.jpg")).convert("RGB")
im_acta9.thumbnail((345, 390))
lam4.paste(im_acta9, (40, 152))

im_acta10 = Image.open(os.path.join(OUT_DIR, "zoom_acta_p10_ocupacion_rocha.jpg")).convert("RGB")
im_acta10.thumbnail((345, 390))
lam4.paste(im_acta10, (400, 152))

notes_p1 = [
    "• Lote Torre Edmon (Lotes 4 a 8 = Parcelas 18 a 22): 1.025,50 m2 (21,00 m s/ Beato R. Gonzalez).",
    "• Medianera Sur (Izquierda): Edificio de 3 plantas de frente angosto (~1/3 del ancho previo)",
    "  apoyado directamente en la medianera Sur en la parte alta de la calle.",
    "• Medianera Norte (Derecha): Vivienda pequeña de 2 plantas (Parcela 9, <= 8,50 m) apoyada",
    "  en medianera directamente contra el acceso vehicular de Torre Edmon.",
    "• Pasaje / Calle Rocha y Escalera Zig-Zag: Se ubican PASANDO la ultima vivienda de 2 plantas,",
    "  en el extremo final de la calle sobre el barranco, desde donde baja la escalera en zig-zag."
]
y_t = 552
for line in notes_p1:
    draw4.text((40, y_t), line, font=get_font(15, False), fill=(225, 232, 240))
    y_t += 31

# Panel 2 (Top-Center): Perfil Esquemático Exacto de la Av. Costanera (7 Franjas Sur -> Norte)
p2_box = [795, 110, 1605, 790]
draw4.rectangle(p2_box, fill=(24, 29, 38), outline=(212, 175, 55), width=2)
draw4.text((810, 120), "2. PERFIL TRANSVERSAL VERIFICADO: BARRANCA + AV. COSTANERA TIPO PASEO (7 FRANJAS)", font=get_font(16, True), fill=(255, 215, 100))

# Draw Cross-Section Diagram of Barranca + Costanera Paseo + Talud + Rio Parana inside [810, 155, 1590, 520]
draw4.rectangle([810, 155, 1590, 520], fill=(16, 22, 32), outline=(60, 75, 95), width=1)
# Cliff on left (South): x 820..980 descending from y=185 to y=390
draw4.polygon([(820, 185), (875, 185), (980, 390), (820, 390)], fill=(42, 78, 50), outline=(95, 175, 110))
# Zig-zag stairs on cliff
draw4.line([(865, 185), (905, 235), (880, 275), (935, 325), (915, 355), (975, 390)], fill=(235, 215, 140), width=3)
draw4.text((828, 165), "Corona Barranca + Escalera Zig-Zag", font=get_font(13, True), fill=(255, 225, 120))

# Strip 1: Pequeña vereda contra la barranca (x 980..1025, y=390)
draw4.rectangle([980, 384, 1025, 395], fill=(175, 175, 180), outline=(210, 210, 215))
# Strip 2: Estacionamiento + Doble via Sur (x 1025..1145)
draw4.rectangle([1025, 388, 1145, 398], fill=(55, 60, 68), outline=(120, 130, 140))
# Strip 3: Pequeño Boulevard central con palmeras e iluminacion en altura (x 1145..1215)
draw4.rectangle([1145, 382, 1215, 395], fill=(48, 105, 58), outline=(110, 195, 120))
# Palm trees & light pole in central boulevard
draw4.line([1165, 382, 1165, 305], fill=(120, 90, 60), width=4)
draw4.ellipse([1142, 285, 1188, 318], fill=(55, 155, 75), outline=(110, 215, 130))
draw4.line([1195, 382, 1195, 275], fill=(190, 200, 215), width=2)
draw4.ellipse([1188, 270, 1202, 280], fill=(255, 240, 150))

# Strip 4: Segunda calzada doble via Norte (x 1215..1325)
draw4.rectangle([1215, 388, 1325, 398], fill=(55, 60, 68), outline=(120, 130, 140))
# Strip 5: Vereda amplia Norte: Bicisenda verde (x 1325..1365) + ~3,0m Vereda paseo (x 1365..1445) + Baranda (x 1445)
draw4.rectangle([1325, 383, 1365, 395], fill=(35, 165, 85), outline=(120, 240, 160))
draw4.rectangle([1365, 383, 1445, 395], fill=(195, 195, 200), outline=(230, 230, 235))
draw4.line([1445, 383, 1445, 362], fill=(220, 225, 235), width=3)
draw4.line([1430, 365, 1446, 365], fill=(220, 225, 235), width=2)

# Strip 6: Talud de tierra y piedras (>= 1,50 m hacia abajo: x 1445..1500, y 395..455)
draw4.polygon([(1445, 395), (1500, 455), (1445, 455)], fill=(105, 88, 70), outline=(175, 150, 120))
# Strip 7: Rio Parana (x 1500..1585, y 455..505)
draw4.rectangle([1500, 455, 1585, 505], fill=(28, 95, 165), outline=(100, 185, 255))

# Callout labels in cross-section
draw4.text((972, 402), "1.Pequeña", font=get_font(12, True), fill=(210, 220, 235))
draw4.text((972, 416), "vereda Sur", font=get_font(12, False), fill=(210, 220, 235))
draw4.text((1040, 402), "2.Estac.+", font=get_font(12, True), fill=(210, 220, 235))
draw4.text((1040, 416), "Doble Via", font=get_font(12, False), fill=(210, 220, 235))
draw4.text((1135, 432), "3.Boulevard Palmeras", font=get_font(12, True), fill=(150, 235, 165))
draw4.text((1135, 446), "+ Luz en Altura", font=get_font(12, False), fill=(150, 235, 165))
draw4.text((1230, 402), "4.Doble Via", font=get_font(12, True), fill=(210, 220, 235))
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
    draw4.text((810, y_t), line, font=get_font(14, idx == 0), fill=(255, 215, 100) if idx == 0 else (225, 232, 240))
    y_t += 33

# Panel 3 (Top-Right): Evidencia Visual (Barranca Real, Anfiteatro y Volumetria de 13 Pisos Iguales + Terraza Tope)
p3_box = [1625, 110, 2375, 790]
draw4.rectangle(p3_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((1640, 120), "3. VOLUMETRIA REAL (PB DOBLE ALTURA + 13 PISOS IGUALES + TERRAZA SUM/PISCINA/GYM)", font=get_font(15, True), fill=(255, 215, 100))

im_bar = Image.open(os.path.join(OUT_DIR, "zoom_barranca_real.jpg")).convert("RGB")
im_bar.thumbnail((350, 210))
lam4.paste(im_bar, (1640, 152))

im_v05 = Image.open(find_ref("05_ref_")).convert("RGB")
im_v05.thumbnail((350, 210))
lam4.paste(im_v05, (2005, 152))

im_v02 = Image.open(find_ref("02_ref_")).convert("RGB")
im_v02.thumbnail((350, 200))
lam4.paste(im_v02, (1640, 372))

im_v27 = Image.open(find_ref("27_ref_")).convert("RGB")
im_v27.thumbnail((350, 200))
lam4.paste(im_v27, (2005, 372))

notes_p3 = [
    "• PROGRAMA VERTICAL OFICIAL DE TORRE EDMON (Descartado anteproyecto 2017):",
    "  - PB de Doble Altura (Hall de Acceso jerarquico, recepcion y lounge vidriado).",
    "  - 13 Plantas Iguales de Departamentos (Pisos 1° a 13°, Semipisos A y B sin escalonamientos).",
    "  - Tope Superior (Piso 14°): Terraza con S.U.M., Piscina Infinita y Gym todo con vista",
    "    frontal panoramica al Rio Parana (ver renders oficiales 05_ref y 27_ref arriba).",
    "• Anfiteatro M. A. Ramirez al ESTE (a la derecha mirando al rio; a la izquierda desde Costanera)."
]
y_t = 582
for line in notes_p3:
    draw4.text((1640, y_t), line, font=get_font(14, False), fill=(225, 232, 240))
    y_t += 31

# ==============================================================================
# BOTTOM PANEL (Full-Width): ALZADO URBANO VERIFICADO CON LAS 7 CORRECCIONES DEL USUARIO
# ==============================================================================
p4_box = [25, 810, 2375, 1695]
draw4.rectangle(p4_box, fill=(19, 24, 33), outline=(212, 175, 55), width=2)
draw4.text((42, 822), "4. ALZADO URBANO CORREGIDO SOBRE CALLE BEATO ROQUE GONZALEZ (PENDIENTE SUR->NORTE, MEDIANERAS, PASAJE ROCHA Y ESCALERA ZIG-ZAG)", font=get_font(19, True), fill=(255, 220, 110))

# Paste official entrance renders 11_ref and 09_ref on the far right for direct visual comparison
im_acc11 = Image.open(find_ref("11_ref_")).convert("RGB")
im_acc11.thumbnail((470, 340))
lam4.paste(im_acc11, (1880, 875))
draw4.text((1880, 1222), "Render Oficial 11_ref: Pendiente de calle (Rampa izq. alta ->", font=get_font(13, True), fill=(255, 215, 100))
draw4.text((1880, 1240), "Escalinata central N° 414 -> Acceso vehicular mas abajo a der.)", font=get_font(13, False), fill=(220, 230, 240))

im_acc09 = Image.open(find_ref("09_ref_")).convert("RGB")
im_acc09.thumbnail((470, 340))
lam4.paste(im_acc09, (1880, 1275))
draw4.text((1880, 1622), "Render Oficial 09_ref: PB de Doble Altura (Lobby vidriado,", font=get_font(13, True), fill=(255, 215, 100))
draw4.text((1880, 1640), "rampa peatonal izquierda con baranda de vidrio y escalinata)", font=get_font(13, False), fill=(220, 230, 240))

# ------------------------------------------------------------------------------
# PRECISION ARCHITECTURAL ELEVATION (X: 60 to 1840)
# Scale: Torre Edmon front = 21.00 m = 630 px (30 px per meter!)
#   - Left Neighbor (3-story building, ~7.0 m wide = 210 px, 1/3 of previous 370px/630px): X = 230 to 440 (FLUSH on South party wall X=440!)
#   - Torre Edmon (21.00 m wide = 630 px): X = 440 to 1070
#   - Right Neighbor (2-story small house, ~6.5 m wide = 195 px): X = 1070 to 1265 (FLUSH on North party wall X=1070 against vehicular access!)
#   - Pasaje / Calle Rocha: X = 1265 to 1355 (PASSING the 2-story house, at the dead-end of the street on the cliff edge!)
#   - Cliff Edge & Zig-Zag Staircase descending to Costanera: X = 1355 to 1830
#
# Street Slope (South X=200 is high at Y=1430; North X=1355 is lower at Y=1515 -> pronounced slope of ~2.8m drop across the block!)
# ------------------------------------------------------------------------------
def street_y(x):
    # Linear pronounced slope from x=200 (y=1430) to x=1355 (y=1515)
    if x <= 200:
        return 1430
    if x >= 1355:
        return 1515
    return int(1430 + (x - 200) * (85.0 / 1155.0))

# Draw sloping street surface of Calle Beato Roque Gonzalez
draw4.polygon([(180, street_y(180)), (1355, street_y(1355)), (1355, 1660), (180, 1660)], fill=(32, 36, 44))
draw4.line([(180, street_y(180)), (1355, street_y(1355))], fill=(255, 200, 90), width=4)
draw4.text((195, street_y(195) + 12), "CALLE BEATO ROQUE GONZALEZ EN PENDIENTE PRONUNCIADA DESCENDENTE (SUR -> NORTE HACIA LA BARRANCA) --->", font=get_font(14, True), fill=(255, 215, 110))

# 1) LINDERO IZQUIERDO SUR (X: 230 to 440 -> 210 px = 7.0 m, supported on party wall X=440)
y_s_left = street_y(230)
y_s_right = street_y(440)
h_3st = 165 # 3 stories (~9.5m)
draw4.polygon([
    (230, y_s_left - h_3st),
    (440, y_s_left - h_3st),
    (440, y_s_right),
    (230, y_s_left)
], fill=(58, 68, 86), outline=(150, 175, 210), width=3)
# Floor lines of 3-story building
for fl in range(1, 3):
    yf = y_s_left - fl * 55
    draw4.line([(230, yf), (440, yf)], fill=(110, 130, 160), width=2)
# Windows (2 narrow columns of windows reflecting narrow ~7m frontage)
for wx in [255, 345]:
    for wy in [y_s_left - 150, y_s_left - 95, y_s_left - 40]:
        draw4.rectangle([wx, wy, wx + 55, wy + 28], fill=(34, 44, 58), outline=(170, 195, 225), width=1)

# Party wall South line highlight
draw4.line([(440, y_s_left - h_3st - 20), (440, y_s_right + 15)], fill=(255, 110, 110), width=3)
draw4.text((70, y_s_left - 240), "1. LINDERO IZQUIERDO (SUR):", font=get_font(15, True), fill=(255, 185, 95))
draw4.text((70, y_s_left - 218), "Edificio de 3 Plantas (Frente angosto", font=get_font(14, True), fill=(235, 240, 250))
draw4.text((70, y_s_left - 198), "~1/3 del ancho previo, apoyado en", font=get_font(14, False), fill=(210, 220, 235))
draw4.text((70, y_s_left - 178), "MEDIANERA SUR con Torre Edmon)", font=get_font(14, True), fill=(255, 140, 140))

# 2) TORRE EDMON (X: 440 to 1070 -> 630 px = 21.00 m)
# Datum horizontal level of Main Hall Esplanade = y_hall = y_s_right - 10 = 1438
y_hall = y_s_right - 8
# PB Double-Height Level: from y_hall (1438) up to y_pb_top = 1368 (70 px = Double Height!)
y_pb_top = y_hall - 72
# 13 Identical Apartment Floors (Pisos 1° to 13°): each 31 px high -> 13 * 31 = 403 px (from 1368 up to 965)
y_p13_top = y_pb_top - 13 * 31 # 965
# Top Rooftop Level (Piso 14°: Terraza con SUM, Piscina Infinita y Gym): from 965 up to 915 (50 px)
y_roof_top = y_p13_top - 48 # 917

# Draw main tower body (X: 440 to 1070, supported on South party wall X=440 and North party wall X=1070)
draw4.rectangle([440, y_p13_top, 1070, y_pb_top], fill=(42, 52, 68), outline=(215, 222, 235), width=2)

# Draw the 13 IDENTICAL apartment floors (Pisos 1 to 13) with continuous North balcony slabs projecting to the right (North)
for p in range(1, 14):
    yp_bot = y_pb_top - (p - 1) * 31
    yp_top = yp_bot - 31
    draw4.line([(440, yp_top), (1070, yp_top)], fill=(120, 135, 160), width=1)
    # White balcony slab edge & glass rail on North side
    draw4.rectangle([1070, yp_top + 18, 1118, yp_bot], fill=(235, 238, 245), outline=(180, 190, 205), width=1)
    draw4.rectangle([1070, yp_top + 8, 1118, yp_top + 18], fill=(90, 165, 210), outline=(160, 220, 255), width=1)
    if p in (1, 5, 10, 13):
        draw4.text((452, yp_top + 6), f"Piso {p}° (Planta Tipo Igual)", font=get_font(12, True if p == 10 else False), fill=(255, 225, 110) if p == 10 else (185, 200, 220))

# Draw Top Rooftop Level (Piso 14°: TERRAZA SUPERIOR CON S.U.M., PISCINA INFINITA Y GYM — VISTA FRONTAL AL RIO PARANA)
draw4.rectangle([440, y_roof_top, 1070, y_p13_top], fill=(65, 52, 38), outline=(255, 215, 90), width=3)
# Gym & SUM glazed volume + pergola + infinity pool on North edge (right)
draw4.rectangle([455, y_roof_top + 8, 920, y_p13_top - 4], fill=(45, 85, 115), outline=(212, 175, 55), width=2)
draw4.rectangle([920, y_p13_top - 18, 1118, y_p13_top], fill=(30, 155, 225), outline=(150, 230, 255), width=2)
draw4.text((465, y_roof_top - 24), "6. TOPE SUPERIOR (PISO 14°): TERRAZA CON S.U.M., PISCINA INFINITA Y GYM (Vista Frontal al Rio Parana)", font=get_font(14, True), fill=(255, 225, 100))
draw4.text((468, y_roof_top + 14), "GYM + S.U.M. / QUINCHO SOCIAL EN AZOTEA", font=get_font(13, True), fill=(245, 240, 225))
draw4.text((928, y_roof_top + 14), "Piscina Infinita", font=get_font(13, True), fill=(130, 225, 255))

# Draw Ground Floor (PB DE DOBLE ALTURA) adapted to the street slope (X: 440 to 1070):
# Sub-base triangle/wedge between y_hall and sloping street
draw4.polygon([(440, y_hall), (1070, y_hall), (1070, street_y(1070)), (440, street_y(440))], fill=(95, 95, 102), outline=(160, 165, 175))
# Double-height glazed Hall & Lobby volume (X: 440 to 885, Y: y_pb_top to y_hall)
draw4.rectangle([440, y_pb_top, 885, y_hall], fill=(35, 70, 98), outline=(210, 220, 230), width=2)
for col_x in [495, 565, 635, 705]:
    draw4.rectangle([col_x, y_pb_top, col_x + 14, y_hall], fill=(195, 185, 170))
draw4.text((455, y_pb_top + 10), "PB DOBLE ALTURA: HALL DE ACCESO / LOBBY", font=get_font(13, True), fill=(255, 235, 160))

# Left Sector (X: 440 to 675): Rampa Peatonal Lateral Izquierda + Baranda de Vidrio + Arbol preservado (adaptada a la pendiente)
draw4.polygon([(440, street_y(440)), (675, y_hall), (675, street_y(675)), (440, street_y(440) + 12)], fill=(145, 140, 132), outline=(220, 210, 190), width=2)
draw4.rectangle([440, y_hall - 26, 675, y_hall], fill=(85, 165, 205), outline=(190, 235, 255), width=2)
draw4.ellipse([505, y_pb_top - 25, 615, y_hall - 28], fill=(45, 120, 65), outline=(105, 195, 125), width=2)
draw4.line([(560, y_hall - 28), (560, y_hall)], fill=(115, 80, 50), width=6)
draw4.text((445, street_y(440) + 14), "2a. Rampa Lateral Izq. (Parte Alta)", font=get_font(13, True), fill=(180, 240, 200))

# Center Sector (X: 675 to 865): Sistema de Escaleras Peatonales (7 alzadas) + Portico N° 414 adaptadas a la pendiente
draw4.rectangle([675, y_pb_top + 12, 865, y_hall], fill=(175, 170, 160), outline=(245, 225, 150), width=3)
draw4.rectangle([692, y_pb_top + 24, 848, y_hall], fill=(28, 62, 88), outline=(212, 175, 55), width=2)
# Steps descending from y_hall down to sloping street level street_y(770)
y_st_bot = street_y(865)
for s in range(6):
    ys = y_hall + int(s * (y_st_bot - y_hall) / 5.0)
    draw4.line([(675, ys), (865, ys)], fill=(220, 220, 225), width=2)
draw4.text((682, y_st_bot + 22), "2b. Escalinata Central (Portico 414)", font=get_font(13, True), fill=(255, 225, 110))

# Right Sector (X: 865 to 1070): Entrada de Vehiculos MAS ABAJO en la pendiente de la calle
y_veh_bot = street_y(1070)
y_veh_top = y_veh_bot - 58
draw4.rectangle([865, y_veh_top, 1070, y_veh_bot], fill=(26, 30, 38), outline=(170, 180, 195), width=2)
draw4.line([(968, y_veh_top), (968, y_veh_bot)], fill=(130, 140, 155), width=2)
draw4.text((875, y_veh_top + 12), "2c. Entrada Vehiculos", font=get_font(13, True), fill=(255, 195, 110))
draw4.text((875, y_veh_top + 30), "(Mas abajo s/ pendiente)", font=get_font(12, False), fill=(210, 220, 235))

# Party wall North line highlight (X = 1070)
draw4.line([(1070, y_p13_top), (1070, y_veh_bot + 15)], fill=(255, 110, 110), width=3)

# 3) LINDERO DERECHO NORTE (X: 1070 to 1265 -> 195 px = 6.5 m, PEQUEÑA VIVIENDA DE 2 PLANTAS APOYADA EN MEDIANERA CONTRA ACCESO VEHICULAR)
y_n_left = street_y(1070)
y_n_right = street_y(1265)
h_2st = 110 # 2 stories (<= 8.50 m)
draw4.polygon([
    (1070, y_n_left - h_2st),
    (1265, y_n_left - h_2st),
    (1265, y_n_right),
    (1070, y_n_left)
], fill=(82, 72, 64), outline=(240, 195, 120), width=3)
draw4.line([(1070, y_n_left - 55), (1265, y_n_left - 55)], fill=(150, 135, 115), width=2)
draw4.polygon([(1068, y_n_left - h_2st), (1167, y_n_left - h_2st - 24), (1268, y_n_left - h_2st)], fill=(135, 75, 58), outline=(240, 195, 120))
for wx in [1095, 1185]:
    draw4.rectangle([wx, y_n_left - 98, wx + 45, y_n_left - 66], fill=(38, 46, 56), outline=(215, 195, 165), width=1)
    draw4.rectangle([wx, y_n_left - 44, wx + 45, y_n_left - 12], fill=(38, 46, 56), outline=(215, 195, 165), width=1)

# Perpetual View Easement Line (<= 8.50 m)
draw4.line([(1070, y_n_left - 138), (1550, y_n_left - 138)], fill=(255, 95, 95), width=2)
draw4.text((1125, y_n_left - 245), "3. LINDERO DERECHO (NORTE EN MEDIANERA):", font=get_font(15, True), fill=(255, 185, 95))
draw4.text((1125, y_n_left - 223), "Vivienda pequeña de 2 Plantas (Parcela 9, <=8,50m)", font=get_font(14, True), fill=(240, 240, 245))
draw4.text((1125, y_n_left - 203), "apoyada en MEDIANERA contra el acceso vehicular", font=get_font(14, True), fill=(255, 140, 140))

# 4) PASAJE O CALLE ROCHA (X: 1265 to 1355 -> PASANDO LA ULTIMA VIVIENDA DE 2 PLANTAS, EN EL EXTREMO FINAL DE LA CALLE Y SOBRE EL BARRANCO)
y_rocha = street_y(1310)
draw4.rectangle([1265, y_rocha - 18, 1355, y_rocha], fill=(85, 125, 85), outline=(160, 240, 160), width=2)
draw4.line([(1310, y_rocha - 125), (1310, y_rocha - 20)], fill=(150, 245, 160), width=3)
draw4.text((1280, y_rocha - 175), "4. PASAJE / CALLE ROCHA:", font=get_font(15, True), fill=(150, 245, 160))
draw4.text((1280, y_rocha - 155), "Pasando la ultima vivienda, en el", font=get_font(13, True), fill=(225, 240, 225))
draw4.text((1280, y_rocha - 137), "extremo final s/ el barranco", font=get_font(13, False), fill=(225, 240, 225))

# 5) BARRANCA NATURAL + ESCALERA EN ZIG-ZAG BAJANDO A LA COSTANERA (X: 1355 to 1840)
y_cliff_top = street_y(1355) # 1515
y_cost_base = 1645
draw4.polygon([
    (1355, y_cliff_top),
    (1450, 1545),
    (1555, 1595),
    (1650, y_cost_base),
    (1840, y_cost_base),
    (1840, 1675),
    (1355, 1675)
], fill=(42, 82, 52), outline=(110, 195, 125), width=2)

# Zig-zag pedestrian staircase descending from X=1355, Y=1515 down to X=1645, Y=1645
zz_points = [(1355, y_cliff_top), (1425, 1538), (1395, 1562), (1495, 1590), (1465, 1614), (1585, 1632), (1645, y_cost_base)]
draw4.line(zz_points, fill=(255, 220, 110), width=4)
for px, py in zz_points:
    draw4.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 240, 150))

draw4.text((1445, 1480), "5. ESCALERA PEATONAL EN ZIG-ZAG:", font=get_font(15, True), fill=(255, 220, 110))
draw4.text((1445, 1500), "Baja desde el final de la calle por la", font=get_font(13, True), fill=(230, 238, 245))
draw4.text((1445, 1518), "barranca hasta la Av. Costanera", font=get_font(13, False), fill=(230, 238, 245))

# Mini Costanera + Talud >=1.5m + Rio at the toe of the cliff (X: 1645 to 1850)
draw4.rectangle([1645, y_cost_base - 8, 1775, y_cost_base], fill=(90, 95, 105), outline=(180, 190, 205))
draw4.rectangle([1735, y_cost_base - 9, 1755, y_cost_base], fill=(35, 165, 85)) # green bike lane
draw4.polygon([(1775, y_cost_base), (1800, y_cost_base + 24), (1775, y_cost_base + 24)], fill=(115, 92, 70)) # talud >= 1.5m
draw4.rectangle([1800, y_cost_base + 18, 1855, y_cost_base + 32], fill=(28, 105, 180), outline=(120, 200, 255))
draw4.text((1640, y_cost_base - 30), "7. Paseo Costanera + Bicisenda Verde", font=get_font(12, True), fill=(150, 240, 175))
draw4.text((1640, y_cost_base - 16), "+ Talud piedras (>=1,5m) -> Rio Parana", font=get_font(12, False), fill=(140, 210, 255))

lam4_art = os.path.join(OUT_DIR, "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png")
lam4_repo = os.path.join(REPO_LAM_DIR, "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png")
lam4.save(lam4_art)
lam4.save(lam4_repo)

prev4 = lam4.copy()
prev4.thumbnail((920, 660))
prev4.save(os.path.join(OUT_DIR, "preview_lamina4_v31_corregida.jpg"), quality=58)
print("Guardada preview_lamina4_v31_corregida.jpg:", os.path.getsize(os.path.join(OUT_DIR, "preview_lamina4_v31_corregida.jpg")))
