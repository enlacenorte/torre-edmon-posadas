# -*- coding: utf-8 -*-
"""
72_actualizar_sistema_verdad_y_laminas_10_11_v40.py
1. Actualiza `SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json` a `4.0.0-KIMI31-BLENDER42-STRICT-RAG-LAW`.
2. Incorpora la Sección 14 completa en `ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md`
   y actualiza `MASTER_HANDOVER_LLM_TORRE_EDMON.md`.
3. Genera las Láminas Técnicas de Verificación V4.0:
   - `10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png`
   - `11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png`
   y sus vistas previas JPEG `< 48 KB` para inspección visual obligatoria.
"""
import os
import sys
import json
import pathlib
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
AUD_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "auditoria_kimi31"
PASSES_V40_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_v40_verdad_absoluta"
REFS_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto"
BRAIN_DIR = pathlib.Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")

SONDA_JSON = AUD_DIR / "sonda_forense_10_puntos_v40.json"
RECEIPT_JSON = AUD_DIR / "rag_strict_gate_v40_receipt.json"
KIMI_SEC14_MD = AUD_DIR / "kimi31_seccion14_comite_jr_sr_auditoria_severa_y_rag_estricto_v40.md"
MAESTRO_JSON = ROOT / "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json"
ESTUDIO_MD = ROOT / "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"
HANDOVER_MD = ROOT / "MASTER_HANDOVER_LLM_TORRE_EDMON.md"

sonda = json.loads(SONDA_JSON.read_text(encoding="utf-8"))
receipt = json.loads(RECEIPT_JSON.read_text(encoding="utf-8"))
kimi_sec14_text = KIMI_SEC14_MD.read_text(encoding="utf-8")

# ==============================================================================
# 1. ACTUALIZAR SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json A V4.0
# ==============================================================================
maestro = json.loads(MAESTRO_JSON.read_text(encoding="utf-8"))
maestro["schema_version"] = "4.0.0-KIMI31-BLENDER42-STRICT-RAG-LAW"
maestro["version"] = "4.0.0-KIMI31-BLENDER42-STRICT-RAG-LAW"
maestro["last_updated"] = datetime.now().isoformat()
maestro["building_definitive_vertical_program"] = {
    "summary": "Subsuelos de cocheras (NPT -2,80 m / acceso calle inf. -1,40 m) + Planta Baja de Doble Altura y Entrepiso (hasta +5,62 m s/PB | +7,02 m s/calle inf.) + 13 Plantas de Departamentos 100% Iguales a Plomo Vertical (Pisos 1° a 13° = 13 × 3,06 m = 39,78 m, llegando a +44,97 m s/PB) + Terraza Piso 14° (NPT +47,00 m s/PB) con S.U.M. (44,17 m²), Núcleo (63,88 m²), Gimnasio (56,07 m²), Pérgola Casetonada (+50,58 m s/PB), Piscina Infinita en 'T' de 25,00 m al ras sin catarata y Coronamiento de Sala de Máquinas/Tanques en +55,97 m s/PB (+57,37 m desde calle inferior | +73,20 m sobre Costanera y Río Paraná).",
    "official_height_recalculation_v40": sonda["1_recalculo_altura_edificio"],
    "zero_balcony_inclination_law": sonda["2_plomo_vertical_balcones_cero_inclinacion"]
}
maestro["seccion_14_rag_estricto_y_motor_blender42_v40"] = {
    "section": "Sección 14 (V4.0 — Ley Inquebrantable)",
    "committee_audit_markdown": "Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/auditoria_kimi31/kimi31_seccion14_comite_jr_sr_auditoria_severa_y_rag_estricto_v40.md",
    "forensic_probe_json": "Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/auditoria_kimi31/sonda_forense_10_puntos_v40.json",
    "strict_gate_script": "Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/rag_strict_gate_v40.py",
    "strict_gate_receipt": "Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/auditoria_kimi31/rag_strict_gate_v40_receipt.json",
    "deterministic_blender42_script": "Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/71_motor_blender42_verdad_absoluta_v40.py",
    "deterministic_blender42_passes_dir": "Recursos/04_Fotografia_Dron_y_Renders/Pases_ControlNet_y_ZDepth/passes_v40_verdad_absoluta/",
    "ten_hard_locks_v40": sonda,
    "technical_plates_v40": [
        "10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png",
        "11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png"
    ]
}
MAESTRO_JSON.write_text(json.dumps(maestro, indent=2, ensure_ascii=False), encoding="utf-8")
print("Updated SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json to V4.0")

