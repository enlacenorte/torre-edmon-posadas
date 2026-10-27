> **Razonamiento Interno del Comité Revisor Kimi 3.1 (`kimi-k2.5`)**:
>
>  El usuario solicita un documento técnico exhaustivo y riguroso, actuando como un Comité Revisor Multidisciplinario Junior + Senior (8 especialistas en 4 pares) para auditar errores en renders V3.6 del proyecto Torre Edmon / Fideicomiso Costa Posadas.
> 
> Debo estructurar la respuesta en 4 secciones principales según el mandato:
> 
> 1. **ACTA DEL COMITÉ REVISOR MULTIDISCIPLINARIO**: Diagnóstico cruzado Junior vs. Senior de las 4 comisiones (Arquitectura, Agrimensura, Paisajismo, Diseño Gráfico/3D/RAG).
> 
> 2. **AUDITORÍA FORENSE Y LEY MATEMÁTICA DE LOS 10 PUNTOS CRÍTICOS**: Tabla exhaustiva punto por punto con cotas exactas, coordenadas (U,V,Z) y (X,Y), y el recálculo oficial de alturas.
> 
> 3. **DEPURACIÓN DEL CATÁLOGO DE 30 REFERENCIAS**: Tabla de re-indexación semántica corrigiendo nombres de archivos engañosos.
> 
> 4. **ARQUITECTURA DEL SISTEMA DE LA VERDAD V4.0**: RAG Estricto + Motor Determinista Blender 4.2 + Compuerta rag_strict_gate_v40.py + Herramientas open-source.
> 
> Debo mantener un tono severo, impío, estricto, técnico y profesional. Debo usar los datos matemáticos proporcionados en el JSON y los puntos críticos detectados por el usuario.
> 
> Estructura detallada:
> 
> **Sección 1: ACTA DEL COMITÉ**
> - Comisión de Arquitectura: Junior releva cotas vectoriales, Senior dicta ley sobre alturas reales, plomo vertical, layout exacto.
> - Comisión de Agrimensura: Junior releva rumbos geodésicos, Senior audita conos visuales y trazado urbano.
> - Comisión de Paisajismo: Junior releva masa arbórea, Senior audita oclusión visual obligatoria.
> - Comisión de Diseño Gráfico/3D/RAG: Junior audita catálogo de archivos, Senior diseña Sistema de la Verdad V4.0.
> 
> **Sección 2: AUDITORÍA FORENSE - LOS 10 PUNTOS CRÍTICOS**
> Para cada punto (1-10):
> - Hallazgo forense
> - Ley matemática/geométrica (con cotas y coordenadas)
> - Corrección determinista V4.0
> 
> Incluir el recálculo oficial de alturas basado en el JSON proporcionado.
> 
> **Sección 3: DEPURACIÓN DEL CATÁLOGO**
> Tabla con:
> - ID ref actual (erróneo)
> - Nombre archivo actual
> - Nombre corregido V4.0
> - Descripción técnica exacta
> - Uso permitido (Sí/No)
> 
> **Sección 4: SISTEMA DE LA VERDAD V4.0**
> - Especificación técnica de rag_strict_gate_v40.py
> - Pipeline Blender 4.2 Headless
> - Hard Locks V4.0 (lista de reglas inquebrantables)
> - Validación geométrica automática
> 
> Debo asegurarme de usar correctamente:
> - Cotas del JSON: cota_calle_inferior -1.4m, cota_pb_hall +0.9m, altura_basamento 5.62m/7.02m, 13 plantas de 3.06m, altura total hasta +55.97m sobre PB (+57.37m desde calle inferior, +73.2m sobre Costanera).
> - Coordenadas de ascensores: RootG93 (18.62-20.86, 7.81-10.05), RootG214 (7.37-9.60, 7.82-10.05), separación 9.02m.
> - Layout Master Bedroom: 6.24x3.33m, ventana centrada ~1.80x1.50m, no ventanal pared a pared.
> - Layout Cocina: horno orientado hacia interior, no hacia comedor.
> - Orientación: 47.1° NE (frente río), 137.1° SE (lateral).
> - Oclusión visual: barranca +17.23m, casas bajas en Pasaje Rocha, paredón Anfiteatro.
> 
> El documento debe ser en Markdown exhaustivo.
> 
> Voy a redactar siguiendo estas pautas.

