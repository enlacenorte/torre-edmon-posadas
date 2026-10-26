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
lam5 = Image.new("RGB", (W, H), (14, 17, 23))
draw5 = ImageDraw.Draw(lam5)

# Header
draw5.rectangle([0, 0, W, 92], fill=(22, 27, 36))
draw5.line([0, 92, W, 92], fill=(212, 175, 55), width=3)
draw5.text((35, 16), "LAMINA 05 (V3.2 CORREGIDA) — EXACTITUD DE MEDIDAS A05 (13,60 m), OPTICA DE AMPLITUD Y COCINA ULTRA-LUXURY", font=get_font(25, True), fill=(245, 238, 220))
draw5.text((35, 54), "Alacena Superior de Punta a Punta sin espacios libres + Isla Calacatta de 2,55 m para 4 Banquetas Comodas + Lente 24-28mm + Estandar Poliform/Boffi/Dreamina", font=get_font(17, False), fill=(180, 205, 230))

# ==============================================================================
# PANEL 1 (LEFT): PLANO OFICIAL A05 CON COTAS VERIFICADAS (13,60 m x 6,18 m / 4,05 m / 4,09 m)
# ==============================================================================
p1_box = [25, 110, 960, 1695]
draw5.rectangle(p1_box, fill=(24, 29, 38), outline=(212, 175, 55), width=2)
draw5.text((42, 122), "1. MEDIDAS REALES EN PLANTA_TIPO_OFICIAL_A05.pdf (13,60 m FRENTE SOCIAL)", font=get_font(17, True), fill=(255, 215, 100))

im_cotas = Image.open(os.path.join(OUT_DIR, "zoom_a05_area_social_y_cocina_cotas.jpg")).convert("RGB")
im_cotas.thumbnail((900, 680))
lam5.paste(im_cotas, (42, 158))

# Highlight annotations over/below the CAD plan
y_c = 795
cotas_table = [
    ("TABLA DE MEDIDAS EXACTAS EXTRAIDAS DE PLANTA_TIPO_OFICIAL_A05.pdf:", True, (255, 220, 110)),
    ("• Largo Total Integrado (Estar + Comedor + Cocina): 13,60 m continuos (Oeste-Este).", True, (160, 245, 185)),
    ("  - Estar + Comedor: 10,14 m de largo (Oeste-Este).", False, (225, 232, 240)),
    ("  - Cocina Integrada: 3,39 m de ancho libre (Oeste-Este) x 4,09 m de largo (Norte-Sur).", True, (255, 225, 130)),
    ("• Ancho Transversal / Profundidad (Norte-Sur) del Ambiente Social:", True, (160, 245, 185)),
    ("  - Sector Estar (frente a los sillones): 4,05 m (+ 2,78 m de balcon = 6,83 m visuales).", False, (225, 232, 240)),
    ("  - Sector Comedor / Recepcion (eje acceso 1,91 m): SE ABRE A 6,18 m (+ 2,78 m balcon = 8,96 m).", True, (255, 195, 110)),
    ("• Balcon Terraza Corrido con Parrilla: 12,24 m de largo x 2,78 m de ancho (34,03 m2).", False, (225, 232, 240)),
    ("• Lavadero Independiente (al Sur de Cocina): 2,64 m x 1,99 m (5,25 m2) con puerta propia.", False, (225, 232, 240)),
    ("• Toilette de Recepcion: 1,60 m x 1,12 m | Dormitorio contiguo: 4,99 m x 3,21 m.", False, (225, 232, 240)),
    ("", False, (0,0,0)),
    ("POR QUE LA IMAGEN 'CANON B (20_ref)' DEL FOLLETO SE VEIA ESTRECHA Y BASICA:", True, (255, 135, 125)),
    ("1) Error Optico y Espacial en 20_ref: Uso un lente cerrado (~50 mm) encuadrando en tunel", False, (230, 235, 242)),
    ("   y adelanto el tabique gris izquierdo invadiendo el desahogo de 6,18 m del comedor.", False, (230, 235, 242)),
    ("   -> SOLUCION: Lente Gran Angular Arquitectonico 24-28 mm Tilt-Shift mostrando el", True, (160, 245, 185)),
    ("      ancho real de 6,18 m del comedor + integracion de 13,60 m + expansion al balcon.", True, (160, 245, 185)),
    ("2) Alacena Incompleta en 20_ref: Dejaba un hueco libre vacio a la izquierda.", False, (230, 235, 242)),
    ("   -> SOLUCION: El mueble de alacena superior va DE PUNTA A PUNTA (4,09 m completos)", True, (160, 245, 185)),
    ("      sin dejar espacios libres visuales hasta empalmar con la torre de hornos.", True, (160, 245, 185)),
    ("3) Isla y Mobiliario Basico: En la isla deben entrar COMODAMENTE 4 BANQUETAS", False, (230, 235, 242)),
    ("   desayunadoras (isla de 2,55 m) y el mobiliario/iluminacion sube a nivel Ultra-Luxury.", True, (160, 245, 185))
]
for txt, is_b, col in cotas_table:
    if not txt:
        y_c += 10
        continue
    draw5.text((42, y_c), txt, font=get_font(15, is_b), fill=col)
    y_c += 31

