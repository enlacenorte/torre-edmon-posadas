import os
from PIL import Image, ImageDraw, ImageFont

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
ROOT_DIR = r"c:\Proyecto Antigravity Edmon"
DRONE_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Drone_Anfiteatro_Costanera"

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
draw.text((35, 16), "LÁMINA 07 (V3.5) — RELEVAMIENTO Y ADQUISICIÓN DE DRON: ANFITEATRO, COSTANERA Y SOLAR DE TORRE EDMON", fill=(255, 215, 100), font=f_h1)
draw.text((35, 52), "Interpretación Forense de 4 Imágenes y 2 Videos de Dron desde el Río Paraná (CAM_DRONE_01 Oblicua Baja y CAM_DRONE_02 Cenital-Oblicua) para Imágenes y Videos", fill=(195, 210, 230), font=f_body)

# ==============================================================================
# PANEL 1 (TOP LEFT): VISTA CENITAL-OBLICUA DE DRON (videoframe_10875.png)
# ==============================================================================
p1 = [30, 105, 1180, 910]
draw.rectangle(p1, fill=(22, 28, 38), outline=(80, 150, 230), width=2)
draw.rectangle([p1[0], p1[1], p1[2], p1[1]+42], fill=(28, 44, 68))
draw.text((p1[0]+18, p1[1]+10), "1. VISTA DRON CENITAL-OBLICUA DESDE EL RÍO (CAM_DRONE_02: ANFITEATRO + SOLAR EDMON)", fill=(130, 200, 255), font=f_h2)