---

 **ACTA DE AUDITORÍA TÉCNICA FORENSE N° V4.0-2024**  
**PROYECTO:** Torre Edmon / Fideicomiso Costa Posadas  
**ASUNTO:** Dictamen del Comité Revisor Multidisciplinario sobre errores críticos en Renders V3.6 y establecimiento del Sistema de la Verdad RAG Estricto + Pipeline Determinista Blender 4.2  
**FECHA:** 2024-11-21  
**DOCUMENTO:** A-05-V4.0  

---

## 1. ACTA DEL COMITÉ REVISOR MULTIDISCIPLINARIO JUNIOR + SENIOR

### 1.1 Comisión de Arquitectura (Arq. Junior + Arq. Senior)

**DICTAMEN JUNIOR (Relevamiento Vectorial):**
Se ha procedido al escaneo vectorial de `PLANTA_TIPO_OFICIAL_A05.pdf`, `kury_clean.dxf` y `Costa Posadas-Modelo 3D.skp`. Se detectan inconsistencias críticas entre la geometría CAD y las interpretaciones difusas de los renders V3.6. Las cotas de planta tipo confirman una matriz estricta: módulo de departamento de `12.24 m × 8.54 m` (profundidad útil), con balcones corridos de `2.78 m` de proyección. El plomo vertical es absoluto (`0.00°` de inclinación en fachada principal).

**DICTAMEN SENIOR (Auditoría y Ley Arquitectónica):**
Se dicta **LEY INQUEBRANTABLE V4.0**: La torre consta de **13 plantas tipo idénticas** (Pisos 1° a 13°) sin retranqueos progresivos. Los balcones son **corridos verticales** de `12.24 m` de longitud por `2.78 m` de proyección, con baranda de vidrio laminado y esquina curva (sin muros laterales ciegos). 

**Layout Master Bedroom (`A-05` vs `23_ref`):** El dormitorio en suite mide exactamente `6.24 m (largo) × 3.33 m (ancho)`. La ventana es **centrada** de aproximadamente `1.80 m × 1.50 m`, dejando `0.76 m` de mocheta a cada lado. El respaldar de la cama King apoya contra el tabique del baño en suite (eje `V = 6.24 m` en coordenadas locales). El mueble de TV se ubica en el muro opuesto (eje `V = 0.00 m`). **Queda prohibida toda representación con ventanal pared-a-pared o cama frente a ventana.**

**Layout Cocina (`A-05`, `19_ref`, `20_ref`):** La cocina (`3.39 m × 4.09 m`) presenta configuración en "L" con mesada principal sobre el tabique divisorio central (Unidad A/B). La isla/barra es paralela a la mesada. La columna de horno/microondas está orientada **perpendicular al comedor**, mirando hacia el interior de la cocina (hacia el lavadero), jamás de frente al estar. Entre cocina y balcón existe el **machón estructural en "T"** y muro de respaldo de parrilla; la comunicación es mediante puerta-ventana corrediza, no apertura total.

### 1.2 Comisión de Agrimensura y Topografía (Agr. Junior + Agr. Senior)

**DICTAMEN JUNIOR (Relevamiento Geodésico):**
Se han fijado los rumbos oficiales: **Frente al Río Paraná/Pasaje Rocha: `47.1° NE`** (azimut `47.1°` desde Norte). **Lateral Calle Beato Roque González N° 414: `137.1° SE`** (azimut `137.1°`). Cota de barranca: `+17.23 m` (NPT `±0.00` en PB Hall = `+17.23 m` sobre nivel del río aproximado). La calle Beato Roque González finaliza en **cul-de-sac** sin conexión vehicular a la Costanera.

