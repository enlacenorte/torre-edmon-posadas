import os
import json
import urllib.request
from PIL import Image
import io

OUT_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"

base_lh3 = "https://lh3.googleusercontent.com/gpms-cs-s/AM4Q-U_hWTAmLnG4x2d5bjgHQ4OXbp0aSq693qy2L9QY7hGU-aU1qjetkBbPLwv2QVE17VU6d34OjxQNwrwxwaNm-QDjUl4FDO_smxDUD84W90fXincPxzhKRyRCSRZ9_woIajnv90U8"

# 1. Exact og:image URL (fo100, ya280.395, pi-16.376)
url_fo100 = f"{base_lh3}=w1200-h800-k-no-pi-16.376228727055206-ya280.39580348851985-ro0-fo100"

req = urllib.request.Request(url_fo100, headers={"User-Agent": "Mozilla/5.0"})
data = urllib.request.urlopen(req, timeout=20).read()
img = Image.open(io.BytesIO(data)).convert("RGB")

full_path = os.path.join(OUT_DIR, "streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg")
img.save(full_path, "JPEG", quality=92)
print("Saved full Street View image:", full_path, img.size)

# Also copy to BRAIN_DIR
brain_full = os.path.join(BRAIN_DIR, "streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg")
img.save(brain_full, "JPEG", quality=88)

# Save < 55 KB preview for read_file inspection
prev = img.copy()
prev.thumbnail((840, 560), Image.Resampling.LANCZOS)
prev_path = os.path.join(BRAIN_DIR, "streetview_explanada_anfiteatro_preview.jpg")
prev.save(prev_path, "JPEG", quality=70, optimize=True)
print("Saved preview:", prev_path, os.path.getsize(prev_path), "bytes")
