# -*- coding: utf-8 -*-
"""
18_plano_acotado_fachada_y_hall_pb.py
Extrae con la calibración exacta de 16_plano_acotado_terraza_amenities.py y 17_extraer_pb_hall_y_fachada.py
las mallas 3D completas de Costa Posadas-Modelo 3D.skp para regenerar:
1) plano_terraza_y_piscina_4_frentes_y_arriba.png
2) plano_cuatro_frentes_y_vista_superior.png
3) plano_relevamiento_fachada_y_hall_pb.png
"""
import math
import os
import sys
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.collections import PolyCollection
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
SKP_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "sketchup_importer"
os.add_dll_directory(str(SKP_DIR))
sys.path.insert(0, str(SKP_DIR))
import sketchup

SKP_PATH = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "Costa Posadas-Modelo 3D.skp"
OUT_TERR_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Terraza_Amenities" / "img"
OUT_TERR_DIR.mkdir(parents=True, exist_ok=True)
OUT_FACH_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Fachada_y_Hall_PB" / "img"
OUT_FACH_DIR.mkdir(parents=True, exist_ok=True)
RENDERS_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto"

print("1/5 Cargando modelo 3D SketchUp...")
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

def collect_subtree_world(entities, parent_mat, inherited_mat="Default", max_depth=5):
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

# Calibración ortogonal exacta con G234 (idéntica a 16 y 17)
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
print(f"Calibración UVZ exitosa: ux={ux:.5f}, uy={uy:.5f}, u0={u0:.3f}, v0={v0:.3f} | {len(pl234_all)} triángulos en G234")

def to_uvz(pts):
    u = (pts[:, 0] * ux + pts[:, 1] * uy) - u0
    v = (pts[:, 0] * vx + pts[:, 1] * vy) - v0
    z = pts[:, 2]
    return np.column_stack([u, v, z])

def collect_tris_uvz(entities, parent_mat, inherited_mat="Default", max_depth=4):
    _, pl_w = collect_subtree_world(entities, parent_mat, inherited_mat, max_depth=max_depth)
    return [(to_uvz(tri_w), mname) for tri_w, mname in pl_w]

# ==============================================================================
# PARTE A: TERRAZA Y PISCINA (LOS 4 FRENTES Y DESDE ARRIBA + PERSPECTIVA 3D)
# ==============================================================================
print("2/5 Procesando mallas 3D de la Terraza y Piscina...")
terr_tris_all = [(to_uvz(tri_w), mname) for tri_w, mname in pl234_all]

for idx_p in (229, 230):
    gp = root_groups[idx_p]
    p_tris = collect_tris_uvz(gp.entities, np.array(gp.transform, dtype=np.float64), "[0136_Charcoal]2", max_depth=3)
    for tri, mn in p_tris:
        if tri[:, 2].max() >= 59.5:
            terr_tris_all.append((tri, "[0136_Charcoal]2"))

ins_p13 = root_instances[23]
p13_tris = collect_tris_uvz(ins_p13.definition.entities, np.array(ins_p13.transform, dtype=np.float64), "Concrete", max_depth=3)
for tri, mn in p13_tris:
    if tri[:, 2].max() >= 59.2:
        terr_tris_all.append((tri, mn))

print(f"Total triángulos Terraza + Piscina + Corona: {len(terr_tris_all)}")

def mat_color_terraza(m):
    ml = m.lower()
    if "water" in ml or "pool" in ml:
        return ("#0284c7", "#38bdf8", 0.92, 6)
    if "translucent" in ml or "glass" in ml:
        return ("#38bdf8", "#0284c7", 0.60, 7)
    if "synthetic" in ml or "229,255" in ml or "grass" in ml or "veg" in ml:
        return ("#22c55e", "#15803d", 0.88, 5)
    if "wood" in ml or "deck" in ml or "floor" in ml:
        return ("#d97706", "#92400e", 0.88, 4)
    if "charcoal" in ml or "black" in ml or "metal" in ml:
        return ("#1e293b", "#94a3b8", 0.94, 6)
    if "stone" in ml or "granite" in ml or "marble" in ml:
        return ("#64748b", "#334155", 0.88, 5)
    if "96,96,96" in ml or "concrete" in ml:
        return ("#94a3b8", "#475569", 0.82, 4)
    return ("#cbd5e1", "#64748b", 0.80, 3)

fig_t = plt.figure(figsize=(28, 20.5), dpi=180)
fig_t.patch.set_facecolor("#0b1120")
fig_t.suptitle(
    "TORRE EDMON — IMAGEN TÉCNICA Y VISUAL DE LA TERRAZA PANORÁMICA Y PISCINA INFINITA EN 'T' (PISO 14 • ÁREA 100% COMÚN)\n"
    "Relevamiento de los Cuatro Frentes (NE, SO, NO, SE), Vista Desde Arriba Acotada y Perspectiva 3D: Piscina en 'T' (25,00 m frente / 49,75 m²), Pérgola Recta, Gimnasio (56,07 m²) y SUM (44,17 m²)",
    fontsize=13.2, fontweight="bold", color="#f8fafc", y=0.988
)
gs_t = fig_t.add_gridspec(3, 2, width_ratios=[1.08, 1.02], height_ratios=[1.08, 0.96, 0.96],
                          left=0.035, right=0.982, top=0.945, bottom=0.028, wspace=0.10, hspace=0.18)

ax_t_top = fig_t.add_subplot(gs_t[0, 0]); ax_t_top.set_facecolor("#0f172a")
ax_t_top.set_title("1. VISTA DESDE ARRIBA (PLANTA CENITAL ACOTADA DE TERRAZA Y PISCINA EN 'T' • PISO 14 • ÁREA 100% COMÚN)",
                   fontsize=9.6, fontweight="bold", color="#f8fafc", loc="left", pad=6,
                   bbox=dict(boxstyle="round,pad=0.26", facecolor="#1e293b", edgecolor="#38bdf8", lw=1.2))

top_buckets = {}
roof_outline_buckets = []
for tri, mn in terr_tris_all:
    zm = tri[:, 2].mean()
    if zm < 60.2:
        continue
    if zm > 64.9:
        roof_outline_buckets.append(tri[:, :2])
        continue
    fc, ec, al, zo = mat_color_terraza(mn)
    top_buckets.setdefault((fc, ec, al, zo), []).append(tri[:, :2])

for (fc, ec, al, zo), plist in sorted(top_buckets.items(), key=lambda x: x[0][3]):
    ax_t_top.add_collection(PolyCollection(plist, facecolors=fc, edgecolors=ec, linewidths=0.22, alpha=al, zorder=zo))
if roof_outline_buckets:
    ax_t_top.add_collection(PolyCollection(roof_outline_buckets, facecolors="#94a3b8", edgecolors="#475569", linewidths=0.18, alpha=0.22, zorder=8))

