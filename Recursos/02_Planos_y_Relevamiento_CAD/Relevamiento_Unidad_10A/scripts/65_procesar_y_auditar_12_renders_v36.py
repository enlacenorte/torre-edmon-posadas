import os
import shutil
from PIL import Image, ImageDraw, ImageFont

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
OUT_DIR = r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos\Renders_Canonicos_V36_Kimi31"
os.makedirs(OUT_DIR, exist_ok=True)

mapping = [
    ("01_fachada_entrada_edificio_1793044487824.jpg", "01_fachada_entrada_edificio.jpg", "01. Fachada Entrada (Beato Roque González N°414)"),
    ("02_hall_entrada_y_ascensores_1793044709155.jpg", "02_hall_entrada_y_ascensores.jpg", "02. Hall de Entrada Doble Altura y Ascensores"),
    ("04b_vista_balcon_hacia_la_parrilla_1793044338287.jpg", "04b_vista_balcon_hacia_la_parrilla.jpg", "04b. Vista de Balcón hacia la Parrilla"),
    ("05_vista_cocina_e_isla_calacatta_1793044539900.jpg", "05_vista_cocina_e_isla_calacatta.jpg", "05. Cocina (Alacena Punta a Punta + Isla 4 Banquetas)"),
    ("06_vista_frontal_edificio_desde_anfiteatro_1793044696390.jpg", "06_vista_frontal_edificio_desde_anfiteatro.jpg", "06. Vista al Edificio desde Explanada Anfiteatro"),
    ("07_vista_frontal_edificio_desde_costanera_1793044862968.jpg", "07_vista_frontal_edificio_desde_costanera.jpg", "07. Vista al Edificio sobre Barranca desde Costanera"),
    ("08_vista_edificio_desde_embarcacion_rio_1793044366388.jpg", "08_vista_edificio_desde_embarcacion_rio.jpg", "08. Vista al Edificio y Anfiteatro desde Embarcación"),
    ("09_vista_aerea_edificio_anfiteatro_costanera_1793044531697.jpg", "09_vista_aerea_edificio_anfiteatro_costanera.jpg", "09. Vista Aérea Dron: Edificio, Anfiteatro y Costanera"),
    ("10_vista_aerea_terraza_piso14_1793044687806.jpg", "10_vista_aerea_terraza_piso14.jpg", "10. Vista Aérea Dron: Terraza Piso 14° (SUM/Piscina/Gym)"),
    ("11_vista_desde_terraza_a_la_piscina_1793044856050.jpg", "11_vista_desde_terraza_a_la_piscina.jpg", "11. Vista desde Terraza a Piscina Infinita y Río"),
    ("12_vista_desde_gym_hacia_terraza_png_1793044473380.jpg", "12_vista_desde_gym_hacia_terraza.jpg", "12. Vista desde el Gym Piso 14° hacia la Terraza"),
    ("13_vista_camastros_y_piscina_png_1793044632535.jpg", "13_vista_camastros_y_piscina.jpg", "13. Vista de Camastros y Piscina Infinita Piso 14°"),
]

copied = []
for src_name, dst_name, title in mapping:
    src_p = os.path.join(BRAIN_DIR, src_name)
    dst_p = os.path.join(OUT_DIR, dst_name)
    if os.path.exists(src_p):
        shutil.copy2(src_p, dst_p)
        im = Image.open(dst_p).convert("RGB")
        copied.append((dst_name, title, im))
        print("Copied:", dst_name, im.size)

# Create 2 contact sheets (<58KB each) to inspect all 12 images with read_file
for idx, chunk in enumerate([copied[:6], copied[6:]]):
    cols, rows = 3, 2
    cw, ch = 360, 235
    sheet = Image.new("RGB", (cols * cw, rows * ch), (16, 20, 28))
    dr = ImageDraw.Draw(sheet)
    for i, (fn, title, im) in enumerate(chunk):
        r_i, c_i = i // cols, i % cols
        x0, y0 = c_i * cw, r_i * ch
        th = im.resize((cw - 8, ch - 28), Image.Resampling.LANCZOS)
        sheet.paste(th, (x0 + 4, y0 + 4))
        dr.rectangle([x0 + 4, y0 + ch - 24, x0 + cw - 4, y0 + ch - 4], fill=(12, 16, 24))
        dr.text((x0 + 8, y0 + ch - 21), title[:46], fill=(255, 220, 100))
    sp = os.path.join(BRAIN_DIR, f"v36_renders_audit_sheet_{idx+1}.jpg")
    sheet.save(sp, "JPEG", quality=68, optimize=True)
    print("Saved audit sheet:", sp, os.path.getsize(sp), "bytes")