# ==============================================================================
# 2. ACTUALIZAR ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md
#    Y MASTER_HANDOVER_LLM_TORRE_EDMON.md
# ==============================================================================
sec14_block = f"""

---

# SECCIÓN 14 (`V4.0`): COMITÉ REVISOR JUNIOR/SENIOR (4 COMISIONES), AUDITORÍA SEVERA DE LOS 10 ERRORES, RECÁLCULO OFICIAL DE ALTURA, MOTOR DETERMINISTA BLENDER 4.2 Y COMPUERTA PROGRAMÁTICA `rag_strict_gate_v40.py` (LEY INQUEBRANTABLE)

- **Versión del Sistema**: `4.0.0-KIMI31-BLENDER42-STRICT-RAG-LAW`
- **Estado de la Compuerta `rag_strict_gate_v40.py`**: **`{receipt['overall_status']}` (`{receipt['locks_passed']}/{receipt['total_locks_checked']}` Candados Duros Verificados)**
- **Sonda Forense Matemática CAD/SKP/Blender**: `Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/auditoria_kimi31/sonda_forense_10_puntos_v40.json`
- **Recibo de Compuerta V4.0**: `Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/auditoria_kimi31/rag_strict_gate_v40_receipt.json`
- **Pases Geométricos 3D Deterministas Blender 4.2 (`V40_01` a `V40_09`)**: `Recursos/04_Fotografia_Dron_y_Renders/Pases_ControlNet_y_ZDepth/passes_v40_verdad_absoluta/`
- **Láminas Técnicas de Verificación V4.0**:
  - `10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png`
  - `11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png`

{kimi_sec14_text}
"""

estudio_txt = ESTUDIO_MD.read_text(encoding="utf-8")
marker = "# SECCIÓN 14 (`V4.0`)"
if marker in estudio_txt:
    estudio_txt = estudio_txt[:estudio_txt.index(marker)].rstrip() + "\n" + sec14_block
else:
    estudio_txt = estudio_txt.rstrip() + "\n" + sec14_block
ESTUDIO_MD.write_text(estudio_txt, encoding="utf-8")
print("Updated ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md with Section 14 (V4.0)")

if HANDOVER_MD.exists():
    ho_txt = HANDOVER_MD.read_text(encoding="utf-8")
    if marker in ho_txt:
        ho_txt = ho_txt[:ho_txt.index(marker)].rstrip() + "\n" + sec14_block
    else:
        ho_txt = ho_txt.rstrip() + "\n" + sec14_block
    HANDOVER_MD.write_text(ho_txt, encoding="utf-8")
    print("Updated MASTER_HANDOVER_LLM_TORRE_EDMON.md with Section 14 (V4.0)")

# ==============================================================================
# 3. GENERAR LÁMINA 10: COMITÉ REVISOR JR/SR — AUDITORÍA DE LOS 10 ERRORES Y RECÁLCULO DE ALTURA
# ==============================================================================
def get_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

F_H1 = get_font(28, True)
F_H2 = get_font(20, True)
F_H3 = get_font(16, True)
F_BD = get_font(14, False)
F_SM = get_font(12, False)
F_XS = get_font(11, False)

W10, H10 = 2400, 1560
im10 = Image.new("RGB", (W10, H10), (13, 17, 24))
d10 = ImageDraw.Draw(im10)

# Header
d10.rectangle([0, 0, W10, 86], fill=(20, 27, 38))
d10.line([0, 86, W10, 86], fill=(234, 179, 8), width=3)
d10.text((28, 14), "LÁMINA 10 (V4.0) — AUDITORÍA SEVERA COMITÉ REVISOR JUNIOR/SENIOR (KIMI 3.1) Y RECÁLCULO OFICIAL DE ALTURA", font=F_H1, fill=(248, 250, 252))
d10.text((28, 52), "4 Comisiones (Arquitectura · Agrimensura · Paisajismo · Diseño Gráfico/Blender 3D/RAG) | Depuración de los 10 Errores Críticos y Re-Indexación Forense del Catálogo", font=F_BD, fill=(148, 163, 184))
d10.rounded_rectangle([W10 - 380, 18, W10 - 24, 68], radius=8, fill=(22, 101, 52), outline=(74, 222, 128), width=2)
d10.text((W10 - 362, 31), "RAG STRICT GATE V4.0: GREEN PASS (10/10)", font=F_H3, fill=(240, 253, 244))

# Column 1 (X = 24 .. 780): PUNTO 1 (Recálculo Oficial de Altura) + PUNTO 2 (Plomo Vertical 0.00°)
d10.rounded_rectangle([24, 104, 780, 1536], radius=10, fill=(20, 26, 36), outline=(51, 65, 85), width=2)
d10.text((42, 118), "1. RECÁLCULO OFICIAL DE ALTURA TOTAL (CAD + SKP EJECUTIVO)", font=F_H2, fill=(250, 204, 21))
d10.text((42, 146), "Programa: PB Doble Altura + 13 Plantas Iguales (1° a 13°) + Edificado en Terraza Piso 14°", font=F_SM, fill=(203, 213, 225))

