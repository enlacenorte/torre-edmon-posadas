# Sección 8 — Auditoría dimensional de `A05`, ingeniería óptica de amplitud y rediseño ultra-luxury del área social y cocina

## Dictamen ejecutivo

1. **Las cotas del anteproyecto `KURI_180220` deben quedar excluidas del modelo, los renders y los prompts.** Para esta auditoría, la fuente dimensional vigente es `PLANTA_TIPO_OFICIAL_A05.pdf`.
2. El ambiente oficial **no es un tubo estrecho ni un rectángulo constante**: desarrolla un frente integrado de **13,60 m**, con profundidades transversales variables de **4,05 m, 6,18 m y 4,09 m**, además de la continuidad visual hacia un balcón de **2,78 m**.
3. La sensación de estrechez de `Canon B / 20_ref` resulta de **dos errores acumulativos**: una geometría que elimina la expansión del comedor/foyer y una cámara de encuadre cerrado, longitudinal y excesivamente centrado.
4. La cocina admite una isla longitudinal de **2,55 × 0,95 m con cuatro banquetas**, siempre que se respete el esquema dimensional indicado. No obstante, la comprobación aritmética **no equivale todavía a validación ergonómica o constructiva**: el paso residual de **0,84 m** y el espacio detrás de las banquetas requieren verificación en CAD.
5. La alacena debe resolverse como una **composición integral de los 4,09 m del muro Este**, sin terminaciones prematuras ni paños ciegos residuales. “De punta a punta” significa continuidad visual y constructiva, no ausencia literal de juntas, tapajuntas o tolerancias de montaje.
6. El salto de lujo no se obtiene agregando más objetos, sino mediante **geometría correcta, carpintería bespoke, piedra con continuidad de veta, iluminación en capas, mobiliario de autor y una cámara arquitectónica que no falsee el espacio**.

---

## 8.1. Auditoría de medidas y proporciones de `PLANTA_TIPO_OFICIAL_A05.pdf`

### 8.1.1. Jerarquía documental y cotas vigentes

Las medidas de 2017 se conservan únicamente como antecedente histórico. No deben mezclarse con las cotas oficiales ni utilizarse para inferir superficies actuales.

| Elemento | Anteproyecto 2017 — en cuarentena | Plano oficial `A05` — criterio vigente |
|---|---:|---:|
| Frente social integrado Oeste–Este | No acreditado como conjunto | **13,60 m** |
| Estar + Comedor, desarrollo longitudinal | Referencia antigua: **7,26 × 5,32 m** | **10,14 m** hasta el filo de barra/nicho `HE` |
| Cocina | Referencia antigua: **4,40 × 2,75 m** | **3,39 m O–E × 4,09 m N–S** |
| Separación/interposición constructiva | — | **0,07 m** |
| Profundidad transversal del Estar | No comparable directamente | **4,05 m** |
| Profundidad del Comedor/Recepción | Eliminada visualmente en `20_ref` | **6,18 m** |
| Palier privado / receso de recepción | — | **1,91 m**, con receso espacial asociado de **2,13 m** |
| Balcón terraza con parrilla | — | **12,24 × 2,78 m = 34,03 m²** |
| Lavadero | — | **2,64 × 1,99 m = 5,25 m²** |
| Toilet | — | **1,60 × 1,12 m = 1,79 m²** |
| Dormitorio contiguo al Estar | — | **4,99 × 3,21 m** |

### Comprobaciones aritméticas

\[
10,14 + 0,07 + 3,39 = \mathbf{13,60\ m}
\]

\[
3,39 \times 4,09 = \mathbf{13,8651\ m^2}
\]

La cocina oficial tiene, por tanto, aproximadamente **13,87 m²**. La antigua referencia de `4,40 × 2,75 m` arrojaba `12,10 m²`, pero **no corresponde efectuar una comparación proporcional directa** sin confirmar que ambas cotas midan los mismos límites, espesores y terminaciones.

### Advertencias de rigor geométrico

- **No debe modelarse el área social como un rectángulo de `13,60 × 6,18 m`.** Los `6,18 m` sólo corresponden al sector expandido del comedor/recepción.
- Tampoco es válido calcular `10,14 × 6,18` como superficie de Estar + Comedor: la profundidad cambia entre `4,05 m` y `6,18 m`.
- Los **34,03 m² del balcón** son una superficie exterior independiente. Su profundidad contribuye a la amplitud visual, pero no se computa como superficie interior.
- Las cotas impresas gobiernan sobre una medición tomada “a escala” desde un JPG. Antes de obra o fabricación deben comprobarse: cotas parciales y totales, espesores terminados, ejes, revestimientos, marcos de ventana y estado real de ejecución.