# ==============================================================================
# PANEL 2 (TOP-RIGHT): INGENIERIA A ESCALA DE LA COCINA (3,39 x 4,09 m) — ALACENA DE PUNTA A PUNTA + ISLA 4 BANQUETAS
# ==============================================================================
p2_box = [985, 110, 2375, 935]
draw5.rectangle(p2_box, fill=(22, 27, 36), outline=(212, 175, 55), width=2)
draw5.text((1005, 122), "2. REDISEÑO PARAMETRICO DE COCINA (3,39 x 4,09 m): ALACENA DE PUNTA A PUNTA + ISLA DE 4 BANQUETAS COMODAS", font=get_font(17, True), fill=(255, 215, 100))

# Left sub-diagram inside Panel 2: ELEVACION FRONTAL DEL MURO ESTE DE COCINA + ISLA (Largo Norte-Sur = 4,09 m, Altura = 2,68 m)
# Box: X = 1005 to 1710 (705 px = 4.09 m -> ~172 px per meter!), Y = 175 to 640 (465 px = 2.70 m)
ex1, ey1, ex2, ey2 = 1015, 195, 1715, 645
draw5.rectangle([ex1, ey1, ex2, ey2], fill=(16, 20, 28), outline=(140, 155, 180), width=2)
draw5.text((ex1, ey1 - 24), "ALZADO ARQUITECTONICO MURO ESTE + ISLA (4,09 m DE PUNTA A PUNTA — CERO HUECOS LIBRES)", font=get_font(13, True), fill=(255, 225, 120))

# Ceiling soffit with recessed 2700K LED cove (ey1 to ey1 + 28)
draw5.rectangle([ex1, ey1, ex2, ey1 + 28], fill=(38, 42, 50), outline=(180, 190, 205))
draw5.line([(ex1 + 4, ey1 + 28), (ex2 - 4, ey1 + 28)], fill=(255, 215, 110), width=4) # continuous warm LED cove

# Right column on North end (X: 1585 to 1715 = 0.75 m): TORRE DE HORNO EMPOTRADO Y MICROONDAS DE PISO A TECHO
draw5.rectangle([1585, ey1 + 28, 1715, ey2], fill=(92, 62, 40), outline=(212, 175, 55), width=2)
# Built-in Microwave + Built-in Oven in black obsidian glass & bronze trim
draw5.rectangle([1598, 305, 1702, 365], fill=(18, 20, 24), outline=(212, 175, 55), width=2)
draw5.rectangle([1598, 375, 1702, 475], fill=(18, 20, 24), outline=(212, 175, 55), width=2)
draw5.text((1608, 326), "MICROONDAS", font=get_font(11, True), fill=(235, 220, 185))
draw5.text((1615, 415), "HORNO EMP.", font=get_font(11, True), fill=(235, 220, 185))
draw5.text((1592, 235), "Torre Hornos", font=get_font(12, True), fill=(255, 225, 120))

# UPPER CABINET (ALACENA SUPERIOR DE PUNTA A PUNTA SIN ESPACIOS LIBRES VISUALES: X from ex1=1015 to 1585!)
# Upper tier (Nogal Canaletto fluted wood: Y from ey1+28=223 to 305)
draw5.rectangle([ex1, ey1 + 28, 1585, 305], fill=(102, 68, 44), outline=(225, 190, 130), width=2)
# Lower tier of upper cabinet (Fluted smoked glass backlit + Nogal doors from punta a punta: Y from 305 to 395)
draw5.rectangle([ex1, 305, 1585, 395], fill=(82, 56, 38), outline=(240, 205, 130), width=2)
mod_w = (1585 - ex1) // 6
for m in range(6):
    mx = ex1 + m * mod_w
    draw5.line([(mx, ey1 + 28), (mx, 395)], fill=(55, 36, 22), width=2)
    # Warm internal LED glow inside fluted glass upper cabinets
    draw5.rectangle([mx + 8, 314, mx + mod_w - 8, 386], fill=(125, 92, 55), outline=(212, 175, 55), width=1)
