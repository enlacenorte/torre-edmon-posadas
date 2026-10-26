import bpy
import math
from mathutils import Vector

STILLS = r"D:\Proyecto Deepseek Torre Edmon\web\stills"
escena = bpy.context.scene


# ---------------------------------------------------------------- materiales
def mat(nombre, color, metalico=0.0, rugosidad=0.6, alpha=1.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        b.inputs["Metallic"].default_value = metalico
        b.inputs["Roughness"].default_value = rugosidad
        if alpha < 1.0:
            b.inputs["Alpha"].default_value = alpha
            m.blend_method = 'BLEND'
            m.show_transparent_back = False
    return m


M_PISO = mat("R2_Piso", (0.70, 0.63, 0.53), 0.0, 0.16)
M_MURO = mat("R2_Muro", (0.86, 0.82, 0.76), 0.0, 0.85)
M_TECHO = mat("R2_Techo", (0.88, 0.85, 0.80), 0.0, 0.9)
M_HORM = mat("R2_Hormigon", (0.55, 0.53, 0.50), 0.0, 0.8)
M_MADERA = mat("R2_Madera", (0.42, 0.26, 0.13), 0.0, 0.55)
M_NEGRO = mat("R2_Negro", (0.05, 0.05, 0.055), 0.2, 0.35)
M_ACERO = mat("R2_Acero", (0.60, 0.61, 0.62), 1.0, 0.25)
M_GRANITO = mat("R2_Granito", (0.04, 0.04, 0.045), 0.0, 0.18)
M_VIDRIO = mat("R2_Vidrio", (0.75, 0.82, 0.82), 0.0, 0.03, alpha=0.13)
M_LINO = mat("R2_Lino", (0.80, 0.76, 0.68), 0.0, 0.9)
M_AGUA = mat("R2_Agua", (0.16, 0.18, 0.19), 0.0, 0.12)
M_BANCA = mat("R2_Banca", (0.22, 0.24, 0.20), 0.0, 0.9)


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
print("vidrio:", pintar(["baranda_vidrio", "vidrio_living", "vidrio_comedor",
                         "puerta_vidrio"], M_VIDRIO))


# ---------------------------------------------------------------- parrilla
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

for nombre, material in (("Mesada_Granito_Parrilla", M_GRANITO),
                         ("Barra_Exterior_Balcon", M_MADERA)):
    o = bpy.data.objects.get(nombre)
    if o:
        o.data.materials.clear()
        o.data.materials.append(material)


# ---------------------------------------------------------------- exterior
# 10 pisos mas abajo (altura base ~30 m): agua y otra orilla
caja("EXT_Agua", (0.0, -900.0, -33.0), (2400.0, 1700.0, 0.2), M_AGUA)
caja("EXT_Otra_Orilla", (0.0, -1750.0, -32.0), (2400.0, 120.0, 24.0), M_BANCA)


# ---------------------------------------------------------------- cielo
mundo = bpy.data.worlds.new("Mundo_Cielo")
escena.world = mundo
mundo.use_nodes = True
nt = mundo.node_tree
nt.nodes.clear()
salida = nt.nodes.new("ShaderNodeOutputWorld")
fondo = nt.nodes.new("ShaderNodeBackground")
cielo = nt.nodes.new("ShaderNodeTexSky")
cielo.sky_type = 'NISHITA'
cielo.sun_elevation = math.radians(7.0)
cielo.sun_rotation = math.radians(250.0)
cielo.sun_intensity = 0.35
fondo.inputs[1].default_value = 0.55
nt.links.new(cielo.outputs[0], fondo.inputs[0])
nt.links.new(fondo.outputs[0], salida.inputs[0])


# ---------------------------------------------------------------- luz
sol = bpy.data.objects.new("Sol_Golden", bpy.data.lights.new("Sol_Golden", 'SUN'))
escena.collection.objects.link(sol)
sol.data.energy = 4.2
sol.data.color = (1.0, 0.62, 0.36)
sol.data.angle = math.radians(2.5)
sol.rotation_euler = Vector((1.0, 0.22, -0.13)).to_track_quat('-Z', 'Y').to_euler()

area = bpy.data.objects.new("Relleno", bpy.data.lights.new("Relleno", 'AREA'))
escena.collection.objects.link(area)
area.data.energy = 110.0
area.data.size = 9.0
area.data.color = (1.0, 0.85, 0.72)
area.location = (-7.0, -3.2, 2.9)
area.rotation_euler = (math.radians(65), 0.0, 0.0)


# ---------------------------------------------------------------- camara
datos = bpy.data.cameras.new("Cam_V3")
datos.lens = 24.0
datos.clip_end = 5000.0
cam = bpy.data.objects.new("Cam_V3", datos)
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

escena.render.filepath = STILLS + r"\balcon_render_v3.png"
bpy.ops.render.render(write_still=True)
print("listo ->", escena.render.filepath)