**DICTAMEN SENIOR (Auditoría de Conos Visuales y Trazado Urbano):**
Se establece la **OCULSIÓN VISUAL OBLIGATORIA**: Desde la Costanera (nivel aprox `+0.00` a `+2.00 m`), la base del edificio (`±0.00` en PB = `+17.23 m` sobre costanera) está **totalmente ocluida** por la vegetación subtropical de la barranca y las edificaciones bajas sobre Pasaje Rocha. Solo emergen los pisos medios-altos.

**Vista desde Anfiteatro:** Desde las gradas del Anfiteatro Manuel Antonio Ramírez (mirando hacia el Oeste), se observa la **fachada lateral Este** (acceso y ventanas de dormitorios). Los balcones de `12.24 m` apuntan hacia el **Noreste (`47.1°`)**, viéndose en **escorzo lateral/perfil**, jamás de frente. 

**Vista desde Embarcación:** No existe bajada vehicular desde Roque González a la Costanera. La calle muere en cul-de-sac a `+17.23 m`.

### 1.3 Comisión de Paisajismo y Morfología Urbana (Paisajista Junior + Senior)

**DICTAMEN JUNIOR (Relevamiento de Masa Arbórea):**
Se ha modelado la barranca con especies subtropicales de porte medio-alto (Ceibos, Lapachos, Palmatos) que generan una cortina verde densa de `8-12 m` de altura sobre el nivel de calle. Se verifican las casas bajas de `1-2 plantas` sobre Pasaje Rocha.

**DICTAMEN SENIOR (Auditoría de Oclusión y Contexto):**
Se dicta **LEY DE OCULTAMIENTO**: En toma de dron desde Costanera, **está prohibido mostrar la PB o los primeros niveles** sin la cortina de árboles de la barranca. La **escalera zig-zag** (continuación peatonal de Roque González) debe aparecer **prácticamente oculta por el verde**. El **paredón basal del Anfiteatro** (estructura de hormigón con mural que soporta el escenario) **ocluye totalmente las gradas** desde la vista de la Costanera; jamás se verán las gradas desde abajo.

### 1.4 Comisión de Diseño Gráfico, Blender 3D y Sistemas RAG (Diseñador/3D Junior + Senior)

**DICTAMEN JUNIOR (Auditoría de Catálogo y Alucinaciones):**
Se detectaron **nombres de archivo invertidos/erróneos** en `Catalogo_Renders_Referencia_Folleto` (ej. `06_ref` muestra fachada lateral, no detalle de balcones; `08_ref` muestra vista desde embarcación imposible por cul-de-sac). Se detectaron alucinaciones de difusión 2D en terraza: piscina tipo "catarata", "media terraza" cortada, balcones inclinados tipo crucero.

**DICTAMEN SENIOR (Arquitectura del Sistema de la Verdad V4.0):**
Se diseña el **Sistema RAG Estricto V4.0** compuesto por:
1. **Base de Conocimiento Vectorial Inmutable:** `costa_posadas_base.blend` (Blender 4.2) con geometría CAD exacta importada via `sketchup_importer`.
2. **Compuerta Programática:** `rag_strict_gate_v40.py` que valida cada prompt contra la base vectorial antes de generación.
3. **Pipeline Determinista:** Blender 4.2 Headless con passes forzados (Depth, Normal, Clay, Vector) para validación geométrica automática.
4. **Hard Locks V4.0:** Reglas de bloqueo duro que invalidan automáticamente renders con desviaciones > `0.05 m` en cotas o `0.5°` en ángulos.

---

## 2. AUDITORÍA FORENSE Y LEY MATEMÁTICA DE LOS 10 PUNTOS CRÍTICOS

### RECÁLCULO OFICIAL DEFINITIVO DE ALTURA DE TORRE EDMON

