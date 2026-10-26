# DICTAMEN Y RELEVAMIENTO FORENSE INTEGRAL  
## RED-TEAM Multidisciplinario — Torre Edmon / Fideicomiso Costa Posadas  
**Posadas, Misiones | Revisión de verdad geométrica para regeneración integral de renders**

> **Dictamen principal:** la tanda anterior queda **invalidada como representación del proyecto**. Los errores no son cinco defectos independientes de encuadre o postproducción: derivan de una falla común de georreferenciación, lectura del Norte CAD y construcción del contexto.  
> La corrección exige **rehacer la escena madre**, no rotar renders terminados ni desplazar el Anfiteatro visualmente hasta que “parezca” correcto.
>
> La orientación, la posición Este/Oeste de las unidades, la lateralidad del acceso y el signo de `uy` quedan **bloqueados**. Las superficies comerciales no se fuerzan a coincidir con áreas parciales de pisos CAD, porque miden cosas distintas.

### Convención de evidencia utilizada

| Marca | Significado |
|---|---|
| **C** | Confirmado directamente por coordenadas, áreas, textos o bloques suministrados. |
| **P** | Programa explícitamente ordenado por el comitente; debe representarse, aunque el extracto JSON no contenga todas sus cotas. |
| **I** | Inferencia geométrica sólida, pero sin rótulo de ambiente en el extracto. No se convierte en cómputo definitivo. |
| **V** | Debe verificarse contra el rótulo o la geometría completa del PDF/DXF antes de cerrar documentación técnica. |

**Advertencia metrológica:** `dims_3900` y `dims_7800` están vacíos. Por tanto, las cotas siguientes proceden de **bounding boxes y polígonos**, expresadas con precisión de milímetros, no de líneas de cota arquitectónicas. No se inventan espesores, alturas, longitudes de rampa, cabinas, paliers ni superficies no contenidas en la evidencia.

---

# 1. SISTEMA DE VERDAD, ORIENTACIÓN Y CONTROL DE LOS DOS JUEGOS CAD

## 1.1. Orientación inquebrantable de `PLANTA_TIPO_OFICIAL_A05.pdf` / `kury_clean.dxf`

El plano **no está dibujado con el Norte hacia arriba**. El Norte y el Río Paraná apuntan hacia `-Y_CAD`.

| Dirección en pantalla CAD | Dirección territorial | Consecuencia |
|---|---|---|
| **Arriba del plano / `+Y_CAD`** | Sur, alejándose del río | Sectores posteriores de servicio y equipamiento técnico hacia el Sur. |
| **Abajo del plano / `-Y_CAD`** | Norte / Río | Frente de balcones y espacios sociales hacia el Norte dibujado. |
| **Izquierda / `-X_CAD`** | **Este / Sureste** | **Unidad A**, Calle Beato Roque González y Anfiteatro. |
| **Derecha / `+X_CAD`** | **Oeste / Noroeste** | **Unidad B**, hacia Calle Ángel Acuña. |

### Registro nominal de unidades

| Unidad | Posición en CAD | Orientación real | Superficie comercial informada | Relación territorial |
|---|---|---|---:|---|
| **A** | Izquierda | **Este / Sureste** | **218 m² com.** | Beato Roque González / Anfiteatro |
| **B** | Derecha | **Oeste / Noroeste** | **217 m² com.** | Calle Ángel Acuña |
| **Total A+B** | — | — | **435 m² com.** | Dos unidades por planta |
| **Diferencia A−B** | — | — | **+1 m²; +0,4608 % respecto de B** | No equivale a una diferencia neta de pisos CAD |

**Regla de lectura:** los juegos `3900` y `7800` **no son “Unidad A” y “Unidad B”**. Cada juego contiene geometría de ambas unidades. Intercambiar esos juegos o asignar el izquierdo a B reproduce el Error 2.

## 1.2. Origen local recomendado

Se adopta como origen de control del juego `3900` la inserción de `A$C0EB6752A`, capa `A_Ejes Terreno`:

```text
O3900 = (3898.010 ; 337.350)
u = X_CAD − 3898.010
v = Y_CAD − 337.350
```

El eje `+u` apunta a la derecha CAD, es decir, hacia el Oeste real; el eje `+v` apunta hacia el Sur real.