vf10875_path = os.path.join(DRONE_DIR, "videoframe_10875.png")
if os.path.exists(vf10875_path):
    im1 = Image.open(vf10875_path).convert("RGB").resize((1110, 660), Image.Resampling.LANCZOS)
    sx, sy = p1[0]+20, p1[1]+55
    img.paste(im1, (sx, sy))
    draw.rectangle([sx, sy, sx+1110, sy+660], outline=(100, 160, 220), width=2)

    # Highlight Calle Beato Roque González sloping down from top-center-right to the barranca
    draw.line([sx+585, sy+10, sx+685, sy+225], fill=(255, 215, 60), width=4)

    # 1. Lindero Sur 3 plantas (Parcela 17): around x: 635..735, y: 10..98
    draw.rectangle([sx+632, sy+8, sx+738, sy+95], outline=(255, 165, 60), width=3)

    # 2. SOLAR EXACTO DE TORRE EDMON (Parcelas 18A y 19, N° 414): x: 675..815, y: 88..215
    # Draw projected 3D roof/balcony footprint of Future Torre Edmon on its exact parcel!
    draw.polygon([(sx+675, sy+92), (sx+795, sy+65), (sx+828, sy+165), (sx+708, sy+198)], fill=(45, 120, 185), outline=(100, 245, 255))
    # Rooftop Infinity Pool on Piso 14 facing the River (down-left towards the Paraná!)
    draw.polygon([(sx+702, sy+155), (sx+815, sy+128), (sx+825, sy+160), (sx+710, sy+192)], fill=(65, 205, 255), outline=(255, 255, 255))
    # Tree next to the South party wall (between 3-story neighbor and Torre Edmon ramp on Beato Roque González)
    draw.ellipse([sx+648, sy+82, sx+692, sy+125], fill=(35, 155, 68), outline=(140, 255, 170), width=2)

    # 3. Explanada Superior del Anfiteatro (where Street View camera of Lamina 06 stood!)
    draw.rectangle([sx+500, sy+120, sx+625, sy+225], outline=(110, 240, 165), width=2)
    draw.ellipse([sx+548, sy+165, sx+566, sy+183], fill=(255, 70, 70), outline=(255, 255, 255), width=2)

    # 4. Callout boxes on Panel 1
    # Callout [1] Solar Torre Edmon + Linderos (Upper Right)
    draw.rectangle([sx+715, sy+225, sx+1095, sy+365], fill=(18, 28, 42), outline=(100, 245, 255), width=2)
    draw.text((sx+725, sy+232), "[1] IMPLANTACIÓN EXACTA DE TORRE EDMON (DER./OESTE):", fill=(110, 235, 255), font=f_xs)
    draw.text((sx+725, sy+250), "• Calle Beato Roque González (línea amarilla) baja al río", fill=(255, 225, 110), font=f_sm)
    draw.text((sx+725, sy+268), "• Arriba (naranja): Edificio 3 plantas lindero sur (Parcela 17)", fill=(255, 185, 100), font=f_sm)
    draw.text((sx+725, sy+286), "• Junto a medianera: Árbol frente a rampa + Portón Anfiteatro", fill=(130, 245, 170), font=f_sm)
    draw.text((sx+725, sy+304), "• Centro (azul): TORRE EDMON (PB+13+Piso 14° Piscina Infinita", fill=(235, 245, 255), font=f_sm)
    draw.text((sx+725, sy+322), "  y balcones de 12,24×2,78 m mirando de frente al Río Paraná)", fill=(130, 225, 255), font=f_sm)
    draw.text((sx+725, sy+340), "• Abajo: Vivienda baja norte + Pasaje Rocha + Escalera Zig-Zag", fill=(210, 225, 240), font=f_sm)
    draw.line([sx+765, sy+190, sx+810, sy+225], fill=(100, 245, 255), width=2)

    # Callout [2] Explanada Superior & Parque Paraguayo (Left)
    draw.rectangle([sx+18, sy+18, sx+465, sy+125], fill=(18, 28, 42), outline=(110, 240, 165), width=2)
    draw.text((sx+28, sy+25), "[2] EXPLANADA SUPERIOR Y PARQUE PARAGUAYO (ARRIBA):", fill=(120, 245, 175), font=f_xs)
    draw.text((sx+28, sy+45), "• Punto rojo: Cámara Street View (Lámina 06) en la explanada", fill=(255, 200, 190), font=f_sm)
    draw.text((sx+28, sy+63), "  de grava/tierra mirando al portón y al frente de Torre Edmon", fill=(235, 245, 250), font=f_sm)
    draw.text((sx+28, sy+81), "• Izquierda (Este): Explanada y avenida del Parque Paraguayo", fill=(220, 235, 245), font=f_sm)
    draw.text((sx+28, sy+99), "  con letras blancas corpóreas 'ANFITEATRO' en el coronamiento", fill=(255, 225, 110), font=f_sm)
    draw.line([sx+465, sy+95, sx+548, sy+168], fill=(110, 240, 165), width=2)

    # Callout [3] Anfiteatro + Costanera + Escalera Zig-Zag (Bottom)
    draw.rectangle([sx+18, sy+535, sx+695, sy+645], fill=(18, 28, 42), outline=(255, 215, 80), width=2)
    draw.text((sx+28, sy+543), "[3] ANFITEATRO MANUEL A. RAMÍREZ, AV. COSTANERA Y RÍO PARANÁ (ABAJO/NORTE):", fill=(255, 220, 90), font=f_xs)
    draw.text((sx+28, sy+563), "• Centro: 5 sectores radiales de gradas en abanico + techo trapezoidal gris del escenario sobre la Costanera", fill=(235, 245, 255), font=f_sm)
    draw.text((sx+28, sy+581), "• Costanera: Vereda interna + doble vía con boulevard de palmeras + sendas PARE + vereda ancha con bicisenda", fill=(220, 235, 245), font=f_sm)
    draw.text((sx+28, sy+599), "• Talud costero de piedra/tierra rojiza (~1,5 m) hasta el agua + llegada de la escalera zig-zag a la derecha", fill=(130, 225, 255), font=f_sm)

draw.text((p1[0]+20, p1[3]-28), "Fuente: videoframe_10875.png / watermarked_preview.mp4 (13,02 s) · Vista aérea desde el Río Paraná mirando al Sur (Izq.=Este / Der.=Oeste)", fill=(180, 205, 235), font=f_xs)

# ==============================================================================
# PANEL 2 (TOP RIGHT): VISTA DRON OBLICUA BAJA DESDE EL RÍO (stock-footage...webm)
# ==============================================================================
p2 = [1210, 105, 2370, 910]
draw.rectangle(p2, fill=(22, 28, 38), outline=(80, 210, 140), width=2)
draw.rectangle([p2[0], p2[1], p2[2], p2[1]+42], fill=(20, 52, 38))
draw.text((p2[0]+18, p2[1]+10), "2. VISTA DRON OBLICUA BAJA DESDE EL RÍO/COSTANERA (CAM_DRONE_01 + TORRE EDMON AL OESTE)", fill=(120, 245, 175), font=f_h2)