**Criterio RAG/BIM:** toda cota debe conservar `documento`, `lámina`, `ambiente`, `eje`, `unidad`, `versión` y `estado documental`. Los valores de 2017 deben quedar marcados como `superseded`, para evitar que una búsqueda semántica los reintroduzca en el modelo.

---

### 8.1.2. Por qué `Canon B / 20_ref` parece tener menos de tres metros de ancho

#### A. Error arquitectónico: supresión del desahogo de `6,18 m`

El render adelanta el muro gris asociado al núcleo toilet/ascensor y convierte el frente del comedor en un plano ciego. Con ello:

- elimina la expansión transversal real del foyer y comedor;
- suprime visualmente el receso de aproximadamente **2,13 m** que diferencia el sector expandido del Estar;
- transforma una planta de profundidad variable en una lectura de pasillo;
- concentra mobiliario, circulación y fondo de cocina sobre un único eje;
- impide entender la jerarquía **recepción → comedor → cocina → balcón**.

No es un defecto subsanable únicamente con un gran angular: **primero debe corregirse el muro y la polilínea de la planta**.

#### B. Error de cámara: encuadre longitudinal y pérdida de las expansiones laterales

Una óptica de aproximadamente `45–50 mm`, colocada sobre el eje central y dirigida hacia el fondo de `3,39 m`, produce tres efectos:

1. **Recorta el Estar y la expansión de `10,14 m`**, impidiendo percibir el desarrollo longitudinal completo.
2. **Recorta el ventanal y el balcón**, perdiendo los `2,78 m` exteriores que prolongan visualmente la profundidad interior.
3. Convierte la cocina en punto de fuga dominante, generando la lectura de “fondo de pasillo”.

La llamada “compresión” no es producida mágicamente por la focal: **la perspectiva depende de la posición de la cámara**. La focal determina principalmente el campo encuadrado; al alejar la cámara para conservar un encuadre cerrado, se refuerza además esa apariencia aplastada.

#### Comparación óptica en full-frame, formato horizontal

| Focal | FOV horizontal aproximado | Ancho abarcado a 4 m de distancia |
|---:|---:|---:|
| 50 mm | 39,6° | 2,88 m |
| 45 mm | 43,6° | 3,20 m |
| 28 mm | 65,5° | 5,14 m |
| 24 mm | 73,7° | 6,00 m |
| 20 mm | 84,0° | 7,20 m |

Esto explica por qué una toma a `45–50 mm` puede transmitir literalmente una franja visual cercana a tres metros, aunque el espacio real sea mucho mayor.

**Corrección técnica necesaria:** el rango `24–28 mm` **no ofrece `74°–84°` en todo su recorrido**. En full-frame, `24 mm ≈ 74°`, `28 mm ≈ 65°`; para aproximarse a `84°` se requiere alrededor de `20 mm`. No debe incorporarse una especificación óptica incorrecta al prompt o al sistema RAG.

---

### 8.1.3. Solución espacial y óptica obligatoria

#### Geometría previa

- Restituir el comedor/foyer a su profundidad oficial de **6,18 m**.
- Reponer el acceso privado y su receso, sin muro gris anticipado.
- Mantener la continuidad visual de los ventanales de piso a techo.
- Evitar muebles altos que interrumpan la relación interior–balcón.
- Extender el mismo piso interior hasta el umbral y utilizar exteriormente un material coordinado, sin fingir que ambos ambientes son uno solo.

#### Amplitud visual Norte–Sur

Cuando la línea de visión y los paños vidriados efectivamente lo permitan:

\[
4,05 + 2,78 = \mathbf{6,83\ m}
\]

\[
6,18 + 2,78 = \mathbf{8,96\ m}
\]

Estas cifras expresan **profundidad visual potencial**, no superficie interior ni una distancia visible desde cualquier punto de la planta.

#### Cámara principal recomendada

