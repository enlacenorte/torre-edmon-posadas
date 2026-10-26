import os
import json
from PIL import Image, ImageDraw, ImageFont

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
ROOT_DIR = r"c:\Proyecto Antigravity Edmon"
SV_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\streetview_anfiteatro_balanced_ya292_pi22_fo90.jpg"
SV_WIDE_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg"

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

f_h1 = get_font(28, True)
f_h2 = get_font(20, True)
f_h3 = get_font(16, True)
f_body = get_font(14, False)
f_sm = get_font(12, False)
f_xs = get_font(11, True)

# Header
draw.rectangle([0, 0, W, 86], fill=(20, 26, 36))
draw.line([0, 85, W, 85], fill=(218, 165, 32), width=3)
draw.text((35, 16), "LÁMINA 06 (V3.4 CORREGIDA) — ADQUISICIÓN FOTOGRAMÉTRICA: VISTA DESDE EXPLANADA SUPERIOR DEL ANFITEATRO", fill=(255, 215, 100), font=f_h1)
draw.text((35, 52), "Street View Verificado (https://maps.app.goo.gl/tkwMtuNneZoYSkT46 · GPS -27.3538357, -55.8935637): Edificio 3 plantas a la izq. · Árbol junto a medianera izq. frente al portón · Gradas a la der.", fill=(195, 210, 230), font=f_body)

# ==============================================================================
# PANEL 1 (TOP LEFT): CAPTURA REAL DE GOOGLE MAPS STREET VIEW CON ANOTACIONES
# ==============================================================================
p1 = [30, 105, 1180, 910]
draw.rectangle(p1, fill=(22, 28, 38), outline=(80, 150, 230), width=2)
draw.rectangle([p1[0], p1[1], p1[2], p1[1]+42], fill=(28, 44, 68))
draw.text((p1[0]+18, p1[1]+10), "1. FOTOGRAMA REAL STREET VIEW (EXPLANADA SUPERIOR DEL ANFITEATRO MIRANDO AL OESTE)", fill=(130, 200, 255), font=f_h2)

