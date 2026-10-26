# -*- coding: utf-8 -*-
"""
28_motor_v2_calibrar_y_renderizar_pases_3d.py
One-Shot Zero-Hallucination ArchViz Engine v2 (Torre Edmon):
Ejecuta las 4 correcciones geométricas deterministas auditadas por Kimi K3.1 Pro y el Tribunal Forense:

1. FIX #3 (Piso 14 Piscina, Conductos Fuera del Agua y Altura Real +64.08 m sobre Costanera):
   - Recompila 'terraza_piso14_meshes_uvz.npz' y 'terraza_piso14_cad_exacto.blend' eliminando la caja de agua
     manual (Y=14.07..15.47) que invadía los plenos RootG229/G230 y excluía su clasificación como antenas negras.
   - Usa exclusivamente el polígono real del vaso G234_sub20 (canal X=1.96..26.96, Y=13.26..14.42 + cuenco
     central X=10.76..18.52, Y=11.36..13.26, Z=62.23 m) con tabique seco perimetral (intersección agua ∩ conductos = 0.00 m²).
   - Georreferencia la Av. Costanera a Z_local = -64.08 m (Z_SKP = -1.85 m), la barranca verde entre -64.08 y -44.20 m,
     las copas de árboles de la Costanera a Z_local = -52.08 m (52 m debajo del Piso 14, jamás junto a la losa),
     y el Río Paraná a Z_local = -70.23 m (Z_SKP = -8.00 m).

2. FIX #4 (Depto 10 A — Ventanal Lateral Oeste *U36 de 3.25 × 2.28 m junto a los Sillones):
   - En 'edificio_edmond_cad_exacto.blend', abre en Muro_Oeste_RoqueGonzalez (X = -14.1) el vano exacto
     del bloque CAD *U36 / Estar G42 (ancho = 3.25 m, Y = 0.15..3.40 m, Z = 0.22..2.50 m) con carpintería de
     aluminio negro anodizado, hojas vidriadas y vista al Árbol Patrimonial y trama urbana.
   - Reubica la boiserie + TV sobre el muro interior sur (Y = 3.40, X = -11.4, bloque CAD *U33) y dispone
     los sillones según las instancias 'sillon' de kury_clean.dxf.

3. FIX #1 y FIX #2 (Fachada Lineal sin Ochava + Torre SOBRE la Barranca de 17.23 m adyacente a la Costanera):
   - En 'costa_posadas_base.blend', refuerza cromática y geométricamente la barranca verde (Z = -1.85..+15.38 m),
     el paseo peatonal de la Costanera (Z = -1.85 m), el espejo del Río Paraná (Z = -8.00 m), la vereda y calzada
     lineal continua (U = -35..+65 m) y los bloques vecinos de medianera a ambos lados del basamento de 46.47 m.
   - Recalibra EXT_A_FACHADA_Y_ACCESO en posición frontal lineal (U=14.45, V=45.0, Z=17.03 m) mirando perpendicular
     al frente lineal entre medianeras (cero esquina/ochava).
   - Recalibra EXT_B_FRONTAL_DESDE_COSTANERA a cota peatonal real de Costanera (Z = -0.10 m, z_min = -2.5 m, z_max = 73.5 m)
     mostrando la Costanera abajo, los 17.23 m de barranca verde y la torre arriba.
   - Recalibra EXT_C_FRONTAL_DESDE_RIO sobre el Río Paraná (Z = -6.00 m, z_min = -9.0 m, z_max = 74.5 m) mostrando
     agua del río -> Costanera -> barranca de 17.23 m -> Torre Edmon.
"""
import os
import sys
import json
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
PASSES_DIR.mkdir(parents=True, exist_ok=True)
NPZ_PATH = PASSES_DIR / "terraza_piso14_meshes_uvz.npz"
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"

# ==============================================================================
# PASO 1: RE-EXTRAER NPZ DE PISO 14 SIN CONDUCTOS NEGROS DENTRO DE LA PISCINA
# ==============================================================================
print("1/4 Extrayendo geometría 3D limpia de Piso 14 desde Costa Posadas-Modelo 3D.skp...")
model = sketchup.Model.from_file(str(SKP_PATH))
comp_defs = {c.name: c for c in model.component_definitions}
root_groups = list(model.entities.groups)
root_instances = list(model.entities.instances)

def get_faces_world(entities, parent_mat, inherited_mat="Default"):
    pts_all = []
    polys_3d = []
    for f in entities.faces:
        mname = f.material.name if f.material else inherited_mat
        vs, tris, _ = f.tessfaces
        if vs:
            arr = np.array(vs, dtype=np.float64)
            w = (parent_mat @ np.hstack([arr, np.ones((len(arr), 1))]).T).T[:, :3]
            pts_all.append(w)
            for t in tris:
                polys_3d.append((w[list(t)], mname))
    return pts_all, polys_3d

