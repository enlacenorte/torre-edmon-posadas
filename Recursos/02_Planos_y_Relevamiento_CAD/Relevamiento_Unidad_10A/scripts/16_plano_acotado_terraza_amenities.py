"""
16_plano_acotado_terraza_amenities.py
Extrae la geometría 3D exacta (mallas trianguladas) de G234[0-terraza] + RootG229/230 en Costa Posadas-Modelo 3D.skp,
y genera la Lámina Técnica Maestra sin solapamientos: plano_relevamiento_terraza_y_amenities.png
"""
import json
import math
import os
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Circle, Rectangle, FancyBboxPatch
from matplotlib.collections import PolyCollection
import matplotlib.image as mpimg

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"c:\Proyecto Antigravity Edmon")
SKP_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "sketchup_importer"
SKP_FILE = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "Costa Posadas-Modelo 3D.skp"
OUT_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Terraza_Amenities"
OUT_IMG = OUT_DIR / "img" / "plano_relevamiento_terraza_y_amenities.png"

os.add_dll_directory(str(SKP_DIR))
sys.path.insert(0, str(SKP_DIR))
import sketchup

model = sketchup.Model.from_file(str(SKP_FILE))
comp_defs = {c.name: c for c in model.component_definitions}
all_G = list(model.entities.groups)
g234 = all_G[234]
g234_mat = np.array(g234.transform, dtype=np.float64)

def get_faces_and_mats(entities, parent_mat, inherited_mat="Default"):
    pts_all = []
    polys_3d = []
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
                polys_3d.append((w[list(t)], mname))
    return pts_all, polys_3d, mats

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

subgroups = list(g234.entities.groups)
pts_g8, _, _, _ = collect_subtree(subgroups[8].entities, g234_mat @ np.array(subgroups[8].transform, dtype=np.float64))
pts_g21, _, _, _ = collect_subtree(subgroups[21].entities, g234_mat @ np.array(subgroups[21].transform, dtype=np.float64))
c8 = np.vstack(pts_g8).mean(axis=0)
c21 = np.vstack(pts_g21).mean(axis=0)
du_vec = c21[:2] - c8[:2]
u_len = np.linalg.norm(du_vec)
ux, uy = du_vec[0] / u_len, du_vec[1] / u_len
vx, vy = -uy, ux

raw_children = []
all_rooftop_pts = []
for idx, g in enumerate(subgroups):
    glayer = g.layer.name if g.layer else "Layer0"
    gmat_name = g.material.name if g.material else "Default"
    mat = g234_mat @ np.array(g.transform, dtype=np.float64)
    p, pl, m, l = collect_subtree(g.entities, mat, glayer, gmat_name)
    if p:
        pts = np.vstack(p)
        all_rooftop_pts.append(pts)
        raw_children.append((f"G{idx}", g.name, glayer, sorted(l), sorted(m), pts, pl))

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
            raw_children.append((f"I{idx}", cname, ilayer, sorted(l), sorted(m), pts, pl))

for g_idx in (229, 230):
    g = all_G[g_idx]
    mat = np.array(g.transform, dtype=np.float64)
    p, pl, m, l = collect_subtree(g.entities, mat, g.layer.name if g.layer else "Layer0")
    if p:
        pts = np.vstack(p)
        raw_children.append((f"RootG{g_idx}", "Parrillas", "4-Parrillas", sorted(l), sorted(m), pts, pl))

full_pts = np.vstack(all_rooftop_pts)
u0 = float((full_pts[:, 0] * ux + full_pts[:, 1] * uy).min())
v0 = float((full_pts[:, 0] * vx + full_pts[:, 1] * vy).min())

def to_uvz(pts):
    u = (pts[:, 0] * ux + pts[:, 1] * uy) - u0
    v = (pts[:, 0] * vx + pts[:, 1] * vy) - v0
    z = pts[:, 2]
    return np.column_stack([u, v, z])

by_id = {cid: (name, glayer, sub_lyrs, mats, to_uvz(pts), [(to_uvz(tri), tm) for tri, tm in pl])
         for cid, name, glayer, sub_lyrs, mats, pts, pl in raw_children}

# ==============================================================================
# RENDERIZADO DE LA LÁMINA TÉCNICA MAESTRA (3960 x 2880 px)
# ==============================================================================
fig = plt.figure(figsize=(22, 16.5), dpi=180, facecolor="#0f172a")
gs = fig.add_gridspec(2, 2, height_ratios=[1.65, 1.0], width_ratios=[1.12, 1.0],
                      left=0.03, right=0.97, top=0.905, bottom=0.025, hspace=0.17, wspace=0.11)

