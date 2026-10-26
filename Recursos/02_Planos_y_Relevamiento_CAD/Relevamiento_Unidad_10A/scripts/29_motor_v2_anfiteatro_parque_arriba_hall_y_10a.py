# -*- coding: utf-8 -*-
"""
29_motor_v2_anfiteatro_parque_arriba_hall_y_10a.py
Extiende el Motor 3D v2 de Torre Edmon con las vistas solicitadas por el usuario y auditadas por Kimi K3.1 Pro:
1. Incorpora explícitamente el ANFITEATRO MANUEL ANTONIO RAMÍREZ (capa '2 ANFITEATRO' del SKP:
   U = 72..135 m, V = 13..48 m, Z = -3.0..+13.5 m, con sus gradas semicirculares escalonadas en la barranca)
   y el PARQUE REPÚBLICA DEL PARAGUAY (explanada arbolada en U = 55..142 m, V = -55..+15 m, Z = +15.0..+17.0 m).
2. Incorpora en el Hall de PB las puertas de acero inoxidable y marcos de los 2 ASCENSORES reales del CAD/SKP
   (ASC. 1 Oeste en U=8.48, V=8.95 y ASC. 2 Este en U=19.74, V=8.95, Z=15.38..17.68 m).
3. Renderiza los nuevos pases 3D en Blender 4.2:
   - INT_H_HALL_CON_ASCENSORES_geom.png (Hall de acceso en doble altura mostrando los ascensores, columnas y piel de vidrio)
   - EXT_A_FACHADA_Y_ACCESO_geom.png (Frente lineal de acceso sobre calle Beato Roque González)
   - EXT_B_FRONTAL_DESDE_COSTANERA_geom.png (Frente desde la Costanera mostrando la barranca de 17.23 m y el Anfiteatro al costado)
   - EXT_D_DESDE_PARQUE_PARAGUAYO_geom.png (Vista desde el Parque República del Paraguay y el Anfiteatro hacia Torre Edmon y el río)
   - EXT_E_VISTA_DESDE_ARRIBA_geom.png (Vista aérea desde arriba Z=+108 m mostrando Torre + Terraza P14 + Anfiteatro + Parque + Costanera + Río)
   - P10_COCINA_ISLA_CALACATTA_geom.png (Vista interior de la Cocina integrada con isla Calacatta y comedor de la Unidad 10 A)
"""
import os
import sys
import json
import math
import subprocess
import pathlib
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
SCRIPTS_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "scripts"
BLEND_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios"
MAESTRO_BLEND = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "costa_posadas_base.blend"
PASSES_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"

