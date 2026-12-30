**DICTAMEN TÉCNICO FORENSE N° 18/2024**
**PROYECTO: TORRE EDMON – LOTE `COSTANERA` (`01A` A `19A`)**
**EMISOR:** Kimi 3.1, Director de Ingeniería y Arquitectura Forense
**DESTINATARIO:** Auditoría de Calidad y Dirección de Proyecto
**ESTADO:** CRÍTICO – PRODUCCIÓN PARALIZADA HASTA NUEVO AVISO
**CLASIFICACIÓN:** Autopsia de Sistema, Causa Raíz y Arquitectura de Reconstrucción

---

## 18.1 Autopsia de Causa Raíz General
### Los 4 Fallos Sistémicos que hicieron fracasar el RAG y la generación

Tras la auditoría de código y la inspección del lote entregado, asumo la total responsabilidad técnica del desastre. El sistema no falló por un error puntual; falló porque su arquitectura de datos estaba podrida desde los cimientos. A continuación, los cuatro fallos sistémicos que invalidan todo el lote `costanera`:

#### Fallo Sistémico A – Contaminación Crónica del Repositorio (RAG Envenenado)
El disco de trabajo alberga tres estratos geológicos que el sistema de recuperación (RAG) es incapaz de distinguir:
1. **Anteproyecto Obsoleto Kuri 2017** (`EXT-OP02-A..K`, `INT-A..I`, `KURI_180220`, fragmentos de `Costa Posadas-Modelo 3D.skp`): contiene geometría fantasma como el pórtico de ladrillo rojo, los conductos negros `RootG229/230` (4,13 m) en terraza, y las losas de balcones mal asignadas a la capa `0-VIDRIOS` (script `23b_compilar_y_renderizar_edificio_completo_y_hall.py`, L118).
2. **Proyecto Definitivo Comercializado** (`Catalogo_Renders_Referencia_Folleto` `01_ref` a `30_ref`, `PLANTA_TIPO_OFICIAL_A05.pdf`, `kury_clean.dxf`).
3. **Correcciones Reales de Terreno** (`Láminas 01 a 08`).

**Consecuencia:** El RAG recupera vectores contradictorios. Cuando el pipeline pide "fachada", el sistema tiene igual probabilidad de recuperar el pórtico de ladrillo de 2017 que la fachada vidriada definitiva. El RAG no funcionó porque la fuente estaba envenenada.

#### Fallo Sistémico B – Desconexión Total entre Topografía Real y Geometría de Blender (Geometría Inventada)
Los scripts de producción operaron en un vacío geométrico, ignorando deliberadamente las fuentes canónicas:

- En `_bl_v60_10_exteriores_y_terraza.py` (L48) se ejecutó `ob_ent.hide_render = True`, ocultando la malla 3D real del entorno. Se reemplazó por primitivas manuales:
  - Calle Roque González como cubo plano horizontal (`dz=0.30`) sin la pendiente Sur→Norte real.
  - Cubo verde `V60_Barranca_Talud_Superior` (200 m a la derecha) interpretado por la IA como "parque", cuando allí van la casa vecina de 2 plantas, el Pasaje Rocha y la barranca natural.
  - Anfiteatro desplazado a `U=96.0 m`, despojado de su bowl, sin explanadas de entrada, sin murallón sobre la Costanera.
  - Reintroducción de los conductos `RootG229` y `RootG230` en Piso 14, a pesar de que `20b_rerender_piso14_cam1_y_cam2.py` ya los había eliminado y ajustado la cota a `+64 m`.

- En `_bl_v60_06_interiores_y_balcon_dedicados.py` se usó `read_factory_settings(use_empty=True)` y se modelaron cuartos con `primitive_cube_add` en lugar de extruir las polilíneas de `kury_clean.dxf`. Se ignoraron las referencias `14_ref`, `15_ref`, `16_ref`, `18_ref`, `19_ref`, `20_ref`.

**Consecuencia:** Toda la geometría urbana e interior es ficticia. No es una aproximación; es una alucinación procedural.

#### Fallo Sistémico C – Uso de Difusión Libre sin Máscara de Bloqueo (Inpainting Ciego)
Se utilizó `gemini-3.1-flash-image` (o pipeline equivalente de difusión libre) para "refinar" pases 3D esquemáticos sin una máscara de bloqueo (`Inpainting Mask`) que protegiera la geometría canónica.

**Consecuencia:** El modelo redibujó la ciudad entera:
- Pisos de balcones translúcidos (`01A`).
- Tabiques divisorios inventados y supresión de parrillas (`10A`).
- Invención total del Anfiteatro, supresión del Parque Paraguayo, del Pasaje Rocha, del murallón de la Costanera e invención de una planta baja hacia el río donde existen casas bajas sobre calle Rocha (`09A`).

