import os
import json
import fitz
from PIL import Image, ImageDraw

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"

pdfs = {
    "informe_fundaciones": r"c:\Proyecto Antigravity Edmon\Recursos\05_Documentacion_Legal_y_Folletos\Estudios_de_Suelo_e_Informes_Geotecnicos\Informe Fundaciones Edif de calle Beato R. Gonzalez y Costanera - Posadas.pdf",
    "kuri_superficies": r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Planos_Kuri_Oficiales_PDF\KURI_180220-Superficies.pdf",
    "kuri_p11_13": r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Planos_Kuri_Oficiales_PDF\KURI_180220-p TIPO 11 13.pdf",
}

extracted = {}
for k, p in pdfs.items():
    if os.path.exists(p):
        doc = fitz.open(p)
        pages = []
        for idx, page in enumerate(doc):
            pages.append({
                "page": idx + 1,
                "text": page.get_text("text")
            })
        extracted[k] = pages
        print(f"{k}: {len(pages)} pages")
        # Also save a small render of kuri_superficies and kuri_p11_13
        if k in ("kuri_superficies", "kuri_p11_13"):
            pix = doc[0].get_pixmap(dpi=150)
            im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            im.thumbnail((1100, 1100))
            im.save(os.path.join(OUT_DIR, f"zoom_{k}.jpg"), quality=68)

with open(os.path.join(OUT_DIR, "geotecnia_y_superficies_text.json"), "w", encoding="utf-8") as f:
    json.dump(extracted, f, ensure_ascii=False, indent=2)

# Also make a contact sheet of the exterior / urban brochure references (01 to 17)
folleto_dir = r"c:\Proyecto Antigravity Edmon\Recursos\01_Renders_Oficiales_y_Material_Promocional\Renders_Referencia_Folleto"
ext_files = [
    "01_ref_costanera_posadas_contexto_urbano.png",
    "02_ref_edificio_vista_aerea_rio_parana.png",
    "03_ref_fachada_principal_acceso_vehicular.png",
    "04_ref_acceso_peatonal_escalinata_jerarquica.png",
    "05_ref_hall_acceso_doble_altura_madera.png",
    "06_ref_lobby_ascensores_panoramicos.png",
    "09_ref_terraza_piscina_infinita_vista_rio.png",
    "11_ref_quincho_parrilla_azotea_cubierta.png",
    "24_ref_balcon_terraza_parrilla_vista_rio.png",
]

sheet = Image.new("RGB", (1200, 900), (20, 20, 20))
draw = ImageDraw.Draw(sheet)
for idx, fname in enumerate(ext_files):
    p = os.path.join(folleto_dir, fname)
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        im.thumbnail((380, 270))
        x = (idx % 3) * 400 + 10
        y = (idx // 3) * 300 + 25
        sheet.paste(im, (x, y))
        draw.text((x, y - 18), fname[:38], fill=(255, 220, 100))

sheet.save(os.path.join(OUT_DIR, "sheet_folleto_01_11_exteriores.jpg"), quality=68)
print("Saved sheet_folleto_01_11_exteriores.jpg:", os.path.getsize(os.path.join(OUT_DIR, "sheet_folleto_01_11_exteriores.jpg")))