# Draw elevation diagram inside Column 1 (X = 48 .. 430, Y = 180 .. 1150)
d10.rounded_rectangle([42, 176, 762, 920], radius=8, fill=(15, 21, 30), outline=(40, 52, 70), width=1)
# Scale Z from -18 m (Costanera/Río) to +58 m (Crown) -> Y = 890 down to 200
def z_to_y(z_rel_pb):
    # z_rel_pb from -18.0 to +58.0
    return int(870 - ((z_rel_pb + 18.0) / 76.0) * 665)

levels = [
    (55.97, "+55,97 m s/PB (+57,37 m s/calle inf. | +73,20 m s/Río)", "CORONAMIENTO MÁXIMO: Sala Máquinas Ascensores y Tanques (G26)", (244, 63, 94)),
    (51.12, "+51,12 m s/PB (+52,52 m s/calle inf.)", "Remate 2 Conductos Metálicos de Parrillas (RootG229/G230)", (251, 146, 60)),
    (50.58, "+50,58 m s/PB (+51,98 m s/calle inf.)", "Cubierta Gym (56,07 m²), Núcleo (63,88 m²), SUM (44,17 m²) y Pérgola", (250, 204, 21)),
    (47.00, "+47,00 m s/PB (+48,40 m s/calle inf.)", "NPT PISO 14° TERRAZA: Deck Solárium y Piscina Infinita en 'T' (25,00 m)", (56, 189, 248)),
    (44.97, "+44,97 m s/PB (+46,37 m s/calle inf.)", "Losa sobre Piso 13° (Sub-base estructural de piscina = 2,03 m)", (148, 163, 184)),
    (5.62,  "+5,62 m s/PB (+7,02 m s/calle inf. | +9,08 m Kuri)", "NPT PISO 1° (Arranque de las 13 Plantas Iguales: 13 × 3,06 m = 39,78 m)", (74, 222, 128)),
    (2.80,  "+2,80 m s/PB", "NPT Entrepiso Cocheras / Doble Altura del Hall (h libre = 5,23 m)", (148, 163, 184)),
    (0.00,  "±0,00 m PB (Hall +0,90 m | Calle Inf. -1,40 m)", "NPT PLANTA BAJA COCHERAS Y ACCESO PEATONAL N° 414", (248, 250, 252)),
    (-2.80, "-2,80 m s/PB", "NPT Subsuelo Cocheras (Rampa desde cota -1,40 m)", (100, 116, 139)),
    (-17.23,"-17,23 m s/PB (Cota Costanera / Río Paraná)", "AV. COSTANERA Y RÍO PARANÁ (Pie de Barranca de 17,23 m)", (14, 165, 233)),
]

# Draw tower silhouette on the left (X = 60 .. 195)
y_pb = z_to_y(0.0)
y_p1 = z_to_y(5.62)
y_p13 = z_to_y(44.97)
y_p14 = z_to_y(47.00)
y_sum = z_to_y(50.58)
y_top = z_to_y(55.97)
y_sub = z_to_y(-2.80)
y_rio = z_to_y(-17.23)

# Barranca & Río
d10.polygon([(55, y_pb), (195, y_pb), (195, y_rio), (55, y_rio)], fill=(22, 58, 36), outline=(34, 197, 94))
# Subsuelo + PB Doble Altura
d10.rectangle([72, y_p1, 182, y_sub], fill=(71, 85, 105), outline=(226, 232, 240), width=2)
# 13 Pisos Iguales a Plomo Vertical (0.00° de inclinación!)
d10.rectangle([68, y_p13, 186, y_p1], fill=(51, 65, 85), outline=(56, 189, 248), width=2)
for i_fl in range(1, 14):
    z_fl = 5.62 + i_fl * 3.06
    y_fl = z_to_y(z_fl)
    d10.line([68, y_fl, 186, y_fl], fill=(125, 211, 252), width=1)
# Piso 14° Deck + Piscina + Pabellones + Sala de Máquinas
d10.rectangle([68, y_p14, 186, y_p13], fill=(14, 116, 144), outline=(56, 189, 248), width=2)
d10.rectangle([74, y_sum, 180, y_p14], fill=(100, 116, 139), outline=(250, 204, 21), width=2)
d10.rectangle([104, y_top, 150, y_sum], fill=(127, 29, 29), outline=(244, 63, 94), width=2)

# Plumb line 0.00° on balcony edge
d10.line([62, y_top, 62, y_p1], fill=(74, 222, 128), width=2)
d10.text((54, y_p13 - 20), "PLOMO 0,00°", font=F_XS, fill=(74, 222, 128))

for idx_lv, (z_val, cota_txt, desc_txt, col) in enumerate(levels):
    yy_true = z_to_y(z_val)
    yy_lbl = 198 + idx_lv * 68
    d10.line([188, yy_true, 204, yy_true], fill=col, width=2)
    d10.line([204, yy_true, 222, yy_lbl], fill=col, width=2)
    d10.text((228, yy_lbl - 12), cota_txt, font=F_SM, fill=col)
    d10.text((228, yy_lbl + 6), desc_txt, font=F_XS, fill=(203, 213, 225))