sv_src = SV_PATH if os.path.exists(SV_PATH) else SV_WIDE_PATH
if os.path.exists(sv_src):
    sv_im = Image.open(sv_src).convert("RGB")
    sv_im = sv_im.resize((1110, 660), Image.Resampling.LANCZOS)
    sx, sy = p1[0]+20, p1[1]+55
    img.paste(sv_im, (sx, sy))
    draw.rectangle([sx, sy, sx+1110, sy+660], outline=(100, 160, 220), width=2)

    # Dashed projection outline of where Future Torre Edmon rises:
    # Since the tree (x: 345..475) is in front of the left side of Torre Edmon (close to the party wall with the 3-story building at x=375),
    # Torre Edmon's 21m front extends from the party wall with the 3-story building (x=380) to the right (x=665)!
    ed_l, ed_r, ed_t, ed_b = sx+385, sx+675, sy+55, sy+485
    draw.rectangle([ed_l, ed_t, ed_r, ed_b], outline=(255, 215, 60), width=3)
    draw.rectangle([ed_l+6, ed_t+8, ed_r-6, ed_t+42], fill=(25, 32, 45))
    draw.text((ed_l+12, ed_t+16), "VOLUMEN FUTURO TORRE EDMON (PB+13+TERRAZA)", fill=(255, 220, 90), font=f_xs)

    # Callout [A] Left: Edificio 3 plantas lindero sur (x: 245..385)
    draw.rectangle([sx+245, sy+325, sx+382, sy+455], outline=(255, 160, 60), width=3)
    draw.rectangle([sx+20, sy+220, sx+368, sy+292], fill=(22, 28, 38), outline=(255, 160, 60), width=2)
    draw.text((sx+28, sy+227), "[A] A LA IZQUIERDA (SUR - PARCELA 17):", fill=(255, 180, 90), font=f_xs)
    draw.text((sx+28, sy+245), "Pequeño edificio de 3 plantas en medianera", fill=(230, 235, 245), font=f_sm)
    draw.text((sx+28, sy+263), "(PB ladrillo + 3 pisos balcones verde oliva)", fill=(230, 235, 245), font=f_sm)
    draw.line([sx+255, sy+292, sx+305, sy+325], fill=(255, 160, 60), width=2)

    # Callout [B] Left Foreground: Muro de piedra mora de la explanada
    draw.rectangle([sx+20, sy+525, sx+340, sy+585], fill=(22, 28, 38), outline=(180, 160, 140), width=2)
    draw.text((sx+28, sy+532), "[B] BORDE IZQ. EXPLANADA ANFITEATRO:", fill=(220, 200, 175), font=f_xs)
    draw.text((sx+28, sy+550), "Césped + muro de piedra mora/basalto", fill=(230, 235, 245), font=f_sm)

    # Callout [C] Árbol frente al edificio (cercano a la medianera izquierda con el edificio de 3 plantas, frente al portón)
    draw.rectangle([sx+345, sy+290, sx+540, sy+485], outline=(80, 220, 130), width=3)
    draw.rectangle([sx+355, sy+535, sx+755, sy+640], fill=(18, 36, 28), outline=(80, 220, 130), width=2)
    draw.text((sx+365, sy+543), "[C] ÁRBOL FRENTE AL EDIFICIO (JUNTO A MEDIANERA IZQ.):", fill=(110, 245, 155), font=f_xs)
    draw.text((sx+365, sy+563), "• Portón metálico de salida a calle Beato Roque González", fill=(235, 245, 240), font=f_sm)
    draw.text((sx+365, sy+581), "• Cruzando el portón: ÁRBOL emplazado en el sector izquierdo", fill=(255, 225, 120), font=f_sm)
    draw.text((sx+365, sy+599), "  del frente de Edmon (cercano a la medianera con el edificio", fill=(255, 225, 120), font=f_sm)
    draw.text((sx+365, sy+617), "  pequeño de 3 plantas y frente a la rampa peatonal izquierda)", fill=(255, 225, 120), font=f_sm)
    draw.line([sx+455, sy+535, sx+435, sy+485], fill=(80, 220, 130), width=2)

    # Callout [D] Right: Parte superior de las gradas del Anfiteatro
    draw.rectangle([sx+740, sy+480, sx+1080, sy+600], outline=(80, 200, 255), width=3)
    draw.rectangle([sx+725, sy+365, sx+1095, sy+455], fill=(18, 30, 48), outline=(80, 200, 255), width=2)
    draw.text((sx+735, sy+373), "[D] A LA DERECHA (PRIMER PLANO / MEDIO):", fill=(110, 215, 255), font=f_xs)
    draw.text((sx+735, sy+393), "Parte superior de las GRADAS DEL ANFITEATRO", fill=(255, 255, 255), font=f_sm)
    draw.text((sx+735, sy+411), "Manuel A. Ramírez + rampa de hormigón y vista", fill=(220, 235, 250), font=f_sm)
    draw.text((sx+735, sy+429), "al Río Paraná brillando entre árboles a la der.", fill=(130, 215, 255), font=f_sm)
    draw.line([sx+900, sy+455, sx+880, sy+480], fill=(80, 200, 255), width=2)

draw.text((p1[0]+20, p1[3]-28), "Coordenadas exactas del observador: Lat -27.3538357°, Lon -55.8935637° · Yaw 292° (Oeste-Noroeste) · Pitch +22° · FOV 90°", fill=(180, 205, 235), font=f_xs)

# ==============================================================================
# PANEL 2 (TOP RIGHT): COMPOSICIÓN ARQUITECTÓNICA VERIFICADA (TORRE EDMON INSERTADA)
# ==============================================================================
p2 = [1210, 105, 2370, 910]
draw.rectangle(p2, fill=(22, 28, 38), outline=(80, 210, 140), width=2)
draw.rectangle([p2[0], p2[1], p2[2], p2[1]+42], fill=(20, 52, 38))
draw.text((p2[0]+18, p2[1]+10), "2. COMPOSICIÓN CANÓNICA: TORRE EDMON VISTA DESDE LA EXPLANADA DEL ANFITEATRO", fill=(120, 245, 175), font=f_h2)

