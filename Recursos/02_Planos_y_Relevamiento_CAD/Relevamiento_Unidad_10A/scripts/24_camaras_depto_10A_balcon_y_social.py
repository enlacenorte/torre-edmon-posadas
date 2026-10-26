# -*- coding: utf-8 -*-
"""
24_camaras_depto_10A_balcon_y_social.py
Corre en Blender 4.2 sobre edificio_edmond_cad_exacto.blend (idempotente):
1. Abre en Muro_Oeste_RoqueGonzalez (X = -14.1) el VENTANAL LATERAL OESTE exacto del bloque CAD *U36 / Estar G42
   (3.25 m de ancho × 2.28 m de alto: Y = 0.15..3.40 m, Z = 0.22..2.50 m) junto a los sillones del living,
   con carpintería de aluminio anodizado negro, 3 paños vidriados y vista hacia la copa del Árbol Patrimonial
   y la trama urbana de Posadas.
2. Reubica la boiserie de madera y la TV OLED sobre el muro interior sur (Y = 3.40, X = -11.4, bloque CAD *U33)
   y dispone los sillones del estar respetando las 3 instancias 'sillon' de kury_clean.dxf.
3. Cierra el tabique divisorio hacia el pasillo de dormitorios (X = -8.8..-3.7, Y = 3.50) con muro blanco cálido
   y puerta de nogal.
4. Georreferencia la Costanera a Z_local = -48.23 m y el Río Paraná a Z_local = -54.38 m.
5. Renderiza con perspectiva de 2 puntos de fuga (Pitch = 90.00°, Roll = 0.00°):
   - P10_BALCON_AL_RIO_geom.png
   - P10_SOCIAL_INTERIOR_geom.png (mostrando claramente el ventanal lateral oeste de 3.25 m junto a los sillones + el balcón al río)
"""
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_maestros_3d")
BLEND_V2 = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\03_Modelos_3D_y_Blender\Modelos_Complementarios\edificio_edmond_cad_exacto_v2.blend")
sc = bpy.context.scene
sc.use_nodes = False

def mat(name, rgb, metal=0.0, rough=0.5, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (*rgb, 1.0)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if alpha < 1.0:
            b.inputs["Alpha"].default_value = alpha
            m.blend_method = 'BLEND'
    return m

def remove_if_exists(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)

def box(name, c, s, m):
    remove_if_exists([name])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c)
    o = bpy.context.active_object
    o.name = name
    o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.clear()
    o.data.materials.append(m)
    return o

M_MURO = mat("Muro_Blanco_Calido", (0.89, 0.86, 0.81), 0.0, 0.72)
M_ROBLE = mat("Roble_Oscuro_Panel", (0.38, 0.24, 0.13), 0.0, 0.42)
M_ALUM_NEGRO = mat("Aluminio_Negro_U36", (0.06, 0.06, 0.07), 0.45, 0.28)
M_TV = mat("TV_OLED_Negro", (0.02, 0.02, 0.025), 0.1, 0.08)
M_SOFA = mat("Tapizado_Lino_Arena", (0.82, 0.78, 0.71), 0.0, 0.68)
M_ARBOL = mat("Copa_Arbol_Patrimonial", (0.16, 0.42, 0.18), 0.0, 0.75)
VID = mat("Vidrio_Claro", (0.76, 0.88, 0.92), 0.0, 0.02, alpha=0.14)

for o in bpy.data.objects:
    if o.type == 'MESH' and any(k in o.name.lower() for k in ("vidrio", "baranda_vidrio")):
        o.data.materials.clear()
        o.data.materials.append(VID)

# ==============================================================================
# FIX #4: ABRIR VENTANAL LATERAL OESTE *U36 (3.25 × 2.28 m) JUNTO A LOS SILLONES
# ==============================================================================
# 1. Eliminar el muro ciego oeste y la boiserie/TV mal ubicadas sobre la pared oeste:
remove_if_exists([
    "Muro_Oeste_RoqueGonzalez",
    "Boiserie_TV_Oeste",
    "TV_OLED_Oeste",
    "Sofa_Living",
])

