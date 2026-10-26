# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
import numpy as np
from mathutils import Vector

PASSES_DIR = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_maestros_3d")
BLEND_DIR = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\03_Modelos_3D_y_Blender\Modelos_Complementarios")
NPZ_EXT = PASSES_DIR / "edmon_maestro_ligero_v2.npz"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.use_nodes = False

def make_mat(name, rgb, metal=0.0, rough=0.55, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, alpha)
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (*rgb, 1.0)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if alpha < 1.0:
            b.inputs["Alpha"].default_value = alpha
            m.blend_method = 'BLEND'
    return m

mats = {
    "MAT_ARQ_BLANCO":     make_mat("MAT_ARQ_BLANCO",     (0.88, 0.85, 0.80), 0.0, 0.55),
    "MAT_HORMIGON_VISTO": make_mat("MAT_HORMIGON_VISTO", (0.64, 0.62, 0.59), 0.0, 0.65),
    "MAT_VIDRIO_TORRE":   make_mat("MAT_VIDRIO_TORRE",   (0.55, 0.78, 0.88), 0.1, 0.08, alpha=0.35),
    "MAT_AGUA_PISCINA":   make_mat("MAT_AGUA_PISCINA",   (0.04, 0.58, 0.76), 0.0, 0.05),
    "MAT_MADERA":         make_mat("MAT_MADERA",         (0.46, 0.29, 0.15), 0.0, 0.45),
    "MAT_ACERO_NEGRO":    make_mat("MAT_ACERO_NEGRO",    (0.08, 0.08, 0.10), 0.5, 0.30),
    "MAT_VEGETACION":     make_mat("MAT_VEGETACION",     (0.16, 0.46, 0.18), 0.0, 0.75),
    "MAT_BARRANCA_VERDE": make_mat("MAT_BARRANCA_VERDE", (0.18, 0.42, 0.16), 0.0, 0.80),
    "MAT_COSTANERA":      make_mat("MAT_COSTANERA",      (0.62, 0.60, 0.56), 0.0, 0.70),
    "MAT_ANFITEATRO":     make_mat("MAT_ANFITEATRO",     (0.86, 0.82, 0.75), 0.0, 0.50),
    "MAT_RIO_PARANA":     make_mat("MAT_RIO_PARANA",     (0.08, 0.26, 0.44), 0.1, 0.15),
    "MAT_ENTORNO_URBANO": make_mat("MAT_ENTORNO_URBANO", (0.74, 0.72, 0.68), 0.0, 0.70),
}

def add_tris(name, tris, mat):
    mesh = bpy.data.meshes.new(name)
    verts = tris.reshape(-1, 3).tolist()
    faces = [(3*i, 3*i+1, 3*i+2) for i in range(len(tris))]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def add_box(name, center, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob

data = np.load(str(NPZ_EXT))
for k in data.files:
    add_tris(k, data[k], mats.get(k, mats["MAT_ARQ_BLANCO"]))

# Reforzar en coordenadas (U, V, Z) las gradas semicirculares del Anfiteatro Manuel Antonio Ramírez (U=75..125, V=14..48, Z=-2..+14 m)
# y la arboleda del Parque República del Paraguay (U=58..138, V=-45..+14, Z=15.2 m) + Piscina en T en Piso 14 (Z=62.25 m):
add_box("P14_Agua_En_T_Canal",  (14.46, 13.84, 62.25), (25.00, 1.16, 0.08), mats["MAT_AGUA_PISCINA"])
add_box("P14_Agua_En_T_Cuenco", (14.64, 12.31, 62.25), (7.76,  1.90, 0.08), mats["MAT_AGUA_PISCINA"])
add_box("Parque_Paraguayo_Explanada", (96.0, -16.0, 15.10), (80.0, 60.0, 0.40), mats["MAT_BARRANCA_VERDE"])
for idx_g in range(8):
    vg = 16.0 + idx_g * 3.6
    zg = 13.8 - idx_g * 1.75
    wg = 46.0 - idx_g * 1.8
    add_box(f"Anfiteatro_Grada_{idx_g}", (95.0, vg, zg), (wg, 3.2, 1.5), mats["MAT_ANFITEATRO"])
add_box("Anfiteatro_Concha_Escenario", (95.0, 47.5, 1.80), (24.0, 5.0, 6.2), mats["MAT_ARQ_BLANCO"])

for i_t, (tu, tv, tz) in enumerate([
    (64.0, -8.0, 19.5), (74.0, -22.0, 20.0), (86.0, -30.0, 20.5),
    (106.0, -10.0, 19.8), (62.0, 6.0, 19.0), (114.0, 4.0, 19.5),
    (0.60, 12.80, 19.2) # Árbol Patrimonial
]):
    add_box(f"Arbol_Copa_{i_t}", (tu, tv, tz), (7.0, 7.0, 6.8), mats["MAT_VEGETACION"])

def cam2pt(name, pos, target_xy, lens, z_min, z_max):
    d = Vector((target_xy[0] - pos[0], target_xy[1] - pos[1], 0.0))
    dist = max(1.0, d.length)
    yaw = math.atan2(-d.x, d.y)
    z_mid = 0.5 * (z_min + z_max)
    shift_y = (lens / 36.0) * ((z_mid - pos[2]) / dist)
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.2
    cd.clip_end = 8000.0
    cd.shift_y = shift_y
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = Vector(pos)
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.radians(90.0), 0.0, yaw)
    return ob

