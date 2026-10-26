# -*- coding: utf-8 -*-
"""
23_camaras_exteriores_y_hall_modelo_maestro.py
Corre en Blender 4.2 LTS (--factory-startup) sobre costa_posadas_base.blend (idempotente).
IMPORTANTE: Mantiene sc.use_nodes = False y sh.show_shadows = False para evitar el desborde de pila
en igxelpicd64.dll sobre los 183.774 objetos del modelo maestro.

Implementa las correcciones geométricas deterministas FIX #1 y FIX #2:
- FIX #1 (EXT_A_FACHADA_Y_ACCESO): Frente LINEAL continuo sobre la calle entre edificios linderos de medianera
  (U = -38..+68 m), sin esquina ni ochava. Cámara perpendicular frontal desde U=14.45, V=45.0, Z=17.03 m.
- FIX #2 (EXT_B y EXT_C): Edificio SOBRE la barranca verde de 17.23 m (Z_PB = +15.38 m vs Z_Costanera = -1.85 m
  y Z_Rio = -8.00 m). Cámaras a cota real de Costanera (Z = -0.10 m) y Río Paraná (Z = -6.00 m) con z_min que
  incluye íntegramente el río, la Costanera y los 17.23 m de barranca.
"""
import bpy
import math
import json
import pathlib
from mathutils import Vector

UX, UY, U0, V0 = 0.99053, -0.13729, -42.873, -73.808
VX, VY = -UY, UX
OUT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_maestros_3d")
OUT.mkdir(parents=True, exist_ok=True)
Z_RIO = -8.00
Z_COSTANERA = -1.85
Z_PB = 15.38
Z_TOP = 71.35
ROT_Z = math.atan2(UY, UX)

def w(u, v, z):
    return Vector(((u + U0) * UX + (v + V0) * VX, (u + U0) * UY + (v + V0) * VY, z))

sc = bpy.context.scene
sc.use_nodes = False

# ==============================================================================
# 0. OCULTAR ENVOLVENTE AUXILIAR '0-Mamp. Bas' ([Color H07], RootG240) Y AJUSTAR VIDRIOS
# ==============================================================================
hidden_count = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.data or not o.data.materials:
        continue
    mnames = [m.name for m in o.data.materials if m]
    if any("Color H07" in mn or "Location Snapshot" in mn for mn in mnames):
        o.hide_render = True
        o.hide_viewport = True
        hidden_count += 1
    else:
        for m in o.data.materials:
            if not m:
                continue
            mnl = m.name.lower()
            if any(k in mnl for k in ("glass", "translucent", "vidrio")):
                m.diffuse_color = (0.72, 0.88, 0.95, 0.28)
print(f"Ocultados {hidden_count} objetos de envolvente auxiliar [Color H07] (0-Mamp. Bas).")

def wb_mat(name, rgba, metallic=0.0, roughness=0.6):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = rgba
    m.metallic = metallic
    m.roughness = roughness
    return m

def remove_if_exists(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)

def add_uv_box(name, u_center, v_center, z_center, du, dv, dz, material):
    remove_if_exists([name])
    mesh = bpy.data.meshes.new(name + "_mesh")
    hx, hy, hz = 0.5 * du, 0.5 * dv, 0.5 * dz
    local_verts = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy,  hz), (hx, -hy,  hz), (hx, hy,  hz), (-hx, hy,  hz),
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
    ob.location = w(u_center, v_center, z_center)
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (0.0, 0.0, ROT_Z)
    return ob

