# 7. Adenda y Rectificación Normativa Completa  
## Estudio Maestro — Proyecto definitivo **Torre Edmon**

**Estado:** rectificación obligatoria y de aplicación inmediata.  
**Alcance:** geometría urbana, alzado sobre calle Beato Roque González, volumetría de Torre Edmon, relación con la barranca, sección de la Costanera, fuentes documentales, cámaras ArchViz y compuertas de control pre-entrega.  
**Prelación:** esta Sección 7 prevalece sobre toda lámina, croquis, prompt, descripción, cámara o inferencia anterior que contradiga sus disposiciones.

> **Regla de no invención dimensional:** las cotas absolutas, pendientes porcentuales, anchos de calzada y demás magnitudes no suministradas se mantienen como parámetros. Las dimensiones aproximadas indicadas para los linderos son envolventes de representación, no sustituyen un relevamiento planialtimétrico. Queda terminantemente prohibido completar los datos faltantes mediante proporciones estimadas de una imagen.

---

## 7.1. Dictamen de auditoría, depuración documental y verdad volumétrica canónica

### 7.1.1. Resultado de la auditoría

Las siete observaciones del usuario quedan **aceptadas y elevadas a condición geométrica obligatoria**. No se tratan como preferencias estéticas ni como variantes opcionales de representación.

El estudio previo presentó dos clases de error:

1. **Errores de reconstrucción espacial del sitio:**  
   sobredimensionamiento y separación incorrecta de los linderos, inversión o atenuación de la pendiente, distribución equivocada de los accesos, ubicación prematura de la calle Rocha, omisión de la escalera pública de la barranca y simplificación incorrecta de la sección costanera.

2. **Contaminación documental del proyecto:**  
   recuperación de información del anteproyecto de 2017 como si describiera el proyecto definitivo, introduciendo un SUM en planta baja y un fuste escalonado en los pisos 11 a 13.

Ambos errores son materiales: modifican la morfología del edificio, su inserción urbana y la lectura de sus accesos. Ninguno puede corregirse únicamente mediante retoque visual.

### 7.1.2. Mecanismo de contaminación por los archivos `KURI_180220`

Los documentos:

- `KURI_180220-Superficies.pdf`
- `KURI_180220-p TIPO 11 13.pdf`

correspondían, para los extremos aquí discutidos, a una **etapa preliminar de julio de 2017**. Su infiltración en el modelo de trabajo pudo producirse por cuatro mecanismos concurrentes:

| Mecanismo | Efecto sobre la reconstrucción |
|---|---|
| Ausencia de segregación temporal y de estado de aprobación | Un plano preliminar compitió con documentación posterior sin una penalización suficiente. |
| Recuperación RAG por similitud léxica | Términos como “SUM”, “superficies”, “piso 11”, “piso 13” y “planta tipo” elevaron fragmentos obsoletos aunque no describieran el proyecto definitivo. |
| Transferencia indebida entre planta, alzado y render | Una distribución de anteproyecto se convirtió erróneamente en una instrucción volumétrica. |
| Persistencia de hipótesis en prompts y láminas derivadas | El falso SUM de PB y los retiros superiores se replicaron como si fueran hechos independientemente verificados. |

La similitud documental **no constituye vigencia**. Un plano antiguo puede seguir siendo útil como antecedente histórico, pero no puede definir la geometría actual sin una confirmación expresa de la fuente canónica.

### 7.1.3. Cuarentena y jerarquía de fuentes

Se dispone la siguiente clasificación:

| Fuente o conjunto | Estado para la geometría definitiva | Uso autorizado |
|---|---|---|
| Siete correcciones del usuario incorporadas en esta adenda | **CANÓNICO / VALIDADO EN SITIO POR EL USUARIO** | Geometría de linderos, pendiente, accesos, Rocha, escalera, barranca, Costanera y volumetría general. |
| `PLANTA_TIPO_OFICIAL_A05.pdf` | **CANÓNICO** para la planta tipo | Trece plantas residenciales iguales de semipisos A y B. |
| `02_ref`, `03_ref`, `05_ref`, `06_ref` | **CANÓNICO VISUAL** para fuste y contexto general | Fuste uniforme; ausencia de escalonamientos en pisos 11–13. |
| `09_ref`, `11_ref`, `16_ref` | **CANÓNICO VISUAL COMPLEMENTARIO** | Acceso, hall, relación del frente y lounge vidriado, según el encuadre disponible. |
| `25_ref`–`29_ref` | **CANÓNICO VISUAL** para coronación y amenities | Terraza superior, SUM/quincho, piscina infinita, solárium, gym y orientación de vistas. |
| `KURI_180220-Superficies.pdf` | **QUARANTINED / SUPERSEDED — Anteproyecto 2017**, para los extremos indicados | Solo historia del proyecto. Prohibido para afirmar “SUM en PB” o definir el programa definitivo. |
| `KURI_180220-p TIPO 11 13.pdf` | **QUARANTINED / SUPERSEDED — Anteproyecto 2017**, para los extremos indicados | Solo historia del proyecto. Prohibido para generar retiros o cambios de planta en pisos 11–13. |
| Figura 1 del informe de Leoni, cuando reproduzca el anteproyecto | **NO NORMATIVA para volumetría definitiva** | No puede prevalecer sobre las fuentes canónicas anteriores. |

La cuarentena no exige destruir los archivos. Exige **retirarlos del conjunto recuperable para generación y validación del proyecto actual**, conservando trazabilidad histórica.

**Metadatos mínimos de bloqueo RAG:**

```json
{
  "document_set": "KURI_180220",
  "stage": "anteproyecto_2017",
  "status": "QUARANTINED_SUPERSEDED",
  "current_geometry_allowed": false,
  "blocked_claims": [
    "SUM_en_planta_baja",
    "pisos_11_a_13_escalonados",
    "retiros_superiores_del_anteproyecto"
  ],
  "historical_reference_only": true
}
```

El filtro debe aplicarse **antes de la recuperación y nuevamente antes de generar la respuesta**. No basta con añadir una advertencia al final del documento.

### 7.1.4. Volumetría canónica de Torre Edmon

La secuencia vertical obligatoria es:

| Nivel | Programa y geometría obligatorios |
|---|---|
| Subsuelos | Cocheras y servicios, vinculados al acceso vehicular situado en el sector bajo del frente. |
| Planta baja | **Hall de acceso de doble altura**, recepción y estar/lounge vidriado hacia el frente Este; explanada exterior, rampa peatonal lateral izquierda y escalinata central. **No existe SUM en el frente de PB.** |
| Pisos 1.º a 13.º | **Trece plantas de departamentos iguales**, con semipisos A y B según `PLANTA_TIPO_OFICIAL_A05.pdf`. Fuste puro y uniforme, sin retiros escalonados en 11, 12 o 13. |
| Nivel 14 / coronación | **Terraza de amenities en el tope del edificio:** SUM/quincho social climatizado, piscina infinita, solárium y gimnasio, con vistas frontales panorámicas al Río Paraná. |

Quedan prohibidas las siguientes reconstrucciones:

- SUM o quincho ocupando el frente de planta baja.
- Corona formada por tres pisos residenciales retranqueados.
- Terraza de amenities desplazada a un podio frontal.
- Piscina infinita orientada hacia la calle o desvinculada de la vista al río.
- Reducción del número de plantas tipo o introducción de variaciones volumétricas no documentadas.
- Inferir una altura total en metros a partir de la cantidad de niveles: no se dispone aquí de alturas de piso verificadas.

---

## 7.2. Geometría exacta del alzado Este sobre calle Beato Roque González

### 7.2.1. Sistema paramétrico y criterio de cotas

Se adopta un eje longitudinal `x`, creciente de **Sur a Norte**, siguiendo el frente sobre calle Beato Roque González. El sentido Sur→Norte coincide con el descenso de la calle.