| Elemento de control | Coordenada CAD | Coordenada local aproximada |
|---|---:|---:|
| Inserción de ejes `3900` | `(3898.010 ; 337.350)` | `(0 ; 0)` |
| Cara/inserto exterior de referencia A | `X = 3908.360` | `u = 10.350 m` |
| Eje de simetría social A/B | `X = 3922.105` | `u = 24.095 m` |
| Cara/inserto exterior de referencia B | `X = 3935.850` | `u = 37.840 m` |
| Inicio de pisos de balcones Norte | `Y = 341.204` | `v = 3.854 m` |
| Línea Sur repetida de mampostería | `Y = 358.320` | `v = 20.970 m` |
| Equipamiento técnico más austral listado | `Y = 363.340` | `v = 25.990 m` |

El eje de simetría se obtiene de pares especulares exteriores:

```text
X_espejo = (3908.360 + 3935.850) / 2 = 3922.105
```

Ejemplo de control: el sillón A en `X = 3909.130` se refleja en `X = 3935.080`, que coincide exactamente con el sillón B. La simetría funciona en el espacio social, pero **se interrumpe en la franja central y en la parte de servicio**.

## 1.3. Concordancia entre los juegos `3900` y `7800`

Los contornos globales demuestran que `7800` es una instancia trasladada del mismo sistema de proyecto, con modificaciones locales:

```text
T 7800 → 3900:
X3900 = X7800 − 3917.230
Y3900 = Y7800 − 333.473
Z     = Z
```

Controles:

| Elemento | Juego `3900` | Juego `7800` | Resultado |
|---|---|---|---|
| Contorno global, mínimo | `(3927.290 ; 337.350)` | `(7844.520 ; 670.823)` | Coincide al aplicar `T`, salvo redondeo de 1–3 mm |
| Contorno global, máximo | `(3941.235 ; 366.620)` | `(7858.465 ; 700.093)` | Coincide |
| Origen de ejes | `(3898.010 ; 337.350)` | `(7815.240 ; 670.820)` | Concordancia de origen |
| Mampostería exterior B | `X = 3936.790` | `X = 7853.…` según familia/inserto | Debe controlarse por elemento, no por similitud visual |

**Hard Lock de interoperabilidad:** antes de comparar ambientes, áreas o instalaciones, todo elemento `7800` debe transformarse con `T`. Comparar coordenadas absolutas sin esta traslación produce falsas diferencias de casi 3.917 m en X y 333 m en Y.

## 1.4. Huellas globales CAD: qué miden y qué no miden

Ambos juegos contienen los mismos dos polígonos globales de referencia:

| Polígono | Ancho de bbox | Alto de bbox | Área real del polígono | Uso autorizado |
|---|---:|---:|---:|---|
| `A_En vista` exterior | **13.945 m = 13.945 mm** | **29.270 m = 29.270 mm** | **261,40 m²** | Control de huella/perímetro irregular |
| `A_En vista` interior | **13.544 m = 13.544 mm** | **28.870 m = 28.870 mm** | **249,83 m²** | Control de segundo contorno |
| Diferencia exterior−interior | **401 mm** | **400 mm** | **11,57 m²** | No interpretar automáticamente como muros |

El área del bbox exterior sería aproximadamente `408,17 m²`, muy superior al área real `261,40 m²`. Esto demuestra que el contorno es irregular o contiene grandes sustracciones.

> **Prohibido:** asignar `261,40 m²` o `249,83 m²` a una unidad comercial, sumarlos a A+B, o calcular el coeficiente `218/261,40` como rendimiento. El JSON no vincula esos contornos con el cuadro de superficies comerciales.

---

# 2. PLANTA TIPO: AUTOPSIA DE UNIDADES A Y B, SERVICIO, NÚCLEO E INSTALACIONES

## 2.1. Estructura general comprobada

La organización compatible con las coordenadas es:

1. **Norte dibujado / `-Y`: frente de balcones y espacio social.**
2. **Zona intermedia:** estar/comedor, cocina y circulaciones, con sectores de instalaciones.
3. **Franja central:** pérdida de simetría, distribución de servicios, lavaderos independientes y conexión con núcleo.
4. **Sur dibujado / `+Y`:** dormitorios y sectores húmedos posteriores, con equipamiento y tendidos hacia el Balcón Técnico.
5. **Núcleo común:** Palier Técnico Central, Caja de Escalera Presurizada, dos ascensores y sus paliers privados, según programa **P**. El extracto no aporta suficientes inserciones para fijar sus cuatro cerramientos con precisión milimétrica.