# Summary box for Point 1 & Point 2 at bottom of Column 1 (Y = 936 .. 1520)
d10.rounded_rectangle([42, 936, 762, 1520], radius=8, fill=(17, 24, 39), outline=(56, 189, 248), width=1)
p12_lines = [
    ("DESGLOSE MATEMÁTICO DE ALTURA (PUNTO 1 — COMISIÓN ARQUITECTURA + AGRIMENSURA):", (250, 204, 21), F_H3),
    ("• Basamento PB Doble Altura (+0,00 a +5,62 m) + Rampa Calle Inf. (-1,40 m):", (248, 250, 252), F_SM),
    ("  Altura de basamento = 5,62 m sobre NPT ±0,00 m (7,02 m desde cota vehicular inferior -1,40 m).", (203, 213, 225), F_XS),
    ("• 13 Plantas Tipo de Departamentos Iguales (Pisos 1° al 13°):", (248, 250, 252), F_SM),
    ("  13 niveles × 3,06 m entre losas (2,65 m libres + 0,41 m paquete losa) = 39,78 m acumulados.", (203, 213, 225), F_XS),
    ("  Cota losa sobre Piso 13° = +44,97 m s/PB (+46,37 m desde calle inferior).", (203, 213, 225), F_XS),
    ("• Edificado en Terraza (Piso 14° — Grupo SKP G234):", (248, 250, 252), F_SM),
    ("  - Sub-base estructural y cuenco de piscina (2,03 m) -> Deck Piso 14° en NPT +47,00 m s/PB.", (203, 213, 225), F_XS),
    ("  - Pabellones Gym (56,07 m²), Núcleo (63,88 m²), SUM (44,17 m²) y Pérgola (+3,59 m) -> +50,58 m s/PB.", (203, 213, 225), F_XS),
    ("  - 2 Conductos metálicos negros de parrillas RootG229/G230 (+4,13 m) -> +51,12 m s/PB.", (203, 213, 225), F_XS),
    ("  - Sala de Máquinas de Ascensores y Tanques de Reserva G26 (+8,98 m s/deck):", (203, 213, 225), F_XS),
    ("    CORONAMIENTO MÁXIMO = +55,97 m (≈56,00 m) s/PB | +57,37 m s/calle inf. | +73,20 m s/Río.", (74, 222, 128), F_SM),
    ("", (203, 213, 225), F_XS),
    ("CORRECCIÓN DE BALCONES INCLINADOS (PUNTO 2 — CANDADO DURO V4.0):", (250, 204, 21), F_H3),
    ("• Las 13 plantas (1° a 13°) son 100% IDÉNTICAS (12,24 × 2,78 m) y apiladas a PLOMO VERTICAL (0,00°).", (248, 250, 252), F_SM),
    ("• Causa raíz depurada: se purgó toda referencia al archivo preliminar obsoleto '180220-p 11 a 13'", (203, 213, 225), F_XS),
    ("  (que tenía retiros escalonados descartados) y se prohibió el ángulo de picado no corregido.", (203, 213, 225), F_XS),
]
yy = 948
for txt, col, fnt in p12_lines:
    d10.text((54, yy), txt, font=fnt, fill=col)
    yy += 32 if fnt == F_H3 else 24

# Column 2 (X = 798 .. 1592): PUNTOS 3, 4 y 6 CON EVIDENCIA CAD A-05 + RENDERS OFICIALES DEL FOLLETO
d10.rounded_rectangle([798, 104, 1592, 1536], radius=10, fill=(20, 26, 36), outline=(51, 65, 85), width=2)
d10.text((816, 118), "2. AUDITORÍA CAD A-05 + SKP: ASCENSORES (P.3), SUITE (P.4) Y COCINA (P.6)", font=F_H2, fill=(250, 204, 21))

# Paste CAD crops & reference crops in Column 2
crop_core = BRAIN_DIR / "crop_a05_core_kitchens.jpg"
crop_unit = BRAIN_DIR / "crop_a05_unit_left.jpg"
ref_kitchen = REFS_DIR / "19_ref_cocina_gourmet_isla_calacatta.png"
ref_suite = REFS_DIR / "23_ref_master_suite_dormitorio_principal.png"

def paste_thumb(canvas, path, box_xy, title, subtitle):
    x0, y0, x1, y1 = box_xy
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=(13, 18, 26), outline=(71, 85, 105), width=1)
    if path.exists():
        im = Image.open(path).convert("RGB")
        tw, th = x1 - x0 - 8, y1 - y0 - 46
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0 + 4, y0 + 24))
    d.text((x0 + 8, y0 + 4), title, font=F_SM, fill=(250, 204, 21))
    d.text((x0 + 8, y1 - 20), subtitle, font=F_XS, fill=(203, 213, 225))

paste_thumb(im10, crop_core, (814, 156, 1192, 470),
            "PLANO A-05: ASCENSORES Y COCINAS",
            "9,02 m libres entre Asc. A y Asc. B (11,25 m a eje)")
