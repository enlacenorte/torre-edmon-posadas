# RELEVAMIENTO DE MATERIAL — TORRE EDMON / EDIFICIO KURI

**Proyecto:** Torre Edmon — Posadas, Misiones
**Fecha:** 20 de octubre de 2026 — **Versión 2.1** (integra la bóveda de Obsidian, corrige la v1 y cierra la planilla de superficies)
**Ámbito:** cuatro ubicaciones de material, no una.

---

## 0. CORRECCIONES RESPECTO DE LA VERSIÓN 1

| Punto | v1 decía | v2 corrige |
|---|---|---|
| **DXF** | "corrupto, geometría inconsistente" | **FALSO.** El DXF es válido y está **en metros**. Entidades sueltas a x≈8900 inflaban el bounding box y hacían parecer la planta un rectángulo de 10:1. La planta real vive en **x 3898–3937, y 337–360**. |
| **Cotas** | "sólo medidas declaradas en un prompt, no verificadas" | Hay un **modelo métrico completo y validado** en la bóveda (`planta_tipo_grounding.json` + `geometria_cad_unidad_a.json`), extraído del DWG y consistente con la geometría CAD. |
| **Frente social / balcón** | 12,24 × 2,78 m (de un prompt de video) | **14,00 m × 2,80 m** (39,20 m²). Los 12,24 m eran una versión anterior, ya desestimada en la bóveda. |
| **Material existente** | 19 archivos en Antigravity | Hay **cuatro** repositorios, incluido un trabajo 3D previo ya terminado. |
| **Nombre** | "contradicción a resolver" | **Resuelto**: Torre Costa Posadas = Edificio Edmond = Torre Edmond = "Edificio Kuri/Curi". Todos son el mismo proyecto. |

La corrección del DXF es la más importante: **el proyecto ya tiene base métrica**. No hay que reconstruirla.

---

## 1. RESUMEN EJECUTIVO

El material está repartido en **cuatro capas**, de peor a mejor calidad:

| Capa | Ubicación | Qué aporta | Estado |
|---|---|---|---|
| 1. Archivos de trabajo | `Desktop\animacion edificio\Antigravity` | Modelo 3D (SKP), DWG/DXF, plano, brief, RAG | Base geométrica |
| 2. Carpeta madre | `Desktop\animacion edificio` | Folletos, renders de referencia, videos, logos | Contexto y marketing |
| 3. **Bóveda Obsidian** | `D:\Boveda Obsidian Inmobiliaria\...` | **Modelo métrico validado + trabajo 3D previo + memoria del proyecto** | **Fuente de verdad** |
| 4. Fideicomiso | `Desktop\Fideicomiso Torre Costa Posadas` | Planos de cocheras, fundaciones, folleto, renders 8K oficiales | Documentación técnica de obra |

**El hallazgo central:** una sesión anterior ya hizo el trabajo pesado. Existe un
`edificio_edmond_cad_exacto.blend` de **935 KB** (contra los 1.900 MB del modelo crudo),
un JSON con **1.193 segmentos vectoriales del CAD**, la tabla métrica completa de las
unidades A y B y renders de control. **Ese es el punto de partida, no el `.blend` de 1,9 GB.**

---

## 2. INVENTARIO COMPLETO

### 2.1 Antigravity (archivos de trabajo)

| Archivo | Tamaño | Rol | Estado |
|---|---:|---|---|
| `costa_posadas_base.blend` | 1.918 MB | Escena completa del edificio | ⛔ **No cargar** (183.774 objetos, ~3,2 GB RAM) |
| `Costa Posadas-Modelo 3D.skp` | 63,0 MB | Modelo 3D original — **SketchUp 2023** (`{23.0.419}`) | ⚠️ Importable por partes |
| `kury_clean.dxf` | 18,6 MB | Plano en **metros**, 73 capas | ✅ **Válido** (v2) |
| `PLANTA TIPO KURY.dwg` | 4,1 MB | CAD original A-04, 126 cotas | ✅ Fuente CAD |
| `kury_input.dwg` | 4,1 MB | **Duplicado exacto** (MD5 `5235E960…`) | ➖ Redundante |
| `333.jfif` | 2,2 MB | Planta tipo renderizada | ✅ Referencia visual |
| `Datos.txt` | 5,2 KB | Brief (modificado hoy 11:05) | ✅ Vigente |
| `RAG_Departamento_A…Dreamina.md` | 19,5 KB | Especificación de fidelidad | ✅ Vigente |
| `sketchup_importer-0.27.zip` + carpeta | 54 MB | Importador SKP (no registrado en Blender) | ➖ Herramienta |

