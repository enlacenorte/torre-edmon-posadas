# Curaduría Forense Red-Team V5 — Base Canónica Unificada (Torre Edmon)

> [!IMPORTANT]
> **Auditoría Ejecutada:** 2026-11-12 — Escrutinio forense integral sobre `canon_torre_edmon.json`, `edmon_pipeline_config.json`, `90_ejecutor_fal_ai_20_renders_edmon.py`, `DOSSIER_CURACION_GEMINI_4_HYDROGEN.md`, `SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json`, `vistas.yaml`, `sonda_forense_10_puntos_v40.json` y `DICTAMEN_Y_CATALOGO_KIMI31_PRODUCCION.md`.
> **Estado Post-Curación:** **BASE CANÓNICA SANEADA Y VERIFICADA** (`canon_torre_edmon/2.0`).

---

## 1. Autopsia Impiadosa del Estado Previo (Hallazgos Críticos)

Aunque la auditoría previa (V4) resolvió los 4 errores geométricos históricos en Blender, una auditoría cruzada entre la **Single Source of Truth (`canon_torre_edmon.json`)**, los archivos heredados y el nuevo pipeline de `fal.ai` (`90_ejecutor_fal_ai_20_renders_edmon.py`) detectó **16 inconsistencias graves, alucinaciones arquitectónicas/geográficas y bugs de código** que habrían contaminado los 20 renders finales:

### 1.1 Alucinaciones Arquitectónicas y de CAD en `90_ejecutor_fal_ai_20_renders_edmon.py`

| Vista | Alucinación / Error Detectado | Verdad Canónica (CAD A-05 / L17C / Sonda V40) | Corrección Aplicada |
|---|---|---|---|
| **01A** | `"vehicular gate"` (singular) + `"heritage lapacho tree"` | **4 portones** vehiculares (`2,88 × 2,38 m`); especie botánica del Árbol Patrimonial **sin confirmar** (forzar *lapacho* induce floración rosa artificial) | Corregido a `"four dark metal vehicular gates"` y `"preserved heritage broadleaf tree"` + descripción exacta del lindero Sur (`8,60 m`, PB ladrillo, fajas verde oliva, terraza descubierta) |
| **02A** | `"Dramatic 6.0-meter high volume"` | `6,00 m` fue **explícitamente descartado** en `canon_torre_edmon.json` (`contradicciones_resueltas`). La altura libre real del hall es **`5,23 m`** | Corregido a `"5.23-meter clear double-height volume"` + 5 columnas H°A° + pilar esquinero + piel vidriada en L |
| **03A** | Omitía el ventanal lateral Oeste `*U36` y fijaba `"2.8km wide"` río | Error #4 previo: ventanal lateral Oeste **`3,25 m`** (`*U36`) junto al sillón; **`P1` (ancho del río)** sigue **pendiente** de firma | Añadido ventanal lateral Oeste `3,25 m` (`*U36`) y boiserie en muro Sur; eliminado `"2.8km"` |
| **04A** | Omitía reglas duras de cocina (`sonda_forense` §6) | Isla **`2,55 × 1,05 m`** (`P2` resuelto), alacena de **`4,09 m` de punta a punta**, hornos mirando al interior (`-X`, **nunca** al comedor), machón en **T** hacia el balcón | Inyectadas las 4 restricciones geométricas exactas |
| **05A, 09A, 10A** | Hardcodeaban `"2.8km wide"` y `"distant Encarnación skyline"` | **`P1` abierto** en `canon_torre_edmon.json`: *"hasta decidir, no mostrar la costa opuesta con detalle"* | Eliminados `"2.8km"` y `"Encarnación skyline"` hasta resolución de `P1` |
| **08A** | Omitía los muros bajos de ladrillo visto del portón | `SISTEMA_CONOCIMIENTO_MAESTRO` §127: portón flanqueado por **muros bajos de ladrillo visto** además de piedra mora/basalto | Añadido `"low exposed brick walls"` |
| **09A** | Omitía el paredón basal con mural del Anfiteatro | `sonda_forense` §8/§10: paredón estructural con mural multicolor mirando hacia Costanera | Inyectado en el prompt aéreo |
| **10A, 13A** | **`"dark steel shade pergola"`** / **`"dark bronze steel pergola"`** | `canon_torre_edmon.json`: pérgola **casetonada blanca**, **57 viguetas**, **5 columnas cilíndricas**, sector Este/SUM | Corregido en `10A` y `13A` a pérgola casetonada blanca de 57 viguetas y 5 columnas |
| **11A** | `"64 meters below"` al Río Paraná + omitía forma en **T** | `64,08 m` es a la **Costanera**; al **Río Paraná** son **`70,23 m`**. Piscina en **T** (`25,00 × 1,16 m` + cuenco `7,76 × 1,90 m`), desborde silencioso al ras | Corregido a `70 meters below (64 meters above Costanera)` + piscina en T al ras |
| **16A** | **`"floor-to-ceiling black aluminum windows"`** | `canon_torre_edmon.json`: **PROHIBIDO** ventanal pared a pared / piso a techo. Ventana centrada **`1,80 × 1,50 m`** con antepecho de **`0,90 m`** | Corregido a `"centered 1.80m x 1.50m two-panel sliding black aluminum window with a 0.90m solid masonry sill"` |

