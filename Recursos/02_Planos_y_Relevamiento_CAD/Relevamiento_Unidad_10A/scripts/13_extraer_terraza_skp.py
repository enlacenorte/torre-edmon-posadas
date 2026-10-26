"""Extrae la jerarquía completa, bounding boxes en espacio mundial y geometría del Rooftop / Terraza desde Costa Posadas-Modelo 3D.skp usando sketchup.cp314-win_amd64.pyd sin abrir Blender."""
import json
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
print(f"Total Component Definitions: {len(comp_defs)}")
for name, c in list(comp_defs.items()):
    if any(k in name.lower() for k in ["dwg", "corte", "terraz", "pileta", "piscina", "gym", "sum", "piso", "planta", "componente", "entrep", "base", "vista", "parrilla", "columna", "reposera"]):
        print(f"  CompDef: {name:35s} | faces={c.entities.NumFaces()} edges={c.entities.NumEdges()} groups={c.entities.NumGroups()} insts={c.entities.NumInstances()}")

# Función para obtener puntos locales de un contenedor entities
def get_local_points(entities):
    pts = []
    for f in entities.faces:
        vs, _, _ = f.tessfaces
        if vs:
            pts.extend(vs)
    return pts

layer_bounds = {}
rooftop_items = []
all_top_items = []

def update_bbox(d, key, pts_world):
    if len(pts_world) == 0:
        return
    mn = pts_world.min(axis=0)
    mx = pts_world.max(axis=0)
    if key not in d:
        d[key] = [mn, mx, len(pts_world)]
    else:
        d[key][0] = np.minimum(d[key][0], mn)
        d[key][1] = np.maximum(d[key][1], mx)
        d[key][2] += len(pts_world)

def traverse(entities, parent_mat, inherited_layer="Layer0", path="root", depth=0):
    if depth > 12:
        return
    pts = get_local_points(entities)
    if pts:
        arr = np.array(pts, dtype=np.float64)
        ones = np.ones((len(arr), 1), dtype=np.float64)
        hom = np.hstack([arr, ones])
        w = (parent_mat @ hom.T).T[:, :3]
        update_bbox(layer_bounds, inherited_layer, w)
        zmin, zmax = float(w[:, 2].min()), float(w[:, 2].max())
        if zmax > 34.0 or inherited_layer.startswith("6-") or inherited_layer in ("9-Agua", "0-terraza", "1-CAD CORTE", "1-CAD ENTREP", "1-PRIMERO", "1-VISTA FRENTE"):
            mn = w.min(axis=0)
            mx = w.max(axis=0)
            rooftop_items.append({
                "path": path,
                "layer": inherited_layer,
                "n_verts": len(w),
                "xmin": round(float(mn[0]), 3), "xmax": round(float(mx[0]), 3),
                "ymin": round(float(mn[1]), 3), "ymax": round(float(mx[1]), 3),
                "zmin": round(float(mn[2]), 3), "zmax": round(float(mx[2]), 3),
                "dx": round(float(mx[0] - mn[0]), 3),
                "dy": round(float(mx[1] - mn[1]), 3),
                "dz": round(float(mx[2] - mn[2]), 3),
            })

    for idx, g in enumerate(entities.groups):
        glayer = g.layer.name if g.layer else inherited_layer
        eff_layer = glayer if glayer != "Layer0" else inherited_layer
        gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
        gname = g.name if g.name else f"G{idx}"
        traverse(g.entities, gmat, eff_layer, f"{path}/G:{gname}[{glayer}]", depth + 1)

    for idx, inst in enumerate(entities.instances):
        ilayer = inst.layer.name if inst.layer else inherited_layer
        eff_layer = ilayer if ilayer != "Layer0" else inherited_layer
        imat = parent_mat @ np.array(inst.transform, dtype=np.float64)
        cname = inst.definition.name
        cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cname.lower().endswith("_proxy") else cname)
        if cdef is not None:
            traverse(cdef.entities, imat, eff_layer, f"{path}/I:{cname}[{ilayer}]", depth + 1)

traverse(model.entities, np.eye(4, dtype=np.float64))

print("\n=== BOUNDING BOX POR CAPA (METROS) ===")
for lyr, (mn, mx, cnt) in sorted(layer_bounds.items()):
    print(f"  {lyr:20s} | verts={cnt:7d} | X=[{mn[0]:7.2f}, {mx[0]:7.2f}] (dX={mx[0]-mn[0]:6.2f}) | Y=[{mn[1]:7.2f}, {mx[1]:7.2f}] (dY={mx[1]-mn[1]:6.2f}) | Z=[{mn[2]:6.2f}, {mx[2]:6.2f}] (dZ={mx[2]-mn[2]:6.2f})")

print(f"\n=== ELEMENTOS EN TERRAZA / ROOFTOP (Z > 34m o Capas 6-/9-/0-terraza): {len(rooftop_items)} ===")
for item in sorted(rooftop_items, key=lambda x: (x["layer"], x["zmin"], x["xmin"]))[:120]:
    print(f"  [{item['layer']:15s}] Z=[{item['zmin']:6.2f}..{item['zmax']:6.2f}] X=[{item['xmin']:6.2f}..{item['xmax']:6.2f}] Y=[{item['ymin']:6.2f}..{item['ymax']:6.2f}] dims=({item['dx']:.2f}x{item['dy']:.2f}x{item['dz']:.2f}) | {item['path']}")

with open(OUT_DIR / "data" / "skp_rooftop_items.json", "w", encoding="utf-8") as f:
    json.dump({
        "layer_bounds": {k: {"min": [round(float(x), 3) for x in v[0]], "max": [round(float(x), 3) for x in v[1]], "verts": v[2]} for k, v in layer_bounds.items()},
        "rooftop_items": rooftop_items
    }, f, ensure_ascii=False, indent=2)
print("Guardado skp_rooftop_items.json")
