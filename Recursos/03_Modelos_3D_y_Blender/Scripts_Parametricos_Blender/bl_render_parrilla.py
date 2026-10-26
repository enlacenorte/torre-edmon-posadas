import bpy
import math
from mathutils import Vector

SALIDA = r"D:\Proyecto Deepseek Torre Edmon\web\stills\balcon_parrilla_3d.png"

escena = bpy.context.scene

# --- camara nueva, mirando el rincon de la parrilla (extremo x=0 del balcon)
loc = Vector((-6.40, -1.25, 1.55))
objetivo = Vector((-0.45, -1.15, 1.05))

datos = bpy.data.cameras.new("Cam_Ref_Parrilla")
datos.lens = 26.0
cam = bpy.data.objects.new("Cam_Ref_Parrilla", datos)
escena.collection.objects.link(cam)
cam.location = loc
direccion = objetivo - loc
cam.rotation_euler = direccion.to_track_quat('-Z', 'Y').to_euler()
escena.camera = cam

# --- mundo: cielo calido suave para que el vidrio no salga negro
mundo = bpy.data.worlds.get("RefWorld") or bpy.data.worlds.new("RefWorld")
escena.world = mundo
mundo.use_nodes = True
fondo = mundo.node_tree.nodes.get("Background")
if fondo:
    fondo.inputs[0].default_value = (0.62, 0.52, 0.42, 1.0)
    fondo.inputs[1].default_value = 1.1

# --- render liviano
escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 1280
escena.render.resolution_y = 720
escena.render.resolution_percentage = 100
escena.render.image_settings.file_format = 'PNG'
escena.render.filepath = SALIDA
try:
    escena.eevee.taa_render_samples = 24
except Exception as e:
    print("no pude fijar muestras:", e)

print("camara en", tuple(round(v, 2) for v in cam.location),
      "lens", datos.lens)
print("renderizando a", SALIDA)
bpy.ops.render.render(write_still=True)
print("listo")
