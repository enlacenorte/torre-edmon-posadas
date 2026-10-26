"""Extrae texto vectorial (cotas, rótulos, niveles) de los PDF oficiales Kuri con PyMuPDF.
Salida: ../data/pdf_textos.json + resumen por consola.
"""
import json, sys, re
from pathlib import Path
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT.parent / "Planos_Kuri_Oficiales_PDF"
OUT = ROOT / "data"; OUT.mkdir(exist_ok=True)

targets = ["PLANTA_TIPO_OFICIAL_A05.pdf", "KURI_180220-p TIPO 1 10.pdf", "KURI_180220-Superficies.pdf",
           "KURI_180220-Planta Tipo_1 100.pdf", "KURI_180221-Planta Tipo_1 100.pdf", "KURI_180220-p TIPO 11 13.pdf"]
res = {}
for name in targets:
    p = PDF_DIR / name
    if not p.exists():
        print("FALTA", name); continue
    doc = pymupdf.open(p)
    pages = []
    for pg in doc:
        words = pg.get_text("words")  # x0,y0,x1,y1,word,block,line,wordno
        spans = [{"t": w[4], "x": round(w[0], 1), "y": round(w[1], 1)} for w in words]
        draw = pg.get_drawings()
        pages.append({"size": [round(pg.rect.width), round(pg.rect.height)], "n_words": len(spans),
                      "n_drawings": len(draw), "words": spans})
    res[name] = pages
    allw = [w["t"] for pg in pages for w in pg["words"]]
    nums = [w for w in allw if re.fullmatch(r"[+-]?\d+[.,]\d+", w)]
    print(f"\n### {name}: pages={len(pages)} words={len(allw)} drawings={[pg['n_drawings'] for pg in pages]}")
    print("Texto:", " ".join(allw)[:1500])
    print("Numéricos:", nums[:200])
json.dump(res, open(OUT / "pdf_textos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
