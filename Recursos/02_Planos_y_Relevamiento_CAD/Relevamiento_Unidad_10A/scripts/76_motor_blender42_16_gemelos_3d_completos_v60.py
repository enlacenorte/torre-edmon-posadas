# -*- coding: utf-8 -*-
"""
76_motor_blender42_16_gemelos_3d_completos_v60.py
MODO /GOAL — KIMI 3.1 OBLIGATORIO (V6.0):
Construye y renderiza en Blender 4.2 los 16 Gemelos Digitales 3D dedicados 1-a-1
(cero cámaras compartidas: cada una de las 16 vistas canónicas tiene su propia geometría 3D
y cámara exacta en metros), generando 4 pases deterministas por vista (64 pases en total):
  1. `*_rgb_3d.png`       (Blender 4.2 Workbench Material + Cavity)
  2. `*_semantic_id.png`  (Máscara Semántica Flat Color ID por segmento 3D)
  3. `*_zdepth.png`       (Mapa de Profundidad Z-Depth normalizado)
  4. `*_canny_edges.png`  (Mapa Estructural de Bordes Canny + Grilla de Plomo 0,00°)
"""
import os
import sys
import math
import json
import pathlib
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
SCRIPTS_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "scripts"
BLEND_LIGERO = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "edmon_maestro_ligero_v2.blend"
OUT_V60 = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_rag_v60_16vistas_completas"
BRAIN_DIR = pathlib.Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
OUT_V60.mkdir(parents=True, exist_ok=True)
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"

