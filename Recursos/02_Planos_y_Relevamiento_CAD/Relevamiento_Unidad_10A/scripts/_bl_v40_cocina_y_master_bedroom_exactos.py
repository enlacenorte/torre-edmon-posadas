# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_v40_verdad_absoluta")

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

# ------------------------------------------------------------------------------
# ESCENA C: HALL PB EXACTO SEGÚN SKP (RootG93, RootG214 y RootG213) Y PLANO A-05
# - Ascensor Unidad B (Oeste, RootG214): U = 7.37 .. 9.60 m (centro U = 8.485 m)
# - Muro continuo de 9.02 m (RootG213):  U = 9.60 .. 18.62 m (largo libre = 9.02 m!)
# - Ascensor Unidad A (Este,  RootG93):  U = 18.62 .. 20.86 m (centro U = 19.740 m)
# - Distancia entre ejes centrales de ambos ascensores = 11.25 m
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

box(sc0, "Piso_Hall_PB",       4.50, 23.50, 7.50, 18.00, -0.10, 0.00, M_TRAV)
box(sc0, "Cielorraso_DobleH",  4.50, 23.50, 7.50, 18.00,  5.23, 5.40, M_TRAV)
# Pasadizo Ascensor Oeste (Unidad B — RootG214: U = 7.37 .. 9.60 m):
box(sc0, "Torre_Asc_B_RootG214", 7.37, 9.60, 7.60, 8.05, 0.00, 5.23, M_PIEDRA0)
box(sc0, "Marco_Asc_B",          7.81, 9.16, 8.00, 8.12, 0.00, 2.45, M_MARCO0)
box(sc0, "Puerta_Asc_B_Izq",     7.93, 8.47, 8.06, 8.15, 0.00, 2.30, M_INOX0)
box(sc0, "Puerta_Asc_B_Der",     8.50, 9.04, 8.06, 8.15, 0.00, 2.30, M_INOX0)

# MURO CONTINUO DE 9.02 METROS LIBRES ENTRE AMBOS ASCENSORES (RootG213: U = 9.60 .. 18.62 m):
box(sc0, "Muro_902m_RootG213",   9.60, 18.62, 7.80, 8.05, 0.00, 5.23, M_NOGAL0)
# Banqueta/consola de recepción baja centrada en el muro de 9.02 m:
box(sc0, "Living_Espera_Sofa",  12.10, 16.10, 8.35, 9.25, 0.00, 0.72, M_SOFA0)
box(sc0, "Faja_LED_Muro_902m",   9.65, 18.57, 8.03, 8.07, 2.42, 2.48, M_LUZ0)

# Pasadizo Ascensor Este (Unidad A — RootG93: U = 18.62 .. 20.86 m):
box(sc0, "Torre_Asc_A_RootG93", 18.62, 20.86, 7.60, 8.05, 0.00, 5.23, M_PIEDRA0)
box(sc0, "Marco_Asc_A",         19.06, 20.41, 8.00, 8.12, 0.00, 2.45, M_MARCO0)
box(sc0, "Puerta_Asc_A_Izq",    19.18, 19.72, 8.06, 8.15, 0.00, 2.30, M_INOX0)
box(sc0, "Puerta_Asc_A_Der",    19.75, 20.29, 8.06, 8.15, 0.00, 2.30, M_INOX0)

# Muros laterales del Hall:
box(sc0, "Muro_Lateral_Oeste",   5.80,  7.37, 7.60, 15.00, 0.00, 5.23, M_TRAV)
box(sc0, "Muro_Lateral_Este",   20.86, 22.40, 7.60, 15.00, 0.00, 5.23, M_TRAV)

cd0 = bpy.data.cameras.new("CAM_V40_02")
cd0.lens = 18.0
cd0.sensor_width = 36.0
ob_cam0 = bpy.data.objects.new("CAM_V40_02", cd0)
sc0.collection.objects.link(ob_cam0)
ob_cam0.location = Vector((14.11, 16.20, 1.75))
ob_cam0.rotation_mode = 'XYZ'
ob_cam0.rotation_euler = (math.radians(90.0), 0.0, math.radians(180.0))
cd0.shift_y = 0.06
sc0.camera = ob_cam0