Definiciones:

- `L_S`: frente del edificio lindero Sur, aproximadamente **7,0–8,3 m**.
- `L_E = 21,00 m`: frente de Torre Edmon.
- `L_N`: frente de la vivienda lindero Norte, aproximadamente **6,0–7,5 m**.
- `C_V(x)`: cota de referencia de vereda/calle en cada sección.
- `C_H = ±0,000`: cota de referencia del hall, adoptada solo como datum gráfico local.
- `i(x) > 0`: pendiente de descenso hacia el Norte.

La relación obligatoria es:

\[
C_V(x_2)=C_V(x_1)-\int_{x_1}^{x_2} i(s)\,ds,
\qquad x_2>x_1
\]

Por tanto:

\[
C_{V,S} > C_{V,1} > C_{V,2} > C_{V,N}
\]

para los puntos sucesivos del recorrido. No se autoriza representar la calle horizontal, suavizarla hasta hacerla imperceptible ni invertir la pendiente.

**Las cotas absolutas y el porcentaje de pendiente deberán completarse con relevamiento.** Hasta entonces, los nombres `C_V0…C_V7` son variables controladas, no valores libres para el artista.

### 7.2.2. Secuencia longitudinal obligatoria

```text
SUR / PARTE ALTA
     │
     │  Edificio 3 plantas, frente angosto, en medianera
     │  L_S ≈ 7,0–8,3 m
     │
     ├─ Medianera Sur ─────────────────────────────────────┐
     │ TORRE EDMON — 21,00 m                              │
     │ [Rampa lateral Sur] [Escalinata central / N° 414]  │
     │                         [Acceso vehicular más abajo]│
     ├─ Medianera Norte / acceso vehicular ────────────────┤
     │ Vivienda 2 plantas, frente angosto                 │
     │ Parcela 9 / Casa N° 430 — L_N ≈ 6,0–7,5 m           │
     │
     │  PASANDO la vivienda:
     │  embocadura Pasaje / continuación Calle Rocha
     │  + inicio escalera pública zig-zag por la barranca
     ▼
NORTE / PARTE BAJA / BORDE DE BARRANCA
```

La calle Rocha **no puede dibujarse entre Torre Edmon y la vivienda Norte**, ni entre Torre Edmon y el edificio Sur. Los dos edificios linderos están apoyados en las respectivas medianeras del lote, sin franjas de separación inventadas.

### 7.2.3. Tabla cota por cota y tramo por tramo

