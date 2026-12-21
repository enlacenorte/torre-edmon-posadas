# 🗺️ Mapa Canónico de Recursos — Torre Edmon / Edmond

> **Nombre de Fantasía del Edificio:** **Torre Edmon** *(Torre Edmond)*  
> **Desarrollador y Fideicomiso:** **Fideicomiso Costa Posadas** (Fideicomiso Inmobiliario Costa Posadas)  
> **Fiduciario Administrador:** **Rubén Carreño** (WhatsApp / Consultas: [`+54 9 376 476-5431`](https://wa.me/5493764765431))  
> **Comercializadora Exclusiva:** **Inmobiliaria Río Paraná**  
> **Web de la Inmobiliaria:** [https://inmobiliaria-rioparana.vercel.app/](https://inmobiliaria-rioparana.vercel.app/) | Email: `inmobiliariarp@gmail.com` | Tel: `+54 9 376 476-5431`  
> **Web Oficial del Proyecto:** [https://edmonposadas.vercel.app/](https://edmonposadas.vercel.app/)  
> **Ubicación de Obra:** Calle Beato Roque González y Av. Costanera, Posadas, Misiones (`27°21'12.90"S, 55°53'38.39"O`)  
> **Arquitectura y Dirección:** Estudio Guillermo Kuri  
> **Carpeta de Salida / Entregables:** `Resultados imagenes y videos/`

---

## 🎯 Diagnóstico y Depuración Ejecutada

Antes de iniciar la producción publicitaria, la carpeta `Recursos/` presentaba severa saturación, duplicación y confusión de modelos. Se ejecutó una reestructuración forense determinista:

1. **Aislamiento de Software Externo (7.814 archivos y 1.04 GB eliminados del flujo activo):**
   - Se aisló la instalación de Electron de `DeepSeek Harness` a `_archivo_aislado/_instaladores_legacy/Deepseek_Harness_App/`. Esto elimina el lag del sistema y la indexación innecesaria.
2. **Aclaración y Separación de Modelos Ajenos (Estudio Kuri):**
   - **Alta Gracia Kuri:** Terreno y proyecto completamente ajeno ubicado en Chacra 57 (Av. Rocamora y San Javier). Aislado en `_archivo_aislado/_proyectos_ajenos_estudio_kuri/Alta_Gracia_Kuri/`.
   - **Victoria Reggia:** Planilla de precios de otro fideicomiso aislada en `_archivo_aislado/_proyectos_ajenos_estudio_kuri/Victoria_Reggia/`.
   - **"Renders edificio Guillermo":** Se aclaró que no es otro edificio; refiere al arquitecto Guillermo Kuri. Corresponden a versiones de previsualización comprimidas (`-min.jpg`) de los renders de ultra alta resolución (20-27 MB) de Torre Edmon.
3. **Depuración de Duplicados Idénticos:**
   - Se unificó `Estudio suelo portaneri Longarzo` con `Estudio de suelo Portaneri Longarzo`.
   - Se purgó la carpeta espejo `raw_extracted` en el sitio web (exacta duplicada de `raw_pure_extracted`).
   - Se eliminaron las 6 copias dispersas de `FOLLETO TORRE EDMON-2.pdf` (13.5 MB c/u), estableciendo una única copia canónica centralizada.
   - Se eliminó el duplicado exacto CAD `PLANTA TIPO KURY.dwg` (idéntico a `kury_input.dwg`).
   - Se eliminaron los duplicados con sufijos de Windows `(1)`, `(2)`, preservando intacto el archivo original verificado.

---

## 📂 Estructura Canónica de Recursos

```text
Recursos/
│
├── 01_Identidad_y_Branding/
│   ├── Logos_Torre_Edmon/                  # Isologotipos Torre Edmon con fondo y transparentes (PNG/JFIF)
│   ├── Logos_Inmobiliaria_Rio_Parana/      # Logos oficiales dorado y full color de la inmobiliaria
│   ├── Logos_Fideicomiso_Costa_Posadas/    # Emblemas legales y texturas botánicas oficiales
│   └── Animaciones_y_Videos_Logo/          # Intros y loops animados en MP4 de logotipos
│
├── 02_Planos_y_Relevamiento_CAD/
│   ├── Planos_Kuri_Oficiales_PDF/          # Plantas tipo (1 a 10 y 11 a 13), planta baja, entrepiso, subsuelo, SUM
│   ├── Archivos_CAD_DWG_DXF/               # Planos vectoriales limpios (kury_clean.dxf, kury_input.dwg)
│   ├── Cocheras_Subsuelo_y_Fundaciones/    # Planos ejecutivos de cocheras con/sin vehículos y memorias
│   └── Relevamiento_y_Cotas_Unidades/      # Relevamiento detallado de Unidad A, cotas, croquis y zoom recintos
│
├── 03_Modelos_3D_y_Blender/
│   ├── Modelo_Maestro_Blender/             # costa_posadas_base.blend (2.07 GB) y Costa Posadas-Modelo 3D.skp (66 MB)
│   ├── Modelos_Complementarios/            # Blender massing, cad exacto y addon sketchup_importer
│   ├── Scripts_Parametricos_Blender/       # Scripts Python bpy (balcones, parrilla, pases depth, OSM, Fal.ai)
│   └── Visor_3D_Web_ThreeJS/               # Visor interactivo WebGL en Three.js de la Unidad A
│
├── 04_Fotografia_Dron_y_Renders/
│   ├── Catalogo_Renders_Referencia_Folleto/ # 30 renders curados del folleto sin logos, mejorados a 2.5K (PNG + WebP)
│   ├── Renders_Oficiales_Kuri_UltraHD/     # Renders maestros de exterior e interior en 20-27 MB c/u (+ subcarpeta previews_min)
│   ├── Tomas_Dron_y_Entorno_Posadas/       # Vistas aéreas de barranca, Anfiteatro M. A. Ramírez y Costanera
│   ├── Renders_Interiores_Unidad_A/        # Banco de renders fotorrealistas de living, balcón aterrazado y cocina
│   └── Pases_ControlNet_y_ZDepth/          # Mapas de profundidad y líneas para generación y control por IA
│
├── 05_Documentacion_Legal_y_Folletos/
│   ├── Folleto_Oficial_Torre_Edmon_33pag.pdf  # Brochure comercial canónico de 33 páginas
│   ├── Brochure_Arquitectura_Costa_Posadas.pdf # Brochure original del proyecto de arquitectura
│   ├── Contrato_Fideicomiso_y_Adhesiones/ # Contrato marco Costa Posadas, contratos de adhesión y minutas
│   ├── Estudios_de_Suelo_e_Informes_Geotecnicos/ # Estudios de fundaciones en roca, submuración e informes
│   └── Actas_Ordenanzas_y_Tramites/        # Ordenanza 492, actas de vecinos, poderes y certificados
│
├── 06_Dossiers_y_Base_de_Conocimiento/
│   ├── MASTER_HANDOVER_LLM_TORRE_EDMON.md  # Dossier maestro de traspaso y visión integral para LLMs
│   ├── BASE_CONOCIMIENTO_BRANDING_Y_ESTILO.md # Reglas de marca, paleta HEX, Dreamina y jerarquía IA
│   ├── CATALOGO_RENDERS_REFERENCIA_FOLLETO.md # Catálogo de 30 renders sin logos, mejorados y con metadatos
│   ├── ESTUDIO_BOTANICO_PAISAJISMO_Y_NATURALEZA_PRIMAVERAL.md # Flora en floración, primavera, días soleados y biofilia
│   ├── ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES.md # Estudio urbanístico, distancias GPS, barranca y planos
│   ├── ESTUDIO_VISTAS_EXTERIORES_PISO10_Y_HORARIOS_SOLARES.md # Vistas inversas, Unidad Piso 10 Depto A y física solar
│   ├── ESTUDIO_RECURSOS_ARQUITECTONICOS_Y_STACK_PRODUCCION.md # Diagnóstico de software y repositorios
│   ├── DOSSIER MAESTRO - Torre Edmond.md   # Especificaciones arquitectónicas y comerciales completas
│   ├── BRANDING_Y_ESTILO_CANONICO_MASTER.md # Dirección de arte, paleta, iluminación y materiales
│   ├── Grounding_RAG_Arquitectonico_Edificio_Edmond.md # Fuente de verdad técnica y espacial inquebrantable
│   ├── Doble_Auditoria_Arquitectonica_y_Pipeline_Blender.md
│   ├── RELEVAMIENTO 2026-10-20 - Estado del Material del Proyecto.md
│   ├── RAG_Departamento_A_Cocina_Living_Comedor_Blender_Dreamina.md
│   └── Docs_Estrategia_Web_y_Marketing/    # Dossier web, catálogo de activos y estrategia para redes
│
├── 07_Guiones_y_Estrategia_Audiovisual/
│   ├── Walkthrough_y_Secuencias_JSON/      # pipeline_walkthrough_compilado.json y especificaciones de tiros de cámara
│   ├── Guiones_Cinematograficos_y_Prompts/ # Guiones cinematográficos, prompts sincronizados y clips de 6s
│   ├── Pipelines_Google_Flow/              # Configuraciones de Google Flow y compiladores de secuencias
│   └── Reels_Precedentes/                  # Piezas audiovisuales previas para Instagram (MP4)
│
├── 08_Sitio_Web_Oficial/
│   ├── index.html                          # Landing page oficial interactiva (Three.js, selector de plantas, audio)
│   ├── tour360/                            # Visor Virtual 360° Interactivo con Pannellum 2.5.7 y selector de ambientes
│   ├── catalogo_assets.html                # Visor comercial de catálogo WebP y renders
│   ├── vercel.json                         # Configuración de despliegue en Vercel
│   ├── assets/                             # Renders optimizados en WebP, branding y catálogo
│   ├── js/, styles/, scripts/, docs/       # Código fuente y estilos Glassmorphism
│   └── FOLLETO TORRE EDMON-2.pdf           # Folleto descargable por los usuarios desde la web
│
├── 09_Herramientas_y_Addons/
│   ├── Repos_GitHub/                       # Repositorios open-source clonados (Pannellum, Marzipano, Simple Camera, BlenderKit, PolyHaven, etc.)
│   ├── Zips_Addons/                        # Releases oficiales zip de add-ons para Blender 4.2 LTS
│   ├── instalar_addons_blender.py          # Script de despliegue automatizado de add-ons a Blender
│   ├── habilitar_addons_blender.py         # Script de activación persistente en userpref.blend
│   └── verificar_addons_blender.py         # Script de auditoría de módulos en Blender 4.2
│
├── 10_Remotion_Reels/
│   ├── package.json                        # Entorno Node / Remotion / React
│   ├── tsconfig.json                       # Configuración TypeScript
│   ├── src/                                # Código fuente de reels (ReelCinematicoEdmon.tsx, Root.tsx, index.ts)
│   └── out/                                # Renders de prueba y secuencias MP4 para redes sociales
│
└── _archivo_aislado/
    ├── _proyectos_ajenos_estudio_kuri/     # Alta Gracia Kuri y Victoria Reggia (desacoplados de Torre Edmon)
    ├── _instaladores_legacy/               # Deepseek Harness Electron Client (aislado)
    └── historico_fideicomiso_zips/         # Archivos comprimidos de respaldo
```

---

## 🚀 Próximos Pasos para la Comercialización

Con la fuente de información completamente depurada y organizada:
1. **Material Audiovisual y Reels:** Los guiones, prompts y pases de cámara en `07_Guiones_y_Estrategia_Audiovisual` se conectan directamente con los modelos de `03_Modelos_3D_y_Blender` y los renders HD de `04_Fotografia_Dron_y_Renders`.
2. **Generación Multimedia:** Todo nuevo render, video, motion graphic o reel generado se guardará de forma limpia en `Resultados imagenes y videos/`.
3. **Sitio Web:** El repositorio en `08_Sitio_Web_Oficial` está listo para ser actualizado o vuelto a desplegar en Vercel.
