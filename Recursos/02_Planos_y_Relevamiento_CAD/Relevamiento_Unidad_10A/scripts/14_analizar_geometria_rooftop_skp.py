"""Transforma toda la geometría del Rooftop de Costa Posadas-Modelo 3D.skp al sistema ortogonal propio del edificio (U=Frente Oeste->Este, V=Frente Río->Contrafrente, Z=Altura) y extrae medidas exactas."""
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"c:\Proyecto Antigravity Edmon")
SKP_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "sketchup_importer"
SKP_FILE = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "Costa Posadas-Modelo 3D.skp"
OUT_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Terraza_Amenities"

os.add_dll_directory(str(SKP_DIR))
sys.path.insert(0, str(SKP_DIR))
import sketchup

model = sketchup.Model.from_file(str(SKP_FILE))
comp_defs = {c.name: c for c in model.component_definitions}

# 1. Inspeccionar la matriz de transformación de Componente#2 (los pisos tipo) para obtener el ángulo exacto de la torre
floors_z = []
comp2_mats = []
for inst in model.entities.instances:
    cname = inst.definition.name
    mat = np.array(inst.transform, dtype=np.float64)
    print(f"Top Instance: {cname:25s} | layer={inst.layer.name if inst.layer else None:15s} | pos=({mat[0,3]:.3f}, {mat[1,3]:.3f}, {mat[2,3]:.3f}) | X-axis=({mat[0,0]:.4f}, {mat[1,0]:.4f}) | Y-axis=({mat[0,1]:.4f}, {mat[1,1]:.4f})")
    if cname == "Componente#2":
        comp2_mats.append(mat)
    if cname in ("Componente#6", "Componente#4"):
        cdef = comp_defs[cname]
        print(f"  -> Inside {cname}: groups={cdef.entities.NumGroups()} insts={cdef.entities.NumInstances()} faces={cdef.entities.NumFaces()}")
        for sub_i in cdef.entities.instances:
            smat = mat @ np.array(sub_i.transform, dtype=np.float64)
            print(f"     SubInst: {sub_i.definition.name:22s} [{sub_i.layer.name if sub_i.layer else ''}] pos=({smat[0,3]:.2f}, {smat[1,3]:.2f}, {smat[2,3]:.2f})")
        for idx, sub_g in enumerate(cdef.entities.groups):
            smat = mat @ np.array(sub_g.transform, dtype=np.float64)
            print(f"     SubGrp#{idx}: name='{sub_g.name}' [{sub_g.layer.name if sub_g.layer else ''}] pos=({smat[0,3]:.2f}, {smat[1,3]:.2f}, {smat[2,3]:.2f}) groups={sub_g.entities.NumGroups()} insts={sub_g.entities.NumInstances()} faces={sub_g.entities.NumFaces()}")

# Ángulo del edificio a partir de Componente#2
ref_mat = comp2_mats[0]
ux, uy = ref_mat[0, 0], ref_mat[1, 0]
vx, vy = ref_mat[0, 1], ref_mat[1, 1]
norm_u = math.hypot(ux, uy)
norm_v = math.hypot(vx, vy)
ux, uy = ux / norm_u, uy / norm_u
vx, vy = vx / norm_v, vy / norm_v
angle_deg = math.degrees(math.atan2(uy, ux))
print(f"\nVector U edificio: ({ux:.6f}, {uy:.6f}) | Vector V edificio: ({vx:.6f}, {vy:.6f}) | Ángulo: {angle_deg:.3f}°")

# Punto origen de referencia (X0, Y0) de Componente#2
x0, y0 = ref_mat[0, 3], ref_mat[1, 3]

def world_to_bldg(pts_xyz):
    dx = pts_xyz[:, 0] - x0
    dy = pts_xyz[:, 1] - y0
    u = dx * ux + dy * uy
    v = dx * vx + dy * vy
    z = pts_xyz[:, 2]
    return np.column_stack([u, v, z])

def get_local_points(entities):
    pts = []
    for f in entities.faces:
        vs, _, _ = f.tessfaces
        if vs:
            pts.extend(vs)
    return pts

rooftop_records = []