sc0.render.engine = 'BLENDER_WORKBENCH'
sh0 = sc0.display.shading
sh0.light = 'STUDIO'
sh0.color_type = 'MATERIAL'
sh0.show_shadows = False
sh0.show_cavity = True
sh0.cavity_type = 'SCREEN'
sc0.display.render_aa = '8'
sc0.render.resolution_x = 1600
sc0.render.resolution_y = 900
sc0.render.image_settings.file_format = 'PNG'
sc0.render.filepath = str(OUT / "V40_02_HALL_PB_ASCENSORES_REALES_9M_3D.png")
bpy.ops.render.render(write_still=True)
print("OK_RENDER_V40_02_HALL_9M")

# ------------------------------------------------------------------------------
# ESCENA A: COCINA 10A EXACTA SEGÚN PLANO A-05 + RENDERS 19_ref y 20_ref
# ------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
M_PARED     = wb_mat("M_Pared",     (0.90, 0.88, 0.84, 1.0))
M_MACHON_T  = wb_mat("M_Machon_T",  (0.82, 0.79, 0.74, 1.0))
M_PISO      = wb_mat("M_Piso",      (0.86, 0.83, 0.78, 1.0))
M_NOGAL     = wb_mat("M_Nogal",     (0.46, 0.29, 0.16, 1.0))
M_CALACATTA = wb_mat("M_Calacatta", (0.95, 0.94, 0.92, 1.0))
M_HORNO_NEG = wb_mat("M_Horno_Neg", (0.08, 0.08, 0.10, 1.0))
M_INOX      = wb_mat("M_Inox",      (0.70, 0.73, 0.76, 1.0))
M_BANQUETA  = wb_mat("M_Banqueta",  (0.55, 0.36, 0.22, 1.0))
M_VIDRIO    = wb_mat("M_Vidrio",    (0.68, 0.86, 0.94, 0.30))

box(sc, "Piso_Cocina_Comedor", -1.5, 4.8, -3.5, 3.6, -0.05, 0.0, M_PISO)
box(sc, "Cielorraso_Cocina",   -1.5, 4.8, -3.5, 3.6,  2.65, 2.75, M_PARED)
box(sc, "Muro_Izq_Lavadero",   -0.20, 0.00, -0.5, 3.45, 0.0, 2.65, M_PARED)
box(sc, "Heladera_Nicho_Izq",   0.00, 0.72,  1.65, 2.55, 0.0, 2.20, M_INOX)
box(sc, "Muro_Fondo_Divisorio", 0.00, 3.65, 3.39, 3.55, 0.0, 2.65, M_PARED)
box(sc, "BajoMesada_Fondo",     0.00, 3.00, 2.78, 3.39, 0.0, 0.88, M_NOGAL)
box(sc, "Mesada_Calacatta_Fdo", 0.00, 3.00, 2.76, 3.39, 0.88, 0.92, M_CALACATTA)
box(sc, "Bacha_Doble_Inox",     1.20, 1.85, 2.88, 3.25, 0.87, 0.93, M_INOX)
box(sc, "Alacena_Punta_A_Punta",0.00, 3.00, 3.02, 3.39, 1.52, 2.45, M_NOGAL)
box(sc, "Cenefa_Sup_Alacena",   0.00, 3.65, 2.75, 3.39, 2.45, 2.65, M_PARED)

box(sc, "Muro_Respaldo_Parrilla", 3.60, 3.80, 1.10, 3.55, 0.0, 2.65, M_PARED)
box(sc, "Columna_Madera_Horno",   2.98, 3.60, 1.85, 3.39, 0.0, 2.45, M_NOGAL)
box(sc, "Horno_Cara_Lateral_Izq", 2.95, 2.98, 2.00, 2.65, 0.72, 1.32, M_HORNO_NEG)
box(sc, "Micro_Cara_Lateral_Izq", 2.95, 2.98, 2.00, 2.65, 1.38, 1.78, M_HORNO_NEG)
box(sc, "Manija_Horno_Inox",      2.92, 2.95, 2.05, 2.60, 1.25, 1.28, M_INOX)

