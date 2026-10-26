import bpy
from mathutils import Vector

SALIDAS = {
    "A_existente": r"D:\Proyecto Deepseek Torre Edmon\web\stills\_v_A.png",
    "B_parrilla":  r"D:\Proyecto Deepseek Torre Edmon\web\stills\_v_B.png",
    "C_lateral":   r"D:\Proyecto Deepseek Torre Edmon\web\stills\_v_C.png",
}

escena = bpy.context.scene

mundo = bpy.data.worlds.get("RefWorld") or bpy.data.worlds.new("RefWorld")
escena.world = mundo
mundo.use_nodes = True
fondo = mundo.node_tree.nodes.get("Background")
if fondo:
    fondo.inputs[0].default_value = (0.55, 0.48, 0.42, 1.0)
    fondo.inputs[1].default_value = 1.0

escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 800
escena.render.resolution_y = 450
try:
    escena.eevee.taa_render_samples = 16
except Exception:
    pass


def mirar(nombre, loc, objetivo, lens):
    datos = bpy.data.cameras.new(nombre)
    datos.lens = lens
    cam = bpy.data.objects.new(nombre, datos)
    escena.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(objetivo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return cam


# A: la camara que ya traia el archivo
existente = bpy.data.objects.get("Cam_Balcon_Al_Interior")

# B: cerca del extremo de la parrilla, mirando hacia x=0
b = mirar("Cam_B", (-4.40, -1.30, 1.55), (-0.30, -1.10, 1.15), 24)

# C: desde el lado de la baranda, en diagonal al rincon
c = mirar("Cam_C", (-2.90, -2.35, 1.60), (-0.60, -0.90, 1.10), 22)

plan = [("A_existente", existente), ("B_parrilla", b), ("C_lateral", c)]
for clave, cam in plan:
    if cam is None:
        print("falta camara", clave)
        continue
    escena.camera = cam
    escena.render.filepath = SALIDAS[clave]
    print("render", clave, "->", SALIDAS[clave])
    bpy.ops.render.render(write_still=True)

print("listo")