def cam_aerial(name, pos, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.5
    cd.clip_end = 8000.0
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = Vector(pos)
    direction = (Vector(target) - Vector(pos)).normalized()
    quat = direction.to_track_quat('-Z', 'Y')
    ob.rotation_mode = 'XYZ'
    eul = quat.to_euler('XYZ')
    eul.y = 0.0
    ob.rotation_euler = eul
    return ob

cams = {
    # 1. Frente desde la Costanera mostrando la barranca de 17.23 m, Torre Edmon arriba y el Anfiteatro al costado izquierdo:
    "EXT_B_FRONTAL_DESDE_COSTANERA": cam2pt(
        "EXT_B", (38.0, 142.0, -0.10), (36.0, 18.0, 0.0),
        lens=20.0, z_min=-3.5, z_max=74.0
    ),
    # 2. Vista desde el Parque República del Paraguay (con el Anfiteatro sobre la barranca a la derecha y Torre Edmon al frente):
    "EXT_D_DESDE_PARQUE_PARAGUAYO": cam2pt(
        "EXT_D", (92.0, -12.0, 17.20), (18.0, 12.0, 0.0),
        lens=21.0, z_min=2.0, z_max=74.0
    ),
    # 3. Vista aérea desde arriba (dron Z=+108 m) mostrando Torre + Terraza P14 con Piscina en T + Anfiteatro al costado + Parque Paraguayo + Costanera + Río:
    "EXT_E_VISTA_DESDE_ARRIBA": cam_aerial(
        "EXT_E", (62.0, 130.0, 108.0), (36.0, 18.0, 24.0),
        lens=23.0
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
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_DIR / "edmon_maestro_ligero_v2.blend"))

for k, ob in cams.items():
    sc.camera = ob
    fp = PASSES_DIR / f"{k}_geom.png"
    sc.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print("FAST_OK:", k)

# Y ahora abrir edificio_edmond_cad_exacto_v2.blend y renderizar P10_COCINA_ISLA_CALACATTA en 2 segundos:
bpy.ops.wm.open_mainfile(filepath=str(BLEND_DIR / "edificio_edmond_cad_exacto_v2.blend"))
sc10 = bpy.context.scene
sc10.use_nodes = False
name = "P10_COCINA_ISLA_CALACATTA"
old = bpy.data.objects.get(name)
if old:
    bpy.data.objects.remove(old, do_unlink=True)
cd = bpy.data.cameras.new(name)
cd.lens = 18.0
cd.sensor_width = 36.0
cd.shift_y = -0.015
cd.clip_start = 0.05
cd.clip_end = 6000.0
ob = bpy.data.objects.new(name, cd)
sc10.collection.objects.link(ob)
ob.location = Vector((-6.90, 0.75, 1.44))
ob.rotation_mode = 'XYZ'
ob.rotation_euler = (math.radians(90.0), 0.0, math.radians(-64.0))
sc10.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc10.eevee.taa_render_samples = 20
    sc10.eevee.use_raytracing = False
except Exception:
    pass
sc10.render.resolution_x = 1920
sc10.render.resolution_y = 1080
sc10.camera = ob
sc10.render.filepath = str(PASSES_DIR / f"{name}_geom.png")
bpy.ops.render.render(write_still=True)
print("FAST_OK:", name)