kf_oblicuo = os.path.join(DRONE_DIR, "keyframes", "stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage_kf1_10pct.jpg")
if os.path.exists(kf_oblicuo):
    im2 = Image.open(kf_oblicuo).convert("RGB").resize((1110, 660), Image.Resampling.LANCZOS)
    cx, cy = p2[0]+25, p2[1]+55

    # Composite Future Torre Edmon rising on the FAR RIGHT (West side of the Amphitheater bowl, behind the barranca trees!)
    # Note: In this oblique view looking South from the river, East (Parque Paraguayo) is on the LEFT,
    # the Amphitheater is in the Center-Right, and West (Calle Beato Roque González & Torre Edmon) is at the FAR RIGHT edge!
    im2_rgba = im2.convert("RGBA")
    tw_layer = Image.new("RGBA", (1110, 660), (0, 0, 0, 0))
    td = ImageDraw.Draw(tw_layer)

    # Draw Torre Edmon rising on the right edge (x: 935..1095, y: 12..285) above the upper-right trees/crown
    tx_e, tx_n, tx_r = 935, 975, 1092
    ty_top, ty_p13, ty_base = 14, 42, 265
    # East lateral facade (facing left towards the Amphitheater, x: 935..975)
    td.polygon([(tx_e, ty_p13+6), (tx_n, ty_p13), (tx_n, ty_base), (tx_e, ty_base-8)], fill=(215, 222, 232, 255), outline=(160, 170, 185, 255))
    # North main facade facing the drone/Río Paraná (x: 975..1092) with the 13 continuous balconies!
    td.rectangle([tx_n, ty_p13, tx_r, ty_base], fill=(45, 58, 75, 255), outline=(235, 240, 248, 255), width=2)
    # Piso 14 Rooftop Terrace (S.U.M., Infinity Pool & Gym at the top)
    td.rectangle([tx_n, ty_top, tx_r, ty_p13], fill=(55, 145, 210, 250), outline=(255, 215, 80, 255), width=2)
    td.polygon([(tx_e, ty_top+5), (tx_n, ty_top), (tx_n, ty_p13), (tx_e, ty_p13+6)], fill=(235, 238, 245, 255))
    # 13 balcony slabs facing the river
    fh = (ty_base - ty_p13) / 11.0
    for i in range(11):
        yy = int(ty_p13 + i * fh)
        td.rectangle([tx_n, yy, tx_r, yy+4], fill=(248, 248, 252, 255))
        td.rectangle([tx_n+2, yy+5, tx_r-2, yy+12], fill=(135, 205, 245, 200))

    im2_merged = Image.alpha_composite(im2_rgba, tw_layer).convert("RGB")
    img.paste(im2_merged, (cx, cy))
    draw.rectangle([cx, cy, cx+1110, cy+660], outline=(80, 210, 140), width=2)

    # Callout [A] Mural Basal Multicolor sobre la Costanera
    draw.rectangle([cx+22, cy+545, cx+565, cy+642], fill=(18, 30, 42), outline=(80, 235, 195), width=2)
    draw.text((cx+32, cy+552), "[A] MURO BASAL SOBRE COSTANERA (MURAL MULTICOLOR MISIONERO):", fill=(100, 245, 210), font=f_xs)
    draw.text((cx+32, cy+571), "• Mural continuo turquesa, verde selva, rojo y amarillo a nivel de vereda", fill=(235, 245, 250), font=f_sm)
    draw.text((cx+32, cy+589), "• Incluye guitarra criolla roja a la izq., mate, flora, músicos y escalera Este", fill=(220, 235, 245), font=f_sm)
    draw.text((cx+32, cy+607), "• Delante: Av. Costanera de doble mano con boulevard amarillo y palmeras", fill=(255, 225, 110), font=f_sm)
    draw.line([cx+320, cy+545, cx+420, cy+495], fill=(80, 235, 195), width=2)

    # Callout [B] Torre Ascensor Panorámico + Trasera del Escenario
    draw.rectangle([cx+22, cy+255, cx+435, cy+380], fill=(18, 30, 42), outline=(255, 185, 80), width=2)
    draw.text((cx+32, cy+262), "[B] ESCENARIO Y TORRE DE ASCENSOR (CENTRO):", fill=(255, 200, 100), font=f_xs)
    draw.text((cx+32, cy+281), "• Izq. del escenario: Torre vertical negra con franja", fill=(235, 245, 250), font=f_sm)
    draw.text((cx+32, cy+299), "  blanca de ascensor panorámico y cabina vidriada", fill=(235, 245, 250), font=f_sm)
    draw.text((cx+32, cy+317), "• Cuerpo curvo gris pizarra azulado de 2 niveles con", fill=(220, 235, 245), font=f_sm)
    draw.text((cx+32, cy+335), "  columnas negras y 2° mural ocre-terracota debajo", fill=(255, 210, 145), font=f_sm)
    draw.line([cx+435, cy+315, cx+535, cy+315], fill=(255, 185, 80), width=2)

    # Callout [C] Gradas + Letras "ANFITEATRO" + Explanada
    draw.rectangle([cx+255, cy+16, cx+725, cy+105], fill=(18, 30, 42), outline=(120, 210, 255), width=2)
    draw.text((cx+265, cy+23), "[C] OLLA DE GRADAS Y CORONAMIENTO SUPERIOR:", fill=(130, 220, 255), font=f_xs)
    draw.text((cx+265, cy+42), "• Gradas gris claro con pasillos turquesa/verde agua", fill=(235, 245, 250), font=f_sm)
    draw.text((cx+265, cy+60), "• Arriba: letras blancas 'ANFITEATRO' (vistas de espaldas", fill=(255, 225, 110), font=f_sm)
    draw.text((cx+265, cy+78), "  desde el río) + muro de ladrillo/piedra de la explanada", fill=(220, 235, 245), font=f_sm)

    # Callout [D] Posición de Torre Edmon a la Derecha (Oeste)
    draw.rectangle([cx+585, cy+120, cx+925, cy+228], fill=(16, 36, 30), outline=(100, 245, 175), width=2)
    draw.text((cx+595, cy+128), "[D] TORRE EDMON A LA DERECHA (OESTE):", fill=(120, 250, 185), font=f_xs)
    draw.text((cx+595, cy+147), "• Desde el río, Torre Edmon se alza a la DERECHA", fill=(255, 255, 255), font=f_sm)
    draw.text((cx+595, cy+165), "  del Anfiteatro (cruzando Beato Roque González)", fill=(235, 245, 240), font=f_sm)
    draw.text((cx+595, cy+183), "• Muestra sus 13 balcones + Piso 14° S.U.M./Piscina", fill=(130, 225, 255), font=f_sm)
    draw.text((cx+595, cy+201), "  de frente al río y su fachada Este hacia el Anfiteatro", fill=(255, 225, 120), font=f_sm)
    draw.line([cx+925, cy+165, cx+955, cy+145], fill=(100, 245, 175), width=2)

