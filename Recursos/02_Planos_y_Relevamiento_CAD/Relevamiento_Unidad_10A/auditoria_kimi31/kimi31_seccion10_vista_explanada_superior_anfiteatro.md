# Sección 10 — Vista exterior canónica `CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO`

**Proyecto:** Torre Edmon — Fideicomiso Costa Posadas  
**Ubicación:** Beato Roque González N.º 414, Posadas, Misiones  
**Sistema Maestro de Conocimiento:** `V3.4`  
**Vista:** Futuro Edificio Torre Edmon desde la Explanada Superior del Anfiteatro Manuel Antonio Ramírez  
**Estado recomendado:** `ADQUIRIDA COMO VISTA CANÓNICA / PENDIENTE DE CERTIFICACIÓN MÉTRICA Y LUMÍNICA`

> **Nota de control Red-Team.** Se adoptan como datos de entrada las coordenadas, distancias, descripción arquitectónica y elementos visibles suministrados en el brief. No se ha accedido aquí al archivo local ni se ha ejecutado un ajuste fotogramétrico sobre sus píxeles. Por tanto, las distancias y cotas deben tratarse como valores de diseño hasta validarlas con mensura, modelo de terreno y *camera matching*. Una sola imagen de Street View permite integración foto-render, pero **no certifica por sí sola una fotogrametría métrica exacta**.

---

## 10.1 Análisis fotogramétrico y espacial del punto de vista

### 10.1.1 Identificación de cámara

| Parámetro | Valor de trabajo |
|---|---:|
| ID de cámara | `CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO` |
| Latitud | `-27.3538357` |
| Longitud | `-55.8935637` |
| Photo Sphere | `CIHM0ogKEICAgICEiuWC9wE` |
| Emplazamiento | Explanada Superior del Anfiteatro Manuel Antonio Ramírez |
| Distancia cámara–portón | `~25 m`; rango operativo `25–30 m` |
| Distancia cámara–línea municipal de Torre Edmon | `~42–45 m` |
| Distancia cámara–eje del fuste | `~50–55 m` |
| Distancia angular de referencia solicitada | `48 m`, únicamente para el cálculo preliminar de §10.2 |
| Orientación de Street View | `Heading 280°–312,4°`; encuadre general O–ONO |
| Pitch de origen | `+16,38° a +22°` |
| Altura de cámara definitiva | Pendiente de levantamiento |
| Cota IGM definitiva de cámara | Pendiente de levantamiento |

La posición debe almacenarse como punto terrestre y como cámara independiente. Las coordenadas geográficas **no sustituyen** la altura del sensor, la cota del terreno, la orientación del modelo ni los parámetros de proyección.

### 10.1.2 Hipótesis espacial y de oclusión

La cámara mira desde el interior de la explanada hacia el cerramiento oeste del Anfiteatro. El portón actúa como **marco urbano y referencia de escala**, mientras que la calle, la vereda oeste y el gran árbol constituyen planos intermedios. La torre debe insertarse **detrás de todos ellos**, no sobre la explanada ni por delante de la copa.

La lectura compositiva correcta es:

1. Anfiteatro y explanada dominan el primer plano.
2. El portón y sus muros fijan la salida hacia Beato Roque González.
3. El gran árbol filtra parcialmente el basamento.
4. Torre Edmon emerge detrás del árbol y por encima del edificio lindero sur.
5. El río permanece como fondo lateral derecho, sin convertir la imagen en una vista frontal irreal desde el agua.

### 10.1.3 Capas de profundidad — Z-buffer y compositing