# Encabezado Maestro sin solapamientos
fig.text(0.03, 0.968, "RELEVAMIENTO ARQUITECTÓNICO INTEGRAL — AZOTEA / ROOFTOP (PISO 14) Y AMENITIES",
         fontsize=14.5, fontweight="bold", color="#f8fafc", family="sans-serif")
fig.text(0.03, 0.946, "TORRE EDMON (COSTA POSADAS) • Modelo 3D Oficial (Costa Posadas-Modelo 3D.skp • G234[0-terraza]) + Planimetría CAD + Planilla KURI_180220",
         fontsize=9.8, color="#94a3b8", family="sans-serif")
fig.text(0.97, 0.968, "COTA AZOTEA: NPT +47,00 m (Z_SKP = 62,37 m)  |  CORONAMIENTO: NPT +55,97 m (Z_SKP = 71,35 m)",
         fontsize=10.0, fontweight="bold", color="#38bdf8", ha="right", family="monospace")
fig.text(0.97, 0.946, "Calle Beato Roque González • Posadas, Misiones  |  Orientación Frente Piscina: 47,1° NE (Río Paraná)",
         fontsize=9.5, color="#cbd5e1", ha="right", family="sans-serif")

# ------------------------------------------------------------------------------
# PANEL A (SUPERIOR COMPLETO): PLANTA ORTOGONAL ACOTADA DE LA TERRAZA (PISO 14)
# ------------------------------------------------------------------------------
ax_plan = fig.add_subplot(gs[0, :])
ax_plan.set_facecolor("#f8fafc")
ax_plan.set_title("A. PLANTA ARQUITECTÓNICA ACOTADA — AZOTEA / ROOFTOP (PISO 14 • NPT +47,00 m)  [Fuente: G234[0-terraza] en Costa Posadas-Modelo 3D.skp]",
                  fontsize=11.5, fontweight="bold", color="#f8fafc", loc="left", pad=10,
                  bbox=dict(boxstyle="round,pad=0.38", facecolor="#1e293b", edgecolor="#38bdf8", lw=1.2))

def add_tris_2d(ax, cid, fc, ec="none", alpha=1.0, lw=0.3, zord=2, z_filter=None):
    if cid not in by_id:
        return
    _, _, _, _, _, tris = by_id[cid]
    verts_2d = []
    for tri, tm in tris:
        if z_filter is not None and not z_filter(tri[:, 2]):
            continue
        verts_2d.append(tri[:, :2])
    if verts_2d:
        pc = PolyCollection(verts_2d, facecolors=fc, edgecolors=ec, linewidths=lw, alpha=alpha, zorder=zord)
        ax.add_collection(pc)

# 1. Losa estructural base (G46: 28.91 x 17.29 m)
add_tris_2d(ax_plan, "G46", fc="#e2e8f0", ec="#cbd5e1", alpha=0.55, lw=0.2, zord=1)

# 2. Espejo de agua de la Piscina (G20: 25.00 x 3.30 m en 'T', 49.75 m² netos, Z=62.23 m)
add_tris_2d(ax_plan, "G20", fc="#0284c7", ec="#0369a1", alpha=0.88, lw=0.4, zord=2)

# 2b. Escaleras sumergidas de la piscina (en G4 entre Z=60.97 y Z=62.20 m)
add_tris_2d(ax_plan, "G4", fc="#38bdf8", ec="#0c4a6e", alpha=0.75, lw=0.5, zord=2.5,
            z_filter=lambda z: z.max() < 62.30 and z.min() > 61.10)

# 3. Deck / Piso de Terraza e Islas de Solárium (G4 a Z=62.37 m y G33 bordes a Z=62.57 m)
add_tris_2d(ax_plan, "G4", fc="#cbd5e1", ec="#94a3b8", alpha=0.95, lw=0.3, zord=3,
            z_filter=lambda z: z.max() >= 62.30 and z.min() <= 62.45)
add_tris_2d(ax_plan, "G33", fc="#94a3b8", ec="#475569", alpha=0.9, lw=0.4, zord=4)

