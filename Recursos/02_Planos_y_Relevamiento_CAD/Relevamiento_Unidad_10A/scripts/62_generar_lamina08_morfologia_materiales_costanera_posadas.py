import os
from PIL import Image, ImageDraw, ImageFont

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
ROOT_DIR = r"c:\Proyecto Antigravity Edmon"
COST_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Costanera_Posadas_Real"

def get_font(size, bold=False):
    names = ["arialbd.ttf", "segoeuib.ttf", "calibrib.ttf"] if bold else ["arial.ttf", "segoeui.ttf", "calibri.ttf"]
    for n in names:
        p = os.path.join(r"C:\Windows\Fonts", n)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

W, H = 2400, 1650
img = Image.new("RGB", (W, H), (14, 18, 24))
draw = ImageDraw.Draw(img)

f_h1 = get_font(27, True)
f_h2 = get_font(19, True)
f_h3 = get_font(15, True)
f_body = get_font(13, False)
f_sm = get_font(12, False)
f_xs = get_font(11, True)

# Header
draw.rectangle([0, 0, W, 86], fill=(20, 26, 36))
draw.line([0, 85, W, 85], fill=(218, 165, 32), width=3)
draw.text((35, 16), "LÁMINA 08 (V3.6) — MORFOLOGÍA, MATERIALES, DISEÑO Y VISTAS REALES DE LA COSTANERA DE POSADAS", fill=(255, 215, 100), font=f_h1)
draw.text((35, 52), "Relevamiento Forense de 11 Fotografías Reales en Proximidades de Torre Edmon y el Anfiteatro: Solado Terracota/Crema, Bicisenda Verde, Barandas, Talud Basáltico y Boulevard", fill=(195, 210, 230), font=f_body)

# ==============================================================================
# PANEL 1 (TOP LEFT): SOLADO, BICISENDA, MOBILIARIO Y FAROLAS (caption.jpg + images 1)
# ==============================================================================
p1 = [30, 105, 1180, 910]
draw.rectangle(p1, fill=(22, 28, 38), outline=(80, 150, 230), width=2)
draw.rectangle([p1[0], p1[1], p1[2], p1[1]+42], fill=(28, 44, 68))
draw.text((p1[0]+18, p1[1]+10), "1. ANATOMÍA DEL PASEO COSTERO: SOLADO TERRACOTA/CREMA, BICISENDA, BANCOS Y FAROLAS", fill=(130, 200, 255), font=f_h2)

cap_path = os.path.join(COST_DIR, "caption.jpg")
im1_path = os.path.join(COST_DIR, "images (1).jpg")
im5_path = os.path.join(COST_DIR, "images (5).jpg")

sx, sy = p1[0]+20, p1[1]+55
if os.path.exists(cap_path):
    im_cap = Image.open(cap_path).convert("RGB").resize((715, 660), Image.Resampling.LANCZOS)
    img.paste(im_cap, (sx, sy))
    draw.rectangle([sx, sy, sx+715, sy+660], outline=(100, 160, 220), width=2)

    # Callout [1] Solado Baldosas Calcáreas Terracota + Guardas Crema
    draw.rectangle([sx+145, sy+525, sx+695, sy+645], fill=(18, 26, 38), outline=(255, 165, 80), width=2)
    draw.text((sx+155, sy+533), "[1] SOLADO PEATONAL IDENTITARIO (~3,50 a 4,50 m):", fill=(255, 185, 100), font=f_xs)
    draw.text((sx+155, sy+552), "• Baldosas calcáreas estriadas antideslizantes en ROJO TERRACOTA (#A8483B)", fill=(235, 242, 250), font=f_sm)
    draw.text((sx+155, sy+570), "• Grandes guardas rectangulares concéntricas en CREMA / BLANCO HUESO (#E2D8C5)", fill=(255, 235, 185), font=f_sm)
    draw.text((sx+155, sy+588), "• Fajas transversales gris oscuro modulando el ritmo longitudinal del paseo", fill=(210, 220, 235), font=f_sm)

    # Callout [2] Bicisenda Verde + Bancos + Cazuelas
    draw.rectangle([sx+305, sy+245, sx+700, sy+365], fill=(16, 36, 28), outline=(90, 235, 145), width=2)
    draw.text((sx+315, sy+253), "[2] BICISENDA VERDE, BANCOS Y CAZUELAS:", fill=(110, 245, 165), font=f_xs)
    draw.text((sx+315, sy+272), "• Senda de bicicletas pintada en VERDE (#3B6E4C) junto a calzada", fill=(235, 245, 240), font=f_sm)
    draw.text((sx+315, sy+290), "• Bancos de listones de madera negra/oscura con patas cilíndricas", fill=(235, 245, 240), font=f_sm)
    draw.text((sx+315, sy+308), "  blancas mirando al río + cazuelas cuadradas de césped y chivatos", fill=(255, 225, 120), font=f_sm)
    draw.line([sx+480, sy+365, sx+460, sy+415], fill=(90, 235, 145), width=2)

    # Callout [3] Farola Peatonal Verde + Puente Internacional
    draw.rectangle([sx+15, sy+18, sx+435, sy+130], fill=(18, 28, 42), outline=(120, 210, 255), width=2)
    draw.text((sx+25, sy+25), "[3] FAROLAS PEATONALES VERDES Y PUENTE AL FONDO:", fill=(130, 220, 255), font=f_xs)
    draw.text((sx+25, sy+44), "• Columna cilíndrica metálica VERDE OSCURO (#1E4628, h ~3,4 m)", fill=(140, 245, 175), font=f_sm)
    draw.text((sx+25, sy+62), "  con cabezal troncocónico invertido y sombrero superior oscuro", fill=(235, 242, 250), font=f_sm)
    draw.text((sx+25, sy+80), "• Al fondo sobre el agua (Oeste): silueta blanca atirantada del", fill=(220, 235, 245), font=f_sm)
    draw.text((sx+25, sy+98), "  Puente Internacional San Roque González de Santa Cruz", fill=(255, 225, 110), font=f_sm)

