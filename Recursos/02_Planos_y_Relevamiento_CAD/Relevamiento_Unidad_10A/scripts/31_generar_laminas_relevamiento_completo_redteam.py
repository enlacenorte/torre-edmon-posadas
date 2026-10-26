# -*- coding: utf-8 -*-
"""
31_generar_laminas_relevamiento_completo_redteam.py
Genera las 2 Láminas Maestras del Relevamiento Forense Completo (Red-Team Kimi 3.1 Pro):
1. lamina_relevamiento_planta_tipo_ambas_unidades_y_servicio.png:
   - Planta Tipo completa (Unidades A + B + Parte de Servicio y Núcleo Común) desde kury_clean.dxf y PLANTA_TIPO_OFICIAL_A05.pdf,
     con tabla comparativa milimétrica de los 13 ambientes de Unidad A, los 13 ambientes de Unidad B y los 6 sectores de Servicio,
     más brújula geodésica corregida (Pasaje Calle Rocha al Norte/Noreste, Calle Beato Roque González y Anfiteatro al Este/Sureste).
2. lamina_relevamiento_fachada_lateral_escalera_vehiculos_y_rocha.png:
   - Relevamiento integral de Planta Baja, Fachada Lateral sobre Calle Beato Roque González (N° 414) con su Escalera de Entrada,
     Rampa Peatonal 10%, Patio del Árbol Patrimonial, Hall de Entrada con 2 Ascensores, Sistema Dual de Acceso de Vehículos
     (Rampa 6% a PB/Entrepiso + Rampa 16% a Subsuelo con sus portones RootG41/G43), Frente hacia el Pasaje continuación Calle Rocha,
     y croquis catastral de la Manzana 214 con el Anfiteatro Manuel Antonio Ramírez.
"""
import os
import sys
import pathlib
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
REC = ROOT / "Recursos"
ART = pathlib.Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
DST = ROOT / "Resultados imagenes y videos"
DST.mkdir(parents=True, exist_ok=True)

def get_font(size, bold=False):
    for name in (["arialbd.ttf", "segoeuib.ttf", "calibrib.ttf"] if bold else ["arial.ttf", "segoeui.ttf", "calibri.ttf"]):
        p = pathlib.Path(r"C:\Windows\Fonts") / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

f_title = get_font(26, True)
f_sub = get_font(18, True)
f_h3 = get_font(15, True)
f_body = get_font(13, False)
f_small = get_font(12, False)

# ==============================================================================
# LÁMINA 1: PLANTA TIPO COMPLETA — UNIDAD A + UNIDAD B + PARTE DE SERVICIO
# ==============================================================================
W1, H1 = 2200, 1550
im1 = Image.new("RGB", (W1, H1), (14, 18, 26))
d1 = ImageDraw.Draw(im1)

# Header
d1.rectangle([0, 0, W1, 88], fill=(22, 29, 42))
d1.text((30, 16), "RELEVAMIENTO FORENSE INTEGRAL — PLANTA TIPO COMPLETA: UNIDAD A + UNIDAD B + PARTE DE SERVICIO", fill=(255, 220, 110), font=f_title)
d1.text((30, 52), "Torre Edmon (Fideicomiso Costa Posadas) · Cruce Vectorial kury_clean.dxf + PLANTA_TIPO_OFICIAL_A05.pdf + Folleto Oficial · Red-Team Kimi 3.1 Pro", fill=(190, 205, 225), font=f_body)

# Left top: Official A-05 Plan + Brochure Colored Plan
p_a05 = ART / "crop_planta_tipo_A05.jpg"
p_foll_planta = REC / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto" / "01_ref_fachada_general_barranca_costanera.png"

