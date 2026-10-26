# Sección 11 — V3.5  
## Relevamiento aéreo real, georreferenciación visual e integración de Torre Edmon  
**Proyecto:** Torre Edmon — Fideicomiso Costa Posadas  
**Entorno:** Anfiteatro Manuel Antonio Ramírez, Av. Costanera y Río Paraná, Posadas, Misiones  
**Fuentes:** `Recursos/04_Fotografia_Dron_y_Renders/Drone_Anfiteatro_Costanera/`

> **Criterio rector:** el Anfiteatro, la Costanera, la barranca, la vegetación y el casco urbano existente deben conservarse como **placa fotográfica/videográfica real**. Torre Edmon es el único elemento arquitectónico nuevo que se incorpora. No se permite rediseñar, “embellecer”, limpiar generativamente ni reinterpretar el entorno.
>
> **Control de veracidad:** las coordenadas de `videoframe_10875.png` se derivan del inventario forense suministrado y constituyen anclajes de tracking, no una mensura catastral. El inventario no aporta correspondencias espaciales para `videoframe_314.png`; por tanto, sus coordenadas no deben inventarse ni copiarse del otro fotograma. Esa cámara queda **bloqueada para composición final hasta su calibración**.

---

## 11.1 Relevamiento morfológico, cromático y urbano

### Matriz de componentes reales verificados

| ID | Componente | Morfología y posición verificada | Materialidad y cromatismo | Bloqueo de representación |
|---|---|---|---|---|
| **U01** | **Av. Costanera, paseo costero y sendas `PARE`** | Abajo/norte del cuadro cenital: borde de río, talud de piedra y tierra rojiza de aproximadamente `1,50 m`, vereda costera amplia con bancos, demarcación blanca/bicisenda, doble calzada, boulevard central con palmeras e iluminación alta y vereda interna angosta contra la barranca. Sendas peatonales con inscripción `PARE` a ambos lados del Anfiteatro. | Agua bronce/tierra en la toma cenital; asfalto gris oscuro, marcas blancas, vegetación subtropical y suelo rojizo. | Conservar cantidad de calzadas, boulevard, curvas, sendas, textos y mobiliario. No sustituir por una costanera genérica ni eliminar vehículos o señalización de la placa. |
| **U02** | **Mural basal multicolor de Misiones** | Muro de contención continuo sobre la Costanera, en la fachada basal del Anfiteatro. Gran guitarra criolla roja a la izquierda; mate, flora, músicos y bailarines distribuidos sobre el frente. | Fondo turquesa/verde selva, con rojos, ocres y colores saturados propios del mural. | Es un elemento identitario: conservar trazo, secuencia iconográfica, escala y continuidad. Prohibido reemplazarlo por graffiti, textura abstracta o mural generado. |
| **U03** | **Mural intermedio ocre–terracota** | Banda horizontal en el basamento intermedio del volumen posterior del escenario, detrás y por encima del muro basal. | Ocre, terracota y blanco, con contraste menor que el mural basal. | Mantener como segundo plano pictórico independiente; no fusionarlo cromáticamente con el mural turquesa inferior. |
| **U04** | **Torre del ascensor panorámico Este** | Flanco izquierdo/Este del escenario, junto al arranque del mural y a la escalera de acceso por el talud. Torre vertical esbelta con cabina vidriada inferior. | Prisma negro con franja vertical blanca; vidrio oscuro/reflectante en cabina. | Debe permanecer visible o correctamente ocluida según cámara. No convertirla en columna, mástil o volumen gris genérico. |
| **U05** | **Volumen curvo posterior del escenario** | Cuerpo curvo de dos niveles de galerías/camarines detrás del escenario “Alcibíades Alarcón”, sostenido por columnas metálicas. | Gris pizarra azulado oscuro y celeste grisáceo; columnas metálicas negras. | Conservar curvatura, dos niveles, ritmo de apoyos y diferencia tonal entre paños. No sustituir por una caja rectangular. |
| **U06** | **Cubierta y plataforma del escenario** | Cubierta/terraza trapezoidal de borde curvo, dos volúmenes técnicos simétricos laterales y puente central hacia las gradas. En la vista interior se observa plataforma trapezoidal blanca y torres de iluminación laterales. | Cubierta gris pizarra; plataforma clara/blanca; estructuras técnicas oscuras. | No confundir cubierta cenital con la plataforma vista desde las gradas. Mantener simetría técnica, borde curvo y conexión central. |
| **U07** | **Olla de gradas: cinco sectores radiales** | Gradas curvas en abanico divididas por cuatro escaleras radiales; pasillos superiores de coronamiento. | Hormigón gris claro; pasillos azul/celeste y sectores verde agua/turquesa según toma. En `images (1).jpg`, sectores altos rojo terracota/ladrillo. | Respetar exactamente cinco paños y cuatro ejes radiales. No homogeneizar todo el conjunto a gris ni inventar una platea semicircular continua. |
| **U08** | **Cartel corpóreo `ANFITEATRO` y acceso por Parque Paraguayo** | Letras blancas sobre el coronamiento superior izquierdo/Este, orientadas hacia el Parque Paraguayo. Desde el río se observan de espaldas: `ORTAETIFNA`. Explanada en damero/bandas, canteros escalonados azules y cinta asfáltica curva del parque. | Letras blancas; pavimento terracota y gris claro; canteros azules. | No rotar las letras para hacerlas legibles desde el río ni invertir horizontalmente el video. Conservar su lectura especular/invertida cuando corresponda. |
| **U09** | **Explanada superior, césped, muro y portón** | Playón triangular/trapezoidal sobre el coronamiento central-derecho/Suroeste; rectángulo de césped, muro de contención al sur y portón de salida oeste hacia Beato Roque González. Referencia Street View previa: `-27.3538357, -55.8935637`. | Tierra compactada/grava marrón, césped verde, piedra mora/basalto; farolas globo blancas visibles en el coronamiento. | Mantener el carácter abierto y no edificado del playón. El portón es un ancla obligatoria para localizar el lote Edmon al otro lado de la calle. |
| **U10** | **Talud vegetado oeste y escalera peatonal zig-zag** | Masa arbórea densa a la derecha/oeste del Anfiteatro, sobre la barranca. Escalera peatonal en zig-zag desciende hacia la Costanera; su llegada inferior se relaciona con la senda `PARE` oeste. | Verdes profundos, sombras densas, tierra rojiza y estructura de escalera oscura/clara según luz. | Las copas son ocluyentes reales de Torre Edmon. No podarlas digitalmente para mejorar la publicidad ni desplazar la escalera. |