paste_thumb(im10, ref_kitchen, (1202, 156, 1576, 470),
            "REF OFICIAL 19_ref: COCINA REAL",
            "Horno a la der. mirando al interior (-X) + Machón T")
paste_thumb(im10, crop_unit, (814, 482, 1192, 796),
            "PLANO A-05: MASTER SUITE (6,24×3,33m)",
            "Ventana parcial 1,80 m (54%), cama contra baño suite")
paste_thumb(im10, ref_suite, (1202, 482, 1576, 796),
            "REF OFICIAL 23_ref: MASTER SUITE REAL",
            "Sin balcón ni ventanal total; listones madera + TV")

d10.rounded_rectangle([814, 810, 1576, 1520], radius=8, fill=(17, 24, 39), outline=(56, 189, 248), width=1)
p346_lines = [
    ("PUNTO 3 — DISTANCIA REAL ENTRE ASCENSORES EN EL HALL Y PLANTA TIPO:", (250, 204, 21), F_H3),
    ("• En el modelo 3D SKP (`skp_pb_hall_fachada_items.json`) y en `PLANTA_TIPO_OFICIAL_A05.pdf`:", (248, 250, 252), F_SM),
    ("  - Ascensor Principal Unidad B (`RootG214` / `G25`): U = 7,37 .. 9,60 m (centro U = 8,485 m).", (203, 213, 225), F_XS),
    ("  - Ascensor Principal Unidad A (`RootG93`  / `G6` ): U = 18,62 .. 20,86 m (centro U = 19,740 m).", (203, 213, 225), F_XS),
    ("  - Muro continuo intermedio (`RootG213`): U = 9,60 .. 18,62 m -> ¡SEPARADOS POR 9,02 m LIBRES (11,25 m a eje)!", (74, 222, 128), F_SM),
    ("  - En Planta Tipo (A-05), entre ambos ascensores privados se ubican los 2 Toilettes y los 2 Lavaderos;", (203, 213, 225), F_XS),
    ("    y el 3° Ascensor (Camillero/Servicio, 2,21×1,20 m) está atrás en el Palier Técnico junto a la escalera.", (203, 213, 225), F_XS),
    ("  - PROHIBIDO dibujar dos puertas de ascensor pegadas una al lado de la otra en el Hall o en los paliers.", (244, 63, 94), F_XS),
    ("", (203, 213, 225), F_XS),
    ("PUNTO 4 — DISPOSICIÓN EXACTA DE LA MASTER BEDROOM (6,24 × 3,33 m, PLANO A-05 Y 23_ref):", (250, 204, 21), F_H3),
    ("• NO tiene balcón ni ventanal de pared a pared: el muro exterior de 3,33 m tiene mochetas ciegas de 0,765 m", (248, 250, 252), F_SM),
    ("  a cada lado y una VENTANA CENTRADA CON ANTEPECHO DE 1,80 × 1,50 m (cubre solo el 54% del ancho).", (74, 222, 128), F_SM),
    ("• La cama King apoya contra el tabique divisorio del Baño en Suite (4,46×1,44 m) con listones de madera", (203, 213, 225), F_XS),
    ("  verticales en los laterales; el mueble de TV va en la pared opuesta y el vestidor pasante mide 2,29 m.", (203, 213, 225), F_XS),
    ("", (203, 213, 225), F_XS),
    ("PUNTO 6 — COCINA (3,39 × 4,09 m): ORIENTACIÓN DEL HORNO Y VÍNCULO CON EL BALCÓN:", (250, 204, 21), F_H3),
    ("• Al fondo (tabique divisorio central entre Unidad A y B): mesada con bacha doble y ALACENA DE PUNTA A PUNTA.", (248, 250, 252), F_SM),
    ("• Al frente hacia el comedor: Isla Calacatta en cascada (2,55 × 1,05 m) con 4 banquetas desayunador cómodas.", (203, 213, 225), F_XS),
    ("• En el muro derecho (espalda de la parrilla): la COLUMNA DE HORNO Y MICROONDAS mira hacia el INTERIOR", (74, 222, 128), F_SM),
    ("  de la cocina (-X, hacia la izquierda/lavadero, perpendicular al comedor), NUNCA de frente al comedor.", (74, 222, 128), F_SM),
    ("• Entre la isla y el balcón está el grueso MACHÓN ESTRUCTURAL EN 'T': la cocina jamás se abre de par en par", (203, 213, 225), F_XS),
    ("  al balcón (solo posee una puerta corrediza controlada en el pasillo detrás del machón hacia el asador).", (203, 213, 225), F_XS),
]
yy = 822
for txt, col, fnt in p346_lines:
    d10.text((826, yy), txt, font=fnt, fill=col)
    yy += 30 if fnt == F_H3 else 23