## 2.2. Balcones del frente: geometría idéntica A/B

Capa `c-PISOS`, juego `3900`:

| Parámetro | Unidad A — Este | Unidad B — Oeste |
|---|---:|---:|
| `xmin` | 3907.803 | 3923.961 |
| `xmax` | 3920.254 | 3936.412 |
| `ymin` / `ymax` | 341.204 / 343.985 | 341.204 / 343.985 |
| Ancho | **12.451 m = 12.451 mm** | **12.451 m = 12.451 mm** |
| Profundidad de bbox | **2.781 m = 2.781 mm** | **2.781 m = 2.781 mm** |
| Área CAD | **33,82 m²** | **33,82 m²** |
| Centro | `(3914.510 ; 342.720)` | `(3929.700 ; 342.720)` |

- Separación libre entre ambos bboxes:  
  `3923.961 − 3920.254 = 3.707 m`.
- Suma de ambos pisos de balcones: **67,64 m²**.
- Las familias `A_En vista II` registran bandas de `12.253`, `12.203`, `12.153` y `12.103 m`, con profundidades decrecientes de `1.125`, `1.075`, `1.025` y `0.975 m`. Son elementos de borde/vista escalonados; **no deben sustituir al polígono de piso de 33,82 m²**.

**Hard Lock:** los balcones miran al **Pasaje de la continuación de la Calle Rocha (8)**. No se les puede insertar un hall de acceso, una rampa vehicular o una escalera pública como si ese frente fuese Beato Roque González.

## 2.3. Espacio social: igualdad aparente, diferencias reales

### Pisos y cielorrasos principales

| Medición | Unidad A | Unidad B | Diferencia / lectura |
|---|---:|---:|---|
| Piso social principal | **47,93 m²** | **47,93 m²** | Idéntico |
| Bbox del piso principal | 10.487 × 6.253 m | 10.487 × 6.253 m | 10.487 × 6.253 mm |
| Piso social lateral/central | **15,52 m²** | **15,14 m²** | A tiene **+0,38 m²** |
| Bbox de esa franja | 3.136 × 6.206 m | 3.136 × 6.206 m | La diferencia está en la geometría interior |
| Suma de ambas piezas, sin otros recintos | **63,45 m²** | **63,07 m²** | No es superficie comercial |
| Cielorraso aplicado social | **57,58 m²** | **57,93 m²** | B tiene **+0,35 m²** |
| Bbox de cielorraso | 13.412 × 6.150 m | 13.500 × 6.056 m | Perímetros no idénticos |

Las tres subdivisiones interiores repetidas del cielorraso social son:

| Subsector | A | B |
|---|---:|---:|
| Pieza mayor | **12,75 m²**; bbox 4.579 × 2.784 m | **12,71 m²**; bbox 4.565 × 2.784 m |
| Pieza intermedia | **9,85 m²**; bbox 3.540 × 2.784 m | **9,85 m²**; bbox 3.540 × 2.784 m |
| Pieza menor | **4,77 m²**; bbox 1.713 × 2.784 m | **4,77 m²**; bbox 1.713 × 2.784 m |

**Lectura forense:** no son dos departamentos perfectamente espejados con nombres distintos. La envolvente social es casi simétrica, pero B modifica su borde interior, cielorraso y franja central.

## 2.4. Parte privada y de servicio: comparación exhaustiva de recintos principales

Las denominaciones funcionales se limitan a lo demostrable. Donde no hay texto de ambiente, se utiliza “sector”.