if os.path.exists(sv_src):
    comp_im = Image.open(sv_src).convert("RGB").resize((1110, 660), Image.Resampling.LANCZOS)
    base_rgba = comp_im.convert("RGBA")
    tower_layer = Image.new("RGBA", (1110, 660), (0, 0, 0, 0))
    td = ImageDraw.Draw(tower_layer)

    # Torre Edmon starts right at the party wall with the 3-story neighbor (tx_l = 385)
    # and extends rightwards (North), with the tree at x: 350..520 in front of its left/ramp side!
    tx_l, tx_m, tx_r = 385, 575, 650
    ty_top = 58     # Roof of 14th floor (S.U.M. / Infinity Pool / Gym)
    ty_p13 = 96     # Top of 13th floor
    ty_p1 = 426     # Bottom of 1st floor (above Double-Height PB)
    ty_pb = 482     # Street level on Beato Roque González (behind gate)

    # East facade body (Pisos 1 to 13)
    td.rectangle([tx_l, ty_p13, tx_m, ty_p1], fill=(232, 236, 242, 255), outline=(170, 180, 195, 255), width=2)
    # North balcony projection body (3/4 perspective on the right side, Pisos 1 to 13)
    td.polygon([(tx_m, ty_p13), (tx_r, ty_p13+12), (tx_r, ty_p1+6), (tx_m, ty_p1)], fill=(195, 215, 232, 255), outline=(150, 175, 195, 255))

    # 14th Floor Rooftop Terrace (S.U.M. + Infinity Pool + Gym) at the top
    td.rectangle([tx_l, ty_top, tx_m, ty_p13], fill=(42, 50, 64, 255), outline=(255, 215, 90, 255), width=2)
    td.polygon([(tx_m, ty_top), (tx_r, ty_top+10), (tx_r, ty_p13+12), (tx_m, ty_p13)], fill=(65, 155, 215, 245), outline=(255, 215, 90, 255))
    td.rectangle([tx_l+12, ty_top+10, tx_m-12, ty_p13-4], fill=(255, 205, 125, 230))
    td.rectangle([tx_l-4, ty_top-6, tx_m+4, ty_top+4], fill=(245, 245, 248, 255))

    # 13 identical apartment floors (Pisos 1° a 13°)
    fl_h = (ty_p1 - ty_p13) / 13.0
    for i in range(13):
        y0 = int(ty_p13 + i * fl_h)
        y1 = int(ty_p13 + (i + 1) * fl_h)
        td.rectangle([tx_l, y0, tx_m, y0+5], fill=(248, 248, 250, 255))
        td.rectangle([tx_l+14, y0+7, tx_l+56, y1-3], fill=(48, 58, 72, 255))
        td.rectangle([tx_l+18, y0+9, tx_l+52, y1-5], fill=(245, 195, 120, 165))
        td.rectangle([tx_l+78, y0+7, tx_l+122, y1-3], fill=(45, 55, 68, 255))
        td.rectangle([tx_l+140, y0+7, tx_m-14, y1-3], fill=(52, 62, 76, 255))
        td.rectangle([tx_l+144, y0+9, tx_m-18, y1-5], fill=(250, 200, 125, 190))

        for fx in [tx_l+66, tx_l+130]:
            td.line([fx, y0, fx, y1], fill=(252, 252, 255, 255), width=3)

        dy_r0 = int(y0 + 12 * (1 - i/13.0) + 6 * (i/13.0))
        dy_r1 = int(y1 + 12 * (1 - (i+1)/13.0) + 6 * ((i+1)/13.0))
        td.polygon([(tx_m, y1-4), (tx_r, dy_r1-4), (tx_r, dy_r1), (tx_m, y1)], fill=(250, 250, 252, 255))
        td.polygon([(tx_m, y1-14), (tx_r, dy_r1-13), (tx_r, dy_r1-4), (tx_m, y1-4)], fill=(135, 205, 245, 210))

    # Double-Height PB (Hall de Acceso Jerárquico + rampa izquierda detrás del árbol)
    td.rectangle([tx_l, ty_p1, tx_m, ty_pb], fill=(35, 42, 52, 240), outline=(210, 180, 110, 255), width=2)
    td.rectangle([tx_l+25, ty_p1+8, tx_m-20, ty_pb-6], fill=(255, 200, 115, 210))

    # Occlusion mask from original Street View so the tree near the left party wall and the gate stay in front!
    comp_px = comp_im.load()
    tw_px = tower_layer.load()
    for y in range(260, 490):
        for x in range(380, 655):
            r, g, b = comp_px[x, y]
            is_sky = (b > 175 and r > 135 and g > 155)
            if not is_sky and y > 280:
                tr, tg, tb, ta = tw_px[x, y]
                if ta > 0:
                    tw_px[x, y] = (tr, tg, tb, 50 if y > 335 else 105)

    merged = Image.alpha_composite(base_rgba, tower_layer).convert("RGB")
    cx, cy = p2[0]+25, p2[1]+55
    img.paste(merged, (cx, cy))
    draw.rectangle([cx, cy, cx+1110, cy+660], outline=(80, 210, 140), width=2)

    # Callout 1: Piso 14 Terraza SUM / Piscina / Gym
    draw.rectangle([cx+680, cy+42, cx+1090, cy+115], fill=(18, 32, 46), outline=(255, 215, 80), width=2)
    draw.text((cx+690, cy+49), "TOPE SUPERIOR (PISO 14° - COTA ~+147,5 m):", fill=(255, 220, 90), font=f_xs)
    draw.text((cx+690, cy+68), "Terraza S.U.M., Piscina Infinita y Gym en la cima", fill=(235, 245, 255), font=f_sm)
    draw.text((cx+690, cy+86), "con vista frontal al Río Paraná (hacia la derecha)", fill=(130, 220, 255), font=f_sm)
    draw.line([cx+650, cy+75, cx+680, cy+75], fill=(255, 215, 80), width=2)

    # Callout 2: 13 Plantas Iguales + Balcones al Río
    draw.rectangle([cx+680, cy+140, cx+1090, cy+240], fill=(18, 32, 46), outline=(100, 220, 165), width=2)
    draw.text((cx+690, cy+148), "FUSTE DE 13 PLANTAS IGUALES (PISOS 1° A 13°):", fill=(120, 245, 175), font=f_xs)
    draw.text((cx+690, cy+168), "• Fachada Este sobre Beato Roque González", fill=(235, 245, 255), font=f_sm)
    draw.text((cx+690, cy+186), "• Escorzo derecho: 13 balcones corridos de", fill=(235, 245, 255), font=f_sm)
    draw.text((cx+690, cy+204), "  12,24×2,78 m mirando al Norte (Río Paraná)", fill=(130, 220, 255), font=f_sm)
    draw.line([cx+650, cy+190, cx+680, cy+190], fill=(100, 220, 165), width=2)

    # Callout 3: Left Neighbor + Tree next to party wall
    draw.rectangle([cx+18, cy+145, cx+365, cy+245], fill=(22, 28, 38), outline=(255, 165, 70), width=2)
    draw.text((cx+28, cy+153), "MEDIANERA SUR + ÁRBOL EN SECTOR IZQUIERDO:", fill=(255, 185, 95), font=f_xs)
    draw.text((cx+28, cy+173), "• Edificio de 3 plantas a la izq. llega al ~Piso 2°/3°", fill=(235, 240, 248), font=f_sm)
    draw.text((cx+28, cy+191), "• El árbol se ubica frente al sector izquierdo de", fill=(120, 245, 175), font=f_sm)
    draw.text((cx+28, cy+209), "  Torre Edmon, cercano a esa medianera Sur", fill=(120, 245, 175), font=f_sm)
    draw.line([cx+365, cy+195, cx+385, cy+310], fill=(255, 165, 70), width=2)

    # Callout 4: Z-buffer summary
    draw.rectangle([cx+340, cy+550, cx+1090, cy+640], fill=(16, 30, 26), outline=(90, 225, 145), width=2)
    draw.text((cx+352, cy+558), "COMPOSICIÓN DE CAPAS (Z-BUFFER REAL DESDE EXPLANADA DEL ANFITEATRO):", fill=(120, 245, 175), font=f_xs)
    draw.text((cx+352, cy+578), "1° Plano: Explanada + Muro de piedra mora (izq.) + Parte superior de Gradas del Anfiteatro (der.)", fill=(235, 245, 240), font=f_sm)
    draw.text((cx+352, cy+596), "Plano Medio: Portón de salida + Árbol cercano a la medianera izquierda (frente a rampa peatonal)", fill=(255, 225, 120), font=f_sm)
    draw.text((cx+352, cy+614), "Fondo Principal: Torre Edmon (PB+13+Terraza) emergiendo entre el edificio de 3 plantas y el río", fill=(130, 220, 255), font=f_sm)