| Capa | Profundidad aproximada | Contenido obligatorio | Tratamiento y prioridad de oclusión |
|---|---:|---|---|
| **1 — Primer plano** | `0–20 m` | Playón de tierra compactada/grava oscura; césped sur; muro de piedra mora/basalto con coronamiento de ladrillo; farolas de globo; rampa/vereda de hormigón; murete norte; coronamiento de las gradas curvas celeste/gris del Anfiteatro | **Preservación absoluta.** Debe quedar por delante de cualquier inserción. Las gradas y la rampa no pueden enderezarse, desplazarse ni regenerarse. |
| **2 — Plano medio cercano** | `22–28 m` | Cerramiento oeste: portón metálico de rejas, pilares y muros bajos de ladrillo visto/mampostería ocre-terracota, elementos azul/gris y columna de alumbrado | **Holdout frontal.** Las rejas deben conservar su frecuencia, espesor aparente y transparencia. La torre se verá a través de ellas donde corresponda, nunca pegada sobre el portón. |
| **3 — Plano medio urbano** | `28–38 m` | Calzada de Beato Roque González en pendiente descendente de sur a norte; vereda oeste; arboleda de acceso y gran árbol frente al solar | El árbol central requiere **Alpha Matte de alta frecuencia** para tronco, ramas y hojas. Su copa filtra el basamento y, como máximo, la zona baja del fuste. No debe convertirse en una silueta opaca recortada. |
| **4 — Sujeto y linderos** | `42–65 m` | Edificio lindero sur; solar de `21,00 m`; basamento, fuste y remate de Torre Edmon; vivienda baja norte y apertura hacia Rocha | La torre se inserta detrás de las capas 1–3. El lindero sur permanece subordinado en altura. La vivienda norte queda baja y no puede bloquear los balcones. |
| **5 — Fondo lejano** | `>100 m`; referencia máxima del brief `~2,85 km` | Río Paraná visible lateralmente a la derecha, vegetación de barranca, posible fondo lejano y cielo | El río no debe desplazarse detrás de la fachada Este ni ampliarse artificialmente. La distancia de `2,85 km` solo debe asociarse al elemento que efectivamente se haya verificado, no a todo el fondo. |

### 10.1.4 Desglose arquitectónico de la Capa 4

#### A. Lindero sur — Parcela 17

- Edificio existente de escala baja respecto de la torre.
- Frente relevado de aproximadamente `8,0–8,3 m`.
- Muros laterales blancos.
- Balcones corridos verde oliva claro.
- Persianas de madera marrón en el nivel indicado por la Sección 9.
- Debe permanecer como **referencia existente**, sin embellecimiento ni regeneración.
- Su coronamiento puede equivaler visualmente al segundo/tercer piso de Torre Edmon por efecto de cotas y perspectiva, pero esta relación debe comprobarse en el modelo 3D.

**Discrepancia a resolver antes de certificar:** el brief utiliza tanto “tres plantas” como “PB + 3 pisos”. No son equivalentes; debe prevalecer la documentación de la Sección 9.

#### B. Sujeto principal — Parcelas 18A y 19

**Solar y basamento:**

- Frente total: `21,00 m`.
- Rampa peatonal al sur, junto a la medianera del edificio existente.
- Escalera central de **7 alzadas**.
- Pórtico con numeración `414`.
- Hall de doble altura.
- Acceso vehicular de un nivel al norte, más abajo en la pendiente.
- Basamento parcialmente filtrado por rejas, tronco y copa baja, pero sin ocultar completamente la lógica de accesos.

**Fuste:**

- Pisos `1° a 13°`: **13 plantas tipo**.
- Fachada Este sobre Beato Roque González, con columnetas verticales blancas y aberturas de cocinas/dormitorios.
- Escorzo norte de los balcones terraza corridos de `12,24 × 2,78 m`.
- Los balcones miran al norte/río; no deben trasladarse a la fachada Este para hacerlos más visibles.
- La copa puede llegar visualmente a la franja del piso 2.º/3.º, pero los pisos superiores deben quedar dominantes contra el cielo.

**Remate:**

- Piso 14.º: Terraza S.U.M., piscina infinita y gimnasio.
- Pérgola/cubierta superior y frente vidriado hacia el río.
- Altura de referencia: `~48,5 m` sobre la calle.
- Cota superior de referencia: `IGM ~+147,5 m`.

**Nomenclatura de control:** el programa equivale a **14 niveles sobre PB —pisos 1.º a 14.º— más la PB/basamento**. No debe validarse contando simplemente “14 losas visibles”.

#### C. Lindero norte

- Vivienda baja en medianera con el acceso vehicular.
- Emplazada más abajo en la pendiente.
- Puede quedar parcialmente oculta por el muro del portón y la propia perspectiva.
- No debe elevarse, ampliarse ni convertirse en una masa que intercepte los balcones norte.
- La apertura hacia Pasaje/Calle Rocha debe mantenerse coherente con el terreno y la barranca.