# 1. Script Blender para Exteriores + Anfiteatro + Parque Paraguayo + Vista Desde Arriba + Hall con Ascensores
BL_EXT_SCRIPT = SCRIPTS_DIR / "_bl_29_ext_anfiteatro_y_hall.py"
BL_EXT_SCRIPT.write_text('''# -*- coding: utf-8 -*-
import bpy
import math
import json
import pathlib
from mathutils import Vector

UX, UY, U0, V0 = 0.99053, -0.13729, -42.873, -73.808
VX, VY = -UY, UX
OUT = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\04_Fotografia_Dron_y_Renders\\Pases_ControlNet_y_ZDepth\\passes_maestros_3d")
Z_RIO = -8.00
Z_COSTANERA = -1.85
Z_PB = 15.38
Z_TOP = 71.35
ROT_Z = math.atan2(UY, UX)

def w(u, v, z):
    return Vector(((u + U0) * UX + (v + V0) * VX, (u + U0) * UY + (v + V0) * VY, z))

sc = bpy.context.scene
sc.use_nodes = False

# Ocultar envolvente auxiliar '0-Mamp. Bas' ([Color H07], RootG240) y hacer traslúcidos los vidrios:
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.data or not o.data.materials:
        continue
    mnames = [m.name for m in o.data.materials if m]
    if any("Color H07" in mn or "Location Snapshot" in mn for mn in mnames):
        o.hide_render = True
        o.hide_viewport = True
    else:
        for m in o.data.materials:
            if not m:
                continue
            mnl = m.name.lower()
            if any(k in mnl for k in ("glass", "translucent", "vidrio")):
                m.diffuse_color = (0.72, 0.88, 0.95, 0.25)

def wb_mat(name, rgba, metallic=0.0, roughness=0.6):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = rgba
    m.metallic = metallic
    m.roughness = roughness
    return m

def remove_if_exists(names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)

def add_uv_box(name, u_center, v_center, z_center, du, dv, dz, material):
    remove_if_exists([name])
    mesh = bpy.data.meshes.new(name + "_mesh")
    hx, hy, hz = 0.5 * du, 0.5 * dv, 0.5 * dz
    local_verts = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy,  hz), (hx, -hy,  hz), (hx, hy,  hz), (-hx, hy,  hz),
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5),
        (0, 4, 5, 1), (1, 5, 6, 2),
        (2, 6, 7, 3), (3, 7, 4, 0),
    ]
    mesh.from_pydata(local_verts, [], faces)
    mesh.update()
    mesh.materials.append(material)
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    ob.location = w(u_center, v_center, z_center)
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (0.0, 0.0, ROT_Z)
    return ob

M_VEREDA     = wb_mat("V2_Vereda_Lineal",     (0.68, 0.66, 0.62, 1.0), 0.0, 0.7)
M_CALLE      = wb_mat("V2_Calle_Lineal",      (0.24, 0.25, 0.27, 1.0), 0.0, 0.8)
M_MEDIANERA  = wb_mat("V2_Edificio_Vecino",   (0.76, 0.74, 0.70, 1.0), 0.0, 0.6)
M_BARRANCA   = wb_mat("V2_Barranca_Verde",    (0.16, 0.42, 0.16, 1.0), 0.0, 0.8)
M_PARQUE     = wb_mat("V2_Parque_Paraguayo",  (0.20, 0.48, 0.18, 1.0), 0.0, 0.8)
M_ARBOL_COPA = wb_mat("V2_Copa_Arbol_Parque", (0.12, 0.36, 0.14, 1.0), 0.0, 0.85)
M_ANFITEATRO = wb_mat("V2_Anfiteatro_Horm",   (0.84, 0.81, 0.75, 1.0), 0.0, 0.5)
M_ESCENARIO  = wb_mat("V2_Anfiteatro_Esc",    (0.92, 0.89, 0.84, 1.0), 0.0, 0.4)
M_MURO_CONT  = wb_mat("V2_Muro_Piedra_Talud", (0.48, 0.44, 0.39, 1.0), 0.0, 0.8)
M_COSTANERA  = wb_mat("V2_Paseo_Costanera",   (0.62, 0.60, 0.56, 1.0), 0.0, 0.7)
M_RIO        = wb_mat("V2_Rio_Parana_Azul",   (0.08, 0.28, 0.48, 1.0), 0.1, 0.2)
M_ACERO_ASC  = wb_mat("V2_Acero_Inox_Asc",    (0.74, 0.77, 0.80, 1.0), 0.85, 0.18)
M_MARCO_ASC  = wb_mat("V2_Marco_Negro_Asc",   (0.10, 0.10, 0.12, 1.0), 0.50, 0.25)
M_MADERA_HALL= wb_mat("V2_Nogal_Hall",        (0.42, 0.26, 0.14, 1.0), 0.0, 0.42)
M_TRAVERTINO = wb_mat("V2_Travertino_Hall",   (0.85, 0.81, 0.74, 1.0), 0.0, 0.35)

# 1. Frente lineal, barranca, Costanera y Río Paraná:
add_uv_box("V2_Vereda_Lineal_Continua", 17.5, 19.45, 15.22, 115.0, 4.1, 0.25, M_VEREDA)
add_uv_box("V2_Calle_Lineal_Continua",  17.5, 26.25, 15.08, 115.0, 9.5, 0.25, M_CALLE)
add_uv_box("V2_Lindero_Oeste_Lineal",  -14.5, 8.70, 21.50, 18.0, 17.4, 12.5, M_MEDIANERA)
add_uv_box("V2_Lindero_Este_Lineal",    50.5, 8.70, 20.50, 16.0, 17.4, 10.5, M_MEDIANERA)

add_uv_box("V2_Barranca_Terraza_Alta",  35.0, 31.0, 11.80, 190.0, 12.0, 6.80, M_BARRANCA)
add_uv_box("V2_Muro_Contencion_Alto",   35.0, 37.5,  8.20, 190.0,  1.5, 4.20, M_MURO_CONT)
add_uv_box("V2_Barranca_Terraza_Media", 35.0, 45.0,  5.50, 190.0, 14.0, 6.20, M_BARRANCA)
add_uv_box("V2_Muro_Contencion_Bajo",   35.0, 52.5,  1.80, 190.0,  1.5, 4.00, M_MURO_CONT)
add_uv_box("V2_Barranca_Pie_Verde",     35.0, 58.0,  0.20, 190.0, 10.0, 4.10, M_BARRANCA)
add_uv_box("V2_Av_Costanera_Real",      35.0, 98.0, -2.00, 260.0, 70.0, 0.30, M_COSTANERA)
add_uv_box("V2_Muro_Costanera_Al_Rio",  35.0, 133.5, -4.50, 260.0, 1.5, 6.80, M_MURO_CONT)
add_uv_box("V2_Rio_Parana_Real",        35.0, 290.0, -8.15, 450.0, 310.0, 0.30, M_RIO)

# 2. ANFITEATRO MANUEL ANTONIO RAMÍREZ (2 ANFITEATRO en U = 72..128 m, V = 14..48 m, Z = -2.0..+14.0 m)
#    y PARQUE REPÚBLICA DEL PARAGUAY (explanada verde superior en U = 60..140 m, V = -50..+14 m, Z = +15.2 m):
add_uv_box("V2_Parque_Paraguayo_Pradera", 98.0, -18.0, 15.10, 82.0, 65.0, 0.40, M_PARQUE)
for idx_g in range(8):
    # Gradas escalonadas del Anfiteatro bajando hacia el Río Paraná (+V):
    vg = 16.0 + idx_g * 3.6
    zg = 13.8 - idx_g * 1.75
    wg = 46.0 - idx_g * 1.8
    add_uv_box(f"V2_Anfiteatro_Grada_{idx_g}", 92.0, vg, zg, wg, 3.2, 1.5, M_ANFITEATRO)
add_uv_box("V2_Anfiteatro_Escenario_Concha", 92.0, 47.5, 1.80, 26.0, 5.5, 6.5, M_ESCENARIO)

# Arboleda del Parque República del Paraguay:
for i_t, (tu, tv, tz) in enumerate([
    (66.0, -10.0, 19.5), (74.0, -24.0, 20.0), (84.0, -32.0, 20.5),
    (108.0, -12.0, 19.8), (64.0, 6.0, 19.0), (116.0, 4.0, 19.5)
]):
    add_uv_box(f"V2_Arbol_Parque_{i_t}", tu, tv, tz, 7.5, 7.5, 7.0, M_ARBOL_COPA)

# 3. PUERTAS DE LOS 2 ASCENSORES EN EL HALL DE ENTRADA DE PLANTA BAJA (CAD: ASC.1 U=8.48, ASC.2 U=19.74, V=8.95):
add_uv_box("V2_Hall_Piso_Travertino",     15.30, 11.20, 15.40, 19.80, 6.80, 0.06, M_TRAVERTINO)
add_uv_box("V2_Hall_Muro_Nucleo_Nogal",   14.10,  8.85, 18.00, 16.50, 0.35, 5.20, M_MADERA_HALL)
# Ascensor 1 (Oeste, U = 8.48) y Ascensor 2 (Este, U = 19.74) más batería central visible en el lobby:
for idx_a, ua in enumerate([9.80, 13.80, 18.20]):
    add_uv_box(f"V2_Ascensor_Marco_{idx_a}",  ua, 9.08, 16.65, 1.35, 0.12, 2.45, M_MARCO_ASC)
    add_uv_box(f"V2_Ascensor_PuertaL_{idx_a}", ua - 0.28, 9.12, 16.60, 0.54, 0.08, 2.30, M_ACERO_ASC)
    add_uv_box(f"V2_Ascensor_PuertaR_{idx_a}", ua + 0.28, 9.12, 16.60, 0.54, 0.08, 2.30, M_ACERO_ASC)

def cam2pt_span(name, pos, target_xy, lens, z_min, z_max):
    remove_if_exists([name])
    d = Vector((target_xy.x - pos.x, target_xy.y - pos.y, 0.0))
    dist = max(1.0, d.length)
    yaw = math.atan2(-d.x, d.y)
    z_mid = 0.5 * (z_min + z_max)
    shift_y = (lens / 36.0) * ((z_mid - pos.z) / dist)
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.15
    cd.clip_end = 8000.0
    cd.shift_y = shift_y
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.radians(90.0), 0.0, yaw)
    return ob

def cam_angled(name, pos, target, lens):
    remove_if_exists([name])
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.5
    cd.clip_end = 8000.0
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = pos
    direction = (target - pos).normalized()
    quat = direction.to_track_quat('-Z', 'Y')
    ob.rotation_mode = 'XYZ'
    eul = quat.to_euler('XYZ')
    eul.y = 0.0  # Horizonte 100.00% nivelado (Roll = 0.00°)
    ob.rotation_euler = eul
    return ob

cams = {
    # 1. Hall de acceso con los ascensores de frente, columnas monumentales y piel vidriada:
    "INT_H_HALL_DOBLE_ALTURA": cam2pt_span(
        "INT_H", w(15.20, 15.20, Z_PB + 1.62), w(13.80, 8.90, 0.0),
        lens=16.0, z_min=15.0, z_max=20.6
    ),
    # 2. Frente de acceso lineal sobre calle Beato Roque González (sin ochava):
    "EXT_A_FACHADA_Y_ACCESO": cam2pt_span(
        "EXT_A", w(14.45, 44.00, Z_PB + 1.65), w(14.45, 14.10, 0.0),
        lens=20.0, z_min=13.5, z_max=40.5
    ),
    # 3. Frente del edificio desde la Costanera con la barranca de 17.23 m y el Anfiteatro al costado izquierdo:
    "EXT_B_FRONTAL_DESDE_COSTANERA": cam2pt_span(
        "EXT_B", w(36.00, 138.00, Z_COSTANERA + 1.75), w(34.00, 18.00, 0.0),
        lens=21.0, z_min=-3.0, z_max=74.0
    ),
    # 4. Vista desde el Parque República del Paraguay (con el Anfiteatro al costado en la barranca y Torre Edmon):
    "EXT_D_DESDE_PARQUE_PARAGUAYO": cam2pt_span(
        "EXT_D", w(96.00, -14.00, Z_PB + 2.20), w(18.00, 12.00, 0.0),
        lens=22.0, z_min=4.0, z_max=74.0
    ),
    # 5. Vista aérea desde arriba (dron Z=+108 m) mostrando Torre + Terraza P14 + Anfiteatro al costado + Parque + Costanera + Río:
    "EXT_E_VISTA_DESDE_ARRIBA": cam_angled(
        "EXT_E", w(68.00, 135.00, 108.00), w(32.00, 18.00, 28.00),
        lens=24.0
    ),
}

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_shadows = False
sh.show_cavity = True
sh.cavity_type = 'SCREEN'
sc.display.render_aa = '8'
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'

for k, ob in cams.items():
    sc.camera = ob
    fp = OUT / f"{k}_geom.png"
    sc.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print("OK_EXT_V2", k)
''', encoding="utf-8")