# 2. Reconstruir el Muro Oeste (X = -14.1, Y = 0.00..3.45, Z = 0.00..2.60) con el vano abierto
#    del bloque CAD *U36 / Estar G42: Y = 0.15 a 3.40 m (3.25 m de ancho), Z = 0.22 a 2.50 m (2.28 m de alto):
box("Muro_Oeste_Antepecho_U36", (-14.10, 1.725, 0.11), (0.20, 3.45, 0.22), M_MURO)
box("Muro_Oeste_Dintel_U36",    (-14.10, 1.725, 2.55), (0.20, 3.45, 0.10), M_MURO)
box("Muro_Oeste_Jamba_Norte",   (-14.10, 0.075, 1.36), (0.20, 0.15, 2.28), M_MURO)
box("Muro_Oeste_Jamba_Sur",     (-14.10, 3.425, 1.36), (0.20, 0.05, 2.28), M_MURO)

# Carpintería de aluminio anodizado negro (*U36) + 2 parantes verticales + vidrio:
box("Marco_Inf_Ventanal_Oeste_U36", (-14.06, 1.775, 0.24), (0.08, 3.25, 0.05), M_ALUM_NEGRO)
box("Marco_Sup_Ventanal_Oeste_U36", (-14.06, 1.775, 2.48), (0.08, 3.25, 0.05), M_ALUM_NEGRO)
box("Marco_N_Ventanal_Oeste_U36",   (-14.06, 0.175, 1.36), (0.08, 0.05, 2.28), M_ALUM_NEGRO)
box("Marco_S_Ventanal_Oeste_U36",   (-14.06, 3.375, 1.36), (0.08, 0.05, 2.28), M_ALUM_NEGRO)
box("Parante_1_Ventanal_Oeste_U36", (-14.06, 1.240, 1.36), (0.07, 0.04, 2.28), M_ALUM_NEGRO)
box("Parante_2_Ventanal_Oeste_U36", (-14.06, 2.310, 1.36), (0.07, 0.04, 2.28), M_ALUM_NEGRO)
box("Vidrio_Ventanal_Lateral_Oeste_U36", (-14.06, 1.775, 1.36), (0.02, 3.20, 2.22), VID)

# 3. Reubicar Boiserie de Madera + TV sobre el Muro Sur del Living (Y = 3.42, X = -11.4, bloque CAD *U33):
box("Boiserie_TV_Sur_U33", (-11.40, 3.41, 1.30), (3.80, 0.06, 2.40), M_ROBLE)
box("TV_OLED_Sur_U33",     (-11.40, 3.36, 1.38), (1.75, 0.04, 0.98), M_TV)

# 4. Disponer los sillones del living según kury_clean.dxf (junto al ventanal lateral oeste y mirando al estar/río):
#    - Sillón Oeste junto al ventanal lateral *U36 (X = -13.05, Y = 1.75, largo = 2.10 m)
#    - Sillón Este enfrentado (X = -9.55, Y = 1.75, largo = 2.10 m)
box("Sofa_Living_Oeste_Base",     (-13.05, 1.75, 0.22), (0.88, 2.15, 0.44), M_SOFA)
box("Sofa_Living_Oeste_Respaldo", (-13.42, 1.75, 0.56), (0.16, 2.15, 0.52), M_SOFA)
box("Sofa_Living_Este_Base",      (-9.55,  1.75, 0.22), (0.88, 2.15, 0.44), M_SOFA)
box("Sofa_Living_Este_Respaldo",  (-9.18,  1.75, 0.56), (0.16, 2.15, 0.52), M_SOFA)

# 5. Cerramiento arquitectónico del tabique del comedor hacia el distribuidor íntimo (Y = 3.50):
box("Muro_Cierre_Comedor_Pasillo", (-6.25, 3.50, 1.30), (5.10, 0.10, 2.60), M_MURO)
box("Puerta_Paso_Dormitorios_Nogal", (-7.65, 3.44, 1.15), (0.95, 0.04, 2.30), M_ROBLE)