---

## 10.2 Geometría óptica y ángulo vertical

### 10.2.1 Cálculo preliminar de altura angular

Para una diferencia vertical \(\Delta z\) y una distancia horizontal \(D\), la elevación sobre el horizonte óptico es:

\[
\theta=\arctan\left(\frac{\Delta z}{D}\right)
\]

Usando estrictamente la simplificación solicitada:

\[
\theta_{ref}=\arctan\left(\frac{48,5}{48}\right)
=\arctan(1,0104)
\approx \mathbf{45,3^\circ}
\]

Este resultado supone implícitamente que los `48,5 m` se miden desde la altura óptica de la cámara. **No es todavía el ángulo definitivo de la fotografía.**

### 10.2.2 Corrección por altura y cota de cámara

El cálculo de producción debe utilizar:

\[
\theta_{top}=
\arctan\left(\frac{z_{top}-z_{cam}}{D_{eje}}\right)
\]

donde:

- \(z_{top}\approx147,5\ \mathrm{m\ IGM}\);
- \(z_{cam}=z_{terreno,cam}+h_{sensor}\);
- \(D_{eje}\) es la distancia horizontal real al plano superior del fuste, no una distancia inclinada.

Ejemplo puramente ilustrativo: si la calle y el terreno bajo la cámara estuvieran a la misma cota y el sensor estuviera a `1,60 m`, la diferencia hasta el remate sería aproximadamente `46,9 m`.

| Distancia al fuste | Elevación aproximada del remate |
|---:|---:|
| `48 m` | `44,3°` |
| `50 m` | `43,2°` |
| `52,5 m` | `41,8°` |
| `55 m` | `40,5°` |

Si la explanada está por encima de la cota de referencia de la calle, la diferencia vertical será menor y estos ángulos disminuirán.

Además, la **altura angular total del edificio** no es necesariamente igual a \(\theta_{top}\). Debe calcularse como:

\[
\Delta\theta=\theta_{top}-\theta_{base}
\]

Si el basamento queda por debajo del horizonte de cámara, \(\theta_{base}\) será negativo y el campo angular necesario será mayor que la sola elevación del remate.

### 10.2.3 Interpretación del encuadre de Street View

Si el valor `41,4y` corresponde a un campo vertical aproximado de `41,4°`, un encuadre ideal sin distorsión tendría un límite superior aproximado de:

\[
\theta_{límite}\approx pitch+\frac{FOV_v}{2}
\]

| Pitch | Límite superior aproximado |
|---:|---:|
| `+16,38°` | `37,08°` |
| `+22°` | `42,70°` |

Por tanto:

- El pitch de `+16,38°` **no garantiza** incluir un remate situado a `40,5–44,3°`.
- El pitch de `+22°` puede ser suficiente en la configuración más favorable, pero no en todas.
- El cielo libre visible en la captura es una buena **zona potencial de inserción**, no una prueba métrica de que los 14 niveles sobre PB quepan completos.

La cámara final deberá reencuadrarse, abrir el campo vertical o emplear *shift* antes de declarar el encuadre resuelto.

### 10.2.4 Lente y cámara física recomendadas

**Configuración preferida:**

- Sensor Full-Frame.
- Lente Tilt-Shift de `20–24 mm`.
- Sensor nivelado: `Pitch 0°`, `Roll 0°`.
- Tilt: `0°`; no se busca modificar el plano de enfoque.
- Shift vertical inicial: `+10 a +12 mm`, según lente, formato y cobertura del círculo de imagen.
- Verticales arquitectónicas paralelas por construcción de cámara, no por estiramiento posterior.
- Trípode, nivel electrónico y disparo con horquillado de exposición si la iluminación real lo requiere.

**Formatos:**

- `4:5` o `3:4` vertical: recomendados para el *hero shot*, por su mayor reserva vertical.
- `16:9`: válido para contexto urbano, pero exige comprobar especialmente el remate y el desplazamiento del lente.

### 10.2.5 Verificación simplificada del shift en 16:9

Para un encuadre 16:9 que utiliza los `36 mm` de ancho del sensor, la altura efectiva es `20,25 mm`. Con cámara a pitch cero, una estimación de la máxima elevación encuadrable es:

\[
\theta_{máx}\approx
\arctan\left(\frac{10,125+s}{f}\right)
\]

donde \(s\) es el shift y \(f\) la focal, ambos en milímetros.

| Lente | Shift `+10 mm` | Shift `+12 mm` |
|---|---:|---:|
| `20 mm` | `~45,2°` | `~47,9°` |
| `24 mm` | `~40,0°` | `~42,7°` |

Son valores geométricos simplificados, sin considerar viñeteo, recorte, distorsión ni límites mecánicos. Demuestran por qué **24 mm con shift no es una solución universal**: puede quedar corto para el remate. El hero vertical ofrece mayor margen.

La alternativa `Pitch +12°` con corrección de dos puntos queda como opción secundaria. Puede producir verticales paralelas tras corregir, pero introduce mayor estiramiento periférico, pérdida de encuadre y una perspectiva menos limpia que la captura nivelada con shift.

---

## 10.3 Flujo técnico de inserción sobre la fotografía real

### 10.3.1 Principio rector

La imagen base será una **Background Plate de verdad contextual**. El procedimiento correcto es *camera matching + render 3D georreferenciado + holdouts + compositing*, usando inpainting solo como apoyo local. No debe pedirse a un modelo generativo que “imagine” simultáneamente el Anfiteatro, el árbol y la torre.

Archivo de entrada declarado:

```text
streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg
```

Antes de operar se deberá comprobar si se trata de:

1. una proyección rectilínea;
2. un recorte de fotoesfera;
3. una captura de pantalla con proyección y compresión desconocidas.

Si procede de una fotoesfera, deberá documentarse la conversión a perspectiva rectilínea. Las líneas curvas o discontinuidades de *stitching* no deben “corregirse” como si fueran errores del edificio.

### 10.3.2 Preparación y resolución de cámara

1. Conservar una copia inmutable del original, con hash de archivo.
2. Registrar resolución, perfil de color, recorte y metadatos disponibles.
3. Levantar cotas de cámara, portón, calzada, línea municipal y accesos.
4. Ajustar la cámara mediante puntos de control y líneas conocidas:
   - jambas y dintel del portón;
   - bordes de rampa;
   - muros laterales;
   - edificio lindero sur;
   - líneas de calzada y vereda.
5. Exportar una cámara con focal, sensor, posición, rotación, cota y recorte documentados.
6. Validar primero con un modelo *clay* de la torre y volúmenes de los linderos.

**Criterio de aceptación:** las proyecciones del portón, linderos y basamento deben coincidir con sus referencias antes de incorporar materiales o vegetación generativa.

### 10.3.3 Máscaras obligatorias

| Máscara | Cobertura | Tratamiento |
|---|---|---|
| `M00_PRESERVE_FG` | Explanada, grava, césped, basalto, farolas, rampa, murete y gradas | Intocable; diferencia final de píxeles igual a cero fuera de variaciones globales expresamente aprobadas |
| `M01_GATE_HOLDOUT` | Portón, rejas, pilares, muros y alumbrado | Holdout frontal, conservando transparencias y detalles finos |
| `M02_TREE_ALPHA` | Tronco, ramas y hojas del gran árbol | Alpha Matte semitransparente; sin recorte duro ni halo de cielo |
| `M03_NEIGHBOR_SOUTH` | Edificio existente de Parcela 17 | Preservación y oclusión de la torre donde corresponda |
| `M04_TOWER_INSERT` | Volumen completo de Torre Edmon | Única zona arquitectónica principal de inserción |
| `M05_NORTH_CONTEXT` | Vivienda baja, barranca y apertura norte | Control de profundidad; sin bloquear balcones |
| `M06_SKY_RIVER` | Cielo y fondo de agua | Ajuste mínimo; prohibido reubicar el río o sustituir el contexto para mejorar la composición |

### 10.3.4 Orden de compositing

El orden lógico será:

```text
Background Plate original
→ cielo/fondo solo donde sea imprescindible
→ Torre Edmon y linderos nuevos
→ edificio lindero sur como oclusor
→ gran árbol con alpha de ramas y hojas
→ portón, rejas y muros como holdouts
→ explanada, rampa, basalto y gradas preservadas
→ integración tonal y control final
```