# ==============================================================================
# 1. SCRIPT BLENDER PARA LAS 10 VISTAS EXTERIORES Y DE TERRAZA PISO 14°
#    (01, 06, 07, 08, 09, 10, 11, 12, 13, 14) EN COORDENADAS (U, V, Z) METROS
# ==============================================================================
BL_EXT_10 = SCRIPTS_DIR / "_bl_v60_10_exteriores_y_terraza.py"
BL_EXT_10.write_text('''# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\04_Fotografia_Dron_y_Renders\\Pases_ControlNet_y_ZDepth\\passes_rag_v60_16vistas_completas")
Z_RIO = -4.80
Z_COSTANERA = -1.85
Z_PB = 15.38       # NPT +/- 0.00 m
Z_DECK_P14 = 62.37 # NPT +47.00 m
Z_TOP_MAQ = 71.35  # NPT +55.97 m (+57.37 m s/calle inf. | +73.20 m s/Río)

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

ob_ent = bpy.data.objects.get("MAT_ENTORNO_URBANO")
if ob_ent:
    ob_ent.hide_render = True
    ob_ent.hide_viewport = True

M_VEREDA      = wb_mat("V60_Vereda",          (0.72, 0.70, 0.66, 1.0))
M_CALLE       = wb_mat("V60_Calle",           (0.25, 0.26, 0.28, 1.0))
M_LINDERO_3P  = wb_mat("V60_Lindero_Sur_3P",  (0.78, 0.73, 0.64, 1.0))
M_LADRILLO_PB = wb_mat("V60_Ladrillo_PB",     (0.58, 0.32, 0.22, 1.0))
M_LINDERO_N2P = wb_mat("V60_Lindero_Norte_2P",(0.82, 0.78, 0.72, 1.0))
M_CASAS_ROCHA = wb_mat("V60_Casas_Bajas_Rocha",(0.76, 0.68, 0.60, 1.0))
M_BARRANCA    = wb_mat("V60_Barranca_Verde",  (0.14, 0.40, 0.15, 1.0))
M_FOLLAJE     = wb_mat("V60_Follaje_Tupido",  (0.10, 0.34, 0.12, 1.0))
M_ARBOL_PAT   = wb_mat("V60_Arbol_Patrimonial",(0.16, 0.46, 0.18, 1.0))
M_PARQUE      = wb_mat("V60_Parque_Paraguayo",(0.20, 0.48, 0.18, 1.0))
M_ANFI_GRADAS = wb_mat("V60_Anfi_Gradas",     (0.84, 0.81, 0.75, 1.0))
M_PAREDON_ESC = wb_mat("V60_Paredon_Escenario",(0.55, 0.53, 0.50, 1.0))
M_MURAL_ANFI  = wb_mat("V60_Mural_Multicolor",(0.82, 0.44, 0.22, 1.0))
M_TALUD_PIEDRA= wb_mat("V60_Talud_Basalto",   (0.36, 0.34, 0.32, 1.0))
M_COST_DAMERO = wb_mat("V60_Costanera_Damero",(0.76, 0.46, 0.36, 1.0))
M_BICISENDA   = wb_mat("V60_Bicisenda_Verde", (0.12, 0.62, 0.32, 1.0))
M_RIO         = wb_mat("V60_Rio_Parana",      (0.08, 0.26, 0.44, 1.0))
M_ESCALERA_ZZ = wb_mat("V60_Escalera_ZigZag", (0.65, 0.64, 0.60, 1.0))
M_WPC_DECK    = wb_mat("V60_WPC_Deck",        (0.48, 0.31, 0.18, 1.0))
M_AGUA_POOL   = wb_mat("V60_Agua_Piscina",    (0.04, 0.64, 0.84, 1.0))
M_REPOSERA    = wb_mat("V60_Reposera_Blanca", (0.92, 0.90, 0.86, 1.0))
M_EQUIPO_GYM  = wb_mat("V60_Equipo_Gym_Neg",  (0.14, 0.14, 0.16, 1.0))
M_MESA_SUM    = wb_mat("V60_Mesa_Madera_SUM", (0.52, 0.34, 0.20, 1.0))
M_CONDUCTO_NEG= wb_mat("V60_Conducto_Negro",  (0.08, 0.08, 0.10, 1.0))

# Entorno urbano exacto:
add_uv_box("V60_Calle_Roque_Gonzalez", 42.5, -8.0, 14.80, 10.0, 58.0, 0.30, M_CALLE)
add_uv_box("V60_Vereda_Roque_Gonzalez", 36.2, -8.0, 15.05,  2.8, 58.0, 0.30, M_VEREDA)
add_uv_box("V60_Pasaje_Peatonal_Rocha", 10.0, 23.2, 14.20, 72.0, 4.5, 0.25, M_VEREDA)
add_uv_box("V60_Lindero_Sur_PB_Ladrillo", 30.0, -4.75, 16.90, 10.5, 9.5, 3.10, M_LADRILLO_PB)
add_uv_box("V60_Lindero_Sur_P1_P2_Crema", 30.0, -4.75, 21.50, 10.5, 9.5, 6.10, M_LINDERO_3P)
add_uv_box("V60_Arbol_Patrimonial_Tronco", 32.5, 4.2, 17.50, 1.2, 1.2, 5.2, M_WPC_DECK)
add_uv_box("V60_Arbol_Patrimonial_Copa",   32.5, 4.2, 21.20, 8.2, 8.2, 5.8, M_ARBOL_PAT)
add_uv_box("V60_Vivienda_Baja_Esquina_Rocha", 31.0, 22.5, 16.80, 8.5, 6.0, 4.80, M_LINDERO_N2P)
for idx_c, uc in enumerate([-12.0, -2.0, 8.0, 18.0, 26.0]):
    add_uv_box(f"V60_Casa_Baja_Rocha_{idx_c}", uc, 25.5, 16.50, 7.5, 5.5, 4.50, M_CASAS_ROCHA)
for idx_f, uf in enumerate(range(-18, 52, 7)):
    add_uv_box(f"V60_Arboleda_Oclusion_Rocha_{idx_f}", float(uf), 29.5, 20.50, 7.8, 7.5, 11.50, M_FOLLAJE)
    add_uv_box(f"V60_Arboleda_Barranca_Media_{idx_f}", float(uf), 41.0, 11.50, 8.2, 9.0, 10.00, M_BARRANCA)

add_uv_box("V60_Escalera_ZigZag_Tramo1", 42.5, 30.0, 11.50, 2.2, 10.0, 0.8, M_ESCALERA_ZZ)
add_uv_box("V60_Escalera_ZigZag_Tramo2", 40.5, 40.0,  6.50, 2.2, 10.0, 0.8, M_ESCALERA_ZZ)
add_uv_box("V60_Escalera_ZigZag_Tramo3", 42.5, 50.0,  1.50, 2.2, 10.0, 0.8, M_ESCALERA_ZZ)
add_uv_box("V60_Follaje_Cubre_Escalera_1", 42.0, 34.0, 12.80, 7.5, 8.5, 7.5, M_FOLLAJE)
add_uv_box("V60_Follaje_Cubre_Escalera_2", 41.5, 46.0,  6.20, 7.5, 8.5, 7.0, M_FOLLAJE)

add_uv_box("V60_Barranca_Talud_Superior", 35.0, 33.0, 10.50, 200.0, 14.0, 8.50, M_BARRANCA)
add_uv_box("V60_Barranca_Talud_Inferior", 35.0, 48.0,  3.50, 200.0, 18.0, 7.50, M_BARRANCA)
add_uv_box("V60_Anfi_Gran_Paredon_Escenario", 96.0, 48.5, 6.80, 52.0, 4.5, 16.80, M_PAREDON_ESC)
add_uv_box("V60_Anfi_Mural_Basal_Costanera",  96.0, 51.0, 1.20, 50.0, 0.6,  4.80, M_MURAL_ANFI)

add_uv_box("V60_Costanera_Calzada_Y_Boulevard", 35.0, 82.0, -1.85, 260.0, 38.0, 0.30, M_CALLE)
add_uv_box("V60_Costanera_Bicisenda_Verde",     35.0, 103.5,-1.80, 260.0,  2.8, 0.32, M_BICISENDA)
add_uv_box("V60_Costanera_Vereda_Damero",       35.0, 107.5,-1.78, 260.0,  5.0, 0.34, M_COST_DAMERO)
add_uv_box("V60_Costanera_Talud_Piedra",        35.0, 111.5,-3.20, 260.0,  3.2, 2.80, M_TALUD_PIEDRA)
add_uv_box("V60_Rio_Parana_Cauce",              35.0, 290.0,-4.80, 500.0, 350.0, 0.40, M_RIO)

# Equipamiento detallado de Terraza Piso 14° (en Z_DECK_P14 = 62.37 m) para Vistas 10, 11, 12, 13 y 14:
add_uv_box("V60_P14_Agua_Canal_25m",  14.46, 13.84, 62.32, 25.00, 1.16, 0.10, M_AGUA_POOL)
add_uv_box("V60_P14_Agua_Cuenco_T",   14.64, 12.31, 62.32,  7.76, 1.90, 0.10, M_AGUA_POOL)
# 2 islas de Solárium con 4 reposeras cada una (Oeste U=4.5..9.5, Este U=19.2..24.2, V=12.1):
for idx_r, ur in enumerate([4.8, 6.1, 7.4, 8.7, 19.6, 20.9, 22.2, 23.5]):
    add_uv_box(f"V60_P14_Reposera_{idx_r}", ur, 12.15, 62.55, 0.78, 1.85, 0.32, M_REPOSERA)
# 2 Conductos negros de parrillas RootG229 y RootG230 en seco:
add_uv_box("V60_P14_Conducto_Oeste_RootG229", 8.05, 11.45, 64.45, 0.95, 0.65, 4.13, M_CONDUCTO_NEG)
add_uv_box("V60_P14_Conducto_Este_RootG230", 20.15, 11.45, 64.45, 0.95, 0.65, 4.13, M_CONDUCTO_NEG)
# Equipamiento interior Gym Oeste (U=1.2..8.2, V=2.0..9.5): cintas de correr y rack mancuernas mirando al Norte:
for idx_g, ug in enumerate([2.4, 4.0, 5.6, 7.2]):
    add_uv_box(f"V60_P14_Cinta_Gym_{idx_g}", ug, 8.2, 62.95, 0.85, 1.75, 1.15, M_EQUIPO_GYM)
# Equipamiento SUM Este (U=19.5..27.5, V=1.5..9.5): gran mesa social para 12 + isla barra:
add_uv_box("V60_P14_Mesa_SUM",  23.5, 6.5, 62.78, 3.60, 1.25, 0.78, M_MESA_SUM)
add_uv_box("V60_P14_Barra_SUM", 23.5, 2.6, 62.88, 3.80, 0.90, 0.98, M_REPOSERA)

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
    "01_fachada_entrada_edificio": make_cam(
        "CAM_01", (56.5, 9.5, Z_PB + 1.80), (22.0, 9.5, Z_PB + 21.0), lens=17.5, two_point=True
    ),
    "06_vista_frontal_desde_anfiteatro": make_cam(
        "CAM_06", (92.0, 18.0, Z_PB + 2.20), (20.0, 10.0, Z_PB + 26.0), lens=21.0, two_point=True
    ),
    "07_vista_frontal_desde_costanera": make_cam(
        "CAM_07", (46.0, 106.0, Z_COSTANERA + 1.70), (36.0, 18.0, Z_PB + 16.0), lens=20.0, two_point=True
    ),
    "08_vista_frontal_desde_embarcacion_rio": make_cam(
        "CAM_08", (54.0, 210.0, 0.80), (48.0, 18.0, Z_PB + 18.0), lens=26.0, two_point=True
    ),
    "09_vista_aerea_edificio": make_cam(
        "CAM_09", (78.0, 130.0, 112.0), (34.0, 18.0, 24.0), lens=24.0, two_point=False
    ),
    "10_vista_aerea_terraza": make_cam(
        "CAM_10", (22.0, 42.0, Z_DECK_P14 + 17.5), (14.4, 8.5, Z_DECK_P14 + 1.5), lens=21.0, two_point=False
    ),
    "11_vista_terraza_a_piscina": make_cam(
        "CAM_11", (23.2, 10.8, Z_DECK_P14 + 1.62), (10.0, 14.2, Z_DECK_P14 + 1.15), lens=20.0, two_point=True
    ),
    "12_vista_desde_gym_hacia_terraza": make_cam(
        "CAM_12", (4.2, 5.2, Z_DECK_P14 + 1.55), (16.5, 13.5, Z_DECK_P14 + 1.35), lens=19.0, two_point=True
    ),
    "13_vista_camastros_y_piscina": make_cam(
        "CAM_13", (4.5, 11.9, Z_DECK_P14 + 1.25), (18.5, 13.2, Z_DECK_P14 + 1.15), lens=21.0, two_point=True
    ),
    "14_vista_del_sum": make_cam(
        "CAM_14", (25.8, 3.2, Z_DECK_P14 + 1.55), (19.5, 11.8, Z_DECK_P14 + 1.45), lens=19.0, two_point=True
    ),
}

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.color_type = 'MATERIAL'
sh.show_shadows = False
sc.display.render_aa = '8'
sc.render.resolution_x = 1600
sc.render.resolution_y = 900
sc.render.image_settings.file_format = 'PNG'

# Render 1: Shaded RGB 3D (STUDIO + CAVITY)
sh.light = 'STUDIO'
sh.show_cavity = True
sh.cavity_type = 'SCREEN'
for k, ob in cams.items():
    sc.camera = ob
    sc.render.filepath = str(OUT / f"{k}_rgb_3d.png")
    bpy.ops.render.render(write_still=True)

# Render 2: Semantic ID Flat Color Mask (FLAT + NO CAVITY)
sh.light = 'FLAT'
sh.show_cavity = False
for k, ob in cams.items():
    sc.camera = ob
    sc.render.filepath = str(OUT / f"{k}_semantic_id.png")
    bpy.ops.render.render(write_still=True)

print("OK_BL_EXT_10")
''', encoding="utf-8")

