import bpy
from mathutils import Vector

STILLS = r"D:\Proyecto Deepseek Torre Edmon\web\stills"
escena = bpy.context.scene

# camara: parada en el extremo oeste del balcon, mirando a lo largo hacia la parrilla
datos = bpy.data.cameras.new("Cam_Balcon_Largo")
datos.lens = 26.0
datos.clip_start = 0.1
datos.clip_end = 200.0
cam = bpy.data.objects.new("Cam_Balcon_Largo", datos)
escena.collection.objects.link(cam)
loc = Vector((-10.60, -1.35, 1.58))
objetivo = Vector((-1.10, -1.05, 1.15))
cam.location = loc
cam.rotation_euler = (objetivo - loc).to_track_quat('-Z', 'Y').to_euler()
escena.camera = cam

escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 1280
escena.render.resolution_y = 720
escena.render.image_settings.file_format = 'PNG'
try:
    escena.eevee.taa_render_samples = 24
except Exception:
    pass

mundo = bpy.data.worlds.get("RefWorld") or bpy.data.worlds.new("RefWorld")
escena.world = mundo
mundo.use_nodes = True
fondo = mundo.node_tree.nodes.get("Background")
if fondo:
    fondo.inputs[0].default_value = (0.60, 0.55, 0.50, 1.0)
    fondo.inputs[1].default_value = 1.0

# 1) beauty (arcilla)
escena.use_nodes = False
escena.render.filepath = STILLS + r"\still4_geo3d.png"
print("beauty ->", escena.render.filepath)
bpy.ops.render.render(write_still=True)

# 2) profundidad
escena.view_layers[0].use_pass_z = True
escena.use_nodes = True
nt = escena.node_tree
nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers")
mapa = nt.nodes.new("CompositorNodeMapRange")
mapa.inputs[1].default_value = 0.0
mapa.inputs[2].default_value = 16.0
mapa.inputs[3].default_value = 0.0
mapa.inputs[4].default_value = 1.0
inv = nt.nodes.new("CompositorNodeInvert")
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Depth"], mapa.inputs[0])
nt.links.new(mapa.outputs[0], inv.inputs[1])
nt.links.new(inv.outputs[0], comp.inputs[0])

escena.render.filepath = STILLS + r"\still4_depth3d.png"
print("depth ->", escena.render.filepath)
bpy.ops.render.render(write_still=True)
print("listo")