| Estación / tramo | Posición paramétrica | Cota y pendiente | Geometría obligatoria | Representación prohibida |
|---|---:|---|---|---|
| **P0 — Comienzo del contexto Sur** | `x = 0` | `C_V0`; cota más alta del recorrido modelado | Inicio del edificio de departamentos de 3 plantas. | Vereda plana o edificio separado del conjunto. |
| **T1 — Lindero izquierdo Sur** | `0 ≤ x ≤ L_S`; `L_S ≈ 7,0–8,3 m` | `C_V(x)` desciende hacia el Norte | Tres plantas; lote y frente angostos; aproximadamente un tercio del ancho antes dibujado; apoyado directamente en la medianera Sur de Torre Edmon. | Bloque ancho, edificio aislado, retiro lateral o jardín entre ambos. |
| **P1 — Medianera Sur Torre Edmon** | `x = L_S` | `C_V1 < C_V0` | Contacto directo entre lindero Sur y Torre Edmon; comienzo del frente de 21 m. | Callejón, paso o separación ficticia. |
| **T2A — Rampa peatonal lateral izquierda** | `L_S ≤ x ≤ L_S+a` | Parte alta del frente; `C_V2 < C_V1` | Rampa peatonal junto al sector Sur; baranda de vidrio templado; cantero con **árbol preservado**; conexión gradual con la explanada de acceso. | Rampa a la derecha, acceso exclusivamente por escaleras o eliminación del árbol. |
| **T2B — Escalinata y pórtico N.º 414** | `L_S+a ≤ x ≤ L_S+b` | La vereda continúa descendiendo; el acceso peatonal resuelve el desnivel hasta `C_H` | Sistema central de escaleras con **7 alzadas**, pórtico N.º 414, explanada y Hall de Doble Altura. | PB de altura simple, SUM vidriado en el frente o escalinata sin relación con la pendiente. |
| **T2C — Acceso vehicular** | `L_S+b ≤ x ≤ L_S+21` | Sector bajo del frente; cota inferior a la de los accesos peatonales altos | Portón y rampas a cocheras en el sector Norte/derecho, aprovechando la cota inferior de calzada. | Cochera en el extremo Sur alto, portón centrado o vehículos cruzando la escalinata. |
| **P2 — Medianera Norte Torre Edmon** | `x = L_S+21` | `C_V5`, inferior a las cotas anteriores del frente | Contacto directo con la pequeña vivienda Norte, en la zona del acceso vehicular. | Pasaje Rocha intercalado en esta medianera. |
| **T3 — Lindero derecho Norte** | `L_S+21 ≤ x ≤ L_S+21+L_N`; `L_N ≈ 6,0–7,5 m` | `C_V6 < C_V5` | Vivienda de 2 plantas, frente reducido, `Parcela 9 / Casa N.º 430`, apoyada en medianera contra el acceso vehicular. | Vivienda larga, aislada, de tres o más plantas o separada por una calle. |
| **P3 — Límite Norte de la vivienda** | `x = L_S+21+L_N` | Próximo al extremo bajo de la calle | Final de la vivienda; recién después se abre el pasaje. | Rocha antes de la vivienda o frente a los 21 m de Torre Edmon. |
| **T4 — Extremo de calle / barranco** | `x > L_S+21+L_N` | `C_V7`, sobre el borde superior de la barranca | Embocadura del Pasaje/continuación de Calle Rocha y arranque de la escalera pública en zig-zag. | Calle continuando en meseta hasta la Costanera o bajada vehicular por la barranca. |

Los parámetros `a` y `b` delimitan los subtramos del frente, pero **no deben fijarse visualmente como tercios iguales**. Deben obtenerse del proyecto de accesos. La suma de los tres subtramos sí debe respetar:

\[
a + (b-a) + \bigl(21-(a+b)\bigr)
\quad\text{según la convención de estaciones adoptada}
\quad\Longrightarrow\quad
\text{longitud total del frente}=21{,}00\ \text{m}
\]

En la documentación de ejecución gráfica se utilizarán directamente las estaciones `x_R`, `x_E` y `x_V` verificadas, con:

\[
0 \le x_R < x_E < x_V \le 21{,}00\ \text{m}
\]

evitando ambigüedades de cómputo.

### 7.2.4. Adaptación del basamento

El basamento no es un prisma horizontal apoyado sobre una calle inclinada. Debe modelarse como una **transición topográfica y arquitectónica**:

- La explanada y el piso del hall mantienen su geometría arquitectónica.
- La rampa Sur resuelve una llegada peatonal progresiva.
- La escalera central concentra siete alzadas; sus descansos, barandas y dimensiones reglamentarias no se inventan ni se omiten.
- El acceso vehicular se sitúa aguas abajo de la pendiente, en el sector Norte.
- Los encuentros de muros, vereda, portón y rampas deben mostrar cotas compatibles, sin escalones accidentales ni rampas imposibles.
- La rampa peatonal no se confunde con la rampa vehicular.
- La altura de siete alzadas no puede extrapolarse a todo el desnivel entre los extremos de la calle.

La accesibilidad, los pendientes máximos, los descansos y las secciones de cocheras deberán verificarse contra la documentación ejecutiva y la normativa aplicable. Un render no constituye validación técnica de esos sistemas.