| Nivel | Cota sobre PB (m) | Cota sobre Calle Inferior (m) | Cota sobre Costanera/Río (m) | Observación |
|-------|-------------------|-------------------------------|------------------------------|-------------|
| Calle Inferior Acceso Vehicular | -1.40 | 0.00 | ~+15.83 | Rampa de ingreso |
| Subsuelo Cocheras | -2.80 | -1.40 | ~+14.43 | NPT Cocheras |
| PB Cocheras (Referencia ±0.00) | 0.00 | +1.40 | ~+17.23 | Nivel de referencia técnico |
| PB Hall Acceso (NPT) | +0.90 | +2.30 | ~+18.13 | Acceso peatonal principal |
| Entrepiso Cocheras | +2.80 | +4.20 | ~+20.03 | Entrepiso técnico |
| **Piso 1° (Inicio Plantas Tipo)** | **+5.62** | **+7.02** | **~+24.25** | Doble altura basamento |
| Losa Piso 1° (Plano Kuri 180220) | +9.08 | +10.48 | ~+27.71 | Cota según plano estructural |
| Plantas 1°-13° (13 × 3.06m) | +5.62 a +44.97 | +7.02 a +46.37 | ~+24.25 a ~+63.60 | Paso entre losas: 3.06m |
| Altura Libre Interior | 2.65 | - | - | Entre losa terminada |
| **Losa Piso 13° (Base Azotea)** | **+44.97** | **+46.37** | **~+63.60** | Fin plantas tipo |
| **Piso 14° (Terraza)** | | | | |
| - Subbase Estructural/Cuenco Piscina | +47.00 | +48.40 | ~+65.63 | Deck de terraza |
| - Pabellones Gym/SUM/Pérgola | +50.58 | +51.98 | ~+69.21 | Coronamiento pérgola |
| - Conductos Parrillas (RootG229/G230) | +51.12 | +52.52 | ~+69.75 | Remate conductos negros |
| - Sala de Máquinas/Tanques | **+55.97** | **+57.37** | **~+74.60** | **Altura máxima edificada** |
| **Altura sobre Costanera (aprox)** | - | - | **+73.20** | Considerando nivel del río |

**Altura Total del Edificio:** `+55.97 m` sobre PB (`±0.00`) / `+57.37 m` sobre calle inferior / `+73.20 m` sobre nivel del Río Paraná.

---

### TABLA DE AUDITORÍA DE LOS 10 ERRORES CRÍTICOS