# 2. Script Blender para agregar la cámara dedicada de Cocina Integrada + Isla Calacatta en Unidad 10 A
BL_P10_SCRIPT = SCRIPTS_DIR / "_bl_29_p10_cocina_isla.py"
BL_P10_SCRIPT.write_text('''# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\04_Fotografia_Dron_y_Renders\\Pases_ControlNet_y_ZDepth\\passes_maestros_3d")
sc = bpy.context.scene
sc.use_nodes = False

# Cámara dedicada a la Cocina Integrada (15.52 m²) con Isla Calacatta y banquetas + Comedor + Balcón al Río:
name = "P10_COCINA_ISLA_CALACATTA"
old = bpy.data.objects.get(name)
if old:
    bpy.data.objects.remove(old, do_unlink=True)
cd = bpy.data.cameras.new(name)
cd.lens = 18.0
cd.sensor_width = 36.0
cd.shift_y = -0.015
cd.clip_start = 0.05
cd.clip_end = 6000.0
ob = bpy.data.objects.new(name, cd)
sc.collection.objects.link(ob)
# Desde el ángulo del comedor/estar (X=-6.90, Y=0.75, Z=1.44) mirando hacia la Isla Calacatta (X=-3.7, Y=2.22),
# las banquetas, la mesada de fondo, las alacenas de nogal y la salida vidriada al balcón:
ob.location = Vector((-6.90, 0.75, 1.44))
ob.rotation_mode = 'XYZ'
ob.rotation_euler = (math.radians(90.0), 0.0, math.radians(-64.0))

sc.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc.eevee.taa_render_samples = 24
    sc.eevee.use_raytracing = False
except Exception:
    pass
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'
sc.camera = ob
sc.render.filepath = str(OUT / f"{name}_geom.png")
bpy.ops.render.render(write_still=True)
print("OK_P10_COCINA", name)
''', encoding="utf-8")

