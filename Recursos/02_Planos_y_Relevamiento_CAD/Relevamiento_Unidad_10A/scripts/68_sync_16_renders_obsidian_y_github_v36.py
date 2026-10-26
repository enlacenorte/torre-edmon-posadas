import os
import shutil
import subprocess
from PIL import Image

RENDERS_DIR = r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos\Renders_Canonicos_V36_Kimi31"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
LAMINAS_DIR = r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos"
PROMPTS_MD = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\kimi31_16_master_prompts_renders_canonicos_v36.md"
ESTUDIO_MD = r"c:\Proyecto Antigravity Edmon\ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"

OBS_ROOT = r"C:\Boveda Obsidian\Boveda Obsidian"
OBS_PROJ = os.path.join(OBS_ROOT, r"01 - Proyectos\Torre Edmon Posadas")
OBS_RENDERS = os.path.join(OBS_PROJ, r"Sistema_Conocimiento_V34\renders_canonicos_v36")
OBS_LAMINAS = os.path.join(OBS_PROJ, r"Sistema_Conocimiento_V34\laminas_tecnicas")
OBS_AUDITORIA = os.path.join(OBS_PROJ, r"Sistema_Conocimiento_V34\auditoria_kimi31")
os.makedirs(OBS_RENDERS, exist_ok=True)
os.makedirs(OBS_LAMINAS, exist_ok=True)
os.makedirs(OBS_AUDITORIA, exist_ok=True)

# 1. Compress preview of 09_LAMINA < 52 KB
png09 = os.path.join(BRAIN_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png")
prev09 = os.path.join(BRAIN_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36_preview.jpg")
im09 = Image.open(png09).convert("RGB").resize((960, 696), Image.Resampling.LANCZOS)
for q in [50, 44, 38, 32]:
    im09.save(prev09, "JPEG", quality=q, optimize=True)
    if os.path.getsize(prev09) < 52000:
        break
print("09_LAMINA preview size:", os.path.getsize(prev09))

# 2. Copy all 16 renders + 09_LAMINA + prompts MD to Obsidian
for fn in sorted(os.listdir(RENDERS_DIR)):
    src = os.path.join(RENDERS_DIR, fn)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(OBS_RENDERS, fn))

shutil.copy2(png09, os.path.join(OBS_LAMINAS, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png"))
shutil.copy2(PROMPTS_MD, os.path.join(OBS_AUDITORIA, "kimi31_16_master_prompts_renders_canonicos_v36.md"))

# 3. Append Seccion 13 to ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md if not present
with open(PROMPTS_MD, "r", encoding="utf-8") as f:
    prompts_txt = f.read()

with open(ESTUDIO_MD, "r", encoding="utf-8") as f:
    est_txt = f.read()

if "## SECCIÓN 13:" not in est_txt:
    sec13 = (
        "\n\n---\n\n"
        "## SECCIÓN 13: DIRECCIÓN DE ARTE KIMI 3.1 Y CATÁLOGO MAESTRO DE 16 RENDERS PROFESIONALES CANÓNICOS (`V3.6`)\n\n"
        "- **Lámina Técnica de Catálogo**: `09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png` (`3200 × 2320 px`)\n"
        "- **Directorio de Renders Canónicos (`1376 × 768 px`)**: `Resultados imagenes y videos/Renders_Canonicos_V36_Kimi31/`\n\n"
        + prompts_txt
    )
    est_txt += sec13
    with open(ESTUDIO_MD, "w", encoding="utf-8") as f:
        f.write(est_txt)
    shutil.copy2(ESTUDIO_MD, os.path.join(OBS_PROJ, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"))
    print("Updated ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md with Seccion 13.")

# 4. Update 00_DOSSIER.md in Obsidian
dossier_p = os.path.join(OBS_PROJ, "00_DOSSIER.md")
with open(dossier_p, "r", encoding="utf-8") as f:
    d_txt = f.read()

if "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png" not in d_txt:
    d_txt += (
        "  - `09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36.png` (`V3.6` con los 16 renders profesionales canónicos auditados por Kimi 3.1: "
        "01 Fachada Entrada, 02 Hall y Ascensores, 03 Área Social 13,60×6,18 m, 04a Balcón al Río, 04b Balcón a Parrilla, "
        "05 Cocina e Isla Calacatta 4 Banquetas, 06 Vista desde Explanada Anfiteatro, 07 Vista desde Costanera, "
        "08 Vista desde Embarcación en el Río, 09 Vista Aérea Edificio+Anfiteatro+Costanera, 10 Vista Aérea Terraza Piso 14°, "
        "11 Vista Terraza a Piscina Infinita, 12 Vista desde Gym a Terraza, 13 Vista Camastros y Piscina, "
        "14 Vista S.U.M. Piso 14° y 15 Vista Master Bedroom Suite Principal)\n"
    )
    with open(dossier_p, "w", encoding="utf-8") as f:
        f.write(d_txt)
    print("Updated 00_DOSSIER.md in Obsidian.")

# 5. Git commit & push both repos
def git_sync(repo_dir, msg):
    subprocess.run(["git", "add", "-A"], cwd=repo_dir, check=True)
    st = subprocess.run(["git", "status", "--porcelain"], cwd=repo_dir, capture_output=True, text=True)
    if st.stdout.strip():
        subprocess.run(["git", "commit", "-m", msg], cwd=repo_dir, check=True)
        subprocess.run(["git", "push"], cwd=repo_dir, check=True)
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo_dir, capture_output=True, text=True).stdout.strip()
        print(f"Pushed {repo_dir} -> commit {rev}")
    else:
        print(f"No changes to commit in {repo_dir}")

git_sync(OBS_ROOT, "feat(edmon-v3.6): add 16 canonical renders + lamina 09 + seccion 13 kimi 3.1")
git_sync(r"c:\Proyecto Antigravity Edmon", "feat(v3.6): add 16 canonical renders + lamina 09 master catalog + seccion 13 kimi 3.1")