# Continuous under-cabinet LED strip (2700K)
draw5.line([(ex1 + 2, 396), (1585, 396)], fill=(255, 225, 125), width=4)
draw5.text((1065, 252), "ALACENA SUPERIOR DE PUNTA A PUNTA (100% CUBIERTO SIN HUECOS LIBRES)", font=get_font(13, True), fill=(255, 240, 185))
draw5.text((1095, 340), "Modulos en Nogal Canaletto + Vitrinas Fluted Glass Retroiluminadas 2700K", font=get_font(12, True), fill=(255, 230, 150))

# Bookmatched Calacatta Marble Backsplash (Y: 397 to 495) + Countertop (495 to 510)
draw5.rectangle([ex1, 397, 1585, 510], fill=(238, 235, 228), outline=(195, 188, 175), width=2)
# Subtle marble veins
draw5.line([(1040, 410), (1160, 485), (1290, 420), (1440, 490), (1560, 430)], fill=(185, 175, 155), width=2)
draw5.text((1140, 442), "Alzada y Mesada Continua en Marmol Calacatta (Bacha Doble + Anafe 4 Hornallas)", font=get_font(12, True), fill=(70, 60, 50))

# Base Cabinets (Y: 510 to ey2=645)
draw5.rectangle([ex1, 510, 1585, ey2], fill=(85, 56, 36), outline=(180, 145, 100), width=1)

# Sculptural Linear Pendant Light suspended over the Island (X: 1120 to 1500, Y: 270 to 290)
draw5.line([(1200, ey1 + 28), (1200, 275)], fill=(212, 175, 55), width=2)
draw5.line([(1420, ey1 + 28), (1420, 275)], fill=(212, 175, 55), width=2)
draw5.rectangle([1130, 275, 1490, 290], fill=(245, 225, 155), outline=(212, 175, 55), width=2)

# FOREGROUND: CALACATTA WATERFALL ISLAND (2,55 m = 438 px long, X: 1110 to 1548, Y: 485 to 645) + 4 COMFORTABLE STOOLS!
isl_x1, isl_x2, isl_y1, isl_y2 = 1105, 1545, 488, 645
# Waterfall top and 60mm side legs in Calacatta marble
draw5.rectangle([isl_x1, isl_y1, isl_x2, isl_y2], fill=(72, 48, 32), outline=(245, 242, 235), width=2)
draw5.rectangle([isl_x1, isl_y1, isl_x2, isl_y1 + 22], fill=(245, 242, 236), outline=(200, 195, 185), width=2) # top slab
draw5.rectangle([isl_x1, isl_y1, isl_x1 + 20, isl_y2], fill=(245, 242, 236), outline=(200, 195, 185), width=2) # left waterfall leg
draw5.rectangle([isl_x2 - 20, isl_y1, isl_x2, isl_y2], fill=(245, 242, 236), outline=(200, 195, 185), width=2) # right waterfall leg
# Bottom recessed LED toe-kick glow
draw5.line([(isl_x1 + 22, isl_y2 - 3), (isl_x2 - 22, isl_y2 - 3)], fill=(255, 215, 110), width=4)

# Draw the 4 COMFORTABLE BREAKFAST STOOLS (spaced evenly across 2.40 m clear span -> 4 modules of 0.60 m!)
stool_span = (isl_x2 - 25) - (isl_x1 + 25) # 390 px
stool_step = stool_span // 4 # 97 px
for s_idx in range(4):
    sx = isl_x1 + 32 + s_idx * stool_step
    # Curved cognac leather seat & low backrest
    draw5.rounded_rectangle([sx, 535, sx + 74, 578], radius=10, fill=(168, 105, 58), outline=(235, 190, 140), width=2)
    draw5.rectangle([sx + 8, 565, sx + 66, 580], fill=(145, 88, 46))
    # Slender bronze legs + footrest
    draw5.line([(sx + 16, 578), (sx + 12, isl_y2)], fill=(195, 160, 95), width=3)
    draw5.line([(sx + 58, 578), (sx + 62, isl_y2)], fill=(195, 160, 95), width=3)
    draw5.line([(sx + 14, 618), (sx + 60, 618)], fill=(212, 175, 55), width=2)
    draw5.text((sx + 18, 544), f"Banq.{s_idx+1}", font=get_font(11, True), fill=(255, 245, 230))

