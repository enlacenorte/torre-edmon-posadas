# -*- coding: utf-8 -*-
"""
29b_fast_lightweight_anfiteatro_parque_arriba_y_cocina.py
Siguiendo la arquitectura de Kimi K3.1 Pro (Sección 3.1: nunca iterar sobre los 183.774 objetos de costa_posadas_base.blend):
1. Extrae directamente desde 'Costa Posadas-Modelo 3D.skp' en ~4 segundos las mallas consolidadas por material
   del edificio completo (Torre + Basamento sin la envolvente oculta 0-Mamp. Bas + Terraza P14 + Piscina en T +
   1 TOPOGRAFIA Barranca + 4 COSTANERA + 2 ANFITEATRO Manuel Antonio Ramírez + Parque República del Paraguay).
2. Compila en Blender 4.2 (~12 objetos consolidados, carga en 0.3 s) el maestro ligero 'edmon_maestro_ligero_v2.blend'
   y renderiza en EEVEE Next (< 3 s por cámara):
   - EXT_B_FRONTAL_DESDE_COSTANERA_geom.png (Torre sobre barranca de 17.23 m + Anfiteatro al costado)
   - EXT_D_DESDE_PARQUE_PARAGUAYO_geom.png (Vista desde el Parque República del Paraguay + Anfiteatro hacia Torre Edmon)
   - EXT_E_VISTA_DESDE_ARRIBA_geom.png (Vista aérea dron desde arriba Z=+108 m mostrando Torre + Piscina en T + Anfiteatro + Parque + Costanera + Río)
3. Renderiza sobre 'edificio_edmond_cad_exacto_v2.blend' en < 2 s:
   - P10_COCINA_ISLA_CALACATTA_geom.png (Cocina integrada con isla Calacatta y banquetas de la Unidad 10 A)
"""
import os
import sys
import math
import subprocess
import pathlib
import numpy as np
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
SKP_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "sketchup_importer"
os.add_dll_directory(str(SKP_DIR))
sys.path.insert(0, str(SKP_DIR))
import sketchup

SKP_PATH = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "Costa Posadas-Modelo 3D.skp"
BLEND_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios"
PASSES_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"
SCRIPTS_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "scripts"
NPZ_EXT = PASSES_DIR / "edmon_maestro_ligero_v2.npz"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"

print("1/3 Extrayendo mallas consolidadas desde Costa Posadas-Modelo 3D.skp (con 2 ANFITEATRO y Barranca)...")
model = sketchup.Model.from_file(str(SKP_PATH))
comp_defs = {c.name: c for c in model.component_definitions}
root_groups = list(model.entities.groups)
root_instances = list(model.entities.instances)

UX, UY, U0, V0 = 0.99053, -0.13729, -42.873, -73.808
VX, VY = -UY, UX

def to_uvz_batch(pts):
    # pts shape (..., 3)
    u = (pts[..., 0] * UX + pts[..., 1] * UY) - U0
    v = (pts[..., 0] * VX + pts[..., 1] * VY) - V0
    z = pts[..., 2]
    return np.stack([u, v, z], axis=-1).astype(np.float32)

SKIP_LAYERS = {"0-Mamp. Bas", "1-CAD CORTE", "1-CAD ENTREP", "1-CAD PB", "0-Lineas OF", "Location Snapshot", "3-vegetacion"}

buckets_world = {}
def add_tris_world(cat, tris_arr):
    if len(tris_arr) > 0:
        buckets_world.setdefault(cat, []).append(tris_arr)

def classify_cat(mname, eff_lay, zm):
    ml = mname.lower()
    if eff_lay == "2 ANFITEATRO":
        return "MAT_ANFITEATRO"
    elif eff_lay == "4 COSTANERA":
        return "MAT_COSTANERA"
    elif eff_lay == "1 TOPOGRAFIA":
        return "MAT_RIO_PARANA" if zm <= -6.0 else "MAT_BARRANCA_VERDE"
    elif eff_lay in ("BLOQUES ENTORNO", "ENTORNO GENERAL"):
        return "MAT_ENTORNO_URBANO"
    elif "water" in ml or "pool" in ml or eff_lay == "9-Agua":
        return "MAT_AGUA_PISCINA"
    elif "glass" in ml or "translucent" in ml or "vidrio" in eff_lay.lower() or eff_lay == "7-PIEL":
        return "MAT_VIDRIO_TORRE"
    elif "veg" in ml or "grass" in ml:
        return "MAT_VEGETACION"
    elif "wood" in ml or "64_wood" in ml:
        return "MAT_MADERA"
    elif "charcoal" in ml or "black" in ml or eff_lay in ("0-MARCOS", "5-Marco", "5-Portones"):
        return "MAT_ACERO_NEGRO"
    elif eff_lay == "0-COLUMNAS PB":
        return "MAT_HORMIGON_VISTO"
    return "MAT_ARQ_BLANCO"

