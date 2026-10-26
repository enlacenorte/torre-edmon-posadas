# -*- coding: utf-8 -*-
"""
23c_blender_render_edificio_y_hall.py
Corre en Blender 4.2 (--factory-startup) cargando 'edificio_completo_meshes_uvz.npz'
(solo ~10 objetos Mesh fusionados -> 0.2 s de carga, cero crash de OpenGL) y renderiza
las 4 cámaras de 2 puntos de fuga (Pitch = 90.00°, Roll = 0.00°):
  1. INT_H_HALL_DOBLE_ALTURA
  2. EXT_A_FACHADA_Y_ACCESO
  3. EXT_B_FRONTAL_DESDE_COSTANERA
  4. EXT_C_FRONTAL_DESDE_RIO
"""
import math
import pathlib
import numpy as np
import bpy
from mathutils import Vector

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
BLEND_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios"
PASSES_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"
NPZ_FULL = PASSES_DIR / "edificio_completo_meshes_uvz.npz"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.use_nodes = False

def make_mat(name, rgb, metal=0.0, rough=0.45, alpha=1.0):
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
    "MAT_COLUMNAS_Y_HORMIGON": make_mat("MAT_COLUMNAS_Y_HORMIGON", (0.68, 0.66, 0.63), 0.0, 0.60),
    "MAT_LOSAS_Y_MUROS_BLANCOS": make_mat("MAT_LOSAS_Y_MUROS_BLANCOS", (0.88, 0.86, 0.82), 0.0, 0.55),
    "MAT_VIDRIO_HALL_Y_VENTANALES": make_mat("MAT_VIDRIO_HALL_Y_VENTANALES", (0.52, 0.72, 0.82), 0.1, 0.05, alpha=0.35),
    "MAT_VIDRIO_BARANDAS": make_mat("MAT_VIDRIO_BARANDAS", (0.68, 0.86, 0.92), 0.05, 0.04, alpha=0.42),
    "MAT_ACERO_NEGRO_MARCOS_Y_CONDUCTOS": make_mat("MAT_ACERO_NEGRO_MARCOS_Y_CONDUCTOS", (0.06, 0.065, 0.075), 0.4, 0.30),
    "MAT_MADERA_Y_PARRILLAS": make_mat("MAT_MADERA_Y_PARRILLAS", (0.45, 0.28, 0.15), 0.0, 0.45),
    "MAT_VEGETACION_Y_ARBOL": make_mat("MAT_VEGETACION_Y_ARBOL", (0.16, 0.44, 0.18), 0.0, 0.70),
    "MAT_AGUA_PISCINA": make_mat("MAT_AGUA_PISCINA", (0.04, 0.52, 0.68), 0.0, 0.06),
    "MAT_ENTORNO_Y_COSTANERA": make_mat("MAT_ENTORNO_Y_COSTANERA", (0.24, 0.38, 0.22), 0.0, 0.80),
}

data = np.load(str(NPZ_FULL))
for k in data.files:
    tris = data[k]
    mesh = bpy.data.meshes.new(k)
    verts = tris.reshape(-1, 3).tolist()
    faces = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(k, mesh)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mats.get(k, mats["MAT_LOSAS_Y_MUROS_BLANCOS"]))

# Plano de agua del Río Paraná hacia +Y (V > 95 m, Z = 10.5 m) y parque de Costanera (V = 40..95 m, Z = 12.0 m)
def add_box(name, center, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.clear()
    o.data.materials.append(mat)

mat_rio = make_mat("MAT_RIO_PARANA", (0.08, 0.24, 0.36), 0.05, 0.10)
mat_vereda = make_mat("MAT_VEREDA", (0.52, 0.50, 0.48), 0.0, 0.75)
add_box("GEO_Rio_Parana", (14.5, 650.0, 10.2), (2400.0, 1100.0, 0.4), mat_rio)
add_box("GEO_Costanera_Parque", (14.5, 72.0, 12.2), (600.0, 56.0, 1.2), mats["MAT_ENTORNO_Y_COSTANERA"])
add_box("GEO_Vereda_Acceso", (14.5, 28.0, 14.6), (120.0, 32.0, 1.0), mat_vereda)

def cam2pt_span(name, pos, target_xy, lens, z_min, z_max):
    d = Vector((target_xy[0] - pos[0], target_xy[1] - pos[1], 0.0))
    dist = max(1.0, d.length)
    yaw = math.atan2(-d.x, d.y)
    z_mid = 0.5 * (z_min + z_max)
    shift_y = (lens / 36.0) * ((z_mid - pos[2]) / dist)

    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.15
    cd.clip_end = 5000.0
    cd.shift_y = shift_y

    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = Vector(pos)
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.radians(90.0), 0.0, yaw)
    return ob

cams = {
    # 1. Hall de entrada en doble altura (Z = 15.38..20.61 m) mirando desde el acceso E-NE hacia el interior del Hall,
    # las 6 columnas monumentales y el patio del árbol patrimonial al fondo.
    "INT_H_HALL_DOBLE_ALTURA": cam2pt_span("INT_H", (24.20, 15.80, 17.05), (8.50, 11.20), 17.0, 14.8, 21.4),
    # 2. Fachada de Planta Baja, pórtico de doble altura, hall vidriado, árbol patrimonial y primeros pisos
    "EXT_A_FACHADA_Y_ACCESO": cam2pt_span("EXT_A", (28.50, 44.00, 17.05), (13.80, 14.50), 20.0, 12.5, 39.5),
    # 3. Edificio completo frontal desde la Costanera (47.1° NE)
    "EXT_B_FRONTAL_DESDE_COSTANERA": cam2pt_span("EXT_B", (14.45, 125.00, 14.50), (14.45, 14.00), 28.0, 11.0, 73.5),
    # 4. Edificio completo frontal desde el Río Paraná
    "EXT_C_FRONTAL_DESDE_RIO": cam2pt_span("EXT_C", (15.00, 235.00, 11.80), (14.45, 14.00), 42.0, 8.5, 75.5),
}

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_DIR / "edificio_completo_cad_exacto.blend"))

# Configurar cielo y sol para EEVEE_NEXT (sin raytracing pesado -> 3 s por cámara con sombras reales y transparencia de vidrio)
w = bpy.data.worlds.new("Mundo_Edmon")
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(24.0)
sky.sun_rotation = math.radians(35.0)
sky.sun_intensity = 0.45
bg.inputs["Strength"].default_value = 0.55
nt.links.new(sky.outputs[0], bg.inputs[0])
nt.links.new(bg.outputs[0], out.inputs[0])

sol_d = bpy.data.lights.new("Sol", 'SUN')
sol_d.energy = 3.2
sol_d.color = (1.0, 0.93, 0.82)
sol = bpy.data.objects.new("Sol", sol_d)
sc.collection.objects.link(sol)
sol.rotation_euler = (math.radians(58.0), 0.0, math.radians(35.0))

sc.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc.eevee.taa_render_samples = 12
    sc.eevee.use_raytracing = False
except Exception:
    pass
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'

for key, ob in cams.items():
    sc.camera = ob
    out_p = PASSES_DIR / f"{key}_geom.png"
    sc.render.filepath = str(out_p)
    bpy.ops.render.render(write_still=True)
    print("OK_RENDER", key, str(out_p))

print("LISTO_23C")