### 7.2.5. Vivienda Norte y servidumbre

La vivienda de `Parcela 9 / Casa N.º 430` se representa con:

- dos plantas;
- frente corto de aproximadamente `6,0–7,5 m`;
- apoyo directo en la medianera Norte;
- contacto urbano inmediato con el sector de acceso vehicular de Torre Edmon;
- altura subordinada a la Servidumbre Perpetua de Vista.

Ante las referencias `≤ 8,50 m / 9,00 m`, se adopta para visualización conservadora el límite **máximo de 8,50 m**, salvo que el instrumento jurídico pertinente demuestre de manera unívoca cuál de ambos valores gobierna y desde qué datum se mide. No se permite elegir `9,00 m` solo para mejorar una proporción gráfica.

### 7.2.6. Pasaje/Calle Rocha y escalera pública

La secuencia peatonal obligatoria al descender por Beato Roque González es:

1. edificio Sur de tres plantas;
2. frente de 21 m de Torre Edmon;
3. vivienda Norte de dos plantas;
4. **recién después**, embocadura del Pasaje/continuación de Calle Rocha;
5. extremo final de la calle, sobre el barranco;
6. acceso a la escalera pública en zig-zag.

El pasaje bordea el barranco hacia el Oeste, pasa por detrás de la vivienda de dos plantas y se relaciona con el frente de la fachada Norte de balcones de Torre Edmon. No debe sustituirse por un camino perimetral genérico.

La escalera:

- es peatonal y pública;
- nace en el borde superior, al final de la calle;
- desciende por el talud vegetado mediante tramos quebrados y descansos;
- desemboca en la vereda interna/Sur de la Costanera;
- debe ser visible en las vistas de barranca, no sugerida únicamente mediante una línea oculta;
- no se representa como rampa, camino vehicular ni escalinata recta monumental.

---

## 7.3. Sección transversal paramétrica de barranca y Av. Costanera Monseñor Kemerer

### 7.3.1. Cadena espacial y datum

La sección se ordena de **Sur a Norte**, desde la barranca hasta el Río Paraná. No se admite invertir el orden para mejorar la composición.

Se define:

- `C_P`: cota del paseo junto a la baranda Norte.
- `C_A`: cota del pelo de agua representado.
- `ΔR = C_P − C_A ≥ 1,50 m`.

El valor `1,50 m` es un **mínimo de desnivel**, no una autorización para fijar siempre exactamente 1,50 m.

```text
SUR                                                              NORTE / RÍO
Barranca → vereda angosta → estacionamiento + calzada → boulevard
         → segunda calzada → paseo amplio + bicisenda + baranda
         → talud tierra/piedras ↓ ≥1,50 m → Río Paraná
```

La escalera zig-zag conecta el extremo de Beato Roque González con la primera vereda, pero no reemplaza ninguna de las siete franjas.

### 7.3.2. Las siete franjas obligatorias