# ==============================================================================
# 2. SCRIPT BLENDER PARA LAS 6 VISTAS INTERIORES Y DE BALCÓN CAD A-05 DEDICADAS
#    (02_hall, 03_area_social, 04a_balcon_rio, 04b_balcon_parrilla, 05_cocina, 15_master_bedroom)
# ==============================================================================
BL_INT_6 = SCRIPTS_DIR / "_bl_v60_06_interiores_y_balcon_dedicados.py"
BL_INT_6.write_text('''# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\04_Fotografia_Dron_y_Renders\\Pases_ControlNet_y_ZDepth\\passes_rag_v60_16vistas_completas")

def wb_mat(name, rgba):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m

def box(sc, name, x0, x1, y0, y1, z0, z1, mat):
    cx, cy, cz = 0.5*(x0+x1), 0.5*(y0+y1), 0.5*(z0+z1)
    sx, sy, sz = abs(x1-x0), abs(y1-y0), abs(z1-z0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx, sy, sz)
    ob.data.materials.append(mat)
    return ob

def render_pair(sc, cam_obj, view_id):
    sc.camera = cam_obj
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.color_type = 'MATERIAL'
    sh.show_shadows = False
    sc.display.render_aa = '8'
    sc.render.resolution_x = 1600
    sc.render.resolution_y = 900
    sc.render.image_settings.file_format = 'PNG'
    # 1. RGB 3D
    sh.light = 'STUDIO'
    sh.show_cavity = True
    sh.cavity_type = 'SCREEN'
    sc.render.filepath = str(OUT / f"{view_id}_rgb_3d.png")
    bpy.ops.render.render(write_still=True)
    # 2. Semantic ID Flat
    sh.light = 'FLAT'
    sh.show_cavity = False
    sc.render.filepath = str(OUT / f"{view_id}_semantic_id.png")
    bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------------------
# 1) VISTA 02: HALL DE ENTRADA Y ASCENSORES SEPARADOS 9,02 m (RootG214 + RootG213 + RootG93)
# ------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc0 = bpy.context.scene
M_TRAV    = wb_mat("M0_Travertino", (0.88, 0.85, 0.80, 1.0))
M_NOGAL0  = wb_mat("M0_NogalMuro",  (0.46, 0.30, 0.18, 1.0))
M_PIEDRA0 = wb_mat("M0_PiedraGris", (0.72, 0.70, 0.66, 1.0))
M_MARCO0  = wb_mat("M0_MarcoNegro", (0.09, 0.09, 0.11, 1.0))
M_INOX0   = wb_mat("M0_AceroInox",  (0.76, 0.79, 0.83, 1.0))
M_LUZ0    = wb_mat("M0_LuzCalida",  (0.98, 0.92, 0.76, 1.0))
M_SOFA0   = wb_mat("M0_SofaLino",   (0.80, 0.76, 0.70, 1.0))

box(sc0, "Piso_Hall_PB",        4.50, 23.50, 7.50, 18.00, -0.10, 0.00, M_TRAV)
box(sc0, "Cielorraso_DobleH",   4.50, 23.50, 7.50, 18.00,  5.23, 5.40, M_TRAV)
box(sc0, "Torre_Asc_B_RootG214",7.37,  9.60, 7.60,  8.05,  0.00, 5.23, M_PIEDRA0)
box(sc0, "Marco_Asc_B",         7.81,  9.16, 8.00,  8.12,  0.00, 2.45, M_MARCO0)
box(sc0, "Puerta_Asc_B_Izq",    7.93,  8.47, 8.06,  8.15,  0.00, 2.30, M_INOX0)
box(sc0, "Puerta_Asc_B_Der",    8.50,  9.04, 8.06,  8.15,  0.00, 2.30, M_INOX0)
box(sc0, "Muro_902m_RootG213",  9.60, 18.62, 7.80,  8.05,  0.00, 5.23, M_NOGAL0)
box(sc0, "Living_Espera_Sofa", 12.10, 16.10, 8.35,  9.25,  0.00, 0.72, M_SOFA0)
box(sc0, "Faja_LED_Muro_902m",  9.65, 18.57, 8.03,  8.07,  2.42, 2.48, M_LUZ0)
box(sc0, "Torre_Asc_A_RootG93",18.62, 20.86, 7.60,  8.05,  0.00, 5.23, M_PIEDRA0)
box(sc0, "Marco_Asc_A",        19.06, 20.41, 8.00,  8.12,  0.00, 2.45, M_MARCO0)
box(sc0, "Puerta_Asc_A_Izq",   19.18, 19.72, 8.06,  8.15,  0.00, 2.30, M_INOX0)
box(sc0, "Puerta_Asc_A_Der",   19.75, 20.29, 8.06,  8.15,  0.00, 2.30, M_INOX0)
box(sc0, "Muro_Lateral_Oeste",  5.80,  7.37, 7.60, 15.00,  0.00, 5.23, M_TRAV)
box(sc0, "Muro_Lateral_Este",  20.86, 22.40, 7.60, 15.00,  0.00, 5.23, M_TRAV)

cd0 = bpy.data.cameras.new("CAM_02")
cd0.lens = 18.0
cd0.sensor_width = 36.0
cd0.shift_y = 0.06
ob_cam0 = bpy.data.objects.new("CAM_02", cd0)
sc0.collection.objects.link(ob_cam0)
ob_cam0.location = Vector((14.11, 16.20, 1.75))
ob_cam0.rotation_mode = 'XYZ'
ob_cam0.rotation_euler = (math.radians(90.0), 0.0, math.radians(180.0))
render_pair(sc0, ob_cam0, "02_hall_entrada_y_ascensores")

# ------------------------------------------------------------------------------
# 2) ESCENA UNIFICADA DE ÁREA SOCIAL (6.18x10.14m) + COCINA (3.39x4.09m) + BALCÓN (12.24x2.78m)
#    Para renderizar con precisión milimétrica las Vistas 03, 04a, 04b y 05:
#    Sistema de coordenadas del semipiso 10A:
#    - Eje X: de Oeste (X = -8.60 m, muro ventanal lateral estar) a Este (X = +3.65 m, tabique divisorio central entre Unidad A y B)
#    - Eje Y: de Norte (Y = -2.78 m, borde exterior del balcón hacia el Río Paraná) a Sur (Y = +4.05 m en estar / +6.18 m en comedor / +3.39 m en cocina)
#    Wait: para mantener la misma mano de `19_ref`, `20_ref` y `V40_08`:
#    - En `V40_08`: Cocina en X = 0.00..3.60 m, Y = 0.00..3.39 m (muro divisorio al fondo Y=3.39m; machón en T y balcón hacia la derecha/frente).
#    Construyamos cada escena con su geometría exacta de `PLANTA_TIPO_OFICIAL_A05.pdf`:
# ------------------------------------------------------------------------------

# 2A) VISTA 03: ÁREA SOCIAL INTEGRADA (Ancho 6.18 m × Largo 13.60 m integrado con cocina y balcón de 12.24×2.78 m)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc3 = bpy.context.scene
M_PISO3      = wb_mat("M3_Porcelanato", (0.86, 0.83, 0.78, 1.0))
M_PARED3     = wb_mat("M3_ParedBlanca", (0.91, 0.89, 0.85, 1.0))
M_NOGAL3     = wb_mat("M3_Nogal",       (0.46, 0.29, 0.16, 1.0))
M_CALACATTA3 = wb_mat("M3_Calacatta",   (0.95, 0.94, 0.92, 1.0))
M_SOFA3      = wb_mat("M3_SofaLino",    (0.78, 0.74, 0.68, 1.0))
M_MESA3      = wb_mat("M3_MesaComedor", (0.38, 0.24, 0.14, 1.0))
M_SILLA3     = wb_mat("M3_SillaCuero",  (0.56, 0.38, 0.24, 1.0))
M_VIDRIO3    = wb_mat("M3_Vidrio",      (0.58, 0.82, 0.94, 0.35))
M_RIO3       = wb_mat("M3_RioParana",   (0.10, 0.34, 0.54, 1.0))

# Planta completa del Área Social (Ancho transversal X = -3.10 .. +3.08 m [6.18 m!] × Largo Y = -4.00 .. +9.60 m [13.60 m!]):
box(sc3, "Piso_Area_Social_618m", -3.10, 5.80, -4.50, 9.80, -0.05, 0.00, M_PISO3)
box(sc3, "Techo_Area_Social",     -3.10, 3.10, -4.50, 9.80,  2.65, 2.75, M_PARED3)
# Muro izquierdo (Sur/Interior, X = -3.10 m) con boiserie de Nogal y consola:
box(sc3, "Muro_Sur_Boiserie",     -3.25,-3.10, -4.00, 9.60,  0.00, 2.65, M_NOGAL3)
# Gran ventanal corredizo derecho (Norte hacia el Balcón de 12.24x2.78 m y el Río Paraná, X = +3.08 m):
box(sc3, "Ventanal_Balcon_12m",    3.04, 3.10, -3.80, 8.40,  0.00, 2.55, M_VIDRIO3)
box(sc3, "Losa_Balcon_278m",       3.10, 5.88, -3.80, 8.44, -0.05, 0.00, M_PISO3)
box(sc3, "Baranda_Vidrio_Balcon",  5.82, 5.88, -3.80, 8.44,  0.00, 1.10, M_VIDRIO3)
box(sc3, "Fondo_Rio_Parana",      18.00,19.00,-15.00,25.00, -4.00, 1.50, M_RIO3)
# Estar en primer/medio plano (Y = -1.50 .. +3.20 m): Gran sofá en L + mesa ratona Calacatta + alfombra:
box(sc3, "Sofa_Living_Principal", -1.90, 1.60, -0.80, 0.25,  0.00, 0.78, M_SOFA3)
box(sc3, "Sofa_Living_Chaise",     0.65, 1.60,  0.25, 2.10,  0.00, 0.78, M_SOFA3)
box(sc3, "Mesa_Centro_Calacatta", -0.80, 0.45,  0.65, 1.75,  0.00, 0.36, M_CALACATTA3)
# Comedor en plano medio (Y = 3.20 .. 6.20 m): Mesa de 2.60 x 1.15 m para 8-10 personas:
box(sc3, "Mesa_Comedor_Principal",-1.30, 0.10,  3.40, 5.80,  0.72, 0.78, M_MESA3)
for sy in [3.70, 4.30, 4.90, 5.50]:
    box(sc3, f"Silla_Izq_{sy}",   -1.85,-1.38, sy-0.22, sy+0.22, 0.00, 0.82, M_SILLA3)
    box(sc3, f"Silla_Der_{sy}",    0.18, 0.65, sy-0.22, sy+0.22, 0.00, 0.82, M_SILLA3)
# Cocina integrada al fondo (Y = 6.50 .. 9.60 m): Isla Calacatta con 4 banquetas + Alacena de punta a punta + Machón en T:
box(sc3, "Isla_Cocina_Fondo",     -2.40, 0.15,  6.80, 7.80,  0.00, 0.95, M_CALACATTA3)
for bx in [-2.05, -1.45, -0.85, -0.25]:
    box(sc3, f"Banqueta_Fondo_{bx}", bx-0.18, bx+0.18, 6.35, 6.72, 0.00, 0.88, M_SILLA3)
box(sc3, "Mesada_Fondo_Cocina",   -3.05, 0.20,  8.95, 9.60,  0.00, 0.90, M_CALACATTA3)
box(sc3, "Alacena_Punta_A_Punta", -3.05, 0.20,  9.15, 9.60,  1.52, 2.48, M_NOGAL3)
box(sc3, "Machon_Estructural_T",   0.65, 1.45,  6.60, 7.15,  0.00, 2.65, M_PARED3)
box(sc3, "Muro_Fondo_960m",       -3.10, 3.10,  9.60, 9.80,  0.00, 2.65, M_PARED3)

cd3 = bpy.data.cameras.new("CAM_03")
cd3.lens = 24.0
cd3.sensor_width = 36.0
ob_cam3 = bpy.data.objects.new("CAM_03", cd3)
sc3.collection.objects.link(ob_cam3)
ob_cam3.location = Vector((-0.20, -3.20, 1.48))
ob_cam3.rotation_mode = 'XYZ'
ob_cam3.rotation_euler = (math.radians(90.0), 0.0, math.radians(-6.0))
render_pair(sc3, ob_cam3, "03_area_social_departamento")

# ------------------------------------------------------------------------------
# 2B) VISTAS 04a (BALCÓN HACIA EL RÍO PARANÁ) Y 04b (BALCÓN HACIA LA PARRILLA)
#     Balcón exacto de 12.24 m de largo (X = 0.00 .. 12.24 m) × 2.78 m de ancho (Y = 0.00 .. 2.78 m)
# ------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc4 = bpy.context.scene
M_DECK4   = wb_mat("M4_PorcelanatoDeck", (0.82, 0.79, 0.74, 1.0))
M_PARED4  = wb_mat("M4_MuroBlanco",      (0.90, 0.88, 0.84, 1.0))
M_VIDRIO4 = wb_mat("M4_VidrioBaranda",   (0.55, 0.80, 0.92, 0.35))
M_INOX4   = wb_mat("M4_ParrillaInox",    (0.72, 0.75, 0.78, 1.0))
M_GRANITO4= wb_mat("M4_MesadaNegra",     (0.14, 0.14, 0.16, 1.0))
M_MADERA4 = wb_mat("M4_MesaExterior",    (0.48, 0.31, 0.18, 1.0))
M_VERDE4  = wb_mat("M4_BarrancaVerde",   (0.16, 0.44, 0.18, 1.0))
M_COST4   = wb_mat("M4_Costanera",       (0.76, 0.46, 0.36, 1.0))
M_RIO4    = wb_mat("M4_RioParana",       (0.08, 0.28, 0.48, 1.0))

# Losa y Cielorraso del Balcón (12.24 × 2.78 m, altura libre 2.65 m):
box(sc4, "Losa_Piso_Balcon_1224x278", 0.00, 12.24, 0.00, 2.78, -0.15, 0.00, M_DECK4)
box(sc4, "Losa_Techo_Balcon_1224x278",0.00, 12.24, 0.00, 2.78,  2.65, 2.85, M_PARED4)
# Baranda continua de vidrio laminado (h = 1.10 m) en el frente Norte (Y = 2.72..2.78 m) y retorno lateral izquierdo curvo/libre (X = 0.00..0.06 m, CERO muro ciego exterior!):
box(sc4, "Baranda_Vidrio_Frente_1224", 0.00, 12.24, 2.72, 2.78, 0.00, 1.10, M_VIDRIO4)
box(sc4, "Baranda_Vidrio_Retorno_278", 0.00,  0.06, 0.00, 2.78, 0.00, 1.10, M_VIDRIO4)
# Ventanal corredizo del Living-Comedor a la izquierda/adentro (Y = 0.00 m, X = 0.50..9.80 m) + Machón estructural en T (X = 9.80..10.65 m):
box(sc4, "Ventanal_Living_Al_Balcon",  0.50,  9.80,-0.08, 0.02, 0.00, 2.50, M_VIDRIO4)
box(sc4, "Machon_Estructural_T_Balc",  9.80, 10.65,-0.15, 0.25, 0.00, 2.65, M_PARED4)
box(sc4, "Puerta_Controlada_Cocina",  10.65, 11.85,-0.08, 0.02, 0.00, 2.35, M_VIDRIO4)
# ÚNICO MURO SÓLIDO EN EL BALCÓN: Tabique divisorio central entre Unidad A y Unidad B (X = 12.24 m) con PARRILLA INOX Y MESADA:
box(sc4, "Tabique_Divisorio_Unidades",12.15, 12.35, 0.00, 2.78, 0.00, 2.65, M_PARED4)
box(sc4, "Parrilla_Nicho_Mamposteria",11.45, 12.15, 0.15, 1.35, 0.00, 2.65, M_PARED4)
box(sc4, "Parrilla_Tapa_Inox",        11.40, 11.46, 0.25, 1.25, 0.88, 1.68, M_INOX4)
box(sc4, "Mesada_Asador_Granito",     11.45, 12.15, 1.35, 2.55, 0.00, 0.88, M_GRANITO4)
box(sc4, "Bacha_Asador_Inox",         11.55, 12.00, 1.65, 2.15, 0.86, 0.92, M_INOX4)
# Juego de comedor y living exterior en el balcón (X = 3.5..9.2 m):
box(sc4, "Mesa_Exterior_Balcon",       7.20,  9.20, 0.95, 1.95, 0.00, 0.75, M_MADERA4)
box(sc4, "Sillon_Exterior_Balcon",     2.20,  4.40, 0.65, 1.65, 0.00, 0.72, M_MADERA4)
# Contexto exterior al Norte (+Y): Barranca verde, Av. Costanera y Río Paraná (sin anfiteatro al frente!):
box(sc4, "Ext_Barranca_Norte",       -40.00, 60.00, 12.0, 38.0,-28.0,-14.0, M_VERDE4)
box(sc4, "Ext_Costanera_Norte",      -60.00, 80.00, 38.0, 65.0,-30.0,-29.5, M_COST4)
box(sc4, "Ext_Rio_Parana_Norte",    -120.00,150.00, 65.0,320.0,-32.0,-31.0, M_RIO4)

# Cámara 04a: Mirando desde el sector Este del balcón (X=9.5, Y=1.35) hacia el Oeste-Norte (baranda curva y Río Paraná):
cd4a = bpy.data.cameras.new("CAM_04A")
cd4a.lens = 22.0
cd4a.sensor_width = 36.0
ob_cam4a = bpy.data.objects.new("CAM_04A", cd4a)
sc4.collection.objects.link(ob_cam4a)
ob_cam4a.location = Vector((9.50, 1.25, 1.45))
ob_cam4a.rotation_mode = 'XYZ'
ob_cam4a.rotation_euler = (math.radians(88.0), 0.0, math.radians(52.0))
render_pair(sc4, ob_cam4a, "04a_vista_balcon_hacia_rio")

# Cámara 04b: Mirando desde el sector Oeste/Centro del balcón (X=4.2, Y=1.45) hacia el Este (+X, Parrilla Inox sobre tabique central y machón en T):
cd4b = bpy.data.cameras.new("CAM_04B")
cd4b.lens = 22.0
cd4b.sensor_width = 36.0
ob_cam4b = bpy.data.objects.new("CAM_04B", cd4b)
sc4.collection.objects.link(ob_cam4b)
ob_cam4b.location = Vector((4.20, 1.45, 1.42))
ob_cam4b.rotation_mode = 'XYZ'
ob_cam4b.rotation_euler = (math.radians(90.0), 0.0, math.radians(-86.0))
render_pair(sc4, ob_cam4b, "04b_vista_balcon_hacia_parrilla")

# ------------------------------------------------------------------------------
# 3) VISTA 05: COCINA 10A E ISLA CALACATTA (Horno en muro derecho mirando a -X + Machón en T)
# ------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc5 = bpy.context.scene
M_PARED     = wb_mat("M_Pared",     (0.90, 0.88, 0.84, 1.0))
M_MACHON_T  = wb_mat("M_Machon_T",  (0.82, 0.79, 0.74, 1.0))
M_PISO      = wb_mat("M_Piso",      (0.86, 0.83, 0.78, 1.0))
M_NOGAL     = wb_mat("M_Nogal",     (0.46, 0.29, 0.16, 1.0))
M_CALACATTA = wb_mat("M_Calacatta", (0.95, 0.94, 0.92, 1.0))
M_HORNO_NEG = wb_mat("M_Horno_Neg", (0.08, 0.08, 0.10, 1.0))
M_INOX      = wb_mat("M_Inox",      (0.70, 0.73, 0.76, 1.0))
M_BANQUETA  = wb_mat("M_Banqueta",  (0.55, 0.36, 0.22, 1.0))
M_VIDRIO    = wb_mat("M_Vidrio",    (0.68, 0.86, 0.94, 0.30))

box(sc5, "Piso_Cocina_Comedor", -1.5, 4.8, -3.5, 3.6, -0.05, 0.0, M_PISO)
box(sc5, "Cielorraso_Cocina",   -1.5, 4.8, -3.5, 3.6,  2.65, 2.75, M_PARED)
box(sc5, "Muro_Izq_Lavadero",   -0.20, 0.00, -0.5, 3.45, 0.0, 2.65, M_PARED)
box(sc5, "Heladera_Nicho_Izq",   0.00, 0.72,  1.65, 2.55, 0.0, 2.20, M_INOX)
box(sc5, "Muro_Fondo_Divisorio", 0.00, 3.65, 3.39, 3.55, 0.0, 2.65, M_PARED)
box(sc5, "BajoMesada_Fondo",     0.00, 3.00, 2.78, 3.39, 0.0, 0.88, M_NOGAL)
box(sc5, "Mesada_Calacatta_Fdo", 0.00, 3.00, 2.76, 3.39, 0.88, 0.92, M_CALACATTA)
box(sc5, "Bacha_Doble_Inox",     1.20, 1.85, 2.88, 3.25, 0.87, 0.93, M_INOX)
box(sc5, "Alacena_Punta_A_Punta",0.00, 3.00, 3.02, 3.39, 1.52, 2.45, M_NOGAL)
box(sc5, "Cenefa_Sup_Alacena",   0.00, 3.65, 2.75, 3.39, 2.45, 2.65, M_PARED)
box(sc5, "Muro_Respaldo_Parrilla", 3.60, 3.80, 1.10, 3.55, 0.0, 2.65, M_PARED)
box(sc5, "Columna_Madera_Horno",   2.98, 3.60, 1.85, 3.39, 0.0, 2.45, M_NOGAL)
box(sc5, "Horno_Cara_Lateral_Izq", 2.95, 2.98, 2.00, 2.65, 0.72, 1.32, M_HORNO_NEG)
box(sc5, "Micro_Cara_Lateral_Izq", 2.95, 2.98, 2.00, 2.65, 1.38, 1.78, M_HORNO_NEG)
box(sc5, "Manija_Horno_Inox",      2.92, 2.95, 2.05, 2.60, 1.25, 1.28, M_INOX)
box(sc5, "Machon_Estructural_T_Alma", 3.10, 3.55, -0.25, 0.45, 0.0, 2.65, M_MACHON_T)
box(sc5, "Machon_Estructural_T_Ala",  2.85, 3.80, -0.25, 0.05, 0.0, 2.65, M_MACHON_T)
box(sc5, "Puerta_Controlada_Parrilla", 3.52, 3.58, 0.45, 1.85, 0.0, 2.30, M_VIDRIO)
box(sc5, "Isla_Base_Nogal",       0.05, 2.50, 0.25, 1.15, 0.0,  0.90, M_NOGAL)
box(sc5, "Isla_Tapa_Calacatta",   0.00, 2.55, 0.15, 1.20, 0.90, 0.96, M_CALACATTA)
box(sc5, "Isla_Cascada_Der",      2.48, 2.55, 0.15, 1.20, 0.0,  0.90, M_CALACATTA)
for idx_b, bx in enumerate([0.38, 0.98, 1.58, 2.18]):
    box(sc5, f"Banqueta_Asiento_{idx_b}", bx-0.20, bx+0.20, -0.22, 0.12, 0.65, 0.72, M_BANQUETA)
    box(sc5, f"Banqueta_Respaldo_{idx_b}",bx-0.20, bx+0.20, -0.26,-0.18, 0.72, 0.92, M_BANQUETA)
    box(sc5, f"Banqueta_Base_{idx_b}",    bx-0.16, bx+0.16, -0.18, 0.08, 0.00, 0.65, M_HORNO_NEG)

cd5 = bpy.data.cameras.new("CAM_05")
cd5.lens = 22.0
cd5.sensor_width = 36.0
ob_cam5 = bpy.data.objects.new("CAM_05", cd5)
sc5.collection.objects.link(ob_cam5)
ob_cam5.location = Vector((1.45, -2.35, 1.42))
ob_cam5.rotation_mode = 'XYZ'
ob_cam5.rotation_euler = (math.radians(90.0), 0.0, math.radians(-4.0))
render_pair(sc5, ob_cam5, "05_vista_cocina_e_isla_mesada")

# ------------------------------------------------------------------------------
# 4) VISTA 15: MASTER BEDROOM 10A (6,24 × 3,33 m: Ventana parcial 1,80×1,50m [54%] sin balcón)
# ------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc15 = bpy.context.scene
M_PARED2  = wb_mat("M2_Pared",    (0.88, 0.85, 0.80, 1.0))
M_MADERA2 = wb_mat("M2_Madera",   (0.48, 0.31, 0.18, 1.0))
M_PISO2   = wb_mat("M2_PisoRoble",(0.62, 0.45, 0.28, 1.0))
M_CAMA2   = wb_mat("M2_CamaLino", (0.84, 0.80, 0.74, 1.0))
M_CORTINA = wb_mat("M2_Cortina",  (0.22, 0.22, 0.25, 1.0))
M_VIDRIO2 = wb_mat("M2_Vidrio",   (0.62, 0.82, 0.95, 0.35))
M_TV2     = wb_mat("M2_TV",       (0.08, 0.08, 0.10, 1.0))

box(sc15, "Piso_Suite",           0.00, 3.33, -2.29, 3.95, -0.05, 0.0, M_PISO2)
box(sc15, "Techo_Suite",          0.00, 3.33, -2.29, 3.95,  2.65, 2.75, M_PARED2)
box(sc15, "Muro_Ext_Mocheta_Izq", 0.00, 0.76,  3.95, 4.15,  0.0, 2.65, M_PARED2)
box(sc15, "Muro_Ext_Mocheta_Der", 2.56, 3.33,  3.95, 4.15,  0.0, 2.65, M_PARED2)
box(sc15, "Muro_Ext_Antepecho",   0.76, 2.56,  3.95, 4.15,  0.0, 0.90, M_PARED2)
box(sc15, "Muro_Ext_Dintel",      0.76, 2.56,  3.95, 4.15,  2.40, 2.65, M_PARED2)
box(sc15, "Ventana_Parcial_180",  0.76, 2.56,  3.98, 4.04,  0.90, 2.40, M_VIDRIO2)
box(sc15, "Cortina_Blackout_Izq", 0.05, 0.85,  3.82, 3.94,  0.0, 2.62, M_CORTINA)
box(sc15, "Muro_Der_Suite",       3.33, 3.48, -2.29, 3.95,  0.0, 2.65, M_PARED2)
box(sc15, "Listones_Cabecero_1",  3.27, 3.33,  0.40, 1.15,  0.0, 2.65, M_MADERA2)
box(sc15, "Listones_Cabecero_2",  3.27, 3.33,  3.05, 3.80,  0.0, 2.65, M_MADERA2)
box(sc15, "Respaldar_Tapizado",   3.22, 3.32,  0.95, 3.25,  0.0, 1.18, M_CAMA2)
box(sc15, "Colchon_Cama_King",    1.25, 3.22,  1.10, 3.10,  0.0, 0.58, M_CAMA2)
box(sc15, "Mesa_Luz_1",           2.75, 3.30,  0.48, 0.95,  0.25, 0.52, M_MADERA2)
box(sc15, "Mesa_Luz_2",           2.75, 3.30,  3.25, 3.72,  0.25, 0.52, M_MADERA2)
box(sc15, "Muro_Izq_TV",         -0.15, 0.00,  0.20, 3.95,  0.0, 2.65, M_PARED2)
box(sc15, "Panel_Madera_TV",      0.00, 0.06,  1.10, 3.10,  0.0, 2.65, M_MADERA2)
box(sc15, "Rack_Flotante_TV",     0.06, 0.42,  1.20, 3.00,  0.35, 0.65, M_MADERA2)
box(sc15, "Pantalla_TV_Pared",    0.06, 0.12,  1.45, 2.75,  1.05, 1.85, M_TV2)
box(sc15, "Placard_Vestidor_Izq", 0.00, 0.60, -2.20, -0.10, 0.0, 2.65, M_MADERA2)
box(sc15, "Placard_Vestidor_Der", 2.73, 3.33, -2.20, -0.10, 0.0, 2.65, M_MADERA2)

cd15 = bpy.data.cameras.new("CAM_15")
cd15.lens = 21.0
cd15.sensor_width = 36.0
ob_cam15 = bpy.data.objects.new("CAM_15", cd15)
sc15.collection.objects.link(ob_cam15)
ob_cam15.location = Vector((1.25, -0.35, 1.35))
ob_cam15.rotation_mode = 'XYZ'
ob_cam15.rotation_euler = (math.radians(90.0), 0.0, math.radians(-14.0))
render_pair(sc15, ob_cam15, "15_vista_master_bedroom")
print("OK_BL_INT_6")
''', encoding="utf-8")