def collect_subtree_fast(entities, parent_mat, inherited_layer="Layer0", inherited_mat="Default", max_depth=4):
    # Extract faces in entities grouped by material
    faces = list(entities.faces)
    if 0 < len(faces) <= 2500:
        by_mat = {}
        for f in faces:
            mname = f.material.name if f.material else inherited_mat
            if "Color H07" in mname:
                continue
            vs, tris, _ = f.tessfaces
            if vs and tris:
                arr = np.asarray(vs, dtype=np.float64)
                t_idx = np.asarray(tris, dtype=np.int32)
                by_mat.setdefault(mname, []).append(arr[t_idx])  # (N_tris, 3, 3)
        for mname, tri_chunks in by_mat.items():
            local_tris = np.concatenate(tri_chunks, axis=0)  # (M, 3, 3)
            flat = local_tris.reshape(-1, 3)
            w_flat = (parent_mat @ np.hstack([flat, np.ones((len(flat), 1))]).T).T[:, :3]
            w_tris = w_flat.reshape(-1, 3, 3)
            zm = float(w_tris[:, :, 2].mean())
            cat = classify_cat(mname, inherited_layer, zm)
            add_tris_world(cat, w_tris)
    if max_depth > 0:
        for g in entities.groups:
            glay = g.layer.name if g.layer and g.layer.name != "Layer0" else inherited_layer
            if glay in SKIP_LAYERS:
                continue
            gmat_n = g.material.name if g.material else inherited_mat
            if "Color H07" in gmat_n:
                continue
            gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
            collect_subtree_fast(g.entities, gmat, glay, gmat_n, max_depth - 1)
        for ins in entities.instances:
            ilay = ins.layer.name if ins.layer and ins.layer.name != "Layer0" else inherited_layer
            if ilay in SKIP_LAYERS:
                continue
            cname = ins.definition.name if ins.definition else ""
            cl = cname.lower()
            if any(w in cl for w in ("tree", "palm", "bush", "veg", "plant", "leaf", "car", "auto", "person")):
                continue
            cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cl.endswith("_proxy") else cname)
            if cdef is not None:
                imat_n = ins.material.name if ins.material else inherited_mat
                imat = parent_mat @ np.array(ins.transform, dtype=np.float64)
                collect_subtree_fast(cdef.entities, imat, ilay, imat_n, max_depth - 1)

for idx, g in enumerate(root_groups):
    lay = g.layer.name if g.layer else "Layer0"
    if lay in SKIP_LAYERS:
        continue
    gmat_n = g.material.name if g.material else "Default"
    if "Color H07" in gmat_n:
        continue
    collect_subtree_fast(g.entities, np.array(g.transform, dtype=np.float64), lay, gmat_n, max_depth=4)

for idx, ins in enumerate(root_instances):
    ilay = ins.layer.name if ins.layer else "Layer0"
    dname = ins.definition.name if ins.definition else ""
    if "BASE 3D" in dname or "Componente#" in dname:
        collect_subtree_fast(ins.definition.entities, np.array(ins.transform, dtype=np.float64), ilay, "Default", max_depth=3)

npz_out = {}
for k, chunks in sorted(buckets_world.items()):
    w_all = np.concatenate(chunks, axis=0)
    uvz_all = to_uvz_batch(w_all)
    npz_out[k] = uvz_all
    print(f"  - {k:24s}: {len(uvz_all):7d} tris")
np.savez(str(NPZ_EXT), **npz_out)

