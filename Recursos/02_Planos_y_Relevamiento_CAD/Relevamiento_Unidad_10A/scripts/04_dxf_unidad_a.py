"""Medición de la Unidad A en kury_clean.dxf (planta tipo 2do-13avo, en metros).
- Cotas (DIMENSION) dentro del recorte de la unidad
- Polígonos de capas de superficie / pisos con su área
- Render PNG del recorte (ezdxf drawing + matplotlib)
"""
import json, sys, collections
from pathlib import Path
import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
DXF = ROOT.parent / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf"
(ROOT / "data").mkdir(exist_ok=True); (ROOT / "img").mkdir(exist_ok=True)

# Recorte de la planta tipo completa y de la Unidad A (izquierda, lado Árbol Patrimonial / Roque González)
FLOOR = (3896.0, 3948.0, 322.0, 363.0)
UA = (3896.0, 3922.3, 322.0, 363.0)
inside = lambda x, y, b: b[0] <= x <= b[1] and b[2] <= y <= b[3]

doc = ezdxf.readfile(DXF); msp = doc.modelspace()

dims = []
for e in msp.query("DIMENSION"):
    try: m = e.get_measurement(); m = m if isinstance(m, (int, float)) else abs(m)
    except Exception: continue
    p = e.dxf.get("text_midpoint") or e.dxf.get("defpoint")
    if p is not None and inside(p.x, p.y, FLOOR):
        dims.append({"m": round(m, 3), "x": round(p.x, 2), "y": round(p.y, 2), "layer": e.dxf.layer,
                     "unidad": "A" if inside(p.x, p.y, UA) else "B/común"})
print(f"Cotas en planta: {len(dims)} (A: {sum(d['unidad']=='A' for d in dims)})")
for d in sorted(dims, key=lambda d: (d["unidad"], d["y"], d["x"])):
    print(f"  {d['unidad']:8s} {d['m']:7.3f} m  @({d['x']},{d['y']})")

polys = []
for e in msp.query("LWPOLYLINE"):
    if not e.closed: continue
    pts = [(p[0], p[1]) for p in e.get_points("xy")]
    if len(pts) < 3: continue
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    if not inside(cx, cy, FLOOR): continue
    a = 0.5 * abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts))))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    polys.append({"layer": e.dxf.layer, "area": round(a, 2), "cx": round(cx, 2), "cy": round(cy, 2),
                  "w": round(max(xs) - min(xs), 2), "h": round(max(ys) - min(ys), 2), "n": len(pts),
                  "unidad": "A" if inside(cx, cy, UA) else "B/común"})
print("\nPolígonos cerrados por capa (planta):", collections.Counter(p["layer"] for p in polys))
for p in sorted(polys, key=lambda p: -p["area"]):
    if p["area"] >= 1.0 and p["layer"] not in ("A_Equipamiento", "A_Sanitarios"):
        print(f"  {p['unidad']:8s} {p['layer']:28s} {p['area']:8.2f} m²  {p['w']}x{p['h']}  c=({p['cx']},{p['cy']})")

hatches = []
for e in msp.query("HATCH"):
    try:
        bb = ezdxf.bbox.extents([e])
        cx, cy = (bb.extmin.x + bb.extmax.x) / 2, (bb.extmin.y + bb.extmax.y) / 2
    except Exception: continue
    if inside(cx, cy, FLOOR):
        hatches.append({"layer": e.dxf.layer, "pattern": e.dxf.pattern_name, "cx": round(cx, 2), "cy": round(cy, 2),
                        "w": round(bb.size.x, 2), "h": round(bb.size.y, 2), "unidad": "A" if inside(cx, cy, UA) else "B/común"})
print("\nHatches:", len(hatches))
for h in hatches: print("  ", h)

json.dump({"dims": dims, "polys": polys, "hatches": hatches}, open(ROOT / "data" / "unidad_a_medicion_dxf.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# Render
for name, box, dpi in [("dxf_planta_tipo_completa.png", FLOOR, 200), ("dxf_unidad_A.png", UA, 300)]:
    fig = plt.figure(figsize=((box[1]-box[0])/2.5, (box[3]-box[2])/2.5))
    ax = fig.add_axes([0, 0, 1, 1])
    ctx = RenderContext(doc)
    Frontend(ctx, MatplotlibBackend(ax)).draw_layout(msp, finalize=True)
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3])
    fig.savefig(ROOT / "img" / name, dpi=dpi, facecolor="white"); plt.close(fig)
    print("PNG:", name)