if p_a05.exists():
    img_a05 = Image.open(p_a05).convert("RGB").resize((1040, 680), Image.Resampling.LANCZOS)
    im1.paste(img_a05, (25, 105))
    d1.rectangle([25, 105, 1065, 138], fill=(18, 25, 38))
    d1.text((35, 112), "1. PLANO EJECUTIVO OFICIAL A-05 (kury_clean.dxf — Frente Total: 29,29 m · Lote: 43,23 × 29,27 m)", fill=(255, 225, 120), font=f_h3)
    # Callout boxes on A-05 showing real orientation!
    # Bottom = NORTE / NORESTE (Pasaje continuación Calle Rocha + Barranca + Río Paraná)
    d1.rectangle([160, 745, 935, 780], fill=(16, 85, 110), outline=(100, 220, 255), width=2)
    d1.text((175, 754), "ABAJO EN PLANO = NORTE / NORESTE (47,1° NE): FRENTE AL PASAJE CONT. CALLE ROCHA Y RÍO PARANÁ", fill=(255, 255, 255), font=f_small)
    # Left = ESTE / SURESTE (Calle Beato Roque González + Árbol Patrimonial + Anfiteatro)
    d1.rectangle([30, 380, 245, 485], fill=(110, 65, 20), outline=(255, 190, 80), width=2)
    d1.text((38, 388), "IZQUIERDA = ESTE / SE", fill=(255, 230, 130), font=f_body)
    d1.text((38, 408), "Calle Beato Roque González", fill=(255, 255, 255), font=f_small)
    d1.text((38, 426), "+ Árbol Patrimonial (10,09m)", fill=(255, 255, 255), font=f_small)
    d1.text((38, 444), "+ Anfiteatro M. A. Ramírez", fill=(255, 220, 120), font=f_small)
    d1.text((38, 462), "UNIDAD A (218 m² com.)", fill=(130, 255, 160), font=f_body)
    # Right = OESTE / NOROESTE (Lotes 7 y 8 Mz.214 -> Calle Ángel Acuña)
    d1.rectangle([865, 380, 1060, 465], fill=(40, 60, 95), outline=(130, 180, 255), width=2)
    d1.text((873, 388), "DERECHA = OESTE / NO", fill=(170, 215, 255), font=f_body)
    d1.text((873, 408), "Retiro 5,18m hacia Lotes 7-8", fill=(255, 255, 255), font=f_small)
    d1.text((873, 426), "y Calle Ángel Acuña (43)", fill=(255, 255, 255), font=f_small)
    d1.text((873, 444), "UNIDAD B (217 m² com.)", fill=(130, 255, 160), font=f_body)
    # Top = SUR / SUROESTE (Edificio Lindero + Balcón Técnico)
    d1.rectangle([255, 142, 855, 174], fill=(80, 35, 45), outline=(255, 130, 150), width=2)
    d1.text((268, 150), "ARRIBA EN PLANO = SUR / SUROESTE: CONTRAFRENTE A EDIFICIO LINDERO + BALCÓN TÉCNICO VRV", fill=(255, 235, 235), font=f_small)

if p_foll_planta.exists():
    img_fp = Image.open(p_foll_planta).convert("RGB").resize((1040, 695), Image.Resampling.LANCZOS)
    im1.paste(img_fp, (25, 805))
    d1.rectangle([25, 805, 1065, 838], fill=(18, 25, 38))
    d1.text((35, 812), "2. PLANTA COMERCIAL AMOBLADA (Semipiso A = 218 m² a Izquierda/Este · Semipiso B = 217 m² a Derecha/Oeste · Servicio al Centro)", fill=(255, 225, 120), font=f_h3)

# Right side: Complete Comparative Table (Unidad A vs Unidad B vs Parte de Servicio)
rx = 1090
d1.rectangle([rx, 105, W1 - 25, H1 - 25], fill=(20, 26, 38), outline=(70, 90, 120), width=2)
d1.text((rx + 20, 120), "3. TABLA COMPARATIVA MILIMÉTRICA: UNIDAD A vs. UNIDAD B vs. PARTE DE SERVICIO (CAD kury_clean.dxf)", fill=(255, 220, 110), font=f_sub)