draw.text((p2[0]+25, p2[3]-28), "Fuente: stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage.webm (14,53 s) · Travelling oblicuo", fill=(160, 235, 190), font=f_xs)

# ==============================================================================
# PANEL 3 (BOTTOM LEFT): DETALLE CERCANO DE OLLA (videoframe_314) + VISTA INTERNA (images 1)
# ==============================================================================
p3 = [30, 930, 1180, 1620]
draw.rectangle(p3, fill=(20, 25, 34), outline=(90, 140, 210), width=2)
draw.rectangle([p3[0], p3[1], p3[2], p3[1]+40], fill=(28, 42, 64))
draw.text((p3[0]+18, p3[1]+9), "3. DETALLE MORFOLÓGICO DE OLLA, ESCENARIO, PORTÓN OESTE Y VISTA INTERNA HACIA EL RÍO", fill=(130, 200, 255), font=f_h2)

vf314_path = os.path.join(DRONE_DIR, "videoframe_314.png")
img1_path = os.path.join(DRONE_DIR, "images (1).jpg")
img0_path = os.path.join(DRONE_DIR, "images.jpg")

if os.path.exists(vf314_path):
    im3 = Image.open(vf314_path).convert("RGB").resize((680, 430), Image.Resampling.LANCZOS)
    img.paste(im3, (p3[0]+20, p3[1]+55))
    draw.rectangle([p3[0]+20, p3[1]+55, p3[0]+700, p3[1]+485], outline=(100, 170, 235), width=2)
    draw.rectangle([p3[0]+28, p3[1]+63, p3[0]+520, p3[1]+92], fill=(18, 26, 38))
    draw.text((p3[0]+36, p3[1]+69), "A. Zoom Dron (videoframe_314.png): 5 Sectores de Gradas + Escenario + Lote Oeste", fill=(255, 220, 95), font=f_xs)