- **Óptica:** `24 mm` rectilínea con *shift*, full-frame equivalente.
- **Alternativa:** `28 mm` si existe suficiente retroceso y se busca una perspectiva más quieta.
- **FOV:** aproximadamente `73,7°` a 24 mm.
- **Altura:** `1,38–1,45 m` sobre piso terminado.
- **Pitch y roll:** `0°`.
- **Tilt óptico:** `0°`; utilizar **shift vertical**, no inclinar la cámara.
- **Verticales:** paralelas, sin convergencia ni corrección excesiva en postproducción.
- **Posición:** sector Oeste/Suroeste del ambiente integrado, desplazada del eje central, mirando hacia la cocina con una oblicuidad suave de `15°–22°`.
- **Contenido obligatorio:** expansión de `6,18 m`, ventanales y balcón, lectura parcial del Estar, isla con cuatro banquetas y muro de cocina completo.
- **Perspectiva:** de dos puntos o casi frontal corregida; evitar el punto de fuga único centrado sobre la cocina.

Para abarcar `6,18 m` con una óptica de `24 mm`, se requiere teóricamente una distancia perpendicular de aproximadamente:

\[
D = 6,18 \times \frac{24}{36} \approx \mathbf{4,12\ m}
\]

Por ello, la posición disponible debe comprobarse en el modelo; **ninguna focal compensa una cámara mal ubicada o empotrada contra un tabique**.

Se recomienda generar una segunda vista desde el comedor para documentar la cocina a escala legible. Una única imagen que intente mostrar los `13,60 m` completos puede hacer que la cocina parezca pequeña aunque esté correctamente dimensionada.

---

## 8.2. Ingeniería milimétrica de la cocina `3,39 × 4,09 m`

### 8.2.1. Muro Este: carpintería continua de punta a punta

El muro de **4,09 m** debe resolverse como una única elevación coordinada, desde el encuentro Sur hasta la columna Norte de horno/microondas, sin repetir el final prematuro de `20_ref`.

#### Composición recomendada

- **Nivel inferior:** mesada y bajo-mesada de `0,60–0,65 m` de profundidad.
- **Nivel superior:** alacenas de `0,35–0,40 m` de profundidad, con frentes alineados y modulación continua.
- **Estrato superior:** continuación hasta cielorraso o cenefa técnica integrada, evitando la franja superior vacía que suele empobrecer las cocinas estándar.
- **Extremo Norte:** columna de horno y microondas empotrados, a plomo con el resto del conjunto y sin invadir marcos, aperturas o ventanales.
- **Extremo Sur:** cierre contra tabique o integración con despensa/heladera, según el levantamiento definitivo.

La continuidad debe incluir:

- veta de madera coordinada entre frentes;
- alzada de piedra alineada con la mesada;
- iluminación interior de vitrinas;
- juntas verticales coordinadas con hornos, campana y mesada;
- perfilería mínima en bronce/champagne;
- ausencia de un último paño de pared “sobrante”.

**Precisión constructiva:** deben existir tapajuntas o *scribes* de aproximadamente `15–30 mm`, juntas de apertura y tolerancias de montaje. Estos elementos quedan **dentro de los 4,09 m** y se diseñan como parte del mueble. No son los huecos antiestéticos que debe eliminar la directiva.

Tampoco puede sacrificarse la ventilación de heladera y hornos, el tiro de campana, las aperturas de puertas, los enchufes o los registros técnicos para lograr una apariencia continua.

---

### 8.2.2. Isla canónica para cuatro banquetas

#### Dimensiones de proyecto

- **Largo:** `2,55 m`.
- **Profundidad total:** `0,95 m`.
- **Orientación del largo:** Norte–Sur.
- **Ubicación de las banquetas:** lado Oeste, mirando hacia la cocina.
- **Vuelo para rodillas:** `0,32 m`, incorporado dentro de la profundidad total de la isla.
- **Espacio libre longitudinal para comensales:** `2,40–2,43 m`.
- **Faldones:** dos cascadas laterales con lectura visual de `60 mm`.
- **Altura recomendada:** aproximadamente `0,90–0,92 m`, coordinada con banquetas de asiento de `0,63–0,66 m`.
- **Uso recomendado:** isla despejada, sin cocción ni lavabo, reservando ambos para el muro de trabajo.

#### Verificación de las cuatro posiciones

\[
4 \times 0,60 = 2,40\ m
\]

\[
2,40 + 2 \times 0,06 = 2,52\ m
\]

La isla de `2,55 m` deja `0,03 m` adicionales para absorber ajustes de modulación.

Para seleccionar `2,60 m`, debe recalcularse el paso Norte: no pueden mantenerse simultáneamente todas las demás cifras sin modificar el cierre total.