draw.text((p2[0]+25, p2[3]-28), "Óptica recomendada para Render Canónico CAM_EXT_02: Lente Tilt-Shift 20-24 mm (Shift Vertical +12 mm) · Hora Dorada Vespertina (Sol Oeste)", fill=(160, 235, 190), font=f_xs)

# ==============================================================================
# PANEL 3 (BOTTOM LEFT): PLANTA URBANA DEL CONO VISUAL (ÁRBOL CORREGIDO A LA IZQ.)
# ==============================================================================
p3 = [30, 930, 1180, 1620]
draw.rectangle(p3, fill=(20, 25, 34), outline=(90, 140, 210), width=2)
draw.rectangle([p3[0], p3[1], p3[2], p3[1]+40], fill=(28, 42, 64))
draw.text((p3[0]+18, p3[1]+9), "3. PLANTA TÉCNICA DEL CONO VISUAL (ÁRBOL JUNTO A MEDIANERA IZQUIERDA CON EDIFICIO 3P)", fill=(130, 200, 255), font=f_h2)

ox, oy = p3[0]+40, p3[1]+55
dw, dh = 1070, 560
draw.rectangle([ox, oy, ox+dw, oy+dh], fill=(16, 22, 30), outline=(60, 80, 110), width=1)

# Far Right (North): Río Paraná
draw.rectangle([ox+865, oy+10, ox+1060, oy+550], fill=(22, 68, 115))
draw.text((ox+888, oy+45), "RÍO PARANÁ", fill=(130, 215, 255), font=f_h3)
draw.text((ox+883, oy+70), "(al Norte / Derecha)", fill=(190, 230, 255), font=f_sm)