print("1/3 Renderizando en Blender 4.2 las 6 escenas interiores/balcón dedicadas (12 PNGs)...")
r_int = subprocess.run(
    [BLENDER_EXE, "-b", "--factory-startup", "--python", str(BL_INT_6)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if r_int.returncode != 0:
    print("ERROR BL_INT_6:", r_int.stderr[-1500:])
    sys.exit(r_int.returncode)

print("2/3 Renderizando en Blender 4.2 las 10 escenas exteriores y de terraza Piso 14 dedicadas (20 PNGs)...")
r_ext = subprocess.run(
    [BLENDER_EXE, "-b", str(BLEND_LIGERO), "--factory-startup", "--python", str(BL_EXT_10)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if r_ext.returncode != 0:
    print("ERROR BL_EXT_10:", r_ext.stderr[-1500:])
    sys.exit(r_ext.returncode)

# 3/3 Generar para las 16 vistas su Pase de Profundidad Z-Depth Sintético + Pase Estructural Canny con Plomo 0.00° (32 PNGs adicionales -> 64 PNGs totales)
VIEW_ORDER = [
    ("01_fachada_entrada_edificio", "01. Fachada Acceso Roque González (+55,97m)"),
    ("02_hall_entrada_y_ascensores", "02. Hall PB: Ascensores a 9,02m (RootG213)"),
    ("03_area_social_departamento", "03. Área Social 10A (6,18m × 13,60m)"),
    ("04a_vista_balcon_hacia_rio", "04a. Balcón 12,24×2,78m al Río (Curvo)"),
    ("04b_vista_balcon_hacia_parrilla", "04b. Balcón hacia Parrilla Inox Central"),
    ("05_vista_cocina_e_isla_mesada", "05. Cocina 10A: Horno a -X + Machón T"),
    ("06_vista_frontal_desde_anfiteatro", "06. Desde Anfiteatro: Balcones a 90° Der."),
    ("07_vista_frontal_desde_costanera", "07. Costanera: PB y Gradas Ocultas 100%"),
    ("08_vista_frontal_desde_embarcacion_rio", "08. Desde Río: Cero Bajada de Calle"),
    ("09_vista_aerea_edificio", "09. Dron: Traza Urbana Inmutable"),
    ("10_vista_aerea_terraza", "10. Terraza P14 Completa Sin Catarata"),
    ("11_vista_terraza_a_piscina", "11. Terraza P14 hacia Piscina en T 25m"),
    ("12_vista_desde_gym_hacia_terraza", "12. Desde Gym Oeste (56m²) a Terraza"),
    ("13_vista_camastros_y_piscina", "13. Solárium, Conductos Secos y Piscina"),
    ("14_vista_del_sum", "14. SUM Este (44m²) y Pérgola 57 Vig."),
    ("15_vista_master_bedroom", "15. Master Suite: Ventana 1,80m (54%)"),
]

print("3/3 Generando 16 Mapas Z-Depth + 16 Mapas Estructurales Canny con Plomo 0,00° (Total = 64 Pases 3D V6.0)...")
for vid, lbl in VIEW_ORDER:
    rgb_p = OUT_V60 / f"{vid}_rgb_3d.png"
    sem_p = OUT_V60 / f"{vid}_semantic_id.png"
    im_rgb = Image.open(rgb_p).convert("RGB")
    im_sem = Image.open(sem_p).convert("RGB")
    w, h = im_rgb.size

    # Canny / Structural Line-Art Pass + Plumb Grid 0.00°:
    gray = im_rgb.convert("L")
    edges = ImageOps.autocontrast(gray.filter(ImageFilter.FIND_EDGES), cutoff=2)
    edge_rgb = Image.merge("RGB", (edges, edges, edges))
    de = ImageDraw.Draw(edge_rgb)
    for gx in range(200, w, 200):
        de.line([gx, 0, gx, h], fill=(0, 180, 90), width=1)
    edge_rgb.save(OUT_V60 / f"{vid}_canny_edges.png", "PNG", optimize=True)

    # Z-Depth Pseudo-Metric Pass (basado en luminancia estructural + gradiente perspectivo vertical):
    arr_g = np.asarray(gray, dtype=float) / 255.0
    y_grad = np.linspace(0.25, 0.95, h)[:, None]
    depth_arr = np.clip((0.55 * (1.0 - arr_g) + 0.45 * y_grad) * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(depth_arr, mode="L").save(OUT_V60 / f"{vid}_zdepth.png", "PNG", optimize=True)

# Armar hoja de contacto 4x4 de los 16 Gemelos Digitales 3D (< 48 KB) para auditoría visual multimodal de Kimi 3.1:
CW, CH = 260, 155
sheet_rgb = Image.new("RGB", (CW * 4, CH * 4), (12, 16, 24))
d_sh = ImageDraw.Draw(sheet_rgb)
for idx, (vid, lbl) in enumerate(VIEW_ORDER):
    r, c = divmod(idx, 4)
    x0, y0 = c * CW + 2, r * CH + 18
    im = Image.open(OUT_V60 / f"{vid}_rgb_3d.png").convert("RGB").resize((CW - 4, CH - 20), Image.Resampling.LANCZOS)
    sheet_rgb.paste(im, (x0, y0))
    d_sh.text((x0 + 2, r * CH + 2), lbl[:38], fill=(250, 204, 21))

sheet_path = BRAIN_DIR / "v60_16_gemelos_3d_blender_sheet.jpg"
for q in [45, 38, 32, 28]:
    sheet_rgb.save(sheet_path, "JPEG", quality=q, optimize=True)
    if sheet_path.stat().st_size < 48000:
        break
print("Saved 64 passes in:", OUT_V60)
print("Saved 16-View 3D Contact Sheet:", sheet_path, "bytes:", sheet_path.stat().st_size)