draw5.text((1115, 655), "<--- ISLA CALACATTA EN CASCADA DE 2,55 m CON 4 BANQUETAS COMODAS (0,60 m c/u) --->", font=get_font(13, True), fill=(160, 245, 185))

# Right sub-diagram inside Panel 2: PLANTA PARAMETRICA DE AMPLITUD Y LENTE 24-28mm (X: 1745 to 2350, Y: 195 to 645)
px1, py1, px2, py2 = 1745, 195, 2355, 645
draw5.rectangle([px1, py1, px2, py2], fill=(16, 20, 28), outline=(140, 155, 180), width=2)
draw5.text((px1, py1 - 24), "PLANTA DE AMPLITUD OPTICA (LENTE 24-28mm TILT-SHIFT vs 20_ref)", font=get_font(13, True), fill=(255, 225, 120))

# Draw scaled plan of Social + Kitchen + Foyer + Balcony inside [1765, 225, 2335, 615]
# Living-Dining (10.14m) + Kitchen (3.39m) = 13.60m total width
draw5.rectangle([1775, 285, 2195, 485], fill=(32, 42, 56), outline=(180, 200, 225), width=2) # Estar + Comedor
# Foyer expansion (6.18 m depth in center!)
draw5.rectangle([1965, 225, 2115, 285], fill=(38, 52, 68), outline=(160, 245, 185), width=2)
draw5.text((1975, 235), "Desahogo 6,18 m", font=get_font(12, True), fill=(160, 245, 185))
draw5.text((1975, 252), "(Comedor/Foyer)", font=get_font(11, False), fill=(215, 230, 240))

# Kitchen (3.39 x 4.09 m) on East side (X: 2195 to 2335, Y: 285 to 485)
draw5.rectangle([2195, 285, 2335, 485], fill=(48, 42, 36), outline=(212, 175, 55), width=2)
# Island with 4 stools in plan
draw5.rectangle([2195, 325, 2232, 448], fill=(240, 238, 230), outline=(212, 175, 55), width=2)
for sy in [332, 360, 388, 416]:
    draw5.ellipse([2174, sy, 2192, sy + 18], fill=(168, 105, 58), outline=(240, 200, 150))
# East wall cabinetry + oven tower
draw5.rectangle([2308, 285, 2335, 485], fill=(102, 68, 44), outline=(225, 190, 130))
# Laundry (2.64 x 1.99 m) above (South of) kitchen
draw5.rectangle([2215, 225, 2335, 285], fill=(40, 48, 58), outline=(150, 170, 195), width=2)
draw5.text((2225, 245), "LAVADERO", font=get_font(11, True), fill=(200, 215, 235))
draw5.text((2225, 260), "2,64 x 1,99m", font=get_font(10, False), fill=(180, 195, 215))

# Balcony (12.24 x 2.78 m) below (North of) Social + Kitchen
draw5.rectangle([1775, 485, 2335, 585], fill=(28, 58, 72), outline=(120, 210, 250), width=2)
draw5.text((1920, 528), "BALCON TERRAZA CORRIDO (12,24 m x 2,78 m) + PARRILLA AL ESTE", font=get_font(12, True), fill=(140, 225, 255))

# Camera cone (24-28mm wide-angle from West/Dining looking East/Northeast)
cam_pt = (1910, 395)
draw5.polygon([cam_pt, (2335, 265), (2335, 545)], fill=None, outline=(255, 215, 90), width=2)
draw5.ellipse([cam_pt[0]-7, cam_pt[1]-7, cam_pt[0]+7, cam_pt[1]+7], fill=(255, 90, 90))
draw5.text((1785, 385), "Camara 24-28mm", font=get_font(12, True), fill=(255, 220, 110))
draw5.text((1785, 402), "(FOV Amplio)", font=get_font(11, False), fill=(255, 220, 110))
draw5.text((1845, 592), "<--- FRENTE SOCIAL TOTAL INTEGRADO = 13,60 m (10,14 m + 3,39 m) --->", font=get_font(12, True), fill=(160, 245, 185))