if os.path.exists(im1_path):
    im_a = Image.open(im1_path).convert("RGB").resize((380, 320), Image.Resampling.LANCZOS)
    img.paste(im_a, (sx+730, sy))
    draw.rectangle([sx+730, sy, sx+1110, sy+320], outline=(255, 180, 90), width=2)
    draw.rectangle([sx+736, sy+6, sx+1104, sy+34], fill=(18, 26, 38))
    draw.text((sx+744, sy+11), "Atardecer Dorado: Guardas Crema + Chivato (images 1)", fill=(255, 210, 115), font=f_xs)

if os.path.exists(im5_path):
    im_b = Image.open(im5_path).convert("RGB").resize((380, 325), Image.Resampling.LANCZOS)
    img.paste(im_b, (sx+730, sy+335))
    draw.rectangle([sx+730, sy+335, sx+1110, sy+660], outline=(120, 195, 255), width=2)
    draw.rectangle([sx+736, sy+341, sx+1104, sy+369], fill=(18, 26, 38))
    draw.text((sx+744, sy+346), "Hora Azul: Farolas Verdes Encendidas 3000K (images 5)", fill=(140, 215, 255), font=f_xs)

draw.text((p1[0]+20, p1[3]-28), "Fuentes: caption.jpg (1024×768), images (1).jpg e images (5).jpg · Vereda Paseo Costero frente al Río Paraná", fill=(180, 205, 235), font=f_xs)

# ==============================================================================
# PANEL 2 (TOP RIGHT): TALUD DE PIEDRA BASÁLTICA, BLOQUES ARTICULADOS Y BARANDAS
# ==============================================================================
p2 = [1210, 105, 2370, 910]
draw.rectangle(p2, fill=(22, 28, 38), outline=(80, 210, 140), width=2)
draw.rectangle([p2[0], p2[1], p2[2], p2[1]+42], fill=(20, 52, 38))
draw.text((p2[0]+18, p2[1]+10), "2. TALUD COSTERO (~1,5–2,5 m), ESCOLLERA DE PIEDRA BASÁLTICA, BLOQUES Y BARANDAS", fill=(120, 245, 175), font=f_h2)

w800_path = os.path.join(COST_DIR, "68ea5dc2884e0__800x800.webp")
j2472_path = os.path.join(COST_DIR, "2472_1322098044.jpg")
cx, cy = p2[0]+25, p2[1]+55

