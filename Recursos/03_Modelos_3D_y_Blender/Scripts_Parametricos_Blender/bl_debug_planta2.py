import bpy
from mathutils import Vector

escena = bpy.context.scene

# ocultar techos para poder ver la planta
ocultos = []
for o in bpy.data.objects:
    if o.type == 'MESH' and ("cielorraso" in o.name.lower() or "techo" in o.name.lower()):
        if not o.hide_render:
            o.hide_render = True
            ocultos.append(o.name)
print("ocultos:", ocultos)

# camara cenital
datos = bpy.data.cameras.new("Cam_Planta2")
datos.type = 'ORTHO'
datos.ortho_scale = 15.5
cam = bpy.data.objects.new("Cam_Planta2", datos)
escena.collection.objects.link(cam)
cam.location = Vector((-7.0, -1.4, 12.0))
cam.rotation_euler = (0.0, 0.0, 0.0)
escena.camera = cam

mundo = bpy.data.worlds.get("RefWorld") or bpy.data.worlds.new("RefWorld")
escena.world = mundo
mundo.use_nodes = True
fondo = mundo.node_tree.nodes.get("Background")
if fondo:
    fondo.inputs[0].default_value = (0.8, 0.8, 0.8, 1.0)
    fondo.inputs[1].default_value = 2.0

escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 1100
escena.render.resolution_y = 560
escena.render.filepath = r"D:\Proyecto Deepseek Torre Edmon\web\stills\_debug_planta2.png"
try:
    escena.eevee.taa_render_samples = 8
except Exception:
    pass
bpy.ops.render.render(write_still=True)
print("listo")