| N.º | Franja, Sur→Norte | Parámetros y cotas | Materialidad y contenido obligatorio |
|---:|---|---|---|
| **1** | **Barranca natural vegetada** | Sección variable según topografía; borde superior vinculado al final de la calle y pie vinculado a la vereda Sur | Talud natural con vegetación; escalera pública en zig-zag apoyada/adaptada al talud. Prohibido sustituirla por muro vertical continuo o terraplén liso. |
| **2** | **Vereda Sur angosta** | Ancho `W_VS`, pequeño y subordinado al espacio disponible contra la barranca | Vereda interna peatonal pegada al pie de la barranca; punto de llegada de la escalera. No convertirla en el paseo ancho con bicisenda. |
| **3** | **Estacionamiento + primera calzada de doble vía** | `W_E1` para estacionamiento/dársena y `W_C1` para circulación; cotas y pendientes longitudinales por relevamiento | Espacio de estacionamiento y calzada vehicular de doble vía del sector Sur/Este. No fundir ambos en una explanada sin marcas ni bordes. |
| **4** | **Boulevard/cantero central** | Ancho `W_B`; pequeño respecto del conjunto vial | Cantero con forestación predominantemente de **palmeras** e iluminación vial en altura. No sustituir por un bulevar ancho de copas forestales genéricas ni por una plaza. |
| **5** | **Segunda calzada de doble vía** | Ancho `W_C2` | Segunda calzada vehicular de doble vía, sector Norte/Oeste, separada de la primera por el bulevar. No omitirla ni convertir el sistema en una única avenida indiferenciada. |
| **6** | **Vereda Norte ancha de paseo** | `W_PN = W_BICI + 3,00 m aprox. de vereda peatonal + W_ENCUENTRES`, según proyecto | Bicisenda demarcada en **verde**, aproximadamente `3,00 m` de vereda peatonal y barandas metálicas costeras. La bicisenda y la vereda son bandas legibles, no una textura única. |
| **7** | **Talud costero y Río Paraná** | `C_A ≤ C_P − 1,50 m`; geometría del talud según ribera | Descenso mediante tierra y piedras/escollera-enrocado hasta el agua. La baranda queda arriba; no colocar una playa plana, muelle urbano o agua al nivel del paseo. |

### 7.3.3. Criterios de representación material

Para ArchViz, la lectura material debe distinguir, como mínimo:

- talud vegetado de barranca;
- pavimento peatonal de la vereda angosta;
- calzadas y sectores de estacionamiento;
- cantero central plantado;
- bicisenda verde claramente demarcada;
- franja peatonal de aproximadamente 3 m;
- baranda metálica continua, con sus encuentros;
- talud de tierra y piedra de granulometría visualmente diferenciada;
- plano de agua por debajo de la baranda.

Estas indicaciones materializan la descripción validada; **no constituyen especificación de obra**. Tipos de hormigón, espesores, granulometrías, resistencias, perfiles de baranda y especies exactas deben provenir de documentación técnica específica.

### 7.3.4. Perfil transversal de control

```text
Cota alta de barranca
       \  zig-zag peatonal
        \__/\/\__                         Palmeras + luminarias altas
                 \                              │
 Pie barranca → [vS][EST + CALZADA 1][BULEVAR][CALZADA 2]
                                                       │
                                    [BICISENDA VERDE][≈3 m PASEO][BARANDA]
                                                                  \
                                                                   \ tierra + piedras
                                                                    \ 
Pelo de agua Río Paraná  ____________________________________________● C_A
                                                         C_P − C_A ≥ 1,50 m
```

El perfil es esquemático: no define pendientes de obra ni cotas absolutas. Su función es impedir inversiones de orden y omisiones programáticas.

---

## 7.4. Recetas de cámara y compuertas pre-entrega

### 7.4.1. Principio de evidencia

Ninguna imagen individual puede validar por sí sola los siete puntos. La entrega mínima debe incluir un **set de evidencias complementarias**, con encuadres suficientes para inspeccionar geometría y no solo atmósfera.

Una vista artística no puede compensar la falta de una vista técnica. Toda compuerta funciona en modo **fail-closed**:

> Si un punto no es visible, está oculto, es ambiguo o contradice la adenda, el resultado se marca `FAIL`. No se presume correcto por ausencia de evidencia contraria.

### 7.4.2. Set mínimo de cámaras

