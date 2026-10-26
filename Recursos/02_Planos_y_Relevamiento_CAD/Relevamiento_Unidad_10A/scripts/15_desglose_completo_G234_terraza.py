"""Extrae y rota ortogonalmente (-7.904°) todos los subgrupos e instancias de G234[0-terraza] en Costa Posadas-Modelo 3D.skp, lista materiales y genera un plano 2D de inspección de toda la terraza."""
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Circle, Rectangle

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

# Vector exacto de la fachada del edificio a partir de BASE 3D.dwg#2 / columnas de pérgola
# En el mundo SKP, de Oeste (x=-50.4, y=-61.26) a Este (x=-23.35, y=-57.35):
# dx = +27.04, dy = +3.91 -> u_vec = (0.990502, 0.137497) ... verifiquemos signo exacto con G8 y G21 de 6-Columnas
g234 = list(model.entities.groups)[234]
print(f"Grupo 234 layer: {g234.layer.name if g234.layer else None}, groups={g234.entities.NumGroups()}, insts={g234.entities.NumInstances()}, faces={g234.entities.NumFaces()}")

def get_faces_and_mats(entities, parent_mat, inherited_mat="Default"):
    pts_all = []
    polys_2d = []
    mats = set()
    for f in entities.faces:
        mname = f.material.name if f.material else inherited_mat
        mats.add(mname)
        vs, tris, _ = f.tessfaces
        if vs:
            arr = np.array(vs, dtype=np.float64)
            w = (parent_mat @ np.hstack([arr, np.ones((len(arr), 1))]).T).T[:, :3]
            pts_all.append(w)
            for t in tris:
                polys_2d.append((w[list(t)], mname))
    return pts_all, polys_2d, mats

def collect_subtree(entities, parent_mat, inherited_layer="Layer0", inherited_mat="Default", depth=0):
    pts_list, polys_list, mats_set = get_faces_and_mats(entities, parent_mat, inherited_mat)
    layers_set = {inherited_layer} if pts_list else set()
    for g in entities.groups:
        glayer = g.layer.name if g.layer and g.layer.name != "Layer0" else inherited_layer
        gmat_name = g.material.name if g.material else inherited_mat
        gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
        p, pl, m, l = collect_subtree(g.entities, gmat, glayer, gmat_name, depth + 1)
        pts_list.extend(p)
        polys_list.extend(pl)
        mats_set.update(m)
        layers_set.update(l)
    for inst in entities.instances:
        ilayer = inst.layer.name if inst.layer and inst.layer.name != "Layer0" else inherited_layer
        imat_name = inst.material.name if inst.material else inherited_mat
        imat = parent_mat @ np.array(inst.transform, dtype=np.float64)
        cname = inst.definition.name
        cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cname.lower().endswith("_proxy") else cname)
        if cdef is not None and depth < 10:
            p, pl, m, l = collect_subtree(cdef.entities, imat, ilayer, imat_name, depth + 1)
            pts_list.extend(p)
            polys_list.extend(pl)
            mats_set.update(m)
            layers_set.update(l)
    return pts_list, polys_list, mats_set, layers_set

g234_mat = np.array(g234.transform, dtype=np.float64)

# Hallar centros exactos de G8 (Columna Oeste) y G21 (Columna Este) en mundo para calibrar el eje U
subgroups = list(g234.entities.groups)
pts_g8, _, _, _ = collect_subtree(subgroups[8].entities, g234_mat @ np.array(subgroups[8].transform, dtype=np.float64))
pts_g21, _, _, _ = collect_subtree(subgroups[21].entities, g234_mat @ np.array(subgroups[21].transform, dtype=np.float64))
c8 = np.vstack(pts_g8).mean(axis=0)
c21 = np.vstack(pts_g21).mean(axis=0)
du_vec = c21[:2] - c8[:2]
u_len = np.linalg.norm(du_vec)
ux, uy = du_vec[0] / u_len, du_vec[1] / u_len
# Vector V perpendicular (hacia el frente/río = Norte-Noreste)
# En SKP, la piscina (9-Agua) está en Y ~ -55.7 y las columnas en Y ~ -59.3, es decir, hacia el Río Y aumenta (+Y).
vx, vy = -uy, ux
print(f"Calibración por columnas G8->G21: dist={u_len:.4f}m | U=({ux:.6f}, {uy:.6f}) | V_rio=({vx:.6f}, {vy:.6f}) | ángulo={math.degrees(math.atan2(uy, ux)):.3f}°")