La torre debe quedar detrás del árbol incluso en huecos pequeños entre hojas. No se acepta una máscara de copa simplificada que produzca un contorno de “recorte de papel”.

### 10.3.5 Inserción arquitectónica

- Utilizar el modelo BIM/CAD o una masa 3D derivada de planos, no dimensiones inferidas por el prompt.
- Mantener los `21,00 m` de frente y la posición de ambas parcelas.
- Modelar la pendiente del basamento y sus tres accesos diferenciados.
- Reproducir 13 repeticiones tipo, sin variaciones arbitrarias de losa o altura.
- Resolver el piso 14.º como remate específico, no como una planta tipo adicional.
- Mantener balcones norte y fachada Este en su orientación real.
- Generar pases de belleza, alpha, profundidad, normales, ID de materiales y oclusión ambiental.
- Emplear *shadow catchers* solo sobre superficies cuya reconstrucción esté autorizada; no proyectar sombras inventadas sobre elementos preservados si contradicen la placa.

### 10.3.6 Iluminación y correspondencia cromática

La dirección solar no debe declararse “real” únicamente por la hora aparente de la imagen. Debe deducirse de sombras, brillos y balances de la placa o calcularse con fecha y hora conocidas.

**Modo recomendado — Match Plate:**

- Igualar exposición, contraste, balance de blancos y dureza de sombras de la captura.
- Integrar el contraluz únicamente si está presente en el original.
- Mantener reflejos de cielo coherentes con la orientación de las barandas.
- Evitar que todas las ventanas tengan el mismo brillo o temperatura.

**Variante opcional — Golden Hour:**

- Contraluz cálido desde O/ONO, coherente con una tarde y con la dirección general de la vista.
- Iluminación de borde sobre losas y columnetas, sin quemar las fachadas.
- Interiores seleccionados a `2700–3000 K`, con intensidad moderada.
- Esta variante es **dirección de arte**, no evidencia de las condiciones originales de Street View. No debe alterar globalmente las zonas intocables sin aprobación.

### 10.3.7 Uso de inpainting y ControlNet

El render alineado debe funcionar como control principal. Como valores iniciales, sujetos al software utilizado:

- ControlNet Depth: peso orientativo `0,75–0,90`.
- Lineart/Canny del render: `0,60–0,80`, sin permitir que las rejas o ramas deformen las losas.
- Inpainting restringido a `M04_TOWER_INSERT` y a pequeñas zonas de integración.
- Denoise bajo en retoques de borde; no aplicar regeneración global.
- Fuera de la máscara autorizada: preservación estricta del original.

El prompt controla materiales y atmósfera; **las dimensiones, niveles y oclusiones los controla el modelo 3D**.

---

## 10.4 Receta maestra de prompting y validación Red-Team

### 10.4.1 Prompt maestro positivo

```text
CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO. Photorealistic architectural
photo-insertion of the future Torre Edmon, Beato Roque González 414,
Posadas, Misiones, Argentina, seen from the upper esplanade of Anfiteatro
Manuel Antonio Ramírez.

Preserve the real background plate exactly. Foreground: dark compacted
earth and gravel esplanade; grass and dark basalt rubble-stone retaining
wall with brick coping and white globe lamps on the left; pale concrete
ramp and low parapet on the right; the real upper curved concrete
amphitheatre seating in light blue-grey at the right edge. Preserve the
real metal bar gate, low ochre-terracotta brick walls and piers, street
lamp, sloping street, sidewalks and all existing trees. The river remains
only as a distant lateral glimpse at the right, behind vegetation and
the amphitheatre context.

Insert Torre Edmon behind the gate and behind the large central tree,
on its real 21.00 m wide plot, between the existing small southern
neighbour building and the lower northern slope. Sloping base: pedestrian
ramp on the south side, central stair with exactly seven rises, entrance
portico marked 414, double-height lobby, and a lower one-level vehicular
access on the north side.

Above the base: exactly thirteen identical apartment levels, floors 1
through 13. East façade facing Beato Roque González with slender vertical
white fins and kitchen/bedroom openings. Foreshortened north side with
continuous 12.24 m × 2.78 m cantilevered glass-railing terrace balconies projecting towards the right (North, facing the Río Paraná). Crown at the 14th floor: Rooftop Terrace with S.U.M. social lounge, Infinity Pool, and Gym with architectural pergola and full glazing facing the river. Keep the existing 3-story southern neighbor building on the left (exposed brick ground floor, three levels of olive-moss continuous balconies and brown wooden shutters) reaching only up to the ~2nd/3rd floor of Torre Edmon. Full-Frame 20–24mm Tilt-Shift lens (+12mm vertical shift), two-point perspective with strictly parallel verticals, golden-hour western backlight matching the real Street View plate, warm 2700K interior architectural lighting, 8k photorealistic ArchViz.
```