| ID | Cámara y encuadre | Configuración recomendada | Debe demostrar |
|---|---|---|---|
| **CAM-E01** | Alzado Este ortográfico con ambos linderos y extremo de calle | Proyección ortográfica o perspectiva corregida; verticales controladas; sin recortar linderos | Frentes angostos, medianeras, fuste uniforme y ausencia de falso SUM en PB. |
| **CAM-E02** | Perspectiva peatonal desde el Sur, mirando cuesta abajo | Altura aproximada de observador peatonal; óptica moderada, sin gran angular extremo | Pendiente Sur→Norte, edificio Sur estrecho y apoyado, rampa lateral izquierda y árbol preservado. |
| **CAM-E03** | Perspectiva inversa desde el Norte/borde de barranca | Encuadre que incluya acceso vehicular, vivienda Norte y extremo de calle | Acceso vehicular en la cota baja, vivienda pequeña en medianera y Rocha después de ella. |
| **CAM-E04** | Detalle frontal del acceso N.º 414 | Perspectiva arquitectónica corregida; explanada completa visible | Siete alzadas, pórtico, Hall de Doble Altura, rampa peatonal y separación respecto del acceso de coches. |
| **CAM-N01** | Vista Norte/Rocha | Vista oblicua o axonométrica que muestre simultáneamente pasaje, vivienda y fachada Norte | Recorrido de Rocha hacia el Oeste y relación con balcones Norte, sin intercalar Rocha en las medianeras. |
| **CAM-B01** | Vista de barranca desde Costanera | Encuadre vertical amplio, con coronamiento y pie de barranca | Escalera pública en zig-zag, vegetación y desembocadura en vereda Sur. |
| **CAM-C01** | Corte transversal ortográfico de Costanera | Sección Sur→Norte; cotas `C_P`, `C_A` y `ΔR` visibles | Las siete franjas, doble calzada, bulevar, bicisenda verde, 3 m de paseo, baranda y desnivel mínimo al río. |
| **CAM-V01** | Axonometría general de volumetría | Altura suficiente para leer PB, fuste y coronación | PB de doble altura, 13 pisos iguales y nivel superior de amenities; sin escalonamientos 11–13. |
| **CAM-T01** | Terraza superior orientada al Río Paraná | Vista desde la coronación, con relación visual agua–piscina | SUM/quincho, piscina infinita, solárium y gym en el tope, con vista frontal al río. |
| **CAM-T02** | Cenital o axonométrica de coronación | Sin perspectiva que oculte la distribución | Amenities efectivamente sobre la torre, no sobre un podio frontal ni en PB. |

Las ópticas y alturas definitivas pueden ajustarse por encuadre, pero no mediante deformaciones que reduzcan la pendiente, estrechen artificialmente los linderos u oculten el nivel superior.

### 7.4.3. Instrucciones negativas de generación

Toda receta de render exterior debe incorporar, como restricciones y no como simple sugerencia:

```text
NO nivelar la calle Beato Roque González.
NO invertir la pendiente Sur→Norte.
NO separar los edificios linderos de las medianeras.
NO ensanchar el edificio Sur ni alargar la vivienda Norte.
NO ubicar la calle Rocha antes de la vivienda Norte.
NO omitir la escalera pública zig-zag.
NO colocar SUM, quincho, piscina o gym en planta baja.
NO escalonar ni retranquear los pisos 11, 12 y 13.
NO alterar la cantidad de 13 plantas residenciales iguales.
NO desplazar la terraza de amenities desde el tope de la torre.
NO representar la Costanera como una sola calzada con una sola vereda.
NO omitir el estacionamiento, el bulevar de palmeras, la bicisenda verde,
la vereda de unos 3 m, la baranda o el talud de tierra y piedras.
NO poner el agua del río al nivel del paseo: desnivel mínimo 1,50 m.
```

Los *negative prompts* no sustituyen la inspección: una imagen puede incumplir la instrucción aunque el texto sea correcto.

### 7.4.4. Compuertas duras de aceptación

