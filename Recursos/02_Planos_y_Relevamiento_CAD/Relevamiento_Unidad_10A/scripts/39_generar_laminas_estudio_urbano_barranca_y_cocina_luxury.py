import os
import json
import shutil
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_LAM_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\laminas_forenses"
os.makedirs(REPO_LAM_DIR, exist_ok=True)

# Copy JSON knowledge base to Dossiers folder and Artifact folder as well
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

# ==============================================================================
# LAMINA 04: ESTUDIO PROFUNDO DEL BARRIO, LINDEROS REALES, BARRANCA Y SIGHTLINES
# ==============================================================================
W, H = 2400, 1650
lam4 = Image.new("RGB", (W, H), (14, 17, 23))
draw4 = ImageDraw.Draw(lam4)

# Header
draw4.rectangle([0, 0, W, 95], fill=(22, 27, 36))
draw4.line([0, 95, W, 95], fill=(212, 175, 55), width=3)
draw4.text((35, 18), "LAMINA 04 — ESTUDIO INTEGRAL DEL BARRIO, CATASTRO, LINDEROS REALES, BARRANCA Y CONOS VISUALES", font=get_font(28, True), fill=(245, 238, 220))
draw4.text((35, 56), "TORRE EDMON (FIDEICOMISO COSTA POSADAS) | Seccion 01, Chacra 166, Manzana 214, Parcelas 18 a 22 (1.025,50 m2) | Ordenanza 492/2022 & Escritura N° 151/2018", font=get_font(18, False), fill=(180, 195, 215))