# 4. Destacar pisos interiores de Pabellón Oeste (Gym), Núcleo Central y Pabellón Este (SUM/Quincho)
ax_plan.add_patch(Rectangle((1.74, 0.30), 8.99, 6.50, facecolor="#fef3c7", edgecolor="#d97706", alpha=0.65, lw=1.2, zorder=3.5))
ax_plan.add_patch(Rectangle((10.73, 0.11), 9.13, 6.74, facecolor="#f1f5f9", edgecolor="#475569", alpha=0.85, lw=1.2, zorder=3.5))
ax_plan.add_patch(Rectangle((10.92, 0.11), 8.45, 3.04, facecolor="#e2e8f0", edgecolor="#64748b", alpha=0.9, lw=1.0, zorder=3.6))
ax_plan.add_patch(Rectangle((10.67, 3.01), 9.11, 3.90, facecolor="none", edgecolor="#7c3aed", lw=1.4, linestyle=":", zorder=8.5))
ax_plan.add_patch(Rectangle((19.86, 0.30), 7.24, 6.50, facecolor="#dcfce7", edgecolor="#16a34a", alpha=0.65, lw=1.2, zorder=3.5))

# 5. Muros de mampostería en planta (G19, G34, G52, G55 y pilares)
for m_id in ["G19", "G34", "G52", "G55", "G28", "G30", "G31", "G43", "G44", "G48", "G49"]:
    add_tris_2d(ax_plan, m_id, fc="#334155", ec="#0f172a", alpha=0.95, lw=0.5, zord=5)

# 6. Volúmenes técnicos / Plenos de Ascensores en terraza (G25 Oeste y G6 Este, h=1.50m)
for asc_id in ["G25", "G6"]:
    _, _, _, _, uvz, _ = by_id[asc_id]
    mn, mx = uvz.min(axis=0), uvz.max(axis=0)
    ax_plan.add_patch(Rectangle((mn[0], mn[1]), mx[0]-mn[0], mx[1]-mn[1],
                                facecolor="#c084fc", edgecolor="#581c87", alpha=0.85, lw=1.5, hatch="//", zorder=6))

# 7. Carpinterías vidriadas corredizas (6-Carp. Terraza) y Puerta central G15
for cid, name, glayer, sub_lyrs, mats, pts, pl in raw_children:
    if "6-Carp. Terraza" in sub_lyrs and by_id[cid][4][:, 2].min() < 64.5:
        uvz = by_id[cid][4]
        mn, mx = uvz.min(axis=0), uvz.max(axis=0)
        ax_plan.add_patch(Rectangle((mn[0], mn[1]), mx[0]-mn[0], mx[1]-mn[1],
                                    facecolor="#38bdf8", edgecolor="#0369a1", alpha=0.95, lw=1.1, zorder=6.5))
uvz_15 = by_id["G15"][4]
mn15, mx15 = uvz_15.min(axis=0), uvz_15.max(axis=0)
ax_plan.add_patch(Rectangle((mn15[0], mn15[1]), mx15[0]-mn15[0], mx15[1]-mn15[1],
                            facecolor="#f97316", edgecolor="#9a3412", alpha=0.95, lw=1.4, zorder=7))

# 8. Mobiliario: 8 Reposeras (6-Reposeras), 2 Comedores Exteriores (I4, I7), 2 Jardineras (I37, I38)
for cid, name, glayer, sub_lyrs, mats, pts, pl in raw_children:
    if "6-Reposeras" in sub_lyrs:
        uvz = by_id[cid][4]
        mn, mx = uvz.min(axis=0), uvz.max(axis=0)
        ax_plan.add_patch(FancyBboxPatch((mn[0], mn[1]), mx[0]-mn[0], mx[1]-mn[1],
                                         boxstyle="round,pad=0.02,rounding_size=0.08",
                                         facecolor="#facc15", edgecolor="#854d0e", alpha=0.95, lw=1.0, zorder=7))
        ax_plan.add_patch(Rectangle((mn[0]+0.08, mn[1]+0.08), (mx[0]-mn[0])-0.16, 0.35,
                                    facecolor="#fef08a", edgecolor="#854d0e", lw=0.6, zorder=7.2))
    elif "Outdoor Table Set" in name:
        add_tris_2d(ax_plan, cid, fc="#fdba74", ec="#9a3412", alpha=0.9, lw=0.4, zord=6.8)
    elif "House+plant" in name:
        uvz = by_id[cid][4]
        mn, mx = uvz.min(axis=0), uvz.max(axis=0)
        ax_plan.add_patch(Rectangle((mn[0], mn[1]), mx[0]-mn[0], mx[1]-mn[1],
                                    facecolor="#4ade80", edgecolor="#166534", alpha=0.95, lw=1.2, zorder=7))