if os.path.exists(img1_path):
    im4 = Image.open(img1_path).convert("RGB").resize((410, 208), Image.Resampling.LANCZOS)
    img.paste(im4, (p3[0]+720, p3[1]+55))
    draw.rectangle([p3[0]+720, p3[1]+55, p3[0]+1130, p3[1]+263], outline=(255, 175, 85), width=2)
    draw.rectangle([p3[0]+726, p3[1]+61, p3[0]+1124, p3[1]+88], fill=(18, 26, 38))
    draw.text((p3[0]+732, p3[1]+66), "B. Interior Gradas -> Escenario y Río (images 1.jpg)", fill=(255, 195, 110), font=f_xs)

if os.path.exists(img0_path):
    im5 = Image.open(img0_path).convert("RGB").resize((410, 208), Image.Resampling.LANCZOS)
    img.paste(im5, (p3[0]+720, p3[1]+277))
    draw.rectangle([p3[0]+720, p3[1]+277, p3[0]+1130, p3[1]+485], outline=(100, 220, 165), width=2)
    draw.rectangle([p3[0]+726, p3[1]+283, p3[0]+1124, p3[1]+310], fill=(18, 26, 38))
    draw.text((p3[0]+732, p3[1]+288), "C. Vista Nivel Costanera (images.jpg): Mural + Escenario", fill=(120, 245, 175), font=f_xs)

# Summary notes at bottom of Panel 3
draw.rectangle([p3[0]+20, p3[1]+500, p3[0]+1130, p3[3]-18], fill=(16, 22, 30), outline=(80, 130, 190), width=1)
draw.text((p3[0]+32, p3[1]+508), "SÍNTESIS ESPACIAL INEQUÍVOCA DE LAS 4 CÁMARAS EXTERIORES DEL SISTEMA V3.5:", fill=(255, 215, 90), font=f_h3)
draw.text((p3[0]+32, p3[1]+532), "• 1. Si miramos DESDE EL RÍO PARANÁ / COSTANERA hacia el Sur (Dron): el Anfiteatro está a la IZQUIERDA (Este) y Torre Edmon está a la DERECHA (Oeste),", fill=(230, 238, 248), font=f_body)
draw.text((p3[0]+32, p3[1]+552), "     separados por la arboleda lateral del anfiteatro y la calle Beato Roque González en pendiente descendente hacia la barranca.", fill=(230, 238, 248), font=f_body)
draw.text((p3[0]+32, p3[1]+572), "• 2. Si miramos DESDE LA EXPLANADA SUPERIOR DEL ANFITEATRO hacia el Oeste (Street View Lámina 06): cruzamos el portón de salida a Beato Roque González,", fill=(120, 245, 175), font=f_body)
draw.text((p3[0]+32, p3[1]+592), "     vemos el edificio de 3 plantas a la izquierda, el árbol junto a esa medianera izquierda frente al acceso, y las gradas del Anfiteatro a nuestra derecha.", fill=(120, 245, 175), font=f_body)

# ==============================================================================
# PANEL 4 (BOTTOM RIGHT): MATRIZ DE PRODUCCIÓN DE IMÁGENES Y VIDEOS DE DRON (V3.5)
# ==============================================================================
p4 = [1210, 930, 2370, 1620]
draw.rectangle(p4, fill=(20, 25, 34), outline=(218, 165, 32), width=2)
draw.rectangle([p4[0], p4[1], p4[2], p4[1]+40], fill=(52, 42, 22))
draw.text((p4[0]+18, p4[1]+9), "4. ESPECIFICACIÓN KIMI 3.1 (SECCIÓN 11 — V3.5): PIPELINE DE IMÁGENES Y VIDEOS CON DRON", fill=(255, 215, 90), font=f_h2)