| Sector geométrico | Unidad A — Este | Unidad B — Oeste | Diferencia relevante |
|---|---|---|---|
| Sector intermedio repetido | **14,52 m²**; bbox 4.984 × 3.306 m | **14,52 m²**; bbox 4.984 × 3.306 m | Igual |
| Franja intermedia Norte de dormitorios | **5,71 m²**; bbox 4.169 × 1.398 m | **5,71 m²**; igual bbox | Igual |
| Pieza Sur principal | **22,29 m²**; bbox 6.020 × 4.880 m | **23,01 m²**; bbox 6.020 × 5.510 m | B: **+0,72 m²** y 630 mm más de profundidad de bbox |
| Cielorraso de esa pieza | **22,63 m²** | **23,65 m²** | B: **+1,02 m²** |
| Franja Sur terminal | **6,34 m²**; bbox 4.487 × 1.444 m | **6,34 m²**; igual bbox | Igual |
| Pieza interior A / reorganización B | **13,27 m²**; bbox 3.979 × 4.885 m | B utiliza una distribución distinta | No espejar |
| Cielorraso asociado | **13,23 m²**; bbox 3.964 × 4.887 m | — | — |
| Sector central A | **13,86 m²**; bbox 7.854 × 2.916 m | — | — |
| Cielorraso suspendido de yeso central | **13,37 m²**; bbox 7.752 × 2.655 m | Existe familia equivalente en `7800` | Capa `C-CIELORRASO SUSP YESO` |
| Sectores centrales B | — | **10,48 + 11,79 + 4,91 m²** | Distribución quebrada en tres piezas |
| Cielorrasos asociados B | — | **10,20 + 11,94 + 4,84 m²** | No intercambiar con A |
| Sector de servicio junto al núcleo, compatible con lavadero **I/P** | **7,57 m²**; bbox 2.526 × 3.685 m; cielorraso **6,75 m²** | **4,91 m²**; bbox 2.049 × 3.170 m; cielorraso **4,84 m²** | Confirmar rótulo funcional en PDF antes de cómputo |

### Otras piezas que no deben duplicarse en una suma

En A aparecen polígonos de `1,86` y `1,77 m²` en la misma región, con bboxes solapados y distinto `ymin`; B repite esa condición. También existen pisos de `3,32`, `7,12` y `8,59 m²` que se solapan o conectan con otros recintos.

> Estos polígonos pueden representar terminaciones, huecos, umbrales o sectores alternativos. **No se suman automáticamente.** Un render debe utilizar la topología cerrada, no una “sopa” de todas las caras activadas simultáneamente.

## 2.5. Diferencias funcionales que el modelo 3D debe conservar

| Componente | Tratamiento correcto |
|---|---|
| Espacio social A/B | Puede partirse de una matriz especular alrededor de `X = 3922.105`. |
| Balcón A/B | Misma área y profundidad; no inventar un balcón mayor por la diferencia comercial de 1 m². |
| Franja central | Modelarla separadamente para A y B. |
| Dormitorio/pieza Sur B | Conservar su mayor profundidad: bbox 5.510 m frente a 4.880 m en A. |
| Lavadero A | Independiente de B; sector candidato de 7,57 m² y conexión con núcleo. |
| Lavadero B | Independiente; no convertirlo en un lavadero compartido ni copiar el de A. |
| Baños/cocinas | Reconstruir por `A_Sanitarios`, `A_Equipamiento`, `A_Mampostería` y shafts, no por mobiliario suelto. |
| Plenos Norte | Mantener bandas técnicas y descargas hacia el Norte, sin convertirlas en ventanas habitables. |
| Balcón Técnico Sur | Común, separado visual y funcionalmente de los balcones de uso residencial. |
| Sala de condensadoras VRV | Al Sur; no confundir condensadoras exteriores con evaporadoras interiores. |

## 2.6. Instalaciones y shafts: coordenadas de control

Las inserciones `CAÑO 1_25` aparecen en `INSTAL PRIMARIA`, `INSTAL AGUA FRIA`, `INSTAL VENTILACION` e `INSTAL PLUVIAL`. No constituyen por sí solas el diámetro real del shaft: `1_25` es el nombre del bloque.

### Unidad A — juego `3900`

| Posición funcional | Primaria | Ventilación | Agua fría |
|---|---|---|---|
| Sur, cerca de `Y ≈ 358` | `(3911.03 ; 358.11)` | `(3911.03 ; 357.97)` | `(3911.03 ; 357.85)` |
| Sector intermedio `Y = 353.03` | `(3911.10 ; 353.03)` | `(3911.22 ; 353.03)` | `(3910.99 ; 353.03)` |
| Núcleo interior `Y = 354.24` | `(3918.98 ; 354.24)` | `(3919.10 ; 354.24)` | `(3918.87 ; 354.24)` |
| Sector social/servicio `Y ≈ 348.68` | `(3921.88 ; 348.69)` | `(3922.00 ; 348.68)` | `(3919.77 ; 348.68)` |