headers = ["#", "Ambiente / Sector", "Unidad A (Este / Roque González)", "Unidad B (Oeste / Ángel Acuña)", "Diferencia / Especificación CAD"]
col_x = [rx + 15, rx + 50, rx + 310, rx + 575, rx + 835]
y = 158
d1.rectangle([rx + 10, y - 4, W1 - 35, y + 24], fill=(35, 48, 70))
for cx, h in zip(col_x, headers):
    d1.text((cx, y), h, fill=(255, 230, 130), font=f_body)
y += 30

rows_u = [
    ("1", "Balcón Corrido c/Parrilla", "12,24×2,78 m | 33,82 m² netos", "12,24×2,78 m | 33,82 m² netos", "Simétricos; Parrilla 2,09×0,68m al centro"),
    ("2", "Gran Estar - Comedor", "10,14×6,18 m | 47,93 m² netos", "10,14×6,18 m | 47,93 m² netos", "Simétricos; ventanal lateral 3,25×2,28m"),
    ("3", "Cocina Integrada c/Isla", "3,39×4,09 m | 15,52 m² (c/lav.)", "3,37×4,12 m | 15,14 m² (c/lav.)", "Isla Calacatta c/anafe Domec + puerta balcón"),
    ("4", "Lavadero Indep. (Servicio)", "2,64×1,99 m | 5,10 m² cielorr.", "2,54×1,96 m | 5,10 m² cielorr.", "Mesada + bacha + puerta PUNTOMAD 90 a Palier"),
    ("5", "Palier Privado + Hall Íntimo", "1,91×2,27 + 3,24×2,46 | 13,86 m²", "1,88×2,16 + paso 2,02 | 10,48 m²", "A tiene +3,38 m² en hall frente a escalera"),
    ("6", "Toilette de Recepción", "1,60×1,12 m | 1,86 m² (1,77 út.)", "1,56×1,12 m | 1,86 m² (1,77 út.)", "Bacha Incepa 42×42 + inodoro junto al palier"),
    ("7", "Dormitorio 2 (Lateral)", "4,99×3,21 m | 14,52 m² netos", "4,98×3,21 m | 14,52 m² netos", "A mira a Árbol Patrimonial/Este; B al Oeste"),
    ("8", "Baño Secundario Completo", "4,17×1,40 m | 5,71 m² netos", "4,16×1,40 m | 5,71 m² netos", "Bañera/ducha + ventilación natural lateral"),
    ("9", "Dormitorio 1 Master Suite", "6,24×3,33 m | 22,29 m² netos", "6,22×3,32 m | 23,01 m² netos", "En esquina de contrafrente; B tiene +0,72 m²"),
    ("10", "Vestidor Master Suite", "3,27×2,63 m (2,29m) | 8,59 m²", "3,27×2,63 m (2,29m) | 8,59 m²", "Vestidor pasante doble enfrentado a baño"),
    ("11", "Baño Master Suite (Hidro)", "4,46×1,44 m | 6,34 m² netos", "4,46×1,45 m | 6,34 m² netos", "Hidromasaje + box ducha FV Smile + vent. 1,50m"),
    ("12", "Dormitorio 3 en Suite", "3,97×2,60 (prof 5,10) | 13,27 m²", "3,00×3,20 (prof 5,56) | 11,79 m²", "MAYOR DIFERENCIA: A es 0,97 m más ancho (+1,48m²)"),
    ("13", "Baño Privado de Suite 3", "2,74×1,26 m (horiz.) | 3,32 m²", "2,10×3,18 / 1,37 (vert.) | 4,91 m²", "En A es horizontal al sur; en B es vertical"),
    ("TOT", "TOTAL POR SEMIPISO", "185,01 m² CAD | 218,00 m² Com.", "180,99 m² CAD | 217,00 m² Com.", "Cub: 151,19 (A) vs 147,17 (B) + 33,82 balcón"),
]