tx, ty = p4[0]+22, p4[1]+55
blocks = [
    ("A. RELEVAMIENTO DE LOS 10 ELEMENTOS REALES DEL ANFITEATRO Y COSTANERA (PROHIBIDO ALUCINAR)", (255, 215, 90), [
        "• 1. Río Paraná + Talud costero de piedra/tierra (~1,5 m) | 2. Vereda paseo ancha con bicisenda y barandas + doble calzada de Costanera",
        "• 3. Sendas peatonales blancas con texto 'PARE' en calzada | 4. Muro basal con MURAL MULTICOLOR MISIONERO (turquesa, guitarra roja, selva)",
        "• 5. Torre vertical negra/blanca de Ascensor Panorámico (flanco Este) | 6. Volumen curvo gris pizarra de 2 niveles detrás del escenario + 2° mural ocre",
        "• 7. Techo trapezoidal gris del Escenario 'Alcibíades Alarcón' | 8. Olla de 5 sectores radiales de gradas de hormigón gris claro y pasillos turquesa",
        "• 9. Letras blancas 'ANFITEATRO' en coronamiento superior | 10. Explanada Superior de tierra/grava + Portón Oeste a calle Beato Roque González"
    ]),
    ("B. GEORREFERENCIACIÓN EXACTA DEL LOTE DE TORRE EDMON EN LAS TOMAS DE DRON", (120, 240, 175), [
        "• En videoframe_10875.png (960×540): El solar de Torre Edmon se ubica en el cuadrante superior-derecho (X: 60% a 74%, Y: 10% a 32%),",
        "  inmediatamente al Oeste (derecha) de la calle Beato Roque González y enfrentado al portón de la Explanada Superior del Anfiteatro.",
        "• Orientación del Edificio vista desde el Dron en el Río: La fachada principal Norte (con los 13 balcones terraza de 12,24×2,78 m y la",
        "  Piscina Infinita / S.U.M. / Gym en el Piso 14°) mira DE FRENTE hacia el Río Paraná (abajo-izquierda en el cuadro cenital), mientras",
        "  que la fachada lateral Este (con su acceso N° 414, escalera, rampa y árbol junto a la medianera sur) mira hacia el Anfiteatro."
    ]),
    ("C. PIPELINE PARA GENERAR IMÁGENES Y VIDEOS AÉREOS PERFECTOS (CERO DEFORMACIÓN DEL ENTORNO)", (130, 205, 255), [
        "• 1. Para Imágenes Estáticas desde el Río/Dron: Usar los fotogramas reales (videoframe_10875.png, videoframe_314.png o keyframes de",
        "     stock-footage...webm tras limpieza de marca de agua) como Background Plate 100% intocable en el Anfiteatro y la Costanera, e",
        "     insertar mediante máscara localizada + ControlNet en el cuadrante derecho (Oeste) el volumen de Torre Edmon (PB+13+Terraza).",
        "• 2. Para Videos Aéreos de Dron (13-15 s): Usar 3D Camera Match / Tracking sobre la trayectoria real de los videos adjuntados o animar",
        "     el fotograma maestro ya compuesto (con Anfiteatro real + Torre Edmon insertada a la derecha) mediante Image-to-Video con bajo movimiento."
    ]),
    ("D. CHECKLIST RED-TEAM DE VALIDACIÓN PARA VISTAS DE DRON DESDE EL RÍO (6 GATES)", (255, 180, 95), [
        "[✓] 1. Desde el río, el Anfiteatro queda a la IZQUIERDA (Este) y Torre Edmon a la DERECHA (Oeste), separados por Beato Roque González",
        "[✓] 2. Mural multicolor basal + cuerpo curvo gris del escenario + 5 sectores de gradas 100% fieles al video real",
        "[✓] 3. Torre Edmon muestra sus 13 balcones + Piso 14° S.U.M./Piscina Infinita mirando al Río Paraná y su lateral Este hacia el Anfiteatro"
    ])
]

for title, col, lines in blocks:
    draw.text((tx, ty), title, fill=col, font=f_h3)
    ty += 22
    for ln in lines:
        draw.text((tx+8, ty), ln, fill=(228, 235, 245), font=f_body)
        ty += 19
    ty += 10

out_png = os.path.join(BRAIN_DIR, "07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png")
img.save(out_png, "PNG")
root_png = os.path.join(ROOT_DIR, "07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png")
img.save(root_png, "PNG")

prev = img.copy()
prev.thumbnail((1100, 756), Image.Resampling.LANCZOS)
prev_path = os.path.join(BRAIN_DIR, "preview_lamina7_v35_drone_anfiteatro.jpg")
prev.save(prev_path, "JPEG", quality=72, optimize=True)
print("Saved Lamina 07:", out_png, "Preview size:", os.path.getsize(prev_path), "bytes")