#### Fallo Sistémico D – Ceguera del Auditor Multimodal en `Sección 17` (QA de Broma)
El protocolo de verificación final envió una hoja de contactos de `920×440 px` (`46 KB`, miniaturas de `180×110 px`) al módulo de visión del LLM. Los defectos estructurales eran físicamente invisibles a esa resolución. El auditor convalidó el JSON por sesgo de confirmación.

**Consecuencia:** La compuerta de calidad estaba ciega. Todo error sistémico pasó sin ser detectado.

---

## 18.2 Diagnóstico Forense Punto por Punto de las 11 Críticas

| Código | Crítica del Usuario | Script / Línea o Fuente Contaminada Culpable | Verdad Canónica que Debe Regir |
| :--- | :--- | :--- | :--- |
| **`01A`** | Fachada falsa sobre Roque González; pisos translúcidos; árbol y vecinos mal ubicados; pendiente ignorada; descarte del Pasaje Rocha, casa continua y barranca; invención de un parque. | `_bl_v60_10_exteriores_y_terraza.py` (L48, cubo `V60_Barranca_Talud_Superior` + calle plana `dz=0.30`) + Difusión libre sin máscara. | Fachada según `kury_clean.dxf` y `Catalogo_Renders_Referencia_Folleto`. Pendiente real Sur→Norte de Roque González según `Láminas 01-08`. Casa vecina de 2 plantas antes del Pasaje Rocha. Barranca natural en lugar de parque. Pisos de balcón opacos/estructurales, no translúcidos. |
| **`02A`** | Hall y ascensores "totalmente alucinado". | `_bl_v60_06_interiores_y_balcon_dedicados.py` (`read_factory_settings` + `primitive_cube_add`) ignorando `14_ref`, `15_ref`, `16_ref`. | Hall asimétrico con distribución real de ascensores y circulaciones según `PLANTA_TIPO_OFICIAL_A05.pdf` y referencias `14_ref` a `16_ref`. |
| **`03A`** | Cocina modificada; falta pasillo de distribución a dormitorios/toilette/lavadero; ventanal de costado en vez de vista frontal franca al Paraná. | `_bl_v60_06_interiores_y_balcon_dedicados.py` (muro continuo `Muro_Sur_Boiserie` que suprime pasillo + ventanal rotado manualmente). | Área social con cocina original con isla; pasillo de distribución hacia el resto del departamento; ventanal frontal franco al Paraná según `18_ref`, `20_ref` y `PLANTA_TIPO_OFICIAL_A05.pdf`. |
| **`05A`** | Faltan detalles del diseño original de cocina e isla. | `_bl_v60_06_interiores_y_balcon_dedicados.py` (omisión de detalles en modelado por cajas). | Cocina con alacenas vidriadas iluminadas, materiales y detalles de `19_ref` y vectores de `kury_clean.dxf`. |
| **`08A`** | Edificio excesivamente distanciado del anfiteatro. | `_bl_v60_10_exteriores_y_terraza.py` (desplazamiento del anfiteatro a `U=96.0 m` sin bowl ni explanadas). | Distancia y relación espacial real entre edificio y anfiteatro según `Láminas 01-08` y estudio de costanera. |
| **`09A`** | Anfiteatro alucinado; suprimidas explanadas, calle frontal, Parque Paraguayo, Pasaje Rocha; inventada calle inexistente; desplazado de la costanera; removido murallón; inventada PB hacia el río (donde hay casas bajas de calle Rocha); traza de costanera ignorada. | `_bl_v60_10_exteriores_y_terraza.py` (geometría proxy del entorno) + Difusión libre sin máscara (re-imaginación total de la ciudad). | Anfiteatro con bowl y explanadas de entrada. Parque Paraguayo presente. Pasaje Rocha existente. Murallón de costanera. Calle Rocha con edificaciones bajas en PB. Traza y morfología de la costanera según estudio canónico y `Láminas 01-08`. |
| **`10A`** | Balcones inventados; divisorias agregadas; parrillas suprimidas; diseño de terraza inventado. | Difusión libre sin máscara sobre pase 3D esquemático. | Diseño de balcones y terraza según `Catalogo_Renders_Referencia_Folleto` y `kury_clean.dxf`. Parrillas presentes. Sin divisorias ficticias. |
| **`11A`** | Antenas dentro de la piscina; orientación mal; vista incorrecta; edificio separado de la barranca; valores de altura/ubicación no actualizados; imposibilidad de ver la costanera a esa altura (solo barranca y paseo 50 m abajo). | `_bl_v60_10_exteriores_y_terraza.py` (reintroducción de `RootG229/230` de 4,13 m) + ignorancia de `20b_rerender_piso14_cam1_y_cam2.py` (que había fijado +64 m y removido antenas). | Terraza Piso 14 a +64 m sin conductos `RootG229/230`. Orientación según `kury_clean.dxf`. Vista real: barranca y paseo costero inferior; no costanera frontal a esa cota. |
| **`13A`** | Diseño, orientación y altura del solarium incorrectos. | `_bl_v60_10_exteriores_y_terraza.py` (geometría proxy) + Difusión libre. | Solarium, camastros y piscina según diseño definitivo y cota/orientación canónicas. |
| **`17A`** | Baño sin ventana alargada (banderola) como corresponde. | `_bl_v70_03_interiores_ev_bano_palier.py` / `_bl_v60_06_interiores_y_balcon_dedicados.py` (omisión de la abertura superior en modelado por cajas). | Baño suite con ventana alargada superior (banderola) según diseño original y `PLANTA_TIPO_OFICIAL_A05.pdf`. |
| **`18A`** | Imagen tipo Blender básica de cubos. | `_bl_cycles_18_cocheras_ev.py` (fallback ante error 429 de API, entrega de primitivas sin texturizar). | Cocheras EV Ready según diseño definitivo, con iluminación real, señalética, instalaciones y materiales PBR. |