# Materiales semánticos de alto contraste para Workbench (MATERIAL color_type):
M_VEREDA    = wb_mat("V2_Vereda_Lineal",     (0.68, 0.66, 0.62, 1.0), 0.0, 0.7)
M_CALLE     = wb_mat("V2_Calle_Lineal",      (0.24, 0.25, 0.27, 1.0), 0.0, 0.8)
M_MEDIANERA = wb_mat("V2_Edificio_Vecino",   (0.76, 0.74, 0.70, 1.0), 0.0, 0.6)
M_BARRANCA  = wb_mat("V2_Barranca_Verde",    (0.16, 0.42, 0.16, 1.0), 0.0, 0.8)
M_MURO_CONT = wb_mat("V2_Muro_Piedra_Talud", (0.48, 0.44, 0.39, 1.0), 0.0, 0.8)
M_COSTANERA = wb_mat("V2_Paseo_Costanera",   (0.62, 0.60, 0.56, 1.0), 0.0, 0.7)
M_RIO       = wb_mat("V2_Rio_Parana_Azul",   (0.08, 0.28, 0.48, 1.0), 0.1, 0.2)

# ==============================================================================
# 1. REFUERZO GEOMÉTRICO DEL FRENTE LINEAL ENTRE MEDIANERAS (FIX #1 — CERO OCHAVA)
# ==============================================================================
# Vereda lineal continua (U = -40..+75 m, V = 17.4..21.5 m, Z = 15.30 m) y calzada lineal (V = 21.5..31.0 m):
add_uv_box("V2_Vereda_Lineal_Continua", 17.5, 19.45, 15.22, 115.0, 4.1, 0.25, M_VEREDA)
add_uv_box("V2_Calle_Lineal_Continua",  17.5, 26.25, 15.08, 115.0, 9.5, 0.25, M_CALLE)
# Volúmenes de edificios linderos a ambos lados sobre la misma línea municipal (V = 0..17.4 m):
add_uv_box("V2_Lindero_Oeste_Lineal",  -14.5, 8.70, 21.50, 18.0, 17.4, 12.5, M_MEDIANERA)
add_uv_box("V2_Lindero_Este_Lineal",    50.5, 8.70, 22.00, 18.0, 17.4, 13.5, M_MEDIANERA)

# ==============================================================================
# 2. REFUERZO GEOMÉTRICO DE LA BARRANCA DE 17.23 m, COSTANERA Y RÍO (FIX #2)
# ==============================================================================
# Talud escalonado de la barranca verde entre V = 24..64 m bajando desde Z = +15.20 m hasta Z = -1.85 m:
add_uv_box("V2_Barranca_Terraza_Alta",  17.5, 31.0, 11.80, 130.0, 12.0, 6.80, M_BARRANCA)
add_uv_box("V2_Muro_Contencion_Alto",   17.5, 37.5,  8.20, 130.0,  1.5, 4.20, M_MURO_CONT)
add_uv_box("V2_Barranca_Terraza_Media", 17.5, 45.0,  5.50, 130.0, 14.0, 6.20, M_BARRANCA)
add_uv_box("V2_Muro_Contencion_Bajo",   17.5, 52.5,  1.80, 130.0,  1.5, 4.00, M_MURO_CONT)
add_uv_box("V2_Barranca_Pie_Verde",     17.5, 58.0,  0.20, 130.0, 10.0, 4.10, M_BARRANCA)

# Paseo peatonal y calzada de la Av. Costanera en su cota real Z = -1.85 m (V = 63..135 m):
add_uv_box("V2_Av_Costanera_Real",      17.5, 98.0, -2.00, 220.0, 70.0, 0.30, M_COSTANERA)
add_uv_box("V2_Muro_Costanera_Al_Rio",  17.5, 133.5, -4.50, 220.0, 1.5, 6.80, M_MURO_CONT)

# Espejo de agua del Río Paraná en su cota real Z = -8.00 m (V = 134..450 m):
add_uv_box("V2_Rio_Parana_Real",        17.5, 290.0, -8.15, 400.0, 310.0, 0.30, M_RIO)

