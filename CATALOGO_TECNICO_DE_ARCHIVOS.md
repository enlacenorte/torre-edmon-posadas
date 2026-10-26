# 📋 Catálogo Técnico de Archivos y Herramientas — Torre Edmon

> **Fecha de Consolidación:** 24 de Octubre de 2026  
> **Estado de Integridad:** 100% de los archivos verificados, curados y saludables.  
> **Total de Archivos en Recursos:** ~550 activos clasificados (libres de zips, duplicados y bloat).

---

## 🛠️ Matriz de Herramientas Recomendadas

| Extensión / Formato | Tipo de Contenido | Herramienta de Manipulación / Edición | Herramienta de Visualización Rápida |
|---|---|---|---|
| `.blend`, `.blend1` | Modelos 3D, iluminación, cámaras, shaders | **Blender 4.x / 3.6 LTS** | Blender / Blender Background CLI |
| `.skp` | Modelo 3D volumétrico original | **Trimble SketchUp Pro** | SketchUp Viewer / Addon Blender `sketchup_importer` |
| `.dwg`, `.dxf` | Planos CAD vectoriales ejecutivos | **AutoCAD / LibreCAD / QCAD** | Autodesk DWG TrueView / Visor Web CAD |
| `.pdf` | Folletos, planos ejecutivos, actas legales | **Adobe Acrobat Pro / Illustrator / Inkscape** | Chrome, Edge, SumatraPDF, PyMuPDF |
| `.png`, `.jpg`, `.jpeg`, `.webp`, `.jfif` | Renders HD, texturas, fotos de dron, pases ControlNet | **Photoshop / GIMP / Lightroom / Krita** | Visor de Fotos de Windows / Navegador Web |
| `.mp4` | Videos de dron, reels, animaciones de logo | **DaVinci Resolve / Premiere Pro / FFmpeg** | VLC Media Player / MPC-HC / Navegador Web |
| `.json` | Walkthroughs, cotas espaciales, datos de unidades | **VS Code / Cursor / Notepad++** | VS Code / Navegador Web |
| `.py`, `.cmd` | Scripts bpy, compiladores de pipeline, utilidades | **Python 3.10–3.14 / VS Code** | VS Code / PowerShell |
| `.html`, `.js`, `.css` | Sitio web comercial SPA y visor Three.js | **VS Code / Node.js / Vite / Vercel CLI** | Google Chrome / Microsoft Edge / Vercel Live |
| `.md`, `.txt` | Dossiers, grounding, guiones, prompts | **Obsidian / VS Code / Typora** | Obsidian / Visores Markdown |
| `.doc`, `.docx` | Contratos legales, actas, informes geotécnicos | **Microsoft Word / LibreOffice Writer** | Word Viewer / LibreOffice |

---

## 🗂️ Inventario Detallado por Dominio

### 1. `01_Identidad_y_Branding`
* **De qué se trata:** Banco oficial de logotipos, marcas gráficas y animaciones de Torre Edmon, Inmobiliaria Río Paraná y el Fideicomiso Costa Posadas.
* **Archivos clave:**
  - `Logos_Torre_Edmon/Torre Edmon sin fondo.png` (Isologotipo limpio con fondo transparente).
  - `Logos_Torre_Edmon/Torre Edmon 1.jfif` (Isologotipo versión textura y marco).
  - `Logos_Inmobiliaria_Rio_Parana/Inmobiliaria_Rio_Parana_dorado_sin_fondo-removebg-preview.png` (Versión dorada corporativa sin fondo).
  - `Logos_Inmobiliaria_Rio_Parana/Logo inmobiliaria Rio Parana.png` (Versión institucional).
  - `Logos_Fideicomiso_Costa_Posadas/Logo costa posadas.png` (Emblema fiduciario).
  - `Animaciones_y_Videos_Logo/Costa Posadas animado.mp4` y `Logo Inmobiliaria animado.mp4` (Clips animados de 5 a 10s para intros de reels y videos).
* **Herramientas:** Photoshop, Illustrator, After Effects, DaVinci Resolve.
* **Estado:** Saludable (0 duplicados, nombres normalizados).

---

