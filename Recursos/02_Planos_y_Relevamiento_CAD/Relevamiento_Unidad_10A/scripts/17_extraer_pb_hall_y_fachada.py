"""
17_extraer_pb_hall_y_fachada.py
1. Renderiza a PNG de alta resolución todos los planos PDF de Planta Baja, Subsuelo y Lámina Municipal A0:
   - 1B-COCHERAS PLANTA BAJA SIN COCHES.pdf
   - 2A-COCHERAS SUBSUELO SIN COCHES.pdf
   - Planta Baja.pdf
   - KURI_180220-p PB.pdf
   - KURI_180220-lamina.pdf
2. Extrae textos y cotas vectoriales de Planta Baja.pdf y 1B-COCHERAS PLANTA BAJA SIN COCHES.pdf.
3. Extrae desde Costa Posadas-Modelo 3D.skp todos los grupos e instancias del Basamento / Hall de Entrada (Z <= 23.5m)
   y de las 4 Fachadas (7-PIEL, 0-ESTRUCTURAS, 3-Vidrios, 3-vegetacion, 0-COLUMNAS PB, 0-MARCOS, 0-VIDRIOS, 5-Portones, etc.).
"""
import json
import math
import os
import sys
from pathlib import Path
import fitz  # PyMuPDF
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"c:\Proyecto Antigravity Edmon")
OUT_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Fachada_y_Hall_PB"
(OUT_DIR / "img").mkdir(parents=True, exist_ok=True)
(OUT_DIR / "data").mkdir(parents=True, exist_ok=True)