# 6. Contexto exterior Oeste (copa verde del Árbol Patrimonial en el retiro lateral y entorno urbano)
#    y contexto Norte del Río Paraná georreferenciado a Z_local = -54.38 m (Costanera a -48.23 m):
box("EXT_Copa_Arbol_Retiro_Oeste", (-20.5, 1.80, -6.0), (7.5, 8.5, 12.0), M_ARBOL)
box("CTX_Barranca",  (-7.0, -42.0, -39.6), (1600.0, 45.0, 17.23), mat("B_Talud", (0.15, 0.31, 0.15), 0.0, 0.82))
box("CTX_Costanera", (-7.0, -90.0, -48.23), (1600.0, 75.0, 2.0), mat("C", (0.18, 0.32, 0.17), 0.0, 0.8))
box("CTX_Rio",       (-7.0, -1300.0, -54.38), (4000.0, 2400.0, 0.3), mat("R", (0.10, 0.24, 0.32), 0.0, 0.1))
box("CTX_Orilla",    (-7.0, -2550.0, -44.0), (4000.0, 150.0, 16.0), mat("O", (0.22, 0.30, 0.24), 0.0, 0.9))

# Luz de área suave entrando por el Ventanal Lateral Oeste (*U36) para destacar el vano y los sillones:
remove_if_exists(["Luz_Portal_Ventanal_Oeste_U36"])
ld = bpy.data.lights.new("Luz_Portal_Ventanal_Oeste_U36", 'AREA')
ld.energy = 180.0
ld.size = 3.10
ld.size_y = 2.15
ld.color = (1.0, 0.96, 0.90)
lo = bpy.data.objects.new("Luz_Portal_Ventanal_Oeste_U36", ld)
sc.collection.objects.link(lo)
lo.location = Vector((-14.35, 1.775, 1.36))
lo.rotation_euler = (0.0, math.radians(-90.0), 0.0)

w = bpy.data.worlds.new("W_P10")
sc.world = w
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputWorld")
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(18)
sky.sun_rotation = math.radians(235)
sky.sun_intensity = 0.45
bg.inputs["Strength"].default_value = 0.68
nt.links.new(sky.outputs[0], bg.inputs[0])
nt.links.new(bg.outputs[0], out.inputs[0])

def cam(name, loc, yaw_deg, lens, shift_y):
    remove_if_exists([name])
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.shift_y = shift_y
    cd.clip_start = 0.05
    cd.clip_end = 6000.0
    o = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(o)
    o.location = Vector(loc)
    o.rotation_mode = 'XYZ'
    o.rotation_euler = (math.radians(90.0), 0.0, math.radians(yaw_deg))
    return o

shots = {
    # 1. Vista desde el balcón aterrazado mirando directamente hacia el Río Paraná (-Y, 47.1° NE)
    "P10_BALCON_AL_RIO": cam("P10_BALCON_AL_RIO", (-12.40, -0.45, 1.55), 210.0, 19.0, -0.05),
    # 2. Vista interior del área social (10 A) encuadrando la isla Calacatta, el comedor, los sillones del living,
    #    el VENTANAL LATERAL OESTE (*U36 de 3.25 m) en la pared lateral junto a los sillones y el balcón al Río Paraná:
    "P10_SOCIAL_INTERIOR": cam("P10_SOCIAL_INTERIOR", (-2.60, 2.35, 1.46), 104.5, 17.0, -0.015),
}

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_V2))
print("Guardado:", BLEND_V2)

sc.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc.eevee.taa_render_samples = 24
    sc.eevee.use_raytracing = False
except Exception:
    pass
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'

for key, ob in shots.items():
    sc.camera = ob
    sc.render.filepath = str(OUT / f"{key}_geom.png")
    bpy.ops.render.render(write_still=True)
    print("OK_RENDER", key)
print("LISTO_24_V2")