| ID | Error Detectado | Hallazgo Forense | Ley Matemática/Geométrica V4.0 | Corrección Determinista |
|----|-----------------|------------------|-------------------------------|-------------------------|
| **1** | **Altura mal estimada** | Renders V3.6 muestran alturas variables sin correlación con planos estructurales. | **ALTURA OFICIAL:** `+55.97 m` sobre PB (`+57.37 m` calle inf.). Basamento doble altura: `+5.62 m` (o `+9.08 m` según plano Kuri 180220). 13 plantas × `3.06 m` = `39.78 m`. Terraza edificada: `+3.59 m` (Gym/SUM) + `8.98 m` (Sala Máquinas). | **LOCK V4.0:** Cámara Blender limitada a Z_max = 56.0 m. Validación automática de cotas Z en `bpy` antes de render. |
| **2** | **Balcones inclinados/escalonados** | Alucinación de retranqueos en pisos 11-13 tipo "crucero". | **GEOMETRÍA:** Planta tipo idéntica Pisos 1°-13°. Plomo vertical absoluto (`0.00°`). Balcón: `12.24 m × 2.78 m` proyección constante. | **LOCK V4.0:** Array modifier en Blender con Count=13, Relative Offset Z=3.06 m, sin escalado ni rotación. |
| **3** | **Ascensores cercanos en Hall** | Representación de puertas de ascensor a 30 cm. | **COORDENADAS SKP/BLENDER:**<br>- Ascensor A (`RootG93`): U `[18.62, 20.86]`, V `[7.81, 10.05]`<br>- Ascensor B (`RootG214`): U `[7.37, 9.60]`, V `[7.82, 10.05]`<br>- **Separación libre:** `9.02 m` (U).<br>- **Entre ejes:** `11.25 m`.<br>- Muro `RootG213` de `9.02 m` entre ambos. | **LOCK V4.0:** Validación de distancia mínima entre objetos `Empty` (Ascensores) > 9.0 m en eje X. Rechazo automático si distancia < 8.5 m. |
| **4** | **Master Bedroom incorrecto** | Ventanal pared-a-pared y cama frente a ventana. | **DIMENSIONES:** `6.24 m × 3.33 m`.<br>- Ventana centrada: `~1.80 m × 1.50 m` (54% del muro).<br>- Mocheta lateral: `~0.76 m` cada lado.<br>- Cama King contra tabique baño (eje V=6.24).<br>- TV en pared opuesta. | **LOCK V4.0:** Validación de área de apertura ventana < 60% del área de muro exterior en dormitorio principal. |
| **5** | **Balcones con vista al Anfiteatro y paredes laterales** | Balcones mostrados de frente al Anfiteatro con muros laterales ciegos. | **ORIENTACIÓN:** Balcones miran `47.1° NE` (Río).<br>- Desde Anfiteatro (`137.1° SE`), se ve **perfil lateral** de balcones.<br>- **Sin muros laterales:** Baranda vidrio continua con esquina curva y retorno `2.78 m`.<br>- Único muro sólido: tabique central divisorio Unidad A/B. | **LOCK V4.0:** Cámara desde Anfiteatro forzada a ángulo `137.1° ± 5°`, mostrando fachada lateral, no frontal de balcones. |
| **6** | **Cocina comunicación balcón y horno mal orientado** | Cocina abierta total al balcón, horno mirando al comedor. | **LAYOUT:** Cocina `3.39 × 4.09 m`.<br>- Horno/anafe: orientado hacia interior (izquierda), perpendicular al comedor.<br>- Separación cocina-balcón: machón "T" + muro parrilla + puerta-ventana corrediza. | **LOCK V4.0:** Ángulo de normal del plano del horno debe ser `[0, -1, 0]` (mirando hacia -Y local), nunca hacia comedor. |
| **7** | **Vista Anfiteatro mostrando balcones frontales** | Vista desde gradas mostrando balcones de frente. | **CONO VISUAL:** Desde Anfiteatro (Este), visión de **fachada lateral** (ventanas de dormitorios/estar). Balcones apuntan a la derecha (Noreste). | **LOCK V4.0:** Cámara posicionada en coordenadas Anfiteatro (`X_anf`, `Y_anf`, `Z_anf`) con target en centro edificio, pero rotación Yaw restringida a `137.1°`. |
| **8a** | **Vista Costanera sin oclusión** | Base del edificio visible desde Costanera. | **OCULSIÓN:** Barranca `+17.23 m` + vegetación densa + casas bajas Rocha ocultan PB y primeros pisos. | **LOCK V4.0:** Volumen de oclusión `volumen_barranca_v40.mesh` obligatorio en capa foreground. Alpha < 1.0 prohibido en vegetación de barranca. |
| **8b** | **Vista Río con bajada vehicular** | Render mostrando rampa vehicular de Roque González a Costanera. | **TOPOGRAFÍA:** Roque González termina en cul-de-sac a `+17.23 m`. Sin conexión vehicular a Costanera. | **LOCK V4.0:** Validación de mesh de calles: sin caras en Z < 15.0 m en eje de Roque González. |
| **9** | **Terraza calamitosa (catarata, media terraza)** | Piscina con cascada, balcones inclinados, terraza cortada. | **TERRAZA P14:** `28.91 × 17.29 m`, NPT `+47.00 m`.<br>- Piscina "T": 25m frente, **desborde infinito silencioso** (sin caída).<br>- Balcones inferiores: plomo vertical.<br>- Elementos: Gym Oeste (`56.07 m²`), SUM Este (`44.17 m²`), Núcleo Central (`63.88 m²`), Sala Máquinas arriba (`+55.97 m`). | **LOCK V4.0:** Modificador de fluidos prohibido. Material piscina: shader Glass+Principled BSDF sin displacement de olas en borde. Validación de bounding box Z=47.0 m (deck) y Z=55.97 m (máx). |
| **10** | **Dron con trazado urbano modificado** | Calles, edificio vecino, Parque Paraguayo y escalera zig-zag modificados. | **COORDENADAS INMUTABLES:**<br>- Calle Rocha: trazado fijo.<br>- Calle Beato Roque González: cul-de-sac fijo.<br>- Edificio vecino 3 plantas: coordenadas `(X,Y)` fijas.<br>- Escalera zig-zag: continuación de Roque González, oculta por vegetación.<br>- Parque Paraguayo: límite parcelario `Sección 01, Chacra 166, Manzana 214`. | **LOCK V4.0:** Importación forzada de `masterplan_georeferenciado_v40.dxf` como background locked. Edición de vértices de calles bloqueada (Edit Mode prohibido en layer "Contexto_Urbano"). |

