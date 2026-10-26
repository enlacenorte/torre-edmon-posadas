"""Extrae inventario completo de bloques en Unidad A y genera el plano técnico zonificado y acotado."""
import json
import sys
from collections import Counter
from pathlib import Path
import ezdxf
from ezdxf import bbox
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, FancyBboxPatch

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
doc = ezdxf.readfile(ROOT.parent / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf")
msp = doc.modelspace()

BOX = (3906.0, 3923.6, 339.2, 360.8)

# 1. Inventario de bloques en Unidad A (x <= 3922.2)
bloques_ua = []
for e in msp.query("INSERT"):
    p = e.dxf.insert
    if 3906.0 <= p.x <= 3922.2 and 339.2 <= p.y <= 360.8:
        bloques_ua.append({
            "name": e.dxf.name,
            "layer": e.dxf.layer,
            "x": round(p.x, 2),
            "y": round(p.y, 2),
            "rot": round(e.dxf.get("rotation", 0.0), 1),
        })

resumen_bloques = Counter((b["name"], b["layer"]) for b in bloques_ua)
inventario_out = {
    "total_bloques_unidad_a": len(bloques_ua),
    "resumen_por_tipo": [
        {"bloque": k[0], "capa": k[1], "cantidad": v}
        for k, v in sorted(resumen_bloques.items(), key=lambda x: (-x[1], x[0][0]))
    ],
    "instancias": bloques_ua,
}
(ROOT / "data" / "unidad_a_equipamiento_bloques.json").write_text(
    json.dumps(inventario_out, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"Bloques en Unidad A: {len(bloques_ua)} ({len(resumen_bloques)} tipos únicos)")
for item in inventario_out["resumen_por_tipo"]:
    print(f"  {item['cantidad']:2d}x  [{item['capa']}]  {item['bloque']}")

# 2. Render del plano técnico zonificado y acotado de la Unidad 10 A
# Eliminar HATCH/SOLID densos dentro de definiciones de bloques para evitar manchas negras
for blk in doc.blocks:
    if blk.name.startswith("*Model") or blk.name.startswith("*Paper"):
        continue
    for e in list(blk):
        if e.dxftype() in ("HATCH", "SOLID"):
            try:
                blk.delete_entity(e)
            except Exception:
                pass

cfg = Configuration(
    color_policy=ColorPolicy.BLACK,
    background_policy=BackgroundPolicy.WHITE,
    lineweight_scaling=0.55,
)

ents = []
polys_pisos = []
for e in msp:
    if e.dxftype() in ("HATCH", "SOLID"):
        continue
    try:
        b = bbox.extents([e])
        if not b.has_data:
            continue
        cx, cy = (b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2
        if BOX[0] <= cx <= BOX[1] and BOX[2] <= cy <= BOX[3] and b.size.x < 60:
            ents.append(e)
            if e.dxftype() == "LWPOLYLINE" and e.closed and e.dxf.layer == "c-PISOS" and cx < 3922.2:
                pts = [(p[0], p[1]) for p in e.get_points("xy")]
                polys_pisos.append((cx, cy, pts))
    except Exception:
        pass

fig = plt.figure(figsize=(16, 19), dpi=220)
ax = fig.add_axes([0.03, 0.07, 0.94, 0.85])

# Colorear polígonos c-PISOS según zona funcional
for cx, cy, pts in polys_pisos:
    if cy < 342.6:
        color, alpha = "#38bdf8", 0.24  # Balcón aterrazado
    elif cy < 348.8 and cx < 3918.8:
        color, alpha = "#fbbf24", 0.20  # Gran Estar-Comedor
    elif cy < 350.5 and cx >= 3918.8:
        color, alpha = "#f97316", 0.20  # Cocina + Lavadero
    elif cy >= 354.5 and cx > 3918.0:
        color, alpha = "#a855f7", 0.20  # Dormitorio 3 en Suite
    elif cx < 3914.0 and cy >= 348.5:
        color, alpha = "#22c55e", 0.20  # Master Suite + Dorm 2 + Baños
    else:
        color, alpha = "#94a3b8", 0.20  # Palier privado / Hall / Toilette
    ax.add_patch(MplPolygon(pts, closed=True, facecolor=color, edgecolor="none", alpha=alpha, zorder=1))

Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_entities(ents)

# Etiquetas técnicas de cada local (coordenadas reales CAD verificadas y despejadas)
etiquetas = [
    (3914.8, 340.95, "1. BALCÓN CORRIDO CON PARRILLA\n12,24 × 2,78 m  |  33,82 m² netos CAD\nVista franca Río Paraná + Encarnación", "#0369a1"),
    (3921.25, 341.45, "PARRILLA\n2,09 × 0,68 m", "#0f172a"),
    (3914.6, 346.15, "2. GRAN ESTAR – COMEDOR PRINCIPAL\n10,14 × 6,18 m (sector living 4,05 m)\n47,93 m² piso neto  |  Cielorraso social: 57,58 m²", "#b45309"),
    (3920.3, 345.75, "3. COCINA INTEGRADA + ISLA\n3,39 × 4,09 m (paso 2,09 m + isla 0,69 m)\n15,52 m² | Puerta directa al Balcón (1,26 m)", "#c2410c"),
    (3920.4, 348.20, "4. LAVADERO INDEPENDIENTE\n2,64 × 1,99 m (~5,25 m²)\nSalida a Palier Técnico", "#9a3412"),
    (3916.2, 348.10, "5. PALIER PRIVADO (1,91 × 2,27 m)\nAscensor c/ puerta automática en cabina", "#334155"),
    (3917.25, 350.00, "6. TOILETTE\n1,60 × 1,12 m (1,86 m²)", "#334155"),
    (3915.2, 352.65, "7. HALL Y PASO ÍNTIMO\n3,24 × 2,46 m + pasillo 1,10 m\n13,86 m² netos", "#475569"),
    (3910.4, 350.45, "8. DORMITORIO 2 (OESTE)\n4,99 × 3,21 m (4,11 m libres + placard)\n14,52 m² piso  |  Vista Árbol Patrimonial", "#15803d"),
    (3911.3, 353.35, "9. BAÑO SECUNDARIO COMPLETO\n4,17 × 1,40 m  |  5,71 m²", "#166534"),
    (3910.3, 356.10, "10. MASTER SUITE (DORM. 1)\n4,01 × 3,33 m + Vestidor 2,22 × 3,33 m\nTotal: 6,24 × 3,33 m (22,29 + 8,59 m²)", "#14532d"),
    (3913.6, 356.35, "VESTIDOR\nPASANTE\n8,59 m²", "#14532d"),
    (3911.1, 358.85, "11. BAÑO EN SUITE PRINCIPAL\n4,46 × 1,44 m  |  6,34 m² (Hidromasaje + Ducha)", "#166534"),
    (3919.3, 357.15, "12. DORMITORIO 3 EN SUITE\n3,97 × 2,60 m (largo total 5,10 m)\n13,27 m² netos", "#6b21a8"),
    (3920.2, 354.95, "13. BAÑO SUITE 3\n2,74 × 1,26 m (3,32 m²)", "#6b21a8"),
    (3922.6, 351.80, "PALIER TÉCNICO\nY ESCALERA\n(Común)", "#64748b"),
]

for x, y, txt, col in etiquetas:
    ax.text(
        x, y, txt,
        ha="center", va="center",
        fontsize=7.3, fontweight="bold", color=col,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="white", edgecolor=col, alpha=0.96, lw=1.15),
        zorder=25,
    )

# Vectores de orientación y visuales externas
ax.annotate(
    "▼ FRENTE AL RÍO PARANÁ · COSTANERA · ENCARNACIÓN (N-NE)",
    xy=(3914.8, 339.45), xytext=(3914.8, 339.45),
    ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0284c7",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#f0f9ff", edgecolor="#0284c7", lw=1.4),
    zorder=25,
)
ax.annotate(
    "◄ RETIRO LATERAL 10,09 m · ÁRBOL PATRIMONIAL PRESERVADO (O-NO)",
    xy=(3906.35, 349.5), xytext=(3906.35, 349.5),
    ha="left", va="center", rotation=90, fontsize=8.5, fontweight="bold", color="#15803d",
    bbox=dict(boxstyle="round,pad=0.3", facecolor="#f0fdf4", edgecolor="#15803d", lw=1.2),
    zorder=25,
)
ax.annotate(
    "▲ CONTRAFRENTE URBANO · ACCESO CALLE BEATO ROQUE GONZÁLEZ (S-SO)",
    xy=(3914.8, 360.45), xytext=(3914.8, 360.45),
    ha="center", va="top", fontsize=9.0, fontweight="bold", color="#475569",
    bbox=dict(boxstyle="round,pad=0.3", facecolor="#f8fafc", edgecolor="#475569", lw=1.2),
    zorder=25,
)

ax.set_aspect("equal", adjustable="box")
ax.set_xlim(BOX[0], BOX[1])
ax.set_ylim(BOX[2], BOX[3])
ax.axis("off")

# Encabezado y pie técnico
fig.suptitle(
    "TORRE EDMON — RELEVAMIENTO ARQUITECTÓNICO INTEGRAL UNIDAD 10 A (PISO 10)\n"
    "Fideicomiso Costa Posadas · Comercializa: Inmobiliaria Río Paraná · Calle Beato Roque González, Villa Sarita (Posadas)",
    fontsize=12.5, fontweight="bold", y=0.965, color="#0f172a"
)
fig.text(
    0.5, 0.028,
    "Cota Piso 10: NPT +36,08 m (+132,85 m s.n.m. · +49,85 m sobre Río Paraná)  |  "
    "Superficie CAD Pisos 1–10: 165,63 m² cubiertos + 32,66 m² balcón = 198,29 m² propios\n"
    "Polígonos Netos de Solado CAD: 151,19 m² int. + 33,82 m² balcón = 185,01 m² netos  |  "
    "Superficie Comercial Oficial Folleto: 218,00 m² propios  |  Fuente: Plano Ejecutivo A-05 (2025) & kury_clean.dxf",
    ha="center", va="center", fontsize=8.5, color="#334155",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="#f1f5f9", edgecolor="#cbd5e1", lw=1.0)
)

out_img = ROOT / "img" / "plano_relevamiento_integral_10A.png"
fig.savefig(out_img, dpi=220, facecolor="white")
plt.close(fig)
print("Plano generado:", out_img)