# Recolectar todos los hijos directos de G234 (grupos e instancias) + los conductos de 4-Parrillas (G229 y G230)
all_G = list(model.entities.groups)
items_summary = []
all_rooftop_pts = []

raw_children = []
for idx, g in enumerate(g234.entities.groups):
    glayer = g.layer.name if g.layer else "Layer0"
    gmat_name = g.material.name if g.material else "Default"
    mat = g234_mat @ np.array(g.transform, dtype=np.float64)
    p, pl, m, l = collect_subtree(g.entities, mat, glayer, gmat_name)
    if p:
        pts = np.vstack(p)
        all_rooftop_pts.append(pts)
        raw_children.append((f"G{idx}:{g.name}", glayer, sorted(l), sorted(m), pts, pl))

for idx, inst in enumerate(g234.entities.instances):
    ilayer = inst.layer.name if inst.layer else "Layer0"
    imat_name = inst.material.name if inst.material else "Default"
    mat = g234_mat @ np.array(inst.transform, dtype=np.float64)
    cname = inst.definition.name
    cdef = comp_defs.get(cname)
    if cdef:
        p, pl, m, l = collect_subtree(cdef.entities, mat, ilayer, imat_name)
        if p:
            pts = np.vstack(p)
            all_rooftop_pts.append(pts)
            raw_children.append((f"I{idx}:{cname}", ilayer, sorted(l), sorted(m), pts, pl))

# Agregar G229 y G230 (conductos de parrillas que llegan a Z=66.50)
for g_idx in (229, 230):
    g = all_G[g_idx]
    mat = np.array(g.transform, dtype=np.float64)
    p, pl, m, l = collect_subtree(g.entities, mat, g.layer.name if g.layer else "Layer0")
    if p:
        pts = np.vstack(p)
        raw_children.append((f"RootG{g_idx}:Parrillas", "4-Parrillas", sorted(l), sorted(m), pts, pl))

full_pts = np.vstack(all_rooftop_pts)
# Punto origen (U=0 en el borde Oeste de la losa de terraza, V=0 en el borde Sur/Contrafrente de la losa)
u_all = full_pts[:, 0] * ux + full_pts[:, 1] * uy
v_all = full_pts[:, 0] * vx + full_pts[:, 1] * vy
u0 = float(u_all.min())
v0 = float(v_all.min())

def to_uvz(pts):
    u = (pts[:, 0] * ux + pts[:, 1] * uy) - u0
    v = (pts[:, 0] * vx + pts[:, 1] * vy) - v0
    z = pts[:, 2]
    return np.column_stack([u, v, z])

print(f"\nDimensiones Globales Terraza (G234): Ancho U = {u_all.max()-u0:.3f} m | Profundidad V (Sur->Río) = {v_all.max()-v0:.3f} m | Z = [{full_pts[:,2].min():.2f}..{full_pts[:,2].max():.2f}]")
print("\n=== INVENTARIO COMPLETO DE SUBGRUPOS E INSTANCIAS EN TERRAZA (G234) ===")

fig, ax = plt.subplots(figsize=(18, 12), dpi=200)
ax.set_facecolor("#f8fafc")