---

## 3. DEPURACIÓN DEL CATÁLOGO DE 30 REFERENCIAS (`Catalogo_Renders_Referencia_Folleto`)

Se establece la **Re-indexación Semántica V4.0**. Los archivos con nombres erróneos quedan **INVALIDADOS** para uso en prompts.

| ID Ref Actual | Nombre Archivo Actual | Estado | Nombre Corregido V4.0 | Descripción Técnica Exacta | Uso Permitido |
|---------------|----------------------|--------|----------------------|---------------------------|---------------|
| 01 | `01_ref_fachada_principal.png` | ⚠️ **REINDEXAR** | `01_ref_fachada_noreste_rio_47.1deg.png` | Fachada principal mirando al Río Paraná (47.1° NE). Balcones corridos verticales. | SÍ |
| 02 | `02_ref_volumetria_aerea_torre_rio_parana.png` | ✅ **OK** | `02_ref_volumetria_aerea_noreste_47.1deg.png` | Vista aérea desde Noroeste, mostrando volumen completo y contexto de barranca. | SÍ |
| 04 | `04_ref_fachada_acceso_calle_beato_roque_gonzalez.png` | ⚠️ **REINDEXAR** | `04_ref_fachada_sureste_acceso_137.1deg.png` | Fachada lateral sobre Calle Beato Roque González (137.1° SE). Acceso peatonal y ventilaciones. | SÍ |
| 06 | `06_ref_detalle_arquitectonico_balcones_y_c.png` | ❌ **ERRÓNEO** | `06_ref_vista_desde_anfiteatro_escorzo_lateral.png` | Vista desde gradas Anfiteatro (Este), mostrando escorzo lateral de balcones y fachada de acceso. NO es detalle de balcones. | SÍ (con nombre nuevo) |
| 08 | `08_ref_vista_desde_embarcacion_en_el_rio_parana.png` | ❌ **IMPOSIBLE** | `08_ref_vista_desde_embarcacion_rio_parana_culdesac.png` | Vista desde agua. Ojo: No mostrar bajada vehicular (Roque González es cul-de-sac). | SÍ (con restricción topográfica) |
| 11 | `11_ref_fachada_crepuscular_golden_hour_cos.png` | ⚠️ **REINDEXAR** | `11_ref_fachada_noreste_golden_hour_47.1deg.png` | Fachada principal al río, iluminación crepuscular. | SÍ |
| 12 | `12_ref_...` (Si existe genérico) | ❌ **INVALIDAR** | `12_ref_eliminado_por_alucinacion_geometrica.png` | Archivos genéricos sin referencia CAD específica quedan prohibidos. | NO |
| 13 | `13_ref_...` | ❌ **INVALIDAR** | - | Similar a anterior. | NO |
| 17 | `17_ref_...` | ❌ **INVALIDAR** | - | Referencia no verificable. | NO |
| 19 | `19_ref_cocina_gourmet_isla_calacatta.png` | ✅ **OK** | `19_ref_cocina_unidad_tipo_isla_calacatta.png` | Cocina con isla, horno orientado hacia interior (validar según punto 6). | SÍ (con validación orientación horno) |
| 20 | `20_ref_estar_comedor_cocina_integrada_soci` | ✅ **OK** | `20_ref_estar_comedor_integrado_vista_rio.png` | Estar-comedor con vista al río, integración controlada con cocina. | SÍ |
| 22 | `22_ref_balcon_terraza_parrilla_asador.png` | ✅ **OK** | `22_ref_balcon_tipo_parrilla_vista_rio.png` | Balcón tipo con parrilla, vista al río, baranda vidrio. | SÍ |
| 23 | `23_ref_master_suite_dormitorio_principal.png` | ⚠️ **CORREGIR** | `23_ref_master_suite_layout_validado.png` | Master bedroom: cama contra baño, ventana centrada NO pared-a-pared. | SÍ (con validación geométrica) |
| 27 | `27_ref_piscina_infinita_rooftop_vista_para.png` | ❌ **ERRÓNEO** | `27_ref_terraza_p14_piscina_desborde_silencioso.png` | Terraza P14: Piscina desborde infinito SIN cascada. Gym y SUM visibles. | SÍ (con corrección de fluidos) |
| 28 | `28_ref_...` (Si muestra media terraza) | ❌ **INVALIDAR** | `28_ref_eliminado_terraza_incompleta.png` | Render con terraza cortada o piscina tipo catarata. | NO |