pdf_targets = [
    ("PB_Ejecutivo_1B", ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Set_Ejecutivo_Numerado_1_a_6/1B-COCHERAS PLANTA BAJA SIN COCHES.pdf"),
    ("Subsuelo_Ejecutivo_2A", ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Set_Ejecutivo_Numerado_1_a_6/2A-COCHERAS SUBSUELO SIN COCHES.pdf"),
    ("Planta_Baja_Arq", ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Planos_Arquitectura_General_PDF/Planta Baja.pdf"),
    ("KURI_PB", ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Planos_KURI_180220_Completos/KURI_180220-p PB.pdf"),
    ("KURI_Subsuelo", ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Planos_KURI_180220_Completos/KURI_180220-p SUBSUELO.pdf"),
    ("KURI_Lamina_A0", ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Lamina_Municipal_Completa_A0/KURI_180220-lamina.pdf"),
]

pdf_texts = {}
for name, ppath in pdf_targets:
    if not ppath.exists():
        print(f"[WARN] No existe: {ppath}")
        continue
    doc = fitz.open(str(ppath))
    page = doc[0]
    rect = page.rect
    # Escalar para que el lado mayor tenga ~2800 px
    max_side = max(rect.width, rect.height)
    zoom = min(3.0, max(1.2, 2800.0 / max_side))
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    out_png = OUT_DIR / "img" / f"{name}.png"
    pix.save(str(out_png))
    words = page.get_text("words")
    w_list = [w[4] for w in words]
    pdf_texts[name] = {
        "page_size_pt": [round(rect.width, 1), round(rect.height, 1)],
        "word_count": len(w_list),
        "words": w_list,
    }
    print(f"Renderizado {name}.png ({pix.width}x{pix.height} px) | {len(w_list)} palabras: {w_list[:35]}")
    doc.close()

with open(OUT_DIR / "data" / "pb_pdfs_text.json", "w", encoding="utf-8") as f:
    json.dump(pdf_texts, f, ensure_ascii=False, indent=2)

# Ahora inspeccionar todos los grupos de nivel raíz en Costa Posadas-Modelo 3D.skp para PB, Basamento y Fachadas
SKP_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "sketchup_importer"
SKP_FILE = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "Costa Posadas-Modelo 3D.skp"
os.add_dll_directory(str(SKP_DIR))
sys.path.insert(0, str(SKP_DIR))
import sketchup

model = sketchup.Model.from_file(str(SKP_FILE))
comp_defs = {c.name: c for c in model.component_definitions}

def get_faces_and_mats(entities, parent_mat, inherited_mat="Default"):
    pts_all = []
    mats = set()
    for f in entities.faces:
        mname = f.material.name if f.material else inherited_mat
        mats.add(mname)
        vs, tris, _ = f.tessfaces
        if vs:
            arr = np.array(vs, dtype=np.float64)
            w = (parent_mat @ np.hstack([arr, np.ones((len(arr), 1))]).T).T[:, :3]
            pts_all.append(w)
    return pts_all, mats

def collect_subtree_bbox(entities, parent_mat, inherited_layer="Layer0", inherited_mat="Default", depth=0):
    pts_list, mats_set = get_faces_and_mats(entities, parent_mat, inherited_mat)
    layers_set = {inherited_layer} if pts_list else set()
    for g in entities.groups:
        glayer = g.layer.name if g.layer and g.layer.name != "Layer0" else inherited_layer
        gmat_name = g.material.name if g.material else inherited_mat
        gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
        p, m, l = collect_subtree_bbox(g.entities, gmat, glayer, gmat_name, depth + 1)
        pts_list.extend(p)
        mats_set.update(m)
        layers_set.update(l)
    for inst in entities.instances:
        ilayer = inst.layer.name if inst.layer and inst.layer.name != "Layer0" else inherited_layer
        imat_name = inst.material.name if inst.material else inherited_mat
        imat = parent_mat @ np.array(inst.transform, dtype=np.float64)
        cname = inst.definition.name
        cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cname.lower().endswith("_proxy") else cname)
        if cdef is not None and depth < 8:
            p, m, l = collect_subtree_bbox(cdef.entities, imat, ilayer, imat_name, depth + 1)
            pts_list.extend(p)
            mats_set.update(m)
            layers_set.update(l)
    return pts_list, mats_set, layers_set

# Calibración ortogonal del edificio (usando el mismo vector exacto U, V y origen U0, V0 de G234)
ux, uy = 0.99053096, 0.13728954
vx, vy = -0.13728954, 0.99053096
# Verifiquemos con G234 exactamente como en 15_desglose
all_G = list(model.entities.groups)
g234 = all_G[234]
g234_mat = np.array(g234.transform, dtype=np.float64)
subgroups_234 = list(g234.entities.groups)
p8, _, _ = collect_subtree_bbox(subgroups_234[8].entities, g234_mat @ np.array(subgroups_234[8].transform, dtype=np.float64))
p21, _, _ = collect_subtree_bbox(subgroups_234[21].entities, g234_mat @ np.array(subgroups_234[21].transform, dtype=np.float64))
c8 = np.vstack(p8).mean(axis=0)
c21 = np.vstack(p21).mean(axis=0)
du_vec = c21[:2] - c8[:2]
u_len = np.linalg.norm(du_vec)
ux, uy = du_vec[0] / u_len, du_vec[1] / u_len
vx, vy = -uy, ux

p234_all, _, _ = collect_subtree_bbox(g234.entities, g234_mat)
pts_234 = np.vstack(p234_all)
u0 = float((pts_234[:, 0] * ux + pts_234[:, 1] * uy).min())
v0 = float((pts_234[:, 0] * vx + pts_234[:, 1] * vy).min())

def to_uvz(pts):
    u = (pts[:, 0] * ux + pts[:, 1] * uy) - u0
    v = (pts[:, 0] * vx + pts[:, 1] * vy) - v0
    z = pts[:, 2]
    return np.column_stack([u, v, z])

print("\n=== GRUPOS E INSTANCIAS RAÍZ DEL EDIFICIO (PB, BASAMENTO Y FACHADAS) ===")
root_items = []
for idx, g in enumerate(all_G):
    glayer = g.layer.name if g.layer else "Layer0"
    if glayer in ("1 TOPOGRAFIA", "2 ANFITEATRO", "4 COSTANERA", "BLOQUES ENTORNO", "ENTORNO GENERAL"):
        continue
    gmat = np.array(g.transform, dtype=np.float64)
    p, m, l = collect_subtree_bbox(g.entities, gmat, glayer, g.material.name if g.material else "Default")
    if p:
        uvz = to_uvz(np.vstack(p))
        mn, mx = uvz.min(axis=0), uvz.max(axis=0)
        # Filtrar elementos dentro del entorno inmediato del edificio (U entre -15 y 45, V entre -15 y 30)
        if mx[0] < -15 or mn[0] > 50 or mx[1] < -15 or mn[1] > 35:
            continue
        du, dv, dz = mx - mn
        rec = {
            "id": f"RootG{idx}", "name": g.name, "layer": glayer, "sub_layers": sorted(l), "materials": sorted(m),
            "umin": round(float(mn[0]), 2), "umax": round(float(mx[0]), 2),
            "vmin": round(float(mn[1]), 2), "vmax": round(float(mx[1]), 2),
            "zmin": round(float(mn[2]), 2), "zmax": round(float(mx[2]), 2),
            "du": round(float(du), 2), "dv": round(float(dv), 2), "dz": round(float(dz), 2)
        }
        root_items.append(rec)
        print(f"  RootG{idx:03d}:{g.name:18s} | lyr={str(sorted(l)):25s} | U=[{mn[0]:6.2f}..{mx[0]:6.2f}] ({du:5.2f}m) | V=[{mn[1]:6.2f}..{mx[1]:6.2f}] ({dv:5.2f}m) | Z=[{mn[2]:6.2f}..{mx[2]:6.2f}] ({dz:5.2f}m) | mats={sorted(m)[:4]}")

for idx, inst in enumerate(model.entities.instances):
    ilayer = inst.layer.name if inst.layer else "Layer0"
    if ilayer in ("1 TOPOGRAFIA", "2 ANFITEATRO", "4 COSTANERA", "BLOQUES ENTORNO", "ENTORNO GENERAL"):
        continue
    imat = np.array(inst.transform, dtype=np.float64)
    cname = inst.definition.name
    cdef = comp_defs.get(cname)
    if cdef:
        p, m, l = collect_subtree_bbox(cdef.entities, imat, ilayer, inst.material.name if inst.material else "Default")
        if p:
            uvz = to_uvz(np.vstack(p))
            mn, mx = uvz.min(axis=0), uvz.max(axis=0)
            if mx[0] < -15 or mn[0] > 50 or mx[1] < -15 or mn[1] > 35:
                continue
            du, dv, dz = mx - mn
            rec = {
                "id": f"RootI{idx}", "name": cname, "layer": ilayer, "sub_layers": sorted(l), "materials": sorted(m),
                "umin": round(float(mn[0]), 2), "umax": round(float(mx[0]), 2),
                "vmin": round(float(mn[1]), 2), "vmax": round(float(mx[1]), 2),
                "zmin": round(float(mn[2]), 2), "zmax": round(float(mx[2]), 2),
                "du": round(float(du), 2), "dv": round(float(dv), 2), "dz": round(float(dz), 2)
            }
            root_items.append(rec)
            print(f"  RootI{idx:03d}:{cname:18s} | lyr={str(sorted(l)):25s} | U=[{mn[0]:6.2f}..{mx[0]:6.2f}] ({du:5.2f}m) | V=[{mn[1]:6.2f}..{mx[1]:6.2f}] ({dv:5.2f}m) | Z=[{mn[2]:6.2f}..{mx[2]:6.2f}] ({dz:5.2f}m) | mats={sorted(m)[:4]}")

with open(OUT_DIR / "data" / "skp_pb_hall_fachada_items.json", "w", encoding="utf-8") as f:
    json.dump(root_items, f, ensure_ascii=False, indent=2)
print("Inventario PB y Fachada guardado exitosamente.")