if os.path.exists(w800_path):
    im_w = Image.open(w800_path).convert("RGB").resize((550, 660), Image.Resampling.LANCZOS)
    img.paste(im_w, (cx, cy))
    draw.rectangle([cx, cy, cx+550, cy+660], outline=(80, 210, 140), width=2)

    draw.rectangle([cx+12, cy+12, cx+538, cy+120], fill=(18, 28, 40), outline=(110, 235, 175), width=2)
    draw.text((cx+22, cy+19), "[A] ESCOLLERA DE PIEDRA BASÁLTICA + BARANDA METÁLICA GRIS:", fill=(120, 245, 180), font=f_xs)
    draw.text((cx+22, cy+38), "• Talud de piedra mora/basalto negro partido angular con vegetación", fill=(235, 242, 250), font=f_sm)
    draw.text((cx+22, cy+56), "  rastrera entre rocas + paños de bloques articulados de hormigón al fondo", fill=(235, 242, 250), font=f_sm)
    draw.text((cx+22, cy+74), "• Baranda Tipo B: parantes de acero gris claro abulonados al cordón de", fill=(210, 225, 240), font=f_sm)
    draw.text((cx+22, cy+92), "  hormigón, pasamanos tubular superior y 3 caños horizontales intermedios", fill=(255, 225, 115), font=f_sm)

if os.path.exists(j2472_path):
    im_j = Image.open(j2472_path).convert("RGB").resize((545, 660), Image.Resampling.LANCZOS)
    img.paste(im_j, (cx+565, cy))
    draw.rectangle([cx+565, cy, cx+1110, cy+660], outline=(255, 185, 80), width=2)

    draw.rectangle([cx+577, cy+12, cx+1098, cy+120], fill=(18, 28, 40), outline=(255, 195, 90), width=2)
    draw.text((cx+587, cy+19), "[B] TALUD EN BLOQUES DE HORMIGÓN + BARANDA MADERA/CAÑO:", fill=(255, 215, 95), font=f_xs)
    draw.text((cx+587, cy+38), "• Talud inclinado (~30°-35°, desnivel 1,50 a 2,50 m hasta el agua)", fill=(235, 242, 250), font=f_sm)
    draw.text((cx+587, cy+56), "  revestido en manta continua de bloques articulados de hormigón ocre", fill=(235, 242, 250), font=f_sm)
    draw.text((cx+587, cy+74), "• Baranda Tipo A: parantes inclinados hacia la vereda, ancho pasamanos", fill=(210, 225, 240), font=f_sm)
    draw.text((cx+587, cy+92), "  superior plano de madera dura / hormigón y caños intermedios", fill=(130, 235, 180), font=f_sm)

draw.text((p2[0]+25, p2[3]-28), "Fuentes: 68ea5dc2884e0__800x800.webp y 2472_1322098044.jpg · Borde costero curvo, defensas costeras y skyline sobre la barranca", fill=(160, 235, 190), font=f_xs)

# ==============================================================================
# PANEL 3 (BOTTOM LEFT): SECCIÓN VIAL EN CURVA, BOULEVARD, LAPACHOS Y CORTE 7 FRANJAS
# ==============================================================================
p3 = [30, 930, 1180, 1620]
draw.rectangle(p3, fill=(20, 25, 34), outline=(90, 140, 210), width=2)
draw.rectangle([p3[0], p3[1], p3[2], p3[1]+40], fill=(28, 42, 64))
draw.text((p3[0]+18, p3[1]+9), "3. TRAZA VIAL, BOULEVARD DE PALMERAS, BARRANCA CON LAPACHOS Y PERFIL DE 7 FRANJAS", fill=(130, 200, 255), font=f_h2)

im2_p = os.path.join(COST_DIR, "images (2).jpg")
im3_p = os.path.join(COST_DIR, "images (3).jpg")
av_p = os.path.join(COST_DIR, "video_preview_0000.avif_conv.jpg")
if not os.path.exists(av_p):
    av_p = os.path.join(BRAIN_DIR, "cost_video_preview_0000_prev.jpg")

bx, by = p3[0]+20, p3[1]+52
if os.path.exists(im2_p):
    i2 = Image.open(im2_p).convert("RGB").resize((360, 240), Image.Resampling.LANCZOS)
    img.paste(i2, (bx, by))
    draw.rectangle([bx, by, bx+360, by+240], outline=(255, 150, 200), width=2)
    draw.rectangle([bx+6, by+6, bx+354, by+32], fill=(18, 24, 34))
    draw.text((bx+12, by+10), "A. Barranca con Lapachos Rosados + Boulevard (images 2)", fill=(255, 180, 220), font=f_xs)

if os.path.exists(im3_p):
    i3 = Image.open(im3_p).convert("RGB").resize((360, 240), Image.Resampling.LANCZOS)
    img.paste(i3, (bx+375, by))
    draw.rectangle([bx+375, by, bx+735, by+240], outline=(255, 215, 80), width=2)
    draw.rectangle([bx+381, by+6, bx+729, by+32], fill=(18, 24, 34))
    draw.text((bx+387, by+10), "B. Doble Vía + Boulevard Palmeras al Atardecer (images 3)", fill=(255, 220, 100), font=f_xs)