color_map = {
    "0-LOSA": ("#e2e8f0", "#64748b", 0.5, 1),
    "0-terraza": ("#cbd5e1", "#334155", 0.7, 3),
    "6-mamp": ("#94a3b8", "#1e293b", 0.85, 4),
    "6-Carp. Terraza": ("#38bdf8", "#0284c7", 0.8, 5),
    "6-Columnas": ("#f97316", "#c2410c", 0.95, 7),
    "6-ASC": ("#a855f7", "#6b21a8", 0.75, 4),
    "6-Reposeras": ("#facc15", "#a16207", 0.9, 6),
    "9-Agua": ("#0ea5e9", "#0369a1", 0.65, 2),
    "4-Parrillas": ("#1e293b", "#0f172a", 0.95, 8),
}

for cid, lyr, sub_lyrs, mats, pts, polys in raw_children:
    uvz = to_uvz(pts)
    mn = uvz.min(axis=0)
    mx = uvz.max(axis=0)
    du, dv, dz = mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]
    eff_lyr = sub_lyrs[0] if len(sub_lyrs) == 1 else lyr
    rec = {
        "id": cid,
        "layer": eff_lyr,
        "sub_layers": sub_lyrs,
        "materials": mats,
        "umin": round(float(mn[0]), 3), "umax": round(float(mx[0]), 3),
        "vmin": round(float(mn[1]), 3), "vmax": round(float(mx[1]), 3),
        "zmin": round(float(mn[2]), 3), "zmax": round(float(mx[2]), 3),
        "du": round(float(du), 3), "dv": round(float(dv), 3), "dz": round(float(dz), 3),
    }
    items_summary.append(rec)
    print(f"  {cid:26s} | lyr={str(sub_lyrs):22s} | U=[{mn[0]:6.2f}..{mx[0]:6.2f}] ({du:5.2f}m) | V=[{mn[1]:6.2f}..{mx[1]:6.2f}] ({dv:5.2f}m) | Z=[{mn[2]:6.2f}..{mx[2]:6.2f}] ({dz:5.2f}m) | mats={mats}")

    # Dibujar bbox o polígonos en el plano 2D
    fc, ec, alpha, zord = color_map.get(eff_lyr, ("#94a3b8", "#334155", 0.6, 3))
    if "Agua" in mats or "9-Agua" in sub_lyrs or any("water" in m.lower() or "agua" in m.lower() for m in mats):
        fc, ec, alpha, zord = color_map["9-Agua"]
    # Filtrar la pérgola superior (Z > 64.8) para dibujarla con borde punteado
    if mn[2] >= 64.6:
        rect = Rectangle((mn[0], mn[1]), du, dv, facecolor="none", edgecolor="#dc2626", linestyle="--", linewidth=1.2, zorder=9)
        ax.add_patch(rect)
    else:
        rect = Rectangle((mn[0], mn[1]), du, dv, facecolor=fc, edgecolor=ec, alpha=alpha, linewidth=0.8, zorder=zord)
        ax.add_patch(rect)
    if du * dv > 0.05 and not cid.startswith("I"):
        cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
        ax.text(cx, cy, cid.split(":")[0], fontsize=6, ha="center", va="center", color="#0f172a", zorder=10)

ax.set_xlim(-1.5, 31.5)
ax.set_ylim(-1.5, 21.5)
ax.set_aspect("equal")
ax.grid(True, linestyle=":", alpha=0.5)
ax.set_xlabel("Eje U (Oeste -> Este, metros)")
ax.set_ylabel("Eje V (Contrafrente Sur -> Frente Río Paraná NE, metros)")
ax.set_title("Relevamiento Ortogonal 2D de G234[0-terraza] extraído de Costa Posadas-Modelo 3D.skp")
fig.tight_layout()
fig.savefig(OUT_DIR / "img" / "debug_rooftop_skp_plan.png")
plt.close(fig)

with open(OUT_DIR / "data" / "g234_terraza_inventario.json", "w", encoding="utf-8") as f:
    json.dump(items_summary, f, ensure_ascii=False, indent=2)
print("Plano guardado en debug_rooftop_skp_plan.png")