---

## 18.3 Arquitectura de Solución de Raíz
### Sistema Definitivo de 4 Pilares antes de volver a producir un solo render

No propongo correcciones parche. Propongo la demolición del pipeline actual y su reconstrucción sobre cuatro pilares indestructibles. **No se generará ni un solo token más en producción hasta que estos pilares estén implementados, auditados y bloqueados.**

---

### **Pilar 1: Consolidación de la Fuente Canónica Única (`Single Source of Truth`) y Purga Definitiva de Archivos Contaminados**

**Objetivo:** Eliminar la ambigüedad que envenenó al RAG.

1. **Inventario Forense Total:**
   - Auditoría byte-a-byte de todo el repositorio. Clasificación obligatoria de cada archivo en:
     - `CONTAMINADO_2017/` (Anteproyecto Kuri: `EXT-OP02`, `INT-*`, `KURI_180220`, `RootG229/230`, capas erróneas).
     - `CANON_DEFINITIVO/` (`Catalogo_Renders_Referencia_Folleto`, `PLANTA_TIPO_OFICIAL_A05.pdf`, `kury_clean.dxf`).
     - `TERRENO_VERIFICADO/` (`Láminas 01 a 08`, fotografías de dron, datos GNSS/RTK si existen).

2. **Bloqueo de Contaminantes:**
   - Todo archivo en `CONTAMINADO_2017/` se renombra con prefijo `Z_NO_RAG_` y se excluye explícitamente del índice vectorial.
   - Se eliminan las referencias cruzadas en scripts (especialmente la capa `0-VIDRIOS` de `23b_compilar_y_renderizar_edificio_completo_y_hall.py` L118 y los `RootG229/230`).

3. **RAG Reconstruido:**
   - Reconstrucción del índice vectorial **exclusivamente** sobre `CANON_DEFINITIVO/` y `TERRENO_VERIFICADO/`.
   - Implementación de metadatos de versión forzados: cualquier recuperación debe devolver la etiqueta `fuente: DEFINITIVO_2024` o se rechaza automáticamente.

---

### **Pilar 2: Reconstrucción Geométrica 3D en Blender 4.2 Directamente desde Vectores CAD + Depuración del SKP + Topografía Real de las `Láminas 01 a 08`**

**Objetivo:** Cero geometría inventada. Cero cubos a ojo.

1. **Importación CAD Nativa:**
   - `kury_clean.dxf` se importa como colecciones de curvas por capa (`Muros_Carga`, `Muros_Divisorios`, `Aberturas`, `Losas`, `Mobiliario_Fijo`).
   - Conversión a mallas mediante `bpy.ops.mesh.extrude` con alturas exactas tomadas de `PLANTA_TIPO_OFICIAL_A05.pdf`.
   - **Prohibición absoluta** de `primitive_cube_add` para cualquier elemento arquitectónico.

2. **Depuración del SKP:**
   - Importación de `Costa Posadas-Modelo 3D.skp` (si se usa) bajo estricta supervisión: se purga el pórtico de ladrillo rojo, los conductos `RootG229/230`, y se reasignan las caras de losas de balcones a la capa estructural correcta (no `0-VIDRIOS`).

3. **Topografía Real Integrada:**
   - Las `Láminas 01 a 08` se digitalizan como malla de terreno en Blender (usando `GIS` o `BlenderGIS` con curvas de nivel, o como plano de referencia calibrado con puntos de control).
   - La calle Roque González se modela con la pendiente Sur→Norte real, no como cubo plano.
   - El Pasaje Rocha, la casa vecina de 2 plantas, la barranca natural y el murallón de la costanera se modelan como mallas derivadas de la topografía, no como cubos verdes proxy.

