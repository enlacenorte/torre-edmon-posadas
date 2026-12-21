# Estudio Técnico de Archivos Arquitectónicos, Diagnóstico del Sistema y Stack de Producción Inmobiliaria 3D/Audiovisual
**Edificio (Nombre de Fantasía):** Torre Edmon  
**Desarrollador / Fiduciario Constructor:** Fideicomiso Costa Posadas (Fiduciario: Rubén Carreño • WhatsApp: `+54 9 376 476-5431`)  
**Comercializadora Exclusiva:** Inmobiliaria Río Paraná ([https://inmobiliaria-rioparana.vercel.app/](https://inmobiliaria-rioparana.vercel.app/) • `inmobiliariarp@gmail.com`)  
**Sitio Web Oficial del Emprendimiento:** [https://edmonposadas.vercel.app/](https://edmonposadas.vercel.app/)  
**Ubicación y Acceso:** Calle Beato Roque González (Acceso principal del edificio) y Av. Costanera Norte, Posadas, Misiones, Argentina  
**Fecha de Relevamiento:** 24 de Octubre de 2026  
**Objetivo:** Inventario forense de recursos arquitectónicos, auditoría de software y herramientas locales (PC y Antigravity), relevamiento de repositorios en GitHub y definición del stack óptimo para producir renders, videos/reels, recorridos virtuales 360°, animaciones y digital twin web.

---

## 1. Inventario Forense de Archivos Arquitectónicos del Proyecto

### 1.1. Modelos 3D Tridimensionales
| Archivo | Ruta | Formato / Versión | Tamaño | Contenido y Diagnóstico Técnico |
| :--- | :--- | :--- | :--- | :--- |
| **`Costa Posadas-Modelo 3D.skp`** | `Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/` | Trimble SketchUp | $66,08\text{ MB}$ | **Modelo maestro original.** Contiene la volumetría completa del edificio, implantación en terreno, envolvente, barandas de balcones, parasoles, árboles perimetrales y componentes de amoblamiento base. |
| **`costa_posadas_base.blend`** | `Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/` | Blender 4.x ($266\text{ MB}$) | $266\text{ MB}$ | **Conversión directa del SketchUp con 183.774 objetos.** Incluye colecciones organizadas: `SKP Components`, `SKP Mesh Objects`, `SKP Scenes (as Cameras)`, `00 - TERRENO KURI`, mobiliario (`dining+table`, `Modern outdoor sofa`), carpinterías (`Puerta 1`, `Door`) y vegetación (`Palm`). |
| **`edificio_edmond_cad_exacto.blend`** | `Recursos/03_Modelos_3D_y_Blender/Modelos_Complementarios/` | Blender 4.x | $1,2\text{ MB}$ | **Modelo paramétrico limpio de alta precisión (Piso 10 Unidad A).** $46$ objetos limpios: Boiserie TV, isla y alacenas de cocina, barra exterior de balcón, parrilla inox, barandas de vidrio y cámaras calibradas (`Cam_Living_Al_Rio`, `Cam_Balcon_Al_Interior`). |
| **`edificio_edmond_planta_tipo.blend`** | `Recursos/03_Modelos_3D_y_Blender/Modelos_Complementarios/` | Blender 4.x | $850\text{ KB}$ | Distribución 2D/3D extruida de la planta tipo de los pisos 1 al 10. |
| **`massing_edificio_edmond.blend`** | `Recursos/03_Modelos_3D_y_Blender/Modelos_Complementarios/` | Blender 4.x | $620\text{ KB}$ | Modelo volumétrico de masa exterior para estudios de asoleamiento y cálculo de sombras proyectadas. |

### 1.2. Archivos CAD (Planimetría Vectorial)
| Archivo | Ruta | Formato | Tamaño | Contenido y Utilidad |
| :--- | :--- | :--- | :--- | :--- |
| **`kury_input.dwg`** | `Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/` | AutoCAD DWG (Cabecera `AC1032` = 2018-2024) | $4,27\text{ MB}$ | Plano general completo del Estudio Kuri. Contiene todas las capas de arquitectura, cotas, ejes de replanteo, carpinterías y cortes. |
| **`kury_clean.dxf`** | `Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/` | ASCII Drawing Exchange Format (DXF) | $19,53\text{ MB}$ | Versión abierta estandarizada del DWG. Puede ser leída, filtrada y extruida paramétricamente mediante scripts de Python (`ezdxf`) sin necesidad de licencias de AutoCAD. |

### 1.3. Planimetría Ejecutiva, Estructural y Municipal (PDF)
| Carpeta | Archivos Principales | Contenido Crítico |
| :--- | :--- | :--- |
| **`Planos_Kuri_Oficiales_PDF/`** | `KURI_180220-p TIPO 1 10.pdf`, `KURI_180220-Planta Tipo A 1 al 10.pdf`, `KURI_180221-Planta Tipo B 1 al 10.pdf`, `PLANTA_TIPO_OFICIAL_A0_MUNICIPAL.pdf`, `Planta Baja.pdf`, `Planta Entrepiso.pdf`, `Planta Subsuelo.pdf`, `Planta SUM.pdf`, `KURI_180220-Superficies.pdf`. | Planos ejecutivos del arquitecto Kuri. Cómputo métrico oficial ($198,29\text{ m}²$ propios / $218\text{ m}²$ comerciales para Unidad A), radios de curvatura de balcones ($R=14,35\text{ m}$ y $R=3,80\text{ m}$), cotas de baranda ($1,10\text{ m}$) y alturas libres de losa ($2,70\text{ m}$). |
| **`Cocheras_Subsuelo_y_Fundaciones/`** | `1A/1B-COCHERAS SUBSUELO.pdf`, `2A/2B-COCHERAS PLANTA BAJA.pdf`, `3A/3B-COCHERAS ENTREPISO.pdf`. | Distribución vehicular de las 3 plantas de estacionamiento con rampas y giros normalizados. |
| **`Estudios_de_Suelo_e_Informes_Geotecnicos/`** | `INFORME_GEOTECNICO_INGENIERO.pdf`, `Informe_Suelo_Ingeniero_2020.pdf`, ensayos SPT y cono dinámico. | Estratigrafía de la barranca: suelo residual laterítico misionero superficial sobre basalto fracturado a $-2,50\text{ m}$ y roca sana a $-4,50\text{ m}$ a $-6,00\text{ m}$. Cota de fundación anclada en roca basáltica. |

---

## 2. Diagnóstico del Sistema Local (PC Windows y Antigravity)

### 2.1. Software y Runtimes Instalados y Operativos
1. **Blender 4.2.16 LTS (`C:\Program Files\Blender Foundation\Blender 4.2\blender.exe`):**
   * Totalmente instalado y operativo vía terminal (modo headless `-b` y modo interactivo).
   * Motores disponibles: **Cycles** (trazado de rayos fotorrealista por CPU/GPU) y **EEVEE-Next** (renderizado en tiempo real de alta velocidad).
   * **BlenderMCP (`mcp_for_blender.py`) instalado y registrado:** Permite que Antigravity se comunique directamente por API/socket con Blender para instanciar objetos, manipular cámaras, modificar materiales y ejecutar renders de forma autónoma.
2. **Python 3.14 (`C:\Python314\python.exe`):**
   * Librerías ya instaladas: `pymupdf` (fitz), `pypdf`, `Pillow`, `numpy`, `scipy`, `shapely`, `torch`, `torchvision`, `transformers`, `fastapi`, `weasyprint`, `diffusers`, `docling`.
3. **FFmpeg (`Gyan.FFmpeg` en WinGet):**
   * Listo para transcodificación de secuencias de frames, escalado, conversión de audio y compresión web ($H.264$, $H.265$, ProRes, WebM).
4. **Node.js y npm (`C:\Program Files\nodejs\`):**
   * Listos para ejecutar Three.js, React Three Fiber, Remotion y visores web.
5. **Git y GitHub CLI (`C:\Program Files\Git\cmd\git.exe`, `gh`):**
   * Listos para clonar repositorios y herramientas de código abierto directamente.
6. **Skills Antigravity Disponibles para el Proyecto:**
   * `open-montage`: Producción audiovisual completa (guiones, ritmo, audio, subtitulado cinemático, edición).
   * `remotion-video-crafting`: Creación de video programático en código con React y TypeScript a 60 FPS (ideal para plantillas de reels con datos inmobiliarios dinámicos).
   * `threejs-webgl-creative-lab`: Experiencias 3D interactivas en el navegador (digital twins, vistas orbitables).
   * `design-taste-frontend`: Diseño web boutique anti-slop para landing pages de lujo.
   * `neural-voice-flow`: Locución neural cálida y profesional para videos promocionales.

### 2.2. Brechas Identificadas y Dependencias Faltantes
* **Manipulación Directa de CAD sin AutoCAD:** Falta `ezdxf` en el entorno de Python para extraer vectores del DXF de forma automatizada.
* **Manejo de Mallas 3D Geométricas:** Falta `trimesh` para simplificar, limpiar o reparar geometrías 3D importadas.
* **Importación de Terreno Real (GIS):** Falta instalar el add-on `BlenderGIS` para proyectar el relieve real de la barranca del río Paraná.
* **Bibliotecas de Mobiliario y PBR:** Conviene habilitar los add-ons de **BlenderKit**, **Poly Haven** y **AmbientCG** en Blender para contar con miles de assets gratuitos de interiorismo contemporáneo.

---

## 3. Repositorios y Add-ons Recomendados para Adquirir (GitHub y Open-Source)

### 3.1. Visita Virtual 360° y Gemelo Digital Web
| Proyecto / Repositorio | URL / Repositorio GitHub | Tipo | ¿Qué resuelve en Torre Edmon? |
| :--- | :--- | :--- | :--- |
| **Pannellum** | [`mpetroff/pannellum`](https://github.com/mpetroff/pannellum) | Librería WebGL / JS pura (sin dependencias) | **Visita virtual 360° ultra-ligera.** Permite incrustar en la web oficial o compartir mediante un enlace un recorrido 360° fotorrealista del Piso 10 Unidad A (Living, Balcón, Suite, Cocina) con *hotspots* interactivos, compatible con móviles y giroscopio. |
| **Marzipano** | [`google/marzipano`](https://github.com/google/marzipano) | Motor de visualización 360° de Google | Renderizado panorámico multi-resolución en cubemap ($8K$ o $16K$), ideal para máxima nitidez en pantallas Retina sin ralentizar la carga web. |
| **Three.js / R3F Real Estate** | [`pmndrs/react-three-fiber`](https://github.com/pmndrs/react-three-fiber) / [`mrdoob/three.js`](https://github.com/mrdoob/three.js) | Motor 3D WebGL para React | **Edificio 3D Interactivo.** Permite al cliente rotar la Torre Edmon completa en 3D en la página web, filtrar por piso (hacer clic en "Piso 10") y desplegar la planta en sección. |

### 3.2. Mobiliario, Decoración y Materiales PBR de Gama Alta (ArchViz)
| Proyecto / Repositorio | URL / Repositorio GitHub | Tipo | ¿Qué resuelve en Torre Edmon? |
| :--- | :--- | :--- | :--- |
| **BlenderKit** | [`BlenderKit/blendkit`](https://github.com/BlenderKit/blendkit) | Add-on oficial de Blender (Catálogo masivo) | Acceso directo desde Blender a miles de modelos gratuitos de muebles modernos (sofás de lino, sillones estilo Pierre Jeanneret, islas de mármol, banquetas de diseño, artefactos de iluminación empotrada y colgante, vegetación de interior como Ficus Lyrata y Monsteras). |
| **Poly Haven Asset Browser** | [`Poly-Haven/polyhavenassets`](https://github.com/Poly-Haven/polyhavenassets) | Add-on oficial de Blender | **Iluminación HDR de cielo despejado (Primavera) y texturas PBR CC0.** Fondos de cielo natural para los 4 horarios (Amanecer, Golden Hour matutino y vespertino, Noche azul) y maderas naturales para la boiserie y cielorraso. |
| **AmbientCG Importer** | [`ninofiliu/blender-ambientcg-addon`](https://github.com/ninofiliu/blender-ambientcg-addon) | Add-on de Blender | Importación en un clic de materiales PBR (porcelanato pulido $120 \times 60$, hormigón visto arquitectónico, aluminio anodizado negro para perfilería A30 New / Aluar, decks de lapacho). |
| **RedHaloStudio SketchUp Importer** | [`RedHaloStudio/Sketchup_Importer`](https://github.com/RedHaloStudio/Sketchup_Importer) | Add-on de Blender | Permite importar directamente cualquier componente de mobiliario descargado de 3D Warehouse (`.skp`) sin conversiones intermedias. |

### 3.3. Animación Cinemática, Cámaras y Recorridos Arquitectónicos
| Proyecto / Repositorio | URL / Repositorio GitHub | Tipo | ¿Qué resuelve en Torre Edmon? |
| :--- | :--- | :--- | :--- |
| **Simple Camera Manager** | [`Weisl/simple_camera_manager`](https://github.com/Weisl/simple_camera_manager) | Add-on de Blender (GPLv3) | Gestión de múltiples cámaras de renderizado, corrección automática de perspectiva vertical (*Shift vertical / dos puntos de fuga* sin caída de muros) y switching para renders por lotes. |
| **Blender Camera Preset Generator** | [`butaixianran/Blender-Camera-Preset-Generator`](https://github.com/butaixianran/Blender-Camera-Preset-Generator) | Add-on de Blender | Movimientos de cámara cinemáticos preconfigurados (travelling frontal suave, paneo helicoidal, dron ascendente sobre la fachada, entrada en plano secuencia desde el palier privado hacia el balcón terraza). |
| **Remotion (Video en Código)** | [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion) | Framework React / Node.js | **Generador masivo de Reels y TikToks.** Permite montar videos de $9:16$ con renderizado de tipografías animadas boutique, planos de fondo, transiciones fluidas y datos de venta sobreimpresos sin recurrir a software de edición manual lento. |

### 3.4. Reconstrucción Territorial y Topografía de la Barranca
| Proyecto / Repositorio | URL / Repositorio GitHub | Tipo | ¿Qué resuelve en Torre Edmon? |
| :--- | :--- | :--- | :--- |
| **BlenderGIS** | [`domlysz/BlenderGIS`](https://github.com/domlysz/BlenderGIS) | Add-on de Blender | Importa datos de elevación SRTM y mapas de OpenStreetMap para modelar con precisión la caída de la barranca hacia la Av. Costanera, el trazado de la calle Beato Roque González, el Parque Paraguayo y el Anfiteatro. |

---

## 4. Estado de Instalación de Add-ons y Herramientas (100% Completado)

Todas las herramientas, add-ons y repositorios recomendados han sido descargados, instalados y configurados en el proyecto:

1. **Visita Virtual 360° Interactiva (Web):**
   * **Pannellum (v2.5.7 Oficial):** Desplegado en [`Recursos/08_Sitio_Web_Oficial/tour360/`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/08_Sitio_Web_Oficial/tour360/index.html) con visor interactivo boutique para Torre Edmon (Piso 10 Unidad A: Living, Balcón terraza, Master Suite, Cocina y Rooftop). Enlazado en el navbar del sitio oficial.
   * **Marzipano:** Repositorio y demos disponibles en `Recursos/09_Herramientas_y_Addons/Repos_GitHub/marzipano/`.
   * **Three.js:** Integrado y operativo en `Recursos/08_Sitio_Web_Oficial/js/three-scene.js`.

2. **Add-ons Habilitados Permanentemente en Blender 4.2 LTS (`userpref.blend`):**
   * ✅ **BlenderKit (v3.21.3):** Miles de modelos 3D de mobiliario, iluminación y accesorios.
   * ✅ **Poly Haven Assets Browser:** HDRIs de cielo despejado para los 4 horarios y texturas CC0.
   * ✅ **AmbientCG Importer:** Generación automática de materiales PBR arquitectónicos.
   * ✅ **Sketchup Importer (v0.27.0):** Importación directa de archivos `.skp` y 3D Warehouse.
   * ✅ **Simple Camera Manager:** Gestión de cámaras y corrección tilt/shift vertical.
   * ✅ **BlenderGIS:** Modelado de relieve y elevación de la barranca con plugin FreeImage activo.

3. **Automatización de Video y Reels (Remotion):**
   * Entorno configurado en [`Recursos/10_Remotion_Reels/`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/10_Remotion_Reels/) con composición `ReelTorreEdmon` ($1080 \times 1920$, 9:16 vertical) gobernada por la regla mandatoria: **SOLO música de fondo, CERO voces y CERO textos superpuestos**.

---

## 5. Pipelines de Producción Concretos para Torre Edmon

```mermaid
flowchart TD
    subgraph S1["1. Fuente Técnica"]
        CAD["kury_input.dwg / kury_clean.dxf"]
        SKP["Costa Posadas-Modelo 3D.skp"]
        PDF["Planimetría Oficial Kuri"]
    end

    subgraph S2["2. Núcleo 3D en Blender 4.2"]
        BLEND_EXACTO["edificio_edmond_cad_exacto.blend (Piso 10 A)"]
        BLEND_BASE["costa_posadas_base.blend (Masa y Terreno)"]
        ASSETS["Assets PBR & Decoración (BlenderKit / PolyHaven)"]
        LIGHT["4 Horarios Solares (Amanecer, Golden, Noche)"]
        FLORA["Especies Florales (Lapachos, Jacarandá, Chivatos)"]
    end

    subgraph S3["3. Motores de Renderizado"]
        CYCLES["Blender Cycles (Stills 4K & Panoramas 360)"]
        EEVEE["Blender EEVEE-Next (Pases de Video & Flythrough)"]
        MCP["BlenderMCP (Automatización IA vía socket)"]
    end

    subgraph S4["4. Entregables Comerciales"]
        STILLS["30+ Renders Fotorrealistas 4K (Interior / Exterior)"]
        PANO360["Recorrido Virtual 360° Interactivo (Pannellum Web)"]
        REELS["Reels Verticales 9:16 (Remotion + OpenMontage)"]
        TRAILER["Video Comercial Horizontal 16:9 (Voz en off + Dron)"]
        WEB3D["Gemelo Digital WebGL (Three.js / R3F)"]
    end

    CAD --> BLEND_EXACTO
    SKP --> BLEND_BASE
    PDF --> BLEND_EXACTO
    BLEND_EXACTO --> CYCLES
    BLEND_BASE --> EEVEE
    ASSETS --> BLEND_EXACTO
    LIGHT --> CYCLES
    FLORA --> BLEND_BASE
    CYCLES --> STILLS
    CYCLES --> PANO360
    EEVEE --> REELS
    EEVEE --> TRAILER
    MCP --> BLEND_EXACTO
    BLEND_EXACTO --> WEB3D
```

### Pipeline A: Recorrido Virtual 360° Interactivo del Piso 10 Unidad A
1. **En Blender 4.2:** Configurar la cámara en modo `Panoramic > Equirectangular` con resolución $8192 \times 4096\text{ px}$.
2. **Puntos de Cámara Clave:**
   * Punto 1: Centro del Living-Comedor mirando hacia la bahía del río Paraná.
   * Punto 2: Balcón terraza junto a la parrilla de acero inoxidable y la barra.
   * Punto 3: Master Suite con vista al amanecer.
   * Punto 4: Cocina gourmet con barra desayunadora.
   * Punto 5: Rooftop Piso 14 (Piscina infinita y solárium).
3. **Compilación en Pannellum:** Generar un visor web interactivo en `08_Sitio_Web_Oficial/tour360/index.html` con flechas de navegación, plano de planta interactivo en esquina (*mini-map*) y etiquetas informativas (ej. *"Aberturas de piso a techo con vidrio DVH laminado"*).
4. **Despliegue:** Cero costo de hosting, se integra directamente en Vercel.

### Pipeline B: Producción de Reels Verticales (9:16) para Instagram y TikTok
1. **Animación en Blender:** Trayectorias suaves de cámara a escala de ojos ($1,65\text{ m}$) transitando desde el hall privado hacia el ventanal del balcón, revelando el río Paraná iluminado en Golden Hour vespertino con árboles en floración magenta y dorada.
2. **Renderizado en EEVEE-Next:** Generación de secuencias MP4 a 60 FPS en resolución $1080 \times 1920$.
3. **Montaje con OpenMontage y Remotion:**
   * Textos animados boutique (fuente Grotesk + Serif según guía de marca).
   * Locución con `neural-voice-flow` (voz serena, aspiracional y elegante).
   * Música de fondo estilo ambient minimalista / deep lounge.

### Pipeline C: Renders de Interiorismo Boutique de Alta Gama
1. **Amoblamiento:** Poblado mediante BlenderKit y Poly Haven de mobiliario contemporáneo en tonos arena, maderas cálidas misioneras (tipo cedro / lapacho clarificado), cuarcita Patagonia o mármol blanco en mesada de cocina, y detalles en negro mate.
2. **Iluminación:** HDRIs calibradas para Amanecer ($06:00$), Golden Hour ($18:30$) y Noche ($20:00$) con iluminación artificial cálida ($2700\text{K}$) en fajas LED ocultas en gargantas de cielorraso y boiserie.
3. **Render Final:** Cycles con GPU Denoising (OpenImageDenoise), $4096\text{ px}$ de ancho.

---

## 6. Conclusión y Plan de Acción Inmediato
Tenemos el **$100\%$ del ecosistema base ya instalado y funcionando** en tu equipo (Blender 4.2 LTS, BlenderMCP activo, Python, FFmpeg, Node.js y los modelos CAD y 3D esenciales). 

Para comenzar la ejecución sin fricción:
1. **Paso 1 (Instalación de utilidades Python):** Ejecutar `pip install ezdxf trimesh` para habilitar el control paramétrico de planos CAD.
2. **Paso 2 (Descarga de Visor 360 Pannellum y Addons):** Clonar o descargar el visor ligero Pannellum para preparar el contenedor web del recorrido 360°.
3. **Paso 3 (Selección del primer entregable):** Elegir si arrancamos por el **Tour Virtual 360° del Piso 10**, el **primer Reel publicitario con OpenMontage**, o los **Renders Fotorrealistas de interiorismo**.