box(sc, "Machon_Estructural_T_Alma", 3.10, 3.55, -0.25, 0.45, 0.0, 2.65, M_MACHON_T)
box(sc, "Machon_Estructural_T_Ala",  2.85, 3.80, -0.25, 0.05, 0.0, 2.65, M_MACHON_T)
box(sc, "Puerta_Controlada_Parrilla", 3.52, 3.58, 0.45, 1.85, 0.0, 2.30, M_VIDRIO)

box(sc, "Isla_Base_Nogal",       0.05, 2.50, 0.25, 1.15, 0.0,  0.90, M_NOGAL)
box(sc, "Isla_Tapa_Calacatta",   0.00, 2.55, 0.15, 1.20, 0.90, 0.96, M_CALACATTA)
box(sc, "Isla_Cascada_Der",      2.48, 2.55, 0.15, 1.20, 0.0,  0.90, M_CALACATTA)
for idx_b, bx in enumerate([0.38, 0.98, 1.58, 2.18]):
    box(sc, f"Banqueta_Asiento_{idx_b}", bx-0.20, bx+0.20, -0.22, 0.12, 0.65, 0.72, M_BANQUETA)
    box(sc, f"Banqueta_Respaldo_{idx_b}",bx-0.20, bx+0.20, -0.26,-0.18, 0.72, 0.92, M_BANQUETA)
    box(sc, f"Banqueta_Base_{idx_b}",    bx-0.16, bx+0.16, -0.18, 0.08, 0.00, 0.65, M_HORNO_NEG)

cd = bpy.data.cameras.new("CAM_V40_08")
cd.lens = 22.0
cd.sensor_width = 36.0
ob_cam = bpy.data.objects.new("CAM_V40_08", cd)
sc.collection.objects.link(ob_cam)
ob_cam.location = Vector((1.45, -2.35, 1.42))
ob_cam.rotation_mode = 'XYZ'
ob_cam.rotation_euler = (math.radians(90.0), 0.0, math.radians(-4.0))
sc.camera = ob_cam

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
sc.render.filepath = str(OUT / "V40_08_COCINA_10A_HORNO_INTERIOR_Y_MACHON_BALCON_3D.png")
bpy.ops.render.render(write_still=True)
print("OK_RENDER_V40_08_COCINA")

# ------------------------------------------------------------------------------
# ESCENA B: MASTER BEDROOM 10A EXACTA SEGÚN PLANO A-05 (6.24 x 3.33 m) Y RENDER 23_ref
# ------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc2 = bpy.context.scene
M_PARED2  = wb_mat("M2_Pared",    (0.88, 0.85, 0.80, 1.0))
M_MADERA2 = wb_mat("M2_Madera",   (0.48, 0.31, 0.18, 1.0))
M_PISO2   = wb_mat("M2_PisoRoble",(0.62, 0.45, 0.28, 1.0))
M_CAMA2   = wb_mat("M2_CamaLino", (0.84, 0.80, 0.74, 1.0))
M_CORTINA = wb_mat("M2_Cortina",  (0.22, 0.22, 0.25, 1.0))
M_VIDRIO2 = wb_mat("M2_Vidrio",   (0.62, 0.82, 0.95, 0.35))
M_TV2     = wb_mat("M2_TV",       (0.08, 0.08, 0.10, 1.0))