#### Cierre Norte–Sur

\[
2,55\ \text{(isla)}
+0,70\ \text{(nicho/columna HE)}
+0,84\ \text{(residual Norte)}
=\mathbf{4,09\ m}
\]

#### Cierre Oeste–Este

\[
0,65\ \text{(mesada/columnas Este)}
+1,24\ \text{(pasillo de trabajo)}
+0,95\ \text{(isla)}
+0,55\ \text{(proyección de banquetas)}
=\mathbf{3,39\ m}
\]

Ambas ecuaciones cierran exactamente.

### 8.2.3. Validación ergonómica: qué está aprobado y qué no

| Verificación | Dictamen |
|---|---|
| Cuatro módulos de `0,60 m` | **Válido como mínimo confortable**, no como holgura excepcional |
| Pasillo de trabajo de `1,24 m` | **Muy adecuado** para cocina gourmet; comprobar apertura simultánea de horno/lavavajillas |
| Vuelo de `0,32 m` | **Correcto** para desayunador; requiere soporte estructural según piedra y fabricante |
| Profundidad de isla `0,95 m` | Coherente con el cierre O–E; deja aproximadamente `0,63 m` útiles bajo la parte no volada |
| Residual Norte `0,84 m` | **Condicionado**: debe verificarse como paso libre real, descontando marcos, tiradores y antepechos |
| Proyección de banquetas `0,55 m` | No incluye una circulación cómoda detrás de personas sentadas |
| Anchos `0,95–1,00 m` | No son intercambiables: con `1,00 m`, la suma O–E pasa a `3,44 m` |

#### Alerta de lujo real

Un módulo de `0,60 m` por persona funciona si la banqueta tiene un ancho exterior contenido, preferiblemente no superior a `0,48–0,50 m`, dejando separación útil entre respaldos. Una banqueta envolvente de `0,55–0,60 m` puede quedar demasiado próxima a la siguiente.

Para una experiencia más generosa, el ancho por comensal debería acercarse a `0,65 m`:

\[
4 \times 0,65 + 0,12 = \mathbf{2,72\ m}
\]

Esa isla **no cabe dentro del esquema actual manteniendo `HE = 0,70 m` y el residual Norte de `0,84 m`**. Para adoptarla habría que reubicar la heladera, modificar el acceso Norte o obtener longitud adicional. No debe ocultarse esta incompatibilidad en el render.

Asimismo, los `0,84 m` son una **holgura geométrica**, no todavía un paso útil certificado. Para una salida independiente al balcón, el estándar señorial recomendable sería `0,90–1,00 m` libres, sujeto a normativa y al vano real de la corrediza.

**Conclusión:** la opción de `2,55 × 0,95 m` cumple la directiva de cuatro banquetas dentro de la envolvente oficial, pero queda **aprobada condicionadamente** hasta superar una prueba CAD con banquetas reales, puertas abiertas y circulación al balcón.

---

## 8.3. Elevación del estándar: de folleto básico a ultra-luxury

### 8.3.1. Diagnóstico de `19_ref` y `20_ref`

Los renders se perciben básicos por una combinación de factores:

- frentes lisos sin profundidad, textura ni modulación bespoke;
- carpinterías que terminan antes del límite arquitectónico;
- ausencia de piezas altas perfectamente integradas;
- piedra sin continuidad de veta entre mesada, alzada e isla;
- luminarias pequeñas o genéricas, sin escala escultórica;
- muros grises extensos y sin tratamiento;
- iluminación plana, con escasa separación entre luz ambiental, funcional y decorativa;
- objetos de decoración pequeños, repetitivos y sin composición;
- materiales con brillo plástico o texturas de escala incorrecta;
- cámaras que reducen la arquitectura a una sucesión de frentes.

El lujo no debe traducirse en dorado indiscriminado, exceso de mármol o saturación decorativa. Debe expresarse mediante **proporción, precisión de juntas, tactilidad, escala y control de la luz**.

---

### 8.3.2. Cocina bespoke — lenguaje Poliform/Boffi

#### Carpintería

- Nogal Canaletto o roble ahumado natural, con veta continua y seleccionada.
- Frentes seleccionados con microrranurado vertical, evitando aplicarlo indiscriminadamente a todas las superficies.
- Tiradores uñero integrados o perfiles ocultos en bronce oscuro/negro anodizado.
- Interior de muebles terminado al mismo nivel que los frentes visibles.
- Vitrinas superiores de vidrio ahumado acanalado, marco ultrafino champagne/bronce y LED interior cálido.
- Juntas finas, repetitivas y alineadas con los equipos empotrados.

