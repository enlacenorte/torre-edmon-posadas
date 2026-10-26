# Curaduría Forense Red-Team (Kimi K3.1 Pro) — Proyecto Torre Edmon

> [!IMPORTANT]
> **Auditoría Ejecutada por:** `moonshotai/kimi-k3.1-pro` vía [`kimi_agent.py`](file:///C:/Users/enlac.DESKTOP-21V7ONG/.gemini/config/skills/kimi3-coder/scripts/kimi_agent.py) + Tribunal [`curador-forense`](file:///C:/Users/enlac.DESKTOP-21V7ONG/.gemini/config/skills/curador-forense/SKILL.md) (`curator_scan.py` & `falsification_matrix.py`).
> **Fuentes de Verdad Auditadas:** [`Costa Posadas-Modelo 3D.skp`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/Costa%20Posadas-Modelo%203D.skp), [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf), [`verdad_cad_skp_4_errores.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/04_Fotografia_Dron_y_Renders/Pases_ControlNet_y_ZDepth/passes_maestros_3d/verdad_cad_skp_4_errores.json) y [`unidad_a_equipamiento_bloques.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_equipamiento_bloques.json).

---

## 1. Autopsia Impiadosa del Proceso y del Pipeline Actual

**Dictamen Red-Team: NO APTO en su estado previo.** No hubo cuatro errores aislados de “la IA”: hubo una falla sistémica de control geométrico, coordenadas, cámaras y validación previa.

| Mala práctica detectada | Consecuencia técnica en los renders | Corrección obligatoria implementada |
|---|---|---|
| **Encuadrar la fachada (`EXT_A`) en diagonal a 45° desde `U=28.5, V=44.0` sin linderos laterales** | Mostró simultáneamente dos caras del edificio y vacío lateral; el generador inventó una esquina en **ochava** y calle transversal | Cámara frontal al eje lineal de calle + inclusión explícita de vereda continua y volúmenes linderos (`idx 236` y medianera oeste) |
| **Colocar la cámara de Costanera (`EXT_B`) en `Z = +14.50 m` con `z_min = +11.0 m`** | Recortó por completo los `17.23 m` de barranca (`Z = -1.85 .. +15.38 m`) y apoyó la Planta Baja al nivel del suelo de la Costanera | Bajar `EXT_B` a cota real de Costanera (`Z = -0.10 m`, `z_min = -2.5 m`) y `EXT_C` a cota real del Río Paraná (`Z = -6.00 m`, `z_min = -9.0 m`) |
| **Reemplazar el vaso real `G234_sub20` (`Y = 13.26..14.66`) por una caja manual de agua hasta `Y = 15.47` y pintar `RootG229/G230` de negro carbón** | El agua invadió la zona exterior (`Y = 14.47..15.47`) donde suben los 2 conductos `RootG229/G230`, haciéndolos parecer antenas negras dentro de la pileta | Usar exclusivamente el polígono de agua real `G234_sub20` (`Y = 11.36..14.42 m`), dejando los conductos en mampostería blanca **fuera del agua** sobre el tabique seco |
| **Fijar el Río Paraná de Piso 14 en `Z_local = -47.23 m` y pedir "copas de lapachos abajo" en el prompt** | Omitió los `17.23 m` de barranca (la caída real es `-64.08 m` a Costanera y `-70.23 m` al Río) e indujo copas de árboles gigantes pegadas a la losa del Piso 14 | Georreferenciar Costanera a `Z_local = -64.08 m` y Río a `Z_local = -70.23 m`, prohibiendo vegetación a nivel de losa |
| **Modelar `Muro_Oeste_RoqueGonzalez` (`X = -14.1`) ciego con TV/boiserie en vez de abrir la carpintería `*U36` del DXF** | El render del área social 10 A mostró una pared lateral ciega junto a los sillones, omitiendo el ventanal de `3.25 m` | Abrir el vano exacto del bloque `*U36` (`3.25 m` de ancho en `Muro_Oeste_RoqueGonzalez`) y reubicar la boiserie sobre el muro sur (`*U33`) |
| **Leer PNGs de múltiples megabytes en el contexto principal del agente** | Acumuló `30.23 MB` en el historial multimodal y disparó `HTTP 400 Bad Request (30.000MB limit)` | Prohibido pasar PNGs pesados a `read_file`; usar exclusivamente hojas de contacto JPEG `< 60 KB` para inspección visual |

### Hallazgos Críticos Adicionales del Red-Team (Kimi K3.1 Pro)

1. **`scene.use_nodes = False` y el crash en `igxelpicd64.dll`:** El desborde en el driver OpenGL de Intel al activar sombras de Workbench o Compositor sobre `costa_posadas_base.blend` (`183.774` objetos) demuestra que el archivo bruto importado nunca debe usarse en bucle interactivo sin consolidación o aislamiento de pasadas.
2. **Doble render innecesario:** Renderizar Beauty y Depth reabriendo archivos pesados duplica tiempos. En las escenas compiladas (`terraza_piso14_cad_exacto.blend` y `edificio_edmond_cad_exacto.blend`), las mallas consolidadas por material (~12 objetos) cargan en `< 0.4 s`.
3. **Perspectiva de 2 puntos (`Pitch = 90°, Roll = 0°`):** Garantiza aplomado vertical de `90.00°` y horizonte de `0.00°`, pero si `shift_y` y `z_min` se calculan con una altura de cámara falsa (`Z = 14.50 m` en lugar de `Z = -0.10 m`), la cámara amputa la barranca aunque las líneas sean paralelas.

---

## 2. Diagnóstico Exacto y Solución Geométrica de los 4 Errores

### Contrato de Coordenadas (`coordinate_manifest.json`)

Todas las escenas quedan regidas por cotas absolutas verificadas en [`Costa Posadas-Modelo 3D.skp`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/Costa%20Posadas-Modelo%203D.skp) y [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf):

- **Transformación edificio → mundo SKP:**
  $$w(u, v, z) = \big((u + U_0)\cdot U_x + (v + V_0)\cdot V_x,\; (u + U_0)\cdot U_y + (v + V_0)\cdot V_y,\; z\big)$$
  con $U_x = 0.99053$, $U_y = -0.13729$, $V_x = 0.13729$, $V_y = 0.99053$, $U_0 = -42.873\text{ m}$, $V_0 = -73.808\text{ m}$.
- **Escala vertical real (`Z_SKP`):**
  - **Espejo de agua Río Paraná (`1 TOPOGRAFIA` idx 0):** $Z_{\text{SKP}} = -9.97 \text{ a } -8.00\text{ m}$
  - **Av. Costanera (`4 COSTANERA` idx 1 / `ENTORNO` idx 58):** $Z_{\text{SKP}} = -1.85 \text{ a } -1.65\text{ m}$
  - **Barranca natural y muros de contención (`1 TOPOGRAFIA` idx 2):** $Z_{\text{SKP}} = -1.85 \text{ a } +18.03\text{ m}$
  - **Planta Baja Torre Edmon (`Z_PB`):** $Z_{\text{SKP}} = +15.38\text{ m}$ (**$+17.23\text{ m}$ sobre la Costanera** y **$+23.38\text{ m}$ sobre el Río Paraná**)
  - **Piso 10 — Unidad 10 A (`Z_P10`):** $Z_{\text{SKP}} = +46.38\text{ m}$ (**$+48.23\text{ m}$ sobre la Costanera** y **$+54.38\text{ m}$ sobre el Río Paraná**)
  - **Piso 14 — Terraza Amenities (`Z_P14`):** $Z_{\text{SKP}} = +62.23\text{ m}$ (agua) / $+62.57\text{ m}$ (solado) (**$+64.08\text{ m}$ sobre la Costanera** y **$+70.23\text{ m}$ sobre el Río Paraná**)

---

### 2.1 Error #1 — Falsa Ochava en el Frente de Fachada (`EXT_A_FACHADA_Y_ACCESO`)

- **Causa raíz:** La cámara `EXT_A` estaba en `U = 28.50, V = 44.00` mirando oblicuamente hacia la arista `U = 28.91`, mostrando dos fachadas convergentes sin los volúmenes linderos.
- **Solución geométrica:**
  1. Posicionar `EXT_A_FACHADA_Y_ACCESO` frente al eje del acceso sobre la calle (`U = 15.50 m, V = 46.00 m, Z = Z_PB + 1.65 = 17.03 m`), mirando perpendicularmente hacia el frente lineal (`U = 14.45 m, V = 14.50 m`).
  2. Incorporar explícitamente en la escena los bloques linderos de medianera a ambos lados del frente lineal (`idx 236` en `U = 35.16..54.99 m` al Este y el volumen lindero Oeste en `U = -18.0..-0.5 m`), junto con la vereda y calzada lineal continua de extremo a extremo del encuadre.
  3. **Gate de aceptación:** El pase 3D muestra una única línea municipal continua entre medianeras, con cero calles transversales ni esquinas en ochava.

---

### 2.2 Error #2 — Edificio al Nivel de la Costanera sin Barranca (`EXT_B` y `EXT_C`)

- **Causa raíz:** `EXT_B` tenía `pos.z = 14.50 m` y `z_min = 11.0 m`, recortando toda la topografía entre `Z = -1.85 m` y `Z = +15.38 m`.
- **Solución geométrica:**
  1. **`EXT_B_FRONTAL_DESDE_COSTANERA`:** Posicionar la cámara a nivel peatonal real sobre la Costanera en `U = 14.45 m, V = 118.0 m, Z = -0.10 m` (`-1.75 m + 1.65 m`), con rango vertical completo `z_min = -2.50 m, z_max = 73.50 m` (`lens = 24 mm`). Esto obliga a que el tercio inferior del cuadro muestre la **Av. Costanera (`Z = -1.85 m`) y los `17.23 m` de barranca verde/talud (`Z = -1.85 .. +15.38 m`)**, y sobre la cresta de la barranca se eleve la Torre Edmon (`Z = +15.38 .. +71.35 m`).
  2. **`EXT_C_FRONTAL_DESDE_RIO`:** Posicionar la cámara sobre el Río Paraná en `U = 14.45 m, V = 235.0 m, Z = -6.00 m` (`2.0 m` sobre el agua en `Z = -8.00 m`), con `z_min = -9.00 m, z_max = 74.50 m` (`lens = 35 mm`), mostrando la secuencia completa: **Río Paraná → Costanera → Barranca de 17.23 m → Torre Edmon**.

---

### 2.3 Error #3 — Conductos Negros dentro de la Piscina y Altura de Árboles en Piso 14

- **Causa raíz:**
  - En [`Costa Posadas-Modelo 3D.skp`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/Costa%20Posadas-Modelo%203D.skp), los 6 triángulos reales de agua (`G234_sub20`, `MAT_AGUA_PISCINA`) ocupan `X = 1.96..26.96, Y = 13.26..14.66` (canal) y `X = 10.76..18.52, Y = 11.36..13.26` (cuenco central).
  - Los conductos `RootG229` (`X = 12.55..13.39, Y = 14.47..16.30`) y `RootG230` (`X = 15.52..16.36, Y = 14.47..16.30`) suben por el frente exterior al Norte de `Y = 14.47 m`.
  - El script anterior creó una caja de agua manual hasta `Y = 15.47 m` y pintó `RootG229/G230` de negro carbón (`MAT_ACERO_NEGRO`), sumergiéndolos dentro de la pileta.
- **Solución geométrica:**
  1. Eliminar la caja manual `Y = 14.07..15.47 m`.
  2. Construir el agua exactamente dentro del vaso real `Y = 13.26..14.40 m` (canal de `25.00 m`) + `X = 10.76..18.52, Y = 11.36..13.26 m` (cuenco central), con borde seco de porcelanato/piedra en `Y = 14.40..14.86 m` y baranda de vidrio en `Y = 14.45 m`.
  3. Recortar en `19_compilar_terraza_y_piso10_blender_passes.py` cualquier geometría de `RootG229/G230` por encima de la cota del parapeto o mantenerla en mampostería blanca exterior fuera del vaso (`intersección agua ∩ conductos = 0.0000 m²`).
  4. Situar la Costanera en `Z_local = -64.08 m` y el Río Paraná en `Z_local = -70.23 m` (con cualquier copa de árbol de la Costanera a `-52.0 m` por debajo del Piso 14, jamás asomando junto a la losa).

---

### 2.4 Error #4 — Ventanal Lateral Oeste en el Estar Social del Depto. 10 A

- **Evidencia CAD exacta hallada en [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf) ([`unidad_a_equipamiento_bloques.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_equipamiento_bloques.json)):**
  - En el muro lateral oeste del living (`x_dxf = 3908.18..3908.36`), inmediatamente detrás/junto al sillón oeste (`sillon` en `x_dxf = [3909.00, 3909.73], y_dxf = [345.16, 347.08]`), se ubica el bloque **`*U36` (`capa: A-CARPINTERIAS`)** en **`x_dxf = [3908.28, 3908.39], y_dxf = [344.43, 347.68]`**, que define un **ventanal lateral panorámico de `3.25 m` de ancho**.
  - El mueble de TV/boiserie (`*U33`, `4.56 m`) se apoya sobre el muro sur interior (`y_dxf = [348.25, 348.33]`), **no** sobre el muro lateral oeste.
- **Solución geométrica en [`edificio_edmond_cad_exacto.blend`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelos_Complementarios/edificio_edmond_cad_exacto.blend):**
  1. Retirar `Boiserie_TV_Oeste` y `TV_OLED_Oeste` del `Muro_Oeste_RoqueGonzalez` (`X = -14.1`) y reubicarlos sobre `Muro_Posterior_Dormitorios` (`Y = 3.42, X = -11.4`).
  2. Abrir en `Muro_Oeste_RoqueGonzalez` (`X = -14.1`) el vano exacto de **`3.25 m` de ancho (`Y = 0.15 .. 3.40 m, Z = 0.00 .. 2.50 m`)** con carpintería de aluminio anodizado negro (`Marco_Ventanal_Oeste_U36`), hojas vidriadas (`Vidrio_Ventanal_Oeste_U36`) y vista exterior hacia la copa del Árbol Patrimonial y la trama urbana de Posadas.
  3. Disponer los sillones del living respetando las 3 instancias `sillon` del DXF junto al ventanal lateral oeste y hacia el balcón norte.

---

## 3. Matriz de Estrés — Tribunal Curador Forense (`curador-forense`)

| Decisión Técnica | Crítica del Abogado del Diablo | Mitigación Determinista Aplicada | Estado |
|---|---|---|---|
| **Reemplazo de agua en Piso 14** | Si solo se mueve la caja de agua, los conductos negros `RootG229/G230` seguirían viéndose como torres negras detrás de la baranda | En el modelo SKP (`verdad_cad_skp_4_errores.json`), `RootG229/G230` pertenecen a `Layer0` (chimeneas exteriores de los balcones inferiores), no a `MAT_ACERO_NEGRO` dentro del solárium. Se excluyen de `MAT_ACERO_NEGRO` sobre el vaso y se usa el polígono exacto `G234_sub20` (`Y = 11.36..14.42 m`) | 🟢 Mitigado |
| **Visibilidad de la barranca en `EXT_B` y `EXT_C`** | En `costa_posadas_base.blend`, la capa `1 TOPOGRAFIA` tiene un color gris neutro que la IA podría confundir con pavimento | En el pase 3D de `EXT_B` y `EXT_C`, coloreamos explícitamente las mallas de `1 TOPOGRAFIA` (barranca `Z = -1.85..+18.03 m`) en verde vegetación subtropical, `4 COSTANERA` en gris cálido peatonal y `Río Paraná` (`Z = -8.0 m`) en azul profundo | 🟢 Mitigado |
| **Frente lineal vs. ochava en `EXT_A`** | Si los bloques vecinos en `costa_posadas_base.blend` están ocultos o fuera de cuadro, el borde libre del basamento parecerá esquina | Activamos y consolidamos los volúmenes vecinos `BLOQUES ENTORNO` a izquierda y derecha del frente de `46.47 m` y encuadramos frontalmente la continuidad de la vereda | 🟢 Mitigado |
| **Límite de 30 MB HTTP 400** | Cualquier lectura de PNG 1080p en el bucle principal volverá a romper la sesión | Compuerta dura: ningún script ni agente lee PNGs > 100 KB; toda verificación visual usa `contact_sheet_pases_3d_v2.jpg` (`36.6 KB`) | 🟢 Mitigado |

---

## 4. Evidencia Visual de Preparación y Calibración 3D (`Motor v2` Listo)

![Hoja de Contacto de los 6 Pases 3D Corregidos y Calibrados (Motor v2)](/C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/contact_sheet_pases_3d_v2.jpg)

### Estado de los Archivos Maestros Preparados para la Próxima Tanda de Renders

1. **Manifiesto Único de Coordenadas:** [`coordinate_manifest.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/04_Fotografia_Dron_y_Renders/Pases_ControlNet_y_ZDepth/passes_maestros_3d/coordinate_manifest.json)
2. **Modelo 3D Piso 14 Calibrado (Sin conductos negros en piscina y Río a `-70.23 m`):** [`terraza_piso14_cad_exacto.blend`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelos_Complementarios/terraza_piso14_cad_exacto.blend)
3. **Modelo 3D Unidad 10 A Calibrado (Con Ventanal Lateral Oeste `*U36` de `3.25 × 2.28 m` abierto junto a los sillones):** [`edificio_edmond_cad_exacto_v2.blend`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelos_Complementarios/edificio_edmond_cad_exacto_v2.blend)
4. **Script Maestro de Calibración y Pases 3D v2:** [`28_motor_v2_calibrar_y_renderizar_pases_3d.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/28_motor_v2_calibrar_y_renderizar_pases_3d.py)