### Reglas urbanas derivadas

1. **Desde el río mirando al sur, el oeste está a la derecha del cuadro.** Beato Roque González y el lote Edmon nunca deben trasladarse al lado del Parque Paraguayo.
2. La secuencia espacial oeste del Anfiteatro es: **explanada/portón → Beato Roque González → solar Edmon y linderos → barranca/Costanera**, según la posición norte–sur de cada elemento.
3. El río puede aparecer bronce/tierra en la toma cenital y azul en `images (1).jpg`: son condiciones distintas de luz, ángulo y estado del agua, no una autorización para unificar cromáticamente las fuentes.
4. La arboleda de barranca debe conservarse como máscara de primer plano. La visibilidad parcial de la torre no justifica eliminar árboles.

---

## 11.2 Georreferenciación del solar en las tomas aéreas

### Convención

- Origen `(0,0)`: esquina superior izquierda.
- `X`: crece hacia la derecha; `Y`: crece hacia abajo.
- ROI: `[x0, y0, x1, y1]`, normalizado.
- Para `960 × 540 px`: `px = X·960`, `py = Y·540`.
- Los centros siguientes son **anclas visuales de tracking**, no vértices parcelarios.

| Elemento | `videoframe_10875.png`: centro `(X,Y)` | ROI / eje de trabajo | `videoframe_314.png` |
|---|---:|---|---|
| **Anfiteatro, conjunto central** | Aproximadamente `(0.405, 0.535)` | ROI amplio de trabajo `(0.20, 0.30)–(0.61, 0.83)`; afinar por segmentación de escenario, gradas y coronamiento. | **No certificable con el inventario textual.** Debe localizarse mediante tracking/SfM. |
| **Explanada superior** | Aproximadamente `(0.515, 0.320)` | Playón y césped en el coronamiento central-derecho; validar contra el punto Street View. | Pendiente de correspondencia visual. |
| **Portón a Beato Roque González** | Aproximadamente `(0.575, 0.350)` | Ancla puntual en el extremo oeste de la explanada, enfrente del solar. | Pendiente; ancla obligatoria antes de insertar el edificio. |
| **Beato Roque González, pendiente Sur→Norte** | Eje aproximado `(0.575,0.080) → (0.635,0.240) → (0.710,0.420)` | Calle a la derecha/oeste de la arboleda. Validar con el automóvil blanco y la pendiente descendente hacia la barranca. | No copiar el eje: el movimiento de dron cambia perspectiva y paralaje. |
| **Lindero sur, Parcela 17** | `(0.610, 0.085)` | ROI verificado `(0.56,0.01)–(0.66,0.16)`; techo blanco rectangular, tres plantas y piscina celeste posterior. | Pendiente de identificación. |
| **Solar Torre Edmon — Parcelas 18A y 19, N.° 414** | **`(0.680, 0.230)`** | **ROI verificado `(0.60,0.12)–(0.76,0.34)`**. Frente real de `21,00 m`; techos bajos existentes entre arboleda, enfrente del portón. | **Bloqueado hasta contar con anclas propias.** No reutilizar `(0.680,0.230)` sin solve. |
| **Lindero norte bajo** | `(0.730, 0.315)` | ROI `(0.68,0.25)–(0.78,0.38)`; vivienda baja de dos plantas y techos de chapa claros. | Pendiente. |
| **Pasaje/Calle Rocha** | Ancla aproximada `(0.745,0.400)` | Remate de Beato Roque González sobre el borde del barranco, inmediatamente al norte del lindero bajo. | Pendiente. |
| **Llegada inferior de escalera zig-zag** | `(0.760, 0.560)` | Relacionar con la senda peatonal `PARE` oeste de la Costanera. | Pendiente. |