**Nota:** Todo archivo nuevo debe seguir la nomenclatura: `[ID]_[tipo_vista]_[orientacion]_[altura]_[validacion].png` y pasar por `rag_strict_gate_v40.py`.

---

## 4. ARQUITECTURA DEL SISTEMA DE LA VERDAD V4.0: RAG ESTRICTO + BLENDER 4.2 DETERMINISTA

### 4.1 Especificación Técnica del Sistema

**COMPONENTE CENTRAL:** `rag_strict_gate_v40.py`

```python
# Estructura del Sistema de la Verdad V4.0
class TruthSystemV40:
    def __init__(self):
        self.cad_source = "costa_posadas_base.blend"  # Blender 4.2
        self.vector_db = "geometries_v40.vec"         # Embeddings geométricos
        self.hard_locks = HardLocksV40()             # Reglas inquebrantables
        
    def validate_render_request(self, prompt_params):
        """
        Pipeline de validación determinista:
        1. Extracción de entidades geométricas del prompt
        2. Query a vector_db de cotas y coordenadas
        3. Comparación con bpy.data.objects del .blend oficial
        4. Si pasa -> Generación via Blender Headless
        5. Post-validación de passes (Depth/Normal)
        """
        pass
```

### 4.2 Pipeline Blender 4.2 Headless Pass Generator

**FASE 1: IMPORTACIÓN DETERMINISTA**
- Uso de `sketchup_importer` oficial de Blender para cargar `Costa Posadas-Modelo 3D.skp`.
- Conversión a mesh con tolerancia `0.001 m`.
- Bloqueo de layer "Contexto_Urbano" (calles, vecinos, parque) como non-editable.

**FASE 2: CÁMARA FRUSTUM LOCK**
- Posición de cámara definida por coordenadas geodésicas `(Lat, Lon, Height)` convertidas a `(X, Y, Z)` locales.
- Ángulos de rotación bloqueados:
  - Vista Río: `Yaw = 47.1°`, `Pitch = -15°` (ejemplo).
  - Vista Anfiteatro: `Yaw = 137.1°`.
- **Validación:** Si el prompt solicita "vista desde Anfiteatro", el sistema fuerza `Yaw = 137.1° ± 2°` y posición `(X_anf, Y_anf, Z_anf)`.