# Summary bullet list at bottom of Panel 2 (Y: 685 to 920)
spec_lines = [
    "ESPECIFICACION DE ALTA COSTURA ARQUITECTONICA (ESTANDAR POLIFORM / BOFFI / MINOTTI / DREAMINA ULTRA-LUXURY):",
    "1) Alacena Superior de Punta a Punta (4,09 m): Cubre el 100% del frente sobre mesada sin huecos libres, combinando Nogal Canaletto acanalado",
    "   y vitrinas superiores en vidrio bronceado acanalado (fluted glass) con iluminacion interior calida 2700K de punta a punta.",
    "2) Isla Escultural para 4 Banquetas Comodas (2,55 x 0,95 m): Marmol Calacatta Oro/Viola con cascada doble a 45°, frente alistonado en nogal,",
    "   zocalo flotante LED y 4 banquetas de autor en cuero suela/cognac y bronce bruñido (modulo comodo de 0,60 m por comensal).",
    "3) Amplitud Espacial Real (Lente 24-28 mm Tilt-Shift): Captura el ancho real de 6,18 m del comedor/recepcion + la integracion con los",
    "   2,78 m del balcon aterrazado a traves de carpinteria minimalista piso-techo, logrando una visual ancha, luminosa y señorial."
]
y_sp = 688
for idx, sline in enumerate(spec_lines):
    draw5.text((1005, y_sp), sline, font=get_font(14, idx in (0, 1, 3, 5)), fill=(255, 215, 100) if idx == 0 else ((170, 240, 195) if idx in (1, 3, 5) else (225, 232, 240)))
    y_sp += 32

# ==============================================================================
# PANEL 3 (BOTTOM-RIGHT): AUDITORIA CRITICA DE LOS RENDERS DEL FOLLETO (18_ref a 22_ref) Y CORRECCIONES OBLIGATORIAS
# ==============================================================================
p3_box = [985, 955, 2375, 1695]
draw5.rectangle(p3_box, fill=(22, 27, 36), outline=(70, 85, 110), width=2)
draw5.text((1005, 968), "3. AUDITORIA VISUAL DE LAS REFERENCIAS DEL FOLLETO (QUE CONSERVAR vs. QUE CORREGIR Y ELEVAR A ULTRA-LUXURY)", font=get_font(16, True), fill=(255, 215, 100))

cards_audit = [
    ("19_ref_", "19_ref (Cocina): BIEN las 4 banquetas y torre de hornos; MEJORAR texturas a nivel Poliform/Boffi, alacena continua y luminaria escultural."),
    ("20_ref_", "20_ref (Canon B - CRITICO): CORREGIR efecto estrecho (abrir a 6,18 m con lente 24-28mm), COMPLETAR alacena de punta a punta y subir nivel de muebles."),
    ("18_ref_", "18_ref (Living-Comedor): Buena atmosfera calida; asegurar ventanal lateral Oeste (3,25x2,28 m) detras del sofa y mobiliario de autor."),
    ("22_ref_", "22_ref (Balcon con Parrilla): Conservar relacion directa con la salida independiente de la cocina, barra exterior con banquetas y parrilla.")
]

for idx, (pref, cap) in enumerate(cards_audit):
    im_r = Image.open(find_ref(pref)).convert("RGB")
    im_r.thumbnail((650, 275))
    cx = 1005 + (idx % 2) * 685
    cy = 1008 + (idx // 2) * 335
    lam5.paste(im_r, (cx, cy))
    is_crit = (idx == 1)
    draw5.text((cx, cy + 280), cap[:74], font=get_font(13, True), fill=(255, 135, 125) if is_crit else (255, 220, 115))
    draw5.text((cx, cy + 298), cap[74:], font=get_font(13, False), fill=(225, 232, 240))

lam5_art = os.path.join(OUT_DIR, "05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png")
lam5_repo = os.path.join(REPO_LAM_DIR, "05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png")
lam5.save(lam5_art)
lam5.save(lam5_repo)

prev5 = lam5.copy()
prev5.thumbnail((840, 600))
prev5.save(os.path.join(OUT_DIR, "preview_lamina5_v32_corregida.jpg"), quality=54)
print("Guardada preview_lamina5_v32_corregida.jpg:", os.path.getsize(os.path.join(OUT_DIR, "preview_lamina5_v32_corregida.jpg")))
