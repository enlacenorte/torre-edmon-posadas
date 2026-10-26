import os
import sys

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
import kimi_agent

OUT_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
os.makedirs(OUT_DIR, exist_ok=True)

PROMPT = """Eres el Director Técnico del Red-Team Senior de Visualización Arquitectónica, Fotogrametría con Dron y Producción Audiovisual para el proyecto **Torre Edmon (Fideicomiso Costa Posadas, Posadas, Misiones)**.

El comitente nos provee un conjunto de **6 archivos reales (4 imágenes y 2 videos aéreos de dron)** tomados desde el Río Paraná hacia la Costanera y el **Anfiteatro Manuel Antonio Ramírez**, alojados ahora en `Recursos/04_Fotografia_Dron_y_Renders/Drone_Anfiteatro_Costanera/`, para que adquieras este conocimiento, realices una interpretación y relevamiento exhaustivo (`Sección 11 — V3.5`) y dejes el sistema listo para representar imágenes y videos aéreos 100% fieles a la realidad.

### INVENTARIO FORENSE VERIFICADO DE LOS 6 ARCHIVOS DE DRON ADJUNTADOS

1. **`videoframe_10875.png` (960×540 px) y `videoframe_314.png` (960×540 px) + Video `watermarked_preview.mp4` (`13,02 s`, vuelo cenital-oblicuo ascendente en espiral suave desde el Río Paraná mirando al Sur/Suroeste)**:
   - **Orientación del Cuadro (Mirando desde el Río Paraná hacia la costa Sur)**:
     - **Abajo (Norte)**: Aguas color bronce/tierra del Río Paraná, borde costero con talud de piedra/tierra rojiza (`~1,50 m`), vereda paseo costero amplia con bancos y demarcación blanca/bicisenda, doble calzada de la **Av. Costanera** separada por boulevard central con palmeras e iluminación en altura, sendas peatonales blancas con inscripciones `PARE` a izquierda (Este) y derecha (Oeste) del anfiteatro, y vereda interna angosta contra la barranca.
     - **Centro**: El **Anfiteatro Manuel Antonio Ramírez** completo visto desde arriba:
       - **Escenario "Alcibíades Alarcón" (abajo-centro, sobre la Costanera)**: Cubierta/terraza trapezoidal de borde curvo en gris pizarra con dos volúmenes técnicos simétricos en sus extremos laterales y puente central de conexión hacia las gradas.
       - **Olla de Gradas en Abanico (`5 sectores radiales`)**: Gradas curvas de hormigón gris claro divididas por 4 escaleras radiales y coronadas arriba por pasillos pintados en azul/celeste.
       - **Coronamiento Superior Izquierdo (Este/Sureste - Parque Paraguayo)**: Explanada pavimentada en damero/bandas terracota y gris claro, canteros escalonados azules, letras blancas corpóreas `"ANFITEATRO"` mirando hacia el Parque Paraguayo y la cinta asfáltica curva del Parque Paraguayo.
       - **Coronamiento Superior Central-Derecho (Suroeste - Explanada Superior del Anfiteatro)**: El playón triangular/trapezoidal de tierra compactada/grava marrón (donde se ubicó la cámara de Street View de la Sección 10: `-27.3538357, -55.8935637`), el rectángulo de césped verde con el muro de contención de piedra mora/basalto arriba al Sur, y el **portón de salida** hacia el Oeste (derecha del cuadro) sobre la calle Beato Roque González.
     - **Sector Superior-Derecho del Cuadro (`Oeste del Anfiteatro` — coordenada normalizada `x: 0.54 a 0.78, y: 0.00 a 0.48` en `videoframe_10875.png`)**:
       - Inmediatamente a la **DERECHA (Oeste)** de la arboleda lateral derecha del Anfiteatro y de su portón de salida corre la **calle Beato Roque González** (se ve claramente un automóvil blanco circulando sobre la calzada en pendiente descendente de arriba hacia abajo, es decir, de Sur a Norte hacia la barranca).
       - Cruzando la calle Beato Roque González hacia la derecha (vereda Oeste), se identifican en secuencia de arriba hacia abajo (de Sur a Norte):
         1. **Arriba (`x: 0.56..0.66, y: 0.01..0.16`)**: El **edificio existente de 3 plantas del lindero izquierdo sur (`Parcela 17`)**, con su techo blanco rectangular y su patio posterior con una pequeña piscina celeste.
         2. **Al Centro-Derecha (`x: 0.60..0.76, y: 0.12..0.34`, justo enfrente del portón de salida de la explanada del Anfiteatro y detrás de la frondosa copa del árbol junto a la medianera)**: **EL SOLAR EXACTO DE `21,00 m` DE FRENTE DE TORRE EDMON (`Parcelas 18A y 19, Beato Roque González N° 414`)**, donde hoy se ven los techos bajos preexistentes entre la arboleda.
         3. **Más abajo hacia la barranca (`x: 0.68..0.78, y: 0.25..0.38`)**: La vivienda baja de 2 plantas del lindero norte (techos de chapa claros), el remate de la calle en el **Pasaje/Calle Rocha** sobre el borde del barranco, y a la altura de `x: 0.76, y: 0.56` la llegada inferior de la **escalera peatonal en zig-zag** frente a la senda peatonal `PARE` de la Costanera.

2. **`stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage.webm` (`14,53 s`, travelling lateral-oblicuo de dron a baja/media altura sobre el río/Costanera mirando al Sur) + `images.jpg`**:
   - Muestra en primer plano la **Av. Costanera** y la fachada posterior/basal del Anfiteatro desde el río:
     - **Muro Basal de Contención sobre la Costanera**: Pintado de punta a punta con un **vibrante mural artístico misionero multicolor** (fondo turquesa/verde selva, una gran guitarra criolla roja a la izquierda, mate, flora misionera, músicos y bailarines).
     - **Escalera Peatonal Este (a la izquierda del mural)**: Escalera de madera/metal con barandas negras que sube por el talud arbolado izquierdo hacia el Parque Paraguayo.
     - **Torre de Ascensor Panorámico (flanco izquierdo/Este del escenario)**: Esbelta **torre vertical prismática negra con franja vertical blanca** y cabina vidriada inferior junto al arranque del mural.
     - **Volumen Posterior del Escenario ("Alcibíades Alarcón")**: Cuerpo curvo de hormigón en **dos niveles de galerías/camarines pintados en gris pizarra azulado oscuro y celeste grisáceo**, sostenido por columnas metálicas negras, con un **segundo mural horizontal en tonos ocre, terracota y blanco** en su basamento intermedio.
     - **Olla de Gradas y Coronamiento Superior**: Detrás de la terraza del escenario se alzan los 5 paños de gradas gris claro con escaleras centrales y tramos pintados en verde agua/turquesa; en la cima se ven las **letras corpóreas blancas `"ANFITEATRO"` de espaldas (`ORTAETIFNA` visto desde el río)**, el muro de ladrillo/piedra mora con farolas globo blancas de la explanada superior, y a la **DERECHA (Oeste)** la densa masa arbórea de la barranca detrás de la cual se levanta **Torre Edmon**.

3. **`images (1).jpg` (Vista desde las gradas altas mirando hacia el escenario y el Río Paraná)**:
   - Muestra el interior de las gradas escalonadas (con sectores pintados en rojo terracota/ladrillo en primer plano y gris claro más abajo), la plataforma trapezoidal blanca del escenario con sus torres de iluminación en los bordes y el amplio espejo azul del **Río Paraná** de fondo.

---

### TAREA DEL RED-TEAM KIMI 3.1 PRO (Generar `Sección 11` concisa, densa y 100% completa en Markdown técnico)

1. **11.1 Relevamiento Morfológico, Cromático y Urbano del Anfiteatro y la Costanera desde el Dron**:
   - Tabla técnica con los **10 componentes reales verificados** en los videos de dron (Av. Costanera + sendas `PARE`, Mural Basal Multicolor Misiones con guitarra roja, Mural Intermedio Ocre-Terracota, Torre Negra/Blanca del Ascensor Panorámico Este, Volumen Curvo Gris Pizarra de 2 niveles detrás del Escenario, Cubierta Trapezoidal del Escenario, 5 Sectores Radiales de Gradas en Abanico, Cartel Corpóreo `"ANFITEATRO"` de espaldas al río, Explanada Superior de Tierra/Grava + Muro de Piedra Mora, y Talud Vegetado Oeste + Escalera Zig-Zag).
2. **11.2 Georreferenciación Pixel-Exacta del Solar de Torre Edmon en las Tomas Aéreas (`videoframe_10875.png` y `videoframe_314.png`)**:
   - Coordenadas normalizadas `(X, Y)` dentro de `videoframe_10875.png` y `videoframe_314.png` para:
     - El Anfiteatro (Centro),
     - La Explanada Superior y el Portón de Salida a Beato Roque González,
     - La Calle Beato Roque González en pendiente descendente Sur→Norte (a la **DERECHA / OESTE** del Anfiteatro en toda vista desde el río),
     - El Lindero Sur de 3 plantas (`Parcela 17`),
     - **El Solar de Torre Edmon (`Parcelas 18A y 19, N° 414`)**, su orientación de fachadas vista desde el dron en el río (**la fachada principal con los 13 balcones terraza de `12,24 × 2,78 m` y el S.U.M./Piscina Infinita en el Piso 14° miran hacia ABAJO/IZQUIERDA-ABAJO en el cuadro cenital, es decir, de frente hacia el dron/Río Paraná**, mientras que la fachada lateral de acceso da hacia la izquierda hacia la calle Beato Roque González y el Anfiteatro!).
     - El Lindero Norte bajo + Pasaje Rocha + Escalera Zig-Zag.
3. **11.3 Especificación de las 2 Nuevas Cámaras Aéreas de Dron (`CAM_DRONE_01` y `CAM_DRONE_02`) para Imágenes y Videos**:
   - **`CAM_DRONE_01_OBLICUA_BAJA_FRENTE_ANFITEATRO` (Basada en `stock-footage...webm`)**: Dron a `~25-35 m` de altura sobre el río/Costanera mirando al Sur. El Anfiteatro ocupa el centro-izquierda y **Torre Edmon emerge imponente a la DERECHA (Oeste) por encima de la copa de los árboles de la barranca**, mostrando su frente Norte de 13 balcones terraza al río + Piso 14° S.U.M./Piscina Infinita en la cima y su fachada lateral Este mirando hacia el Anfiteatro.
   - **`CAM_DRONE_02_CENITAL_OBLICUA_ANFITEATRO_Y_LOTE_EDMON` (Basada en `videoframe_10875.png` / `watermarked_preview.mp4`)**: Dron a `~90-140 m` de altura sobre el Río Paraná en picado oblicuo (`pitch -45° a -65°`) mirando al Sur. Permite ver en un solo plano maestro el Río Paraná abajo, la Costanera, el Anfiteatro en el centro, y en el cuadrante superior-derecho el edificio **Torre Edmon** implantado exactamente en su lote sobre Beato Roque González frente a la explanada superior del Anfiteatro.
4. **11.4 Pipeline de Producción de Imágenes (Inpainting/3D Match) y Videos de Dron (Camera Tracking / Video-to-Video) + Checklist de 8 Gates**:
   - Cómo limpiar marcas de agua (`shutterstock` / `envato`) y superponer el volumen 3D de Torre Edmon con *3D Camera Tracking* en Blender/Nuke o *ControlNet + Inpainting* sobre los fotogramas reales para que el Anfiteatro y la Costanera sean **100% reales** y Torre Edmon quede integrado con precisión milimétrica.
"""

print("Consultando a Kimi 3.1 Pro para Sección 11 (Relevamiento de Dron Anfiteatro y Costanera - V3.5)...")
res = kimi_agent.query_kimi(prompt=PROMPT, max_tokens=8000)

out_md = os.path.join(OUT_DIR, "kimi31_seccion11_relevamiento_drone_anfiteatro_costanera.md")
with open(out_md, "w", encoding="utf-8") as f:
    f.write(res)

brain_md = os.path.join(BRAIN_DIR, "kimi31_seccion11_relevamiento_drone_anfiteatro_costanera.md")
with open(brain_md, "w", encoding="utf-8") as f:
    f.write(res)

print(f"Respuesta guardada en {out_md} ({len(res)} caracteres)")
