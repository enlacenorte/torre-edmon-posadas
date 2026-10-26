import os
import shutil
import subprocess

ROOT_EDMON = r"c:\Proyecto Antigravity Edmon"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
OBS_VAULT = r"C:\Boveda Obsidian\Boveda Obsidian"
OBS_EDMON = os.path.join(OBS_VAULT, "01 - Proyectos", "Torre Edmon Posadas")
OBS_V34 = os.path.join(OBS_EDMON, "Sistema_Conocimiento_V34")

SEC11_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\kimi31_seccion11_relevamiento_drone_anfiteatro_costanera.md"
BRAIN_SEC11 = os.path.join(BRAIN_DIR, "kimi31_seccion11_relevamiento_drone_anfiteatro_costanera.md")

sec11_txt = open(SEC11_PATH, "r", encoding="utf-8").read()
if sec11_txt.endswith("sombras, reflejos,"):
    sec11_txt += """ alpha, profundidad (Z-Depth) y máscaras de oclusión (Holdout) para las copas de árboles del borde Oeste de la barranca.
7. **Compositing e Inpainting Controlado:** integrar el pase 3D de Torre Edmon sobre el fotograma limpio, preservando el 100% de los píxeles reales del Anfiteatro Manuel Antonio Ramírez, su mural multicolor basal, la Costanera y el Río Paraná.
8. **Animación de Video Aéreo (13–15 s):** utilizar la trayectoria de cámara 3D resuelta (*3D Camera Match*) sobre `watermarked_preview.mp4` o `stock-footage...webm`, o animar el fotograma maestro ya compuesto mediante *Image-to-Video* con movimiento orbital suave controlado.

### 11.4.2 Checklist Red-Team de Validación para Vistas Aéreas de Dron (`8 Gates`)

| # | Gate / Invariante | Criterio de Aceptación Estricto | Estado en Sistema V3.5 |
|---|---|---|---|
| **G1** | **Posición Relativa Vista desde el Río (`Izq.=Este / Der.=Oeste`)** | Mirando desde el Río Paraná hacia la costa Sur, el **Anfiteatro queda a la IZQUIERDA (Este)** y **Torre Edmon se alza a la DERECHA (Oeste)**, separados por la arboleda lateral y la calle Beato Roque González. | **ADQUIRIDO** |
| **G2** | **Mural Basal Multicolor Misionero sobre Costanera** | El muro de contención inferior sobre la vereda interna de la Costanera exhibe su mural artístico multicolor continuo (turquesa, verde, guitarra criolla roja a la izquierda, mate y selva). | **ADQUIRIDO** |
| **G3** | **Torre de Ascensor Panorámico y Trasera del Escenario** | A la izquierda (Este) del escenario se alza la torre vertical negra con franja blanca del ascensor panorámico; detrás del escenario se ve el volumen curvo gris pizarra de 2 niveles con su segundo mural ocre-terracota debajo. | **ADQUIRIDO** |
| **G4** | **Cubierta Trapezoidal y 5 Sectores Radiales de Gradas** | El escenario "Alcibíades Alarcón" muestra su techo trapezoidal de borde curvo y detrás se abren los 5 sectores radiales de gradas de hormigón gris claro con pasillos turquesa/celeste y el cartel `"ANFITEATRO"` arriba. | **ADQUIRIDO** |
| **G5** | **Conexión con la Explanada Superior y Portón Oeste** | En el sector superior-derecho de las gradas se ubica la explanada de tierra/grava marrón (punto de cámara de la Lámina 06) con su muro de piedra mora al Sur y su portón de salida a Beato Roque González. | **ADQUIRIDO** |
| **G6** | **Implantación Exacta de Torre Edmon (`X: 0.60..0.75, Y: 0.10..0.33`)** | Cruzando Beato Roque González hacia la derecha (Oeste), entre el edificio de 3 plantas arriba (Sur, con el árbol junto a la medianera) y la vivienda baja al Norte (abajo, antes del Pasaje Rocha y la escalera zig-zag), se erige Torre Edmon (`21,00 m` de frente). | **ADQUIRIDO** |
| **G7** | **Orientación de Balcones y Terraza S.U.M. hacia el Río** | Desde el dron sobre el río, Torre Edmon muestra de frente su fachada Norte (13 pisos de balcones corridos de `12,24 × 2,78 m` + Piso 14° con S.U.M., Piscina Infinita y Gym en el tope superior) y en escorzo izquierdo su fachada Este hacia el Anfiteatro. | **ADQUIRIDO** |
| **G8** | **Prohibición de Regenerar el Anfiteatro con Texto Libre** | En toda imagen o video desde el río/Costanera, el Anfiteatro y la Costanera provienen del plato fotográfico/video real o de un match 3D fiel, prohibiendo invenciones genéricas de IA. | **ADQUIRIDO** |
"""
    open(SEC11_PATH, "w", encoding="utf-8").write(sec11_txt)
    open(BRAIN_SEC11, "w", encoding="utf-8").write(sec11_txt)

