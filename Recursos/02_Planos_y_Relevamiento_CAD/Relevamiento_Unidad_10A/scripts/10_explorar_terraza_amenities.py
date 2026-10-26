"""Explora todos los planos PDF, páginas del folleto y clusters espaciales en kury_clean.dxf buscando Terraza, Piscina, Solarium, Gym y SUM."""
import json
import sys
from pathlib import Path
import pymupdf as fitz
import ezdxf

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"c:\Proyecto Antigravity Edmon")

print("=== 1. ARCHIVOS PDF EN 02_Planos_y_Relevamiento_CAD Y 05_Documentacion_Legal_y_Folletos ===")
for folder in ["02_Planos_y_Relevamiento_CAD", "03_Folleto_Comercial_y_Brochure", "05_Documentacion_Legal_y_Folletos"]:
    p = ROOT / "Recursos" / folder
    if p.exists():
        for f in sorted(p.rglob("*.pdf")):
            try:
                doc = fitz.open(f)
                print(f"PDF: {f.relative_to(ROOT)} ({len(doc)} págs)")
                for i, page in enumerate(doc):
                    txt = " ".join(page.get_text("text").split())
                    if any(k in txt.lower() for k in ["piscina", "solarium", "solárium", "gimnasio", "gym", "sum", "terraza", "azotea", "quincho", "amenities"]):
                        print(f"   [Pág {i+1}] {txt[:220]}")
                    elif len(doc) <= 5:
                        print(f"   [Pág {i+1} (todo)] {txt[:220]}")
            except Exception as e:
                print(f"   Error en {f.name}: {e}")

print("\n=== 2. TEXTOS Y CLUSTERS ESPACIALES EN kury_clean.dxf ===")
dxf_path = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf"
doc_dxf = ezdxf.readfile(dxf_path)
msp = doc_dxf.modelspace()
for e in msp.query("TEXT MTEXT"):
    t = e.dxf.text if e.dxftype() == "TEXT" else e.text
    p = e.dxf.insert
    print(f"  DXF TEXT ({p.x:.1f}, {p.y:.1f}) [{e.dxf.layer}]: {t}")

print("\n=== 3. LAYOUTS EN kury_clean.dxf ===")
for layout in doc_dxf.layouts:
    print(f"  Layout: {layout.name} (entidades: {len(layout)})")
    for e in layout.query("TEXT MTEXT"):
        t = e.dxf.text if e.dxftype() == "TEXT" else e.text
        print(f"    [{layout.name}] {t}")
