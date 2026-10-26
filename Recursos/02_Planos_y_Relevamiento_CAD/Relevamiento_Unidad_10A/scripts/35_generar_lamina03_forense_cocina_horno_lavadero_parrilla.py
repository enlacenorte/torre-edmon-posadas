# -*- coding: utf-8 -*-
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Proyecto Antigravity Edmon")
ART = Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
OUT = ROOT / "Resultados imagenes y videos"

def get_font(size, bold=False):
    for n in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        p = Path(r"C:\Windows\Fonts") / n
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

f_title = get_font(28, True)
f_sub   = get_font(19, True)
f_h3    = get_font(16, True)
f_body  = get_font(14, True)
f_small = get_font(13, False)

W, H = 2400, 1560
im = Image.new("RGB", (W, H), (14, 18, 26))
d = ImageDraw.Draw(im)

# Header
d.rectangle([0, 0, W, 92], fill=(22, 30, 44))
d.text((30, 16), "RELEVAMIENTO FORENSE DE COCINA, LAVADERO, COLUMNA DE HORNO, SALIDA INDEPENDIENTE Y PARRILLA", fill=(255, 220, 110), font=f_title)
d.text((30, 54), "Torre Edmon · Unidad 10 A (3,39 × 4,09 m) y Unidad 10 B (3,37 × 4,12 m) · Auditoría sobre PLANTA_TIPO_OFICIAL_A05.pdf + Kuri INT-G + Modelo 3D", fill=(190, 205, 225), font=f_body)

# Left Column:
# 1. Plano Ejecutivo A-05 (Cocina + Lavadero + Salida Indep. + Parrilla)
p_a05 = ART / "zoom_a05_cocina_lavadero_parrilla.jpg"
if p_a05.exists():
    ia = Image.open(p_a05).convert("RGB").resize((660, 420), Image.Resampling.LANCZOS)
    im.paste(ia, (25, 110))
    d.rectangle([25, 110, 685, 142], fill=(18, 25, 38))
    d.text((35, 117), "1. PLANO EJECUTIVO A-05: COCINA + LAVADERO + SALIDA A BALCÓN + PARRILLA", fill=(255, 225, 120), font=f_h3)
    # Callout badges on A-05:
    # Lavadero door
    d.rectangle([280, 180, 415, 212], fill=(120, 45, 20), outline=(255, 180, 80), width=2)
    d.text((286, 188), "LAVADERO 2,64×1,99", fill=(255, 240, 180), font=f_small)
    # HE + Horno
    d.rectangle([205, 215, 325, 244], fill=(25, 85, 65), outline=(100, 240, 180), width=2)
    d.text((212, 222), "HE + COL. HORNO", fill=(255, 255, 255), font=f_small)
    # Salida Indep. Balcon + Parrilla
    d.rectangle([210, 345, 395, 378], fill=(16, 75, 110), outline=(100, 220, 255), width=2)
    d.text((216, 354), "SALIDA INDEP. -> PARRILLA", fill=(255, 255, 255), font=f_small)

# 2. Plano Coloreado Oficial Folleto (Cocina + Lavadero + Parrilla)
p_col = ART / "zoom_folleto_cocina_lavadero_parrilla.jpg"
if p_col.exists():
    ic = Image.open(p_col).convert("RGB").resize((660, 460), Image.Resampling.LANCZOS)
    im.paste(ic, (25, 550))
    d.rectangle([25, 550, 685, 582], fill=(18, 25, 38))
    d.text((35, 557), "2. PLANO AMOBLADO OFICIAL: PUERTA AL LAVADERO Y SALIDA PROPIA AL ASADOR", fill=(255, 225, 120), font=f_h3)

# 3. Render Oficial Estudio Kuri (INT-G) vs Pase 3D Reconstruido (v3)
p_kuri = ART / "zoom_INT_G_solo.jpg"
p_3d = ART / "prev_P10_COCINA_v3_geom.jpg"
if p_kuri.exists():
    ik = Image.open(p_kuri).convert("RGB").resize((325, 220), Image.Resampling.LANCZOS)
    im.paste(ik, (25, 1030))
    d.rectangle([25, 1030, 350, 1058], fill=(18, 25, 38))
    d.text((32, 1036), "3A. REFERENCIA OFICIAL KURI (INT-G)", fill=(255, 225, 120), font=f_small)
if p_3d.exists():
    i3 = Image.open(p_3d).convert("RGB").resize((325, 220), Image.Resampling.LANCZOS)
    im.paste(i3, (360, 1030))
    d.rectangle([360, 1030, 685, 1058], fill=(18, 25, 38))
    d.text((367, 1036), "3B. GEOMETRÍA 3D RECONSTRUIDA (V3)", fill=(130, 240, 180), font=f_small)

# Bottom left box: Summary of 5 errors corrected in Render 17
d.rectangle([25, 1270, 685, 1535], fill=(45, 22, 28), outline=(235, 100, 110), width=2)
d.text((40, 1282), "POR QUÉ EL RENDER 17 ANTERIOR ERA INCORRECTO (AUTOPSIA):", fill=(255, 190, 130), font=f_body)
err_lines = [
    "1. Dibujaba una isla suelta con anafe y una alacena marrón flotante inexistente.",
    "2. Omitía en la pared izquierda la PUERTA DE ACCESO AL LAVADERO (0,80 × 2,05 m).",
    "3. Omitía el NICHO DE HELADERA (HE) y la COLUMNA DE HORNO Y MICROONDAS EMPOTRADO.",
    "4. Reemplazaba la SALIDA INDEPENDIENTE DE COCINA AL BALCÓN por un ventanal lateral.",
    "5. Omitía el núcleo de la PARRILLA (2,09 × 0,68 m) que está justo afuera de esa salida.",
]
yy = 1312
for el in err_lines:
    d.text((40, yy), "• " + el, fill=(240, 230, 230), font=f_small)
    yy += 38

