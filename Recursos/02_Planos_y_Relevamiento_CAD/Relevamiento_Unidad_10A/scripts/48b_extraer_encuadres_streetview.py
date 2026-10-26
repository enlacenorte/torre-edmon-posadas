import os
import urllib.request
from PIL import Image
import io

OUT_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"

base_lh3 = "https://lh3.googleusercontent.com/gpms-cs-s/AM4Q-U_hWTAmLnG4x2d5bjgHQ4OXbp0aSq693qy2L9QY7hGU-aU1qjetkBbPLwv2QVE17VU6d34OjxQNwrwxwaNm-QDjUl4FDO_smxDUD84W90fXincPxzhKRyRCSRZ9_woIajnv90U8"

# Also fetch the exact URL heading/fov (ya312.4, fo60) and a balanced architectural framing (ya295, pi-12, fo85)
for tag, ya, pi, fo in [
    ("exact_url_ya312_fo55", 312.4, -16.38, 55),
    ("balanced_ya292_pi22_fo90", 292.0, -22.0, 90),
]:
    url = f"{base_lh3}=w1200-h800-k-no-pi{pi}-ya{ya}-ro0-fo{fo}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=20).read()
        img = Image.open(io.BytesIO(data)).convert("RGB")
        p_out = os.path.join(OUT_DIR, f"streetview_anfiteatro_{tag}.jpg")
        img.save(p_out, "JPEG", quality=90)
        prev = img.copy()
        prev.thumbnail((720, 480), Image.Resampling.LANCZOS)
        p_prev = os.path.join(BRAIN_DIR, f"streetview_anfiteatro_{tag}_prev.jpg")
        prev.save(p_prev, "JPEG", quality=70, optimize=True)
        print("Saved:", tag, os.path.getsize(p_prev), "bytes")
    except Exception as e:
        print("Error on", tag, e)
