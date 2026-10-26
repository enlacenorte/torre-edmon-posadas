# Dossier y Guía de Migración Integral: Proyecto Torre Edmon (Torre Edmond)

Este paquete consolidado reúne el 100% de los activos, modelos 3D, código fuente, relevamiento arquitectónico, planos ejecutivos de plantas y fundaciones, scripts de automatización de renders, sitio web, runtime de DeepSeek y toda la base de conocimiento de la Bóveda de Obsidian sobre el proyecto **Torre Edmon / Edmond** (Fideicomiso Costa Posadas), preparado para ser transferido vía pendrive a una estación de trabajo de mayor potencia para su procesamiento con **Google Antigravity**, **Blender 4.x**, y pipelines de IA generativa (ControlNet / ComfyUI / RunPod / Fal.ai).

---

## 📊 Resumen Ejecutivo del Paquete Migrado

* **Ubicación local:** `D:\migracion edmon\`
* **Cantidad total de archivos:** 8.700 archivos
* **Peso total consolidado:** **4.02 GB** (apto para pendrives de 8 GB o superior)
* **Fecha de consolidación:** 22 de octubre de 2026

---

## 📂 Carpetas Incluidas y su Contenido

### 1. `animacion edificio\` (2.22 GB, 98 archivos) - *Origen: Escritorio*
* `Antigravity\costa_posadas_base.blend` (2.07 GB): Modelo 3D maestro en Blender con volumetría general.
* `Antigravity\Costa Posadas-Modelo 3D.skp` (66 MB): Modelo 3D original en SketchUp.
* `Antigravity\kury_clean.dxf`, `kury_input.dwg`, `PLANTA TIPO KURY.dwg`: Planos CAD vectoriales oficiales.
* `Antigravity\sketchup_importer\`: Addon / librería CPython para importar modelos `.skp` a Blender.
* `Imagenes\` y `Imagenes\VARIOS\`: Renders fotorrealistas, tomas de referencia, vistas satelitales sobre barranca.
* `Logos\`: Identidad visual de Inmobiliaria Río Paraná y Torre Edmon (con transparencias y videos animados).
* `Videos\`: Clips de video de dron (Costanera y Anfiteatro Manuel Antonio Ramírez), tomas animadas y tests preliminares.
* `PLANTA TIPO.pdf`: Plano ejecutivo en PDF.
* `Prompt explicacion del proyecto y modelado.txt`: Master prompt con ficha técnica, coordenadas (`27°21'12.90"S, 55°53'38.39"O`), distribución y asoleamiento.

---

### 2. `Deepseek\` (1.02 GB, 7.814 archivos) - *Origen: Disco D:*
* Entorno de ejecución completo y aplicación `DeepSeek Harness.exe`.
* Runtime de Python embebido con todas las dependencias instaladas (pandas, librerías científicas, etc.).

---