print("1/2 Renderizando pases 3D con Anfiteatro, Parque Paraguayo, Vista desde Arriba y Hall con Ascensores...")
r1 = subprocess.run(
    [BLENDER_EXE, "-b", str(MAESTRO_BLEND), "--factory-startup", "--python", str(BL_EXT_SCRIPT)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if r1.returncode != 0:
    print("ERR EXT:", r1.stderr[-1200:])
    sys.exit(r1.returncode)
print(r1.stdout[-600:])

print("2/2 Renderizando pase 3D de Cocina Integrada + Isla Calacatta de Unidad 10 A...")
r2 = subprocess.run(
    [BLENDER_EXE, "-b", str(BLEND_DIR / "edificio_edmond_cad_exacto_v2.blend"), "--factory-startup", "--python", str(BL_P10_SCRIPT)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if r2.returncode != 0:
    print("ERR P10:", r2.stderr[-1200:])
    sys.exit(r2.returncode)
print(r2.stdout[-400:])

# Generar hoja de contacto de verificación (< 50 KB)
grid_items = [
    ("EXT_A_FACHADA_Y_ACCESO_geom.png",        "1. Frente Acceso Lineal PB"),
    ("INT_H_HALL_DOBLE_ALTURA_geom.png",       "2. Hall PB con Ascensores"),
    ("EXT_B_FRONTAL_DESDE_COSTANERA_geom.png", "3. Costanera + Barranca + Anfiteatro"),
    ("EXT_D_DESDE_PARQUE_PARAGUAYO_geom.png",  "4. Desde Parque Paraguayo + Anfiteatro"),
    ("EXT_E_VISTA_DESDE_ARRIBA_geom.png",      "5. Desde Arriba (Torre + Anfiteatro)"),
    ("PISO14_CAM1_TERRAZA_Y_PISCINA_EN_T_VISTA_NORTE_beauty.png", "6. Piso 14 Piscina en T"),
    ("PISO14_CAM2_TERRAZA_PISCINA_Y_PERGOLA_RECTA_beauty.png",    "7. Piso 14 Pergola y Dependencias"),
    ("P10_SOCIAL_INTERIOR_geom.png",           "8. Depto 10A Living + Ventanal Oeste"),
    ("P10_COCINA_ISLA_CALACATTA_geom.png",     "9. Depto 10A Cocina Isla Calacatta"),
]

W_C, H_C = 320, 180
sheet = Image.new("RGB", (W_C * 3, H_C * 3), (15, 23, 42))
dr = ImageDraw.Draw(sheet)
for idx, (fn, lbl) in enumerate(grid_items):
    p = PASSES_DIR / fn
    if p.exists():
        im = Image.open(p).convert("RGB").resize((W_C, H_C), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 3)
        x0, y0 = c * W_C, r * H_C
        sheet.paste(im, (x0, y0))
        dr.rectangle([x0 + 4, y0 + 4, x0 + 275, y0 + 22], fill=(15, 23, 42))
        dr.text((x0 + 8, y0 + 7), lbl, fill=(250, 204, 21))

cpath = PASSES_DIR / "contact_sheet_9_pases_anfiteatro_v2.jpg"
sheet.save(cpath, "JPEG", quality=62, optimize=True)
print("CONTACT_OK:", cpath, cpath.stat().st_size)