### Unidad B — juego `3900`

| Posición funcional | Primaria | Ventilación | Agua fría |
|---|---|---|---|
| Sur | `(3933.18 ; 358.11)` | `(3933.19 ; 357.97)` | `(3933.19 ; 357.85)` |
| Sector intermedio | `(3933.11 ; 353.03)` | `(3933.00 ; 353.03)` | `(3933.23 ; 353.03)` |
| Servicio central B | `(3925.86 ; 352.44)` | `(3925.86 ; 352.33)` | `(3925.86 ; 352.26)` |
| Franja central | `(3922.33 ; 348.69)` | `(3922.22 ; 348.68)` | `(3922.44 ; 348.68)` |

### Pluviales

- Colector/bajada central: `INSTAL PLUVIAL` en `(3922.66 ; 354.24)`.
- Puntos Norte en `Y = 343.91`:  
  `X = 3908.65`, `3918.56`, `3925.66` y `3930.87`.

**Hard Lock MEP:** ninguna bajada pluvial puede desaparecer porque “ensucia” el render. Deben resolverse dentro de plenos, conductos o sectores técnicos coherentes.

## 2.7. Balcón Técnico Sur y climatización

El bloque `RSTYJHG`, capa `_A.A._EQUIPOS`, ubica equipamiento al Sur de la zona residencial:

| Grupo | Textos/posiciones representativas |
|---|---|
| Lado A / Este | `25x25` en `X = 3906.59–3914.04`; `30x25` en `X = 3906.81`, `3909.05`, `3911.85`; `Y = 357.85–363.34` |
| Lado B / Oeste | `25x25` en `X = 3917.40–3924.84`; `30x25` en `X = 3920.22`, `3923.02`, `3925.26`; mismas bandas Y |
| Equipos mayores | Dos cotas con texto `180x100x60` |

Las etiquetas `20x20`, `25x25` y `30x25` deben tratarse como equipamiento/grillas según el bloque de origen; no se les asigna potencia ni función sin leyenda. Las medidas `180x100x60` son compatibles con baterías de condensación en centímetros, pero no autorizan a inventar marca, cantidad total por torre o capacidad frigorífica.

`EVAPORADORAS VRV` y los bloques equivalentes `*U116`, `*U117`, `*U118` contienen 13.298 entidades y referencias de capacidades. **Son evaporadoras interiores**: ubicarlas en la sala exterior de condensadoras sería un error técnico adicional.

## 2.8. Núcleo común: evidencia y límites de precisión

| Programa exigido | Evidencia | Dictamen |
|---|---|---|
| Palier Técnico Central | Franja central geométrica e instalaciones | Debe mantenerse independiente de los lavaderos A/B. Su polígono definitivo requiere el núcleo completo. |
| Caja de Escalera Presurizada | `e-pt` y `56TY` contienen `A_Escalera` y `A_Estructura` | La presurización es **P**; no se ve un conducto dimensionado en el JSON. No inventar su sección. |
| Dos ascensores | Programa **P**; `57TY` contiene tres textos `BOTONERA` | Modelar dos equipos y sus paliers privados; no deducir que tres botoneras equivalen a tres ascensores. |
| Paliers privados | Programa **P** | No abrirlos directamente a living, lavadero o Balcón Técnico. |
| Plenos/parrillas Norte | Bandas técnicas, pluviales y ventilación | Coordinar en fachada Norte sin fingir ventilación natural de todos los baños. |
| Balcón Técnico Común Sur + VRV | `RSTYJHG` y equipos al Sur | Confirmado como zona técnica; baranda, mantenimiento y acceso deben ser modelados. |

### Geometría de bloques útil para control

| Bloque/capa | Bbox o área | Interpretación permitida |
|---|---|---|
| `e-pt` / `A_Escalera` | 2.585 × 1.200 m; área 2,95 m² | Pieza de escalera, no caja completa |
| `e-pt` / `A_Estructura` | 5.051 × 2.605 m; área 2,46 m² | Estructura asociada |
| `56TY` | Repite piezas de 2.585 × 1.200 m y 5.051 × 2.605 m | Familia afín; no duplicarla ciegamente |
| `57TY` / estructura | 2.204 × 2.605 m; área 5,74 m² | Geometría de núcleo/transporte a coordinar |
| `57TY` / segundo contorno | 2.004 × 2.205 m; área 4,42 m² | No asimilar automáticamente a cabina útil |
| `57TY` / revoques | 2.244 × 2.645 m; área 5,77 m² | Envolvente de referencia |

