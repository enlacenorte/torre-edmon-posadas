"""Rasteriza los PDF oficiales a PNG (alta resolución) para lectura visual de cotas."""
import sys
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT.parent / "Planos_Kuri_Oficiales_PDF"
OUT = ROOT / "img"; OUT.mkdir(exist_ok=True)
for name, zoom in [("KURI_180220-p TIPO 1 10.pdf", 4), ("KURI_180220-Superficies.pdf", 4),
                   ("PLANTA_TIPO_OFICIAL_A05.pdf", 3)]:
    doc = pymupdf.open(PDF_DIR / name)
    pg = doc[0]
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    stem = Path(name).stem.replace(" ", "_")
    pix.save(OUT / f"{stem}_full.png")
    print(stem, pix.width, pix.height, "page pts", pg.rect)