| Compuerta | Condición de aprobación | Evidencia mínima | Fallo automático |
|---|---|---|---|
| **G01 — Lindero Sur** | Edificio de 3 plantas, frente `≈7,0–8,3 m`, apoyado en medianera Sur | CAM-E01 + CAM-E02 | Bloque ancho, separación, frente excesivo o cantidad de plantas incorrecta. |
| **G02 — Pendiente y accesos** | Descenso Sur→Norte; rampa peatonal izquierda; escalera central de 7 alzadas; pórtico N.º 414; cocheras más abajo a la derecha | CAM-E02 + CAM-E03 + CAM-E04 | Calle plana/invertida, accesos intercambiados, vehículos en el sector alto o PB sin doble altura. |
| **G03 — Lindero Norte** | Vivienda de 2 plantas, frente `≈6,0–7,5 m`, en medianera contra acceso vehicular; altura compatible con servidumbre | CAM-E01 + CAM-E03 | Vivienda alargada, aislada, excesiva en altura o separada por Rocha. |
| **G04 — Rocha y barranca** | Rocha comienza pasando la vivienda, al final de la calle; recorrido hacia el Oeste; escalera zig-zag hasta Costanera | CAM-N01 + CAM-B01 | Rocha entre medianeras, escalera recta omitida o desembocadura incorrecta. |
| **G05 — Volumetría canónica** | PB de doble altura + 13 plantas iguales + nivel superior de amenities | CAM-V01 + CAM-T01 + CAM-T02 | SUM en PB, retiros 11–13, amenities en podio o número de niveles alterado. |
| **G06 — Amenities y río** | SUM/quincho, piscina infinita, solárium y gym en el tope, con vista frontal al Paraná | CAM-T01 + CAM-T02 | Piscina orientada a calle, terraza sin relación con el río o programa incompleto. |
| **G07 — Sección Costanera** | Siete franjas en orden; bicisenda verde; aproximadamente 3 m de paseo; baranda; `C_P−C_A ≥1,50 m` | CAM-C01 + vista exterior coherente | Inversión Sur/Norte, omisión de una calzada o franja, agua al nivel de la vereda o talud incorrecto. |

**Regla de liberación:**

\[
\text{APROBADO}
\iff
G01 \land G02 \land G03 \land G04 \land G05 \land G06 \land G07
\]

Una sola compuerta en `FAIL` o `NO VERIFICABLE` impide la entrega.

### 7.4.5. Protocolo de rectificación y registro

Cada iteración debe conservar:

1. identificador de lámina y revisión;
2. versión de la Sección 7 aplicada;
3. lista de fuentes canónicas utilizadas;
4. confirmación de exclusión de los documentos 2017 para las afirmaciones bloqueadas;
5. capturas o exportaciones de las cámaras de evidencia;
6. tabla `PASS / FAIL / NO VERIFICABLE` por compuerta;
7. descripción de la corrección geométrica realizada, no solo del cambio de prompt;
8. revisión humana final de topografía, volumetría y sección costanera.

**Nomenclatura recomendada:**

```text
EDMON_SEC07_[LAMINA]_[CAMARA]_R[##]_[PASS|FAIL].[ext]
```

No se aceptará como corrección válida:

- ocultar el lindero con vegetación;
- recortar la escalera o el extremo de Rocha;
- usar niebla para disimular la volumetría;
- reducir visualmente la pendiente;
- añadir una nota que contradiga la imagen;
- aprobar por promedio estético cuando exista un incumplimiento geométrico.

---

### 7.4.6. Disposición final

La nueva línea de base queda fijada así:

> **Torre Edmon es una torre de fuste residencial uniforme, con subsuelos de cocheras y servicios, planta baja de acceso de doble altura, trece plantas iguales de semipisos y una terraza de amenities en su coronación, con SUM/quincho climatizado, piscina infinita, solárium y gimnasio orientados a la vista frontal del Río Paraná. Su frente de 21,00 m se adapta a una calle que desciende pronunciadamente de Sur a Norte mediante rampa peatonal lateral Sur, escalinata central de siete alzadas y acceso vehicular en el sector Norte más bajo. Está flanqueada por dos construcciones angostas apoyadas en medianera; la calle Rocha aparece únicamente después de la vivienda Norte, en el extremo sobre la barranca, donde nace la escalera pública zig-zag hacia una Costanera de siete franjas claramente diferenciadas.**

Toda representación anterior incompatible queda **rectificada, no reinterpretada**.