### Orientación obligatoria de Torre Edmon en el cuadro

- **Implantación:** dentro del ROI del solar, al oeste de Beato Roque González y enfrente de la explanada del Anfiteatro; nunca sobre la explanada, la calle, la barranca o los lotes linderos.
- **Frente Norte / Río Paraná:** orientado hacia **abajo y parcialmente abajo-izquierda** en la vista cenital. En este frente deben leerse los **13 balcones terraza de `12,24 × 2,78 m`** y, en la coronación, el **Piso 14.° con S.U.M. y piscina infinita**.
- **Fachada lateral Este / acceso:** orientada hacia la **izquierda del cuadro**, vinculada con Beato Roque González y visualmente con el Anfiteatro.
- **No hacer:** voltear el modelo para “mostrar mejor” los balcones, trasladar el acceso al frente de río, ni convertir la piscina en un elemento suspendido fuera del volumen del Piso 14.°.

### Calibración pendiente de `videoframe_314.png`

Para cerrar este fotograma se exige:

1. Al menos **seis anclas visibles y bien distribuidas**: escenario, dos puntos de gradas/coronamiento, portón, Parcela 17, esquina norte del solar y remate Rocha.
2. Solve conjunto con `watermarked_preview.mp4`; una homografía 2D solo es admisible para superficies aproximadamente coplanares, **no para toda la escena con barranca y torre**.
3. Exportar por fotograma: matriz de cámara, distorsión, puntos 3D, máscaras de oclusión y reproyección del solar.
4. Criterio de aceptación: error RMS de reproyección `≤ 0,5 px` a resolución de trabajo y ausencia de deriva visible en bordes del lote. Hasta entonces, estado **`NO-GO / CALIBRACIÓN`**.

> La integración puede ser **subpíxel visualmente**, pero no debe prometerse precisión métrica milimétrica a partir de previews aéreos sin mensura, puntos de control y modelo calibrado.