# 9. 5 Columnas cilíndricas de la pérgola (6-Columnas: G8, G45, G14, G3, G21)
col_centers = []
for col_id in ["G8", "G45", "G14", "G3", "G21"]:
    uvz = by_id[col_id][4]
    cu, cv = (uvz[:, 0].min() + uvz[:, 0].max()) / 2, (uvz[:, 1].min() + uvz[:, 1].max()) / 2
    col_centers.append((col_id, cu, cv))
    ax_plan.add_patch(Circle((cu, cv), radius=0.18, facecolor="#ef4444", edgecolor="#7f1d1d", lw=1.4, zorder=9))

# 10. Conductos de Extracción de Parrillas (RootG229 y RootG230)
for r_id in ["RootG229", "RootG230"]:
    uvz = by_id[r_id][4]
    mn, mx = uvz.min(axis=0), uvz.max(axis=0)
    ax_plan.add_patch(Rectangle((mn[0], mn[1]), mx[0]-mn[0], mx[1]-mn[1],
                                facecolor="#1e293b", edgecolor="#f8fafc", alpha=0.95, lw=1.3, zorder=8))

# 11. Proyección de Pérgola Casetonada (G89 viguetas + G80 borde)
add_tris_2d(ax_plan, "G89", fc="none", ec="#64748b", alpha=0.45, lw=0.4, zord=4.5)
ax_plan.add_patch(Rectangle((0.12, 6.85), 28.68, 3.46, facecolor="none", edgecolor="#ef4444", linestyle="--", lw=1.3, zorder=8.2))