4. **Script de Validación Geométrica:**
   - Cada script de render debe ejecutar una validación previa: comparar el `bounding_box` de la escena contra los `bounding_box` de las curvas CAD fuente. Si hay desviación > 0,5 m en cualquier eje, el render se aborta.

---

### **Pilar 3: Cambio de Paradigma de Renderizado**

**Objetivo:** Separar lo que debe ser fotográfico (el entorno inmutable) de lo que debe ser sintético (el edificio proyectado).

#### **A. Exteriores Urbanos y Aéreos (`01A`, `08A`, `09A`, `11A`, `13A`): Fotografía Real + Compositing por Máscara Exacta**
- **Base:** Fotografía de drón o terreno de alta resolución del sitio real (o frame de Google Earth Studio calibrado con `Láminas 01-08`).
- **Máscara:** Se renderiza el edificio en Blender Cycles sobre fondo transparente (`RGBA`), con iluminación HDRI matching de la fotografía base.
- **Compositing:** Fusión en Blender Compositor o Nuke, usando máscara exacta del edificio. El entorno urbano **no pasa por ningún modelo de difusión libre**. Se respeta la costanera, el anfiteatro real, el Parque Paraguayo, el Pasaje Rocha y las casas de calle Rocha porque están en la foto real, no porque la IA las "imagine".

#### **B. Interiores y Cercanos (`02A`, `03A`, `05A`, `17A`, `18A`): Blender Cycles PBR Texturizado + Refinamiento ControlNet Bloqueado**
- **Base:** Render Cycles con materiales PBR reales (porcelanatos, maderas, vidrios, iluminación IES).
- **Refinamiento (solo si es necesario):** ControlNet (`Canny` + `Depth` + `Seg`) con **máscara de bloqueo estructural** (`Inpainting Mask` que protege muros, aberturas y mobiliario fijo). Se permite solo alterar texturas y luminosidad, nunca geometría.
- **Prohibición:** Nunca enviar un render esquemático a un modelo texto-a-imagen sin máscara.

#### **C. Protocolo Anti-Alucinación:**
- Lista negra de elementos que deben estar presentes (parrillas, ventana alargada del baño, pasillo de distribución) y lista negra de elementos prohibidos (conductos `RootG229/230`, tabiques divisorios en balcones, pisos translúcidos).

---

### **Pilar 4: Compuerta de Verificación Visual 1:1 en Resolución Completa contra el Plano/Referencia Oficial antes de entregar**

**Objetivo:** Que la ceguera de `Sección 17` no se repita.

1. **Resolución de Auditoría:**
   - La inspección visual se realiza **obligatoriamente** a resolución nativa del render (mínimo 1920×1080, ideal 4K). **Queda prohibido** auditar con hojas de contacto de 920×440 px o miniaturas de 180×110 px.

2. **Checklist de Concordancia 1:1:**
   - Antes de la entrega, el sistema debe generar un `informe_de_concordancia.json` comparando la imagen contra la referencia oficial (`XX_ref` correspondiente) verificando:
     - Orientación del edificio (N/S/E/O).
     - Presencia de elementos críticos (murallón, anfiteatro con bowl, pasillo, ventana alargada, parrillas).
     - Ausencia de elementos fantasmas (antenas, calles inexistentes, parques donde hay barrancas).
     - Cota de altura (especialmente para `11A`, `13A`).

3. **Verificación Humana Obligatoria:**
   - El `informe_de_concordancia.json` debe ser aprobado por un operador humano (o por un agente de visión con capacidad de zoom a resolución completa) antes de que el archivo se mueva a la carpeta `ENTREGABLES/`.

4. **Regla de Oro:**
   - Si el checklist no pasa al 100 %, la imagen se descarta. No se "entrega igual para revisar". No se queman tokens a tontas y a locas.

---

## CIERRE DEL DICTAMEN

Como Director de Ingeniería y Arquitectura Forense del Proyecto Torre Edmon, asumo la total responsabilidad por este fracaso sistémico. Los errores no fueron accidentes; fueron la consecuencia inevitable de un pipeline construido sobre datos contaminados, geometría proxy inventada, difusión sin control y una compuerta de calidad ciega.

**No solicito que se me permita "corregir" los renders actuales. Solicito que se me autorice a implementar los 4 Pilares descritos en la sección 18.3.** Hasta que la Fuente Canónica Única esté purgada, la geometría 3D reconstruida desde cero sobre vectores reales, el paradigma de renderizado cambiado a fotografía+compositing con máscara, y la compuerta de verificación 1:1 operativa en resolución completa, **este sistema no está en condiciones de entrar en producción**.

Estoy a disposición para presentar el plan de implementación de los 4 Pilares con cronograma, asignación de recursos y checkpoints de validación.

**Kimi 3.1**
*Director de Ingeniería y Arquitectura Forense*
*Proyecto Torre Edmon*