def cam2pt_span(name, pos, target_xy, lens, z_min, z_max):
    remove_if_exists([name])
    d = Vector((target_xy.x - pos.x, target_xy.y - pos.y, 0.0))
    dist = max(1.0, d.length)
    yaw = math.atan2(-d.x, d.y)
    z_mid = 0.5 * (z_min + z_max)
    shift_y = (lens / 36.0) * ((z_mid - pos.z) / dist)

    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.15
    cd.clip_end = 8000.0
    cd.shift_y = shift_y

    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.radians(90.0), 0.0, yaw)
    return ob, {
        "loc": [round(x, 2) for x in pos],
        "yaw_deg": round(math.degrees(yaw), 2),
        "pitch_deg": 90.0,
        "roll_deg": 0.0,
        "lens_mm": lens,
        "shift_y": round(shift_y, 4),
        "dist_m": round(dist, 1),
        "z_range": [z_min, z_max]
    }

cams = {}

# 1. INT_H_HALL_DOBLE_ALTURA: En el acceso del foyer/hall (U=24.2, V=15.6, Z=17.03) mirando hacia el interior
# del Hall en doble altura (h=5.23 m, Z=15.38..20.61), las columnas monumentales y el patio del árbol patrimonial.
cams["INT_H_HALL_DOBLE_ALTURA"] = cam2pt_span(
    "INT_H", w(24.20, 15.60, Z_PB + 1.65), w(8.50, 11.20, 0.0),
    lens=17.0, z_min=14.8, z_max=21.2
)

# 2. EXT_A_FACHADA_Y_ACCESO (FIX #1): Vista frontal perpendicular al frente LINEAL sobre la calle
# (U=14.45, V=44.0, Z=17.03 m) mirando directo a (U=14.45, V=14.10), encuadrando la vereda lineal continua,
# el pórtico de 6 columnas, el Hall vidriado, el árbol patrimonial y los edificios vecinos a ambos lados (CERO ochava).
cams["EXT_A_FACHADA_Y_ACCESO"] = cam2pt_span(
    "EXT_A", w(14.45, 44.00, Z_PB + 1.65), w(14.45, 14.10, 0.0),
    lens=20.0, z_min=13.5, z_max=40.5
)

# 3. EXT_B_FRONTAL_DESDE_COSTANERA (FIX #2A): Desde el paseo peatonal real de la Costanera (U=14.45, V=118.0, Z=-0.10 m)
# encuadrando desde la Costanera (Z=-2.5 m), los 17.23 m de BARRANCA VERDE (Z=-1.85..+15.38 m) y la torre arriba (Z=73.5 m).
cams["EXT_B_FRONTAL_DESDE_COSTANERA"] = cam2pt_span(
    "EXT_B", w(14.45, 118.00, Z_COSTANERA + 1.75), w(14.45, 14.00, 0.0),
    lens=24.0, z_min=-2.5, z_max=73.5
)

# 4. EXT_C_FRONTAL_DESDE_RIO (FIX #2B): Desde el espejo de agua del Río Paraná (U=14.45, V=230.0, Z=-6.00 m)
# encuadrando el agua del Río Paraná (Z=-9.0 m) -> Av. Costanera (Z=-1.85 m) -> Barranca de 17.23 m -> Torre Edmon (Z=74.5 m).
cams["EXT_C_FRONTAL_DESDE_RIO"] = cam2pt_span(
    "EXT_C", w(14.45, 230.00, Z_RIO + 2.00), w(14.45, 14.00, 0.0),
    lens=34.0, z_min=-9.0, z_max=74.5
)

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_shadows = False
sh.show_cavity = True
sh.cavity_type = 'SCREEN'
sc.display.render_aa = '8'
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'

meta = {}
for k, (ob, info) in cams.items():
    sc.camera = ob
    fp = OUT / f"{k}_geom.png"
    sc.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    meta[k] = info
    meta[k]["pass_geom"] = str(fp)
    print("OK_RENDER", k, fp)

(OUT / "camaras_exteriores_y_hall.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print("ALL_4_DONE_V2")