---

### 1.2 Alucinaciones Geográficas y Contradicciones de Datum Z

1. **Alucinación del Puente Internacional al Oeste (`SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json` línea 209):**
   - El archivo legacy afirmaba `"vista_hacia_el_oeste_suroeste": "Curva costera con el Puente Internacional San Roque González de Santa Cruz..."`.
   - **Verificación geodésica real:** Desde Torre Edmon (`-27.35351, -55.8940528`) hasta el Puente Internacional (`-27.3731, -55.8719`), el rumbo real es **Sureste (`~130°–135° SE`, ~2,6–3,1 km aguas arriba)**. Mirando al río por el eje de los balcones (`47,1° NE`), el puente queda **a la derecha (~83°–88° a la derecha)**, jamás al Oeste/WSW.
   - **Acción:** Corregido en [`SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json`](file:///c:/Proyecto%20Antigravity%20Edmon/SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json) y registrado en [`canon_torre_edmon.json`](file:///c:/Proyecto%20Antigravity%20Edmon/canon_torre_edmon.json).

2. **Mezcla Silenciosa de Dos Datums Verticales (`Z_skp_raw` vs `Z_blend_canonico_v1`):**
   - `DOSSIER_CURACION_GEMINI_4_HYDROGEN.md` y los reportes V4 usaban el origen SKP crudo (`PB = +15,38 m`, `Piso 14 = +62,38 m`, `Coronamiento = +71,35 m`).
   - `edmon_base_canonica_v1.blend` (y `canon_torre_edmon.json`) tienen un desplazamiento exacto de **`+3,32 m`** (`PB = +18,70 m`, `Piso 1 = +24,32 m`, `Piso 14 deck = +65,70 m`, `Coronamiento = +74,67 m`).
   - `vistas.yaml` mezclaba el archivo `edmon_base_canonica_v1.blend` con comentarios que citaban `z=71.35m` del datum viejo.
   - Además, `DOSSIER_CURACION_GEMINI_4_HYDROGEN.md` indicaba `Piso 10 = +46.38 m` (cálculo erróneo), cuando `15,38 + 5,62 + 9 × 3,06 = +48,54 m` (SKP raw) / `+51,86 m` (Blend canónico).
   - **Acción:** Reconciliados ambos datums explícitamente en `canon_torre_edmon.json` (`datums_verticales`) y corregidos los comentarios en `vistas.yaml`.

3. **Desfase de Nomenclatura en `DICTAMEN_Y_CATALOGO_KIMI31_PRODUCCION.md`:**
   - Ese documento (generado sin acceso a los archivos `.blend`/CAD/renders) inventó una numeración incompatible (`02A = Vista exterior oblicua`, `03A = Vista aérea general`). Queda marcado como **referencia histórica no vinculante para IDs de vistas**; rige exclusivamente el catálogo de 20 vistas (`01A`..`19A`) de `90_ejecutor_fal_ai_20_renders_edmon.py` y `Resultados imagenes y videos/`.

---

### 1.3 Bugs de Pipeline, Costos y Configuración (`90_ejecutor` & `edmon_pipeline_config.json`)

1. **Bug de Relación de Aspecto y Tarifa > 2.0 MP:**
   - `edmon_pipeline_config.json` fijaba `1792x1116` (**16:10**, distorsiona o recorta los renders **16:9** de `1920x1080`).
   - Los renders base en `Resultados imagenes y videos/` miden `1920x1080` (`2,0736 MP`), por lo que `math.ceil(2.0736) = 3 MP` facturaba **`$0.090/img` (`$1.800` total)** en lugar de los `$0.060/img` (`$1.200` total) presupuestados.
   - **Solución:** Actualizado `target_width: 1856`, `target_height: 1044` (**16:9 exacto**, `1,938 MP <= 2,0 MP`, tarifa real **`$0.060/img`**, total **`$1.200`**) e implementado `prepare_upload_image_under_2mp()` en `90_ejecutor_fal_ai_20_renders_edmon.py` (con flag `--native-res` opcional).
2. **Configuración Muerta (`load_pipeline_config()` sin usar):**
   - `edmon_pipeline_config.json` no se leía ni para `mullion_edge_blend_alpha` ni para `qa_forbidden_terms`. Ahora `PIPELINE_CONFIG` gobierna el linter de prompts y el `edge_alpha` por perfil (`0.60`, `0.65`, `0.70`).
3. **Ausencia de Semilla Determinista:**
   - `api_arguments` no enviaba `seed`. Añadido `seed = zlib.crc32(item["id"].encode("utf-8"))` para reproducibilidad total.

---

## 2. Matriz de Estrés — Compuertas Activas

| Riesgo | Ataque / Falla Potencial | Compuerta Determinista Implementada | Estado |
|---|---|---|---|
| **Reingreso de alucinaciones en prompts** | Un agente reescribe `6.0-meter`, `2.8km`, `dark steel pergola` o `floor-to-ceiling` | `validate_prompt_affirmative()` fusiona `FORBIDDEN_PROMPT_TOKENS` + `edmon_pipeline_config.json` (`qa_forbidden_terms`) y bloquea en `--dry-run` | 🟢 Blindado |
| **Salto de tarifa de $0.06 a $0.09/img** | Subir PNGs `1920x1080` (`2.074 MP`) dispara `ceil(2.074)=3 MP` | `prepare_upload_image_under_2mp()` escala proporcionalmente a `1856x1044` (`1.938 MP`, 16:9 exacto) antes de subir | 🟢 Blindado |
| **Deriva de datums Z** | Confundir `z=71.35m` con `z=74.67m` al posicionar cámaras Blender | `datums_verticales` en `canon_torre_edmon.json` documenta ambos orígenes y el offset `+3.32 m` | 🟢 Blindado |
| **Puente Internacional al Oeste** | Prompts o renders colocan el puente hacia el WSW | `orientaciones` en `canon_torre_edmon.json` + `SISTEMA_CONOCIMIENTO_MAESTRO` fijan `130°–135° SE` | 🟢 Blindado |

---

## 3. Archivos Curados en Esta Intervención

1. [`canon_torre_edmon.json`](file:///c:/Proyecto%20Antigravity%20Edmon/canon_torre_edmon.json) — Elevado a `canon_torre_edmon/2.0` con datums reconciliados, reglas de cocina/living/master y geografía del Puente verificada.
2. [`edmon_pipeline_config.json`](file:///c:/Proyecto%20Antigravity%20Edmon/edmon_pipeline_config.json) — Resolución 16:9 `1856x1044` (`<= 2.0 MP`), términos prohibidos anti-alucinación ampliados y rumbo del puente ajustado.
3. [`90_ejecutor_fal_ai_20_renders_edmon.py`](file:///c:/Proyecto%20Antigravity%20Edmon/90_ejecutor_fal_ai_20_renders_edmon.py) — Prompts curados contra el canon, lectura real de `edmon_pipeline_config.json`, escalado automático 16:9 a `<= 2.0 MP`, `seed` determinista y `edge_alpha` por perfil.
4. [`SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json`](file:///c:/Proyecto%20Antigravity%20Edmon/SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json) — Corregida la alucinación del Puente Internacional en WSW → Sureste (`130°–135°`).
5. [`vistas.yaml`](file:///c:/Proyecto%20Antigravity%20Edmon/vistas.yaml) — Aclarados los datums `z_blend=74.67m / z_skp_raw=71.35m`.

> [!NOTE]
> **Único pendiente abierto para el usuario (`P1`):** Confirmar si desea fijar explícitamente el ancho del Río Paraná frente al edificio (`~1,6 km` vs `~2,5 km`) o mantener la regla actual de horizonte abierto sin detallar la costa opuesta.