# Barranca + Pasaje Rocha + Escalera Zig-Zag (x: 760..865)
draw.rectangle([ox+760, oy+10, ox+865, oy+550], fill=(32, 62, 42))
draw.text((ox+768, oy+120), "BARRANCA +", fill=(130, 235, 160), font=f_xs)
draw.text((ox+768, oy+138), "PASAJE ROCHA", fill=(255, 220, 110), font=f_xs)
draw.text((ox+768, oy+156), "+ ESCALERA", fill=(255, 220, 110), font=f_xs)
draw.text((ox+768, oy+174), "ZIG-ZAG", fill=(255, 220, 110), font=f_xs)

# Street Calle Beato Roque González (horizontal strip at y: 235..315)
draw.rectangle([ox+40, oy+235, ox+760, oy+315], fill=(48, 54, 64), outline=(110, 125, 145), width=1)
draw.text((ox+420, oy+288), "CALLE BEATO ROQUE GONZÁLEZ (Baja de Izq./Sur ──► a Der./Norte)", fill=(255, 215, 90), font=f_xs)

# Bottom Zone (y: 315..550): EXPLANADA SUPERIOR DEL ANFITEATRO MANUEL A. RAMÍREZ
draw.rectangle([ox+120, oy+315, ox+760, oy+545], fill=(42, 48, 56), outline=(140, 165, 195), width=2)

# Left of Esplanade: Muro de piedra mora/basalto + césped
draw.rectangle([ox+120, oy+325, ox+305, oy+535], fill=(46, 78, 48), outline=(140, 110, 85), width=3)
draw.text((ox+132, oy+415), "Muro de piedra mora + césped", fill=(225, 235, 220), font=f_sm)
draw.text((ox+132, oy+435), "(Borde Sur Explanada)", fill=(185, 210, 185), font=f_sm)

# Right of Esplanade: Rampa de hormigón + PARTE SUPERIOR DE LAS GRADAS DEL ANFITEATRO
for g in range(5):
    draw.arc([ox+545+g*22, oy+325+g*12, ox+785+g*15, oy+540], start=170, end=275, fill=(95, 195, 250), width=5)

