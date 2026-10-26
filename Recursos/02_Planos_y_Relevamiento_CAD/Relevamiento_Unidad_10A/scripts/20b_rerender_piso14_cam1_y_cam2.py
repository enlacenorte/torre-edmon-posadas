# -*- coding: utf-8 -*-
"""
20b_rerender_piso14_cam1_y_cam2.py
Abre 'terraza_piso14_cad_exacto.blend' ya compilado, ajusta la exposición solar y el contraste
del agua turquesa de la Piscina en 'T', y posiciona PISO14_CAM1 en el corredor despejado
(X=11.40, Y=10.85, Z=1.68, yaw=-12°, Roll=0.00°, Pitch=90.00° Tilt-Shift) mirando directamente
a través del cuenco central en 'T' y el borde infinito de 25.00 m hacia el Río Paraná (+Y, 47.1° NE).
"""
import math
import pathlib
import bpy
from mathutils import Vector

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
BLEND_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios"
PASSES_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"

p14_blend_path = str(BLEND_DIR / "terraza_piso14_cad_exacto.blend")
bpy.ops.wm.open_mainfile(filepath=p14_blend_path)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
try:
    scene.eevee.taa_render_samples = 12
    scene.eevee.use_raytracing = False
except Exception:
    pass

# Ajustar materiales y luces para máximo contraste arquitectónico en el pase Beauty
if "MAT_AGUA_PISCINA" in bpy.data.materials:
    bsdf = bpy.data.materials["MAT_AGUA_PISCINA"].node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.02, 0.44, 0.58, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.06
        bsdf.inputs["Alpha"].default_value = 0.92

if "MAT_RIO_PARANA" in bpy.data.materials:
    bsdf = bpy.data.materials["MAT_RIO_PARANA"].node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.06, 0.20, 0.32, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.14

if "MAT_PORCELANATO_DECK" in bpy.data.materials:
    bsdf = bpy.data.materials["MAT_PORCELANATO_DECK"].node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.72, 0.67, 0.59, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.38

for obj in bpy.data.objects:
    if obj.type == 'LIGHT':
        if "Sol" in obj.name:
            obj.data.energy = 2.8
        elif "Fill" in obj.name:
            obj.data.energy = 90.0

if scene.world and scene.world.use_nodes:
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Strength"].default_value = 0.42

# Posicionar Cam_Piso14_Norte_Al_Rio en X=7.40, Y=11.05, Z=1.68 (delante de la línea de columnas Y=10.60,
# totalmente despejada de los plenos de ascensor), mirando hacia el Noreste (yaw=-26°) a través de
# la Isla Solárium Oeste, el Cuenco Central de la Piscina en "T" y el borde infinito de 25.00 m hacia el Río Paraná (+Y)
cam1 = bpy.data.objects.get("Cam_Piso14_Norte_Al_Rio")
if cam1:
    cam1.location = Vector((7.40, 11.05, 1.68))
    cam1.rotation_mode = 'XYZ'
    cam1.rotation_euler = (math.radians(90.0), 0.0, math.radians(-26.0))
    cam1.data.lens = 19.0
    cam1.data.shift_y = -0.050

cam2 = bpy.data.objects.get("Cam_Piso14_Pergola_Piscina_Al_Rio")
if cam2:
    cam2.location = Vector((3.10, 10.25, 1.62))
    cam2.rotation_mode = 'XYZ'
    cam2.rotation_euler = (math.radians(90.0), 0.0, math.radians(-56.0))
    cam2.data.lens = 21.0
    cam2.data.shift_y = -0.035

bpy.ops.wm.save_as_mainfile(filepath=p14_blend_path)

def render_fast(cam, prefix):
    scene.camera = cam
    scene.use_nodes = False
    bpath = str(PASSES_DIR / f"{prefix}_beauty.png")
    scene.render.filepath = bpath
    bpy.ops.render.render(write_still=True)

    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    mapa = nt.nodes.new("CompositorNodeMapRange")
    mapa.inputs[1].default_value = 0.5
    mapa.inputs[2].default_value = 28.0
    mapa.inputs[3].default_value = 0.0
    mapa.inputs[4].default_value = 1.0
    mapa.use_clamp = True
    inv = nt.nodes.new("CompositorNodeInvert")
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Depth"], mapa.inputs[0])
    nt.links.new(mapa.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], comp.inputs[0])
    dpath = str(PASSES_DIR / f"{prefix}_depth.png")
    scene.render.filepath = dpath
    bpy.ops.render.render(write_still=True)
    scene.use_nodes = False
    print("OK:", bpath)

render_fast(cam1, "PISO14_CAM1_TERRAZA_Y_PISCINA_EN_T_VISTA_NORTE")
render_fast(cam2, "PISO14_CAM2_TERRAZA_PISCINA_Y_PERGOLA_RECTA")