# Center-Right Top: The Corrected Photorealistic Render 17 (17_render_unidad10a_cocina_corregido_v3.png)
p_new = ART / "17_render_unidad10a_cocina_corregido_v3.png"
if not p_new.exists():
    # Check if subagent saved jpg or other extension
    cands = sorted(ART.glob("17_render_unidad10a_cocina_corregido_v3*"))
    if cands:
        p_new = cands[-1]

rx = 710
if p_new.exists():
    inew = Image.open(p_new).convert("RGB").resize((1665, 860), Image.Resampling.LANCZOS)
    im.paste(inew, (rx, 110))
    d.rectangle([rx, 110, W - 25, 148], fill=(18, 55, 45))
    d.text((rx + 15, 118), "4. NUEVO RENDER 17 CORREGIDO (CON ACCESO A LAVADERO, COLUMNA DE HORNO EMPOTRADO, SALIDA INDEP. A BALCÓN Y PARRILLA)", fill=(150, 255, 190), font=f_sub)

# Center-Right Bottom: Complete Forensic Table of the 6 Components of the Kitchen + Laundry + Grill Zone
d.rectangle([rx, 990, W - 25, 1535], fill=(20, 26, 38), outline=(70, 95, 130), width=2)
d.text((rx + 20, 1005), "5. DESGLOSE MILIMÉTRICO DEL COMPLEJO COCINA – LAVADERO – SALIDA INDEPENDIENTE – PARRILLA (CAD + KURI)", fill=(255, 220, 110), font=f_sub)

rows = [
    ("C1", "Barra / Península Desayunadora Calacatta", "2,55 × 0,90 m (h = 1,00 m) | Paso libre der.: 1,12 m",
     "Adosada al muro izquierdo (no lleva anafe). Tapa y cascada derecha en mármol Calacatta, frente en listones verticales de madera, 2/3 banquetas altas y luminaria lineal colgante."),
    ("C2", "Puerta de Acceso Interno al Lavadero Indep.", "Vano 0,80 × 2,05 m en muro izquierdo (Y = 0,95..1,78 m)",
     "Ubicada inmediatamente detrás de la barra desayunadora sobre la pared izquierda. Conecta la cocina con el Lavadero Independiente (2,64 × 1,99 m = 5,10 m², que tiene puerta PUNTOMAD 90 al Palier)."),
    ("C3", "Nicho de Heladera (HE) + Columna Horno Empotrado", "Módulo 1,60 × 0,70 m en pared izquierda (Y = 1,90..3,47 m)",
     "Contiguo a la puerta del lavadero: aloja la Heladera doble puerta en acero inoxidable (HE, 0,85×0,70m) y la columna vertical con Horno Eléctrico Empotrado y Microondas a media altura."),
    ("C4", "Mesada Principal en 'L' + Bacha + Anafe + Campana", "Frente 3,39 m (A) / 3,37 m (B) × prof. 0,62 m + retorno L",
     "Sobre el muro divisorio central revestido de piso a techo en mármol Calacatta (sin alacenas superiores de madera): bacha doble Inox al centro-izq., anafe 4 hornallas + campana Inox a la der., y retorno bajo ladrillo visto."),
    ("C5", "Salida Independiente desde Cocina al Balcón", "Puerta-ventana vidriada (*U49, 1,65 × 2,40 m) al Norte",
     "Separada del ventanal del Comedor por el machón estructural (*U51 en X = 3917,66 m). Alineada con el paso de la barra para salir directamente desde la cocina hacia el asador sin pasar por el comedor."),
    ("C6", "Sector de Parrilla y Mesada de Asador en Balcón", "Parrilla 2,09 × 0,68 m + Bacha 0,59×0,42 m + Barra Ext.",
     "Ubicada en el balcón inmediatamente afuera de la salida independiente de la cocina: volumen gris grafito con boca de parrilla negra, tapa guillotina Inox, mesada lateral con bacha y barra exterior con 2 banquetas."),
]

y = 1045
for code, name, dim, desc in rows:
    d.rectangle([rx + 15, y - 4, W - 40, y + 72], fill=(26, 34, 50), outline=(50, 68, 95), width=1)
    d.text((rx + 28, y + 6), f"[{code}] {name}", fill=(255, 225, 120), font=f_body)
    d.text((rx + 560, y + 6), dim, fill=(140, 235, 190), font=f_body)
    d.text((rx + 28, y + 36), desc, fill=(225, 230, 240), font=f_small)
    y += 80

p_lam3 = OUT / "03_LAMINA_FORENSE_COCINA_LAVADERO_HORNO_Y_PARRILLA.png"
im.save(p_lam3, "PNG", optimize=True)
im.save(ART / "03_LAMINA_FORENSE_COCINA_LAVADERO_HORNO_Y_PARRILLA.png", "PNG", optimize=True)
prev = im.copy()
prev.thumbnail((1150, 750), Image.Resampling.LANCZOS)
prev.save(ART / "preview_lamina3_cocina_parrilla.jpg", "JPEG", quality=75)
print("Saved Lamina 03:", p_lam3.stat().st_size, "preview:", (ART / "preview_lamina3_cocina_parrilla.jpg").stat().st_size)