# Camera position inside the Upper Esplanade (x: ox+435, y: oy+505)
cam_x, cam_y = ox+435, oy+505
# Draw optical cone rays FIRST so labels sit cleanly on top of them!
draw.line([cam_x, cam_y, ox+195, oy+85], fill=(255, 215, 70), width=2)
draw.line([cam_x, cam_y, ox+725, oy+85], fill=(255, 215, 70), width=2)
# Central green ray passing directly through PORTÓN SALIDA -> ÁRBOL JUNTO A MEDIANERA IZQ. -> TORRE EDMON!
draw.line([cam_x, cam_y, ox+355, oy+40], fill=(100, 240, 170), width=3)

# Label on top of Gradas
draw.rectangle([ox+555, oy+360, ox+752, oy+422], fill=(22, 34, 52), outline=(95, 195, 250), width=1)
draw.text((ox+563, oy+367), "PARTE SUPERIOR DE LAS", fill=(120, 215, 255), font=f_xs)
draw.text((ox+563, oy+385), "GRADAS DEL ANFITEATRO", fill=(255, 255, 255), font=f_sm)
draw.text((ox+563, oy+403), "(a la derecha del cuadro)", fill=(190, 225, 250), font=f_sm)

# Compass indicator
draw.rectangle([ox+15, oy+15, ox+275, oy+85], fill=(24, 32, 46), outline=(255, 215, 80), width=1)
draw.text((ox+23, oy+22), "ORIENTACIÓN DEL DIAGRAMA:", fill=(255, 215, 80), font=f_xs)
draw.text((ox+23, oy+40), "↑ ARRIBA: OESTE (Torre Edmon N° 414)", fill=(230, 240, 255), font=f_sm)
draw.text((ox+23, oy+58), "← IZQ: SUR (3 plantas) | → DER: NORTE (Río)", fill=(190, 215, 240), font=f_sm)

# Top Zone (y: 25..235): West side of Beato Roque González
# 1. Left (South): Edificio 3 plantas (Parcela 17, x: 185..320, y: 65..235)
draw.rectangle([ox+185, oy+65, ox+320, oy+235], fill=(140, 88, 62), outline=(255, 175, 90), width=2)
draw.text((ox+193, oy+105), "LINDERO IZQ. SUR", fill=(255, 220, 170), font=f_xs)
draw.text((ox+193, oy+125), "Edificio 3 Plantas", fill=(255, 255, 255), font=f_sm)
draw.text((ox+193, oy+143), "(~8,2 m ancho,", fill=(230, 235, 245), font=f_sm)
draw.text((ox+193, oy+161), "balcones oliva)", fill=(180, 225, 160), font=f_sm)

# Highlight MEDIANERA SUR at x = ox+320
draw.line([ox+320, oy+30, ox+320, oy+255], fill=(255, 90, 90), width=4)

# 2. Center: FUTURO EDIFICIO TORRE EDMON (21,00 m front, x: 320..635, y: 30..235)
draw.rectangle([ox+320, oy+30, ox+635, oy+235], fill=(35, 90, 145), outline=(100, 230, 255), width=3)
draw.text((ox+340, oy+42), "FUTURO EDIFICIO TORRE EDMON (21,00 m)", fill=(255, 255, 255), font=f_h3)
draw.text((ox+340, oy+66), "• PB Doble Altura + 13 Pisos Iguales + Terraza SUM", fill=(195, 235, 255), font=f_sm)
draw.text((ox+340, oy+86), "• Balcones 12,24×2,78 m miran a la DER. (Norte/Río)", fill=(120, 245, 175), font=f_sm)
# Ramp (left: x 320..415), Stairs N°414 (center: x 415..545), Vehicular (right: x 545..635)
draw.rectangle([ox+320, oy+190, ox+415, oy+235], fill=(60, 140, 110), outline=(200, 250, 220))
draw.text((ox+328, oy+196), "Rampa Izq.", fill=(255, 255, 255), font=f_xs)
draw.rectangle([ox+415, oy+190, ox+545, oy+235], fill=(200, 155, 65), outline=(255, 235, 160))
draw.text((ox+428, oy+205), "Escalera + Hall N°414", fill=(20, 25, 30), font=f_xs)
draw.rectangle([ox+545, oy+190, ox+635, oy+235], fill=(75, 85, 100), outline=(180, 195, 215))
draw.text((ox+552, oy+205), "Vehicular (1P)", fill=(235, 240, 250), font=f_xs)