# Panel 1 (Top-Left): Croquis Catastral & Ocupacion Calle Rocha
p1_box = [30, 115, 790, 845]
draw4.rectangle(p1_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((45, 125), "1. RELEVAMIENTO CATASTRAL Y PASAJE CONTINUACION CALLE ROCHA (8)", font=get_font(17, True), fill=(255, 215, 100))

im_acta9 = Image.open(os.path.join(OUT_DIR, "zoom_acta_p9_relevamiento.jpg")).convert("RGB")
im_acta9.thumbnail((355, 420))
lam4.paste(im_acta9, (45, 160))

im_croq = Image.open(os.path.join(OUT_DIR, "zoom_croquis_lotes_divididos.jpg")).convert("RGB")
im_croq.thumbnail((355, 420))
lam4.paste(im_croq, (415, 160))

notes_p1 = [
    "• Lote Unificado (Lotes 4, 5, 6, 7 y 8 = Parcelas 18 a 22): Sup. 1.025,50 m2.",
    "• Frente Este (B-C) s/ Calle Beato Roque Gonzalez (N° 414): 21,00 m.",
    "• Frente Norte (A-B) s/ Pasaje continuacion Calle Rocha (Pasaje La Rivera): 43,30 m.",
    "• Lindero Sur (D-E = 8,30 m + C-D = 35,00 m): Parcela 17 (Yamaguchi Hnos.).",
    "• Servidumbre Real Perpetua de Vista (Escritura N° 151/2018): Las viviendas bajas",
    "  frente al Pasaje Rocha (Parcelas 1 a 18) tienen PROHIBICION PERPETUA de",
    "  superar los 8,50 m / 9,00 m de altura. Desde el 2°/3° piso la vista es 100% libre."
]
y_t = 595
for line in notes_p1:
    draw4.text((45, y_t), line, font=get_font(16, False), fill=(225, 232, 240))
    y_t += 32

# Panel 2 (Top-Center): Cortes Geotecnicos A-A y B-B (Informe Ing. Leoni)
p2_box = [815, 115, 1585, 845]
draw4.rectangle(p2_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((830, 125), "2. PERFIL GEOTECNICO Y ALTIMETRIA IGM DE LA BARRANCA (CORTES A-A Y B-B)", font=get_font(17, True), fill=(255, 215, 100))

im_corte = Image.open(os.path.join(OUT_DIR, "zoom_fundaciones_corte_barranca_fig1_fig2.jpg")).convert("RGB")
im_corte.thumbnail((430, 440))
lam4.paste(im_corte, (830, 160))

im_topo = Image.open(os.path.join(OUT_DIR, "zoom_fundaciones_topografia_fig3.jpg")).convert("RGB")
im_topo.thumbnail((300, 440))
lam4.paste(im_topo, (1270, 160))

notes_p2 = [
    "• Macizo Basaltico (Formacion Serra Geral): Densidad 2,17 tn/m3, qu = 34 a 50 MPa.",
    "• 2° Subsuelo (Fundacion s/ basalto alveolar): Cota IGM +94,20 m (NPT -5,76 m).",
    "• 1° Subsuelo (Cocheras): Cota IGM +96,70 m | Terreno en sondeos: +97,90 a +98,70 m.",
    "• Planta Baja / Hall (+0,00 m) y SUM (+1,20 m): Cota IGM ~+99,50 a +100,70 m.",
    "• Av. Costanera (+84,50 m) y Rio Parana (+83,00 m): Desnivel de barranca = 15 a 18,7 m.",
    "• Piso 10° (Unidad 10 A): NPT +30,28 m (~46,8 m sobre el nivel del Rio Parana).",
    "• Piso 14° (Terraza Piscina): NPT +41,80 m (~58,3 m sobre el Rio; arboles 40 m abajo)."
]
y_t = 610
for line in notes_p2:
    draw4.text((830, y_t), line, font=get_font(15, False), fill=(225, 232, 240))
    y_t += 31

# Panel 3 (Top-Right): Foto Aerea, Barranca Real y Anfiteatro (Sightlines)
p3_box = [1610, 115, 2370, 845]
draw4.rectangle(p3_box, fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw4.text((1625, 125), "3. IMPLANTACION AEREA, BARRANCA REAL Y ANFITEATRO M. A. RAMIREZ", font=get_font(17, True), fill=(255, 215, 100))

im_aer = Image.open(os.path.join(OUT_DIR, "zoom_foto_aerea_sitio.jpg")).convert("RGB")
im_aer.thumbnail((355, 250))
lam4.paste(im_aer, (1625, 160))

im_bar = Image.open(os.path.join(OUT_DIR, "zoom_barranca_real.jpg")).convert("RGB")
im_bar.thumbnail((355, 250))
lam4.paste(im_bar, (1995, 160))

folleto_dir = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Catalogo_Renders_Referencia_Folleto"
folleto_files = sorted(os.listdir(folleto_dir))
def find_ref(prefix):
    for f in folleto_files:
        if f.startswith(prefix):
            return os.path.join(folleto_dir, f)
    raise FileNotFoundError(prefix)

im_anf = Image.open(find_ref("06_ref_")).convert("RGB")
im_anf.thumbnail((355, 200))
lam4.paste(im_anf, (1625, 420))

im_cost = Image.open(find_ref("02_ref_")).convert("RGB")
im_cost.thumbnail((355, 200))
lam4.paste(im_cost, (1995, 420))

notes_p3 = [
    "• Anfiteatro M. A. Ramirez: Al ESTE/NORESTE (U = +125,49 m) cruzando Beato R. Gonzalez.",
    "  - Mirando desde el departamento hacia el Rio (Norte): Anfiteatro a la DERECHA.",
    "  - Mirando desde la Costanera/Rio hacia el edificio (Sur): Anfiteatro a la IZQUIERDA.",
    "  - Render 06_ref (arriba izq.): Vista real desde las gradas del Anfiteatro mirando al Oeste.",
    "• Rio Parana y Encarnacion: Cauce de 2.500 a 2.850 m de ancho. Costa de Encarnacion",
    "  a 2,8 - 3,8 km al Noreste (horizonte lejano con bruma; JAMAS un canal proximo)."
]
y_t = 635
for line in notes_p3:
    draw4.text((1625, y_t), line, font=get_font(15, False), fill=(225, 232, 240))
    y_t += 31

# Panel 4 (Bottom Full-Width): Esquema Arquitectonico de la Cuadra s/ Calle Beato Roque Gonzalez y Linderos Reales
p4_box = [30, 870, 2370, 1620]
draw4.rectangle(p4_box, fill=(20, 25, 34), outline=(212, 175, 55), width=2)
draw4.text((45, 885), "4. ALZADO URBANO VERIFICADO SOBRE CALLE BEATO ROQUE GONZALEZ (MIRANDO DE FRENTE LA ENTRADA DEL EDIFICIO HACIA EL OESTE)", font=get_font(20, True), fill=(255, 220, 110))

# Paste official entrance renders 09_ref and 11_ref on the right side of Panel 4
im_acc11 = Image.open(find_ref("11_ref_")).convert("RGB")
im_acc11.thumbnail((500, 320))
lam4.paste(im_acc11, (1835, 930))
draw4.text((1835, 1255), "Render Oficial 11_ref: Frente de Acceso N° 414 s/ Beato R. Gonzalez", font=get_font(14, True), fill=(255, 215, 100))

im_acc09 = Image.open(find_ref("09_ref_")).convert("RGB")
im_acc09.thumbnail((500, 300))
lam4.paste(im_acc09, (1835, 1290))
draw4.text((1835, 1592), "Render Oficial 09_ref: Escalinata central, SUM a izq. y cocheras a der.", font=get_font(14, True), fill=(255, 215, 100))

# Draw precision architectural elevation diagram of Calle Beato Roque Gonzalez (looking West at the entrance)
# X range: 60 to 1790, Ground baseline Y = 1480
gx1, gx2, gy = 60, 1790, 1450
draw4.line([gx1, gy, gx2, gy], fill=(180, 190, 205), width=4)
draw4.text((70, gy + 12), "<-- SUR (Hacia Calle Sgto. Cabral 12)", font=get_font(16, True), fill=(170, 200, 255))
draw4.text((980, gy + 12), "NORTE (Fin de Calle Beato R. Gonzalez) -->", font=get_font(16, True), fill=(170, 200, 255))

# 1) LEFT NEIGHBOR (South): Edificio de Departamentos de 3 Plantas (Lote Yamaguchi Hnos.)
# x: 90 to 460, height: 3 stories (~10m -> 195 px)
draw4.rectangle([90, gy - 195, 460, gy], fill=(55, 65, 82), outline=(140, 165, 200), width=3)
for fl in range(1, 3):
    y_fl = gy - fl * 65
    draw4.line([90, y_fl, 460, y_fl], fill=(110, 130, 160), width=2)
for wx in range(120, 430, 75):
    for wy in [gy - 175, gy - 110, gy - 45]:
        draw4.rectangle([wx, wy, wx + 45, wy + 30], fill=(35, 45, 60), outline=(160, 185, 215), width=1)
draw4.text((115, gy - 255), "LINDERO IZQUIERDO (SUR)", font=get_font(17, True), fill=(255, 180, 100))
draw4.text((115, gy - 230), "Edificio de Departamentos de 3 Plantas", font=get_font(15, True), fill=(235, 240, 250))
draw4.text((115, gy - 208), "(Parcela 17 - Lote Yamaguchi Hnos. ~10,0 m)", font=get_font(14, False), fill=(190, 205, 225))

# 2) CENTER: TORRE EDMON (Frente Este de 21,00 m sobre Calle Beato Roque Gonzalez N° 414)
# x: 460 to 1080 (620 px = 21.00 m)
# Tower shaft rising up to top of diagram (y = 940)
draw4.rectangle([490, 945, 1050, gy], fill=(42, 52, 68), outline=(212, 175, 55), width=3)
for lvl in range(1, 9):
    y_l = gy - 90 - lvl * 50
    if y_l > 945:
        draw4.line([490, y_l, 1050, y_l], fill=(95, 110, 135), width=1)
        # North balconies projecting to the right (North)
        draw4.rectangle([1050, y_l - 8, 1105, y_l + 6], fill=(230, 235, 242), outline=(180, 190, 205), width=1)

# Left of Edmon entrance (South sector x: 460 to 690): Terraza Jardin del SUM (+1,20 m) + Baranda de vidrio + Arbol preservado
draw4.rectangle([460, gy - 32, 690, gy], fill=(120, 115, 108), outline=(200, 200, 200), width=2)
draw4.rectangle([460, gy - 62, 690, gy - 32], fill=(80, 150, 185), outline=(180, 230, 255), width=2)
draw4.ellipse([510, gy - 165, 640, gy - 55], fill=(45, 115, 65), outline=(95, 185, 115), width=2)
draw4.line([575, gy - 60, 575, gy - 32], fill=(110, 80, 50), width=6)
draw4.text((472, gy - 26), "Terraza SUM + Baranda Vidrio", font=get_font(13, True), fill=(255, 255, 255))

# Center of Edmon entrance (x: 690 to 875): Escalinata Peatonal de 7 alzadas + Portico Hormigon N° 414 + Hall Doble Altura
draw4.rectangle([690, gy - 92, 875, gy], fill=(165, 160, 152), outline=(240, 220, 150), width=3)
draw4.rectangle([710, gy - 80, 855, gy - 28], fill=(35, 75, 105), outline=(212, 175, 55), width=2)
for st in range(4):
    draw4.line([695, gy - st * 7, 870, gy - st * 7], fill=(90, 90, 90), width=2)
draw4.text((712, gy - 115), "PORTICO N° 414 + ESCALINATA", font=get_font(14, True), fill=(255, 225, 110))

# Right of Edmon entrance (North sector x: 875 to 1080): Porton Metalico + 2 Rampas Vehiculares (a 1°SS y PB)
draw4.rectangle([875, gy - 65, 1080, gy], fill=(30, 34, 42), outline=(150, 160, 175), width=2)
draw4.line([977, gy - 65, 977, gy], fill=(120, 130, 145), width=2)
draw4.text((890, gy - 45), "Porton + 2 Rampas", font=get_font(14, True), fill=(210, 220, 235))
draw4.text((890, gy - 25), "(1°SS y PB Cocheras)", font=get_font(13, False), fill=(180, 195, 215))

draw4.text((545, 918), "TORRE EDMON — FRENTE DE ACCESO (21,00 m s/ Beato R. Gonzalez)", font=get_font(16, True), fill=(255, 220, 110))

# 3) PASAJE PEATONAL DE LA CONTINUACION DE LA CALLE ROCHA (x: 1080 to 1165)
draw4.rectangle([1080, gy - 15, 1165, gy], fill=(95, 105, 85), outline=(180, 210, 150), width=2)
draw4.text((1065, gy - 165), "Pasaje Cont.", font=get_font(14, True), fill=(160, 240, 160))
draw4.text((1065, gy - 145), "Calle Rocha", font=get_font(14, True), fill=(160, 240, 160))
draw4.text((1065, gy - 125), "(Peatonal)", font=get_font(13, False), fill=(160, 240, 160))
draw4.line([1120, gy - 105, 1120, gy - 18], fill=(160, 240, 160), width=2)

# 4) RIGHT NEIGHBOR (North Corner where street ends at barranca): Vivienda de 2 Plantas (Parcela 9, Casa N° 430, <= 8.50 m)
# x: 1165 to 1465, height: 2 stories (~7.5 - 8.5m -> 130 px)
draw4.rectangle([1165, gy - 130, 1465, gy], fill=(75, 68, 62), outline=(235, 190, 120), width=3)
draw4.line([1165, gy - 65, 1465, gy - 65], fill=(140, 125, 110), width=2)
draw4.polygon([(1155, gy - 130), (1315, gy - 160), (1475, gy - 130)], fill=(125, 70, 55), outline=(235, 190, 120))
for wx in [1195, 1295, 1385]:
    draw4.rectangle([wx, gy - 115, wx + 45, gy - 80], fill=(40, 48, 58), outline=(210, 190, 160), width=1)
    draw4.rectangle([wx, gy - 50, wx + 45, gy - 15], fill=(40, 48, 58), outline=(210, 190, 160), width=1)

# Dashed red line showing the Perpetual View Easement cap (+8.50m / +9.00m)
draw4.line([1050, gy - 165, 1780, gy - 165], fill=(255, 95, 95), width=3)
draw4.text((1170, gy - 255), "LINDERO DERECHO (NORTE — ULTIMA PROPIEDAD EN ESQUINA)", font=get_font(16, True), fill=(255, 180, 100))
draw4.text((1170, gy - 232), "Vivienda de 2 Plantas (Parcela 9, Casa N° 430) donde finaliza la calle", font=get_font(15, True), fill=(240, 240, 245))
draw4.text((1170, gy - 208), "Tope Perpetuo de Altura <= 8,50 m / 9,00 m (Servidumbre Esc. N° 151/2018)", font=get_font(14, True), fill=(255, 120, 120))

# 5) BARRANCA BASALTICA ESCALONADA Y AV. COSTANERA + RIO PARANA (x: 1465 to 1790 descending)
draw4.polygon([(1465, gy), (1560, gy + 35), (1650, gy + 95), (1730, gy + 140), (1790, gy + 140), (1790, gy + 160), (1465, gy + 160)], fill=(45, 85, 55), outline=(110, 195, 125))
draw4.rectangle([1690, gy + 125, 1795, gy + 150], fill=(40, 115, 185), outline=(130, 200, 255), width=2)
draw4.text((1485, gy + 5), "Talud Barranca Basaltica", font=get_font(14, True), fill=(150, 235, 165))
draw4.text((1485, gy + 25), "(Desnivel -15 a -18,7 m)", font=get_font(13, False), fill=(150, 235, 165))
draw4.text((1600, gy + 102), "Av. Costanera y Rio Parana (+83 m)", font=get_font(13, True), fill=(130, 210, 255))

lam4_art = os.path.join(OUT_DIR, "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png")
lam4_repo = os.path.join(REPO_LAM_DIR, "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png")
lam4.save(lam4_art)
lam4.save(lam4_repo)

# Save < 55KB preview of Lamina 04
prev4 = lam4.copy()
prev4.thumbnail((900, 620))
prev4.save(os.path.join(OUT_DIR, "preview_lamina4_barrio_barranca.jpg"), quality=58)

# ==============================================================================
# LAMINA 05: ANATOMIA FIEL DE LA COCINA UNIDAD 10 A Y ESTANDAR DREAMINA LUXURY
# ==============================================================================
lam5 = Image.new("RGB", (W, H), (14, 17, 23))
draw5 = ImageDraw.Draw(lam5)

draw5.rectangle([0, 0, W, 95], fill=(22, 27, 36))
draw5.line([0, 95, W, 95], fill=(212, 175, 55), width=3)
draw5.text((35, 18), "LAMINA 05 — CONCILIACION GEOMETRICA DE LA COCINA UNIDAD 10 A Y ESTANDAR DREAMINA / PINTEREST LUXURY", font=get_font(26, True), fill=(245, 238, 220))
draw5.text((35, 56), "Fidelidad 100% a PLANTA_TIPO_OFICIAL_A05.pdf (4,40 x 2,75 m) + Lavadero (2,64 x 1,99 m) + Salida Independiente a Balcon con Parrilla + Horno Empotrado", font=get_font(18, False), fill=(180, 195, 215))

# Left Column: Official CAD Floor Plan Crop (A05) + Colored Brochure Plan Crop
draw5.rectangle([30, 115, 860, 1620], fill=(24, 29, 38), outline=(212, 175, 55), width=2)
draw5.text((45, 128), "1. VERDAD GEOMETRICA EN PLANO OFICIAL (A05 + BROCHURE)", font=get_font(18, True), fill=(255, 215, 100))

im_a05_k = Image.open(os.path.join(OUT_DIR, "zoom_a05_cocina_lavadero_parrilla.jpg")).convert("RGB")
im_a05_k.thumbnail((790, 520))
lam5.paste(im_a05_k, (50, 165))
draw5.text((50, 695), "Plano Oficial PLANTA_TIPO_OFICIAL_A05.pdf (Norte/Balcon hacia abajo en la lamina CAD):", font=get_font(15, True), fill=(255, 215, 100))

im_fol_k = Image.open(os.path.join(OUT_DIR, "zoom_folleto_cocina_small.jpg")).convert("RGB")
im_fol_k.thumbnail((790, 440))
lam5.paste(im_fol_k, (50, 725))

rules_k = [
    "LAS 4 CONDICIONES ARQUITECTONICAS INNEGOCIABLES DE LA COCINA (UNIDAD 10 A):",
    "1) BORDE OESTE (Hacia Comedor): Isla/Barra desayunadora en marmol Calacatta en cascada",
    "   (~2,60 x 0,90 m) con 3-4 banquetas de cuero suela + nicho de Heladera (HE) en madera.",
    "2) BORDE SUR (Fondo Cocina): Puerta de acceso interior al LAVADERO independiente",
    "   (2,64 x 1,99 m con bacha de lavar, lavarropas LR y salida al Palier Tecnico).",
    "3) BORDE ESTE (Muro Medianero Central): Mesada y alzada continua en marmol Calacatta,",
    "   bacha doble, anafe 4 hornallas, alacenas superiores en madera nogal con luz LED calida",
    "   y COLUMNA / TORRE DE HORNO EMPOTRADO Y MICROONDAS a media altura.",
    "4) BORDE NORTE (Hacia Balcon): Puerta-ventana corrediza de SALIDA INDEPENDIENTE al",
    "   balcon aterrazado, enfrentando directamente la PARRILLA GOURMET con bacha y la",
    "   barra exterior con 2 banquetas altas."
]
y_tk = 1185
for idx, rline in enumerate(rules_k):
    fnt = get_font(16, True) if idx in (0, 1, 3, 5, 8) else get_font(15, False)
    col = (255, 215, 100) if idx == 0 else ((170, 235, 190) if idx in (1, 3, 5, 8) else (225, 232, 240))
    draw5.text((48, y_tk), rline, font=fnt, fill=col)
    y_tk += 36

# Right Column: The 4 Canonical Luxury Reference Renders (18_ref, 19_ref, 20_ref, 21_ref, 22_ref)
draw5.rectangle([885, 115, 2370, 1620], fill=(24, 29, 38), outline=(70, 85, 110), width=2)
draw5.text((905, 128), "2. CANON ESTETICO Y MOBILIARIO DE LUJO (ESTANDAR DREAMINA / PINTEREST / RENDERS OFICIALES 18 A 22)", font=get_font(18, True), fill=(255, 215, 100))

lux_cards = [
    ("19_ref_", "CANON A (19_ref): Isla Calacatta en cascada + 4 banquetas de cuero + Alacenas Nogal con LED + Torre de Horno y Microondas empotrados + Ventanal salida al balcon"),
    ("20_ref_", "CANON B (20_ref): Integracion Comedor-Cocina + Mesa de marmol y sillas de autor + Isla Calacatta + Paso lateral hacia Lavadero/Privado + Salida al balcon"),
    ("21_ref_", "CANON C (21_ref): Vista desde el interior de la Cocina tras la isla Calacatta mirando al Comedor, panelado vertical de madera nogal y balcon al Rio Parana"),
    ("22_ref_", "CANON D (22_ref): Balcon Aterrazado frente a la salida independiente de la cocina con Barra Exterior en madera, 2 banquetas altas y PARRILLA GOURMET con bacha"),
]

for idx, (pref, caption) in enumerate(lux_cards):
    im_c = Image.open(find_ref(pref)).convert("RGB")
    im_c.thumbnail((700, 480))
    cx = 905 + (idx % 2) * 730
    cy = 175 + (idx // 2) * 535
    lam5.paste(im_c, (cx, cy))
    # Wrap caption in two lines
    draw5.text((cx, cy + 405), caption[:78], font=get_font(15, True), fill=(255, 220, 115))
    draw5.text((cx, cy + 428), caption[78:], font=get_font(14, False), fill=(215, 225, 238))

# Bottom right synthesis box: Why previous kitchen renders failed & how the new system enforces quality
draw5.rectangle([905, 1235, 2345, 1595], fill=(18, 22, 30), outline=(212, 175, 55), width=2)
draw5.text((925, 1250), "3. DIAGNOSTICO RED-TEAM: POR QUE FALLARON LOS RENDERS PREVIOS DE LA COCINA Y SOLUCION DEFINITIVA", font=get_font(18, True), fill=(255, 140, 120))
diag_lines = [
    "• Falla en v1/v2 (IA sin anclaje CAD): Omitio la puerta al lavadero, unifico los ventanales eliminando la salida independiente de la cocina al balcon,",
    "  omitio la columna de horno empotrado y omitio la parrilla en el balcon.",
    "• Falla en v3 (Blender Workbench): Geometria esteril de cajas planas sin materiales PBR ni iluminacion multicapa.",
    "• Falla en v4 (Reuso de INT-G-min.jpg): Utilizo un viejo render descartado de anteproyecto (espejado, con ladrillo visto rustico, muebles crema bajos",
    "  sin alacenas superiores y cocina de pie economica) que contradice tanto la Planta Oficial A05 como el interiorismo Quiet Luxury de Torre Edmon.",
    "• SOLUCION IMPLEMENTADA EN EL SISTEMA DE CONOCIMIENTO: Todo render de la Cocina 10 A debe anclar su camara a las coordenadas exactas de",
    "  PLANTA_TIPO_OFICIAL_A05.pdf (Isla Calacatta al Oeste, Mesada + Torre de Horno Empotrado al Este, Puerta a Lavadero al Sur, Salida Independiente",
    "  a Balcon con Parrilla al Norte) y aplicar estrictamente la paleta PBR de 19_ref / 20_ref / 21_ref / 22_ref (Calacatta, Nogal, Cuero Suela, LED 2700K)."
]
y_d = 1288
for dline in diag_lines:
    draw5.text((925, y_d), dline, font=get_font(15, False), fill=(230, 236, 245))
    y_d += 35

lam5_art = os.path.join(OUT_DIR, "05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png")
lam5_repo = os.path.join(REPO_LAM_DIR, "05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png")
lam5.save(lam5_art)
lam5.save(lam5_repo)

prev5 = lam5.copy()
prev5.thumbnail((900, 620))
prev5.save(os.path.join(OUT_DIR, "preview_lamina5_cocina_luxury.jpg"), quality=58)

print("Laminas 04 y 05 generadas con exito.")
for p in ("preview_lamina4_barrio_barranca.jpg", "preview_lamina5_cocina_luxury.jpg"):
    print(p, os.path.getsize(os.path.join(OUT_DIR, p)))