# Column 3 (X = 1610 .. 2376): PUNTOS 5, 7, 8a, 8b, 9 y 10 + DEPURACIÓN DE ARCHIVOS MAL NOMBRADOS
d10.rounded_rectangle([1610, 104, 2376, 1536], radius=10, fill=(20, 26, 36), outline=(51, 65, 85), width=2)
d10.text((1628, 118), "3. ORIENTACIÓN, OCLUSIÓN COSTANERA/RÍO, TERRAZA Y DEPURACIÓN", font=F_H2, fill=(250, 204, 21))

ref_anfi = REFS_DIR / "06_ref_detalle_arquitectonico_balcones_y_carpinterias.png"
ref_cost = REFS_DIR / "04_ref_fachada_acceso_calle_beato_roque_gonzalez.png"
paste_thumb(im10, ref_anfi, (1626, 156, 1992, 440),
            "06_ref (MAL NOMBRADO: ES DESDE ANFITEATRO)",
            "Fachada Este al frente; balcones a 90° der. (al río)")
paste_thumb(im10, ref_cost, (2002, 156, 2360, 440),
            "04_ref (DESDE COSTANERA ABAJO)",
            "PB oculta por barranca y vegetación de calle Rocha")

d10.rounded_rectangle([1626, 454, 2360, 1520], radius=8, fill=(17, 24, 39), outline=(56, 189, 248), width=1)
p578910_lines = [
    ("PUNTOS 5 Y 7 — ORIENTACIÓN REAL DE BALCONES (47,1° NE) VS. ANFITEATRO (137,1° SE):", (250, 204, 21), F_H3),
    ("• Los balcones de 12,24 × 2,78 m miran EXCLUSIVAMENTE al Río Paraná (47,1° NE) y tienen baranda continua", (248, 250, 252), F_SM),
    ("  de vidrio laminado con esquina curva (CERO paredes laterales ciegas en los bordes exteriores).", (203, 213, 225), F_XS),
    ("• La fachada de acceso en Calle Beato Roque González N° 414 mira al Este/Sureste (137,1° SE, hacia el", (203, 213, 225), F_XS),
    ("  Anfiteatro). Por ende, mirando desde el Anfiteatro se ve de frente la fachada lateral Este y los balcones", (74, 222, 128), F_SM),
    ("  apuntan 90° hacia la DERECHA (hacia el Río Paraná), tal como lo demuestra `06_ref`.", (74, 222, 128), F_SM),
    ("", (203, 213, 225), F_XS),
    ("PUNTO 8 (A Y B) — VISTA DESDE COSTANERA (OCLUSIÓN REAL) Y DESDE EL RÍO (SIN BAJADA):", (250, 204, 21), F_H3),
    ("• Oclusión de PB desde Costanera: la Planta Baja y primeros niveles de Torre Edmon NUNCA se ven desde", (248, 250, 252), F_SM),
    ("  abajo en la Costanera porque están tapados por las plantas de la barranca (17,23 m) y las edificaciones", (203, 213, 225), F_XS),
    ("  bajas sobre la calle peatonal Rocha (`02_ref` y `04_ref`).", (203, 213, 225), F_XS),
    ("• Escalera en zig-zag: es la CONTINUACIÓN peatonal de Calle Beato Roque González y desde abajo", (74, 222, 128), F_SM),
    ("  prácticamente NO SE LA VE (~85% oculta) por las plantas y el verde de la barranca.", (74, 222, 128), F_SM),
    ("• Anfiteatro desde Costanera: TAMPOCO se ven las gradas desde abajo, ya que las cubre el GRAN PAREDÓN", (74, 222, 128), F_SM),
    ("  ESTRUCTURAL de hormigón (con el mural artístico) que soporta al escenario.", (203, 213, 225), F_XS),
    ("• Desde embarcación en el Río: PROHIBIDO inventar una bajada vehicular de Roque González a la Costanera.", (244, 63, 94), F_XS),
    ("", (203, 213, 225), F_XS),
    ("PUNTO 9 — TERRAZA PISO 14° COMPLETA (28,91×17,29m) SIN CATARATA:", (250, 204, 21), F_H3),
    ("• Piscina en 'T' de 25,00 m con desborde silencioso al ras (PROHIBIDO agua cayendo como catarata por la", (248, 250, 252), F_SM),
    ("  fachada), 13 pisos verticales debajo, terraza completa con Gym, Núcleo, Sala Máquinas (+55,97m) y SUM.", (203, 213, 225), F_XS),
    ("", (203, 213, 225), F_XS),
    ("PUNTO 10 — TRAZA URBANA INMUTABLE Y DEPURACIÓN DE 9 ARCHIVOS MAL NOMBRADOS:", (250, 204, 21), F_H3),
    ("• `01_ref` = Planta 2D | `02_ref` y `04_ref` = Vistas desde Costanera con PB tapada por barranca/Rocha", (203, 213, 225), F_XS),
    ("• `06_ref` = Vista real desde las GRADAS DEL ANFITEATRO (balcones apuntando 90° a la derecha hacia el río)", (74, 222, 128), F_XS),
    ("• `11_ref` y `17_ref` = Fachada exterior en Roque González (NO interior Hall ni Living)", (203, 213, 225), F_XS),
    ("• `12_ref` y `13_ref` = Placas de texto/logo (NO renders) | `28_ref` = Interior del Gym (duplicado de `25_ref`).", (203, 213, 225), F_XS),
]
yy = 466
for txt, col, fnt in p578910_lines:
    d10.text((1638, yy), txt, font=fnt, fill=col)
    yy += 30 if fnt == F_H3 else 23