#### Piedra e isla

- Mármol Calacatta Oro o Calacatta Viola, acabado *honed*.
- Selección previa de placas y *dry-lay* digital para continuidad de veta.
- Tapa, cascadas, mesada y alzada coordinadas; *bookmatch* sólo donde la veta lo justifique.
- Canto visual de `60 mm` a 45°, con espesor de piedra y subestructura definidos por el fabricante.
- Frente Oeste de isla en listones de nogal.
- Zócalo retranqueado con luz indirecta muy tenue, sin apariencia de tira LED expuesta.
- Grifería gourmet en bronce cepillado o negro mate.
- Hornos y cafetera empotrados de alta gama; campana integrada, sin artefactos domésticos visualmente dominantes.

#### Banquetas

**Cuatro, exactamente cuatro**, de respaldo envolvente bajo/medio, proporción esbelta y ancho compatible con el paso de `0,60 m`:

- cuero cognac/suela o bouclé marfil;
- costuras de talabartería;
- base metálica fina;
- apoyapiés en bronce cepillado;
- asiento coordinado con la altura real de la tapa.

---

### 8.3.3. Comedor, foyer y Estar

#### Comedor

- Mesa escultórica de `2,60 × 1,15 m`, preferiblemente para **ocho comensales habituales**; diez sólo si la silla y la modulación lo permiten.
- Tapa de travertino, piedra coordinada o nogal macizo, con borde biselado fino.
- Base arquitectónica doble, visualmente ligera.
- Ocho sillas orgánicas de nogal y tapizado texturado.
- Luminaria suspendida dimensionada a la mesa, no un colgante pequeño perdido en el cielorraso.

En el sector de `6,18 m` deben conservarse holguras reales alrededor de la mesa. La amplitud recuperada no debe rellenarse con consolas, aparadores y objetos sin función.

#### Foyer y muros

Sustituir el muro gris ciego por una composición de capas:

- boiserie contemporánea o listones de nogal en paños seleccionados;
- piedra travertino con luz rasante;
- arte de gran formato, aproximadamente `1,50 × 2,00 m`, si el paño disponible lo admite;
- iluminación de acento tipo galería;
- una consola flotante o banco escultórico, sin bloquear el receso de acceso.

#### Estar

En sus `4,05 m` transversales debe priorizarse circulación y proporción:

- sofá bajo de líneas generosas, sin profundidad excesiva;
- mesa de centro escultórica y butacas ligeras;
- alfombra de gran formato que unifique el conjunto;
- ausencia de muebles altos frente al ventanal;
- paleta marfil, arena, nogal, bronce oscuro y acentos cognac.

---

### 8.3.4. Iluminación en cuatro capas

1. **Luz arquitectónica indirecta**  
   Gargantas perimetrales continuas, interior de vitrinas, luz bajo alacena y zócalo de isla. LED `2700 K`, `CRI ≥ 90/95`, regulable y sin puntos visibles.

2. **Luminarias esculturales**  
   Pieza lineal o composición suspendida sobre isla y comedor, en latón/bronce con difusores de alabastro o cristal soplado. Su longitud y altura deben derivarse de la mesa, no copiarse de un catálogo sin escala.

3. **Acento técnico**  
   Downlights *trimless*, óptica *dark-light*, orientados a piedra, arte y texturas. Evitar una retícula uniforme de spots y controlar el deslumbramiento sobre mármol y vidrio.

4. **Luz natural**  
   Sol de mañana o *golden hour* desde Norte/Oeste, con sombras direccionales suaves. El balcón debe permanecer legible, sin quemar los ventanales ni convertir el exterior en una mancha blanca.

La temperatura cálida artificial y la luz solar deben balancearse en cámara; no se recomienda aplicar un filtro naranja global para simular calidez.

#### Estilismo final

Pocos elementos y de escala suficiente: cerámica artesanal, travertino, ramas de olivo o eucalipto, cristalería ahumada, bandeja de piedra y libros de arquitectura. Nada de pequeños accesorios distribuidos uniformemente sobre todas las superficies.

---

## 8.4. Receta canónica de geometría, cámara y regeneración

### 8.4.1. Flujo obligatorio

1. **Bloquear la fuente:** `PLANTA_TIPO_OFICIAL_A05.pdf` como única refer