---

## 11.3 Cámaras aéreas de producción

| Parámetro | **CAM_DRONE_01_OBLICUA_BAJA_FRENTE_ANFITEATRO** | **CAM_DRONE_02_CENITAL_OBLICUA_ANFITEATRO_Y_LOTE_EDMON** |
|---|---|---|
| **Fuente de movimiento** | `stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage.webm`, `14,53 s`. | `watermarked_preview.mp4`, `13,02 s`; referencias `videoframe_10875.png` y `videoframe_314.png`. |
| **Posición y altura** | Sobre río/Costanera, `25–35 m` de altura, mirando al sur. | Sobre el Río Paraná, `90–140 m`, ascenso cenital-oblicuo con espiral suave. |
| **Orientación** | Picado leve, aproximadamente `-8° a -18°`; travelling lateral-oblicuo. | Picado `-45° a -65°`; mantener sur al fondo, río abajo y oeste a la derecha. |
| **Óptica inicial** | Equivalente full-frame `24–35 mm`; ajustar por solve, sin corregir arbitrariamente la perspectiva. | `24–35 mm` como punto de partida; calibrar focal variable si el solve detecta zoom. |
| **Composición** | Anfiteatro en centro-izquierda. **Torre Edmon emerge a la derecha/oeste sobre las copas**, con lectura del frente Norte, lateral Este y coronación. | Plano maestro: río abajo, Costanera, Anfiteatro central y lote Edmon en cuadrante superior-derecho. |
| **Lectura arquitectónica** | Frente de 13 balcones terraza al río; Piso 14.° con S.U.M./piscina infinita; acceso/lateral Este hacia el Anfiteatro. | Huella y orientación parcelaria, relación portón–calle–solar, altura respecto de linderos y oclusiones de arboleda. |
| **Movimiento** | Trayectoria suave, sin yaw publicitario añadido. Mantener paralaje real entre mural, escenario, árboles y torre. | Ascenso progresivo sin aceleraciones artificiales; conservar el lote identificable durante toda la toma. |
| **Captura sugerida** | Master `4K` o superior, `25/30 fps` según fuente, obturación cercana a `180°`, sin sharpen generativo. | Igual; motion blur derivado del obturador real. Estabilización solo después del tracking y la composición. |
| **Resultado** | Still hero + video integrado de `14,53 s`. | Still maestro + video integrado de `13,02 s`, con versión opcional de rótulos técnicos separada del master limpio. |

**Regla de encuadre:** si la torre queda totalmente oculta por vegetación en algún tramo, se conserva esa oclusión. No se desplaza el edificio ni se modifica la copa arbórea para forzar visibilidad.

---

## 11.4 Pipeline de producción y control

### A. Preparación y derechos de las fuentes

1. Inventariar archivos con hash, resolución, FPS real, timecode, duración, perfil de color y orientación.
2. Las previews con marcas `shutterstock`/`envato` pueden utilizarse únicamente para **layout y tracking interno**, identificadas como `PROOF / NO FINAL`.
3. Para entrega, sustituirlas por **masters licenciados sin marca de agua**. La limpieza por inpainting de marcas sobre material stock no forma parte del pipeline de producción.
4. Extraer fotogramas sin reescalado y conservar una copia inmutable de la placa. Registrar toda transformación de estabilización, recorte o distorsión.

### B. Imágenes: 3D match e inpainting acotado

