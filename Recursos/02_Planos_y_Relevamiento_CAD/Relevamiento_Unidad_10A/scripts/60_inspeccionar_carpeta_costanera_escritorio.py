import os
import shutil
import json
import subprocess
from PIL import Image, ImageDraw

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
DEST_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Costanera_Posadas_Real"
os.makedirs(DEST_DIR, exist_ok=True)

candidates = [
    r"C:\Users\enlac.DESKTOP-21V7ONG\OneDrive\Desktop\costanera",
    r"C:\Users\enlac.DESKTOP-21V7ONG\Desktop\costanera",
    r"C:\Users\enlac.DESKTOP-21V7ONG\OneDrive\Escritorio\costanera",
    r"C:\Users\enlac.DESKTOP-21V7ONG\Escritorio\costanera",
]
src_dir = None
for c in candidates:
    if os.path.exists(c):
        src_dir = c
        break

if not src_dir:
    user_root = r"C:\Users\enlac.DESKTOP-21V7ONG"
    for d in os.listdir(user_root):
        p = os.path.join(user_root, d)
        if os.path.isdir(p) and d.lower() in ["desktop", "escritorio", "onedrive"]:
            for root, dirs, files in os.walk(p):
                for dr in dirs:
                    if "costanera" in dr.lower():
                        src_dir = os.path.join(root, dr)
                        break
                if src_dir:
                    break

print("FOUND COSTANERA DIR:", src_dir)
if not src_dir:
    raise FileNotFoundError("No se encontró la carpeta costanera en el Escritorio")

catalog = []
images_for_grid = []

for root, dirs, files in os.walk(src_dir):
    for f in sorted(files):
        fp = os.path.join(root, f)
        sz = os.path.getsize(fp)
        ext = os.path.splitext(f)[1].lower()
        dest_fp = os.path.join(DEST_DIR, f)
        if not os.path.exists(dest_fp) or os.path.getsize(dest_fp) != sz:
            shutil.copy2(fp, dest_fp)
        item = {
            "filename": f,
            "source_path": fp,
            "project_path": dest_fp,
            "size_bytes": sz,
            "size_mb": round(sz / (1024 * 1024), 2),
            "ext": ext,
        }
        if ext in [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".avif"]:
            try:
                im = Image.open(fp).convert("RGB")
                item["type"] = "image"
                item["width"], item["height"] = im.size
                images_for_grid.append((f, im.copy()))
            except Exception as e:
                # Try ffmpeg conversion if avif/webp fails in PIL
                try:
                    tmp_jpg = os.path.join(DEST_DIR, f + "_conv.jpg")
                    subprocess.run(["ffmpeg", "-y", "-i", fp, tmp_jpg], capture_output=True)
                    if os.path.exists(tmp_jpg):
                        im = Image.open(tmp_jpg).convert("RGB")
                        item["type"] = "image"
                        item["width"], item["height"] = im.size
                        images_for_grid.append((f, im.copy()))
                except Exception as e2:
                    item["error"] = str(e2)
        elif ext in [".mp4", ".mov", ".avi", ".mkv", ".webm"]:
            item["type"] = "video"
            try:
                r = subprocess.run(
                    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,codec_name:format=duration", "-of", "json", fp],
                    capture_output=True, text=True
                )
                probe = json.loads(r.stdout)
                item["probe"] = probe
                dur = float(probe.get("format", {}).get("duration", 10.0))
                item["duration_s"] = round(dur, 2)
                kf_dir = os.path.join(DEST_DIR, "keyframes")
                os.makedirs(kf_dir, exist_ok=True)
                item["keyframes"] = []
                for idx, pct in enumerate([0.10, 0.35, 0.65, 0.90]):
                    ts = round(dur * pct, 2)
                    kf_name = f"{os.path.splitext(f)[0]}_kf{idx+1}_{int(pct*100)}pct.jpg"
                    kf_path = os.path.join(kf_dir, kf_name)
                    subprocess.run(
                        ["ffmpeg", "-y", "-ss", str(ts), "-i", fp, "-frames:v", "1", "-q:v", "4", kf_path],
                        capture_output=True
                    )
                    if os.path.exists(kf_path):
                        item["keyframes"].append(kf_path)
                        im_kf = Image.open(kf_path).convert("RGB")
                        images_for_grid.append((f"{f} [t={ts}s]", im_kf.copy()))
            except Exception as e:
                item["error"] = str(e)
        catalog.append(item)

with open(os.path.join(DEST_DIR, "catalogo_costanera_posadas.json"), "w", encoding="utf-8") as f:
    json.dump(catalog, f, indent=2, ensure_ascii=False)

print(f"Total files found: {len(catalog)} | Visual frames to inspect: {len(images_for_grid)}")
for c in catalog:
    print(" -", c["filename"], c.get("type"), f"{c['size_mb']} MB", c.get("width", ""), c.get("duration_s", ""))

chunk_size = 6
for sheet_idx in range(0, len(images_for_grid), chunk_size):
    chunk = images_for_grid[sheet_idx:sheet_idx+chunk_size]
    cols = 3
    rows = 2
    cw, ch = 360, 240
    sheet = Image.new("RGB", (cols * cw, rows * ch), (18, 22, 28))
    dr = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(chunk):
        r_i = i // cols
        c_i = i % cols
        x0, y0 = c_i * cw, r_i * ch
        im_thumb = im.resize((cw - 8, ch - 30), Image.Resampling.LANCZOS)
        sheet.paste(im_thumb, (x0 + 4, y0 + 4))
        dr.rectangle([x0 + 4, y0 + ch - 26, x0 + cw - 4, y0 + ch - 4], fill=(15, 20, 28))
        dr.text((x0 + 8, y0 + ch - 23), label[:42], fill=(255, 220, 100))
    sheet_path = os.path.join(BRAIN_DIR, f"contact_sheet_costanera_{sheet_idx//chunk_size + 1}.jpg")
    sheet.save(sheet_path, "JPEG", quality=68, optimize=True)
    print("Saved sheet:", sheet_path, os.path.getsize(sheet_path), "bytes")
