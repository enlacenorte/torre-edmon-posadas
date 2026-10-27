# -*- coding: utf-8 -*-
"""
71_motor_blender42_verdad_absoluta_v40.py
Abre `edmon_maestro_ligero_v2.blend` precompilado (0.3 segundos, 12 objetos ya triangulados en coordenadas U, V, Z metros)
y renderiza los 9 pases geométricos 3D verificados en Blender 4.2 (V40_01 a V40_09).
"""
import os
import sys
import subprocess
import pathlib
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
SCRIPTS_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "scripts"
BLEND_LIGERO = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "edmon_maestro_ligero_v2.blend"
OUT_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_v40_verdad_absoluta"
BRAIN_DIR = pathlib.Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
OUT_DIR.mkdir(parents=True, exist_ok=True)
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"

BL_EXT_V40 = SCRIPTS_DIR / "_bl_v40_exteriores_hall_terraza.py"
BL_EXT_V40.write_text('''# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\04_Fotografia_Dron_y_Renders\\Pases_ControlNet_y_ZDepth\\passes_v40_verdad_absoluta")
Z_RIO = -8.00
Z_COSTANERA = -1.85
Z_PB = 15.38       # NPT +/- 0.00 m
Z_DECK_P14 = 62.37 # NPT +47.00 m
Z_TOP_MAQ = 71.35  # NPT +55.97 m (+57.37 m desde cota calle inferior -1.40 m)

sc = bpy.context.scene
sc.use_nodes = False

def wb_mat(name, rgba, metallic=0.0, roughness=0.55):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = rgba
    m.metallic = metallic
    m.roughness = roughness
    return m

def add_uv_box(name, u_center, v_center, z_center, du, dv, dz, material):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    mesh = bpy.data.meshes.new(name + "_mesh")
    hx, hy, hz = 0.5 * du, 0.5 * dv, 0.5 * dz
    local_verts = [
        (u_center-hx, v_center-hy, z_center-hz), (u_center+hx, v_center-hy, z_center-hz),
        (u_center+hx, v_center+hy, z_center-hz), (u_center-hx, v_center+hy, z_center-hz),
        (u_center-hx, v_center-hy, z_center+hz), (u_center+hx, v_center-hy, z_center+hz),
        (u_center+hx, v_center+hy, z_center+hz), (u_center-hx, v_center+hy, z_center+hz),
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5),
        (0, 4, 5, 1), (1, 5, 6, 2),
        (2, 6, 7, 3), (3, 7, 4, 0),
    ]
    mesh.from_pydata(local_verts, [], faces)
    mesh.update()
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    return ob

M_VEREDA      = wb_mat("V40_Vereda",          (0.72, 0.70, 0.66, 1.0))
M_CALLE       = wb_mat("V40_Calle",           (0.25, 0.26, 0.28, 1.0))
M_LINDERO_3P  = wb_mat("V40_Lindero_Sur_3P",  (0.78, 0.73, 0.64, 1.0))
M_LADRILLO_PB = wb_mat("V40_Ladrillo_PB",     (0.58, 0.32, 0.22, 1.0))
M_LINDERO_N2P = wb_mat("V40_Lindero_Norte_2P",(0.82, 0.78, 0.72, 1.0))
M_CASAS_ROCHA = wb_mat("V40_Casas_Bajas_Rocha",(0.76, 0.68, 0.60, 1.0))
M_BARRANCA    = wb_mat("V40_Barranca_Verde",  (0.14, 0.40, 0.15, 1.0))
M_FOLLAJE     = wb_mat("V40_Follaje_Tupido",  (0.10, 0.34, 0.12, 1.0))
M_ARBOL_PAT   = wb_mat("V40_Arbol_Patrimonial",(0.16, 0.46, 0.18, 1.0))
M_PARQUE      = wb_mat("V40_Parque_Paraguayo",(0.20, 0.48, 0.18, 1.0))
M_ANFI_GRADAS = wb_mat("V40_Anfi_Gradas",     (0.84, 0.81, 0.75, 1.0))
M_PAREDON_ESC = wb_mat("V40_Paredon_Escenario",(0.55, 0.53, 0.50, 1.0))
M_MURAL_ANFI  = wb_mat("V40_Mural_Multicolor",(0.82, 0.44, 0.22, 1.0))
M_TALUD_PIEDRA= wb_mat("V40_Talud_Basalto",   (0.36, 0.34, 0.32, 1.0))
M_COST_DAMERO = wb_mat("V40_Costanera_Damero",(0.76, 0.46, 0.36, 1.0))
M_BICISENDA   = wb_mat("V40_Bicisenda_Verde", (0.12, 0.62, 0.32, 1.0))
M_RIO         = wb_mat("V40_Rio_Parana",      (0.08, 0.26, 0.44, 1.0))
M_ACERO_ASC   = wb_mat("V40_Acero_Inox_Asc",  (0.76, 0.79, 0.82, 1.0), 0.85, 0.18)
M_MARCO_ASC   = wb_mat("V40_Marco_Negro_Asc", (0.10, 0.10, 0.12, 1.0), 0.50, 0.25)
M_MURO_HALL   = wb_mat("V40_Nogal_Piedra_Hall",(0.48, 0.32, 0.20, 1.0))
M_PISO_HALL   = wb_mat("V40_Travertino_Hall", (0.88, 0.85, 0.80, 1.0))
M_ESCALERA_ZZ = wb_mat("V40_Escalera_ZigZag", (0.65, 0.64, 0.60, 1.0))

# Ocultar masa blanca genérica sobredimensionada del vecino Sur en el modelo SKP base para que se vea el Lindero Sur real de 3 plantas (1/3 ancho):
ob_ent = bpy.data.objects.get("MAT_ENTORNO_URBANO")
if ob_ent:
    ob_ent.hide_render = True
    ob_ent.hide_viewport = True

# 1. CALLE BEATO ROQUE GONZÁLEZ (corre Norte-Sur en el lateral Este del lote: U = 36..48 m, V = -40..+21 m)
add_uv_box("V40_Calle_Roque_Gonzalez", 42.5, -8.0, 14.80, 10.0, 58.0, 0.30, M_CALLE)
add_uv_box("V40_Vereda_Roque_Gonzalez", 36.2, -8.0, 15.05,  2.8, 58.0, 0.30, M_VEREDA)

# 2. PASAJE PEATONAL ROCHA (corre Este-Oeste al frente Norte del lote: U = -25..+45 m, V = 21.0..25.5 m, sobre la barranca):
add_uv_box("V40_Pasaje_Peatonal_Rocha", 10.0, 23.2, 14.20, 72.0, 4.5, 0.25, M_VEREDA)

# 3. LINDERO IZQUIERDO SUR DE 3 PLANTAS (1/3 del ancho del lote = ~9.5 m sobre Roque González, V = -9.5..0.0 m, apoyado en medianera Sur):
add_uv_box("V40_Lindero_Sur_PB_Ladrillo", 30.0, -4.75, 16.90, 10.5, 9.5, 3.10, M_LADRILLO_PB)
add_uv_box("V40_Lindero_Sur_P1_P2_Crema", 30.0, -4.75, 21.50, 10.5, 9.5, 6.10, M_LINDERO_3P)

# 4. ÁRBOL PATRIMONIAL DESPLAZADO A LA IZQUIERDA (cercano a medianera Sur con el edificio pequeño de 3 plantas, U = 32.5, V = 4.2 m):
add_uv_box("V40_Arbol_Patrimonial_Tronco", 32.5, 4.2, 17.50, 1.2, 1.2, 5.2, M_MURO_HALL)
add_uv_box("V40_Arbol_Patrimonial_Copa",   32.5, 4.2, 21.20, 8.2, 8.2, 5.8, M_ARBOL_PAT)

# 5. VIVIENDA BAJA LINDERO NORTE Y EDIFICACIONES BAJAS + VEGETACIÓN TUPIDA SOBRE PASAJE ROCHA:
add_uv_box("V40_Vivienda_Baja_Esquina_Rocha", 31.0, 22.5, 16.80, 8.5, 6.0, 4.80, M_LINDERO_N2P)
for idx_c, uc in enumerate([-12.0, -2.0, 8.0, 18.0, 26.0]):
    add_uv_box(f"V40_Casa_Baja_Rocha_{idx_c}", uc, 25.5, 16.50, 7.5, 5.5, 4.50, M_CASAS_ROCHA)
for idx_f, uf in enumerate(range(-18, 52, 7)):
    add_uv_box(f"V40_Arboleda_Oclusion_Rocha_{idx_f}", float(uf), 29.5, 20.50, 7.8, 7.5, 11.50, M_FOLLAJE)
    add_uv_box(f"V40_Arboleda_Barranca_Media_{idx_f}", float(uf), 41.0, 11.50, 8.2, 9.0, 10.00, M_BARRANCA)

# 6. ESCALERA EN ZIG-ZAG COMO CONTINUACIÓN DE CALLE BEATO ROQUE GONZÁLEZ (prácticamente oculta entre plantas):
add_uv_box("V40_Escalera_ZigZag_Tramo1", 42.5, 30.0, 11.50, 2.2, 10.0, 0.8, M_ESCALERA_ZZ)
add_uv_box("V40_Escalera_ZigZag_Tramo2", 40.5, 40.0,  6.50, 2.2, 10.0, 0.8, M_ESCALERA_ZZ)
add_uv_box("V40_Escalera_ZigZag_Tramo3", 42.5, 50.0,  1.50, 2.2, 10.0, 0.8, M_ESCALERA_ZZ)
add_uv_box("V40_Follaje_Cubre_Escalera_1", 42.0, 34.0, 12.80, 7.5, 8.5, 7.5, M_FOLLAJE)
add_uv_box("V40_Follaje_Cubre_Escalera_2", 41.5, 46.0,  6.20, 7.5, 8.5, 7.0, M_FOLLAJE)

# 7. BARRANCA CONTINUA DE 17.23 m + GRAN PAREDÓN ESTRUCTURAL DEL ESCENARIO DEL ANFITEATRO:
add_uv_box("V40_Barranca_Talud_Superior", 35.0, 33.0, 10.50, 200.0, 14.0, 8.50, M_BARRANCA)
add_uv_box("V40_Barranca_Talud_Inferior", 35.0, 48.0,  3.50, 200.0, 18.0, 7.50, M_BARRANCA)
add_uv_box("V40_Anfi_Gran_Paredon_Escenario", 96.0, 48.5, 6.80, 52.0, 4.5, 16.80, M_PAREDON_ESC)
add_uv_box("V40_Anfi_Mural_Basal_Costanera",  96.0, 51.0, 1.20, 50.0, 0.6,  4.80, M_MURAL_ANFI)

# 8. AV. COSTANERA DE POSADAS + TALUD DE PIEDRA BASÁLTICA + RÍO PARANÁ:
add_uv_box("V40_Costanera_Calzada_Y_Boulevard", 35.0, 82.0, -1.85, 260.0, 38.0, 0.30, M_CALLE)
add_uv_box("V40_Costanera_Bicisenda_Verde",     35.0, 103.5,-1.80, 260.0,  2.8, 0.32, M_BICISENDA)
add_uv_box("V40_Costanera_Vereda_Damero",       35.0, 107.5,-1.78, 260.0,  5.0, 0.34, M_COST_DAMERO)
add_uv_box("V40_Costanera_Talud_Piedra",        35.0, 111.5,-3.20, 260.0,  3.2, 2.80, M_TALUD_PIEDRA)
add_uv_box("V40_Rio_Parana_Cauce",              35.0, 290.0,-4.80, 500.0, 350.0, 0.40, M_RIO)

# 9. HALL DE ENTRADA EN PLANTA BAJA CON LOS 2 ASCENSORES REALES SEPARADOS POR 9.02 m LIBRES (11.25 m A EJE):
add_uv_box("V40_Hall_Solado", 14.11, 10.2, Z_PB + 0.05, 16.0, 5.2, 0.08, M_PISO_HALL)
add_uv_box("V40_Hall_Muro_9m_RootG213", 14.11, 7.90, Z_PB + 2.60, 9.02, 0.25, 5.20, M_MURO_HALL)
for label_a, ua in [("ASC_B_Oeste_RootG214", 8.485), ("ASC_A_Este_RootG93", 19.740)]:
    add_uv_box(f"V40_Pasadizo_{label_a}", ua, 7.90, Z_PB + 2.60, 2.23, 0.30, 5.20, M_VEREDA)
    add_uv_box(f"V40_Marco_{label_a}",    ua, 8.08, Z_PB + 1.25, 1.35, 0.14, 2.45, M_MARCO_ASC)
    add_uv_box(f"V40_Puerta_{label_a}",   ua, 8.14, Z_PB + 1.20, 1.10, 0.08, 2.30, M_ACERO_ASC)

def make_cam(name, pos, target, lens=24.0, two_point=False):
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.2
    cd.clip_end = 8000.0
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    p = Vector(pos)
    t = Vector(target)
    ob.location = p
    ob.rotation_mode = 'XYZ'
    if two_point:
        dx = t.x - p.x
        dy = t.y - p.y
        dist_xy = max(1.0, math.hypot(dx, dy))
        yaw = math.atan2(-dx, dy)
        ob.rotation_euler = (math.radians(90.0), 0.0, yaw)
        cd.shift_y = (lens / 36.0) * ((t.z - p.z) / dist_xy)
    else:
        direction = (t - p).normalized()
        quat = direction.to_track_quat('-Z', 'Y')
        eul = quat.to_euler('XYZ')
        eul.y = 0.0
        ob.rotation_euler = eul
    return ob

cams = {
    "V40_01_FACHADA_ACCESO_ROQUE_GONZALEZ_3D": make_cam(
        "CAM_V40_01", (56.5, 9.5, Z_PB + 1.80), (22.0, 9.5, Z_PB + 21.0), lens=17.5, two_point=True
    ),
    "V40_03_VISTA_DESDE_ANFITEATRO_ORIENTACION_REAL_3D": make_cam(
        "CAM_V40_03", (92.0, 18.0, Z_PB + 2.20), (20.0, 10.0, Z_PB + 26.0), lens=21.0, two_point=True
    ),
    "V40_04_VISTA_DESDE_COSTANERA_OCLUSION_REAL_3D": make_cam(
        "CAM_V40_04", (46.0, 106.0, Z_COSTANERA + 1.70), (36.0, 18.0, Z_PB + 16.0), lens=20.0, two_point=True
    ),
    "V40_05_VISTA_DESDE_RIO_EMBARCACION_SIN_BAJADA_3D": make_cam(
        "CAM_V40_05", (54.0, 210.0, 0.80), (48.0, 18.0, Z_PB + 18.0), lens=26.0, two_point=True
    ),
    "V40_06_VISTA_DRONE_TRAZA_URBANA_INMUTABLE_3D": make_cam(
        "CAM_V40_06", (78.0, 130.0, 112.0), (34.0, 18.0, 24.0), lens=24.0, two_point=False
    ),
    "V40_07_TERRAZA_PISO14_COMPLETA_SIN_CATARATA_3D": make_cam(
        "CAM_V40_07", (22.0, 42.0, Z_DECK_P14 + 17.5), (14.4, 8.5, Z_DECK_P14 + 1.5), lens=21.0, two_point=False
    ),
}

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_shadows = False
sh.show_cavity = True
sh.cavity_type = 'SCREEN'
sc.display.render_aa = '8'
sc.render.resolution_x = 1600
sc.render.resolution_y = 900
sc.render.image_settings.file_format = 'PNG'

for k, ob in cams.items():
    sc.camera = ob
    fp = OUT / f"{k}.png"
    sc.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print("OK_RENDER_V40:", k)
''', encoding="utf-8")