for idx, (num, amb, ua, ub, obs) in enumerate(rows_u):
    bg = (28, 36, 52) if idx % 2 == 0 else (22, 29, 42)
    if num == "TOT":
        bg = (25, 65, 55)
    d1.rectangle([rx + 10, y - 3, W1 - 35, y + 23], fill=bg)
    font_use = f_body if num == "TOT" else f_small
    d1.text((col_x[0], y), num, fill=(255, 220, 110), font=font_use)
    d1.text((col_x[1], y), amb, fill=(255, 255, 255), font=font_use)
    d1.text((col_x[2], y), ua, fill=(150, 240, 180), font=font_use)
    d1.text((col_x[3], y), ub, fill=(150, 215, 255), font=font_use)
    d1.text((col_x[4], y), obs, fill=(220, 225, 235), font=font_use)
    y += 27

# Section 4: Parte de Servicio y Núcleo Común del Piso
y += 12
d1.text((rx + 20, y), "4. RELEVAMIENTO DE LA PARTE DE SERVICIO Y NÚCLEO COMÚN EN PLANTA TIPO (Eje Central X = 3913,45..3930,77 m)", fill=(255, 220, 110), font=f_sub)
y += 32

serv_rows = [
    ("S1", "Lavaderos Independientes A y B", "Unidad A: 2,64 × 1,99 m (5,10 m²) | Unidad B: 2,54 × 1,96 m (5,10 m²)", "Contiguos al eje divisorio central; mesada húmeda, lavarropas, ventana 0,90×1,08m al Norte y puerta de servicio PUNTOMAD 90 al Palier Técnico."),
    ("S2", "Palier Técnico / Servicio Común", "1,84 × 2,30 m acotado (2,53 × 3,69 m polígono CAD = 7,57 m² piso neto)", "Vestíbulo central de servicio e incendio; vincula las puertas de servicio de ambos lavaderos (A y B), la Escalera Presurizada y el Balcón Técnico."),
    ("S3", "Caja de Escalera Presurizada", "4,15 × 2,66 m en Planta Tipo (11,04 m²) | 5,05 × 2,61 m en PB (13,18 m²)", "Desplazada hacia el sector izquierdo (detrás del Hall de Unidad A); tramos de 1,10 m, rellano 2,20×2,00 m y puerta cortafuego hacia Palier."),
    ("S4", "Ascensores (Palier A, B y Serv.)", "ASC. 1 (Unidad A): 1,94×2,23 m | ASC. 2 (Unidad B): 1,94×2,23 m + Pleno 1,20×2,21 m", "Cabinas 6 pasajeros (450 kg, 90 m/min) con puertas automáticas que abren a los palieres privados A (1,91×2,27m) y B (1,88×2,16m) + acceso técnico."),
    ("S5", "Conductos Parrillas y Lavaderos", "2 Chimeneas negras RootG229/G230 de 0,84 × 1,82 m (h=45,27m) + nicho 2,13 m", "En el eje central de la fachada Norte al río; alojan tirajes individuales de parrillas y las 2 ventanas de lavadero (0,90×1,08m) por piso."),
    ("S6", "Balcón Técnico y Sala Condens. VRV", "Pasarela 5,88 × 1,15 m (7,12 m²) + Losa Condensadoras 6,08 × 2,96 m (18,00 m²)", "En el contrafrente Sur (entre los Dormitorios 3 de A y B); aloja las condensadoras del bloque EVAPORADORAS VRV ocultas de las vistas exteriores."),
]

for code, title, dim_s, desc_s in serv_rows:
    d1.rectangle([rx + 10, y - 2, W1 - 35, y + 48], fill=(26, 34, 48), outline=(55, 70, 95))
    d1.text((rx + 18, y + 3), f"[{code}] {title}", fill=(255, 220, 110), font=f_body)
    d1.text((rx + 360, y + 3), dim_s, fill=(140, 235, 255), font=f_body)
    d1.text((rx + 18, y + 25), desc_s, fill=(215, 225, 235), font=f_small)
    y += 55

