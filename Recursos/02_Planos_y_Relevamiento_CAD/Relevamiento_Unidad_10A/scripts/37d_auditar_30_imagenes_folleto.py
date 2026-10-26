import os
from PIL import Image, ImageDraw

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
folleto_dir = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Catalogo_Renders_Referencia_Folleto"

all_files = sorted([f for f in os.listdir(folleto_dir) if f.endswith(".png") or f.endswith(".jpg")])

# Sheet A: files 01 to 15 (3x5 grid)
sheet_a = Image.new("RGB", (960, 1100), (18, 18, 18))
draw_a = ImageDraw.Draw(sheet_a)
for idx, fname in enumerate(all_files[:15]):
    im = Image.open(os.path.join(folleto_dir, fname)).convert("RGB")
    im.thumbnail((300, 190))
    x = (idx % 3) * 320 + 10
    y = (idx // 3) * 218 + 22
    sheet_a.paste(im, (x, y))
    draw_a.text((x, y - 16), fname[:34], fill=(255, 220, 100))

sheet_a.save(os.path.join(OUT_DIR, "audit_30_folleto_part1_01_15.jpg"), quality=52)

# Sheet B: files 16 to 30 (3x5 grid)
sheet_b = Image.new("RGB", (960, 1100), (18, 18, 18))
draw_b = ImageDraw.Draw(sheet_b)
for idx, fname in enumerate(all_files[15:30]):
    im = Image.open(os.path.join(folleto_dir, fname)).convert("RGB")
    im.thumbnail((300, 190))
    x = (idx % 3) * 320 + 10
    y = (idx // 3) * 218 + 22
    sheet_b.paste(im, (x, y))
    draw_b.text((x, y - 16), fname[:34], fill=(255, 220, 100))

sheet_b.save(os.path.join(OUT_DIR, "audit_30_folleto_part2_16_30.jpg"), quality=52)

for fn in ("audit_30_folleto_part1_01_15.jpg", "audit_30_folleto_part2_16_30.jpg"):
    print(fn, os.path.getsize(os.path.join(OUT_DIR, fn)))