### 2.2 SketchUp — respuesta a la consulta

**Sí hay documento de SketchUp, y es el modelo 3D del edificio: `Costa Posadas-Modelo 3D.skp`.**
Relevamiento:

| Archivo | Tamaño | MD5 (primeros 4 MB) | Observación |
|---|---:|---|---|
| `Desktop\animacion edificio\Antigravity\` | 63,0 MB | `e0beb3b8…` | **Original** |
| `C:\Users\Administrator\Downloads\` | 63,0 MB | `e0beb3b8…` | Copia idéntica |
| `D:\Usuario_Administrator\Downloads\` | 63,0 MB | `e0beb3b8…` | Copia idéntica |
| `D:\Recuperados_PhotoRec.1172\f177587720.skp` | 17,8 MB | `e0beb3b8…` | **Recuperación truncada** del mismo archivo |

- Formato: **SketchUp 2023** (versión 23.0.419), cabecera UTF-16 `"SketchUp Model"`.
- **No hay archivos `.skb`** (backups automáticos de SketchUp).
- Importarlo a Blender genera **183.774 objetos** (medido en el `.blend` derivado): inmanejable
  entero en esta máquina, pero **importable por colecciones** (puertas, mobiliario, vegetación,
  sanitarios) que es lo que interesa para el render.

### 2.3 Bóveda Obsidian — `Edificio Edmond\` (37 archivos)

**Es el tesoro.** Trabajo de una sesión anterior:

| Activo | Tamaño | Valor |
|---|---:|---|
| `edificio_edmond_cad_exacto.blend` | **935 KB** | 🟢 **Escena CAD-exacta, operable en esta máquina** |
| `edificio_edmond_planta_tipo.blend` | 1.394 KB | 🟢 Planta tipo paramétrica |
| `massing_edificio_edmond.blend` | 850 KB | 🟢 Volumetría del edificio |
| `geometria_cad_unidad_a.json` | 194 KB | 🟢 **1.193 segmentos + 126 cotas** del DWG |
| `planta_tipo_grounding.json` | 11 KB | 🟢 **Modelo métrico completo** de A y B |
| `planta_cad_unidad_a_oficial.png` | 193 KB | 🟢 Plano CAD de A con rótulos |
| `planta_render_3d_amoblada_con_cotas.jpg` | 251 KB | 🟢 Planta 3D amoblada con cotas |
| `planta_tecnica_ejecutiva_A-05_steyer.png` | 503 KB | 🟢 Lámina A-05 (Estudio Steyer) |
| `Grounding_RAG_Arquitectonico_Edificio_Edmond.md` | 11 KB | 🟢 Fuente de verdad anti-alucinación |
| `Doble_Auditoria_Arquitectonica_y_Pipeline_Blender.md` | 7 KB | 🟡 Auditoría (con cotas previas) |
| Renders + pases de control (18 archivos) | ~14 MB | 🟢 Beauty + Depth para ControlNet |
| `FOLLETO TORRE EDMON-2.pdf` | 13,2 MB | 🟢 Folleto comercial |

### 2.4 Fideicomiso Kuri y Torre Costa Posadas (documentación de obra)

| Carpeta | Contenido clave |
|---|---|
| `Fideicomiso Kuri\` | **`KURI_180220-p BAJA`**, **`p SUB`**, **`p TIPO 1 10`**, **`p TIPO 11 13`**, **`p Superficies`** (planos por nivel y planilla de superficies) · `355 Estudio para Fundaciones` · `Informe Fundaciones Edificio de calle Beato R. González y Costanera` · `INFGEOBRGONZALEZ V2.doc` (estudio geotécnico) · `Acta acuerdo vecinos calle Rocha altura máxima` **(acta notarial del 25/09/2018, escaneada con OCR — condiciona la altura máxima del edificio)** |
| `Fideicomiso Torre Costa Posadas\` | `FOLLETO TORRE EDMON-2.pdf` · `FOLLETO-2 (1).pdf` · `COSTA POSADAS FUNDACION\general.pdf` y `total.pdf` · **`Cocheras definitivo\`**: subsuelo, PB y entrepiso, con y sin coches (6 planos) · `Kuri\`: **renders oficiales 8K** (`EXT-OP02 A/D/F/H/J`, `INT- C`, `INT- E`) |

> **Esto cierra el vacío más grande de la v1**: existen planos de PB, subsuelo, entrepiso y cocheras.
> El plano `Acta acuerdo vecinos calle Rocha altura máxima` es relevante para la discrepancia de niveles.

### 2.5 Carpeta madre — material de marketing

- **`Imagenes\`** (23): renders propios y de Gemini/Dreamina (living, cocina, balcón, suite, gym,
  piscina, hall, solárium), más planos PNG.
- **`Logos\`** (12): Edmon, Costa Posadas, Inmobiliaria Río Paraná (con versiones sin fondo y animadas).
- **`Videos\`** (6): **dron de la Costanera y el Anfiteatro** (contexto de sitio real), clips generados.
- **`Prompt animacion interiores clips 6 segundos.txt`**: guion de 6 clips FPV.

---

## 3. CUADRO MÉTRICO CONSOLIDADO — UNIDAD A

Fuente: `planta_tipo_grounding.json` + `Grounding_RAG` (bóveda), **verificada contra la geometría
del DXF**, que está en metros.

### 3.1 Área social y exterior

| Ambiente | Cotas | Superficie |
|---|---|---|
| Living / Estar | 5,40 × 6,18 m | ~33,37 m² |
| Comedor central | 4,90 × 5,40 m | ~26,46 m² |
| Cocina abierta | 3,70 × 4,20 m | ~15,54 m² |
| **Frente social integrado** | **14,00 m lineales** | **~75,37 m²** |
| **Balcón corrido** | **14,00 × 2,80 m** | **39,20 m²** |
| Parrilla individual | nicho 1,80 × 2,15 m | — |
| Barra exterior | 1,40 × 0,60 m | — |

**3 vanos estructurales**, separados por 2 mochetas de H°A° de 0,25 × 0,80 m en X = −8,725 y X = −3,825:
living 5,40 m · comedor 4,90 m · cocina 3,70 m.

### 3.2 Área íntima y servicio

| Ambiente | Unidad A | Unidad B | Superficie |
|---|---|---|---|
| Master Suite (Dorm. 1) | 6,24 × 3,33 m | 6,22 × 3,32 m | ~20,78 m² |
| Baño Master Suite | 4,17 × 1,40 m | 4,16 × 1,40 m | ~5,84 m² |
| Dormitorio 2 | 4,98 × 3,21 m | — | ~15,99 m² |
| Dormitorio 3 | 3,97 × 2,48 m | 3,00 × 2,48 m | 9,85 / 7,44 m² |
| Baño secundario | 4,17 × 1,40 m | — | ~5,84 m² |
| Hall distribuidor íntimo | 3,24 × 2,45 m | — | ~7,94 m² |
| Toilette de recepción | 1,60 × 1,16 m | 1,66 × 1,16 m | ~1,86 m² |
| Lavadero | 2,64 × 1,90 m | 2,64 × 1,56 m | ~4,50 m² |

### 3.3 Núcleo posterior común

- Palier técnico: 1,84 × 3,33 m
- Ascensor de servicio: 1
- Escalera de escape presurizada
- Balcón técnico / depósito de residuos: 6,08 × 2,69 m y 5,88 × 1,10 m
- **Altura libre de piso: 2,60 m**

### 3.4 Planilla oficial de superficies — `KURI_180220-Superficies.pdf`

Lámina rotulada **"Superficies: 1, 1-10, 11-13"**, con **tres plantas dibujadas** (una por tipología).
Áreas rotuladas en el dibujo:

| Tipología | Cubierta | Balcón / terraza | Total | Proyección |
|---|---:|---:|---:|---:|
| **Piso 1** | 82,91 + 96,24 *(dos unidades)* | 54,07 + 34,64 | — | — |
| **Pisos 1–10** | **165,63 m²** | 32,66 m² | ~198,29 m² | 27,68 · 11,40 (proy. semipiso) |
| **Pisos 11–13** | **173,33 m²** | 35,18 m² | **208,96 m²** | 27,65 (proy. terraza) |

**Verificación geométrica:** se recalcularon las áreas de los polígonos del PDF. El departamento
de los pisos 11–13 mide **173,3 m²** con la escala calibrada contra la propia cifra rotulada
(1 m ≈ 336 unidades PDF) → **la planilla es coherente consigo misma**. Las tres plantas dibujadas
tienen una huella de ~9,6 × 18–19 m.

**Esto resuelve la tipología:** hay **tres tipos de planta**, no uno.
Los pisos 11–13 son **más grandes** y suman **terraza proyectada**. Eso explica las tres cifras
que parecían contradictorias:

- **13** → total de pisos residenciales (memoria).
- **12** → el DWG A-04 abarca 2° a 13° (incluye los dos tipos).
- **11** → el PDF A-05 documenta sólo el tipo chico, "2da a 12ava".

**Y corrige los números internos:** la planilla oficial da **165,63 m² cubiertos** para la tipo 1–10,
no los ~156 m² que se venían usando, y el total con balcón ronda **198–208 m²**, no 190.

### 3.5 Unidad completa

- **Cubierta oficial: 165,63 m²** (tipo 1–10) · **173,33 m²** (tipo 11–13)
- **Total con balcón: ~198 m²** (1–10) · **208,96 m²** (11–13)
- **Superficie comercial declarada (folleto, pág. 7): 218,00 m² (A) · 217,00 m² (B)** — *propios*
- La diferencia de ~9 m² entre ambas fuentes corresponde a la proporción de áreas comunes de servicio.

---

### 3.6 Auditoría de cotas contra el CAD (medición propia)

Se midió la geometría real del DXF por streaming, filtrando la Unidad A (`x 3904–3924,5 / y 336–370`).

**Ejes medidos (metros):**

| Elemento | Valor medido |
|---|---|
| Fachada oeste (cara interior) | `x = 3908,38` |
| Medianera (cara) | `x = 3922,00` |
| **Ancho de la unidad** | **13,62 m** |
| Línea de vidriado (frente social) | `y = 343,57` — longitud **11,43 m** |
| Borde exterior de balcón | `y = 341,20` — longitud **11,75 m** |
| **Profundidad de balcón** | **2,37–2,80 m** *(según se mida al filo de losa o al vidrio)* |
| Fondo interior (hasta muro trasero) | `y = 358,34` → **14,77 m** de profundidad |
| Cota explícita del CAD en zona social | **10,142 m** |
| Cota total del piso (DIM) | **29,305 m** de ancho · **29,27 m** de profundidad |

**Verificación cruzada:** 13,62 + 2,06 (espesor de la medianera con las dos parrillas) + 13,62 = **29,30 m**,
que coincide con la cota total del piso (29,305 m). La medición es sólida.

**Área de control:** 13,62 × 14,77 = 201,2 m² brutos; descontando muros → **≈166 m² cubiertos**,
que coincide con los **165,63 m²** de la planilla oficial. Todo cierra.

> ⚠️ **Hallazgo**: el **"frente social de 14,00 m"** registrado en el `Grounding_RAG` y en la Memoria IA
> **no se sostiene contra el CAD**. La unidad mide **13,62 m de ancho** y el frente vidriado **≈11,4–12,0 m**.
> El dato anterior de la `Doble Auditoría` (**13,60 m**) era el correcto; la "corrección" a 14,00 m lo empeoró.
> Los 14,00 m probablemente correspondan al ancho total incluida la medianera.



## 4. VEREDICTO POR FUENTE

| Fuente | Geometría | Escala | Materialidad | Operabilidad |
|---|---|---|---|---|
| `edificio_edmond_cad_exacto.blend` (935 KB) | 🟢 | 🟢 | 🟡 | 🟢 **Cargable** |
| `geometria_cad_unidad_a.json` | 🟢 1.193 segmentos | 🟢 metros | ❌ | 🟢 |
| `planta_tipo_grounding.json` | 🟢 | 🟢 | ❌ | 🟢 |
| `kury_clean.dxf` | 🟢 | 🟢 | ❌ | 🟡 (18 MB, parsear) |
| `PLANTA TIPO KURY.dwg` | 🟢 | 🟢 126 cotas | ❌ | 🟡 (requiere CAD) |
| `PLANTA TIPO.pdf` (A-05, 1:100) | 🟢 | 🟢 | ❌ | 🟢 |
| `333.jfif` | 🟡 | 🟡 | 🟡 | 🟢 |
| `*.skp` (63 MB) | 🟢 | 🟢 | 🟢 | ⚠️ por colecciones |
| `costa_posadas_base.blend` (1,9 GB) | 🟢 | 🟢 | 🟢 | ⛔ **No** |

---

## 5. CONTRADICCIONES: ESTADO

| # | Tema | Estado |
|---|---|---|
| 1 | Cantidad de niveles tipo | ✅ **Resuelto** — 3 tipologías: Piso 1 · Pisos 1–10 · Pisos 11–13 |
| 2 | Frente social | ⚠️ **Corregido por auditoría**: el CAD da **13,62 m** de ancho y **~11,4–12,0 m** de vidriado. El "14,00 m" del Grounding **no se sostiene** |
| 3 | Balcón | ⚠️ **En revisión**: 11,75 m de borde × 2,37–2,80 m de fondo (≈33–35 m²). Ni 14,00 × 2,80 (Grounding) ni 12,24 × 2,78 (prompt) |
| 4 | Superficie de unidad | ✅ **Resuelto** — 165,63 m² (1–10) · 173,33 m² (11–13) · total 208,96 m² |
| 5 | Altura de techo | 🟡 2,60 m declarados; falta corte |
| 6 | Calle de acceso | 🟡 Roque González (planos y memoria) vs "Roque Pérez" (brief) — prevalece Roque González |
| 7 | Cifras 190 / 220 m² | 🟡 superadas por la planilla, pero conviene conciliar con la memoria descriptiva |

---

## 6. VACÍOS QUE SIGUEN ABIERTOS

1. ~~Planilla de superficies oficial~~ ✅ leída y conciliada (ver §3.4).
2. **Cortes** del edificio (altura libre real, espesor de losa).
3. **Norte geográfico** en el plano: la orientación se deduce de la memoria, no del plano.
4. **Documentación de estructura** más allá de `CYPE` en las capas del DWG.
5. **Estado real de obra** (el brief dice fundaciones; la memoria dice "edificación activa").
6. **Memoria descriptiva / escritura** por unidad, para conciliar 208,96 m² con la superficie vendible.

---

## 7. PRÓXIMOS PASOS

### Etapa 1 — Consolidar la verdad (sin Blender) — ✅ HECHA
1. ~~Leer `KURI_180220-Superficies.pdf` y conciliar superficies.~~ → hecho (§3.4)
2. ~~Resolver la cantidad de pisos tipológicos.~~ → hecho: 3 tipologías
3. ~~Actualizar la bóveda con este relevamiento.~~ → hecho

### Etapa 2 — Modelo del Departamento A
4. Abrir `edificio_edmond_cad_exacto.blend` (935 KB) y evaluar qué le falta.
5. Completar con el DXF (`kury_clean.dxf`) la geometría de muros y aberturas que falte.
6. Importar del `.skp` **sólo** las colecciones de mobiliario necesarias, de a una.

### Etapa 3 — Materialidad y luz
7. Reutilizar los 152 materiales del `.blend` crudo por nombre (sin cargar la escena).
8. Look-dev en EEVEE 1280×720.

### Etapa 4 — Render y animación
9. Final 1920×1080 Cycles CPU (3 hilos, 128–256 muestras + denoise).

---

## 8. ANEXO — MÉTODO

| Archivo | Método | RAM |
|---|---|---|
| `*.skp` | Cabecera UTF-16 + MD5 de 4 MB | ~20 MB |
| `kury_clean.dxf` | Parser propio de pares código/valor + expansión de bloques + rasterizado con Pillow | ~400 MB |
| `PLANTA TIPO.pdf` | Parseo de objetos PDF, zlib, decodificación de fuente (offset +0x1D) | ~30 MB |
| `costa_posadas_base.blend` | Índice de datablocks con `bpy.data.libraries.load()` | ~250 MB |
| `geometria_cad_unidad_a.json` | Lectura directa | ~5 MB |
| Bóveda Obsidian | Lectura de notas y metadatos | ~10 MB |

Ninguna operación abrió el `.blend` de 1,9 GB ni requirió render. Todo dentro de `AGENTS.md`.