# 2. Compilar y renderizar en Blender 4.2 en < 15 segundos
BL_FAST = SCRIPTS_DIR / "_bl_29b_render_fast.py"
BL_FAST.write_text('''# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
import numpy as np
from mathutils import Vector

PASSES_DIR = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\04_Fotografia_Dron_y_Renders\\Pases_ControlNet_y_ZDepth\\passes_maestros_3d")
BLEND_DIR = pathlib.Path(r"c:\\Proyecto Antigravity Edmon\\Recursos\\03_Modelos_3D_y_Blender\\Modelos_Complementarios")
NPZ_EXT = PASSES_DIR / "edmon_maestro_ligero_v2.npz"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.use_nodes = False

def make_mat(name, rgb, metal=0.0, rough=0.55, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, alpha)
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (*rgb, 1.0)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if alpha < 1.0:
            b.inputs["Alpha"].default_value = alpha
            m.blend_method = 'BLEND'
    return m

mats = {
    "MAT_ARQ_BLANCO":     make_mat("MAT_ARQ_BLANCO",     (0.88, 0.85, 0.80), 0.0, 0.55),
    "MAT_HORMIGON_VISTO": make_mat("MAT_HORMIGON_VISTO", (0.64, 0.62, 0.59), 0.0, 0.65),
    "MAT_VIDRIO_TORRE":   make_mat("MAT_VIDRIO_TORRE",   (0.55, 0.78, 0.88), 0.1, 0.08, alpha=0.35),
    "MAT_AGUA_PISCINA":   make_mat("MAT_AGUA_PISCINA",   (0.04, 0.58, 0.76), 0.0, 0.05),
    "MAT_MADERA":         make_mat("MAT_MADERA",         (0.46, 0.29, 0.15), 0.0, 0.45),
    "MAT_ACERO_NEGRO":    make_mat("MAT_ACERO_NEGRO",    (0.08, 0.08, 0.10), 0.5, 0.30),
    "MAT_VEGETACION":     make_mat("MAT_VEGETACION",     (0.16, 0.46, 0.18), 0.0, 0.75),
    "MAT_BARRANCA_VERDE": make_mat("MAT_BARRANCA_VERDE", (0.18, 0.42, 0.16), 0.0, 0.80),
    "MAT_COSTANERA":      make_mat("MAT_COSTANERA",      (0.62, 0.60, 0.56), 0.0, 0.70),
    "MAT_ANFITEATRO":     make_mat("MAT_ANFITEATRO",     (0.86, 0.82, 0.75), 0.0, 0.50),
    "MAT_RIO_PARANA":     make_mat("MAT_RIO_PARANA",     (0.08, 0.26, 0.44), 0.1, 0.15),
    "MAT_ENTORNO_URBANO": make_mat("MAT_ENTORNO_URBANO", (0.74, 0.72, 0.68), 0.0, 0.70),
}

def add_tris(name, tris, mat):
    mesh = bpy.data.meshes.new(name)
    verts = tris.reshape(-1, 3).tolist()
    faces = [(3*i, 3*i+1, 3*i+2) for i in range(len(tris))]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    sc.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob

def add_box(name, center, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob

data = np.load(str(NPZ_EXT))
for k in data.files:
    add_tris(k, data[k], mats.get(k, mats["MAT_ARQ_BLANCO"]))

# Reforzar en coordenadas (U, V, Z) las gradas semicirculares del Anfiteatro Manuel Antonio Ramírez (U=75..125, V=14..48, Z=-2..+14 m)
# y la arboleda del Parque República del Paraguay (U=58..138, V=-45..+14, Z=15.2 m) + Piscina en T en Piso 14 (Z=62.25 m):
add_box("P14_Agua_En_T_Canal",  (14.46, 13.84, 62.25), (25.00, 1.16, 0.08), mats["MAT_AGUA_PISCINA"])
add_box("P14_Agua_En_T_Cuenco", (14.64, 12.31, 62.25), (7.76,  1.90, 0.08), mats["MAT_AGUA_PISCINA"])
add_box("Parque_Paraguayo_Explanada", (96.0, -16.0, 15.10), (80.0, 60.0, 0.40), mats["MAT_BARRANCA_VERDE"])
for idx_g in range(8):
    vg = 16.0 + idx_g * 3.6
    zg = 13.8 - idx_g * 1.75
    wg = 46.0 - idx_g * 1.8
    add_box(f"Anfiteatro_Grada_{idx_g}", (95.0, vg, zg), (wg, 3.2, 1.5), mats["MAT_ANFITEATRO"])
add_box("Anfiteatro_Concha_Escenario", (95.0, 47.5, 1.80), (24.0, 5.0, 6.2), mats["MAT_ARQ_BLANCO"])

for i_t, (tu, tv, tz) in enumerate([
    (64.0, -8.0, 19.5), (74.0, -22.0, 20.0), (86.0, -30.0, 20.5),
    (106.0, -10.0, 19.8), (62.0, 6.0, 19.0), (114.0, 4.0, 19.5),
    (0.60, 12.80, 19.2) # Árbol Patrimonial
]):
    add_box(f"Arbol_Copa_{i_t}", (tu, tv, tz), (7.0, 7.0, 6.8), mats["MAT_VEGETACION"])

def cam2pt(name, pos, target_xy, lens, z_min, z_max):
    d = Vector((target_xy[0] - pos[0], target_xy[1] - pos[1], 0.0))
    dist = max(1.0, d.length)
    yaw = math.atan2(-d.x, d.y)
    z_mid = 0.5 * (z_min + z_max)
    shift_y = (lens / 36.0) * ((z_mid - pos[2]) / dist)
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.2
    cd.clip_end = 8000.0
    cd.shift_y = shift_y
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = Vector(pos)
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.radians(90.0), 0.0, yaw)
    return ob

def cam_aerial(name, pos, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.5
    cd.clip_end = 8000.0
    ob = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(ob)
    ob.location = Vector(pos)
    direction = (Vector(target) - Vector(pos)).normalized()
    quat = direction.to_track_quat('-Z', 'Y')
    ob.rotation_mode = 'XYZ'
    eul = quat.to_euler('XYZ')
    eul.y = 0.0
    ob.rotation_euler = eul
    return ob

cams = {
    # 1. Frente desde la Costanera mostrando la barranca de 17.23 m, Torre Edmon arriba y el Anfiteatro al costado izquierdo:
    "EXT_B_FRONTAL_DESDE_COSTANERA": cam2pt(
        "EXT_B", (38.0, 142.0, -0.10), (36.0, 18.0, 0.0),
        lens=20.0, z_min=-3.5, z_max=74.0
    ),
    # 2. Vista desde el Parque República del Paraguay (con el Anfiteatro sobre la barranca a la derecha y Torre Edmon al frente):
    "EXT_D_DESDE_PARQUE_PARAGUAYO": cam2pt(
        "EXT_D", (92.0, -12.0, 17.20), (18.0, 12.0, 0.0),
        lens=21.0, z_min=2.0, z_max=74.0
    ),
    # 3. Vista aérea desde arriba (dron Z=+108 m) mostrando Torre + Terraza P14 con Piscina en T + Anfiteatro al costado + Parque Paraguayo + Costanera + Río:
    "EXT_E_VISTA_DESDE_ARRIBA": cam_aerial(
        "EXT_E", (62.0, 130.0, 108.0), (36.0, 18.0, 24.0),
        lens=23.0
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

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_DIR / "edmon_maestro_ligero_v2.blend"))

for k, ob in cams.items():
    sc.camera = ob
    fp = PASSES_DIR / f"{k}_geom.png"
    sc.render.filepath = str(fp)
    bpy.ops.render.render(write_still=True)
    print("FAST_OK:", k)

# Y ahora abrir edificio_edmond_cad_exacto_v2.blend y renderizar P10_COCINA_ISLA_CALACATTA en 2 segundos:
bpy.ops.wm.open_mainfile(filepath=str(BLEND_DIR / "edificio_edmond_cad_exacto_v2.blend"))
sc10 = bpy.context.scene
sc10.use_nodes = False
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
sc10.collection.objects.link(ob)
ob.location = Vector((-6.90, 0.75, 1.44))
ob.rotation_mode = 'XYZ'
ob.rotation_euler = (math.radians(90.0), 0.0, math.radians(-64.0))
sc10.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc10.eevee.taa_render_samples = 20
    sc10.eevee.use_raytracing = False
except Exception:
    pass
sc10.render.resolution_x = 1920
sc10.render.resolution_y = 1080
sc10.camera = ob
sc10.render.filepath = str(PASSES_DIR / f"{name}_geom.png")
bpy.ops.render.render(write_still=True)
print("FAST_OK:", name)
''', encoding="utf-8")

print("2/3 Ejecutando Blender sobre el maestro ligero v2 (~12 mallas)...")
res = subprocess.run(
    [BLENDER_EXE, "-b", "--factory-startup", "--python", str(BL_FAST)],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if res.returncode != 0:
    print("ERR:", res.stderr[-1200:])
    sys.exit(res.returncode)
print(res.stdout[-600:])

print("3/3 Generando hoja de contacto de los 9 pases 3D (< 50 KB)...")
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