if os.path.exists(av_p):
    i_av = Image.open(av_p).convert("RGB").resize((360, 240), Image.Resampling.LANCZOS)
    img.paste(i_av, (bx+750, by))
    draw.rectangle([bx+750, by, bx+1110, by+240], outline=(100, 235, 175), width=2)
    draw.rectangle([bx+756, by+6, bx+1104, by+32], fill=(18, 24, 34))
    draw.text((bx+762, by+10), "C. Dron Costanera + Anfiteatro + Lote Edmon (video_preview)", fill=(120, 245, 180), font=f_xs)

# Architectural Cross-Section Diagram of the 7 Strips of Av. Costanera (bx, by+255 to bx+1110, p3[3]-15)
sx0, sy0, sw, sh = bx, by+255, 1110, 365
draw.rectangle([sx0, sy0, sx0+sw, sy0+sh], fill=(15, 20, 28), outline=(90, 140, 200), width=2)
draw.text((sx0+16, sy0+10), "CORTE TRANSVERSAL CANÓNICO DE LAS 7 FRANJAS DE LA AV. COSTANERA DE POSADAS (SUR / BARRANCA ───► NORTE / RÍO PARANÁ):", fill=(255, 215, 90), font=f_h3)

# Draw the 7 strips horizontally from left (1. Barranca/Vereda interna) to right (7. Talud/Río)
strips = [
    ("1. BARRANCA +\nVEREDA INTERNA", "Talud verde + Lapachos\nrosados / Mural Anfiteatro\n+ Vereda ~1,5m cordón amar.", 165, (42, 85, 52), (255, 180, 215)),
    ("2. CALZADA SUR\n(2 CARRILES)", "Asfalto gris oscuro\n2 carriles (mano Este)\nlínea blanca discontinua", 150, (52, 58, 68), (220, 230, 245)),
    ("3. BOULEVARD\nCENTRAL (~2,5m)", "Cordón amarillo vial +\ncésped + Palmeras Pindó\n+ Columnas altas en 'V'", 150, (48, 110, 58), (255, 225, 90)),
    ("4. CALZADA NORTE +\nESTACIONAMIENTO", "2 carriles (mano Oeste)\n+ franja estacionamiento\njunto al paseo costero", 165, (52, 58, 68), (220, 230, 245)),
    ("5. BICISENDA VERDE\n+ BANCOS/CAZUELAS", "Bicisenda verde #3B6E4C\n+ cazuelas con chivatos\n+ bancos listones negros", 155, (59, 110, 76), (130, 250, 175)),
    ("6. PASEO COSTERO\n(~3,5–4,5m) + BARANDA", "Baldosas terracota #A8483B\ncon guardas crema #E2D8C5\n+ farola verde + baranda", 170, (168, 72, 59), (255, 235, 185)),
    ("7. TALUD (1,5–2,5m)\n+ RÍO PARANÁ", "Bloques hormigón ocre +\nescollera piedra basáltica\nnegra hasta el agua", 135, (28, 82, 132), (130, 215, 255)),
]

cur_x = sx0 + 10
for title, desc, w_st, bg_col, txt_col in strips:
    draw.rectangle([cur_x, sy0+42, cur_x+w_st-6, sy0+sh-12], fill=bg_col, outline=(200, 215, 235), width=2)
    y_t = sy0 + 52
    for tl in title.split("\n"):
        draw.text((cur_x+8, y_t), tl, fill=txt_col, font=f_xs)
        y_t += 16
    draw.line([cur_x+6, y_t+4, cur_x+w_st-12, y_t+4], fill=(220, 230, 240), width=1)
    y_d = y_t + 14
    for dl in desc.split("\n"):
        draw.text((cur_x+8, y_d), dl, fill=(245, 248, 252), font=f_sm)
        y_d += 18
    cur_x += w_st

# ==============================================================================
# PANEL 4 (BOTTOM RIGHT): ESPECIFICACIÓN KIMI 3.1 (SECCIÓN 12 — V3.6)
# ==============================================================================
p4 = [1210, 930, 2370, 1620]
draw.rectangle(p4, fill=(20, 25, 34), outline=(218, 165, 32), width=2)
draw.rectangle([p4[0], p4[1], p4[2], p4[1]+40], fill=(52, 42, 22))
draw.text((p4[0]+18, p4[1]+9), "4. SISTEMA DE CONOCIMIENTO DE LA COSTANERA (SECCIÓN 12 — V3.6): MATERIALES Y GATES", fill=(255, 215, 90), font=f_h2)