box(sc2, "Piso_Suite",      0.0, 3.33, -2.29, 3.95, -0.05, 0.0, M_PISO2)
box(sc2, "Techo_Suite",     0.0, 3.33, -2.29, 3.95,  2.65, 2.75, M_PARED2)
box(sc2, "Muro_Ext_Mocheta_Izq", 0.00, 0.76, 3.95, 4.15, 0.0, 2.65, M_PARED2)
box(sc2, "Muro_Ext_Mocheta_Der", 2.56, 3.33, 3.95, 4.15, 0.0, 2.65, M_PARED2)
box(sc2, "Muro_Ext_Antepecho",   0.76, 2.56, 3.95, 4.15, 0.0, 0.90, M_PARED2)
box(sc2, "Muro_Ext_Dintel",      0.76, 2.56, 3.95, 4.15, 2.40, 2.65, M_PARED2)
box(sc2, "Ventana_Parcial_180",  0.76, 2.56, 3.98, 4.04, 0.90, 2.40, M_VIDRIO2)
box(sc2, "Cortina_Blackout_Izq", 0.05, 0.85, 3.82, 3.94, 0.0, 2.62, M_CORTINA)

box(sc2, "Muro_Der_Suite",       3.33, 3.48, -2.29, 3.95, 0.0, 2.65, M_PARED2)
box(sc2, "Listones_Cabecero_1",  3.27, 3.33,  0.40, 1.15, 0.0, 2.65, M_MADERA2)
box(sc2, "Listones_Cabecero_2",  3.27, 3.33,  3.05, 3.80, 0.0, 2.65, M_MADERA2)
box(sc2, "Respaldar_Tapizado",   3.22, 3.32,  0.95, 3.25, 0.0, 1.18, M_CAMA2)
box(sc2, "Colchon_Cama_King",    1.25, 3.22,  1.10, 3.10, 0.0, 0.58, M_CAMA2)
box(sc2, "Mesa_Luz_1",           2.75, 3.30,  0.48, 0.95, 0.25, 0.52, M_MADERA2)
box(sc2, "Mesa_Luz_2",           2.75, 3.30,  3.25, 3.72, 0.25, 0.52, M_MADERA2)

box(sc2, "Muro_Izq_TV",          -0.15, 0.00, 0.20, 3.95, 0.0, 2.65, M_PARED2)
box(sc2, "Panel_Madera_TV",       0.00, 0.06, 1.10, 3.10, 0.0, 2.65, M_MADERA2)
box(sc2, "Rack_Flotante_TV",      0.06, 0.42, 1.20, 3.00, 0.35, 0.65, M_MADERA2)
box(sc2, "Pantalla_TV_Pared",     0.06, 0.12, 1.45, 2.75, 1.05, 1.85, M_TV2)

box(sc2, "Placard_Vestidor_Izq",  0.00, 0.60, -2.20, -0.10, 0.0, 2.65, M_MADERA2)
box(sc2, "Placard_Vestidor_Der",  2.73, 3.33, -2.20, -0.10, 0.0, 2.65, M_MADERA2)

cd2 = bpy.data.cameras.new("CAM_V40_09")
cd2.lens = 21.0
cd2.sensor_width = 36.0
ob_cam2 = bpy.data.objects.new("CAM_V40_09", cd2)
sc2.collection.objects.link(ob_cam2)
ob_cam2.location = Vector((1.25, -0.35, 1.35))
ob_cam2.rotation_mode = 'XYZ'
ob_cam2.rotation_euler = (math.radians(90.0), 0.0, math.radians(-14.0))
sc2.camera = ob_cam2

sc2.render.engine = 'BLENDER_WORKBENCH'
sh2 = sc2.display.shading
sh2.light = 'STUDIO'
sh2.color_type = 'MATERIAL'
sh2.show_shadows = False
sh2.show_cavity = True
sh2.cavity_type = 'SCREEN'
sc2.display.render_aa = '8'
sc2.render.resolution_x = 1600
sc2.render.resolution_y = 900
sc2.render.image_settings.file_format = 'PNG'
sc2.render.filepath = str(OUT / "V40_09_MASTER_BEDROOM_10A_VENTANA_PARCIAL_Y_VESTIDOR_3D.png")
bpy.ops.render.render(write_still=True)
print("OK_RENDER_V40_09_MASTER_BEDROOM")
