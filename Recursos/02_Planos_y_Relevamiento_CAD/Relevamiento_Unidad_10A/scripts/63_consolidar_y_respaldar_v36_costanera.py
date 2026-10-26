import os
import json
import shutil
import subprocess

ROOT_EDMON = r"c:\Proyecto Antigravity Edmon"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
OBS_VAULT = r"C:\Boveda Obsidian\Boveda Obsidian"
OBS_EDMON = os.path.join(OBS_VAULT, "01 - Proyectos", "Torre Edmon Posadas")
OBS_V34 = os.path.join(OBS_EDMON, "Sistema_Conocimiento_V34")

SEC12_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\kimi31_seccion12_morfologia_materiales_costanera_posadas.md"
sec12_txt = open(SEC12_PATH, "r", encoding="utf-8").read()

# 1. Update SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json to V3.6
json_path = os.path.join(ROOT_EDMON, "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json")
data = json.load(open(json_path, "r", encoding="utf-8"))
data["version"] = "3.6.0-KIMI31-REDTEAM-CANONICAL"
data["last_updated"] = "2026-10-26T16:28:00-03:00"

data["costanera_posadas_morfologia_y_materiales_v36"] = {
    "section": "Sección 12 (V3.6)",
    "source_folder": "Recursos/04_Fotografia_Dron_y_Renders/Costanera_Posadas_Real/",
    "ingested_photos_count": 11,
    "seven_strips_cross_section_south_to_north": [
        {
            "strip_1": "Barranca Natural Vegetada + Vereda Interna Angosta (~1,20 a 1,50 m)",
            "materials": "Talud de tierra colorada y afloramientos de piedra mora/basalto con pasto verde, Lapachos Rosados (Handroanthus impetiginosus) en floración, mural multicolor en el tramo del Anfiteatro, y vereda interna de hormigón con cordón pintado en amarillo vial (#E5B822)."
        },
        {
            "strip_2": "Calzada Sur (Sentido Oeste -> Este hacia el Centro/Parque Paraguayo)",
            "materials": "2 carriles de asfalto gris oscuro (#343A44) con demarcación central blanca discontinua y sendas peatonales 'PARE'."
        },
        {
            "strip_3": "Boulevard Central Parquizado (~2,00 a 3,00 m de ancho)",
            "materials": "Cordón perimetral pintado en amarillo vial (#E5B822), césped verde, hilera axial de Palmeras Pindó (Syagrus romanzoffiana), arbustos ornamentales y columnas metálicas altas (~9-11 m) de doble brazo curvo en 'V'."
        },
        {
            "strip_4": "Calzada Norte (Sentido Este -> Oeste) + Dársenas de Estacionamiento",
            "materials": "2 carriles de circulación asfáltica más franja de estacionamiento de vehículos junto al cordón del paseo costero."
        },
        {
            "strip_5": "Bicisenda Verde + Cazuelas de Arbolado + Mobiliario Urbano",
            "materials": "Senda de bicicletas pintada en verde (#3B6E4C) con línea blanca discontinua; cazuelas cuadradas de césped con árboles aparasolados (Chivatos / Delonix regia y Jacarandás); bancos con listones de madera negra/oscura (#232325) y dos patas cilíndricas blancas (#ECEEEF) mirando al río."
        },
        {
            "strip_6": "Vereda Paseo Costero Amplia (~3,50 a 4,50 m) + Farolas Peatonales + Baranda Costera",
            "materials": "Solado identitario de baldosas calcáreas estriadas antideslizantes en ROJO TERRACOTA (#A8483B) con grandes guardas rectangulares concéntricas en CREMA / BLANCO HUESO (#E2D8C5) y fajas transversales gris oscuro (#4A4E54). Farolas peatonales de columna cilíndrica verde oscuro (#1E4628, h ~3,40 m) y cabezal troncocónico invertido (luz cálida 3000K). Baranda continua (~1,05 m) sobre zócalo de hormigón de ~15-20 cm en dos variantes reales: Tipo A (parantes inclinados + ancho pasamanos plano de madera dura/hormigón + caños intermedios) y Tipo B (parantes de acero gris claro + pasamanos tubular y 3 caños horizontales)."
        },
        {
            "strip_7": "Talud Costero de Defensa (1,50 a 2,50 m de desnivel a ~30°-35°) + Río Paraná",
            "materials": "El paseo costero NUNCA está a ras del agua; desciende entre 1,50 y 2,50 m hasta el pelo de agua mediante dos sistemas reales contiguos: (1) Escollera/enrocado de piedra basáltica negra/mora partida angular (#2C2E33) con vegetación rastrera entre rocas, y (2) Manta continua de bloques articulados de hormigón ocre-tierra (#9E8462) con paños de césped."
        }
    ],
    "key_visual_vistas": {
        "vista_hacia_el_oeste_suroeste": "Curva costera con el Puente Internacional San Roque González de Santa Cruz (silueta blanca atirantada) en el horizonte sobre el Río Paraná.",
        "vista_hacia_el_sur_barranca": "Barranca verde elevada (+13 a +20 m sobre la Costanera) con el Anfiteatro Manuel A. Ramírez al Este y el edificio Torre Edmon (PB doble altura + 13 pisos iguales + Piso 14° Terraza S.U.M./Piscina Infinita/Gym) al Oeste sobre la calle Beato Roque González."
    },
    "technical_plate_08": "08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png"
}