### 2. `02_Planos_y_Relevamiento_CAD`
* **De qué se trata:** Relevamiento técnico exhaustivo, cotas, superficies oficiales y planos ejecutivos firmados por el Estudio Guillermo Kuri y Steyer.
* **Archivos clave:**
  - `Planos_Kuri_Oficiales_PDF/PLANTA_TIPO_OFICIAL_A05.pdf`: Plano ejecutivo A-05 oficial de plantas tipo pisos 1 a 10 y 11 a 13.
  - `Planos_Kuri_Oficiales_PDF/KURI_180220-Superficies.pdf`: Planilla oficial de cálculo de superficies cubiertas, semicubiertas y comunes.
  - `Planos_Kuri_Oficiales_PDF/KURI_180220-p BAJA.pdf`, `p SUB.pdf`, `p ENTREPISO.pdf`, `Planta SUM.pdf`: Plantas de accesos, subsuelo y terraza.
  - `Archivos_CAD_DWG_DXF/kury_clean.dxf` (19.5 MB) y `kury_input.dwg` (4.2 MB): Vectores CAD nativos sin polilíneas corruptas para extrusión 3D.
  - `Cocheras_Subsuelo_y_Fundaciones/`: 8 planos PDF con distribución vehicular detallada (subsuelo, PB, entrepiso con y sin coches).
  - `Relevamiento_y_Cotas_Unidades/`: `plano_A.png`, `planta_tecnica_ejecutiva_A-05_steyer.png`, `geometria_cad_unidad_a.json`, `planta_tipo_grounding.json` (desglose métrico de living, cocina, suite y balcón).
* **Herramientas:** AutoCAD, Autodesk DWG TrueView, Acrobat Reader, LibreCAD.
* **Estado:** Curado (se subsanó el archivo `ejecutivo_a05_kuri.dwg` que estaba erróneamente rotulado como PDF, eliminadas copias duplicadas).

---

### 3. `03_Modelos_3D_y_Blender`
* **De qué se trata:** Geometría espacial, volumetría de masa, modelos de precisión paramétrica y motor WebGL interactivo.
* **Archivos clave:**
  - `Modelo_Maestro_Blender/costa_posadas_base.blend` (2.07 GB): Escena principal con volumetría general de la torre, terreno en barranca y entorno.
  - `Modelo_Maestro_Blender/Costa Posadas-Modelo 3D.skp` (66 MB): Modelo original de arquitectura en SketchUp.
  - `Modelos_Complementarios/`: `edificio_edmond_cad_exacto.blend`, `massing_edificio_edmond.blend`, `edificio_edmond_planta_tipo.blend` y librería `sketchup_importer` (CPython 3.10-3.14).
  - `Scripts_Parametricos_Blender/`: Scripts Python bpy para automatizar extrusión de balcones con asador (`bl_balcon_v3.py`), parrilla (`bl_parrilla_modelo.py`), pases de profundidad para ControlNet (`bl_depth_vistas.py`) y extracción geoespacial OpenStreetMap (`osm_a_barrio.py`).
  - `Visor_3D_Web_ThreeJS/`: Aplicación WebGL completa en Three.js con visualización interactiva de la Unidad A (`index.html`, `escena.js`, `constructores.js`, recintos y datos OSM).
* **Herramientas:** Blender 4.x, SketchUp Pro, Visual Studio Code (Python), Navegadores Chrome/Edge con WebGL habilitado.
* **Estado:** Saludable (eliminados bytecode `.pyc` residuales y zips innecesarios).

---

### 4. `04_Fotografia_Dron_y_Renders`
* **De qué se trata:** Banco fotográfico y de renders de ultra alta resolución, tomas aéreas de dron y pases estructurales de ControlNet.
* **Archivos clave:**
  - `Renders_Oficiales_Kuri_UltraHD/`: Renders maestros originales de 20 a 27 MB c/u (`EXT-OP02- A.jpg`, `D.jpg`, `F.jpg`, `H.jpg`, `J.jpg`, `INT- C.jpg`, `INT- E.jpg`) y subcarpeta de previsualizaciones livianas `previews_min/`.
  - `Tomas_Dron_y_Entorno_Posadas/`: Tomas de dron sobre la Costanera, barranca natural y Anfiteatro Manuel Antonio Ramírez (`dron_Costanera_de_Posadas_Anfiteatro_Manuel_Antonio_Ramirez.mp4`, `Torre_Edmon_Anime_Render_Hero.mp4`).
  - `Renders_Interiores_Unidad_A/`: Renders fotorrealistas de living, balcón aterrazado con asador y cocina bajo iluminación Golden Hour (`render_fotorrealista_definitivo_unidad_a.jpg`, `render_cad_exacto_unidad_a_social.jpg`).
  - `Pases_ControlNet_y_ZDepth/`: Mapas Z-Depth y LineArt en 1080p listos para acondicionamiento neuronal en ControlNet/ComfyUI/Fal.ai.
* **Herramientas:** Photoshop, Lightroom, DaVinci Resolve, ComfyUI, ControlNet, VLC.
* **Estado:** Curado (eliminadas 15 imágenes repetidas idénticas, nombres de archivos normalizados sin caracteres rotos).

---