## 2.9. Modificaciones específicas del juego `7800`

Tras aplicar `T`, se comprueba que no es una copia idéntica:

1. Los contornos globales `261,40/249,83 m²` se mantienen.
2. Cambian los polígonos `A_En vista II` del frente, con profundidades de hasta **6.850 mm** y áreas como **38,71**, **55,27**, **46,31**, **51,26** y **50,64 m²**.
3. Los sanitarios repetidos cambian de:
   - `3900`: bbox **1.832 × 0.537 m**, área **0,91 m²**.
   - `7800`: bbox **1.628 × 0.523 m**, área **0,81 m²**.
4. Se incorporan polígonos de capas `0.1` y nuevos revoques centrales.
5. En ventilación aparecen puntos adicionales en `7800`, entre ellos `(7842.87 ; 677.39)` y `(7852.79 ; 677.13)`.

**Conclusión:** el modelador no puede utilizar `3900` como bloque único para todas las plantas ni `7800` como simple duplicado. Deben registrarse como **variantes de planta dentro del mismo sistema de coordenadas**.

## 2.10. Áreas CAD frente a áreas comerciales

| Magnitud | A | B | Uso |
|---|---:|---:|---|
| Superficie comercial | **218 m²** | **217 m²** | Dato de proyecto/comercial |
| Pisos sociales principales + franja | **63,45 m²** | **63,07 m²** | Geometría parcial neta |
| Balcón `c-PISOS` | **33,82 m²** | **33,82 m²** | Área CAD específica |
| Contorno global de referencia | 261,40 / 249,83 m² | 261,40 / 249,83 m² | No asignado comercialmente |
| Suma autorizada para obtener 218/217 | **No** | **No** | Faltan criterios de cómputo y cierre de recintos |

La diferencia comercial de 1 m² no se localiza forzadamente en el balcón, el living o un dormitorio. El modelo debe reproducir la geometría; el cuadro comercial se conserva como documento independiente.

---

# 3. FACHADA LATERAL DE ACCESO, IMPLANTACIÓN Y RELACIÓN URBANA

## 3.1. Jerarquía territorial correcta

| Frente/lateral | Elementos que le pertenecen | Elementos prohibidos |
|---|---|---|
| **Lateral Este/Sureste — Calle Beato Roque González N.º 414** | Acceso peatonal, escalera peatonal, rampa al 10 %, Patio del Árbol Patrimonial, Hall de Entrada, acceso vehicular a PB/Entrepiso y acceso vehicular independiente a Subsuelo | Balcones del frente residencial como sustituto del acceso; hall volcado al río |
| **Frente de balcones — Pasaje de la continuación de Calle Rocha (8)** | Frente residencial, balcones A/B y relación visual con el espacio público | Portería principal inventada, rampas de cocheras o Patio del Árbol como acceso |
| **Este / costado de torre** | **Anfiteatro Manuel Antonio Ramírez** | Anfiteatro al Oeste o al lado de Calle Ángel Acuña |
| **Norte / Río Paraná** | Costa, lámina de agua y horizonte lejano de Encarnación | Acceso principal o Encarnación como fachada cercana |
| **Oeste/Noroeste** | Unidad B y relación hacia Calle Ángel Acuña | Unidad A o Anfiteatro |

## 3.2. Secuencia peatonal obligatoria

La escena debe reconstruir, en este orden espacial y sin atajos:

```text
Calle Beato Roque González N.º 414
    → acceso peatonal lateral Este/Sureste
    → escalera peatonal y recorrido de rampa al 10 %
    → Patio del Árbol Patrimonial
    → Hall de Entrada
    → núcleo vertical común
```

Reglas:

- El **árbol patrimonial es un elemento fijo de implantación**, no un adorno movable para limpiar la perspectiva.
- La copa, el Patio y el Hall deben conservar su relación; no se puede ubicar el árbol dentro de una calzada vehicular.
- La