### 10.4.2 Prompt maestro negativo

```text
invented amphitheatre, amphitheatre on the wrong side, building in front of the tree, tree removed, missing exit gate, missing amphitheatre bleachers on the right, missing 3-story neighbor building on the left, tall neighbor building blocking balconies on the right, SUM on the ground floor front, stepped setbacks on upper floors, corner chamfered building, river in front of the East entrance facade, wide-angle barrel distortion, converging verticals, CGI plastic foliage, cartoon textures.
```

### 10.4.3 Checklist Red-Team de Validación Pre-Entrega (`8 Invariantes Geométricas`)

| # | Gate / Invariante | Criterio de Aceptación Estricto | Estado en Sistema V3.4 |
|---|---|---|---|
| **G1** | **Ubicación de Cámara (`-27.3538357, -55.8935637`)** | Cámara dentro de la Explanada Superior del Anfiteatro mirando al Oeste-Noroeste (`Yaw 292°–312°`) hacia el acceso de Torre Edmon `N° 414`. | **ADQUIRIDO** |
| **G2** | **Borde Derecho (`Gradas del Anfiteatro`)** | En el sector derecho se visualizan la rampa de hormigón y **la parte superior de las gradas curvas del Anfiteatro Manuel A. Ramírez** con el brillo del Río Paraná detrás de la arboleda. | **ADQUIRIDO** |
| **G3** | **Centro-Plano Medio (`Portón + Gran Árbol`)** | El portón metálico de salida a la calle Beato Roque González y, justo al frente cruzando la calle, **el gran árbol emplazado frente a la entrada del edificio**, actuando como máscara de oclusión orgánica (`Alpha Matte`) delante de los pisos bajos. | **ADQUIRIDO** |
| **G4** | **Borde Izquierdo (`Edificio de 3 Plantas + Muro de Piedra`)** | En primer plano izquierdo el muro de piedra mora/basalto de la explanada; cruzando la calle a la izquierda (Sur, Parcela 17), **el pequeño edificio de 3 plantas** (`PB ladrillo + 3 niveles de balcones verde oliva y persianas`), cuya altura llega solo al `~2°/3° piso` de Torre Edmon. | **ADQUIRIDO** |
| **G5** | **Programa Vertical Exacto de Torre Edmon** | Basamento en pendiente (rampa izquierda, escalera central de 7 alzadas + Hall Doble Altura `N° 414`, acceso vehicular derecho más abajo) + **13 plantas iguales de departamentos (`Pisos 1° a 13°`)** + **Piso 14° Terraza (`S.U.M., Piscina Infinita y Gym`) en el tope superior**. | **ADQUIRIDO** |
| **G6** | **Orientación de Fachadas y Balcones** | Se ve de frente/escorzo la **fachada Este** (con sus columnetas blancas sobre Beato Roque González) y hacia la **derecha (Norte)** la proyección de los **13 balcones terraza de `12,24 × 2,78 m`** mirando al Río Paraná. | **ADQUIRIDO** |
| **G7** | **Despeje del Lindero Norte (Derecha abajo)** | La vivienda baja de 2 plantas al Norte queda oculta o muy abajo en la pendiente de la calle, muy por debajo del Piso 1° y separada horizontalmente por el ancho del acceso vehicular (`0%` obstaculización). | **ADQUIRIDO** |
| **G8** | **Óptica Tilt-Shift (`20–24 mm`, Verticales Paralelas)** | Fuga de 2 puntos con aristas verticales perfectamente paralelas de piso 1° a 14° y contraluz vespertino cálido sincronizado con el fotograma real de Street View. | **ADQUIRIDO** |
