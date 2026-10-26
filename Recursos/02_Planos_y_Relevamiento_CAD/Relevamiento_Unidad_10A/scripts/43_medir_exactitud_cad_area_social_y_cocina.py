import os
import json
import fitz
import ezdxf
from PIL import Image

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"

pdf_a05 = None
dxf_path = None
for root, dirs, files in os.walk(r"c:\Proyecto Antigravity Edmon"):
    for f in files:
        if f == "PLANTA_TIPO_OFICIAL_A05.pdf":
            pdf_a05 = os.path.join(root, f)
        elif f == "kury_clean.dxf":
            dxf_path = os.path.join(root, f)

print("Found pdf_a05:", pdf_a05)
print("Found dxf_path:", dxf_path)

doc = fitz.open(pdf_a05)
page = doc[0]
pix = page.get_pixmap(dpi=250)
im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
w, h = im.size
crop_social = im.crop((int(w * 0.08), int(h * 0.42), int(w * 0.56), int(h * 0.88)))
crop_social.thumbnail((950, 950))
crop_social.save(os.path.join(OUT_DIR, "zoom_a05_area_social_y_cocina_cotas.jpg"), quality=60)
print("Saved zoom_a05_area_social_y_cocina_cotas.jpg:", os.path.getsize(os.path.join(OUT_DIR, "zoom_a05_area_social_y_cocina_cotas.jpg")))

blocks = page.get_text("blocks")
text_items = []
for b in blocks:
    txt = b[4].strip().replace("\n", " ")
    if txt:
        text_items.append({"bbox": [round(b[0], 1), round(b[1], 1), round(b[2], 1), round(b[3], 1)], "text": txt})

dxf_info = {}
if dxf_path and os.path.exists(dxf_path):
    dwg = ezdxf.readfile(dxf_path)
    msp = dwg.modelspace()
    texts = []
    for e in msp.query("TEXT MTEXT DIMENSION"):
        if e.dxftype() == "TEXT":
            texts.append({"type": "TEXT", "text": e.dxf.text, "pos": [round(e.dxf.insert.x, 2), round(e.dxf.insert.y, 2)]})
        elif e.dxftype() == "MTEXT":
            texts.append({"type": "MTEXT", "text": e.text, "pos": [round(e.dxf.insert.x, 2), round(e.dxf.insert.y, 2)]})
        elif e.dxftype() == "DIMENSION":
            texts.append({"type": "DIM", "text": getattr(e.dxf, "text", ""), "actual": round(getattr(e.dxf, "actual_measurement", 0.0), 2)})
    dxf_info["texts_and_dims"] = texts

with open(os.path.join(OUT_DIR, "a05_and_dxf_social_metrics.json"), "w", encoding="utf-8") as f:
    json.dump({"a05_blocks": text_items, "dxf": dxf_info}, f, ensure_ascii=False, indent=2)
print("Saved a05_and_dxf_social_metrics.json")