# ------------------------------------------------------------------------------
# ANOTACIONES Y COTAS EN PANEL A (SIN SOLAPAMIENTOS)
# ------------------------------------------------------------------------------
def draw_dim(ax, u1, v1, u2, v2, text, offset=0.0, text_offset=(0, 0), color="#0f172a", fontsize=7.8, lw=1.0, zord=12):
    dx, dy = u2 - u1, v2 - v1
    L = math.hypot(dx, dy)
    if L == 0:
        return
    nx, ny = -dy / L, dx / L
    p1 = (u1 + nx * offset, v1 + ny * offset)
    p2 = (u2 + nx * offset, v2 + ny * offset)
    ax.annotate("", xy=p2, xytext=p1,
                arrowprops=dict(arrowstyle="<->", color=color, lw=lw, shrinkA=0, shrinkB=0), zorder=zord)
    if abs(offset) > 0.05:
        ax.plot([u1, p1[0]], [v1, p1[1]], color=color, lw=0.6, ls=":", zorder=zord-1)
        ax.plot([u2, p2[0]], [v2, p2[1]], color=color, lw=0.6, ls=":", zorder=zord-1)
    mx, my = (p1[0] + p2[0]) / 2 + text_offset[0], (p1[1] + p2[1]) / 2 + text_offset[1]
    ax.text(mx, my, text, fontsize=fontsize, fontweight="bold", color=color, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.16", facecolor="#ffffff", edgecolor=color, alpha=0.94, lw=0.7), zorder=zord+1)

# Cotas Globales Superiores (Frente NE Río Paraná)
draw_dim(ax_plan, 0.48, 14.86, 28.43, 14.86, "ANCHO ÚTIL TERRAZA (G4): 27,95 m  (Losa total G46: 28,91 m)", offset=2.45, color="#0f172a", fontsize=8.3, lw=1.3)
draw_dim(ax_plan, 1.96, 14.66, 26.96, 14.66, "PISCINA BORDE INFINITO (G20): 25,00 m frente total (8,80 m O. + 7,76 m Centro + 8,44 m E.)", offset=1.80, text_offset=(-4.8, 0.0), color="#0369a1", fontsize=8.0, lw=1.2)

# Cotas Verticales Izquierda (Oeste) y Derecha (Este)
draw_dim(ax_plan, 0.48, 0.11, 0.48, 14.86, "PROF. TERRAZA\n14,75 m", offset=-1.35, color="#0f172a", fontsize=7.8, lw=1.2)
draw_dim(ax_plan, 28.43, 0.30, 28.43, 6.80, "PABELLÓN\n6,50 m\n(Carp. 6,31 m)", offset=-1.35, color="#15803d", fontsize=7.4)
draw_dim(ax_plan, 28.43, 6.80, 28.43, 10.31, "GALERÍA\nPÉRGOLA\n3,51 m", offset=-1.35, color="#b91c1c", fontsize=7.4)
draw_dim(ax_plan, 28.43, 10.31, 28.43, 14.66, "SOLÁRIUM +\nPISCINA\n4,35 m", offset=-1.35, color="#0369a1", fontsize=7.4)

# Cotas de la Piscina en 'T': Canal lateral (1,40 m) y Cuenco central (3,30 m)
draw_dim(ax_plan, 8.80, 13.26, 8.80, 14.66, "Canal: 1,40 m", offset=0.0, color="#0c4a6e", fontsize=6.8)
draw_dim(ax_plan, 10.76, 11.36, 18.52, 11.36, "Cuenco Central: 7,76 × 3,30 m (2 Escaleras 4×0,30m)", offset=-0.42, color="#0369a1", fontsize=7.0)

# Cotas Inferiores (Frente Sur / Contrafrente de los 3 Volúmenes Cubiertos, escalonadas para cero colisión)
draw_dim(ax_plan, 1.64, 0.11, 10.73, 0.11, "PABELLÓN OESTE (GYM): 9,09 m ext. (8,90 m útiles)", offset=-0.85, color="#b45309", fontsize=7.6)
draw_dim(ax_plan, 10.73, 0.11, 19.86, 0.11, "NÚCLEO CENTRAL: 9,13 m (G19: 9,38 m)", offset=-1.45, color="#334155", fontsize=7.6)
draw_dim(ax_plan, 19.86, 0.11, 27.19, 0.11, "PABELLÓN ESTE (SUM/QUINCHO): 7,33 m ext. (7,00 m útiles)", offset=-0.85, color="#15803d", fontsize=7.6)

# Etiquetas de Recintos y Equipamiento en Planta
ax_plan.text(6.15, 3.55, "PABELLÓN VIDRIADO OESTE\nGIMNASIO PANORÁMICO (FITNESS CENTER)\n~ 56,07 m² cubiertos climatizados (Piso madera clara)\nCarpintería corrediza en 'L' (8,75 × 6,29 m • h=2,31 m)\n[Folleto pág. 31–32 / 6-Carp. Terraza]",
             fontsize=7.9, fontweight="bold", color="#78350f", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.32", facecolor="#fef3c7", edgecolor="#d97706", alpha=0.94, lw=1.1), zorder=11)

# Sub-recintos exactos de G19
ax_plan.text(11.84, 5.15, "Sanitarios\n2,23×4,32 m\n(9,63 m²)",
             fontsize=6.7, fontweight="bold", color="#1e293b", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#f8fafc", edgecolor="#64748b", alpha=0.92, lw=0.8), zorder=11)

ax_plan.text(14.17, 5.55, "Hall / Acceso\n2,42×2,43 m\n(G19)",
             fontsize=6.7, fontweight="bold", color="#1e293b", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#f8fafc", edgecolor="#64748b", alpha=0.92, lw=0.8), zorder=11)

ax_plan.text(17.62, 5.55, "Office / Apoyo Quincho\n4,48 × 2,43 m (10,89 m²)\n+ Sala Máq. arriba (Z=+71,35m)",
             fontsize=6.7, fontweight="bold", color="#3b0764", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#faf5ff", edgecolor="#7c3aed", alpha=0.92, lw=0.8), zorder=11)

ax_plan.text(15.15, 1.60, "CAJA DE ESCALERA Y PLENOS TÉCNICOS (G34: 8,45 × 3,04 m = 25,69 m²)",
             fontsize=7.1, fontweight="bold", color="#334155", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.2", facecolor="#e2e8f0", edgecolor="#475569", alpha=0.94, lw=0.8), zorder=11)

ax_plan.text(23.50, 3.55, "PABELLÓN VIDRIADO ESTE\nQUINCHO / SUM SOCIAL CLIMATIZADO\n~ 44,17 m² cubiertos climatizados (Piso madera clara)\nCarpintería corrediza en 'L' (7,00 × 6,31 m • h=2,31 m)\n[6-Carp. Terraza: 2 paños de 3,37 m + 2 de 2,99 m]",
             fontsize=7.9, fontweight="bold", color="#14532d", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.32", facecolor="#dcfce7", edgecolor="#16a34a", alpha=0.94, lw=1.1), zorder=11)

# Etiquetas en Piscina, Solárium, Ascensores y Chimeneas
ax_plan.text(14.64, 13.05, "PISCINA PANORÁMICA EN 'T' (G20 • 49,75 m² espejo neto | 82,50 m² envolvente)\nCota Agua: Z=62,23 m  |  Fondo: Z=60,97 m (Prof. 1,40 m)  |  Canales lat.: 1,40 m",
             fontsize=7.6, fontweight="bold", color="#f8fafc", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="#0369a1", edgecolor="#38bdf8", alpha=0.94, lw=1.0), zorder=11)

ax_plan.text(4.60, 11.70, "SOLÁRIUM OESTE (16,72 m²)\n4 Reposeras (0,80×1,86 m)\nIsla Porcelanato Gris (8,80×1,90m)",
             fontsize=6.9, fontweight="bold", color="#713f12", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#fef9c3", edgecolor="#ca8a04", alpha=0.92, lw=0.8), zorder=11)

ax_plan.text(24.75, 11.60, "SOLÁRIUM ESTE (16,04 m²)\n4 Reposeras (0,80×1,86 m)\nIsla Porcelanato Gris (8,44×1,90m)",
             fontsize=6.9, fontweight="bold", color="#713f12", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#fef9c3", edgecolor="#ca8a04", alpha=0.92, lw=0.8), zorder=11)

ax_plan.text(4.21, 8.92, "COMEDOR EXT. OESTE\nMesa + 6 sillas (2,92×1,92 m)\nBajo Pérgola (I7)",
             fontsize=6.7, fontweight="bold", color="#7c2d12", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", facecolor="#ffedd5", edgecolor="#ea580c", alpha=0.92, lw=0.7), zorder=11)

ax_plan.text(24.79, 8.95, "COMEDOR EXT. ESTE\nMesa + 6 sillas (2,92×1,92 m)\nBajo Pérgola (I4)",
             fontsize=6.7, fontweight="bold", color="#7c2d12", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", facecolor="#ffedd5", edgecolor="#ea580c", alpha=0.92, lw=0.7), zorder=11)

ax_plan.text(8.81, 9.10, "PLENO ASC. OESTE\nG25 (2,23×2,22 m)\nh=1,50 m + Apliques\n+ Jardinera (1,40×0,62m)",
             fontsize=6.5, fontweight="bold", color="#581c87", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", facecolor="#f3e8ff", edgecolor="#7e22ce", alpha=0.92, lw=0.7), zorder=11)

ax_plan.text(20.06, 9.10, "PLENO ASC. ESTE\nG6 (2,23×2,22 m)\nh=1,50 m + Apliques\n+ Jardinera (1,40×0,62m)",
             fontsize=6.5, fontweight="bold", color="#581c87", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.16", facecolor="#f3e8ff", edgecolor="#7e22ce", alpha=0.92, lw=0.7), zorder=11)

# Etiqueta de conductos desplazada a la derecha de RootG230 con flecha limpia
ax_plan.annotate("2 CONDUCTOS EXTRACCIÓN PARRILLAS\nRootG229 / G230 (0,84×1,83 m c/u • Z=66,50 m)",
                 xy=(16.36, 15.55), xytext=(21.80, 15.55),
                 arrowprops=dict(arrowstyle="->", color="#0f172a", lw=1.2),
                 fontsize=6.9, fontweight="bold", color="#f8fafc", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="#0f172a", edgecolor="#94a3b8", alpha=0.94, lw=0.8), zorder=13)

ax_plan.text(14.75, 7.32, "Puerta G15 (1,00 m) + Pérgola Casetonada (G80/G89 • Viguetas c/0,45 m • h=3,18 m • 7 Spots LED Ø0,24m)",
             fontsize=7.0, fontweight="bold", color="#991b1b", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#fef2f2", edgecolor="#dc2626", alpha=0.92, lw=0.8), zorder=11)

# Numerar las 5 columnas cilíndricas
for idx_c, (cid, cu, cv) in enumerate(col_centers, 1):
    ax_plan.text(cu, cv + 0.38, f"Col.{idx_c} ({cid})\nU={cu:.2f}m", fontsize=6.4, fontweight="bold",
                 color="#991b1b", ha="center", va="bottom",
                 bbox=dict(boxstyle="round,pad=0.12", facecolor="#ffffff", edgecolor="#ef4444", alpha=0.92, lw=0.6), zorder=12)

# Rosa de los Vientos / Vector Río Paraná
ax_plan.annotate("", xy=(30.2, 16.4), xytext=(30.2, 13.9),
                 arrowprops=dict(arrowstyle="-|>,head_width=0.4,head_length=0.5", color="#0284c7", lw=2.2), zorder=12)
ax_plan.text(30.2, 16.70, "FRENTE RÍO PARANÁ\n47,1° NE (+V)", fontsize=7.6, fontweight="bold", color="#0369a1", ha="center", va="bottom",
             bbox=dict(boxstyle="round,pad=0.18", facecolor="#e0f2fe", edgecolor="#0284c7", lw=0.9), zorder=12)

ax_plan.set_xlim(-2.6, 31.8)
ax_plan.set_ylim(-2.1, 18.2)
ax_plan.set_aspect("equal")
ax_plan.grid(True, linestyle=":", alpha=0.45, color="#94a3b8")
ax_plan.set_xlabel("Eje Longitudinal U (Ala Oeste: Piscina/Parrilla  →  Ala Este: Solárium • Área 100% Común, en metros)", fontsize=9.5, fontweight="bold", color="#e2e8f0")
ax_plan.set_ylabel("Eje Transversal V (Contrafrente SO → Río NE, m)", fontsize=9.5, fontweight="bold", color="#e2e8f0")
ax_plan.tick_params(colors="#cbd5e1", labelsize=8.5)

# ------------------------------------------------------------------------------
# PANEL B (INFERIOR IZQUIERDO): EVOLUCIÓN PLANTA SUM (KURI) vs. ENTREPISO 3A + RENDERS
# ------------------------------------------------------------------------------
ax_ent = fig.add_subplot(gs[1, 0])
ax_ent.set_facecolor("#0f172a")
ax_ent.axis("off")
ax_ent.set_title("B. BASAMENTO Y ENTREPISO: CONCILIACIÓN PLANTA S.U.M (2020) vs. ENTREPISO EJECUTIVO 3A (2023/25) + RENDERS",
                 fontsize=10.2, fontweight="bold", color="#f8fafc", loc="left", pad=8,
                 bbox=dict(boxstyle="round,pad=0.32", facecolor="#1e293b", edgecolor="#f59e0b", lw=1.1))

img_sum_path = OUT_DIR / "img" / "Planta_SUM.png"
img_3a_path = OUT_DIR / "img" / "Entrepiso_3A_Gym_Cocheras.png"
img_p30_path = OUT_DIR / "img" / "brochure_arq_p30.png"
img_p32_path = OUT_DIR / "img" / "brochure_arq_p32.png"

ax_b1 = ax_ent.inset_axes([0.00, 0.43, 0.48, 0.52])
ax_b2 = ax_ent.inset_axes([0.51, 0.43, 0.49, 0.52])
ax_b3 = ax_ent.inset_axes([0.00, 0.00, 0.48, 0.37])
ax_b4 = ax_ent.inset_axes([0.51, 0.00, 0.49, 0.37])

for sub_ax, img_p, title_txt, border_col in [
    (ax_b1, img_sum_path, "1. Anteproyecto KURI (2020): 'PLANTA S.U.M' (+6,08 m)\nSalón 48 (98,87 m²) + Baños/Office (34,64 m²) + Galería (82,91 m²)", "#f59e0b"),
    (ax_b2, img_3a_path, "2. Legajo Ejecutivo 3A (2023/25): Entrepiso (+2,80 m)\n16 Cocheras (c1–c16) al Este + GYM y Salón Social curvo al Oeste", "#10b981"),
    (ax_b3, img_p30_path, "3. Render Oficial Azotea (Folleto pág. 30): Solárium, Piscina en 'T',\nPérgola de 5 columnas, Muretes G25/G6 y Conductos de Parrillas", "#38bdf8"),
    (ax_b4, img_p32_path, "4. Render Oficial Fitness Center (Folleto pág. 32):\nGimnasio Panorámico en Pabellón Vidriado de Azotea con vista a Piscina", "#a855f7"),
]:
    if img_p.exists():
        im = mpimg.imread(str(img_p))
        sub_ax.imshow(im)
    sub_ax.set_xticks([])
    sub_ax.set_yticks([])
    for sp in sub_ax.spines.values():
        sp.set_edgecolor(border_col)
        sp.set_linewidth(1.5)
    sub_ax.set_title(title_txt, fontsize=7.4, fontweight="bold", color="#e2e8f0", pad=3)

# ------------------------------------------------------------------------------
# PANEL C (INFERIOR DERECHO): TABLA MAESTRA DE SUPERFICIES Y ALTIMETRÍA (PROVENANCE)
# ------------------------------------------------------------------------------
ax_tbl = fig.add_subplot(gs[1, 1])
ax_tbl.set_facecolor("#1e293b")
ax_tbl.axis("off")
ax_tbl.set_title("C. CUADRO MAESTRO DE SUPERFICIES, COTAS Y AUDITORÍA DE FUENTES ([SKP-3D] • [CAD] • [PLANILLA])",
                 fontsize=10.2, fontweight="bold", color="#f8fafc", loc="left", pad=8,
                 bbox=dict(boxstyle="round,pad=0.32", facecolor="#1e293b", edgecolor="#10b981", lw=1.1))

rows = [
    ["SECTOR / COMPONENTE", "DIMENSIONES EXACTAS (U × V × Z)", "SUP. / COTA", "FUENTE / TAG"],
    ["Losa Estructural Azotea (G46)", "28,91 m (ancho) × 17,29 m (prof.)", "499,85 m²", "[SKP-3D] 0-LOSA"],
    ["Terraza Útil y Solárium (G4 / G33)", "27,95 m × 14,75 m (NPT +47,00 m)", "412,26 m²", "[SKP-3D] Z=62,37m"],
    ["Piscina en 'T' Borde Infinito (G20)", "25,00 m frente × 3,30 m centro (canales 1,40m)", "49,75 m² netos", "[SKP-3D] Prof.1,40m"],
    ["Islas Solárium Porcelanato (O. y E.)", "Oeste: 8,80×1,90 m | Este: 8,44×1,90 m", "32,76 m² (8 rep.)", "[SKP-3D] 6-Reposeras"],
    ["Pabellón Vidriado Oeste (Gym / Fitness)", "8,90 m frente × 6,30 m prof. × 2,31 m h", "56,07 m² cub.", "[SKP-3D] + [RENDER]"],
    ["Núcleo Central: Hall + Sanit. + Office", "9,38×6,81 m (Sanit 9,6m² + Office 10,9m²)", "63,88 m² cub.", "[SKP-3D] G19/G34"],
    ["Pabellón Vidriado Este (Quincho / SUM)", "7,00 m frente × 6,31 m prof. × 2,31 m h", "44,17 m² cub.", "[SKP-3D] 6-Carp."],
    ["Galería Pérgola Casetonada (G80/G89)", "28,68 m × 3,46 m (viguetas c/0,45m, h=3,18m)", "99,23 m² semic.", "[SKP-3D] 5 Col.Ø0,20"],
    ["Comedores Exteriores Bajo Pérgola (I4/I7)", "2 juegos Mesa + 6 Sillas (2,92 × 1,92 m c/u)", "12 comensales", "[SKP-3D] Outdoor Set"],
    ["Sobrerrecorrido Ascensores (G25 y G6)", "2 volúmenes de 2,23 × 2,22 m (h=1,50 m)", "4,95 m² c/u", "[SKP-3D] 6-ASC"],
    ["Conductos Extracción Parrillas (G229/230)", "2 chimeneas de 0,84 × 1,83 m (h=4,13 m)", "Z = 66,50 m", "[SKP-3D] 4-Parrillas"],
    ["Sala de Máquinas y Tanques (G26)", "9,11 m × 3,90 m × 5,72 m alto sobre losa", "Z = 71,35 m", "[SKP-3D] NPT+55,97m"],
    ["Planta S.U.M (Anteproyecto KURI 2020)", "Salón 48 (13,55×10,64) + Salón O. (6,57×10,74)", "98,87+96,24 m²", "[PLANILLA] + [CAD]"],
    ["Baños/Office (49/50) + Galería S.U.M", "Núcleo húmedo + Expansión Norte (23,84×3,36m)", "34,64+82,91 m²", "[PLANILLA] KURI"],
    ["Entrepiso Ejecutivo 3A (Legajo 2023/2025)", "16 Cocheras (c1–c16) + Bauleras + GYM + SUM", "NP +2,80 m", "[CAD] 3A-ENTREPISO"],
]

y_top = 0.94
dy_row = 0.058
col_x = [0.01, 0.39, 0.72, 0.86]

for r_idx, row in enumerate(rows):
    y_pos = y_top - r_idx * dy_row
    is_hdr = (r_idx == 0)
    bg_c = "#0f172a" if is_hdr else ("#1e293b" if r_idx % 2 == 1 else "#263349")
    ax_tbl.add_patch(Rectangle((0.0, y_pos - 0.042), 1.0, dy_row - 0.004,
                               facecolor=bg_c, edgecolor="#334155", lw=0.6, transform=ax_tbl.transAxes))
    for c_idx, val in enumerate(row):
        fw = "bold" if (is_hdr or c_idx in (0, 2)) else "normal"
        fc = "#38bdf8" if is_hdr else ("#f8fafc" if c_idx == 0 else ("#fde047" if c_idx == 2 else ("#4ade80" if c_idx == 3 else "#cbd5e1")))
        ax_tbl.text(col_x[c_idx], y_pos - 0.015, val, fontsize=7.2 if not is_hdr else 7.7,
                    fontweight=fw, color=fc, va="center", ha="left", transform=ax_tbl.transAxes)

fig.savefig(OUT_IMG, dpi=180)
plt.close(fig)
print(f"Lámina regenerada sin colisiones: {OUT_IMG}")
