import bpy
from mathutils import Vector

SALIDA = r"D:\Proyecto Deepseek Torre Edmon\web\stills\_debug_planta.png"
escena = bpy.context.scene

print("=== LUCES ===")
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        print("  %-14s tipo=%s energia=%.1f loc=(%.1f,%.1f,%.1f) rot=(%.1f,%.1f,%.1f) hide=%s"
              % (o.name, o.data.type, o.data.energy,
                 o.location.x, o.location.y, o.location.z,
                 o.rotation_euler.x, o.rotation_euler.y, o.rotation_euler.z,
                 o.hide_render))

print("=== MATERIALES (muestra) ===")
for m in list(bpy.data.materials)[:10]:
    print("  %-24s nodes=%s" % (m.name, m.use_nodes))

# camara cenital ortografica
datos = bpy.data.cameras.new("Cam_Planta_Debug")
datos.type = 'ORTHO'
datos.ortho_scale = 16.0
cam = bpy.data.objects.new("Cam_Planta_Debug", datos)
escena.collection.objects.link(cam)
cam.location = Vector((-7.0, -1.4, 12.0))
cam.rotation_euler = (0.0, 0.0, 0.0)
escena.camera = cam

mundo = bpy.data.worlds.get("RefWorld") or bpy.data.worlds.new("RefWorld")
escena.world = mundo
mundo.use_nodes = True
fondo = mundo.node_tree.nodes.get("Background")
if fondo:
    fondo.inputs[0].default_value = (0.7, 0.7, 0.7, 1.0)
    fondo.inputs[1].default_value = 1.5

escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 1000
escena.render.resolution_y = 620
escena.render.filepath = SALIDA
try:
    escena.eevee.taa_render_samples = 8
except Exception:
    pass
bpy.ops.render.render(write_still=True)
print("listo planta")