tx, ty = p4[0]+22, p4[1]+52
blocks = [
    ("A. PALETA CROMÁTICA Y MATERIALIDAD PBR EXACTA DE LA COSTANERA DE POSADAS", (255, 215, 90), [
        "• Solado Paseo Costero: Baldosas calcáreas estriadas ROJO TERRACOTA (#A8483B) + guardas rectangulares CREMA (#E2D8C5) + fajas grises (#4A4E54).",
        "• Bicisenda y Cordones: Bicisenda acrílica VERDE (#3B6E4C) con línea blanca discontinua; cordones de boulevard y barranca en AMARILLO VIAL (#E5B822).",
        "• Mobiliario e Iluminación: Bancos con listones de madera negra (#232325) y patas cilíndricas blancas (#ECEEEF); farolas peatonales de fuste",
        "  cilíndrico VERDE OSCURO (#1E4628, h ~3,40 m) con cabezal troncocónico invertido y luz cálida 3000K al atardecer; columnas viales altas en 'V'."
    ]),
    ("B. BARANDA COSTERA Y TALUD DE DEFENSA (1,50 A 2,50 m SOBRE EL NIVEL DEL RÍO PARANÁ)", (120, 240, 175), [
        "• Prohibición de Costanera a ras del agua: El paseo costero NUNCA toca el agua como un muelle plano; existe siempre un cordón de hormigón,",
        "  la baranda continua (~1,05 m de alto) y un TALUD INCLINADO (~30°–35°, de 1,50 a 2,50 m de desnivel) que baja hasta el Río Paraná.",
        "• Dos tipologías reales de talud y baranda en el tramo: (1) Manta de bloques articulados de hormigón ocre (#9E8462) con baranda de parantes",
        "  inclinados y pasamanos plano de madera/hormigón; y (2) Escollera de piedra basáltica negra partida (#2C2E33) con baranda metálica gris claro."
    ]),
    ("C. PAISAJISMO IDENTITARIO Y ATMÓSFERAS HORARIAS VERIFICADAS", (130, 205, 255), [
        "• Flora Real: Lapachos rosados (Handroanthus impetiginosus) en floración sobre el talud verde de la barranca; Chivatos / Flamboyanes de copa",
        "  aparasolada en cazuelas cuadradas a lo largo de la vereda; Palmeras Pindó alineadas en el boulevard central de césped.",
        "• Hitos Lejanos: Hacia el Oeste/Noroeste por la curva costera se divisa el Puente Internacional San Roque González de Santa Cruz; hacia el Sur,",
        "  sobre la barranca, el Anfiteatro Manuel A. Ramírez (al Este) y el edificio Torre Edmon (al Oeste, sobre calle Beato Roque González)."
    ]),
    ("D. CHECKLIST RED-TEAM DE VALIDACIÓN PARA RENDERS Y VIDEOS DE COSTANERA (8 GATES)", (255, 180, 95), [
        "[✓] 1. Solado rojo terracota con guardas rectangulares crema     | [✓] 5. Boulevard central con cordón amarillo, palmeras y luces en 'V'",
        "[✓] 2. Bicisenda verde + cazuelas cuadradas con chivatos         | [✓] 6. Talud de 1,5–2,5 m en piedra basáltica negra y bloques ocre",
        "[✓] 3. Bancos de listones oscuros y patas cilíndricas blancas    | [✓] 7. Barranca verde con lapachos rosados + vereda interna angosta",
        "[✓] 4. Farolas peatonales de columna verde oscuro (~3,4 m)       | [✓] 8. Torre Edmon SIEMPRE arriba en la barranca, nunca a nivel Costanera"
    ])
]

for title, col, lines in blocks:
    draw.text((tx, ty), title, fill=col, font=f_h3)
    ty += 22
    for ln in lines:
        draw.text((tx+8, ty), ln, fill=(228, 235, 245), font=f_body)
        ty += 19
    ty += 10

out_png = os.path.join(BRAIN_DIR, "08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png")
img.save(out_png, "PNG")
root_png = os.path.join(ROOT_DIR, "08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png")
img.save(root_png, "PNG")

prev = img.copy()
prev.thumbnail((1100, 756), Image.Resampling.LANCZOS)
prev_path = os.path.join(BRAIN_DIR, "preview_lamina8_v36_costanera.jpg")
prev.save(prev_path, "JPEG", quality=72, optimize=True)
print("Saved Lamina 08:", out_png, "Preview size:", os.path.getsize(prev_path), "bytes")
