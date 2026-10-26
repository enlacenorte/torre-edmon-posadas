"""Inspecciona los viewports de TERRAZA, TECHOS, PRIMER PISO, CORTE y VISTAS en kury_clean.dxf, descubre todos los clusters espaciales en Modelspace y rasteriza los PDFs de SUM/Amenities."""
import json
import sys
from collections import defaultdict
from pathlib import Path
import ezdxf
from ezdxf import bbox
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pymupdf as fitz

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"c:\Proyecto Antigravity Edmon")
OUT_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Terraza_Amenities"
(OUT_DIR / "img").mkdir(parents=True, exist_ok=True)
(OUT_DIR / "data").mkdir(parents=True, exist_ok=True)

dxf_path = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf"
doc = ezdxf.readfile(dxf_path)
msp = doc.modelspace()

print("=== 1. VIEWPORTS EN CADA LAYOUT DE kury_clean.dxf ===")
viewports_info = {}
for layout in doc.layouts:
    if layout.name == "Model":
        continue
    vps = []
    for e in layout:
        if e.dxftype() == "VIEWPORT":
            vt = e.dxf.get("view_target_point", (0, 0, 0))
            vc = e.dxf.get("view_center_point", (0, 0))
            vh = e.dxf.get("view_height", 0)
            w = e.dxf.get("width", 0)
            h = e.dxf.get("height", 0)
            vps.append({
                "id": e.dxf.get("id", 0),
                "target": (round(vt[0], 2), round(vt[1], 2)),
                "center": (round(vc[0], 2), round(vc[1], 2)),
                "view_height": round(vh, 2),
                "paper_w_h": (round(w, 2), round(h, 2)),
                "model_center_approx": (round(vt[0] + vc[0], 2), round(vt[1] + vc[1], 2)),
            })
    viewports_info[layout.name] = vps
    print(f"Layout [{layout.name}]: {vps}")

print("\n=== 2. CLUSTERS ESPACIALES EN MODELSPACE DE kury_clean.dxf ===")
# Agrupar entidades por celda de 100x100 m
grid = defaultdict(list)
for e in msp:
    try:
        b = bbox.extents([e])
        if not b.has_data or b.size.x > 500:
            continue
        cx, cy = (b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2
        gx, gy = int(round(cx / 100.0) * 100), int(round(cy / 100.0) * 100)
        grid[(gx, gy)].append((e, b))
    except Exception:
        pass

clusters = []
for (gx, gy), items in sorted(grid.items(), key=lambda x: -len(x[1])):
    xs = [it[1].extmin.x for it in items] + [it[1].extmax.x for it in items]
    ys = [it[1].extmin.y for it in items] + [it[1].extmax.y for it in items]
    box = (round(min(xs), 1), round(max(xs), 1), round(min(ys), 1), round(max(ys), 1))
    # Buscar textos dentro de este cluster (incluyendo dentro de bloques INSERT)
    txts = []
    for e, _ in items:
        if e.dxftype() in ("TEXT", "MTEXT"):
            txts.append(e.dxf.text if e.dxftype() == "TEXT" else e.text)
        elif e.dxftype() == "INSERT":
            bname = e.dxf.name
            if bname in doc.blocks:
                for be in doc.blocks[bname]:
                    if be.dxftype() in ("TEXT", "MTEXT"):
                        txts.append(be.dxf.text if be.dxftype() == "TEXT" else be.text)
    clusters.append({"grid": (gx, gy), "count": len(items), "bbox": box, "sample_texts": list(dict.fromkeys(txts))[:25]})
    print(f"Cluster {gx},{gy}: {len(items)} ents | bbox={box} | textos={clusters[-1]['sample_texts'][:12]}")

(OUT_DIR / "data" / "dxf_clusters_y_viewports.json").write_text(
    json.dumps({"viewports": viewports_info, "clusters": clusters}, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

# 3. Rasterizar PDFs clave de SUM, Pisos 11-13 y Entrepiso
pdfs_to_render = [
    (ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Planos_Kuri_Oficiales_PDF/Planta SUM.pdf", "Planta_SUM.png"),
    (ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Planos_Kuri_Oficiales_PDF/KURI_180220-p TIPO 11 13.pdf", "KURI_Pisos_11_a_13_proyeccion_terraza.png"),
    (ROOT / "Recursos/02_Planos_y_Relevamiento_CAD/Cocheras_Subsuelo_y_Fundaciones/3A-COCHERAS ENTREPISO SIN COCHESl.pdf", "Entrepiso_3A_Gym_Cocheras.png"),
]
for pdf_file, out_name in pdfs_to_render:
    if pdf_file.exists():
        fdoc = fitz.open(pdf_file)
        pix = fdoc[0].get_pixmap(dpi=220)
        pix.save(str(OUT_DIR / "img" / out_name))
        print("Renderizado PDF:", out_name, f"({pix.width}x{pix.height})")
