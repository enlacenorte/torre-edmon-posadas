import bpy
from mathutils import Vector

MODO = "prueba"   # prueba -> 800x450 ; final -> 1280x720
if MODO == "prueba":
    RES = (800, 450)
else:
    RES = (1280, 720)

escena = bpy.context.scene
sv = escena.view_layers[0]
sv.use_pass_z = True

escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x, escena.render.resolution_y = RES
escena.render.image_settings.file_format = 'PNG'
try:
    escena.eevee.taa_render_samples = 8
except Exception:
    pass

# nodos: Z -> rampa invertida -> salida
escena.use_nodes = True
nt = escena.node_tree
nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers")
mapa = nt.nodes.new("CompositorNodeMapRange")
mapa.inputs[1].default_value = 0.0     # desde
mapa.inputs[2].default_value = 14.0    # hasta (metros)
mapa.inputs[3].default_value = 0.0
mapa.inputs[4].default_value = 1.0
inv = nt.nodes.new("CompositorNodeInvert")
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Depth"], mapa.inputs[0])
nt.links.new(mapa.outputs[0], inv.inputs[1])
nt.links.new(inv.outputs[0], comp.inputs[0])


def mirar(nombre, loc, objetivo, lens):
    datos = bpy.data.cameras.new(nombre)
    datos.lens = lens
    datos.clip_start = 0.1
    datos.clip_end = 100.0
    cam = bpy.data.objects.new(nombre, datos)
    escena.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(objetivo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return cam


vistas = {
    "B": mirar("Cam_D_B", (-4.40, -1.30, 1.55), (-0.30, -1.10, 1.15), 24),
    "C": mirar("Cam_D_C", (-2.90, -2.35, 1.60), (-0.60, -0.90, 1.10), 22),
    "D": mirar("Cam_D_D", (-5.20, -2.45, 1.60), (-0.70, -0.85, 1.05), 20),
}

for clave, cam in vistas.items():
    escena.camera = cam
    escena.render.filepath = r"D:\Proyecto Deepseek Torre Edmon\web\stills\_z_%s.png" % clave
    print("depth", clave, "->", escena.render.filepath)
    bpy.ops.render.render(write_still=True)
print("listo")