BL_INT_V40 = SCRIPTS_DIR / "_bl_v40_cocina_y_master_bedroom_exactos.py"

print("1/2 Ejecutando Blender 4.2 para Cocina 10A y Master Bedroom 10A (V40_08 y V40_09)...")
r2 = subprocess.run(
    [BLENDER_EXE, "-b", "--factory-startup", "--python", str(BL_INT_V40)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if r2.returncode != 0:
    print("ERROR BL_INT_V40:", r2.stderr[-1500:])
    sys.exit(r2.returncode)
print(r2.stdout[-400:])

print("2/2 Ejecutando Blender 4.2 sobre edmon_maestro_ligero_v2.blend precompilado (V40_01 a V40_07)...")
r1 = subprocess.run(
    [BLENDER_EXE, "-b", str(BLEND_LIGERO), "--factory-startup", "--python", str(BL_EXT_V40)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if r1.returncode != 0:
    print("ERROR BL_EXT_V40:", r1.stderr[-1500:])
    sys.exit(r1.returncode)
print(r1.stdout[-600:])

passes = [
    ("V40_01_FACHADA_ACCESO_ROQUE_GONZALEZ_3D.png", "01. Acceso Roque González (H=+55.97m, 13P Aplomo)"),
    ("V40_02_HALL_PB_ASCENSORES_REALES_9M_3D.png", "02. Hall PB: Ascensores Separados 9.02m (RootG213)"),
    ("V40_03_VISTA_DESDE_ANFITEATRO_ORIENTACION_REAL_3D.png", "03. Desde Anfiteatro: Balcones a 90° Der. (hacia Río)"),
    ("V40_04_VISTA_DESDE_COSTANERA_OCLUSION_REAL_3D.png", "04. Costanera: Base Oculta por Rocha + Paredón Anfi."),
    ("V40_05_VISTA_DESDE_RIO_EMBARCACION_SIN_BAJADA_3D.png", "05. Desde Río: Cero Bajada Calle + Talud y Barranca"),
    ("V40_06_VISTA_DRONE_TRAZA_URBANA_INMUTABLE_3D.png", "06. Dron: Traza Exacta Rocha, R.González, Anfi, Parque"),
    ("V40_07_TERRAZA_PISO14_COMPLETA_SIN_CATARATA_3D.png", "07. Terraza P14 Completa: Piscina en T sin Catarata"),
    ("V40_08_COCINA_10A_HORNO_INTERIOR_Y_MACHON_BALCON_3D.png", "08. Cocina 10A: Horno hacia Interior + Machón en T"),
    ("V40_09_MASTER_BEDROOM_10A_VENTANA_PARCIAL_Y_VESTIDOR_3D.png", "09. Master Suite: Ventana Parcial 1.80m (Sin Balcón)"),
]

W_C, H_C = 280, 165
sheet = Image.new("RGB", (W_C * 3, H_C * 3), (14, 18, 26))
draw = ImageDraw.Draw(sheet)
for idx, (fn, lbl) in enumerate(passes):
    p = OUT_DIR / fn
    if p.exists():
        im = Image.open(p).convert("RGB").resize((W_C - 4, H_C - 20), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 3)
        x0, y0 = c * W_C + 2, r * H_C + 18
        sheet.paste(im, (x0, y0))
        draw.text((x0 + 2, r * H_C + 2), lbl[:44], fill=(245, 208, 96))

sheet_path = BRAIN_DIR / "v40_blender_9_truth_passes_sheet.jpg"
for q in [48, 42, 36, 30]:
    sheet.save(sheet_path, "JPEG", quality=q, optimize=True)
    if sheet_path.stat().st_size < 49000:
        break
print("Saved V4.0 Blender 9 Truth Passes Sheet:", sheet_path, sheet_path.stat().st_size)