# Bottom summary box on right
d1.rectangle([rx + 10, y + 4, W1 - 35, H1 - 35], fill=(38, 28, 28), outline=(220, 110, 90), width=2)
d1.text((rx + 22, y + 12), "DICTAMEN RED-TEAM KIMI 3.1 — POR QUÉ SE HABÍA INVERTIDO LA ORIENTACIÓN EN EL RELEVAMIENTO ANTERIOR:", fill=(255, 180, 140), font=f_body)
d1.text((rx + 22, y + 34), "• En el plano A-05 (kury_clean.dxf), los balcones hacia el Río Paraná y el Pasaje continuación Calle Rocha (NORTE/NORESTE) apuntan hacia ABAJO (-Y).", fill=(255, 240, 230), font=f_small)
d1.text((rx + 22, y + 52), "• Al estar el Norte hacia abajo sin espejar (rotación de 180°), la IZQUIERDA del plano (Unidad A y Árbol Patrimonial) es el ESTE/SURESTE (Calle Beato Roque González", fill=(255, 240, 230), font=f_small)
d1.text((rx + 22, y + 70), "  y Anfiteatro Manuel Antonio Ramírez), mientras que la DERECHA del plano (Unidad B) es el OESTE/NOROESTE (hacia Calle Ángel Acuña).", fill=(255, 240, 230), font=f_small)

out_l1 = DST / "01_LAMINA_RELEVAMIENTO_PLANTA_TIPO_AMBAS_UNIDADES_Y_SERVICIO.png"
im1.save(out_l1, "PNG")
im1_small = im1.resize((900, 634), Image.Resampling.LANCZOS)
im1_small.save(ART / "preview_lamina1_planta_tipo.jpg", "JPEG", quality=55, optimize=True)
print("Lamina 1 saved:", out_l1.stat().st_size, "preview:", (ART / "preview_lamina1_planta_tipo.jpg").stat().st_size)

# ==============================================================================
# LÁMINA 2: FACHADA LATERAL (CALLE BEATO ROQUE GONZÁLEZ) CON ESCALERA Y ACCESO
#           DE VEHÍCULOS + FRENTE SOBRE PASAJE CONTINUACIÓN CALLE ROCHA
# ==============================================================================
W2, H2 = 2200, 1550
im2 = Image.new("RGB", (W2, H2), (14, 18, 26))
d2 = ImageDraw.Draw(im2)

d2.rectangle([0, 0, W2, 88], fill=(22, 29, 42))
d2.text((30, 16), "RELEVAMIENTO FORENSE — FACHADA LATERAL (BEATO ROQUE GONZÁLEZ), ESCALERA, ACCESO VEHICULAR Y PASAJE ROCHA", fill=(255, 220, 110), font=f_title)
d2.text((30, 52), "Torre Edmon · Conciliación Catastro Mz. 214 + Planos Ejecutivos PB/2A + Modelo 3D SketchUp + Folleto Oficial · Red-Team Kimi 3.1 Pro", fill=(190, 205, 225), font=f_body)

# Panel 1 (Top-Left): Croquis Catastral Mz 214 + Mapa Folleto
p_croquis = REC / "02_Planos_y_Relevamiento_CAD" / "Planos_Kuri_Oficiales_PDF" / "croquis de toda la manzana.jpeg"
p_mapa = REC / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto" / "30_ref_mapa_masterplan_ubicacion_costanera.png"
if p_croquis.exists() and p_mapa.exists():
    ic = Image.open(p_croquis).convert("RGB").resize((480, 620), Image.Resampling.LANCZOS)
    im_m = Image.open(p_mapa).convert("RGB").resize((550, 620), Image.Resampling.LANCZOS)
    im2.paste(ic, (25, 105))
    im2.paste(im_m, (515, 105))
    d2.rectangle([25, 105, 1065, 138], fill=(18, 25, 38))
    d2.text((35, 112), "1. CATASTRO OFICIAL MANZANA 214 (43,30 m s/Calle Rocha × 29,30 m s/Calle Beato Roque González frente al Anfiteatro)", fill=(255, 225, 120), font=f_h3)