pool_t_poly = [
    (1.96, 14.07), (10.76, 14.07), (10.76, 12.17), (18.52, 12.17),
    (18.52, 14.07), (26.96, 14.07), (26.96, 15.47), (1.96, 15.47)
]
ax_t_top.add_patch(patches.Polygon(pool_t_poly, closed=True, facecolor="#0ea5e9", edgecolor="#e0f2fe", alpha=0.55, lw=1.6, zorder=9))
ax_t_top.text(14.64, 13.85, "PISCINA PANORÁMICA EN 'T' (G20 • 49,75 m²)\nFrente Infinito al Río = 25,00 m (U = 1,96 a 26,96 m)\nCuenco Central 7,76×3,30 m + 2 Canales de 1,40 m (Z=61,51..62,23 m)",
              fontsize=6.1, fontweight="bold", color="#f8fafc", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.16", facecolor="#0369a1", edgecolor="#7dd3fc", alpha=0.92, lw=1.0), zorder=12)
ax_t_top.text(6.36, 13.05, "Isla Solárium Oeste\n8,80×1,90 m (4 Reposeras)",
              fontsize=5.7, fontweight="bold", color="#f8fafc", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.12", facecolor="#334155", edgecolor="#cbd5e1", alpha=0.92, lw=0.7), zorder=12)
ax_t_top.text(22.74, 13.05, "Isla Solárium Este\n8,44×1,90 m (4 Reposeras)",
              fontsize=5.7, fontweight="bold", color="#f8fafc", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.12", facecolor="#334155", edgecolor="#cbd5e1", alpha=0.92, lw=0.7), zorder=12)
ax_t_top.text(14.50, 9.00, "GALERÍA BAJO PÉRGOLA CASETONADA RECTA (G80/G89 • 28,68×3,46 m • h=3,18 m)\n2 Comedores Ext. (6 pers. c/u) + 2 Plenos Ascensor Bajos (h=1,50 m) + 5 Columnas Ø0,20 m",
              fontsize=5.9, fontweight="bold", color="#fef9c3", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.14", facecolor="#1e293b", edgecolor="#facc15", alpha=0.92, lw=0.8), zorder=12)
ax_t_top.text(5.20, 3.60, "PABELLÓN VIDRIADO OESTE\nGIMNASIO PANORÁMICO (56,07 m²)\n8,90 × 6,30 m (Cierre Vidriado en 'L')",
              fontsize=6.0, fontweight="bold", color="#dcfce7", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.15", facecolor="#14532d", edgecolor="#4ade80", alpha=0.92, lw=0.8), zorder=12)
ax_t_top.text(14.70, 3.60, "NÚCLEO CENTRAL Y SERVICIOS (63,88 m²)\n9,97 × 7,44 m (Ascensores + Escalera\n+ Sala Máquinas/Tanques arriba Z=71,35 m)",
              fontsize=5.9, fontweight="bold", color="#0f172a", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.15", facecolor="#f8fafc", edgecolor="#64748b", alpha=0.92, lw=0.8), zorder=12)
ax_t_top.text(24.20, 3.60, "PABELLÓN VIDRIADO ESTE\nQUINCHO / SUM CLIMATIZADO (44,17 m²)\n7,00 × 6,31 m (Cierre Vidriado en 'L')",
              fontsize=6.0, fontweight="bold", color="#fef3c7", ha="center", va="center",
              bbox=dict(boxstyle="round,pad=0.15", facecolor="#78350f", edgecolor="#f59e0b", alpha=0.92, lw=0.8), zorder=12)
ax_t_top.annotate("2 Conductos Negros Lisos\nRootG229/G230 (Z=66,50 m)", xy=(15.9, 15.4), xytext=(22.5, 16.5),
                  arrowprops=dict(arrowstyle="->", color="#fde047", lw=1.2),
                  fontsize=5.9, fontweight="bold", color="#fef9c3", ha="center", va="center",
                  bbox=dict(boxstyle="round,pad=0.14", facecolor="#0f172a", edgecolor="#eab308", alpha=0.94), zorder=12)
ax_t_top.annotate("", xy=(0.0, -1.0), xytext=(28.91, -1.0), arrowprops=dict(arrowstyle="<->", color="#38bdf8", lw=1.4), zorder=11)
ax_t_top.text(14.45, -1.25, "Ancho Total Terraza Panorámica = 28,91 m (27,95×14,75 m útiles = 412,26 m² • Área 100% Común)",
              fontsize=6.4, fontweight="bold", color="#38bdf8", ha="center", va="top",
              bbox=dict(boxstyle="round,pad=0.12", facecolor="#0f172a", edgecolor="#38bdf8", lw=0.6), zorder=12)
ax_t_top.set_xlim(-2.2, 31.2); ax_t_top.set_ylim(-2.2, 18.0); ax_t_top.set_aspect("equal")
ax_t_top.grid(True, linestyle=":", alpha=0.35, color="#94a3b8")
ax_t_top.set_xlabel("Eje Longitudinal U (Oeste: Gimnasio 56,07 m²  →  Centro: Piscina en 'T' 25,00 m  →  Este: SUM 44,17 m², m)", fontsize=8.3, fontweight="bold", color="#e2e8f0")
ax_t_top.set_ylabel("Eje Transversal V (m)", fontsize=8.3, fontweight="bold", color="#e2e8f0")
ax_t_top.tick_params(colors="#cbd5e1", labelsize=7.5)

# Panel 2: Perspectiva 3D Sombreada + Renders
ax_t_3d = fig_t.add_subplot(gs_t[0, 1]); ax_t_3d.set_facecolor("#0f172a"); ax_t_3d.axis("off")
ax_t_3d.set_title("2. IMAGEN VISUAL Y PERSPECTIVA 3D DE LA TERRAZA Y PISCINA EN 'T' (MODELO 3D + RENDERS OFICIALES)",
                  fontsize=9.4, fontweight="bold", color="#f8fafc", loc="left", pad=6,
                  bbox=dict(boxstyle="round,pad=0.24", facecolor="#1e293b", edgecolor="#06b6d4", lw=1.2))
sub_t = gs_t[0, 1].subgridspec(1, 2, width_ratios=[1.12, 0.95], wspace=0.04)
ax_iso = fig_t.add_subplot(sub_t[0, 0]); ax_iso.set_facecolor("#082f49")

az = math.radians(-125.0); el = math.radians(27.0)
ca, sa = math.cos(az), math.sin(az); ce, se = math.cos(el), math.sin(el)
light_dir = np.array([-0.55, 0.65, 0.52]); light_dir /= np.linalg.norm(light_dir)
iso_polys, iso_colors, iso_depths = [], [], []
for tri, mn in terr_tris_all:
    if tri[:, 2].mean() < 60.5:
        continue
    p = tri - np.array([14.45, 8.65, 63.0])
    rx = p[:, 0] * ca - p[:, 1] * sa
    ry = p[:, 0] * sa + p[:, 1] * ca
    px = rx
    py = ry * se + p[:, 2] * ce
    pz = -ry * ce + p[:, 2] * se
    v1 = tri[1] - tri[0]; v2 = tri[2] - tri[0]
    norm = np.cross(v1, v2); nl = np.linalg.norm(norm)
    shade = 0.78
    if nl > 1e-6:
        norm /= nl
        shade = 0.55 + 0.45 * abs(float(np.dot(norm, light_dir)))
    fc_hex, _, al, _ = mat_color_terraza(mn)
    rgb = np.array([int(fc_hex[1:3], 16), int(fc_hex[3:5], 16), int(fc_hex[5:7], 16)], dtype=float) / 255.0
    rgb = np.clip(rgb * shade, 0, 1)
    iso_polys.append(np.column_stack((px, py)))
    iso_colors.append((*rgb, al))
    iso_depths.append(pz.mean())

order = np.argsort(iso_depths)
ax_iso.add_collection(PolyCollection([iso_polys[i] for i in order], facecolors=[iso_colors[i] for i in order], edgecolors="#0f172a", linewidths=0.08))
ax_iso.text(0.0, 9.2, "Perspectiva 3D Exacta (SKP): Piscina en 'T' (25,00 m), Pérgola Recta y Pabellones",
            fontsize=6.6, fontweight="bold", color="#f8fafc", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#0f172a", edgecolor="#38bdf8", alpha=0.92))
ax_iso.text(0.0, -4.6, "Piscina en 'T' (25,00 m frente • 49,75 m²)\n+ 2 Islas de Solárium (8 Reposeras)", fontsize=6.2, fontweight="bold", color="#e0f2fe", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#0284c7", edgecolor="#bae6fd", alpha=0.92))
ax_iso.set_xlim(-17.5, 17.5); ax_iso.set_ylim(-6.5, 10.5); ax_iso.set_aspect("equal"); ax_iso.axis("off")

sub_r = sub_t[0, 1].subgridspec(2, 1, hspace=0.10)
for idx_r, (rp, rlbl) in enumerate([
    (OUT_TERR_DIR / "brochure_arq_p30.png", "Render Oficial 1: Piscina en 'T' (25,00 m) y Pérgola Recta hacia el Río"),
    (OUT_TERR_DIR / "brochure_arq_p31.png", "Render Oficial 2: Islas de Solárium, 8 Reposeras y Borde Infinito"),
]):
    ax_r = fig_t.add_subplot(sub_r[idx_r, 0]); ax_r.set_facecolor("#1e293b")
    if rp.exists():
        ax_r.imshow(Image.open(rp))
    ax_r.set_title(rlbl, fontsize=6.8, fontweight="bold", color="#e2e8f0", pad=2)
    ax_r.axis("off")

def plot_terraza_frente(ax, title, border_col, proj_mode, filter_fn, xlim, xlabel):
    ax.set_facecolor("#0f172a")
    ax.set_title(title, fontsize=9.3, fontweight="bold", color="#f8fafc", loc="left", pad=6,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor="#1e293b", edgecolor=border_col, lw=1.1))
    buckets = {}
    for tri, mn in terr_tris_all:
        if not filter_fn(tri):
            continue
        fc, ec, al, zo = mat_color_terraza(mn)
        pts2d = tri[:, [0, 2]] if proj_mode == "UZ" else tri[:, [1, 2]]
        buckets.setdefault((fc, ec, al, zo), []).append(pts2d)
    for (fc, ec, al, zo), plist in sorted(buckets.items(), key=lambda x: x[0][3]):
        ax.add_collection(PolyCollection(plist, facecolors=fc, edgecolors=ec, linewidths=0.22, alpha=al, zorder=zo))
    nivs = [
        (60.45, "Losa P13 (Z=60,45 m)", "#94a3b8"),
        (61.51, "Fondo Piscina G20 (Z=61,51 m)", "#0ea5e9"),
        (62.23, "NPT Solárium y Piscina (+47,00 m | Z=62,23)", "#4ade80"),
        (63.88, "Muretes Ascensores (+1,50 m | Z=63,88)", "#38bdf8"),
        (65.42, "Pérgola Recta Casetonada (+3,18 m | Z=65,42)", "#facc15"),
        (66.50, "Remate Conductos Negros (+4,12 m | Z=66,50)", "#f97316"),
        (71.35, "Cumbrera Sala Máq./Tanques (Z=71,35)", "#f43f5e"),
    ]
    for zv, zt, zc in nivs:
        ax.axhline(zv, xmin=0.03, xmax=0.74, color=zc, linestyle="--", linewidth=0.75, alpha=0.80, zorder=9)
        ax.text(xlim[1] - 0.3, zv, zt, fontsize=5.6, fontweight="bold", color=zc, ha="right", va="center",
                bbox=dict(boxstyle="round,pad=0.10", facecolor="#0f172a", edgecolor=zc, alpha=0.92, lw=0.5), zorder=11)
    ax.set_xlim(*xlim); ax.set_ylim(59.0, 72.8); ax.set_aspect("equal")
    ax.grid(True, linestyle=":", alpha=0.35, color="#94a3b8")
    ax.set_xlabel(xlabel, fontsize=8.2, fontweight="bold", color="#e2e8f0")
    ax.set_ylabel("Cota Z_SKP (m)", fontsize=8.2, fontweight="bold", color="#e2e8f0")
    ax.tick_params(colors="#cbd5e1", labelsize=7.5)

ax_t_ne = fig_t.add_subplot(gs_t[1, 0])
plot_terraza_frente(ax_t_ne, "3. FRENTE 1 NOR-ESTE DE TERRAZA Y PISCINA EN 'T' (47,1° NE — VISTA DESDE EL RÍO PARANÁ • Ancho = 28,91 m)",
                    "#38bdf8", "UZ", lambda t: t[:, 1].max() >= 6.5, (-2.0, 39.5),
                    "Eje Longitudinal U (Frente Continuo de Piscina en 'T' U = 1,96 a 26,96 m [25,00 m] + Pérgola Recta 28,68 m, m)")
ax_t_ne.annotate("Piscina Panorámica en 'T' (G20 • 25,00 m de frente: U = 1,96 a 26,96 m)\n49,75 m² a ras de solárium (Z=62,23 m) + Borde Infinito Vidriado",
                 xy=(14.50, 62.23), xytext=(8.50, 68.80), arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.2),
                 fontsize=6.0, fontweight="bold", color="#e0f2fe", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.15", facecolor="#0369a1", edgecolor="#7dd3fc", alpha=0.95), zorder=12)
ax_t_ne.annotate("2 Conductos Negros Lisos\nRootG229/G230 (Z=66,50 m)",
                 xy=(15.90, 66.50), xytext=(24.00, 69.20), arrowprops=dict(arrowstyle="->", color="#fde047", lw=1.2),
                 fontsize=6.0, fontweight="bold", color="#fef9c3", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.14", facecolor="#0f172a", edgecolor="#eab308", alpha=0.94), zorder=12)

ax_t_so = fig_t.add_subplot(gs_t[1, 1])
plot_terraza_frente(ax_t_so, "4. FRENTE 2 SUR-OESTE DE TERRAZA (227,1° SO — CONTRAFRENTE: GIMNASIO OESTE, NÚCLEO CENTRAL Y SUM ESTE)",
                    "#60a5fa", "UZ", lambda t: t[:, 1].min() <= 11.0, (-2.0, 39.5),
                    "Eje Longitudinal U (Gimnasio Oeste U=0,8..9,7 m  →  Núcleo/Sala Máq. U=9,7..19,7 m  →  Quincho/SUM Este U=19,7..26,7 m)")
ax_t_so.annotate("Pabellón Oeste: Gimnasio (56,07 m²)\n+ Pabellón Este: Quincho/SUM (44,17 m²)",
                 xy=(5.20, 64.20), xytext=(5.20, 69.00), arrowprops=dict(arrowstyle="->", color="#4ade80", lw=1.2),
                 fontsize=6.0, fontweight="bold", color="#dcfce7", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.15", facecolor="#14532d", edgecolor="#4ade80", alpha=0.95), zorder=12)
ax_t_so.annotate("Muro Sur Sala de Máquinas (10,01 m)\n+ Torre Enfriamiento / Reserva (Z=71,35 m)",
                 xy=(14.70, 68.50), xytext=(23.00, 69.50), arrowprops=dict(arrowstyle="->", color="#f43f5e", lw=1.2),
                 fontsize=6.0, fontweight="bold", color="#ffe4e6", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.14", facecolor="#4c0519", edgecolor="#f43f5e", alpha=0.94), zorder=12)

ax_t_no = fig_t.add_subplot(gs_t[2, 0])
plot_terraza_frente(ax_t_no, "5. FRENTE 3 LATERAL NOR-OESTE (317,1° NO — ALZADO LATERAL SOBRE GIMNASIO, PÉRGOLA RECTA Y PISCINA EN 'T')",
                    "#22c55e", "VZ", lambda t: t[:, 0].min() <= 16.5, (-2.0, 29.0),
                    "Eje Transversal V (Gimnasio V=0,11..6,85 m  →  Galería Pérgola V=7,14..10,60 m  →  Piscina en 'T' V=12,17..15,47 m)")
ax_t_no.annotate("PISCINA EN 'T' (V = 12,17 a 15,47 m • Ancho central 3,30 m / canal 1,40 m)\nA nivel de solárium (Z=62,23 m) + 2 Escaleras Romanas de 4 Peldaños",
                 xy=(13.80, 62.23), xytext=(10.50, 68.80), arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.3),
                 fontsize=6.0, fontweight="bold", color="#e0f2fe", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.15", facecolor="#0369a1", edgecolor="#7dd3fc", alpha=0.95), zorder=12)
ax_t_no.annotate("Gimnasio Cubierto\n(56,07 m² • V=0,11..6,85 m)",
                 xy=(3.40, 64.00), xytext=(2.00, 68.80), arrowprops=dict(arrowstyle="->", color="#4ade80", lw=1.1),
                 fontsize=6.0, fontweight="bold", color="#dcfce7", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.14", facecolor="#14532d", edgecolor="#4ade80", alpha=0.94), zorder=12)

ax_t_se = fig_t.add_subplot(gs_t[2, 1])
plot_terraza_frente(ax_t_se, "6. FRENTE 4 LATERAL SUR-ESTE (137,1° SE — ALZADO SOBRE QUINCHO/SUM ESTE, PÉRGOLA RECTA Y SOLÁRIUM)",
                    "#f59e0b", "VZ", lambda t: t[:, 0].max() >= 12.5, (-2.0, 29.0),
                    "Eje Transversal V (Quincho/SUM V=0,11..6,85 m  →  Galería Pérgola Recta V=7,14..10,60 m  →  Piscina V=12,17..15,47 m)")
ax_t_se.annotate("Pérgola Casetonada Recta de H°A° (28,68×3,46 m • h = 3,18 m)\n5 Columnas Cilíndricas Ø 0,20 m + Quincho/SUM Climatizado (44,17 m²)",
                 xy=(8.80, 64.50), xytext=(8.50, 68.80), arrowprops=dict(arrowstyle="->", color="#f59e0b", lw=1.3),
                 fontsize=6.0, fontweight="bold", color="#fef3c7", ha="center", va="center",
                 bbox=dict(boxstyle="round,pad=0.15", facecolor="#78350f", edgecolor="#f59e0b", alpha=0.95), zorder=12)

out_terr_4f = OUT_TERR_DIR / "plano_terraza_y_piscina_4_frentes_y_arriba.png"
fig_t.savefig(out_terr_4f, dpi=180, facecolor=fig_t.get_facecolor())
plt.close(fig_t)
print(f"Guardada: {out_terr_4f}")

# ==============================================================================
# PARTE B: EXTRACCIÓN DEL EDIFICIO COMPLETO (4 FRENTES + VISTA DESDE ARRIBA + PLANTA BAJA)
# ==============================================================================
print("3/5 Extrayendo mallas 3D completas del edificio (Planta Baja, Basamento y 4 Fachadas)...")
pb_cats = {k: [] for k in ("losa_pb", "muros_pb", "columnas_pb", "vidrios_hall", "marcos_hall", "ascensores", "portones")}
top_cats = {k: [] for k in ("basamento", "torre_balcones", "vegetacion", "terraza_solarium", "piscina", "pergola", "sala_maq_tanques", "parrillas", "piel_so")}

f_ne = {k: [] for k in ("basamento", "columnas_pb", "vidrios_hall", "losas_balcon", "barandas_vidrio", "vegetacion", "carpinteria", "parrillas", "coronamiento")}
f_so = {k: [] for k in ("basamento", "losas_muros", "carpinteria", "piel_vidrio", "coronamiento")}
f_no = {k: [] for k in ("basamento", "columnas_pb", "losas_balcon", "barandas_vidrio", "vegetacion", "carpinteria", "piel_vidrio", "coronamiento")}
f_se = {k: [] for k in ("basamento", "vidrios_hall", "portones", "losas_balcon", "barandas_vidrio", "vegetacion", "carpinteria", "piel_vidrio", "coronamiento")}

for idx, g in enumerate(root_groups):
    lay = g.layer.name if g.layer else "0"
    if lay in ("1 TOPOGRAFIA", "2 ANFITEATRO", "4 COSTANERA", "BLOQUES ENTORNO", "ENTORNO GENERAL"):
        continue
    gmat = np.array(g.transform, dtype=np.float64)
    tris_m = collect_tris_uvz(g.entities, gmat, "Default", max_depth=3)
    if not tris_m:
        continue
    tris = [t for t, _ in tris_m if -6.5 <= t[:, 0].mean() <= 42.5 and -9.5 <= t[:, 1].mean() <= 22.0]
    if not tris:
        continue
    zmin = min(t[:, 2].min() for t in tris)
    zmax = max(t[:, 2].max() for t in tris)

    if zmin < 20.65 and zmax > 15.0:
        t_pb = [t[:, :2] for t in tris if 14.8 <= t[:, 2].mean() <= 20.65]
        if lay == "0-COLUMNAS PB":
            pb_cats["columnas_pb"].extend(t_pb)
        elif lay == "0-VIDRIOS":
            pb_cats["vidrios_hall"].extend(t_pb)
        elif lay == "0-MARCOS":
            pb_cats["marcos_hall"].extend(t_pb)
        elif lay == "0-ASC" or idx in (93, 96):
            pb_cats["ascensores"].extend(t_pb)
        elif lay in ("5-Portones", "5-Marco", "5-Paneles Vidrio"):
            pb_cats["portones"].extend(t_pb)
        elif idx == 100 or lay == "0-Mamp. Bas":
            pb_cats["muros_pb"].extend(t_pb)
        elif lay == "0-LOSA PB":
            pb_cats["losa_pb"].extend(t_pb)

    if lay == "4-Parrillas":
        f_ne["parrillas"].extend([t[:, [0, 2]] for t in tris])
        top_cats["parrillas"].extend([t[:, :2] for t in tris])
    elif lay == "7-PIEL":
        f_so["piel_vidrio"].extend([t[:, [0, 2]] for t in tris])
        f_no["piel_vidrio"].extend([t[:, [1, 2]] for t in tris if t[:, 0].min() <= 2.0])
        f_se["piel_vidrio"].extend([t[:, [1, 2]] for t in tris if t[:, 0].max() >= 26.8])
        top_cats["piel_so"].extend([t[:, :2] for t in tris])
    elif lay == "0-COLUMNAS PB":
        f_ne["columnas_pb"].extend([t[:, [0, 2]] for t in tris])
        f_no["columnas_pb"].extend([t[:, [1, 2]] for t in tris if t[:, 0].min() <= 12.0])
    elif lay in ("0-VIDRIOS", "0-MARCOS"):
        f_ne["vidrios_hall"].extend([t[:, [0, 2]] for t in tris])
        f_se["vidrios_hall"].extend([t[:, [1, 2]] for t in tris])
    elif lay in ("5-Portones", "5-Marco", "5-Paneles Vidrio"):
        f_ne["basamento"].extend([t[:, [0, 2]] for t in tris])
        f_se["portones"].extend([t[:, [1, 2]] for t in tris])
    elif idx == 234 or zmin >= 60.0:
        f_ne["coronamiento"].extend([t[:, [0, 2]] for t in tris])
        f_so["coronamiento"].extend([t[:, [0, 2]] for t in tris])
        f_no["coronamiento"].extend([t[:, [1, 2]] for t in tris if t[:, 0].min() <= 18.0])
        f_se["coronamiento"].extend([t[:, [1, 2]] for t in tris if t[:, 0].max() >= 10.0])
        for t in tris:
            zm, um, vm = t[:, 2].mean(), t[:, 0].mean(), t[:, 1].mean()
            if zm >= 65.45:
                top_cats["sala_maq_tanques"].append(t[:, :2])
            elif 64.9 <= zm < 65.45 and 7.0 <= vm <= 10.8:
                top_cats["pergola"].append(t[:, :2])
            elif 1.9 <= um <= 27.05 and 12.1 <= vm <= 15.55 and 61.4 <= zm <= 62.45:
                top_cats["piscina"].append(t[:, :2])
            else:
                top_cats["terraza_solarium"].append(t[:, :2])
    elif zmax <= 21.5:
        f_ne["basamento"].extend([t[:, [0, 2]] for t in tris if t[:, 1].max() >= 8.0])
        f_so["basamento"].extend([t[:, [0, 2]] for t in tris if t[:, 1].min() <= 6.0])
        f_no["basamento"].extend([t[:, [1, 2]] for t in tris if t[:, 0].min() <= 10.0])
        f_se["basamento"].extend([t[:, [1, 2]] for t in tris if t[:, 0].max() >= 22.0])
        top_cats["basamento"].extend([t[:, :2] for t in tris])

for idx, ins in enumerate(root_instances):
    dname = ins.definition.name if ins.definition else ""
    imat = np.array(ins.transform, dtype=np.float64)
    if "BASE 3D" in dname:
        tris_m = collect_tris_uvz(ins.definition.entities, imat, "Default", max_depth=3)
        tris = [t for t, _ in tris_m if -6.0 <= t[:, 0].mean() <= 42.0 and -9.0 <= t[:, 1].mean() <= 21.5 and 11.5 <= t[:, 2].mean() <= 21.5]
        pb_cats["losa_pb"].extend([t[:, :2] for t in tris if 15.0 <= t[:, 2].mean() <= 20.5])
        top_cats["basamento"].extend([t[:, :2] for t in tris])
        f_ne["basamento"].extend([t[:, [0, 2]] for t in tris if t[:, 1].max() >= 8.0])
        f_so["basamento"].extend([t[:, [0, 2]] for t in tris if t[:, 1].min() <= 5.0])
        f_no["basamento"].extend([t[:, [1, 2]] for t in tris if t[:, 0].min() <= 8.0])
        f_se["basamento"].extend([t[:, [1, 2]] for t in tris if t[:, 0].max() >= 24.0])
    elif "Componente#" in dname:
        for sg in ins.definition.entities.groups:
            slay = sg.layer.name if sg.layer else "0"
            sM = imat @ np.array(sg.transform, dtype=np.float64)
            stris_m = collect_tris_uvz(sg.entities, sM, "Default", max_depth=2)
            stris = [t for t, _ in stris_m]
            if not stris:
                continue
            if idx == 23:
                if slay == "3-vegetacion":
                    top_cats["vegetacion"].extend([t[:, :2] for t in stris])
                else:
                    top_cats["torre_balcones"].extend([t[:, :2] for t in stris])

            t_ne = [t[:, [0, 2]] for t in stris if t[:, 1].max() >= 11.2]
            t_so = [t[:, [0, 2]] for t in stris if t[:, 1].min() <= 4.8]
            t_no = [t[:, [1, 2]] for t in stris if t[:, 0].min() <= 4.5]
            t_se = [t[:, [1, 2]] for t in stris if t[:, 0].max() >= 24.4]

            if slay == "3-Vidrios":
                f_ne["barandas_vidrio"].extend(t_ne)
                f_no["barandas_vidrio"].extend(t_no)
                f_se["barandas_vidrio"].extend(t_se)
            elif slay == "3-vegetacion":
                f_ne["vegetacion"].extend(t_ne)
                f_no["vegetacion"].extend(t_no)
                f_se["vegetacion"].extend(t_se)
            elif slay in ("2-Marcos", "2-Hojas", "2-Vidrios"):
                f_ne["carpinteria"].extend(t_ne)
                f_so["carpinteria"].extend(t_so)
                f_no["carpinteria"].extend(t_no)
                f_se["carpinteria"].extend(t_se)
            else:
                f_ne["losas_balcon"].extend(t_ne)
                f_so["losas_muros"].extend(t_so)
                f_no["losas_balcon"].extend(t_no)
                f_se["losas_balcon"].extend(t_se)

print(f"Triángulos Frente NE losas_balcon: {len(f_ne['losas_balcon'])}, Frente SO piel: {len(f_so['piel_vidrio'])}, PB losa: {len(pb_cats['losa_pb'])}")

# ==============================================================================
# LÁMINA 2: LOS CUATRO FRENTES DEL EDIFICIO COMPLETO Y VISTA DESDE ARRIBA
# ==============================================================================
print("4/5 Renderizando Lámina de los 4 Frentes y Vista Superior...")
fig1 = plt.figure(figsize=(28, 20.5), dpi=175)
fig1.patch.set_facecolor("#0b1120")

fig1.suptitle(
    "TORRE EDMON (FIDEICOMISO COSTA POSADAS) — RELEVAMIENTO GEOMÉTRICO DE LOS CUATRO FRENTES (4 FACHADAS) Y VISTA DESDE ARRIBA\n"
    "1. Frente NE (Río Paraná) • 2. Contrafrente SO (Piel de Vidrio) • 3. Frente Lateral NO (Calle R. González / Árbol) • 4. Frente Lateral SE (Cocheras / Hall) • 5. Planta Cenital Desde Arriba",
    fontsize=13.5, fontweight="bold", color="#f8fafc", y=0.988
)

gs1 = fig1.add_gridspec(3, 2, width_ratios=[1.05, 1.05], height_ratios=[1.0, 1.0, 1.05],
                        left=0.035, right=0.982, top=0.946, bottom=0.028, wspace=0.10, hspace=0.18)

def draw_level_lines(ax, x_min, x_max, x_lbl):
    niveles = [
        (15.38, "PB ±0,00 (Z=15,38)", "#22d3ee"),
        (18.18, "EP +2,80 (Z=18,18)", "#38bdf8"),
        (20.61, "P1 +5,23 (Z=20,61)", "#facc15"),
        (57.29, "P13 +41,91 (Z=57,29)", "#facc15"),
        (62.38, "P14 Azotea +47,00", "#4ade80"),
        (71.35, "Cumbrera +55,97 (Z=71,35)", "#f43f5e"),
    ]
    for zv, ztxt, zc in niveles:
        ax.plot([x_min, x_max], [zv, zv], color=zc, linestyle="--", linewidth=0.75, alpha=0.75, zorder=9)
        ax.text(x_lbl, zv, ztxt, fontsize=5.9, fontweight="bold", color=zc, ha="left", va="center",
                bbox=dict(boxstyle="round,pad=0.10", facecolor="#0f172a", edgecolor=zc, alpha=0.90, lw=0.5), zorder=11)

ax1 = fig1.add_subplot(gs1[0, 0]); ax1.set_facecolor("#0f172a")
ax1.set_title("1. FRENTE NOR-ESTE (47,1° NE — FACHADA PRINCIPAL AL RÍO PARANÁ • Ancho Torre 28,91 m × Altura Total 58,87 m)",
              fontsize=9.5, fontweight="bold", color="#f8fafc", loc="left", pad=6,
              bbox=dict(boxstyle="round,pad=0.26", facecolor="#1e293b", edgecolor="#38bdf8", lw=1.1))
for k, fc, ec, lw, al, zo in [
    ("basamento", "#475569", "#64748b", 0.22, 0.75, 2),
    ("losas_balcon", "#e2e8f0", "#94a3b8", 0.22, 0.88, 3),
    ("carpinteria", "#0284c7", "#38bdf8", 0.18, 0.68, 4),
    ("barandas_vidrio", "#7dd3fc", "#0ea5e9", 0.22, 0.55, 5),
    ("vegetacion", "#22c55e", "#15803d", 0.18, 0.88, 6),
    ("parrillas", "#1e293b", "#f8fafc", 0.45, 0.95, 7),
    ("vidrios_hall", "#06b6d4", "#cffafe", 0.45, 0.90, 7),
    ("columnas_pb", "#ef4444", "#fecaca", 0.60, 0.95, 8),
    ("coronamiento", "#cbd5e1", "#475569", 0.28, 0.85, 6),
]:
    if f_ne[k]:
        ax1.add_collection(PolyCollection(f_ne[k], facecolors=fc, edgecolors=ec, linewidths=lw, alpha=al, zorder=zo))
draw_level_lines(ax1, -5.0, 36.5, 37.0)
ax1.annotate("", xy=(0.0, 68.5), xytext=(28.91, 68.5), arrowprops=dict(arrowstyle="<->", color="#38bdf8", lw=1.3), zorder=11)
ax1.text(14.45, 69.3, "Frente Torre = 28,91 m (2 Balcones Rectos de 12,24×2,78 m [CAD] + Eje Central Parrillas/Lavadero)",
         fontsize=6.4, fontweight="bold", color="#38bdf8", ha="center", va="bottom",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#0f172a", edgecolor="#38bdf8", lw=0.6), zorder=12)
ax1.text(6.0, 38.0, "Semipiso A (Ala Oeste • CAD A-05):\n• Balcón Recto: 12,24×2,78 m (33,82 m²)\n• Gran Estar-Comedor: 10,14×6,18 m\n• Cocina Integrada: 3,39×4,09 m\n• (Envolvente SKP: 2 vanos 4,80 y 4,02m)",
         fontsize=5.7, fontweight="bold", color="#f8fafc", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.15", facecolor="#1e293b", edgecolor="#38bdf8", alpha=0.92, lw=0.7), zorder=12)
ax1.text(22.8, 38.0, "Semipiso B (Ala Este • CAD A-05):\n• Balcón Recto: 12,24×2,78 m (33,82 m²)\n• Gran Estar-Comedor: 10,14×6,18 m\n• 13 Niveles Tipo (ΔZ = 3,057 m)\n• Solo esquina ext. redondeada",
         fontsize=5.7, fontweight="bold", color="#f8fafc", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.15", facecolor="#1e293b", edgecolor="#38bdf8", alpha=0.92, lw=0.7), zorder=12)
ax1.annotate("2 Conductos Parrillas (0,84×1,82 m • h=45,27 m)\n+ 2 Col. Ventanas Lavadero (0,90×1,08 m)",
             xy=(14.45, 48.0), xytext=(-1.0, 51.5), arrowprops=dict(arrowstyle="->", color="#fde047", lw=1.1),
             fontsize=5.9, fontweight="bold", color="#fef9c3", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#0f172a", edgecolor="#eab308", alpha=0.94, lw=0.7), zorder=12)
ax1.annotate("Hall Doble Altura (7,67×5,23 m)\n+ Pórtico Columnas PB (h=5,23 m)",
             xy=(21.4, 18.0), xytext=(21.4, 9.2), arrowprops=dict(arrowstyle="->", color="#22d3ee", lw=1.2),
             fontsize=6.0, fontweight="bold", color="#cffafe", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#083344", edgecolor="#06b6d4", alpha=0.95, lw=0.8), zorder=12)
ax1.set_xlim(-7.5, 49.5); ax1.set_ylim(6.5, 74.5); ax1.set_aspect("equal"); ax1.grid(True, linestyle=":", alpha=0.32, color="#94a3b8")
ax1.set_xlabel("Eje Longitudinal U (Oeste U=0,00 m  →  Este U=28,91 m / Basamento 41,47 m)", fontsize=8.2, fontweight="bold", color="#e2e8f0")
ax1.set_ylabel("Cota Z_SKP (m)", fontsize=8.2, fontweight="bold", color="#e2e8f0"); ax1.tick_params(colors="#cbd5e1", labelsize=7.5)

ax2 = fig1.add_subplot(gs1[0, 1]); ax2.set_facecolor("#0f172a")
ax2.set_title("2. CONTRAFRENTE SUR-OESTE (227,1° SO — HACIA PARQUE PARAGUAYO / CIUDAD • Piel de Vidrio 28,68 × 47,88 m)",
              fontsize=9.5, fontweight="bold", color="#f8fafc", loc="left", pad=6,
              bbox=dict(boxstyle="round,pad=0.26", facecolor="#1e293b", edgecolor="#60a5fa", lw=1.1))
for k, fc, ec, lw, al, zo in [
    ("basamento", "#475569", "#64748b", 0.22, 0.75, 2),
    ("losas_muros", "#cbd5e1", "#64748b", 0.20, 0.65, 3),
    ("carpinteria", "#38bdf8", "#0284c7", 0.20, 0.75, 4),
    ("piel_vidrio", "#0284c7", "#7dd3fc", 0.35, 0.52, 6),
    ("coronamiento", "#e2e8f0", "#475569", 0.28, 0.88, 7),
]:
    if f_so[k]:
        ax2.add_collection(PolyCollection(f_so[k], facecolors=fc, edgecolors=ec, linewidths=lw, alpha=al, zorder=zo))
draw_level_lines(ax2, -5.0, 36.5, 37.0)
ax2.annotate("", xy=(0.12, 68.5), xytext=(28.80, 68.5), arrowprops=dict(arrowstyle="<->", color="#60a5fa", lw=1.3), zorder=11)
ax2.text(14.46, 69.3, "Ancho Piel de Vidrio Contrafrente (RootG235 • layer 7-PIEL) = 28,68 m (U = 0,12 a 28,80 m)",
         fontsize=6.4, fontweight="bold", color="#93c5fd", ha="center", va="bottom",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#0f172a", edgecolor="#3b82f6", lw=0.6), zorder=12)
ax2.text(14.46, 39.0, "MURO CORTINA / PIEL DE VIDRIO INTEGRAL (RootG235 • 7-PIEL)\n• Ancho: 28,68 m (U = 0,12..28,80 m) × Espesor: 0,37 m (V = -0,07..0,30 m)\n• Altura Continua: 47,88 m (desde Z = 12,48 m en Subsuelo hasta Z = 60,35 m en Piso 13)\n• Protege circulaciones verticales, paliers y dormitorios posteriores con control solar",
         fontsize=6.2, fontweight="bold", color="#e0f2fe", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.20", facecolor="#1e3a8a", edgecolor="#60a5fa", alpha=0.92, lw=0.9), zorder=12)
ax2.annotate("Volumen Sala de Máquinas Sur\nMuro Ciego G52 (10,01 m • Z=62,38..68,53 m)\n+ Torre Enfriamiento / Tanques (Z=71,35 m)",
             xy=(14.45, 66.0), xytext=(-1.0, 54.0), arrowprops=dict(arrowstyle="->", color="#f43f5e", lw=1.1),
             fontsize=5.9, fontweight="bold", color="#ffe4e6", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#4c0519", edgecolor="#f43f5e", alpha=0.94, lw=0.7), zorder=12)
ax2.set_xlim(-7.5, 49.5); ax2.set_ylim(6.5, 74.5); ax2.set_aspect("equal"); ax2.grid(True, linestyle=":", alpha=0.32, color="#94a3b8")
ax2.set_xlabel("Eje Longitudinal U (Visto desde el Sur-Oeste • Parque Paraguayo)", fontsize=8.2, fontweight="bold", color="#e2e8f0")
ax2.set_ylabel("Cota Z_SKP (m)", fontsize=8.2, fontweight="bold", color="#e2e8f0"); ax2.tick_params(colors="#cbd5e1", labelsize=7.5)

ax3 = fig1.add_subplot(gs1[1, 0]); ax3.set_facecolor("#0f172a")
ax3.set_title("3. FRENTE LATERAL NOR-OESTE (317,1° NO — CALLE BEATO ROQUE GONZÁLEZ, ÁRBOL PATRIMONIAL Y PISCINA)",
              fontsize=9.5, fontweight="bold", color="#f8fafc", loc="left", pad=6,
              bbox=dict(boxstyle="round,pad=0.26", facecolor="#1e293b", edgecolor="#22c55e", lw=1.1))
for k, fc, ec, lw, al, zo in [
    ("basamento", "#475569", "#64748b", 0.22, 0.75, 2),
    ("losas_balcon", "#e2e8f0", "#94a3b8", 0.22, 0.88, 3),
    ("carpinteria", "#0284c7", "#38bdf8", 0.22, 0.78, 4),
    ("barandas_vidrio", "#7dd3fc", "#0ea5e9", 0.22, 0.60, 5),
    ("vegetacion", "#22c55e", "#15803d", 0.20, 0.88, 6),
    ("piel_vidrio", "#1e3a8a", "#60a5fa", 0.35, 0.75, 6),
    ("columnas_pb", "#ef4444", "#fecaca", 0.60, 0.95, 8),
    ("coronamiento", "#cbd5e1", "#475569", 0.28, 0.85, 6),
]:
    if f_no[k]:
        ax3.add_collection(PolyCollection(f_no[k], facecolors=fc, edgecolors=ec, linewidths=lw, alpha=al, zorder=zo))
ax3.add_patch(patches.Rectangle((12.45, 14.0), 0.70, 4.2, facecolor="#78350f", edgecolor="#fde047", lw=0.8, zorder=9))
ax3.add_patch(patches.Ellipse((12.80, 20.2), width=6.2, height=5.8, facecolor="#16a34a", edgecolor="#bbf7d0", alpha=0.65, lw=1.2, linestyle="--", zorder=9))
ax3.text(12.80, 20.2, "ÁRBOL\nPATRIMONIAL\nPRESERVADO", fontsize=5.8, fontweight="bold", color="#dcfce7", ha="center", va="center", zorder=10)
draw_level_lines(ax3, -8.5, 21.5, 22.2)
ax3.annotate("", xy=(0.0, 68.5), xytext=(17.29, 68.5), arrowprops=dict(arrowstyle="<->", color="#4ade80", lw=1.3), zorder=11)
ax3.text(8.65, 69.3, "Profundidad Fuste de Torre = 17,29 m (V = 0,00 Contrafrente SO → V = 17,29 Frente Río NE)",
         fontsize=6.3, fontweight="bold", color="#4ade80", ha="center", va="bottom",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#0f172a", edgecolor="#22c55e", lw=0.6), zorder=12)
ax3.text(-4.8, 39.0, "5 COLUMNAS DE ABERTURAS\nLATERALES POR PISO (U=0,00m):\n1) Balcón Curvo (V=14,1..17,3m)\n2) Estar G42: 3,27 × 2,28 m\n3) Dorm.2 G47: 2,08 × 2,44 m\n4) Baño G4: 0,82 × 1,40 m\n5) Dorm.3 G56: 1,98 × 2,44 m\n6) Suite3 G46: 0,82 × 1,40 m",
         fontsize=5.8, fontweight="bold", color="#f8fafc", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.16", facecolor="#1e293b", edgecolor="#4ade80", alpha=0.94, lw=0.8), zorder=12)
ax3.annotate("Piso 14 Oeste: Gimnasio (56,07 m²)\n+ Piscina en 'T' (25,00 m frente / 49,75 m²)",
             xy=(9.0, 63.5), xytext=(-3.5, 58.5), arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.1),
             fontsize=5.9, fontweight="bold", color="#e0f2fe", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#0c4a6e", edgecolor="#38bdf8", alpha=0.94, lw=0.7), zorder=12)
ax3.annotate("Accesos Calle Beato Roque González:\n• Peatonal NP +0,00 (Rampas 10%)\n• Vehicular PB NP ±0,00 y SS NP -2,80 m",
             xy=(15.5, 15.0), xytext=(8.5, 8.8), arrowprops=dict(arrowstyle="->", color="#fde047", lw=1.1),
             fontsize=5.9, fontweight="bold", color="#fef9c3", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#0f172a", edgecolor="#eab308", alpha=0.94, lw=0.7), zorder=12)
ax3.set_xlim(-11.5, 36.5); ax3.set_ylim(6.5, 74.5); ax3.set_aspect("equal"); ax3.grid(True, linestyle=":", alpha=0.32, color="#94a3b8")
ax3.set_xlabel("Eje Transversal V (Contrafrente SO V=0,00 m  →  Frente Río NE V=17,29 m / Basamento 20,93 m)", fontsize=8.2, fontweight="bold", color="#e2e8f0")
ax3.set_ylabel("Cota Z_SKP (m)", fontsize=8.2, fontweight="bold", color="#e2e8f0"); ax3.tick_params(colors="#cbd5e1", labelsize=7.5)

ax4 = fig1.add_subplot(gs1[1, 1]); ax4.set_facecolor("#0f172a")
ax4.set_title("4. FRENTE LATERAL SUR-ESTE (137,1° SE — PIEL VIDRIADA LATERAL DEL HALL, PORTONES Y CUERPO DE COCHERAS)",
              fontsize=9.5, fontweight="bold", color="#f8fafc", loc="left", pad=6,
              bbox=dict(boxstyle="round,pad=0.26", facecolor="#1e293b", edgecolor="#f59e0b", lw=1.1))
for k, fc, ec, lw, al, zo in [
    ("basamento", "#475569", "#64748b", 0.22, 0.75, 2),
    ("losas_balcon", "#e2e8f0", "#94a3b8", 0.22, 0.88, 3),
    ("carpinteria", "#0284c7", "#38bdf8", 0.22, 0.78, 4),
    ("barandas_vidrio", "#7dd3fc", "#0ea5e9", 0.22, 0.60, 5),
    ("vegetacion", "#22c55e", "#15803d", 0.20, 0.88, 6),
    ("piel_vidrio", "#1e3a8a", "#60a5fa", 0.35, 0.75, 6),
    ("vidrios_hall", "#06b6d4", "#cffafe", 0.45, 0.92, 7),
    ("portones", "#f97316", "#fed7aa", 0.65, 0.95, 8),
    ("coronamiento", "#cbd5e1", "#475569", 0.28, 0.85, 6),
]:
    if f_se[k]:
        ax4.add_collection(PolyCollection(f_se[k], facecolors=fc, edgecolors=ec, linewidths=lw, alpha=al, zorder=zo))
draw_level_lines(ax4, -8.5, 21.5, 22.2)
ax4.annotate("", xy=(-8.33, 22.8), xytext=(20.93, 22.8), arrowprops=dict(arrowstyle="<->", color="#f59e0b", lw=1.3), zorder=11)
ax4.text(6.30, 23.4, "Desarrollo Total Basamento Este (Cocheras PB b1–b17 y Entrepiso c1–c16) = 29,26 m (V = -8,33 a 20,93 m)",
         fontsize=6.1, fontweight="bold", color="#fde047", ha="center", va="bottom",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#0f172a", edgecolor="#f59e0b", lw=0.6), zorder=12)
ax4.text(-5.2, 41.0, "ABERTURAS LATERALES ESTE\nPOR PISO (U = 28,91 m):\n• Estar G0: 3,27 × 2,28 m\n• Dorm.2 G16: 2,08 × 2,44 m\n• Baño G19: 0,82 × 1,40 m\n• Dorm.3 G57: 1,98 × 2,44 m\n• Suite3 G52: 0,82 × 1,40 m",
         fontsize=5.8, fontweight="bold", color="#f8fafc", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.16", facecolor="#1e293b", edgecolor="#f59e0b", alpha=0.94, lw=0.8), zorder=12)
ax4.annotate("Cerramiento Vidriado Lateral Este del Hall (U=25,15 m):\nLargo Total = 10,95 m (V = 3,25 a 14,20 m)\n• Tramo N Doble Altura: 7,14 × 5,23 m\n• Tramo S Bajo Entrepiso: 3,81 × 2,40 m",
             xy=(9.5, 17.5), xytext=(5.5, 8.8), arrowprops=dict(arrowstyle="->", color="#22d3ee", lw=1.2),
             fontsize=5.8, fontweight="bold", color="#cffafe", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#083344", edgecolor="#06b6d4", alpha=0.95, lw=0.8), zorder=12)
ax4.annotate("Piso 14 Este: Quincho/SUM (44,17 m²)\n+ Pérgola Recta Casetonada (5 Col. Ø0,20 m)",
             xy=(10.0, 64.0), xytext=(-3.5, 58.5), arrowprops=dict(arrowstyle="->", color="#f43f5e", lw=1.1),
             fontsize=5.9, fontweight="bold", color="#ffe4e6", ha="center", va="center",
             bbox=dict(boxstyle="round,pad=0.14", facecolor="#4c0519", edgecolor="#f43f5e", alpha=0.94, lw=0.7), zorder=12)
ax4.set_xlim(-11.5, 36.5); ax4.set_ylim(6.5, 74.5); ax4.set_aspect("equal"); ax4.grid(True, linestyle=":", alpha=0.32, color="#94a3b8")
ax4.set_xlabel("Eje Transversal V (Sur-Oeste V=-8,33 m  →  Nor-Este V=20,93 m • Vista desde el Este +U)", fontsize=8.2, fontweight="bold", color="#e2e8f0")
ax4.set_ylabel("Cota Z_SKP (m)", fontsize=8.2, fontweight="bold", color="#e2e8f0"); ax4.tick_params(colors="#cbd5e1", labelsize=7.5)

ax5 = fig1.add_subplot(gs1[2, 0]); ax5.set_facecolor("#1e293b")
ax5.set_title("5. VISTA DESDE ARRIBA (PROYECCIÓN CENITAL Z = +71,35 m → ±0,00 m: IMPLANTACIÓN, CUBIERTAS, AZOTEA Y 4 FRENTES)",
              fontsize=9.5, fontweight="bold", color="#f8fafc", loc="left", pad=6,
              bbox=dict(boxstyle="round,pad=0.26", facecolor="#0f172a", edgecolor="#a855f7", lw=1.1))
for k, fc, ec, lw, al, zo in [
    ("basamento", "#334155", "#475569", 0.25, 0.70, 1),
    ("torre_balcones", "#94a3b8", "#64748b", 0.25, 0.60, 2),
    ("terraza_solarium", "#fde68a", "#d97706", 0.30, 0.85, 3),
    ("piscina", "#0284c7", "#bae6fd", 0.60, 0.95, 5),
    ("vegetacion", "#22c55e", "#15803d", 0.30, 0.90, 6),
    ("pergola", "#fca5a5", "#dc2626", 0.35, 0.75, 7),
    ("sala_maq_tanques", "#cbd5e1", "#1e293b", 0.45, 0.95, 8),
    ("parrillas", "#0f172a", "#f8fafc", 0.70, 0.98, 9),
    ("piel_so", "#3b82f6", "#93c5fd", 0.60, 0.90, 9),
]:
    if top_cats[k]:
        ax5.add_collection(PolyCollection(top_cats[k], facecolors=fc, edgecolors=ec, linewidths=lw, alpha=al, zorder=zo))
ax5.add_patch(patches.Circle((0.60, 12.80), radius=3.30, facecolor="#22c55e", edgecolor="#bbf7d0", alpha=0.55, lw=1.4, linestyle="--", zorder=8))
ax5.text(0.60, 12.80, "Árbol\nPatrimonial", fontsize=6.0, fontweight="bold", color="#dcfce7", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#14532d", edgecolor="#4ade80", alpha=0.92), zorder=10)
ax5.text(14.45, 19.60, "▲ FRENTE 1: FACHADA PRINCIPAL NOR-ESTE (47,1° NE • RÍO PARANÁ • 28,91 m)",
         fontsize=6.6, fontweight="bold", color="#38bdf8", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.16", facecolor="#0f172a", edgecolor="#38bdf8", lw=0.9), zorder=12)
ax5.text(14.45, -2.20, "▼ FRENTE 2: CONTRAFRENTE SUR-OESTE (PIEL DE VIDRIO 28,68 × 47,88 m)",
         fontsize=6.6, fontweight="bold", color="#93c5fd", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.16", facecolor="#0f172a", edgecolor="#3b82f6", lw=0.9), zorder=12)
ax5.text(-5.20, 8.60, "◄ FRENTE 3: LATERAL NO\n(Calle R. González • 17,29 m)",
         fontsize=6.2, fontweight="bold", color="#4ade80", ha="center", va="center", rotation=90,
         bbox=dict(boxstyle="round,pad=0.15", facecolor="#0f172a", edgecolor="#22c55e", lw=0.9), zorder=12)
ax5.text(42.20, 6.00, "► FRENTE 4: LATERAL SE\n(Basamento 29,26 m / Torre 17,29 m)",
         fontsize=6.2, fontweight="bold", color="#fde047", ha="center", va="center", rotation=90,
         bbox=dict(boxstyle="round,pad=0.15", facecolor="#0f172a", edgecolor="#f59e0b", lw=0.9), zorder=12)
ax5.text(14.50, 14.00, "Piscina en 'T' (G20)\n25,00 m frente • 49,75 m²\n(Z=61,51..62,23 m)", fontsize=5.8, fontweight="bold", color="#e0f2fe", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#0369a1", edgecolor="#7dd3fc", alpha=0.92), zorder=11)
ax5.text(5.20, 4.20, "Gimnasio Oeste\n56,07 m² (P14)", fontsize=5.8, fontweight="bold", color="#dcfce7", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#14532d", edgecolor="#4ade80", alpha=0.92), zorder=11)
ax5.text(14.50, 4.20, "Cubierta Sala Máquinas\ny Tanques (Z=65,42..71,35m)\n9,97 × 7,44 m", fontsize=5.8, fontweight="bold", color="#0f172a", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#f8fafc", edgecolor="#475569", alpha=0.92), zorder=11)
ax5.text(24.00, 4.20, "Quincho / SUM Este\n44,17 m² (P14)", fontsize=5.8, fontweight="bold", color="#78350f", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.12", facecolor="#fef3c7", edgecolor="#d97706", alpha=0.92), zorder=11)
ax5.text(35.20, 5.50, "Cuerpo Basamento Este\n(Cubierta Cocheras PB/EP\nU = 28,91 a 41,47 m)", fontsize=6.0, fontweight="bold", color="#e2e8f0", ha="center", va="center",
         bbox=dict(boxstyle="round,pad=0.14", facecolor="#1e293b", edgecolor="#94a3b8", alpha=0.92), zorder=11)
ax5.set_xlim(-7.5, 44.5); ax5.set_ylim(-9.2, 22.0); ax5.set_aspect("equal"); ax5.grid(True, linestyle=":", alpha=0.35, color="#94a3b8")
ax5.set_xlabel("Eje Longitudinal U (Ancho Total Basamento = 46,47 m [-5,00 a 41,47 m] • Ancho Torre = 28,91 m)", fontsize=8.2, fontweight="bold", color="#e2e8f0")
ax5.set_ylabel("Eje Transversal V (m)", fontsize=8.2, fontweight="bold", color="#e2e8f0"); ax5.tick_params(colors="#cbd5e1", labelsize=7.5)

ax6 = fig1.add_subplot(gs1[2, 1]); ax6.set_facecolor("#0f172a"); ax6.axis("off")
ax6.set_title("6. CUADRO COMPARATIVO DE LOS 4 FRENTES (FACHADAS) Y VISTA SUPERIOR CENITAL ([SKP-3D] • [CAD] • [RENDER])",
              fontsize=9.5, fontweight="bold", color="#f8fafc", loc="left", pad=6,
              bbox=dict(boxstyle="round,pad=0.26", facecolor="#1e293b", edgecolor="#ec4899", lw=1.1))
h6 = ["Vista / Frente", "Orientación y Extensión", "Alturas y Niveles (Z_SKP)", "Componentes, Aberturas y Materialidad"]
r6 = [
    ["1. FRENTE NOR-ESTE\n(Fachada Principal)", "47,1° NE (hacia Río Paraná)\nTorre: 28,91 m | Basam.: 46,47 m", "Z = 15,38 a 71,35 m\n(H = 55,97 m sobre PB)", "• Basamento: Pórtico 6 col. H°A° (h=5,23m) + Hall vidriado 7,67×5,23m\n• Fuste (13 p.): 2 balcones rectos 12,24×2,78m (33,82m² CAD), baranda vidrio h=1,00m\n• Eje Central: 2 plenos parrillas (0,84×1,82m, h=45,27m) + lavadero 0,90×1,08m\n• Interior Frente CAD A-05: Gran Estar-Comedor 10,14×6,18m + Cocina con isla 3,39×4,09m"],
    ["2. CONTRAFRENTE\nSUR-OESTE", "227,1° SO (Parque Paraguayo)\nAncho Piel Vidrio: 28,68 m", "Z = 12,48 a 71,35 m\n(Piel: Z=12,48..60,35 m)", "• Piel de Vidrio / Muro Cortina (RootG235, 7-PIEL): 28,68 m × 47,88 m alto\n• Espesor envolvente: 0,37 m (V = -0,07 a 0,30 m) con aluminio y DVH tonalizado\n• Coronamiento Sur: Muro ciego Sala Máquinas G52 (10,01m) + Tanques (Z=71,35m)"],
    ["3. FRENTE LATERAL\nNOR-OESTE", "317,1° NO (Calle R. González)\nTorre: 17,29 m | Basam.: 29,26 m", "Z = 12,48 a 71,35 m\n(Vereda NP -1,40..0,00 m)", "• Basamento Urbano: Árbol Patrimonial en patio NP -0,07m + 2 rampas peatonales\n  (pend. 10%) + rampa vehicular PB (NP ±0,00) + rampa Subsuelo (pend. 16% a -2,80m)\n• Fuste Lateral Oeste (x13 pisos): Esquina balcón + Estar G42 (3,27×2,28m) +\n  Dorm.2 G47 (2,08×2,44m) + Baño (0,82×1,40m) + Dorm.3 (1,98×2,44m) + Suite (0,82×1,40m)\n• Coronamiento Oeste (Piso 14): Gimnasio (56,07m²) + Piscina en 'T' (25,00m frente)"],
    ["4. FRENTE LATERAL\nSUR-ESTE", "137,1° SE (Barranca / Este)\nTorre: 17,29 m | Basam.: 29,26 m", "Z = 12,48 a 71,35 m\n(Hall Este h=5,23/2,40 m)", "• Basamento Este: Piel vidriada lateral del Hall (10,95 m largo × 5,23/2,40 m alto)\n  + cuerpo extendido de Cocheras PB (b1–b17) y EP (c1–c16) + portones 2,88×2,38m\n• Fuste Lateral Este (x13 pisos): Simétrico al NO (aberturas 3,27m, 2,08m, 0,82m, 1,98m)\n• Coronamiento Este (Piso 14): Quincho/SUM (44,17m²) + Pérgola recta (5 col. Ø0,20m)"],
    ["5. VISTA CENITAL\nDESDE ARRIBA", "Planta General (U × V)\n46,47 × 29,26 m (Basamento)", "Proyección desde\nZ = +71,35 m a ±0,00 m", "• Huella Basamento: U = -5,00..41,47 m (46,47 m) × V = -8,33..20,93 m (29,26 m)\n• Huella Torre y Azotea Común P14: 28,91 × 17,29 m (27,95×14,75m = 412,26 m² útiles)\n• Áreas 100% Comunes en PB y Piso 14 (sin unidades A ni B en ningún nivel común)"],
]
t6 = ax6.table(cellText=r6, colLabels=h6, loc="center", cellLoc="left",
               colWidths=[0.16, 0.21, 0.18, 0.45], bbox=[0.00, 0.00, 1.00, 0.96])
t6.auto_set_font_size(False); t6.set_fontsize(6.8)
for (r, c), cell in t6.get_celld().items():
    if r == 0:
        cell.set_facecolor("#3b0764"); cell.set_text_props(weight="bold", color="#f8fafc", fontsize=7.3)
        cell.set_edgecolor("#ec4899"); cell.set_linewidth(1.0)
    else:
        cell.set_facecolor("#1e293b" if r % 2 == 1 else "#0f172a")
        cell.set_text_props(weight="bold" if c in (0, 1) else "normal",
                            color="#fde047" if c == 0 else ("#38bdf8" if c == 1 else "#e2e8f0"))
        cell.set_edgecolor("#334155"); cell.set_linewidth(0.6)

out_frentes = OUT_FACH_DIR / "plano_cuatro_frentes_y_vista_superior.png"
fig1.savefig(out_frentes, dpi=175, facecolor=fig1.get_facecolor())
plt.close(fig1)
print(f"Guardada: {out_frentes}")

# ==============================================================================
# LÁMINA 3: PLANTA BAJA ACOTADA (DESDE ARRIBA), HALL COMÚN, CAD 2A Y RENDERS
# ==============================================================================
print("5/5 Renderizando Lámina de Planta Baja y Hall de Entrada...")
fig = plt.figure(figsize=(26, 19.5), dpi=175)
fig.patch.set_facecolor("#0b1120")

fig.suptitle(
    "TORRE EDMON (FIDEICOMISO COSTA POSADAS) — RELEVAMIENTO DE PLANTA BAJA (DESDE ARRIBA), HALL DE ENTRADA (ÁREA 100% COMÚN) Y FACHADAS\n"
    "Planta Baja Acotada (NPT ±0,00 m) • Lobby en Doble Altura (h = 5,23 m) • Foyer de Columnas • Árbol Patrimonial • 17 Cocheras PB (b1–b17) • Alzado y Evidencia CAD/Renders",
    fontsize=13.2, fontweight="bold", color="#f8fafc", y=0.986
)

gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.05], height_ratios=[1.12, 0.92],
                      left=0.032, right=0.985, top=0.942, bottom=0.030, wspace=0.10, hspace=0.14)

ax_pb = fig.add_subplot(gs[0, 0]); ax_pb.set_facecolor("#1e293b")
ax_pb.set_title(
    "A. VISTA DESDE ARRIBA DE PLANTA BAJA — HALL DE ENTRADA EN DOBLE ALTURA (ÁREA 100% COMÚN), ACCESOS Y 17 COCHERAS (NPT ±0,00 m)",
    fontsize=9.6, fontweight="bold", color="#f8fafc", loc="left", pad=8,
    bbox=dict(boxstyle="round,pad=0.30", facecolor="#0f172a", edgecolor="#38bdf8", lw=1.2)
)
if pb_cats["losa_pb"]:
    ax_pb.add_collection(PolyCollection(pb_cats["losa_pb"], facecolors="#334155", edgecolors="#475569", linewidths=0.25, alpha=0.55, zorder=1))

ax_pb.add_patch(patches.Rectangle((0.0, 0.0), 28.91, 17.29, linewidth=1.3, edgecolor="#94a3b8", facecolor="none", linestyle="--", zorder=3))
ax_pb.add_patch(patches.Rectangle((5.41, 14.10), 22.01, 3.31, linewidth=1.2, edgecolor="#38bdf8", facecolor="#0284c7", alpha=0.22, zorder=2))
ax_pb.add_patch(patches.Polygon([(5.41, 7.83), (5.41, 14.10), (25.25, 14.10), (25.25, 3.25), (20.86, 3.25), (20.86, 7.83)],
                                closed=True, facecolor="#fef3c7", edgecolor="#f59e0b", alpha=0.35, lw=1.6, zorder=2))
ax_pb.add_patch(patches.Rectangle((17.58, 7.83), 7.67, 6.27, linewidth=1.4, edgecolor="#06b6d4", facecolor="#cffafe", alpha=0.28, linestyle="-.", zorder=3))
ax_pb.add_patch(patches.Rectangle((-4.50, 8.00), 9.91, 9.50, linewidth=1.1, edgecolor="#22c55e", facecolor="#14532d", alpha=0.35, zorder=2))
ax_pb.add_patch(patches.Circle((0.60, 12.80), radius=3.30, facecolor="#22c55e", edgecolor="#bbf7d0", alpha=0.45, lw=1.5, linestyle="--", zorder=4))
ax_pb.add_patch(patches.Circle((0.60, 12.80), radius=0.65, facecolor="#15803d", edgecolor="#dcfce7", alpha=0.95, lw=1.2, zorder=5))
ax_pb.add_patch(patches.Rectangle((-4.50, 17.60), 14.50, 3.10, facecolor="#475569", edgecolor="#cbd5e1", alpha=0.65, lw=1.0, zorder=3))
ax_pb.add_patch(patches.Rectangle((-4.50, 14.50), 9.90, 3.00, facecolor="#64748b", edgecolor="#e2e8f0", alpha=0.60, lw=1.0, zorder=3))

for k, fc, ec, lw, al, zo in [
    ("muros_pb", "#cbd5e1", "#0f172a", 0.5, 0.95, 5),
    ("ascensores", "#c084fc", "#581c87", 0.7, 0.92, 6),
    ("vidrios_hall", "#22d3ee", "#0891b2", 0.8, 0.95, 7),
    ("marcos_hall", "#f8fafc", "#0f172a", 0.6, 0.95, 8),
    ("columnas_pb", "#ef4444", "#7f1d1d", 0.9, 0.98, 9),
    ("portones", "#f97316", "#7c2d12", 0.9, 0.95, 9),
]:
    if pb_cats[k]:
        ax_pb.add_collection(PolyCollection(pb_cats[k], facecolors=fc, edgecolors=ec, linewidths=lw, alpha=al, zorder=zo))

b_east_labels = ["b1 (2,61×5,32)", "b2 (2,60×5,32)", "b3 (2,53×5,00)", "b4 (2,53×5,00)",
                 "b5 (2,61×5,00)", "b6 (2,60×5,00)", "b7 (2,53×5,00)", "b8 (2,53×5,00)",
                 "b9 (2,52×5,00)", "b10 (2,48×5,00)", "b11 (3,33×5,67)"]
v_cursor = 18.2
for i, lbl in enumerate(b_east_labels):
    dv = 2.42 if i < 10 else 2.95
    ax_pb.add_patch(patches.Rectangle((36.20, v_cursor - dv), 5.00, dv - 0.12, facecolor="#1e3a8a", edgecolor="#60a5fa", alpha=0.55, lw=0.8, zorder=3))
    ax_pb.text(38.70, v_cursor - dv/2.0, lbl, fontsize=5.8, fontweight="bold", color="#e0f2fe", ha="center", va="center", zorder=6)
    v_cursor -= dv

internal_stalls = [
    (27.80, -7.80, 2.56, 5.20, "b12\n2,56×5,20"),
    (25.35, -2.20, 5.00, 2.46, "b13 (2,46×5,00)"),
    (25.35,  0.40, 5.00, 2.43, "b14 (2,43×5,00)"),
    (25.35,  7.80, 2.38, 5.00, "b15\n2,38×5,00"),
    (27.85,  7.80, 2.51, 5.00, "b16\n2,51×5,00"),
    (19.50, 17.60, 5.00, 2.52, "b17 (2,52×5,00)"),
]
for (su, sv, sw, sh, slbl) in internal_stalls:
    ax_pb.add_patch(patches.Rectangle((su, sv), sw, sh, facecolor="#1e3a8a", edgecolor="#93c5fd", alpha=0.55, lw=0.8, zorder=3))
    ax_pb.text(su + sw/2.0, sv + sh/2.0, slbl, fontsize=5.8, fontweight="bold", color="#e0f2fe", ha="center", va="center", zorder=6)

ax_pb.text(-5.30, 8.50, "CALLE BEATO ROQUE GONZÁLEZ\n(Vereda cota IGM 100,00 → 96,86 m)",
           fontsize=7.0, fontweight="bold", color="#fde047", ha="center", va="center", rotation=90,
           bbox=dict(boxstyle="round,pad=0.20", facecolor="#0f172a", edgecolor="#eab308", lw=0.9), zorder=12)
ax_pb.text(0.60, 11.40, "ÁRBOL PATRIMONIAL\nPRESERVADO\n(Patio NP -0,07 m\nRampas 10%)",
           fontsize=6.5, fontweight="bold", color="#dcfce7", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.16", facecolor="#14532d", edgecolor="#4ade80", alpha=0.92, lw=0.9), zorder=11)
ax_pb.text(0.20, 16.00, "INGRESO VEHICULAR PB\n(NP -1,35 → ±0,00 m)",
           fontsize=6.2, fontweight="bold", color="#f8fafc", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.14", facecolor="#334155", edgecolor="#94a3b8", alpha=0.92, lw=0.8), zorder=11)
ax_pb.text(2.50, 19.15, "RAMPA A SUBSUELO (Pend. 16% • NP -1,40 → -2,80 m • 22 Cocheras a1–a22)",
           fontsize=6.2, fontweight="bold", color="#f8fafc", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.14", facecolor="#1e293b", edgecolor="#cbd5e1", alpha=0.92, lw=0.8), zorder=11)
ax_pb.text(14.50, 15.80, "FOYER / GALERÍA CUBIERTA DE ACCESO (h = 5,23 m • Voladizo 3,31 m)\n6 Columnas Monumentales 0-COLUMNAS PB (0,21×0,78 m + Pilar 0,64×1,31 m)",
           fontsize=6.6, fontweight="bold", color="#e0f2fe", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.16", facecolor="#0c4a6e", edgecolor="#38bdf8", alpha=0.93, lw=0.9), zorder=11)
ax_pb.text(13.80, 11.65, "HALL DE ENTRADA EN DOBLE ALTURA\n(ÁREA 100% COMÚN • NP ±0,00 m • h = 5,23 m)\nFrente 19,84 m (CAD) | Caja Vidriada 7,67×6,37 m (SKP)\nPiel Vidriada en 'L': 7,67 m N + 10,95 m E",
           fontsize=6.6, fontweight="bold", color="#78350f", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.18", facecolor="#fef3c7", edgecolor="#d97706", alpha=0.95, lw=1.0), zorder=12)
ax_pb.text(8.48, 8.95, "ASC. 1 (Oeste)\n2,23×2,22 m",
           fontsize=5.9, fontweight="bold", color="#581c87", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.12", facecolor="#f3e8ff", edgecolor="#9333ea", alpha=0.94, lw=0.7), zorder=12)
ax_pb.text(19.74, 8.95, "ASC. 2 (Este)\n2,24×2,24 m\n6 Pasaj. / 450 kg",
           fontsize=5.9, fontweight="bold", color="#581c87", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.12", facecolor="#f3e8ff", edgecolor="#9333ea", alpha=0.94, lw=0.7), zorder=12)
ax_pb.text(17.00, 5.40, "ESCALERA PRESURIZADA\nRootG100 (5,05×2,61 m)",
           fontsize=6.0, fontweight="bold", color="#0f172a", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.14", facecolor="#e2e8f0", edgecolor="#475569", alpha=0.94, lw=0.8), zorder=12)
ax_pb.text(11.50, 5.40, "BAÑO / SERV.\n2,24×2,61 m",
           fontsize=5.9, fontweight="bold", color="#0f172a", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.12", facecolor="#e2e8f0", edgecolor="#475569", alpha=0.94, lw=0.7), zorder=12)
ax_pb.text(33.20, 4.50, "CALLE CIRCULACIÓN\nCOCHERAS PB\n(Ancho 6,00 / 5,60 m)\n17 Módulos (b1–b17)",
           fontsize=6.4, fontweight="bold", color="#dbeafe", ha="center", va="center",
           bbox=dict(boxstyle="round,pad=0.16", facecolor="#1e3a8a", edgecolor="#60a5fa", alpha=0.92, lw=0.9), zorder=12)
ax_pb.annotate("4 Portones Vehiculares\n(2,88×2,38 m c/u)", xy=(35.14, 16.20), xytext=(30.80, 19.30),
               arrowprops=dict(arrowstyle="->", color="#fb923c", lw=1.2),
               fontsize=6.2, fontweight="bold", color="#fff7ed", ha="center", va="center",
               bbox=dict(boxstyle="round,pad=0.14", facecolor="#9a3412", edgecolor="#fb923c", alpha=0.94, lw=0.8), zorder=12)
ax_pb.annotate("", xy=(0.0, -1.3), xytext=(28.91, -1.3), arrowprops=dict(arrowstyle="<->", color="#38bdf8", lw=1.4), zorder=11)
ax_pb.text(14.45, -1.55, "Ancho Total Fuste de Torre = 28,91 m (U = 0,00 a 28,91 m)",
           fontsize=6.6, fontweight="bold", color="#38bdf8", ha="center", va="top",
           bbox=dict(boxstyle="round,pad=0.12", facecolor="#0f172a", edgecolor="#38bdf8", lw=0.7), zorder=12)

ax_pb.set_xlim(-6.8, 42.5); ax_pb.set_ylim(-8.8, 21.5); ax_pb.set_aspect("equal")
ax_pb.grid(True, linestyle=":", alpha=0.35, color="#94a3b8")
ax_pb.set_xlabel("Eje Longitudinal U (Oeste: Calle Beato Roque González  →  Este: Sector Cocheras PB • Área 100% Común, m)", fontsize=8.6, fontweight="bold", color="#e2e8f0")
ax_pb.set_ylabel("Eje Transversal V (Contrafrente → Río NE, m)", fontsize=8.6, fontweight="bold", color="#e2e8f0")
ax_pb.tick_params(colors="#cbd5e1", labelsize=8.0)

ax_el = fig.add_subplot(gs[0, 1]); ax_el.set_facecolor("#0f172a"); ax_el.axis("off")
ax_el.set_title(
    "B. LOS 4 FRENTES Y VISTA DESDE ARRIBA (SÍNTESIS MULTIVISTA: NE, SO, NO, SE Y CENITAL)",
    fontsize=9.6, fontweight="bold", color="#f8fafc", loc="left", pad=8,
    bbox=dict(boxstyle="round,pad=0.30", facecolor="#1e293b", edgecolor="#f59e0b", lw=1.2)
)
ax_el.imshow(Image.open(out_frentes))

ax_vis = fig.add_subplot(gs[1, 0]); ax_vis.set_facecolor("#0f172a"); ax_vis.axis("off")
ax_vis.set_title(
    "C. EVIDENCIA DOCUMENTAL: PLANO EJECUTIVO CAD 2A (PLANTA BAJA) Y RENDERS OFICIALES DE FACHADA Y HALL EN DOBLE ALTURA",
    fontsize=9.6, fontweight="bold", color="#f8fafc", loc="left", pad=8,
    bbox=dict(boxstyle="round,pad=0.30", facecolor="#1e293b", edgecolor="#22c55e", lw=1.2)
)
sub_gs = gs[1, 0].subgridspec(2, 2, wspace=0.04, hspace=0.12)
vis_items = [
    (OUT_FACH_DIR / "2A-COCHERAS_PLANTA_BAJA_SIN_COCHESl_p1.png", "1. Plano Ejecutivo 2A: Planta Baja, Hall Común, Árbol y 17 Cocheras (b1–b17)"),
    (RENDERS_DIR / "14_ref_lobby_hall_acceso_doble_altura.png", "2. Render Interior: Hall de Entrada en Doble Altura (h = 5,23 m • Área 100% Común)"),
    (RENDERS_DIR / "08_ref_fachada_posterior_sur_parque_paraguayo.png", "3. Foyer de Columnas Monumentales, Piel Vidriada de 5,23 m y Árbol Patrimonial"),
    (RENDERS_DIR / "03_ref_fachada_frontal_balcones_al_rio_diurno.png", "4. Perspectiva desde Calle Beato Roque González: Pórtico, Basamento y Torre"),
]
for idx_v, (vpath, vtitle) in enumerate(vis_items):
    r_i, c_i = divmod(idx_v, 2)
    ax_sub = fig.add_subplot(sub_gs[r_i, c_i])
    ax_sub.set_facecolor("#1e293b")
    if vpath.exists():
        ax_sub.imshow(Image.open(vpath))
    ax_sub.set_title(vtitle, fontsize=7.2, fontweight="bold", color="#e2e8f0", pad=2)
    ax_sub.axis("off")

ax_tbl = fig.add_subplot(gs[1, 1]); ax_tbl.set_facecolor("#0f172a"); ax_tbl.axis("off")
ax_tbl.set_title(
    "D. SÍNTESIS DIMENSIONAL Y CONSTRUCTIVA — LAS 4 FACHADAS, BASAMENTO, HALL DE ENTRADA (ÁREA COMÚN) Y COCHERAS PB",
    fontsize=9.6, fontweight="bold", color="#f8fafc", loc="left", pad=8,
    bbox=dict(boxstyle="round,pad=0.30", facecolor="#1e293b", edgecolor="#a855f7", lw=1.2)
)
headers = ["Sector / Componente", "Cota / Ubicación (U, V, Z)", "Dimensiones Exactas", "Especificación Técnica y Fuente"]
rows = [
    ["CARÁCTER FUNCIONAL PB", "Planta Baja (NP ±0,00 m)", "100% ÁREA COMÚN", "Sin unidades A ni B: Lobby, Foyer, Núcleos y Cocheras [CAD/SKP]"],
    ["Hall Entrada (Doble Alt.)", "U=5,41..25,25 | V=7,83..14,10", "19,84×5,51m (CAD) / 7,67×6,37m", "Alt. libre h = 5,23 m (Z=15,38..20,61m) • 63,95 m² netos vidriados [SKP]"],
    ["Piel Vidriada Hall ('L')", "Frente N (V=14,1) + Este (U=25,1)", "7,67×5,23m + 10,95×5,23/2,40m", "6 paños N (1,13m) + 9 paños E (1,10m), travesaño a +2,30 m [SKP-3D]"],
    ["Foyer / Pórtico Columnas", "U=5,41..28,06 | V=13,88..17,41", "22,65 × 3,31 m (h = 5,23 m)", "5 col. H°A° 0,21×0,78 m + pilar esq. 0,64×1,31 m (0-COLUMNAS PB) [SKP]"],
    ["Árbol Patrimonial y Patio", "Retiro NO (U=-4,5..5,4, V=8..17,5)", "Patio 9,91×9,50 m (NP -0,07 m)", "Ejemplar preservado + 2 rampas peatonales pend. 10% + paso 2,17 m [CAD]"],
    ["Núcleo Ascensores 1 y 2", "U=7,37..9,60 y U=18,62..20,86", "2,23×2,22 m y 2,24×2,24 m", "6 pasaj. / 450 kg / 90 m/min • Recorrido SS, PB, EP, 1° al 14° Piso [CAD]"],
    ["Escalera y Núcleo Serv.", "U=14,46..19,51 y U=10,40..12,64", "5,05×2,61 m y 2,24×2,61 m", "Caja presurizada RootG100 (tramo 1,10 m) + Baño PB y TSG/TS PB [CAD/SKP]"],
    ["Portones y Rampas Vehic.", "Calle R. González / Frente N-E", "4 portones de 2,88 × 2,38 m", "Rampa PB (NP -1,35→0,00) + Rampa SS pend. 16% (NP -1,40→-2,80) [CAD/SKP]"],
    ["Cocheras Planta Baja", "Sector Este y Sur (NP ±0,00 m)", "17 módulos CAD (b1 a b17)", "Anchos 2,38 a 3,33 m × 5,00 a 5,67 m • Calle 6,00 m (16 comerc.) [CAD]"],
    ["Fuste Torre (13 Niveles)", "U=0,00..28,91 | V=0,00..17,29", "28,91 × 17,29 m (ΔZ = 39,90 m)", "Pisos 1 a 13 (Z=20,44..60,45 m) • Paso tipo ΔZ = 3,057 m [SKP-3D]"],
    ["1. Fachada NE (Río)", "Orientación 47,1° NE (V=17,29m)", "28,91 × 39,90 m + Basamento", "2 balcones rectos 12,24×2,78 m (33,82 m² CAD) + baranda vidrio h=1,00 m [CAD/SKP]"],
    ["Eje Central Parrillas NE", "U=12,55..13,39 y 15,52..16,36", "2 plenos 0,84×1,82m (h=45,27m)", "Chapa negra [0136_Charcoal]2 + 2 col. ventanas lavadero 0,90×1,08m [SKP]"],
    ["Frente Interior Semipiso", "Por ala residencial (Oeste / Este)", "Estar 10,14×6,18 | Cocina 3,39×4,09", "CAD A-05: Estar-Comedor + Cocina c/isla al frente (SKP: 2 vanos 4,80 y 4,02m)"],
    ["2. Contrafrente SO (Piel)", "V = -0,07..0,30 m (Parque Parag.)", "28,68 m ancho × 47,88 m alto", "Muro Cortina / Piel de Vidrio RootG235 (layer 7-PIEL, Z=12,48..60,35) [SKP]"],
    ["3 y 4. Laterales NO y SE", "U = 0,00 m (NO) y U = 28,91 m (SE)", "Desarrollo V = 17,29 m × 39,90 m", "Estar lat. 3,27×2,28m + Dorm.2 2,08×2,44m + Dorm.3 1,98×2,44m + 2 baños [SKP]"],
    ["5. Vista Cenital y Alt.", "Basam. 46,47×29,26m | Torre 28,91×17,29", "H_total = 58,87 m (+55,97 m s/PB)", "Azotea común (+47,00 m) + Sala Máq. (+50,04 m) + Reserva (+55,97 m) [SKP]"],
]
table = ax_tbl.table(cellText=rows, colLabels=headers, loc="center", cellLoc="left",
                     colWidths=[0.22, 0.24, 0.24, 0.30], bbox=[0.00, 0.00, 1.00, 0.96])
table.auto_set_font_size(False); table.set_fontsize(6.9)
for (r, c), cell in table.get_celld().items():
    if r == 0:
        cell.set_facecolor("#1e1b4b"); cell.set_text_props(weight="bold", color="#f8fafc", fontsize=7.4)
        cell.set_edgecolor("#a855f7"); cell.set_linewidth(1.0)
    else:
        bg = "#1e293b" if r % 2 == 1 else "#0f172a"
        if r == 1:
            bg = "#422006"
        cell.set_facecolor(bg)
        txt_col = "#fde047" if (r == 1 or c == 2) else ("#38bdf8" if c == 0 else "#e2e8f0")
        cell.set_text_props(weight="bold" if (c in (0, 2) or r == 1) else "normal", color=txt_col)
        cell.set_edgecolor("#334155"); cell.set_linewidth(0.6)

out_png = OUT_FACH_DIR / "plano_relevamiento_fachada_y_hall_pb.png"
fig.savefig(out_png, dpi=175, facecolor=fig.get_facecolor())
plt.close(fig)
print(f"Guardada: {out_png}")