for jp in [json_path, os.path.join(BRAIN_DIR, "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json")]:
    json.dump(data, open(jp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

# 2. Append Section 12 to ESTUDIO_PROFUNDO and MASTER_HANDOVER_LLM
for doc_p in [
    os.path.join(BRAIN_DIR, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"),
    os.path.join(ROOT_EDMON, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
]:
    t = open(doc_p, "r", encoding="utf-8").read()
    t = t.replace("V3.5", "V3.6")
    if "SECCIÓN 12 (V3.6)" not in t:
        t += f"""

---

## SECCIÓN 12 (V3.6): MORFOLOGÍA, MATERIALES, DISEÑO CONSTRUCTIVO Y VISTAS REALES DE LA AV. COSTANERA DE POSADAS

![Lámina 08 (V3.6) — Morfología, Materiales, Diseño y Vistas Reales de la Costanera de Posadas](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png)

{sec12_txt}
"""
    open(doc_p, "w", encoding="utf-8").write(t)

ho_p = os.path.join(ROOT_EDMON, "MASTER_HANDOVER_LLM_TORRE_EDMON.md")
ho_t = open(ho_p, "r", encoding="utf-8").read()
if "MORFOLOGÍA Y MATERIALES EXACTOS DE LA COSTANERA (V3.6)" not in ho_t:
    ho_t += """

---

## 12. MORFOLOGÍA Y MATERIALES EXACTOS DE LA COSTANERA DE POSADAS (V3.6 — 11 FOTOS REALES)
- **Carpeta de Activos Reales en el Proyecto**: `Recursos/04_Fotografia_Dron_y_Renders/Costanera_Posadas_Real/` (11 fotografías reales verificadas).
- **Lámina Técnica 08 (`V3.6`)**: `08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png`.
- **Invariantes Materiales y Constructivas de las 7 Franjas (de Sur/Barranca a Norte/Río)**:
  1. **Barranca Verde + Vereda Interna (`~1,20–1,50 m`)**: Talud natural con pasto, piedra mora, **Lapachos Rosados en floración** (y el mural multicolor misionero en el frente del Anfiteatro), más vereda angosta con cordón amarillo vial (`#E5B822`).
  2. **Calzada Sur (2 carriles)**: Asfalto gris oscuro (`#343A44`) con línea blanca discontinua y sendas peatonales `PARE`.
  3. **Boulevard Central (`~2,0–3,0 m`)**: Cordón amarillo vial (`#E5B822`), césped, **hilera de Palmeras Pindó** y columnas altas de alumbrado con doble brazo curvo en `"V"`.
  4. **Calzada Norte (2 carriles) + Estacionamiento**: Circulación vehicular y dársenas de estacionamiento junto al paseo costero.
  5. **Bicisenda Verde + Cazuelas + Bancos**: Senda de bicicletas verde (`#3B6E4C`), cazuelas cuadradas de césped con **Chivatos aparasolados** y **bancos de listones de madera negra/oscura (`#232325`) con dos patas cilíndricas blancas (`#ECEEEF`)** mirando al río.
  6. **Vereda Paseo Costero (`~3,50–4,50 m`) + Farolas Verdes + Baranda**: Solado en **baldosas calcáreas estriadas ROJO TERRACOTA (`#A8483B`) con grandes guardas rectangulares concéntricas en CREMA (`#E2D8C5`)**; **farolas peatonales de columna cilíndrica verde oscuro (`#1E4628`, `h ~3,40 m`)** y cabezal troncocónico invertido (luz `3000K`); y **baranda continua (`~1,05 m`) sobre cordón de hormigón** (Tipo A con parantes inclinados y pasamanos plano de madera/hormigón, y Tipo B metálica gris claro con 3 caños horizontales).
  7. **Talud Costero (`1,50 a 2,50 m` de desnivel a `~30°–35°`) + Río Paraná**: Revestido en **manta de bloques articulados de hormigón ocre (`#9E8462`)** y **escollera de piedra basáltica negra partida (`#2C2E33`)** hasta el agua.
"""
    open(ho_p, "w", encoding="utf-8").write(ho_t)

# 3. Copy all V3.6 files, Lamina 08, and Costanera_Posadas_Real photos into Obsidian Vault
obs_cost_dir = os.path.join(OBS_V34, "costanera_posadas_real")
os.makedirs(obs_cost_dir, exist_ok=True)
src_cost_dir = os.path.join(ROOT_EDMON, "Recursos", "04_Fotografia_Dron_y_Renders", "Costanera_Posadas_Real")
for fn in os.listdir(src_cost_dir):
    fp = os.path.join(src_cost_dir, fn)
    if os.path.isfile(fp):
        shutil.copy2(fp, os.path.join(obs_cost_dir, fn))

shutil.copy2(os.path.join(ROOT_EDMON, "08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png"), os.path.join(OBS_V34, "laminas_tecnicas", "08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png"))
shutil.copy2(SEC12_PATH, os.path.join(OBS_V34, "auditoria_kimi31", "kimi31_seccion12_morfologia_materiales_costanera_posadas.md"))

for mf in ["SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json", "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md", "MASTER_HANDOVER_LLM_TORRE_EDMON.md"]:
    shutil.copy2(os.path.join(ROOT_EDMON, mf), os.path.join(OBS_EDMON, mf))
    shutil.copy2(os.path.join(ROOT_EDMON, mf), os.path.join(OBS_V34, mf))

obs_est = os.path.join(OBS_EDMON, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
txt_o = open(obs_est, "r", encoding="utf-8").read().replace("C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/", "Sistema_Conocimiento_V34/laminas_tecnicas/")
open(obs_est, "w", encoding="utf-8").write(txt_o)

dos_p = os.path.join(OBS_EDMON, "00_DOSSIER.md")
dos_t = open(dos_p, "r", encoding="utf-8").read().replace("V3.5", "V3.6").replace("3.5.0-KIMI31-REDTEAM-CANONICAL", "3.6.0-KIMI31-REDTEAM-CANONICAL").replace("Secciones 1 a 11", "Secciones 1 a 12")
if "08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png" not in dos_t:
    dos_t += "  - `08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png` (`V3.6` con relevamiento de las 11 fotos reales de la Costanera: baldosas terracota/crema, bicisenda verde, bancos, farolas verdes, barandas, talud basáltico/hormigón de 1,5–2,5 m y corte de 7 franjas)\n"
open(dos_p, "w", encoding="utf-8").write(dos_t)

print("Synced V3.6 to Obsidian. Running Git commits & pushes...")
for repo_name, repo_dir in [("Obsidian Vault", OBS_VAULT), ("Torre Edmon Repo", ROOT_EDMON)]:
    subprocess.run(["git", "add", "." if repo_dir == ROOT_EDMON else "01 - Proyectos/Torre Edmon Posadas"], cwd=repo_dir, check=True)
    rc = subprocess.run(["git", "commit", "-m", "feat(v3.6): add Kimi 3.1 Section 12 Costanera Morphology, Materials & Design, Plate 08 & 11 real photos"], cwd=repo_dir, capture_output=True, text=True)
    rp = subprocess.run(["git", "push", "origin", "HEAD"], cwd=repo_dir, capture_output=True, text=True)
    print(repo_name, "COMMIT:", rc.stdout.strip(), "| PUSH:", rp.stdout.strip(), rp.stderr.strip())