# Panel 2 (Bottom-Left): Plano Planta Baja 2A + Render Oficial Fachada Lateral con Escalera y Acceso de Vehículos (11_ref y 09_ref)
p_2a = ART / "crop_2A_pb.jpg"
p_11 = REC / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto" / "11_ref_fachada_crepuscular_golden_hour_costanera.png"
p_09 = REC / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto" / "09_ref_perspectiva_peatonal_roque_gonzalez.png"

if p_2a.exists():
    i2a = Image.open(p_2a).convert("RGB").resize((520, 380), Image.Resampling.LANCZOS)
    im2.paste(i2a, (25, 745))
    d2.rectangle([25, 745, 545, 775], fill=(18, 25, 38))
    d2.text((32, 751), "2. PLANO EJECUTIVO 2A (Accesos en Lateral s/Roque González)", fill=(255, 225, 120), font=f_body)

if p_11.exists():
    i11 = Image.open(p_11).convert("RGB").resize((510, 380), Image.Resampling.LANCZOS)
    im2.paste(i11, (555, 745))
    d2.rectangle([555, 745, 1065, 775], fill=(18, 25, 38))
    d2.text((562, 751), "3. FACHADA LATERAL REAL s/BEATO ROQUE GONZÁLEZ 414", fill=(255, 225, 120), font=f_body)

p_05 = REC / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto" / "05_ref_balcones_aterrazados_perspectiva_norte.png"
if p_09.exists() and p_05.exists():
    i09 = Image.open(p_09).convert("RGB").resize((520, 385), Image.Resampling.LANCZOS)
    i05 = Image.open(p_05).convert("RGB").resize((510, 385), Image.Resampling.LANCZOS)
    im2.paste(i09, (25, 1140))
    im2.paste(i05, (555, 1140))
    d2.rectangle([25, 1140, 545, 1170], fill=(18, 25, 38))
    d2.text((32, 1146), "4. DETALLE ESCALERA DE ACCESO, PÓRTICO 'TE 414' Y PORTONES", fill=(255, 225, 120), font=f_body)
    d2.rectangle([555, 1140, 1065, 1170], fill=(18, 25, 38))
    d2.text((562, 1146), "5. FRENTE AL PASAJE CONT. CALLE ROCHA Y LATERAL ESTE", fill=(255, 225, 120), font=f_body)

# Right side: Detailed Technical Breakdown of Facades, Staircase, Vehicular Accesses, Hall, and Site Orientation
rx = 1090
d2.rectangle([rx, 105, W2 - 25, H2 - 25], fill=(20, 26, 38), outline=(70, 90, 120), width=2)
d2.text((rx + 20, 120), "6. DESGLOSE TÉCNICO: IMPLANTACIÓN, FACHADA LATERAL, ESCALERA Y ACCESOS VEHICULARES", fill=(255, 220, 110), font=f_sub)