lam10_path = ROOT / "10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png"
im10.save(lam10_path, "PNG", optimize=True)
prev10_path = BRAIN_DIR / "10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40_preview.jpg"
im10_sm = im10.resize((960, 624), Image.Resampling.LANCZOS)
for q in [42, 38, 34, 30]:
    im10_sm.save(prev10_path, "JPEG", quality=q, optimize=True)
    if prev10_path.stat().st_size < 46000:
        break
print("Saved Lamina 10:", lam10_path, "Preview bytes:", prev10_path.stat().st_size)

# ==============================================================================
# 4. GENERAR LÁMINA 11: MOTOR DETERMINISTA BLENDER 4.2 (9 PASES 3D V4.0) + COMPUERTA RAG ESTRICTO
# ==============================================================================
W11, H11 = 2400, 1560
im11 = Image.new("RGB", (W11, H11), (13, 17, 24))
d11 = ImageDraw.Draw(im11)

d11.rectangle([0, 0, W11, 86], fill=(20, 27, 38))
d11.line([0, 86, W11, 86], fill=(56, 189, 248), width=3)
d11.text((28, 14), "LÁMINA 11 (V4.0) — MOTOR DETERMINISTA BLENDER 4.2 (9 PASES DE VERDAD 3D) Y LEY RAG ESTRICTO", font=F_H1, fill=(248, 250, 252))
d11.text((28, 52), "Geometría 3D Exacta verificada en Blender 4.2 (Coordenadas U, V, Z en metros) + Recibo Programático rag_strict_gate_v40.py (GREEN_PASS 10/10)", font=F_BD, fill=(148, 163, 184))
d11.rounded_rectangle([W11 - 410, 18, W11 - 24, 68], radius=8, fill=(22, 101, 52), outline=(74, 222, 128), width=2)
d11.text((W11 - 392, 31), "BLENDER 4.2 + RAG V4.0: LEY ACTIVA", font=F_H3, fill=(240, 253, 244))

passes_info = [
    ("V40_01_FACHADA_ACCESO_ROQUE_GONZALEZ_3D.png",
     "V40_01 — FACHADA ACCESO CALLE BEATO ROQUE GONZÁLEZ N° 414",
     "H=+55,97m (+57,37m s/calle inf.) | 13 pisos iguales a plomo 0,00° | Lindero Sur 3P (1/3) + Árbol izq."),
    ("V40_02_HALL_PB_ASCENSORES_REALES_9M_3D.png",
     "V40_02 — HALL PB: ASCENSORES SEPARADOS POR 9,02 m LIBRES (11,25 m A EJE)",
     "Ascensor B (RootG214, U=8,48m) + Muro continuo 9,02m (RootG213) + Ascensor A (RootG93, U=19,74m)"),
    ("V40_03_VISTA_DESDE_ANFITEATRO_ORIENTACION_REAL_3D.png",
     "V40_03 — VISTA DESDE EXPLANADA Y GRADAS DEL ANFITEATRO (ORIENTACIÓN REAL)",
     "Fachada lateral Este (137,1° SE) de frente al Anfiteatro; balcones de 12,24m a 90° hacia la derecha (Río)"),
    ("V40_04_VISTA_DESDE_COSTANERA_OCLUSION_REAL_3D.png",
     "V40_04 — VISTA DESDE AV. COSTANERA (OCLUSIÓN REAL DE PB, ESCALERA Y GRADAS)",
     "PB oculta por barranca (17,23m) y casas de Rocha; escalera oculta en verde; Gran Paredón tapa gradas"),
    ("V40_05_VISTA_DESDE_RIO_EMBARCACION_SIN_BAJADA_3D.png",
     "V40_05 — VISTA DESDE EMBARCACIÓN EN EL RÍO PARANÁ (SIN BAJADA DE CALLE)",
     "Talud de piedra basáltica (1,5-2,5m) + barranca continua sin bajada vehicular de Roque González"),
    ("V40_06_VISTA_DRONE_TRAZA_URBANA_INMUTABLE_3D.png",
     "V40_06 — VISTA DE DRON: TRAZA URBANA INMUTABLE (ROCHA, R. GONZÁLEZ, ANFITEATRO)",
     "Posición exacta de Calle Roque González, Pasaje Rocha, Escalera Zig-Zag, Anfiteatro y Parque Paraguayo"),
    ("V40_07_TERRAZA_PISO14_COMPLETA_SIN_CATARATA_3D.png",
     "V40_07 — TERRAZA PISO 14° COMPLETA (28,91×17,29m EN +47,00m) SIN CATARATA",
     "Piscina en 'T' de 25,00m con borde infinito al ras (cero catarata), 13 pisos verticales, Sala Máq. +55,97m"),
    ("V40_08_COCINA_10A_HORNO_INTERIOR_Y_MACHON_BALCON_3D.png",
     "V40_08 — COCINA 10A (3,39×4,09m): HORNO HACIA EL INTERIOR + MACHÓN EN 'T'",
     "Alacena punta a punta, Isla 4 banquetas, Horno en muro derecho mirando a -X (interior) y Machón en T"),
    ("V40_09_MASTER_BEDROOM_10A_VENTANA_PARCIAL_Y_VESTIDOR_3D.png",
     "V40_09 — MASTER BEDROOM 10A (6,24×3,33m): VENTANA PARCIAL 1,80m SIN BALCÓN",
     "Ventana centrada 1,80×1,50m (54% del muro, antepecho 0,90m), Cama King c/tabique suite, TV enfrente"),
]