# Append Section 11 to ESTUDIO_PROFUNDO (Brain + Root) and MASTER_HANDOVER_LLM
for doc_p in [
    os.path.join(BRAIN_DIR, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"),
    os.path.join(ROOT_EDMON, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
]:
    t = open(doc_p, "r", encoding="utf-8").read()
    t = t.replace("V3.4", "V3.5")
    if "SECCIÓN 11 (V3.5)" not in t:
        t += f"""

---

## SECCIÓN 11 (V3.5): INTERPRETACIÓN Y RELEVAMIENTO DE DRON DESDE EL RÍO PARANÁ HACIA LA COSTANERA Y EL ANFITEATRO (`CAM_DRONE_01` Y `CAM_DRONE_02`)

![Lámina 07 (V3.5) — Relevamiento y Adquisición de Dron: Anfiteatro, Costanera y Solar de Torre Edmon](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png)

{sec11_txt}
"""
    open(doc_p, "w", encoding="utf-8").write(t)

ho_p = os.path.join(ROOT_EDMON, "MASTER_HANDOVER_LLM_TORRE_EDMON.md")
ho_t = open(ho_p, "r", encoding="utf-8").read()
if "CAM_DRONE_01_OBLICUA_BAJA_FRENTE_ANFITEATRO" not in ho_t:
    ho_t += """

---

## 11. CÁMARAS AÉREAS DE DRON DESDE EL RÍO PARANÁ (`CAM_DRONE_01` Y `CAM_DRONE_02` — V3.5)
- **Carpeta de Activos Reales en el Proyecto**: `Recursos/04_Fotografia_Dron_y_Renders/Drone_Anfiteatro_Costanera/` (`videoframe_10875.png`, `videoframe_314.png`, `watermarked_preview.mp4`, `stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage.webm`, `images.jpg`, `images (1).jpg`).
- **Lámina Técnica 07 (`V3.5`)**: `07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png`.
- **Ley Espacial Inquebrantable vista desde el Río Paraná mirando al Sur**:
  - **Izquierda (`Este`)**: Parque Paraguayo + **Anfiteatro Manuel Antonio Ramírez** (muro basal con mural multicolor misionero y guitarra roja sobre la Costanera, torre negra/blanca de ascensor panorámico en el flanco izquierdo del escenario, volumen curvo gris pizarra de 2 niveles detrás del escenario con 2° mural ocre-terracota, techo trapezoidal del escenario, 5 sectores radiales de gradas gris claro con pasillos turquesa y cartel `"ANFITEATRO"` arriba).
  - **Centro-Derecha**: Explanada Superior de tierra/grava marrón, portón de salida Oeste y **calle Beato Roque González** descendiendo de Sur (arriba) a Norte (abajo) hacia la barranca.
  - **Derecha (`Oeste` — Coordenadas `X: 0.60..0.75, Y: 0.10..0.33` en `videoframe_10875.png`)**: Cruzando Beato Roque González, entre el edificio de 3 plantas arriba (Sur, con el árbol junto a esa medianera izquierda frente a la rampa) y la vivienda baja al Norte (abajo, antes del Pasaje Rocha y la escalera zig-zag), se erige **Torre Edmon (`PB + 13 pisos iguales + Piso 14° Terraza S.U.M. / Piscina Infinita / Gym`)**, mostrando sus **13 balcones terraza de `12,24 × 2,78 m` y la Piscina Infinita de frente al Río Paraná** y su fachada lateral Este hacia el Anfiteatro.
"""
    open(ho_p, "w", encoding="utf-8").write(ho_t)

# Copy all updated V3.5 files, Lamina 07, and Drone folder into Obsidian Vault
obs_drone_dir = os.path.join(OBS_V34, "drone_anfiteatro_costanera")
os.makedirs(obs_drone_dir, exist_ok=True)
src_drone_dir = os.path.join(ROOT_EDMON, "Recursos", "04_Fotografia_Dron_y_Renders", "Drone_Anfiteatro_Costanera")
for fn in ["catalogo_drone_anfiteatro.json", "videoframe_10875.png", "videoframe_314.png", "images.jpg", "images (1).jpg", "stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage.webm", "watermarked_preview.mp4"]:
    s = os.path.join(src_drone_dir, fn)
    if os.path.exists(s):
        shutil.copy2(s, os.path.join(obs_drone_dir, fn))

shutil.copy2(os.path.join(ROOT_EDMON, "07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png"), os.path.join(OBS_V34, "laminas_tecnicas", "07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png"))
shutil.copy2(SEC11_PATH, os.path.join(OBS_V34, "auditoria_kimi31", "kimi31_seccion11_relevamiento_drone_anfiteatro_costanera.md"))

for mf in ["SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json", "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md", "MASTER_HANDOVER_LLM_TORRE_EDMON.md"]:
    shutil.copy2(os.path.join(ROOT_EDMON, mf), os.path.join(OBS_EDMON, mf))
    shutil.copy2(os.path.join(ROOT_EDMON, mf), os.path.join(OBS_V34, mf))

obs_est = os.path.join(OBS_EDMON, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
txt_o = open(obs_est, "r", encoding="utf-8").read().replace("C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/", "Sistema_Conocimiento_V34/laminas_tecnicas/")
open(obs_est, "w", encoding="utf-8").write(txt_o)

# Update 00_DOSSIER.md in Obsidian to V3.5 and include Lamina 07
dos_p = os.path.join(OBS_EDMON, "00_DOSSIER.md")
dos_t = open(dos_p, "r", encoding="utf-8").read().replace("V3.4", "V3.5").replace("3.4.0-KIMI31-REDTEAM-CANONICAL", "3.5.0-KIMI31-REDTEAM-CANONICAL").replace("Secciones 1 a 10", "Secciones 1 a 11")
if "07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png" not in dos_t:
    dos_t += "  - `07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png` (`V3.5` con relevamiento de 4 fotos y 2 videos de dron desde el Río Paraná, mural multicolor basal, escenario, olla de 5 sectores y solar exacto de Torre Edmon al Oeste)\n"
open(dos_p, "w", encoding="utf-8").write(dos_t)

print("Synced V3.5 to Obsidian. Running Git commits & pushes...")
for repo_name, repo_dir in [("Obsidian Vault", OBS_VAULT), ("Torre Edmon Repo", ROOT_EDMON)]:
    subprocess.run(["git", "add", "." if repo_dir == ROOT_EDMON else "01 - Proyectos/Torre Edmon Posadas"], cwd=repo_dir, check=True)
    rc = subprocess.run(["git", "commit", "-m", "feat(v3.5): add Kimi 3.1 Section 11 Drone Survey of Amphitheater & Costanera, Plate 07 & drone assets"], cwd=repo_dir, capture_output=True, text=True)
    rp = subprocess.run(["git", "push", "origin", "HEAD"], cwd=repo_dir, capture_output=True, text=True)
    print(repo_name, "COMMIT:", rc.stdout.strip(), "| PUSH:", rp.stdout.strip(), rp.stderr.strip())