def traverse_rooftop(entities, parent_mat, inherited_layer="Layer0", path="root", depth=0):
    if depth > 14:
        return
    pts = get_local_points(entities)
    if pts:
        arr = np.array(pts, dtype=np.float64)
        ones = np.ones((len(arr), 1), dtype=np.float64)
        w = (parent_mat @ np.hstack([arr, ones]).T).T[:, :3]
        if w[:, 2].max() >= 59.8 or inherited_layer.startswith("6-") or inherited_layer in ("9-Agua", "0-terraza"):
            b = world_to_bldg(w)
            mn = b.min(axis=0)
            mx = b.max(axis=0)
            rooftop_records.append({
                "layer": inherited_layer,
                "path": path,
                "verts": len(b),
                "umin": round(float(mn[0]), 3), "umax": round(float(mx[0]), 3),
                "vmin": round(float(mn[1]), 3), "vmax": round(float(mx[1]), 3),
                "zmin": round(float(mn[2]), 3), "zmax": round(float(mx[2]), 3),
                "du": round(float(mx[0] - mn[0]), 3),
                "dv": round(float(mx[1] - mn[1]), 3),
                "dz": round(float(mx[2] - mn[2]), 3),
            })

    for idx, g in enumerate(entities.groups):
        glayer = g.layer.name if g.layer else inherited_layer
        eff_layer = glayer if glayer != "Layer0" else inherited_layer
        gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
        gname = g.name if g.name else f"G{idx}"
        traverse_rooftop(g.entities, gmat, eff_layer, f"{path}/G:{gname}[{glayer}]", depth + 1)

    for idx, inst in enumerate(entities.instances):
        ilayer = inst.layer.name if inst.layer else inherited_layer
        eff_layer = ilayer if ilayer != "Layer0" else inherited_layer
        imat = parent_mat @ np.array(inst.transform, dtype=np.float64)
        cname = inst.definition.name
        cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cname.lower().endswith("_proxy") else cname)
        if cdef is not None:
            traverse_rooftop(cdef.entities, imat, eff_layer, f"{path}/I:{cname}[{ilayer}]", depth + 1)

traverse_rooftop(model.entities, np.eye(4, dtype=np.float64))

# También medir un piso tipo (Componente#2) en (U, V, Z) para tener la referencia exacta de Unidad A y Unidad B
floor_pts = []
def collect_pts(entities, parent_mat, depth=0):
    if depth > 8:
        return
    pts = get_local_points(entities)
    if pts:
        arr = np.array(pts, dtype=np.float64)
        w = (parent_mat @ np.hstack([arr, np.ones((len(arr), 1))]).T).T[:, :3]
        floor_pts.append(world_to_bldg(w))
    for g in entities.groups:
        collect_pts(g.entities, parent_mat @ np.array(g.transform, dtype=np.float64), depth + 1)
    for inst in entities.instances:
        cdef = comp_defs.get(inst.definition.name)
        if cdef:
            collect_pts(cdef.entities, parent_mat @ np.array(inst.transform, dtype=np.float64), depth + 1)

collect_pts(comp_defs["Componente#2"].entities, comp2_mats[0])
fp = np.vstack(floor_pts)
print(f"\nPlanta Tipo (Componente#2) en (U, V, Z): U=[{fp[:,0].min():.2f}, {fp[:,0].max():.2f}] (dU={fp[:,0].max()-fp[:,0].min():.2f}m) | V=[{fp[:,1].min():.2f}, {fp[:,1].max():.2f}] (dV={fp[:,1].max()-fp[:,1].min():.2f}m) | Z=[{fp[:,2].min():.2f}, {fp[:,2].max():.2f}]")

print(f"\nTotal registros Rooftop: {len(rooftop_records)}")
by_layer = defaultdict(list)
for r in rooftop_records:
    by_layer[r["layer"]].append(r)

for lyr, recs in sorted(by_layer.items()):
    umin = min(r["umin"] for r in recs)
    umax = max(r["umax"] for r in recs)
    vmin = min(r["vmin"] for r in recs)
    vmax = max(r["vmax"] for r in recs)
    zmin = min(r["zmin"] for r in recs)
    zmax = max(r["zmax"] for r in recs)
    print(f"\n=== CAPA {lyr} ({len(recs)} items) | U=[{umin:.2f}..{umax:.2f}] (dU={umax-umin:.2f}m) | V=[{vmin:.2f}..{vmax:.2f}] (dV={vmax-vmin:.2f}m) | Z=[{zmin:.2f}..{zmax:.2f}] (dZ={zmax-zmin:.2f}m) ===")
    for r in sorted(recs, key=lambda x: (x["zmin"], x["umin"], x["vmin"]))[:45]:
        print(f"  U=[{r['umin']:6.2f}..{r['umax']:6.2f}] ({r['du']:5.2f}m) | V=[{r['vmin']:6.2f}..{r['vmax']:6.2f}] ({r['dv']:5.2f}m) | Z=[{r['zmin']:6.2f}..{r['zmax']:6.2f}] ({r['dz']:5.2f}m) | {r['path']}")

with open(OUT_DIR / "data" / "rooftop_aligned_uvz.json", "w", encoding="utf-8") as f:
    json.dump({
        "origin_xy": [x0, y0],
        "u_axis": [ux, uy],
        "v_axis": [vx, vy],
        "angle_deg": angle_deg,
        "planta_tipo_uvz": {
            "umin": round(float(fp[:,0].min()), 3), "umax": round(float(fp[:,0].max()), 3),
            "vmin": round(float(fp[:,1].min()), 3), "vmax": round(float(fp[:,1].max()), 3),
        },
        "records": rooftop_records
    }, f, ensure_ascii=False, indent=2)
