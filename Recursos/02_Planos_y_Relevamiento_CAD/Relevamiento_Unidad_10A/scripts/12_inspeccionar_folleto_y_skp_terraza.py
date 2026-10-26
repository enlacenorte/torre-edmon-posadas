"""Explora las páginas del Folleto Oficial, renders Kuri UltraHD y textos de planos buscando toda la información de Terraza, Piscina, Solárium, Gym y SUM."""
import json
import sys
from pathlib import Path
import pymupdf as fitz

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"c:\Proyecto Antigravity Edmon")
OUT_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Terraza_Amenities"

# 1. Ver todas las imágenes y archivos en Recursos relacionados con terraza/piscina/sum/gym/corte
for p in sorted((ROOT / "Recursos").rglob("*")):
    if p.is_file():
        n = p.name.lower()
        if any(k in n for k in ["terraza", "rooftop", "piscina", "pileta", "solarium", "gym", "gimnasio", "sum", "quincho", "corte", "vista", "superficie", "folleto"]):
            print("FILE:", p.relative_to(ROOT))

# 2. Inspeccionar las 33 páginas de Folleto_Oficial_Torre_Edmon_33pag.pdf
folleto = ROOT / "Recursos/05_Documentacion_Legal_y_Folletos/Folleto_Oficial_Torre_Edmon_33pag.pdf"
doc = fitz.open(folleto)
print(f"\nFolleto: {len(doc)} páginas")
for i, page in enumerate(doc):
    txt = " ".join(page.get_text("text").split())
    imgs = page.get_images()
    print(f"  Pág {i+1:02d}: {len(imgs)} imgs | texto: {txt[:140]}")
    # Guardar miniatura de las páginas 1 a 12 y 20 a 33 para identificar plantas/amenities
    if i + 1 in (4, 5, 6, 7, 8, 9, 10, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33):
        pix = page.get_pixmap(dpi=120)
        pix.save(str(OUT_DIR / "img" / f"folleto_pag_{i+1:02d}.png"))