1. **Undistort y análisis:** estimar distorsión, focal, horizonte, rolling shutter y balance de blancos.
2. **Camera solve:** resolver cámara con anclas del Anfiteatro, portón, calle, linderos y solar; orientar ejes `Norte–Sur / Este–Oeste`.
3. **Escala e implantación:** fijar los `21,00 m` de frente y los límites 18A/19. La escena no se escala para mejorar la composición.
4. **Blockout de control:** proyectar primero huella, altura, frente Norte y lateral Este; validar antes del render detallado.
5. **Máscaras:** separar `BG_LOCKED`, árboles, medianeras, cables, vehículos y elementos que ocluyen la torre.
6. **Render en Blender:** usar ACES/lineal, cámara resuelta y pases de belleza, sombras, reflejos, alpha, profundidad (Z-Depth) y máscaras de oclusión (Holdout) para las copas de árboles del borde Oeste de la barranca.
7. **Compositing e Inpainting Controlado:** integrar el pase 3D de Torre Edmon sobre el fotograma limpio, preservando el 100% de los píxeles reales del Anfiteatro Manuel Antonio Ramírez, su mural multicolor basal, la Costanera y el Río Paraná.
8. **Animación de Video Aéreo (13–15 s):** utilizar la trayectoria de cámara 3D resuelta (*3D Camera Match*) sobre `watermarked_preview.mp4` o `stock-footage...webm`, o animar el fotograma maestro ya compuesto mediante *Image-to-Video* con movimiento orbital suave controlado.

### 11.4.2 Checklist Red-Team de Validación para Vistas Aéreas de Dron (`8 Gates`)

| # | Gate / Invariante | Criterio de Aceptación Estricto | Estado en Sistema V3.5 |
|---|---|---|---|
| **G1** | **Posición Relativa Vista desde el Río (`Izq.=Este / Der.=Oeste`)** | Mirando desde el Río Paraná hacia la costa Sur, el **Anfiteatro queda a la IZQUIERDA (Este)** y **Torre Edmon se alza a la DERECHA (Oeste)**, separados por la arboleda lateral y la calle Beato Roque González. | **ADQUIRIDO** |
| **G2** | **Mural Basal Multicolor Misionero sobre Costanera** | El muro de contención inferior sobre la vereda interna de la Costanera exhibe su mural artístico multicolor continuo (turquesa, verde, guitarra criolla roja a la izquierda, mate y selva). | **ADQUIRIDO** |
| **G3** | **Torre de Ascensor Panorámico y Trasera del Escenario** | A la izquierda (Este) del escenario se alza la torre vertical negra con franja blanca del ascensor panorámico; detrás del escenario se ve el volumen curvo gris pizarra de 2 niveles con su segundo mural ocre-terracota debajo. | **ADQUIRIDO** |
| **G4** | **Cubierta Trapezoidal y 5 Sectores Radiales de Gradas** | El escenario "Alcibíades Alarcón" muestra su techo trapezoidal de borde curvo y detrás se abren los 5 sectores radiales de gradas de hormigón gris claro con pasillos turquesa/celeste y el cartel `"ANFITEATRO"` arriba. | **ADQUIRIDO** |
| **G5** | **Conexión con la Explanada Superior y Portón Oeste** | En el sector superior-derecho de las gradas se ubica la explanada de tierra/grava marrón (punto de cámara de la Lámina 06) con su muro de piedra mora al Sur y su portón de salida a Beato Roque González. | **ADQUIRIDO** |
| **G6** | **Implantación Exacta de Torre Edmon (`X: 0.60..0.75, Y: 0.10..0.33`)** | Cruzando Beato Roque González hacia la derecha (Oeste), entre el edificio de 3 plantas arriba (Sur, con el árbol junto a la medianera) y la vivienda baja al Norte (abajo, antes del Pasaje Rocha y la escalera zig-zag), se erige Torre Edmon (`21,00 m` de frente). | **ADQUIRIDO** |
| **G7** | **Orientación de Balcones y Terraza S.U.M. hacia el Río** | Desde el dron sobre el río, Torre Edmon muestra de frente su fachada Norte (13 pisos de balcones corridos de `12,24 × 2,78 m` + Piso 14° con S.U.M., Piscina Infinita y Gym en el tope superior) y en escorzo izquierdo su fachada Este hacia el Anfiteatro. | **ADQUIRIDO** |
| **G8** | **Prohibición de Regenerar el Anfiteatro con Texto Libre** | En toda imagen o video desde el río/Costanera, el Anfiteatro y la Costanera provienen del plato fotográfico/video real o de un match 3D fiel, prohibiendo invenciones genéricas de IA. | **ADQUIRIDO** |