# 3. Right (North): Vivienda baja 2 plantas (x: 635..745, y: 110..235)
draw.rectangle([ox+635, oy+110, ox+745, oy+235], fill=(115, 92, 74), outline=(215, 180, 145), width=2)
draw.text((ox+642, oy+135), "LINDERO DER.", fill=(255, 220, 180), font=f_xs)
draw.text((ox+642, oy+153), "Vivienda baja", fill=(240, 240, 245), font=f_sm)
draw.text((ox+642, oy+171), "(muy abajo en", fill=(210, 220, 230), font=f_sm)
draw.text((ox+642, oy+189), "la pendiente)", fill=(210, 220, 230), font=f_sm)

# 4. GRAN ÁRBOL CORREGIDO: ubicado MÁS A LA IZQUIERDA, cercano a la medianera (x=ox+320) con el edificio pequeño de 3 plantas y frente a la Rampa Izq., cruzando el portón de salida!
tree_l, tree_r = ox+318, ox+416
tree_t, tree_b = oy+212, oy+282
draw.ellipse([tree_l, tree_t, tree_r, tree_b], fill=(32, 150, 65), outline=(150, 255, 175), width=3)
draw.text((tree_l+14, tree_t+16), "ÁRBOL FRENTE", fill=(255, 255, 255), font=f_xs)
draw.text((tree_l+10, tree_t+30), "(junto medianera", fill=(235, 255, 225), font=f_xs)
draw.text((tree_l+16, tree_t+44), "izq. 3 plantas)", fill=(235, 255, 225), font=f_xs)

# Portón de salida a la calle (enfrentado al árbol y acceso izquierdo/central, x: ox+322..ox+472)
draw.rectangle([ox+322, oy+306, ox+472, oy+326], fill=(220, 175, 70), outline=(255, 235, 140), width=2)
draw.text((ox+330, oy+310), "PORTÓN SALIDA CALLE", fill=(20, 25, 30), font=f_xs)

# Camera icon on top
draw.ellipse([cam_x-14, cam_y-14, cam_x+14, cam_y+14], fill=(255, 70, 70), outline=(255, 255, 255), width=3)
draw.rectangle([cam_x-150, cam_y+16, cam_x+150, cam_y+36], fill=(20, 26, 36), outline=(255, 215, 90), width=1)
draw.text((cam_x-142, cam_y+19), "CÁMARA STREET VIEW (-27.3538357, -55.8935637)", fill=(255, 215, 90), font=f_xs)

# ==============================================================================
# PANEL 4 (BOTTOM RIGHT): ESPECIFICACIÓN TÉCNICA Y RECETA KIMI 3.1 (SECCIÓN 10)
# ==============================================================================
p4 = [1210, 930, 2370, 1620]
draw.rectangle(p4, fill=(20, 25, 34), outline=(218, 165, 32), width=2)
draw.rectangle([p4[0], p4[1], p4[2], p4[1]+40], fill=(52, 42, 22))
draw.text((p4[0]+18, p4[1]+9), "4. SISTEMA DE ADQUISICIÓN CANÓNICA: CÁMARA CAM_EXT_02 (EXPLANADA ANFITEATRO)", fill=(255, 215, 90), font=f_h2)

