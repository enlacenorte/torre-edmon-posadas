# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_rag_v60_16vistas_completas")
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