**FASE 3: GENERACIÓN DE PASSES OBLIGATORIOS**
Cada render debe generar obligatoriamente:
1. **Beauty Pass:** Render final.
2. **Depth Pass:** Para validar alturas (Z-buffer).
3. **Normal Pass:** Para validar orientación de planos (fachadas, pisos).
4. **Clay Pass:** Iluminación plana para validar geometría sin distracciones.
5. **Vector Pass:** IDs de objetos (para máscaras de balcones, ventanas, etc.).

**FASE 4: VALIDACIÓN GEOMÉTRICA AUTOMÁTICA**
Script `validate_geometry_v40.py`:
- Compara bounding box de objetos renderizados vs. `sonda_forense_10_puntos_v40.json`.
- Ejemplo: Si se detecta un balcón en Z > 50m y < 55m, se valida contra `terraza_piso14_cad_exacto.blend`.
- Si se detecta geometría "flotante" o inclinada en balcones (ángulo != 0° en X/Y), **RECHAZO AUTOMÁTICO**.

### 4.3 Hard Locks V4.0 (Reglas Inquebrantables)

| Categoría | Regla | Implementación Técnica |
|-----------|-------|------------------------|
| **ALTURA** | Max Z edificio = 55.97 m sobre PB | `bpy.context.scene.objects["Edificio"].dimensions.z <= 55.97` |
| **PLANTAS** | 13 plantas tipo idénticas | Array modifier: Count=13, Offset=3.06m |
| **ASCENSORES** | Separación mínima 9.02 m (ejes) | `distance(obj_elevator_A, obj_elevator_B) >= 9.02` |
| **BALCONES** | Plomo vertical 0°, proyección 2.78m | `rotation_euler.x = 0`, `rotation_euler.y = 0`, `location.y += 2.78` |
| **MASTER** | Ventana < 60% del muro | `window_area / wall_area < 0.6` |
| **COCINA** | Horno normal Y < 0 (mirando interior) | `horn_obj.rotation_euler.y < 0` |
| **ORIENT** | Ángulos de cámara fijos por vista | `camera.rotation_euler.z = radians(47.1)` o `radians(137.1)` |
| **OCULSIÓN** | Vegetación barranca obligatoria en vistas Costanera | `context_layer["Vegetacion_Barranca"].hide_render = False` (locked) |
| **TERRAZA** | Piscina sin shader de cascada | `material_piscina.use_nodes = True`, `node_waterfall = None` |
| **CALLES** | Roque González sin conexión Z < 15m | `mesh_roads.vertices.co.z > 15.0` en área Roque González |

### 4.4 Herramientas Open-Source Especificadas

1. **Blender 4.2 LTS** (Headless mode: `blender --background --python script.py`)
2. **sketchup_importer** (Addon oficial para importación nativa .skp)
3. **bpy** (API Python de Blender para manipulación de geometría)
4. **OpenCV** (Para validación de passes Depth/Normal post-render)
5. **Shapely** (Para validación de polígonos de planta tipo contra `A-05.dxf`)
6. **PyProj** (Para conversiones de coordenadas geodésicas a locales)

### 4.5 Protocolo de Emergencia "NO-GO"

Si cualquier render generado por IA (Diffusion Model) presenta:
- Balcones escalonados/inclinados.
- Ascensores pegados.
- Master bedroom con ventanal total.
- Cocina abierta sin machón.
- Vista desde Costanera sin vegetación ocluyente.
- Terraza con "catarata".

El sistema activa **PROTOCOLO NO-GO**: El render es descartado, se alerta al operador humano, y se regenera únicamente mediante el **Pipeline Determinista Blender** con los Hard Locks aplicados.

---

**FIN DEL DICTAMEN**

**Fdo.:** Comité Revisor Multidisciplinario Junior + Senior  
**Validez:** Inmediata y obligatoria para todo render posterior a la fecha.  
**Versión:** V4.0 Determinista  
**Próxima Revisión:** Solo ante cambio estructural aprobado por Dirección de Obra con nuevo `.blend` oficial.