### 3. `Proyecto Deepseek Torre Edmon\` (64.77 MB, 149 archivos) - *Origen: Disco D:*
* `herramientas\`:
  - `bl_balcon_v3.py`, `bl_parrilla_modelo.py`, `bl_render_parrilla.py`: Scripts bpy de Blender para modelado paramétrico del balcón aterrazado con parrilla.
  - `bl_depth_vistas.py`, `bl_tresvistas.py`, `bl_inspect.py`: Extracción automatizada de pases Z-Depth y vistas ortogonales para ControlNet.
  - `dxf_a_interior.py`, `dxf_measure.py`, `dxf_rooms.py`: Parser paramétrico de DXF para aislar recintos de la Unidad A (piso 10).
  - `fal_still.py`, `fal_inpaint.py`, `still_living.py`: Scripts de invocación a API de generación de imágenes fijas con control estructural.
  - `osm_a_barrio.py`, `osm_fetch.py`, `osm_enc_a_skyline.py`: Extracción geoespacial de OpenStreetMap para reconstruir el entorno de Posadas y el skyline de Encarnación.
* `web\`:
  - Visor 3D interactivo en Three.js (`index.html`, `escena.js`, `constructores.js`) para previsualizar la unidad y el entorno en el navegador.
  - `web\stills\`: Pases de profundidad (`still4_depth.png`, `balcon_parrilla_depth.png`), geometrías y renders preliminares generados.
* `relevamiento\`: Croquis anotados, recortes de alta resolución y archivo `RELEVAMIENTO.md`.
* `DOSSIER_TORRE_EDMOND.md`, `README.md`, `AGENTS.md`.

---

### 4. `Proyecto sitio web edificio\` (251.16 MB, 369 archivos) - *Origen: Disco D:*
* Código fuente completo del portal web comercial de Torre Edmon.
* `assets\curated\`: Catálogo curado de imágenes y renders optimizados en WebP para exterior, interior y amenities.
* `scripts\`: Automatizaciones de procesamiento de imágenes, inyección SEO, generación de catálogo y armado del sitio.
* `index.html`, `catalogo_assets.html`, estilos y animaciones interactivas.

---

### 5. `Proyecto viseo torre edmon\` (0.77 MB, 21 archivos) - *Origen: Disco D:*
* `pipeline_walkthrough_compilado.json`: Estructura JSON completa de secuencias de video, tiros de cámara y transiciones.
* `massing_blender.py`: Script para generar el volumen base de masa arquitectónica en Blender.
* `generar_google_flow.py` y `google_flow_torre_edmon.json`: Configuración de flujo de trabajo para IA generativa.
* `guia_google_flow.md` y `guion_y_prompts_ejecucion.md`: Guiones cinematográficos y prompts sincronizados.
* `json descriptivos de una unidad\`: 9 archivos JSON estructurados con especificaciones de la Unidad A, estilo arquitectónico y secuencias.

---

### 6. `06 - Notas y Dossiers Obsidian\` (224.29 MB, 148 archivos) - *Origen: Bóveda Obsidian*
* **Planos Ejecutivos Completos del Estudio Kuri (`Fideicomiso Kuri (Planos y Fundaciones)`):**
  - `KURI_180220-p SUB.pdf`: Subsuelo principal.
  - `KURI_180220-p ENTREPISO.pdf`: Entrepiso de cocheras.
  - `KURI_180220-p BAJA.pdf`: Acceso y cocheras en Planta Baja.
  - `KURI_180220-p TIPO 1 10.pdf`: Plantas tipo pisos 1 a 10.
  - `KURI_180220-p TIPO 11 13.pdf`: Plantas tipo pisos 11 a 13.
  - `KURI_180220-Superficies.pdf` y `KURI_180221-Planta Tipo_1 10 y 11 13 cotas.pdf`: Planilla oficial de áreas y cotas constructivas.
  - `Estudio de suelo e informes`: Informes técnicos de excavación, submuración y fundaciones sobre calle Beato Roque González.
  - `brouchure edificio costa posadas.pdf`: Brochure de arquitectura.
* **Documentos Legales y Fiduciarios:**
  - `contrato fideicomiso costa Posadas.pdf` (11.2 MB): Contrato fiduciario oficial.
  - `Fideicomiso Costa Posadas 14-10-19.docx` y versión duplicada.
  - `FIDEICOMISO COSTA POSADAS 01.zip` (30 MB) y `02.zip` (20.7 MB): Archivos históricos comprimidos.
  - `Dossier Completo - Fideicomiso Costa Posadas.md`, `Dossier Completo - Torre Edmond.md`, `Edificio Edmond.md`.
* **Cerebro Semántico y Renders Paramétricos (`Edificio Edmond\`):**
  - Dossier Maestro, Estilo Canónico, Grounding RAG.
  - Modelos `.blend` complementarios: `edificio_edmond_cad_exacto.blend` y `massing_edificio_edmond.blend`.
* **Estrategia Comercial (`Proyecto Web - Torre Edmond\`):**
  - Catálogo de activos, manual de tecnologías web y estrategia de marketing.

---

### 7. Carpetas Complementarias Adicionales
* **`04 - Scratch Antigravity y Renders\`** (85.78 MB, 69 archivos): Pases de profundidad y líneas listos para ControlNet (`edmond_passes`, `project_piso10`, renders HD).
* **`05 - Documentacion y Folletos Fideicomiso\`** (170.84 MB, 31 archivos): Folletos comerciales oficiales en PDF, planos ejecutivos de fundaciones/cocheras y renders de estudio Kuri en ultra alta resolución (20-25 MB c/u).

---

## 🚀 Instrucciones para la Nueva PC con Antigravity

1. **Copiar la carpeta:** Conectar el pendrive y copiar toda la carpeta `migracion edmon` al disco SSD/NVMe de la nueva PC (ej: `D:\migracion edmon` o `C:\migracion edmon`).
2. **Abrir en Antigravity:** En la nueva máquina, seleccionar la carpeta como Workspace activo.
3. **Renderizado en Blender:**
   - La nueva máquina con GPU potente podrá abrir fluidamente `animacion edificio\Antigravity\costa_posadas_base.blend` (2.07 GB).
   - Para ejecutar scripts de generación con Blender en background:
     ```powershell
     blender "animacion edificio\Antigravity\costa_posadas_base.blend" --python "Proyecto Deepseek Torre Edmon\herramientas\bl_balcon_v3.py"
     ```
4. **Visor Web Three.js:**
   - Para previsualizar el modelo 3D web de la unidad:
     ```powershell
     cd "Proyecto Deepseek Torre Edmon\web"
     python -m http.server 8080
     ```
5. **Sitio Web Comercial:**
   - En `Proyecto sitio web edificio`, abrir `index.html` o ejecutar un servidor local para inspeccionar la landing page y el catálogo de renders.