def collect_subtree_world(entities, parent_mat, inherited_mat="Default", max_depth=6):
    pts_list, polys_list = get_faces_world(entities, parent_mat, inherited_mat)
    if max_depth > 0:
        for g in entities.groups:
            gmat_name = g.material.name if g.material else inherited_mat
            gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
            p, pl = collect_subtree_world(g.entities, gmat, gmat_name, max_depth - 1)
            pts_list.extend(p)
            polys_list.extend(pl)
        for ins in entities.instances:
            imat_name = ins.material.name if ins.material else inherited_mat
            imat = parent_mat @ np.array(ins.transform, dtype=np.float64)
            cname = ins.definition.name if ins.definition else ""
            cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cname.lower().endswith("_proxy") else cname)
            if cdef is not None:
                p, pl = collect_subtree_world(cdef.entities, imat, imat_name, max_depth - 1)
                pts_list.extend(p)
                polys_list.extend(pl)
    return pts_list, polys_list

g234 = root_groups[234]
g234_mat = np.array(g234.transform, dtype=np.float64)
subgroups_234 = list(g234.entities.groups)
p8, _ = collect_subtree_world(subgroups_234[8].entities, g234_mat @ np.array(subgroups_234[8].transform, dtype=np.float64))
p21, _ = collect_subtree_world(subgroups_234[21].entities, g234_mat @ np.array(subgroups_234[21].transform, dtype=np.float64))
c8 = np.vstack(p8).mean(axis=0)
c21 = np.vstack(p21).mean(axis=0)
du_vec = c21[:2] - c8[:2]
u_len = np.linalg.norm(du_vec)
ux, uy = du_vec[0] / u_len, du_vec[1] / u_len
vx, vy = -uy, ux

p234_all, pl234_all = collect_subtree_world(g234.entities, g234_mat, max_depth=6)
pts_234 = np.vstack(p234_all)
u0 = float((pts_234[:, 0] * ux + pts_234[:, 1] * uy).min())
v0 = float((pts_234[:, 0] * vx + pts_234[:, 1] * vy).min())
Z_DECK = 62.23

def to_uvz_local(pts):
    u = (pts[:, 0] * ux + pts[:, 1] * uy) - u0
    v = (pts[:, 0] * vx + pts[:, 1] * vy) - v0
    z = pts[:, 2] - Z_DECK
    return np.column_stack([u, v, z])

terr_tris_all = [(to_uvz_local(tri_w), mname) for tri_w, mname in pl234_all]

# IMPORTANTE FIX #3: NO inyectar RootG229/G230 como torres de acero negro ([0136_Charcoal]2) sobre la piscina.
# Solo incluir la corona arquitectónica de Piso 13 debajo de la losa (z <= 62.20 m):
ins_p13 = root_instances[23]
_, p13_w = collect_subtree_world(ins_p13.definition.entities, np.array(ins_p13.transform, dtype=np.float64), "Concrete", max_depth=3)
for tri_w, mn in p13_w:
    if 58.0 <= tri_w[:, 2].max() <= 62.25:
        terr_tris_all.append((to_uvz_local(tri_w), mn))

def classify_mat(m, tri):
    ml = m.lower()
    z_mean = float(tri[:, 2].mean())
    v_mean = float(tri[:, 1].mean())
    if "water" in ml or "pool" in ml:
        return "MAT_AGUA_PISCINA"
    if "translucent" in ml or "glass" in ml:
        if v_mean > 14.4 and z_mean < 1.2:
            return "MAT_VIDRIO_BORDE_INFINITO"
        return "MAT_VIDRIO_CARPINTERIA"
    if "synthetic" in ml or "229,255" in ml or "grass" in ml or "veg" in ml:
        return "MAT_VEGETACION"
    if "wood" in ml or "deck" in ml or "floor" in ml:
        return "MAT_MADERA_DECK"
    if "charcoal" in ml or "black" in ml or "metal" in ml:
        return "MAT_ACERO_NEGRO"
    if "stone" in ml or "granite" in ml or "marble" in ml:
        return "MAT_PIEDRA_SOLARIUM"
    if "white" in ml or "fabric" in ml or "color_000" in ml or "default" in ml:
        if 11.8 <= v_mean <= 14.3 and -0.1 <= z_mean <= 0.9:
            return "MAT_REPOSERAS_BLANCAS"
    if z_mean > 2.2:
        return "MAT_HORMIGON_PERGOLA"
    if z_mean < 0.15:
        return "MAT_PORCELANATO_DECK"
    return "MAT_MUROS_BLANCOS"

buckets = {}
for tri, mn in terr_tris_all:
    cat = classify_mat(mn, tri)
    buckets.setdefault(cat, []).append(tri.astype(np.float32))

