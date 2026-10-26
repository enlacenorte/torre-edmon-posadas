import bpy
import math
from mathutils import Vector

STILLS = r"D:\Proyecto Deepseek Torre Edmon\web\stills"
escena = bpy.context.scene


# ---------------------------------------------------------------- materiales
def material(nombre, color, metalico=0.0, rugosidad=0.5):
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Metallic"].default_value = metalico
        bsdf.inputs["Roughness"].default_value = rugosidad
    return m


acero = material("Acero_Parrilla_Ref", (0.62, 0.63, 0.64), 1.0, 0.28)
granito = material("Granito_Negro_Ref", (0.045, 0.045, 0.05), 0.0, 0.22)
horno = material("Interior_Parrilla_Ref", (0.03, 0.03, 0.032), 0.0, 0.75)


# ---------------------------------------------------------------- cubos
def caja(nombre, centro, tamanio, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=centro)
    ob = bpy.context.active_object
    ob.name = nombre
    ob.scale = (tamanio[0], tamanio[1], tamanio[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        ob.data.materials.append(mat)
    return ob


# ---------------------------------------------------------------- el frente
# El bloque Parrilla_Cuerpo va de x -1.80 a 0, y -2.15 a 0, z 0 a 2.60.
# La cara util mira hacia -x (hacia la longitud del balcon), donde esta la barra.
X_CARA = -1.80
ANCHO = 1.40          # boca: 1.40 m
Z_BASE = 0.72
Z_TOPE = 1.72         # boca de 1.00 m de alto
Y_MEDIO = -1.20       # centro en profundidad del bloque
ESPESOR = 0.05

y0 = Y_MEDIO - ANCHO / 2.0
y1 = Y_MEDIO + ANCHO / 2.0

# marco de la boca: cuatro barras
caja("Parrilla_Marco_Sup", (X_CARA - ESPESOR / 2, Y_MEDIO, Z_TOPE + 0.06),
     (ESPESOR, ANCHO + 0.12, 0.12), acero)
caja("Parrilla_Marco_Inf", (X_CARA - ESPESOR / 2, Y_MEDIO, Z_BASE - 0.06),
     (ESPESOR, ANCHO + 0.12, 0.12), acero)
caja("Parrilla_Marco_Izq", (X_CARA - ESPESOR / 2, y0 - 0.06, (Z_BASE + Z_TOPE) / 2),
     (ESPESOR, 0.12, Z_TOPE - Z_BASE), acero)
caja("Parrilla_Marco_Der", (X_CARA - ESPESOR / 2, y1 + 0.06, (Z_BASE + Z_TOPE) / 2),
     (ESPESOR, 0.12, Z_TOPE - Z_BASE), acero)

# fondo del nicho, hundido
caja("Parrilla_Fondo_Nicho", (X_CARA + 0.34, Y_MEDIO, (Z_BASE + Z_TOPE) / 2),
     (0.06, ANCHO, Z_TOPE - Z_BASE), horno)

# varillas de la parrilla
n = 9
for i in range(n):
    y = y0 + 0.10 + i * (ANCHO - 0.20) / (n - 1)
    caja("Parrilla_Varilla_%d" % i,
         (X_CARA + 0.16, y, Z_BASE + 0.16),
         (0.34, 0.016, 0.016), acero)

# bandeja inferior y quemador
caja("Parrilla_Bandeja", (X_CARA + 0.16, Y_MEDIO, Z_BASE + 0.04),
     (0.36, ANCHO - 0.04, 0.05), acero)

# repisa superior de acero bajo la mesada de granito
caja("Parrilla_Repisa", (X_CARA - 0.10, Y_MEDIO, Z_TOPE + 0.16),
     (0.30, ANCHO + 0.10, 0.04), acero)

# respaldo de acero en la cara, arriba y abajo de la boca
caja("Parrilla_Cara_Sup", (X_CARA - ESPESOR / 2, Y_MEDIO, Z_TOPE + 0.55),
     (ESPESOR, ANCHO + 0.12, 0.74), acero)
caja("Parrilla_Cara_Inf", (X_CARA - ESPESOR / 2, Y_MEDIO, Z_BASE - 0.36),
     (ESPESOR, ANCHO + 0.12, 0.60), acero)


# ---------------------------------------------------------------- luz
sol = bpy.data.objects.new("Sol_Golden", bpy.data.lights.new("Sol_Golden", 'SUN'))
escena.collection.objects.link(sol)
sol.data.energy = 3.4
sol.data.color = (1.0, 0.66, 0.40)
sol.data.angle = math.radians(2.0)
# luz rasante desde el extremo oeste, casi horizontal (golden hour)
direccion = Vector((1.0, 0.22, -0.14))
sol.rotation_euler = direccion.to_track_quat('-Z', 'Y').to_euler()
sol.location = (-14.0, -1.5, 3.0)

area = bpy.data.objects.new("Cielo_Balcon", bpy.data.lights.new("Cielo_Balcon", 'AREA'))
escena.collection.objects.link(area)
area.data.energy = 70.0
area.data.size = 8.0
area.data.color = (1.0, 0.86, 0.72)
area.location = (-6.0, -3.6, 3.2)
area.rotation_euler = (math.radians(70), 0.0, 0.0)

mundo = bpy.data.worlds.get("RefWorld") or bpy.data.worlds.new("RefWorld")
escena.world = mundo
mundo.use_nodes = True
fondo = mundo.node_tree.nodes.get("Background")
if fondo:
    fondo.inputs[0].default_value = (0.62, 0.50, 0.40, 1.0)
    fondo.inputs[1].default_value = 0.35


# ---------------------------------------------------------------- camara
datos = bpy.data.cameras.new("Cam_Parrilla_Ref")
datos.lens = 24.0
cam = bpy.data.objects.new("Cam_Parrilla_Ref", datos)
escena.collection.objects.link(cam)
loc = Vector((-12.40, -1.45, 1.60))
objetivo = Vector((-2.10, -1.10, 1.22))
cam.location = loc
cam.rotation_euler = (objetivo - loc).to_track_quat('-Z', 'Y').to_euler()
escena.camera = cam

# ---------------------------------------------------------------- render
escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 1600
escena.render.resolution_y = 900
escena.render.image_settings.file_format = 'PNG'
escena.use_nodes = False
try:
    escena.eevee.taa_render_samples = 96
except Exception:
    pass
try:
    escena.eevee.use_raytracing = True
except Exception:
    pass

escena.render.filepath = STILLS + r"\balcon_render_final.png"
bpy.ops.render.render(write_still=True)
print("beauty ->", escena.render.filepath)

# ---- mapa de profundidad, misma camara
escena.view_layers[0].use_pass_z = True
escena.use_nodes = True
nt = escena.node_tree
nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers")
mapa = nt.nodes.new("CompositorNodeMapRange")
mapa.inputs[1].default_value = 0.0
mapa.inputs[2].default_value = 12.0
mapa.inputs[3].default_value = 0.0
mapa.inputs[4].default_value = 1.0
inv = nt.nodes.new("CompositorNodeInvert")
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Depth"], mapa.inputs[0])
nt.links.new(mapa.outputs[0], inv.inputs[1])
nt.links.new(inv.outputs[0], comp.inputs[0])
escena.render.filepath = STILLS + r"\balcon_parrilla_depth.png"
bpy.ops.render.render(write_still=True)
print("depth ->", escena.render.filepath)
print("listo")