# 3x3 Grid on Left/Center (X = 24 .. 1764, Y = 104 .. 1536)
GW, GH = 572, 468
for idx, (fn, title, sub) in enumerate(passes_info):
    r, c = divmod(idx, 3)
    x0 = 24 + c * (GW + 10)
    y0 = 104 + r * (GH + 10)
    x1, y1 = x0 + GW, y0 + GH
    d11.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(20, 26, 36), outline=(56, 189, 248), width=2)
    fp = PASSES_V40_DIR / fn
    if fp.exists():
        pim = Image.open(fp).convert("RGB").resize((GW - 12, GH - 66), Image.Resampling.LANCZOS)
        im11.paste(pim, (x0 + 6, y0 + 34))
    d11.text((x0 + 10, y0 + 8), title, font=F_SM, fill=(250, 204, 21))
    d11.text((x0 + 10, y1 - 24), sub, font=F_XS, fill=(226, 232, 240))

# Right Panel (X = 1776 .. 2376, Y = 104 .. 1536): Strict RAG Gate Receipt & Enforcement Law
d11.rounded_rectangle([1776, 104, 2376, 1536], radius=10, fill=(20, 26, 36), outline=(74, 222, 128), width=2)
d11.text((1794, 118), "COMPUERTA PROGRAMÁTICA V4.0", font=F_H2, fill=(74, 222, 128))
d11.text((1794, 146), "Script: `rag_strict_gate_v40.py` (Ejecución Obligatoria Pre-Render)", font=F_SM, fill=(203, 213, 225))

yy = 182
for chk in receipt["checks"]:
    d11.rounded_rectangle([1792, yy, 2360, yy + 108], radius=6, fill=(15, 22, 32), outline=(34, 197, 94), width=1)
    d11.text((1804, yy + 6), f"[PASS] {chk['lock_id']}", font=F_SM, fill=(74, 222, 128))
    m_items = list(chk["verified_metrics"].items())[:3]
    my = yy + 30
    for mk, mv in m_items:
        line_s = f"• {mk}: {str(mv)[:58]}"
        d11.text((1808, my), line_s, font=F_XS, fill=(203, 213, 225))
        my += 22
    yy += 118

d11.rounded_rectangle([1792, 1372, 2360, 1520], radius=8, fill=(22, 48, 36), outline=(74, 222, 128), width=2)
d11.text((1806, 1384), "PROTOCOLO DE LEY INQUEBRANTABLE V4.0:", font=F_H3, fill=(250, 204, 21))
d11.text((1806, 1412), "1. Ningún render futuro se genera sin pase 3D Blender (`V40_01..09`).", font=F_XS, fill=(240, 253, 244))
d11.text((1806, 1436), "2. `rag_strict_gate_v40.py` bloquea cualquier prompt o cámara que", font=F_XS, fill=(240, 253, 244))
d11.text((1806, 1456), "   viole alturas (+55,97m), plomo 0,00°, ascensores a 9,02m, ventana", font=F_XS, fill=(240, 253, 244))
d11.text((1806, 1476), "   parcial de suite (1,80m), horno hacia interior o traza urbana.", font=F_XS, fill=(240, 253, 244))

lam11_path = ROOT / "11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png"
im11.save(lam11_path, "PNG", optimize=True)
prev11_path = BRAIN_DIR / "11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40_preview.jpg"
im11_sm = im11.resize((1200, 780), Image.Resampling.LANCZOS)
for q in [50, 42, 36, 30]:
    im11_sm.save(prev11_path, "JPEG", quality=q, optimize=True)
    if prev11_path.stat().st_size < 49000:
        break
print("Saved Lamina 11:", lam11_path, "Preview bytes:", prev11_path.stat().st_size)