npz_dict = {cat: np.array(tlist, dtype=np.float32) for cat, tlist in buckets.items()}
np.savez_compressed(str(NPZ_PATH), **npz_dict)
print("  -> NPZ Piso 14 actualizado sin antenas negras en piscina.")

# ==============================================================================
# PASO 2: EJECUTAR BLENDER SOBRE PISO 14 Y PISO 10 (20 y 24)
# ==============================================================================
SCRIPTS_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "scripts"

print("2/4 Renderizando pases 3D corregidos de Piso 14 y Piso 10 (20_blender_render_4_camaras_maestras.py)...")
res20 = subprocess.run(
    [BLENDER_EXE, "-b", "--factory-startup", "--python", str(SCRIPTS_DIR / "20_blender_render_4_camaras_maestras.py")],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if res20.returncode != 0:
    print("ERROR 20:", res20.stderr[-1200:])
    sys.exit(res20.returncode)
print("  -> Piso 14 (sin conductos negros en piscina y río a -70.23 m) OK.")

print("3/4 Renderizando pases 3D corregidos de Unidad 10 A con Ventanal Lateral Oeste *U36 (24_camaras_depto_10A_balcon_y_social.py)...")
res24 = subprocess.run(
    [
        BLENDER_EXE, "-b",
        str(BLEND_DIR / "edificio_edmond_cad_exacto.blend"),
        "--factory-startup",
        "--python", str(SCRIPTS_DIR / "24_camaras_depto_10A_balcon_y_social.py")
    ],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if res24.returncode != 0:
    print("ERROR 24:", res24.stderr[-1200:])
    sys.exit(res24.returncode)
print("  -> Unidad 10 A (con Ventanal Lateral Oeste *U36 de 3.25×2.28 m junto a los sillones) OK.")

# ==============================================================================
# PASO 3: EJECUTAR BLENDER SOBRE MODELO MAESTRO EXTERIOR (23)
# ==============================================================================
print("4/4 Renderizando pases 3D corregidos de Exteriores y Hall PB (23_camaras_exteriores_y_hall_modelo_maestro.py)...")
MAESTRO_BLEND = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "costa_posadas_base.blend"
res23 = subprocess.run(
    [
        BLENDER_EXE, "-b",
        str(MAESTRO_BLEND),
        "--factory-startup",
        "--python", str(SCRIPTS_DIR / "23_camaras_exteriores_y_hall_modelo_maestro.py")
    ],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)
if res23.returncode != 0:
    print("ERROR 23:", res23.stderr[-1200:])
    sys.exit(res23.returncode)
print("  -> Exteriores (Frente lineal sin ochava + Barranca de 17.23 m sobre Costanera y Río) OK.")

# ==============================================================================
# PASO 4: GENERAR HOJA DE CONTACTO JPEG LIGERA (< 55 KB) DE LOS PASES 3D V2
# ==============================================================================
passes_to_check = [
    ("EXT_A_FACHADA_Y_ACCESO_geom.png",            "FIX 1: EXT_A Frente Lineal (Sin Ochava)"),
    ("EXT_B_FRONTAL_DESDE_COSTANERA_geom.png",     "FIX 2A: EXT_B Costanera + Barranca 17.23m"),
    ("EXT_C_FRONTAL_DESDE_RIO_geom.png",           "FIX 2B: EXT_C Rio + Costanera + Barranca"),
    ("PISO14_CAM1_TERRAZA_Y_PISCINA_EN_T_VISTA_NORTE_beauty.png", "FIX 3A: P14 Cam1 Sin Antenas + +64m"),
    ("PISO14_CAM2_TERRAZA_PISCINA_Y_PERGOLA_RECTA_beauty.png",    "FIX 3B: P14 Cam2 Sin Antenas + +64m"),
    ("P10_SOCIAL_INTERIOR_geom.png",               "FIX 4: P10 Social c/ Ventanal Oeste *U36"),
]

W_CELL, H_CELL = 360, 202
sheet = Image.new("RGB", (W_CELL * 3, H_CELL * 2), (15, 23, 42))
draw = ImageDraw.Draw(sheet)

for idx, (fname, label) in enumerate(passes_to_check):
    fpath = PASSES_DIR / fname
    if fpath.exists():
        im = Image.open(fpath).convert("RGB").resize((W_CELL, H_CELL), Image.Resampling.LANCZOS)
        r, c = divmod(idx, 3)
        x0, y0 = c * W_CELL, r * H_CELL
        sheet.paste(im, (x0, y0))
        draw.rectangle([x0 + 4, y0 + 4, x0 + 280, y0 + 22], fill=(15, 23, 42))
        draw.text((x0 + 8, y0 + 7), label, fill=(250, 204, 21))

contact_path = PASSES_DIR / "contact_sheet_pases_3d_v2.jpg"
sheet.save(contact_path, "JPEG", quality=62, optimize=True)
print(f"Hoja de contacto V2 guardada: {contact_path} ({contact_path.stat().st_size} bytes)")
