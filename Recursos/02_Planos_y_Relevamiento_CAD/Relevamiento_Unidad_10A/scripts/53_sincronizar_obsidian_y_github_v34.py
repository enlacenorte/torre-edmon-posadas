import os
import shutil
import subprocess

ROOT_EDMON = r"c:\Proyecto Antigravity Edmon"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
OBS_VAULT = r"C:\Boveda Obsidian\Boveda Obsidian"
OBS_EDMON = os.path.join(OBS_VAULT, "01 - Proyectos", "Torre Edmon Posadas")
OBS_V34 = os.path.join(OBS_EDMON, "Sistema_Conocimiento_V34")
os.makedirs(OBS_V34, exist_ok=True)
os.makedirs(os.path.join(OBS_V34, "laminas_tecnicas"), exist_ok=True)
os.makedirs(os.path.join(OBS_V34, "auditoria_kimi31"), exist_ok=True)
os.makedirs(os.path.join(OBS_V34, "fotos_reales_sitio"), exist_ok=True)

# 1. Copy Master Markdown & JSON files to OBS_EDMON and OBS_V34
master_files = [
    "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json",
    "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md",
    "MASTER_HANDOVER_LLM_TORRE_EDMON.md",
    "ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES.md",
    "CATALOGO_RENDERS_REFERENCIA_FOLLETO.md",
]
for mf in master_files:
    src = os.path.join(ROOT_EDMON, mf)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(OBS_EDMON, mf))
        shutil.copy2(src, os.path.join(OBS_V34, mf))
        print("Copied master file to Obsidian:", mf)

# Fix image paths inside Obsidian copy of ESTUDIO_PROFUNDO so Obsidian renders them locally from Sistema_Conocimiento_V34/laminas_tecnicas
obs_estudio_path = os.path.join(OBS_EDMON, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
if os.path.exists(obs_estudio_path):
    txt = open(obs_estudio_path, "r", encoding="utf-8").read()
    txt = txt.replace("C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/", "Sistema_Conocimiento_V34/laminas_tecnicas/")
    open(obs_estudio_path, "w", encoding="utf-8").write(txt)

# 2. Copy the 6 Technical Plates + Real Site Photos to both ROOT_EDMON and OBS_V34/laminas_tecnicas
plates = [
    "01_LAMINA_FORENSE_15_ERRORES_Y_CAUSAS_RAIZ.png",
    "02_LAMINA_ARQUITECTURA_SISTEMA_ROBUSTO_V3_6_FASES.png",
    "03_LAMINA_MAPA_MAESTRO_UNIDAD_10A_Y_10B_ZONIFICACION.png",
    "04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png",
    "05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png",
    "06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png",
    "streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg",
    "foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg",
    "zoom_a05_area_social_y_cocina_cotas.jpg",
]
for pl in plates:
    src = os.path.join(BRAIN_DIR, pl)
    if not os.path.exists(src):
        src = os.path.join(ROOT_EDMON, pl)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(OBS_V34, "laminas_tecnicas", pl))
        shutil.copy2(src, os.path.join(ROOT_EDMON, pl))
        print("Copied plate/photo:", pl)

# 3. Copy all Kimi 3.1 Red-Team Audit files (Sections 1 to 10)
aud_dir = os.path.join(ROOT_EDMON, "Recursos", "02_Planos_y_Relevamiento_CAD", "Relevamiento_Unidad_10A", "auditoria_kimi31")
if os.path.exists(aud_dir):
    for f in os.listdir(aud_dir):
        if f.endswith(".md") or f.endswith(".json"):
            shutil.copy2(os.path.join(aud_dir, f), os.path.join(OBS_V34, "auditoria_kimi31", f))
            print("Copied Kimi 3.1 audit file:", f)

# 4. Update 00_DOSSIER.md in Obsidian with the complete V3.4 Knowledge System index
dossier_path = os.path.join(OBS_EDMON, "00_DOSSIER.md")
if os.path.exists(dossier_path):
    d_txt = open(dossier_path, "r", encoding="utf-8").read()
    v34_block = """
## Sistema Maestro de Conocimiento y Auditoría Red-Team Kimi 3.1 (`V3.4` — 2026-10-26)
- **Estado**: `3.4.0-KIMI31-REDTEAM-CANONICAL` (Sincronizado en Bóveda de Obsidian y GitHub).
- **Documentos Maestros Canónicos**:
  - [[ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON|Estudio Profundo Red-Team Kimi 3.1 y Sistema Robusto Torre Edmon (Secciones 1 a 10 - V3.4)]]
  - [[MASTER_HANDOVER_LLM_TORRE_EDMON|Master Handover LLM & Prompting Canónico Torre Edmon (V3.4)]]
  - [[ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES|Estudio Urbanístico Territorial, Barranca, Costanera y Sightlines]]
  - [[CATALOGO_RENDERS_REFERENCIA_FOLLETO|Catálogo Auditado de los 30 Renders de Referencia del Folleto Oficial]]
  - `SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json` (Base de Datos Estructurada con Geometría CAD `PLANTA_TIPO_OFICIAL_A05.pdf`, Linderos Reales y Cámaras Canónicas)
- **Láminas Técnicas de Alta Resolución (`Sistema_Conocimiento_V34/laminas_tecnicas/`)**:
  - `01_LAMINA_FORENSE_15_ERRORES_Y_CAUSAS_RAIZ.png`
  - `02_LAMINA_ARQUITECTURA_SISTEMA_ROBUSTO_V3_6_FASES.png`
  - `03_LAMINA_MAPA_MAESTRO_UNIDAD_10A_Y_10B_ZONIFICACION.png`
  - `04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png` (`V3.3` con fotogrametría real del lindero sur de 3 plantas y despeje del lindero norte)
  - `05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png` (`V3.2` con medidas exactas `A05`: `13,60 m × 6,18 m`, alacena de punta a punta e isla Calacatta de `2,55 m` para 4 banquetas)
  - `06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png` (`V3.4` con captura real de Street View `-27.3538357, -55.8935637`, árbol junto a medianera izquierda frente al portón y gradas del Anfiteatro a la derecha)
"""
    if "Sistema Maestro de Conocimiento y Auditoría Red-Team Kimi 3.1" not in d_txt:
        d_txt = d_txt.rstrip() + "\n" + v34_block
        open(dossier_path, "w", encoding="utf-8").write(d_txt)
        print("Updated 00_DOSSIER.md in Obsidian")