sections_f = [
    ("A. IMPLANTACIÓN URBANA Y CATASTRAL REAL (SECCIÓN 01 · MANZANA 214 · POSADAS)", [
        "• Parcela de Esquina de Barranca (43,30 × 29,30 m): Unificación de Lotes 6, 5, 4 y 3 (7,00+7,00+7,00+8,30 = 29,30 m sobre Calle Beato Roque",
        "  González N° 412–430) + Lotes 7 y 8 (7,00+7,00 m), sumando 43,30 m (43,23 m en CAD) sobre el Pasaje de la continuación de la Calle Rocha (8).",
        "• FRENTE PRINCIPAL DEL EDIFICIO (Norte/Noreste 47,1° NE, V = 14,10..20,93 m): Da al Pasaje de la continuación de la Calle Rocha (con retiro de 3,65 m),",
        "  asomando sobre el talud verde de la barranca de 17,23 m, la Av. Costanera y el Río Paraná (con Encarnación a 2,8 km de distancia en el horizonte).",
        "• LATERAL DE ACCESO PEATONAL Y VEHICULAR (Este/Sureste 137,1° SE, U = 25,05..41,47 m): Da sobre la Calle Beato Roque González (N° 414),",
        "  exactamente frente al Anfiteatro Manuel Antonio Ramírez (Ord. 46/97, U = 106..145 m) y al Parque República del Paraguay.",
    ]),
    ("B. FACHADA LATERAL SOBRE CALLE BEATO ROQUE GONZÁLEZ (N° 414): ESCALERA, ÁRBOL Y HALL", [
        "• Desnivel Topográfico de Vereda: La Calle Beato Roque González asciende de Norte (cota 100,00 m en esquina Pasaje Rocha) a Sur (98,77 -> 96,86 m).",
        "• 1) ESCALERA DE ENTRADA PRINCIPAL ('ESC. ENTRADA' / RootG14-G37, U = 36,16..41,47 m): Escalinata frontal abierta de hormigón/piedra de 7 alzadas",
        "  que salva el desnivel desde la vereda (NPT -0,57/-0,33 m) hasta la explanada del Pórtico Peatonal ('TE 414', NPT +0,07/+0,90 m, luz 2,17 m).",
        "• 2) CERRAMIENTO VIDRIADO, RAMPA PEATONAL (10%) Y ÁRBOL PATRIMONIAL (RootG13 / RootG227, U = 28,08..36,27 m, V = 0,00..14,48 m):",
        "  A la izquierda de la escalera se extiende la baranda/reja de paños de vidrio templado con parantes negros ('5-Marco' y '5-Paneles Vidrio', h=2,60 m),",
        "  detrás de la cual se desarrollan los 2 tramos de rampa accesible al 10% y el jardín a cota NP -0,07 m que preserva el Árbol Patrimonial Histórico.",
        "• 3) PÓRTICO LATERAL DE 5 COLUMNAS Y CAJA VIDRIADA DEL HALL DE ENTRADA (RootG60..G64 y 0-VIDRIOS, U = 17,58..28,06 m, V = 3,25..14,20 m):",
        "  Al subir la escalera se accede al Foyer semicubierto en doble altura (h = 5,23 m) ritmado por 5 columnas de piedra/hormigón en U = 27,41..28,06 m",
        "  y al cerramiento vidriado lateral de 10,95 m (7,14 m en doble altura h=5,23 m + 3,81 m en simple altura h=2,40 m) del Hall de Acceso (19,03 × 5,51 m)",
        "  que aloja recepción, estar lounge y las puertas en acero inoxidable de los 2 ascensores (ASC. 1 y ASC. 2) y la Escalera Principal Presurizada.",
    ]),
    ("C. SISTEMA DUAL DE ACCESO DE VEHÍCULOS SOBRE CALLE BEATO ROQUE GONZÁLEZ (V = 14,48..20,93 m)", [
        "• Ubicación: A la derecha de la Escalera Peatonal (hacia la esquina Norte con el Pasaje continuación Calle Rocha), enmarcado por un pórtico de",
        "  hormigón visto ('5-Parantes', RootG38/G42) con dos portones vehiculares metálicos gris grafito ('5-Portones', RootG41 y RootG43, de 2,88 × 2,38 m c/u):",
        "• 1) ACCESO VEHICULAR A PLANTA BAJA Y ENTREPISO ('INGRESO VEHICULAR', Portón RootG41 en U=35,14 m, V=14,78..17,66 m + Rampa RootG228):",
        "  Arranca en calzada a NP -1,35 m (junto a 'tapa acceso trafo'), sube con pendiente del 6% hasta NP ±0,00 m, atraviesa el segundo portón interior",
        "  (RootG46 en U=17,48 m) y distribuye a las 17 cocheras de Planta Baja (b1–b17, calle de 6,00 m) y a la rampa interna (18%) hacia las 16 cocheras",
        "  de Entrepiso (c1–c16, NP +2,80 m).",
        "• 2) ACCESO VEHICULAR DIRECTO A SUBSUELO ('INGRESO VEHICULAR A NIVEL -1.40 / -2.50', Portón RootG43 en U=35,14 m, V=17,76..20,64 m + RootG226):",
        "  Contiguo al límite Norte del lote (esquina Pasaje Rocha); desciende con pendiente del 15–16% desde NP -1,40 m hasta el Subsuelo (NP -2,80 m),",
        "  donde sirve a 22/24 cocheras (a1–a22), Cabina Trafo, Grupo Electrógeno y Bauleras (20 m²).",
        "• 3) PORTÓN AUXILIAR SUR (RootG40, 2,88 × 2,38 m en U = 36,08 m, V = 0,24..3,13 m): Cierre del extremo Sur de la batería de cocheras.",
    ]),
    ("D. CORRECCIÓN DE LOS 5 ERRORES EN LA GENERACIÓN DE RENDERS (CERROJOS TÉCNICOS KIMI 3.1)", [
        "• Error 1 (Frente vs. Lateral): El Hall, la Escalera, el Árbol Patrimonial y los 2 Accesos Vehiculares se renderizan sobre el LATERAL ESTE",
        "  (Calle Beato Roque González N° 414, cámara en U=+48m mirando a -U), con los balcones de la torre mirando hacia la derecha (+V, Pasaje Calle Rocha).",
        "• Error 2 (Distancia a Encarnación): El Río Paraná tiene ~2,8 km de ancho; la costa paraguaya debe ser una línea lejana en el horizonte (<1,5% de alto).",
        "• Error 3 (Falsa Isla en Toma Aérea): Prohibido recortar el terreno en círculo rodeado de agua; hacia el Sur (-V) y Oeste (-U) continúa la trama",
        "  urbana firme de Villa Sarita y hacia el Este (+U) el Parque República del Paraguay y el Anfiteatro sobre la barranca.",
        "• Error 4 y 5 (Lado del Anfiteatro y Rotación de 15,8°): Corregido el signo de UY (+0,13729 en vez de -0,13729). El Anfiteatro queda en U=+125m,",
        "  V=+0,9m (exactamente al costado Este del edificio): a la DERECHA mirando desde el balcón/terraza al río, y a la IZQUIERDA mirando desde el río/Costanera.",
    ]),
]

y = 160
for sec_title, bullets in sections_f:
    h_box = 32 + len(bullets) * 21
    d2.rectangle([rx + 12, y - 4, W2 - 35, y + h_box], fill=(26, 34, 48), outline=(60, 80, 110))
    d2.text((rx + 22, y + 2), sec_title, fill=(255, 220, 110), font=f_body)
    y += 28
    for b in bullets:
        col = (240, 245, 250) if not b.startswith("• Error") else (255, 210, 160)
        d2.text((rx + 26, y), b, fill=col, font=f_small)
        y += 21
    y += 14

out_l2 = DST / "02_LAMINA_RELEVAMIENTO_FACHADA_LATERAL_ESCALERA_VEHICULOS_Y_ROCHA.png"
im2.save(out_l2, "PNG")
im2_small = im2.resize((900, 634), Image.Resampling.LANCZOS)
im2_small.save(ART / "preview_lamina2_fachada_accesos.jpg", "JPEG", quality=55, optimize=True)
print("Lamina 2 saved:", out_l2.stat().st_size, "preview:", (ART / "preview_lamina2_fachada_accesos.jpg").stat().st_size)
