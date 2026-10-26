# -*- coding: utf-8 -*-
import os
import sys
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Proyecto Antigravity Edmon")
REC = ROOT / "Recursos"
PASSES_DIR = REC / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"
ART_DIR = Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
OUT_DIR = ROOT / "Resultados imagenes y videos"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"

BL_SCRIPT = REC / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "scripts" / "_bl_34_cocina_exacta.py"

BL_SCRIPT.write_text(r'''# -*- coding: utf-8 -*-
import bpy
import math
from pathlib import Path
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def make_mat(name, rgba, metallic=0.0, rough=0.4, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = rgba
    if alpha < 1.0:
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emit > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = emit
    return m

M_PARED      = make_mat("Pared_Calida",       (0.91, 0.86, 0.80, 1.0), 0.0, 0.65, emit=0.18)
M_TECHO      = make_mat("Techo_Blanco",       (0.95, 0.94, 0.92, 1.0), 0.0, 0.70, emit=0.85)
M_PISO_MAD   = make_mat("Piso_Madera_Comedor",(0.62, 0.42, 0.26, 1.0), 0.0, 0.38, emit=0.10)
M_PISO_PORC  = make_mat("Piso_Porc_Cocina",   (0.88, 0.85, 0.80, 1.0), 0.0, 0.25, emit=0.15)
M_CALACATTA  = make_mat("Marmol_Calacatta",   (0.94, 0.93, 0.90, 1.0), 0.0, 0.18, emit=0.22)
M_LISTONES   = make_mat("Listones_Madera",    (0.55, 0.35, 0.20, 1.0), 0.0, 0.42, emit=0.12)
M_BAJOMESADA = make_mat("BajoMesada_Claro",   (0.86, 0.82, 0.76, 1.0), 0.0, 0.35, emit=0.18)
M_INOX       = make_mat("Acero_Inoxidable",   (0.52, 0.54, 0.56, 1.0), 0.85, 0.22, emit=0.10)
M_VIDRIO_NEG = make_mat("Horno_Vidrio_Negro", (0.06, 0.06, 0.07, 1.0), 0.20, 0.10)
M_PUERTA_LAV = make_mat("Puerta_Lavadero",    (0.93, 0.90, 0.85, 1.0), 0.0, 0.45, emit=0.20)
M_MARCO_ALU  = make_mat("Carpinteria_Alu",    (0.45, 0.43, 0.40, 1.0), 0.60, 0.30, emit=0.10)
M_VIDRIO_EXT = make_mat("Vidrio_Balcon",      (0.78, 0.88, 0.95, 0.12), 0.0, 0.05, alpha=0.12)
M_LADRILLO   = make_mat("Ladrillo_Visto",     (0.52, 0.32, 0.25, 1.0), 0.0, 0.65, emit=0.15)
M_PARRILLA   = make_mat("Parrilla_Grafito",   (0.32, 0.32, 0.34, 1.0), 0.2, 0.50, emit=0.18)
M_BANQUETA   = make_mat("Banqueta_Gris",      (0.55, 0.54, 0.52, 1.0), 0.0, 0.55, emit=0.12)
M_LUZ_LED    = make_mat("Luz_Lineal",         (1.00, 0.96, 0.88, 1.0), 0.0, 0.10, emit=2.50)

def box(name, x0, x1, y0, y1, z0, z1, mat):
    cx, cy, cz = 0.5*(x0+x1), 0.5*(y0+y1), 0.5*(z0+z1)
    sx, sy, sz = abs(x1-x0), abs(y1-y0), abs(z1-z0)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx, sy, sz)
    if ob.data.materials:
        ob.data.materials[0] = mat
    else:
        ob.data.materials.append(mat)
    return ob

# Coordenadas locales exactas de la Cocina de la Unidad 10 A (mirando de Comedor X=0..3.39 hacia Muro Fondo Y=4.09):
# Eje X: de izquierda (Muro Sur/Interior con Puerta Lavadero + Heladera + Columna Horno: X = 0.00)
#        a derecha (Cerramiento Norte con Salida Independiente al Balcón y Parrilla: X = 3.39 m)
# Eje Y: desde el Comedor (Y = -2.50..0.00), pasando por la Barra Desayunadora (Y = 0.00..0.90)
#        hasta el Muro de Fondo con Mesada en L, Bacha, Anafe y Campana (Y = 4.09 m)
# Eje Z: Piso = 0.00 m, Cielorraso = 2.65 m

# 1. Pisos y Cielorraso
box("Piso_Madera_Comedor", -0.50, 3.60, -3.00, 0.15, -0.05, 0.00, M_PISO_MAD)
box("Piso_Porcelanato_Cocina", 0.00, 3.39, 0.15, 4.09, -0.05, 0.00, M_PISO_PORC)
box("Piso_Balcon_Exterior", 2.20, 5.20, -1.50, 4.09, -0.06, -0.01, M_PISO_PORC)
box("Cielorraso_Cocina", -0.50, 5.00, -3.00, 4.20, 2.65, 2.75, M_TECHO)

# 2. Muro Izquierdo (X = 0.00): Mocheta Toilette + PUERTA ACCESO AL LAVADERO + NICHO HELADERA + COLUMNA HORNO EMPOTRADO
box("Mocheta_Izq_Comedor", -0.60, 0.00, -1.20, 0.15, 0.00, 2.65, M_PARED)
box("Muro_Izq_Cocina_Base", -0.15, 0.00, 0.15, 4.09, 0.00, 2.65, M_PARED)

# Puerta de Acceso al Lavadero Independiente (Y = 0.95 .. 1.78 m, Z = 0.00 .. 2.10 m) enrasada en pared izquierda:
box("Marco_Puerta_Lavadero", -0.01, 0.02, 0.95, 1.78, 0.00, 2.12, M_MARCO_ALU)
box("Hoja_Puerta_Lavadero",  0.00, 0.03, 0.97, 1.76, 0.00, 2.10, M_PUERTA_LAV)
box("Picaporte_Lavadero",    0.03, 0.06, 1.68, 1.72, 1.00, 1.04, M_INOX)

# Volumen de Heladera Empotrada (HE: Y = 1.95 .. 2.80 m) + Columna de Horno y Microondas Empotrados (Y = 2.80 .. 3.45 m)
box("Mueble_Nicho_Heladera_Horno", 0.00, 0.68, 1.90, 3.47, 0.00, 2.40, M_BAJOMESADA)
box("Heladera_Inox_Inf", 0.02, 0.72, 1.95, 2.78, 0.05, 1.15, M_INOX)
box("Heladera_Inox_Sup", 0.02, 0.72, 1.95, 2.78, 1.17, 1.95, M_INOX)
# Columna de Horno Empotrado (Z = 0.72..1.32) + Microondas Empotrado (Z = 1.36..1.76):
box("Horno_Empotrado_Marco",  0.02, 0.69, 2.82, 3.42, 0.72, 1.32, M_INOX)
box("Horno_Empotrado_Vidrio", 0.68, 0.70, 2.86, 3.38, 0.76, 1.26, M_VIDRIO_NEG)
box("Horno_Manija_Inox",      0.70, 0.72, 2.90, 3.34, 1.22, 1.25, M_INOX)
box("Microondas_Empotrado",   0.02, 0.69, 2.82, 3.42, 1.36, 1.78, M_INOX)
box("Microondas_Vidrio",      0.68, 0.70, 2.86, 3.38, 1.40, 1.72, M_VIDRIO_NEG)

# 3. Barra / Península Desayunadora Calacatta (X = 0.00 .. 2.25 m, Y = 0.00 .. 0.88 m)
box("Barra_Frente_Listones_Madera", 0.05, 2.17, 0.05, 0.78, 0.00, 0.96, M_LISTONES)
box("Barra_Tapa_Calacatta",        -0.02, 2.25, -0.05, 0.88, 0.96, 1.03, M_CALACATTA)
box("Barra_Cascada_Calacatta",      2.17, 2.25, -0.05, 0.88, 0.00, 0.96, M_CALACATTA)
# 2 Banquetas altas frente a la barra:
for bx in (0.65, 1.55):
    box(f"Banqueta_Asiento_{bx}", bx-0.22, bx+0.22, -0.42, -0.05, 0.68, 0.74, M_BANQUETA)
    box(f"Banqueta_Respaldo_{bx}",bx-0.22, bx+0.22, -0.46, -0.38, 0.74, 0.94, M_BANQUETA)
    box(f"Banqueta_Patas_{bx}",   bx-0.18, bx+0.18, -0.38, -0.10, 0.00, 0.68, M_LISTONES)
# Luminaria lineal suspendida sobre la barra:
box("Luminaria_Lineal_Barra", 0.35, 1.95, 0.30, 0.45, 2.02, 2.10, M_LUZ_LED)
box("Cable_Lum_1", 0.45, 0.47, 0.37, 0.39, 2.10, 2.65, M_VIDRIO_NEG)
box("Cable_Lum_2", 1.85, 1.87, 0.37, 0.39, 2.10, 2.65, M_VIDRIO_NEG)

# 4. Muro de Fondo (Y = 4.09 m) revestido de piso a techo en Mármol Calacatta + Mesada en L + Bacha + Anafe + Campana Inox
box("Muro_Fondo_Revestimiento_Calacatta", 0.00, 3.39, 4.02, 4.09, 0.00, 2.65, M_CALACATTA)
box("BajoMesada_Fondo", 0.00, 2.80, 3.42, 4.02, 0.00, 0.86, M_BAJOMESADA)
box("Mesada_Fondo_Calacatta", 0.00, 2.82, 3.40, 4.02, 0.86, 0.90, M_CALACATTA)
# Bacha doble central (X = 1.05 .. 1.65) + Grifería:
box("Bacha_Doble_Inox", 1.05, 1.65, 3.52, 3.90, 0.84, 0.905, M_INOX)
box("Griferia_Cocina",  1.33, 1.37, 3.90, 3.95, 0.90, 1.18, M_INOX)
# Anafe de 4 hornallas en mesada de fondo (X = 1.95 .. 2.55) + Campana Extractora de Acero Inoxidable arriba:
box("Anafe_4_Hornallas", 1.95, 2.55, 3.52, 3.92, 0.89, 0.915, M_VIDRIO_NEG)
box("Campana_Base_Inox", 1.90, 2.60, 3.48, 4.02, 1.62, 1.68, M_INOX)
box("Campana_Ducto_Inox",2.12, 2.38, 3.68, 4.02, 1.68, 2.65, M_INOX)

# Retorno en L de la mesada sobre el lado derecho (X = 2.75 .. 3.39, Y = 1.85 .. 4.02) + Paño Ladrillo Visto:
box("BajoMesada_Derecha_L", 2.75, 3.39, 1.85, 4.02, 0.00, 0.86, M_BAJOMESADA)
box("Mesada_Derecha_L_Calacatta", 2.73, 3.39, 1.83, 4.02, 0.86, 0.90, M_CALACATTA)
box("Pano_Ladrillo_Visto_Der", 3.32, 3.40, 2.25, 4.02, 0.90, 2.65, M_LADRILLO)
box("Muro_Mocheta_Der_Media",  3.32, 3.40, 1.65, 2.25, 0.00, 2.65, M_PARED)

# 5. SALIDA INDEPENDIENTE DESDE LA COCINA HACIA EL BALCÓN (X = 3.35 m, Y = -0.10 .. 1.65 m)
#    Separada del ventanal del Comedor por el machón estructural en Y = -0.55 .. -0.05 m:
box("Machon_Divisorio_Comedor_Cocina", 3.25, 3.55, -0.55, -0.05, 0.00, 2.65, M_PARED)
box("Marco_Sup_Salida_Balcon_Cocina",  3.33, 3.42, -0.05, 1.65, 2.45, 2.65, M_MARCO_ALU)
box("Marco_Vertical_Puerta_Cocina_1",  3.33, 3.42, -0.05, 0.01, 0.00, 2.46, M_MARCO_ALU)
box("Marco_Vertical_Puerta_Cocina_2",  3.33, 3.42, 0.82,  0.88, 0.00, 2.46, M_MARCO_ALU)
box("Marco_Vertical_Puerta_Cocina_3",  3.33, 3.42, 1.60,  1.66, 0.00, 2.46, M_MARCO_ALU)
# Dejamos abierta la hoja corrediza de la cocina para ver nítidamente la Parrilla en el balcón:
box("Vidrio_Pano_Fijo_Cocina",         3.36, 3.39, 0.88,  1.60, 0.02, 2.45, M_VIDRIO_EXT)

# 6. SECTOR DE PARRILLA Y MESADA DE ASADOR EN EL BALCÓN (X = 3.95 .. 4.75 m, Y = -0.10 .. 2.15 m)
#    Visible directamente a través de la Salida Independiente de la Cocina al Balcón!
box("Parrilla_Muro_Fondo_Balcon",    4.65, 4.80, -0.20, 2.30, 0.00, 2.65, M_PARED)
box("Parrilla_Volumen_Grafito_Bajo", 3.95, 4.65, 0.05, 2.15, 0.00, 0.88, M_PARRILLA)
box("Parrilla_Mesada_Apoyo",         3.93, 4.65, 0.05, 0.85, 0.88, 0.93, M_CALACATTA)
box("Parrilla_Boca_Negra",           3.98, 4.62, 0.88, 1.98, 0.92, 1.58, M_VIDRIO_NEG)
box("Parrilla_Tapa_Guillotina_Inox", 3.94, 4.00, 0.88, 1.98, 1.25, 1.62, M_INOX)
box("Parrilla_Campana_Superior",     3.95, 4.65, 0.85, 2.15, 1.62, 2.65, M_PARRILLA)

# Iluminación interior y exterior (Balcón soleado):
bpy.ops.object.light_add(type='AREA', location=(1.40, 1.80, 2.55))
l1 = bpy.context.active_object
l1.data.energy = 180.0
l1.data.size = 2.5

bpy.ops.object.light_add(type='AREA', location=(1.15, -0.80, 2.55))
l2 = bpy.context.active_object
l2.data.energy = 140.0
l2.data.size = 2.2

bpy.ops.object.light_add(type='AREA', location=(4.40, 0.80, 2.40))
l3 = bpy.context.active_object
l3.data.energy = 320.0
l3.data.size = 2.0

# Cámara exacta equivalente a INT-G de Estudio Kuri (mirando desde el Comedor hacia la Barra Calacatta,
# viendo a la izquierda la Puerta al Lavadero + Heladera + Columna de Horno Empotrado,
# al fondo la Mesada con Bacha + Anafe + Campana Inox sobre pared de mármol,
# y a la derecha el paso a la cocina con la Salida Independiente al Balcón y la Parrilla afuera):
cd = bpy.data.cameras.new("CAM_COCINA_EXACTA_V3")
cd.lens = 21.0
cd.sensor_width = 36.0
cd.shift_y = -0.01
ob_cam = bpy.data.objects.new("CAM_COCINA_EXACTA_V3", cd)
sc.collection.objects.link(ob_cam)
ob_cam.location = Vector((1.48, -2.05, 1.38))
ob_cam.rotation_mode = 'XYZ'
ob_cam.rotation_euler = (math.radians(90.0), 0.0, math.radians(-3.0))
sc.camera = ob_cam

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_shadows = True
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sc.display.render_aa = '8'
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'
out_png = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_maestros_3d\P10_COCINA_ISLA_CALACATTA_v3_geom.png"
sc.render.filepath = out_png
bpy.ops.render.render(write_still=True)
print("OK_RENDER_3D_COCINA_V3:", out_png)
''', encoding="utf-8")

res = subprocess.run([BLENDER_EXE, "-b", "--factory-startup", "--python", str(BL_SCRIPT)], capture_output=True, text=True)
print(res.stdout[-500:])
if res.returncode != 0:
    print("ERR:", res.stderr[-500:])
    sys.exit(1)

p_v3 = PASSES_DIR / "P10_COCINA_ISLA_CALACATTA_v3_geom.png"
im_v3 = Image.open(p_v3).convert("RGB")
im_v3.thumbnail((720, 405), Image.Resampling.LANCZOS)
im_v3.save(ART_DIR / "prev_P10_COCINA_v3_geom.jpg", "JPEG", quality=75)
print("Saved preview v3:", (ART_DIR / "prev_P10_COCINA_v3_geom.jpg").stat().st_size)
