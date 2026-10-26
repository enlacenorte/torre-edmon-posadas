import bpy
import math
from mathutils import Vector

STILLS = r"D:\Proyecto Deepseek Torre Edmon\web\stills"
escena = bpy.context.scene


# ---------------------------------------------------------------- materiales
def mat(nombre, color, metalico=0.0, rugosidad=0.6):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        b.inputs["Metallic"].default_value = metalico
        b.inputs["Roughness"].default_value = rugosidad
    return m


M_PISO = mat("R_Piso", (0.72, 0.65, 0.55), 0.0, 0.18)
M_MURO = mat("R_Muro", (0.86, 0.82, 0.76), 0.0, 0.85)
M_TECHO = mat("R_Techo", (0.88, 0.85, 0.80), 0.0, 0.9)
M_HORM = mat("R_Hormigon", (0.55, 0.53, 0.50), 0.0, 0.8)
M_MADERA = mat("R_Madera", (0.45, 0.28, 0.14), 0.0, 0.55)
M_NEGRO = mat("R_Negro", (0.05, 0.05, 0.055), 0.2, 0.35)
M_ACERO = mat("R_Acero", (0.60, 0.61, 0.62), 1.0, 0.25)
M_GRANITO = mat("R_Granito", (0.04, 0.04, 0.045), 0.0, 0.18)
M_VIDRIO = mat("R_Vidrio", (0.55, 0.62, 0.62), 0.0, 0.05)
M_LINO = mat("R_Lino", (0.80, 0.76, 0.68), 0.0, 0.9)


def pintar(prefijos, material):
    n = 0
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        bajo = o.name.lower()
        if any(bajo.startswith(p) or p in bajo for p in prefijos):
            o.data.materials.clear()
            o.data.materials.append(material)
            n += 1
    return n


print("piso:", pintar(["piso_"], M_PISO))
print("muros:", pintar(["muro_"], M_MURO))
print("techos:", pintar(["cielorraso_"], M_TECHO))
print("columnas:", pintar(["columna_"], M_HORM))
print("muebles roble:", pintar(["boiserie", "alacenas", "mesada_fondo"], M_MADERA))
print("vidrio:", pintar(["baranda_vidrio", "vidrio_living", "vidrio_comedor",
                         "puerta_vidrio"], M_VIDRIO))
print("cortinas:", pintar(["cortina"], M_LINO))


# ---------------------------------------------------------------- la parrilla
def caja(nombre, centro, tamanio, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=centro)
    ob = bpy.context.active_object
    ob.name = nombre
    ob.scale = tamanio
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(material)
    return ob


X_CARA, ANCHO = -1.80, 1.40
Z_BASE, Z_TOPE = 0.72, 1.72
Y_MEDIO, ESP = -1.20, 0.05
y0, y1 = Y_MEDIO - ANCHO / 2.0, Y_MEDIO + ANCHO / 2.0

caja("P_Marco_Sup", (X_CARA - ESP / 2, Y_MEDIO, Z_TOPE + 0.06), (ESP, ANCHO + 0.12, 0.12), M_ACERO)
caja("P_Marco_Inf", (X_CARA - ESP / 2, Y_MEDIO, Z_BASE - 0.06), (ESP, ANCHO + 0.12, 0.12), M_ACERO)
caja("P_Marco_Izq", (X_CARA - ESP / 2, y0 - 0.06, (Z_BASE + Z_TOPE) / 2), (ESP, 0.12, Z_TOPE - Z_BASE), M_ACERO)
caja("P_Marco_Der", (X_CARA - ESP / 2, y1 + 0.06, (Z_BASE + Z_TOPE) / 2), (ESP, 0.12, Z_TOPE - Z_BASE), M_ACERO)
caja("P_Fondo", (X_CARA + 0.34, Y_MEDIO, (Z_BASE + Z_TOPE) / 2), (0.06, ANCHO, Z_TOPE - Z_BASE), M_NEGRO)
for i in range(9):
    y = y0 + 0.10 + i * (ANCHO - 0.20) / 8.0
    caja("P_Varilla_%d" % i, (X_CARA + 0.16, y, Z_BASE + 0.16), (0.34, 0.016, 0.016), M_ACERO)
caja("P_Bandeja", (X_CARA + 0.16, Y_MEDIO, Z_BASE + 0.04), (0.36, ANCHO - 0.04, 0.05), M_ACERO)
caja("P_Repisa", (X_CARA - 0.10, Y_MEDIO, Z_TOPE + 0.16), (0.30, ANCHO + 0.10, 0.04), M_ACERO)
caja("P_Cara_Sup", (X_CARA - ESP / 2, Y_MEDIO, Z_TOPE + 0.55), (ESP, ANCHO + 0.12, 0.74), M_ACERO)
caja("P_Cara_Inf", (X_CARA - ESP / 2, Y_MEDIO, Z_BASE - 0.36), (ESP, ANCHO + 0.12, 0.60), M_ACERO)

for nombre in ("Mesada_Granito_Parrilla", "Barra_Exterior_Balcon"):
    o = bpy.data.objects.get(nombre)
    if o:
        o.data.materials.clear()
        o.data.materials.append(M_GRANITO if "Granito" in nombre else M_MADERA)


# ---------------------------------------------------------------- luz
sol = bpy.data.objects.new("Sol_Golden", bpy.data.lights.new("Sol_Golden", 'SUN'))
escena.collection.objects.link(sol)
sol.data.energy = 3.6
sol.data.color = (1.0, 0.64, 0.38)
sol.data.angle = math.radians(2.5)
sol.rotation_euler = Vector((1.0, 0.22, -0.14)).to_track_quat('-Z', 'Y').to_euler()

area = bpy.data.objects.new("Relleno", bpy.data.lights.new("Relleno", 'AREA'))
escena.collection.objects.link(area)
area.data.energy = 90.0
area.data.size = 9.0
area.data.color = (1.0, 0.84, 0.70)
area.location = (-7.0, -3.4, 2.9)
area.rotation_euler = (math.radians(65), 0.0, 0.0)

mundo = bpy.data.worlds.new("Mundo_Balcon")
escena.world = mundo
mundo.use_nodes = True
f = mundo.node_tree.nodes.get("Background")
f.inputs[0].default_value = (0.72, 0.55, 0.40, 1.0)
f.inputs[1].default_value = 0.6


# ---------------------------------------------------------------- camara
datos = bpy.data.cameras.new("Cam_Final")
datos.lens = 24.0
cam = bpy.data.objects.new("Cam_Final", datos)
escena.collection.objects.link(cam)
loc = Vector((-12.40, -1.45, 1.60))
objetivo = Vector((-2.10, -1.10, 1.22))
cam.location = loc
cam.rotation_euler = (objetivo - loc).to_track_quat('-Z', 'Y').to_euler()
escena.camera = cam


# ---------------------------------------------------------------- render
escena.render.engine = 'BLENDER_EEVEE_NEXT'
escena.render.resolution_x = 1280
escena.render.resolution_y = 720
escena.render.image_settings.file_format = 'PNG'
escena.use_nodes = False
try:
    escena.eevee.taa_render_samples = 64
except Exception:
    pass
try:
    escena.eevee.use_raytracing = False
except Exception:
    pass

escena.render.filepath = STILLS + r"\balcon_render_v2.png"
bpy.ops.render.render(write_still=True)
print("listo ->", escena.render.filepath)