tx, ty = p4[0]+22, p4[1]+55
blocks = [
    ("A. GEOMETRÍA Y POSICIÓN DE CÁMARA VERIFICADA (STREET VIEW ID: CIHM0ogKEICAgICEiuWC9wE)", (255, 215, 90), [
        "• Ubicación: Interior de la Explanada Superior del Anfiteatro Manuel Antonio Ramírez (Lat -27.3538357°, Lon -55.8935637°),",
        "  a ~25 m al Este del portón metálico de salida sobre la calle Beato Roque González y a ~45-50 m del frente de Torre Edmon.",
        "• Eje Óptico: Mirando al Oeste-Noroeste (Yaw 292° a 312°), con inclinación ascendente (Pitch +16.4° a +22° / Tilt-Shift +12 mm)",
        "  para abarcar desde la explanada en primer plano hasta el Piso 14° (Terraza S.U.M., Piscina Infinita y Gym a ~48,5 m de altura)."
    ]),
    ("B. ENCUADRE TRIPARTITO Y POSICIÓN EXACTA DEL ÁRBOL JUNTO A LA MEDIANERA IZQUIERDA", (120, 240, 175), [
        "• 1. A LA IZQUIERDA (SUR): Muro de contención de piedra mora/basalto de la explanada en primer plano y, cruzando la calle,",
        "     el pequeño edificio de 3 plantas (PB ladrillo + 3 niveles de balcones corridos verde oliva claro y persianas de madera).",
        "• 2. AL FRENTE (CRUZANDO EL PORTÓN DE SALIDA): El portón metálico de rejas y, cruzando la calle frente al portón, el ÁRBOL",
        "     emplazado en el sector izquierdo del frente de Torre Edmon, CERCANO A LA MEDIANERA con el pequeño edificio de 3 plantas",
        "     (frente a la rampa peatonal izquierda), emergiendo detrás y hacia la derecha los 14 niveles de Torre Edmon.",
        "• 3. A LA DERECHA (NORTE/ESTE): Rampa peatonal de hormigón de la explanada y la PARTE SUPERIOR DE LAS GRADAS curvas del",
        "     Anfiteatro Manuel A. Ramírez, dejando ver entre los árboles el resplandor del Río Paraná al fondo a la derecha."
    ]),
    ("C. FLUJO DE COMPOSICIÓN FIEL (BACKGROUND PLATE + ALPHA TREE MATTE + 3D/CONTROLNET)", (130, 205, 255), [
        "• Regla de Oro Antialucinación: NO inventar el anfiteatro ni el barrio desde cero con texto libre. Usar el fotograma real",
        "  streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg como Plato Base (preservando 100% gradas derechas,",
        "  explanada, portón, edificio de 3 plantas izquierdo y el árbol junto a la medianera izquierda como máscara de oclusión).",
        "• Iluminación Física Sincronizada: Sol de tarde desde el Oeste/Noroeste (detrás del edificio Torre Edmon, como en el Street View),",
        "  generando contraluz dorado cálido en bordes de losas y copa del árbol, e iluminación interior cálida (2700K) en los 14 niveles."
    ]),
    ("D. CHECKLIST RED-TEAM DE VALIDACIÓN PARA RENDERS DESDE ESTA VISTA (8 GATES)", (255, 180, 95), [
        "[✓] 1. Gradas superiores del Anfiteatro visibles a la derecha   | [✓] 5. Fuste de 13 pisos iguales + Piso 14° S.U.M./Piscina arriba",
        "[✓] 2. Portón de salida a la calle en plano medio central       | [✓] 6. Balcones de 12,24×2,78 m proyectados hacia la derecha (Río)",
        "[✓] 3. Árbol frente al portón cercano a medianera izq. (3 pisos)| [✓] 7. Vivienda norte baja oculta/muy por debajo del Piso 1°",
        "[✓] 4. Edificio de 3 plantas a la izquierda (llega al ~Piso 3°) | [✓] 8. Verticales paralelas (corrección Tilt-Shift de 2 puntos)"
    ])
]

for title, col, lines in blocks:
    draw.text((tx, ty), title, fill=col, font=f_h3)
    ty += 24
    for ln in lines:
        draw.text((tx+8, ty), ln, fill=(228, 235, 245), font=f_body)
        ty += 20
    ty += 12

out_png = os.path.join(BRAIN_DIR, "06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png")
img.save(out_png, "PNG")
root_png = os.path.join(ROOT_DIR, "06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png")
img.save(root_png, "PNG")

prev = img.copy()
prev.thumbnail((1100, 756), Image.Resampling.LANCZOS)
prev_path = os.path.join(BRAIN_DIR, "preview_lamina6_v34_arbol_izq_corregida.jpg")
prev.save(prev_path, "JPEG", quality=72, optimize=True)
print("Saved corrected Lamina 06:", out_png, "Preview size:", os.path.getsize(prev_path), "bytes")
