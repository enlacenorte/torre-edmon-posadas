# -*- coding: utf-8 -*-
import os
import json
import pymupdf as fitz
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"c:\Proyecto Antigravity Edmon")
REC = ROOT / "Recursos"
ART = Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")

def get_font(sz, bold=False):
    for n in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        p = Path(r"C:\Windows\Fonts") / n
        if p.exists():
            return ImageFont.truetype(str(p), sz)
    return ImageFont.load_default()

f_lbl = get_font(14, True)

# 1. Build contact sheet of primary site photos & croquis:
img_paths = [
    ("1. croquis de toda la manzana.jpeg", REC / "02_Planos_y_Relevamiento_CAD/Planos_Kuri_Oficiales_PDF/croquis de toda la manzana.jpeg"),
    ("2. croquis lotes divididos.jpg", REC / "05_Documentacion_Legal_y_Folletos/Estudios_de_Suelo_e_Informes_Geotecnicos/croquis lotes divididos.jpg"),
    ("3. FOTO AEREA ZOOM.jpg", next((REC / "05_Documentacion_Legal_y_Folletos/Estudios_de_Suelo_e_Informes_Geotecnicos").glob("FOTO*ZOOM.jpg"))),
    ("4. barranca.JPG", REC / "04_Fotografia_Dron_y_Renders/Tomas_Dron_y_Entorno_Posadas/barranca.JPG"),
    ("5. fachada para sol.jpg", REC / "02_Planos_y_Relevamiento_CAD/Planos_Kuri_Oficiales_PDF/fachada para sol.jpg"),
    ("6. IMG-20220117-WA0008.jpg", REC / "05_Documentacion_Legal_y_Folletos/Actas_Ordenanzas_y_Tramites/IMG-20220117-WA0008.jpg"),
    ("7. IMG-20240108-WA0009.jpg", REC / "05_Documentacion_Legal_y_Folletos/Actas_Ordenanzas_y_Tramites/IMG-20240108-WA0009.jpg"),
    ("8. Dobladora.PNG", REC / "05_Documentacion_Legal_y_Folletos/Actas_Ordenanzas_y_Tramites/Dobladora.PNG"),
    ("9. 30_ref_mapa_masterplan", REC / "04_Fotografia_Dron_y_Renders/Catalogo_Renders_Referencia_Folleto/30_ref_mapa_masterplan_ubicacion_costanera.png"),
]

sheet1 = Image.new("RGB", (1350, 960), (16, 20, 28))
d1 = ImageDraw.Draw(sheet1)
for idx, (lbl, p) in enumerate(img_paths):
    r, c = divmod(idx, 3)
    x0, y0 = 15 + c * 445, 15 + r * 315
    if p.exists():
        im = Image.open(p).convert("RGB")
        im.thumbnail((430, 275), Image.Resampling.LANCZOS)
        sheet1.paste(im, (x0, y0 + 26))
    d1.text((x0, y0 + 4), lbl, fill=(255, 220, 110), font=f_lbl)

sheet1.save(ART / "sheet_fuentes_primarias_terreno.jpg", "JPEG", quality=70)
print("sheet_fuentes_primarias_terreno.jpg size:", (ART / "sheet_fuentes_primarias_terreno.jpg").stat().st_size)

# Also create individual readable zooms (< 50 KB each) of:
# - croquis lotes divididos.jpg
# - FOTO AEREA ZOOM.jpg
# - barranca.JPG
# - fachada para sol.jpg
for name_out, p in [
    ("zoom_croquis_lotes_divididos.jpg", img_paths[1][1]),
    ("zoom_foto_aerea_sitio.jpg", img_paths[2][1]),
    ("zoom_barranca_real.jpg", img_paths[3][1]),
    ("zoom_fachada_parasol.jpg", img_paths[4][1]),
]:
    if p.exists():
        im = Image.open(p).convert("RGB")
        im.thumbnail((850, 850), Image.Resampling.LANCZOS)
        im.save(ART / name_out, "JPEG", quality=68)
        print(name_out, (ART / name_out).stat().st_size)

# 2. Render pages of Acta acuerdo vecinos calle rocha altura maxima.pdf and Ordenanza 492
legal_pdfs = [
    ("Acta_vecinos_rocha", REC / "05_Documentacion_Legal_y_Folletos/Actas_Ordenanzas_y_Tramites/Acta acuerdo vecinos calle rocha altura maxima.pdf"),
    ("Ord_492_Anexo", REC / "05_Documentacion_Legal_y_Folletos/Actas_Ordenanzas_y_Tramites/Ordenanza 492  Anexo Junio 2022.pdf"),
    ("Ord_492_ProyNuevo", REC / "05_Documentacion_Legal_y_Folletos/Actas_Ordenanzas_y_Tramites/Ordenanza 492 2022 proyecto nuevo.pdf"),
]

pdf_thumbs = []
pdf_texts = {}
for tag, pdf_p in legal_pdfs:
    if pdf_p.exists():
        doc = fitz.open(str(pdf_p))
        txt_pages = []
        for pg_i, pg in enumerate(doc):
            t = pg.get_text("text").strip()
            if t:
                txt_pages.append(f"--- Pág {pg_i+1} ---\n{t}")
            pix = pg.get_pixmap(dpi=120)
            pim = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            pdf_thumbs.append((f"{tag} p.{pg_i+1}", pim))
        pdf_texts[tag] = "\n".join(txt_pages)

with open(ART / "legal_pdfs_text.json", "w", encoding="utf-8") as f:
    json.dump(pdf_texts, f, ensure_ascii=False, indent=2)
print("Total PDF pages rendered:", len(pdf_thumbs))

# Save contact sheets of the legal PDF pages (12 per sheet)
for s_i in range(0, len(pdf_thumbs), 12):
    chunk = pdf_thumbs[s_i:s_i+12]
    sh = Image.new("RGB", (1280, 960), (20, 24, 32))
    dr = ImageDraw.Draw(sh)
    for j, (lbl, pim) in enumerate(chunk):
        r, c = divmod(j, 4)
        x0, y0 = 10 + c * 315, 10 + r * 315
        pim.thumbnail((300, 280), Image.Resampling.LANCZOS)
        sh.paste(pim, (x0, y0 + 24))
        dr.text((x0, y0 + 4), lbl, fill=(255, 220, 110), font=f_lbl)
    out_sh = ART / f"sheet_legal_pdfs_{s_i//12 + 1}.jpg"
    sh.save(out_sh, "JPEG", quality=68)
    print(out_sh.name, out_sh.stat().st_size)