### 5. `05_Documentacion_Legal_y_Folletos`
* **De qué se trata:** Base jurídica, contractual, estudios de suelo y folletos comerciales de venta.
* **Archivos clave:**
  - `Folleto_Oficial_Torre_Edmon_33pag.pdf` (13.5 MB): Folleto de comercialización oficial de 33 páginas de alta definición con tipologías, amenities y memoria descriptiva.
  - `Brochure_Arquitectura_Costa_Posadas.pdf` (15.4 MB): Brochure institucional de arquitectura.
  - `Contrato_Fideicomiso_y_Adhesiones/`: `contrato fideicomiso costa Posadas.pdf` (11.2 MB), contratos de adhesión, minutas y declaraciones juradas (DDJJ F5096-2).
  - `Estudios_de_Suelo_e_Informes_Geotecnicos/`: Informes técnicos de fundaciones en roca basáltica, ensayos geotécnicos sobre Beato Roque González e inspección de submuración (`355 Estudio para Fundaciones...`, `INGEO-i2608.48`).
  - `Actas_Ordenanzas_y_Tramites/`: Ordenanza Municipal 492, actas de vecinos por altura máxima, poderes notariales y designaciones.
* **Herramientas:** Adobe Acrobat Reader, LibreOffice Writer, Microsoft Word.
* **Estado:** Saludable (eliminados sufijos `(1)`, `(2)`, BOMs corregidos, unificados duplicados).

---

### 6. `06_Dossiers_y_Base_de_Conocimiento`
* **De qué se trata:** Cerebro semántico del proyecto, especificaciones técnicas, directivas de arte canónicas y auditorías arquitectónicas.
* **Archivos clave:**
  - `DOSSIER MAESTRO - Torre Edmond.md`: Síntesis integral de superficies, distribución, tipologías y valor comercial.
  - `ESTILO CANONICO - Direccion de Arte Torre Edmond.md`: Dirección de arte obligatoria, valores HEX de paleta, física de iluminación y reglas de renderizado.
  - `Grounding_RAG_Arquitectonico_Edificio_Edmond.md`: Fuente de verdad inquebrantable de recintos, orientaciones y cotas.
  - `Doble_Auditoria_Arquitectonica_y_Pipeline_Blender.md` y `RELEVAMIENTO 2026-10-20 - Estado del Material del Proyecto.md`.
  - `Docs_Estrategia_Web_y_Marketing/`: Estrategia comercial, manual de tecnologías frontend y catálogo de activos.
* **Herramientas:** Obsidian, VS Code, Typora.
* **Estado:** Saludable y conectado como Grounding para modelos de IA.

---

### 7. `07_Guiones_y_Estrategia_Audiovisual`
* **De qué se trata:** Guiones cinematográficos, tiros de cámara, prompts sincronizados y especificaciones JSON para animación y generación de video.
* **Archivos clave:**
  - `Walkthrough_y_Secuencias_JSON/pipeline_walkthrough_compilado.json`: Estructura JSON de secuencias, tiros de cámara y transiciones cinematográficas.
  - `json_descriptivos_unidad_a/`: 9 archivos JSON estructurados con el desglose espacial de la Unidad A (`unidad_A_v0.2.json`, `fachada_v0.1.json`, etc.).
  - `Guiones_Cinematograficos_y_Prompts/`: `guion_y_prompts_ejecucion.md`, `guia_google_flow.md` y prompts de clips de 6 segundos.
  - `Pipelines_Google_Flow/`: Scripts y configuraciones para Google GenAI / Veo / ComfyUI (`generar_google_flow.py`, `google_flow_torre_edmon.json`).
  - `Reels_Precedentes/Edmon reel video instagram.mp4`: Reel de referencia preexistente para Instagram.
* **Herramientas:** VS Code, OpenMontage, DaVinci Resolve, ComfyUI, Runway / Luma / Fal.ai.
* **Estado:** Curado (corregidas extensiones dobles `.json.json`).

---

### 8. `08_Sitio_Web_Oficial`
* **De qué se trata:** Código fuente íntegro de la landing page interactiva comercial desplegada en producción en [https://edmonposadas.vercel.app/](https://edmonposadas.vercel.app/).
* **Archivos clave:**
  - `index.html`: SPA con Three.js, partículas doradas, selector de plantas interactivo y síntesis de audio Web Audio API.
  - `catalogo_assets.html`: Visor comercial de activos digitales en WebP.
  - `assets/`: Banco de imágenes WebP curadas (exteriores, interiores, amenities, masterplan).
  - `styles/main.css`: Sistema de diseño boutique, tokens de color, Glassmorphism y temas Dark/Light.
  - `js/`: `app.js` (lógica de estado), `three-scene.js` (motor 3D WebGL) y `audio.js` (feedback táctil).
  - `vercel.json`: Configuración de encabezados de seguridad, compresión y CDN.
* **Herramientas:** VS Code, Navegadores Web modernos, Vercel CLI, Git.
* **Estado:** Prístino (árbol de trabajo limpio `git status: clean`, sincronizado con el despliegue en línea).
