# Sección 9 — Relevamiento fotogramétrico del edificio lindero Sur y rectificación espacial/altimétrica del lindero Norte

**Lámina afectada:** 04 — Alzado urbano y fachada de acceso sobre calle Beato Roque González.  
**Versión normativa:** `V3.3`.  
**Evidencia incorporada:** `foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg`, referencias `07_ref`, `09_ref`, `11_ref` y `17_ref`, y precisión espacial expresa del usuario.  
**Dictamen:** **ambos ajustes quedan aprobados y son obligatorios**. Se sustituye cualquier representación anterior incompatible, especialmente la vivienda Norte excesivamente alta o próxima a los balcones.

> **Alcance de la evidencia.** Las proporciones del edificio Sur constituyen una reconstrucción fotogramétrica estimada a partir de una fotografía y de una referencia de escala conocida. Son suficientes para fijar morfología, modulación, materiales y silueta en ArchViz, pero **no equivalen a un relevamiento topográfico ni a una mensura**. No deberán inventarse profundidad de lote, espesores estructurales, cotas absolutas o dimensiones no observables.

---

## 9.1. Relevamiento fotogramétrico y morfológico del edificio del lindero izquierdo Sur — Parcela 17 / Lote Yamaguchi Hnos.

### 9.1.1. Identificación y referencia de escala

El edificio debe quedar vinculado a la **Parcela 17**, en el lindero Sur de Torre Edmon. Las expresiones “izquierdo” y “derecho” son descriptivas de la fotografía o de una vista determinada: **no constituyen identificadores espaciales permanentes**. En modelado, recuperación RAG y control de versiones prevalecerán siempre las denominaciones **Sur** y **Norte**.

Referencias visuales empleadas:

- Camioneta SUV tipo Toyota SW4 estacionada frente al inmueble:
  - largo real de referencia: **4,79 m**;
  - altura real de referencia: **1,83 m**.
- Frente comprendido entre medianeras, con una longitud visual equivalente a aproximadamente **1,70–1,75 largos del vehículo**.
- Pilar de medianera del lote contiguo Sur con numeración domiciliaria **456**.
- Vereda/dársena de piedra laja negra irregular, acompañando la pendiente de la calle.

La concordancia entre la lectura por vehículo y el módulo parcelario de **8,30 m** refuerza la hipótesis dimensional, sin convertirla todavía en una medición certificada.

### 9.1.2. Tabla de proporciones y configuración general

| Parámetro | Valor adoptado para el estudio | Condición de uso |
|---|---:|---|
| Ancho de frente entre medianeras | **8,00–8,30 m** | Valor nominal de modelado: **8,30 m** |
| Configuración vertical | **PB + 3 plantas superiores** | **4 niveles visibles en fachada**, sin contar el alero como piso |
| Altura estimada de PB | **2,65–2,80 m** | Basamento de cochera, acceso y porche |
| Altura estimada de plantas superiores | **≈ 2,80 m por planta** | Tres plantas de balcones corridos |
| Altura total estimada | **11,20–11,80 m** | Incluye losas y coronamiento; valor nominal orientativo: **11,50 m** |
| Relación nominal alto/ancho | **≈ 1,38 : 1** | Referencia: `11,50 / 8,30 ≈ 1,386` |
| Frente de balcones | **Corrido, de medianera a medianera** | Presente en las tres plantas superiores |
| Coronamiento | **Losa/alero en voladizo** | No agregar torre, terraza edificada, mansarda ni cuarto piso |
| Profundidad del edificio | **No determinada** | No deducirla del ancho de frente |

**Lectura morfológica principal:** se trata de un frente **angosto, esbelto y marcadamente vertical**, organizado por la repetición de tres bandas horizontales de balcones verdes sobre un basamento de ladrillo visto. No debe representarse como un bloque macizo de cuatro frentes ciegos, ni como una torre contemporánea de curtain wall.

### 9.1.3. Descripción constructiva y cromática nivel por nivel

| Nivel | Geometría y modulación | Materiales y color | Elementos que deben conservarse |
|---|---|---|---|
| **Planta Baja** | Basamento retirado respecto del filo de los balcones superiores. Sector izquierdo/central de cochera, aproximadamente **60 % del frente**; sector derecho de acceso peatonal y porche, aproximadamente **40 %**. | Muros de **ladrillo visto terracota/rojizo**. Carpinterías de madera oscura barnizada. | **Portón de cochera de cuatro hojas plegables**, con franja superior de ventilación mediante listones verticales; puerta peatonal retirada; pilar de ladrillo visto sobre la medianera Norte del inmueble vecino. |
| **1.º piso** | **Balcón corrido en voladizo**, de punta a punta. Fachada interior modulada en **tres vanos**: ventana, puerta-ventana central y ventana. | Frente de losa/viga en **verde oliva o musgo claro envejecido**; paños interiores blancos; postigones de madera barnizada **cedro/marrón**. | Baranda metálica liviana, de parantes finos y pasamanos recto. El balcón no debe convertirse en una sucesión de balcones individuales. |
| **2.º piso** | Repite el balcón corrido y la modulación interior de **tres vanos simétricos**. | Los verde oliva envejecido, fachada blanca y **postigones/persianas blancos**. | Mantener la diferencia cromática respecto del 1.º piso: no unificar todas las carpinterías en marrón. |
| **3.º piso** | Último nivel edificado, con balcón corrido en voladizo. | Banda de losa verde oliva clara envejecida; cerramientos según evidencia visible. | **Baranda metálica de barrotes verticales más densos** que en los niveles inferiores. No agregar otro nivel por encima. |
| **Cubierta/alero** | Losa plana de hormigón en voladizo, continua entre medianeras. | Frente verde oliva claro y cielorraso plano. | Debe coronar y proteger visualmente el último balcón; no interpretarse como una cuarta planta habitable. |

#### Criterios cromáticos

Los colores deberán calibrarse por relación visual y no mediante códigos RGB supuestamente exactos:

- **Verde oliva:** desaturado, claro, con envejecimiento y pátina; evitar verde corporativo saturado.
- **Blanco:** revoque pintado, con variaciones leves de suciedad y difuminación atmosférica; evitar blanco inmaculado de maqueta conceptual.
- **Ladrillo visto:** terracota/rojizo, con modulación y mortero perceptibles en vistas cercanas.
- **Madera:** oscura en PB y tono cedro/marrón en los postigones del 1.º piso.
- **Barandas:** metal liviano y delgado; no sustituir por frentes opacos, mampostería o vidrio continuo.

La piedra laja negra de la vereda y la pendiente de la calle forman parte del contexto documental cuando el encuadre las incluya.

### 9.1.4. Instrucciones obligatorias de modelado 3D

1. **Geometría base**
   - Adoptar un frente nominal de **8,30 m** y una altura nominal inicial de **11,50 m**, ambos ajustables dentro de los intervalos documentados.
   - Construir exactamente **PB + tres plantas de balcones**.
   - Mantener las medianeras laterales y no ampliar el frente para “mejorar” su proporción.
   - No inferir una profundidad edificada a partir de la fotografía.

2. **Esquema vertical nominal para bloqueo**
   - PB: aproximadamente **2,70 m**.
   - Tres plantas tipo: aproximadamente **2,80 m** cada una.
   - Reservar la diferencia restante para losas, remates y alero hasta la altura total adoptada.
   - Las cotas nominales son una ayuda de modelado, no cotas topográficas certificadas.

3. **Balcones**
   - Modelar tres losas corridas y continuas, de aproximadamente **8,30 m** de longitud.
   - Mantener el voladizo y su sombra sobre los paños interiores.
   - La proyección del balcón deberá calibrarse visualmente; no inventar una galería profunda.
   - Diferenciar las barandas livianas de los pisos inferiores de la baranda más densa del 3.º piso.

4. **Planta Baja**
   - Retraer el basamento respecto del filo de los balcones.
   - Distribuir aproximadamente `60/40` cochera/acceso peatonal, sin convertir esa proporción estimada en un eje milimétrico.
   - Representar el portón plegable de **cuatro hojas**, la ventilación superior de listones y la puerta peatonal bajo el porche.

5. **Fachadas interiores de los balcones**
   - Mantener los tres vanos del 1.º y 2.º piso.
   - No sustituir los postigones de abrir por ventanales corredizos contemporáneos.
   - No completar paños ocultos con aberturas o texturas que contradigan la evidencia.

6. **Contexto**
   - Apoyar el edificio sobre la geometría inclinada de la calle, sin horizontalizar artificialmente toda la vereda.
   - La Toyota SW4 es una **referencia de escala de la fotografía**, no un objeto obligatorio en todos los renders.
   - En vistas lejanas desde el Anfiteatro o la Costanera, simplificar herrajes y texturas, pero conservar silueta, número de niveles, bandas verdes, basamento rojizo y ritmo de balcones.

### 9.1.5. Prompt documental normalizado

```text
Edificio vecino de la Parcela 17, lindero Sur de Torre Edmon, sobre la
calle Beato Roque González. Frente urbano angosto y esbelto, ancho nominal
8,30 m, altura aproximada 11,50 m, relación alto/ancho cercana a 1,38:1.
Exactamente planta baja más tres plantas superiores, cuatro niveles visibles.

Planta baja retirada respecto del voladizo superior, revestida en ladrillo
visto terracota rojizo. Portón de cochera de madera oscura barnizada, cuatro
hojas plegables y franja superior de ventilación con listones verticales,
ocupando aproximadamente el 60 % izquierdo/central. A la derecha, puerta
peatonal de madera oscura retirada bajo un porche y pilar de ladrillo visto.

Tres balcones corridos en voladizo, continuos de medianera a medianera, con
frentes de losa en verde oliva o musgo claro envejecido. En el primer piso,
paños interiores blancos, tres vanos simétricos, puerta-ventana central y
postigones de madera color cedro/marrón; baranda metálica liviana de parantes
finos. En el segundo piso, misma modulación, postigones blancos y baranda
metálica liviana. En el tercer piso, balcón corrido y baranda de barrotes
verticales más densos. Coronamiento mediante losa/alero plano de hormigón en
voladizo, con frente verde oliva claro.

Racionalismo moderno regional de los años 1970–1980, envejecimiento realista
y sobrio, proporciones verticales fieles, inserción en calle inclinada con
vereda de piedra laja negra. Reconstrucción documental, sin rediseño.
```

**Restricciones negativas:**

```text
No agregar pisos, ático, mansarda, terraza edificada ni volumen de coronamiento.
No ensanchar el lote. No usar fachada vidriada, balcones individuales,
barandas opacas, barandas de vidrio, revestimiento contemporáneo liso ni
colores verdes saturados. No unificar los postigones del primer y segundo
piso en un mismo color. No convertir la planta baja en un frente comercial
vidriado. No confundir este edificio Sur con la vivienda baja del lindero Norte.
```

---

## 9.2. Rectificación geométrica y altimétrica del lindero derecho Norte

### 9.2.1. Decisión espacial

La representación anterior de la vivienda Norte queda **anulada** en dos aspectos:

1. **Su cubierta estaba demasiado alta:** debe descender hasta quedar claramente por debajo de la losa y de la baranda de los balcones del Piso 1.º.
2. **Estaba demasiado próxima a los balcones:** debe desplazarse conceptual y geométricamente hacia el Norte, reconociendo el fuelle ocupado por la entrada y rampa vehicular de Torre Edmon.

La corrección no debe resolverse únicamente “bajando un techo” en el render. Deben corregirse conjuntamente **planta, alzado, envolvente 3D y reglas de generación**.

### 9.2.2. Esquema dimensional en eje `V` — Sur → Norte

Se adopta un eje longitudinal `V` sobre los **21,00 m** de frente de Torre Edmon:

```text
MEDIANERA SUR                                              MEDIANERA NORTE
V = 0,00                                                    V = 21,00 m
     │                                                         │
     │  CUERPO DE TORRE EDMON                                  │
     │  PB de doble altura + pisos de balcones                 │
     │  rampa lateral Sur + escalinata central N.º 414          │
     │                                                         │
     ├───────────────────────────────────┬─────────────────────┤
     │                                   │ ENTRADA DE VEHÍCULOS │
     │  Sector Sur y Central             │ y rampa, volumen bajo│
     │  V ≈ 15,00–15,80 m                │ Sector Norte         │
     │                                   │ ≈ 5,20–6,00 m        │
     │                                   │                     │
     └──────── filo Norte de balcones ───┴─────────────────────┘
                                           V = 15,00–15,80     V = 21,00
                                                               │
                                                               ▼
                                                  Vivienda baja del lindero
                                                  Norte, lindante con el
                                                  acceso vehicular y más
                                                  separada de los balcones.
```

**Configuración nominal recomendada para coordinación:** cuerpo de torre hasta `V ≈ 15,50 m` y acceso vehicular de `≈ 5,50 m`, sin perjuicio del ajuste final dentro de los intervalos documentados.

#### Reglas geométricas

- El filo Norte de los balcones **no debe prolongarse** hasta la medianera Norte.
- El sector de aproximadamente **5,20–6,00 m** debe permanecer como volumen bajo de acceso y rampa vehicular en PB.
- La vivienda vecina queda asociada a esa medianera Norte, **no adosada al filo de los balcones**.
- La separación mínima de proyecto entre el filo Norte de los balcones y la medianera Norte será la franja del acceso vehicular.
- Ninguna corrección podrá invadir la sección funcional de la entrada, la rampa, los giros o las alturas libres vehiculares.
- No se permite desplazar la vivienda hacia la calle ni resolver el problema mediante vegetación que oculte una geometría incorrecta.

### 9.2.3. Esquema altimétrico en eje `Z`

La fotografía muestra la caída de la calle hacia el Norte y la cubierta baja de la vivienda vecina, por detrás del muro de ladrillo y en una posición topográficamente inferior. Esta condición se suma a la doble altura de la PB de Torre Edmon y a la sobre-elevación de su acceso central mediante la escalinata.

```text
Z
↑
│       Balcones superiores de Torre Edmon
│       ───────────────────────────────────
│
│       Baranda Piso 1.º
│       ───────────────────────────────────
│       Losa / piso terminado Piso 1.º
│       Z(P1) ≈ Z(vereda Norte) + 6,50 a 7,50 m
│
│       PB DE DOBLE ALTURA DE TORRE EDMON
│       │                                  │
│       │  acceso sobreelevado /           │
│       │  escalinata central N.º 414      │
│       │                                  │
│       │                       ┌──────────┐
│       │                       │ Vivienda │
│       │                  techo│ baja     │
│       │                  ─────┤ Norte    │
│       │                       │          │
├───────┴───────────────────────┴──────────┴──→ Norte y cota descendente
│   Vereda/calle en pendiente; el extremo Norte se encuentra más bajo.
```

La relación normativa que debe cumplir el modelo es:

\[
Z_{\text{cumbrera vivienda Norte}}
<
Z_{\text{piso terminado Piso 1.º}}
<
Z_{\text{pasamanos Piso 1.º}}
<
Z_{\text{pisos superiores}}
\]

No se fija una cota absoluta inventada para la cumbrera. Su posición deberá obtenerse de la pendiente y de la evidencia disponible, verificando siempre la desigualdad anterior con un margen visual claro.

### 9.2.4. Consecuencia sobre visuales y obstrucción

Con la doble corrección —**separación horizontal de 5–6 m y cubierta situada por debajo del Piso 1.º**— la vivienda Norte deja de constituir un plano de obstrucción frente a los balcones.

La aceptación se formula como:

> **Obstrucción atribuible a la vivienda del lindero Norte: 0 % para el Piso 1.º y para todos los niveles superiores, incluido el rango de control solicitado hasta el Piso 14.º.**

Esta conclusión se refiere específicamente a la vivienda. No elimina barandas, losas, muros propios de Torre Edmon ni otros elementos que formen parte legítima del encuadre.

#### Controles obligatorios antes de aprobar una vista

1. Colocar cámaras en el Piso 1.º, a altura de ojo aproximada de **1,60–1,70 m** sobre el piso terminado.
2. Verificar posiciones próximas al cerramiento interior, centro del balcón y filo de baranda.
3. Comprobar vistas frontales, oblicuas hacia el Norte y vistas rasantes a lo largo de la fachada.
4. Confirmar que la envolvente de la vivienda no intersecta las líneas de visión por encima del borde del balcón.
5. Repetir el control en, al menos, un nivel intermedio y el nivel superior del modelo.
6. Comprobar en planta que el fuelle de acceso vehicular no haya sido reducido por mobiliario, muros o volúmenes auxiliares.
7. Contrastar el alzado con la fotografía: la cubierta Norte debe percibirse **baja, descendente y distante**, nunca como un antepecho frente a los departamentos.

---

## 9.3. Reglas de bloqueo en el sistema de conocimiento `V3.3`

### 9.3.1. Precedencia de evidencia

Para cualquier conflicto geométrico o descriptivo se aplicará el siguiente orden:

1. **Precisión espacial expresa del usuario** y evidencia fotográfica incorporada en esta sección.
2. Referencias documentales concordantes: `07_ref`, `09_ref`, `11_ref` y `17_ref`.
3. Restricciones canónicas de la Lámina 04.
4. Geometría o descripciones producidas en versiones anteriores.
5. Inferencias genéricas de estilo, tipologías vecinas o conocimiento arquitectónico no específico.

Una inferencia genérica **nunca podrá reabrir** la altura de la vivienda Norte ni agregar pisos al edificio Sur.

### 9.3.2. Registros canónicos que deben prevalecer

| ID de bloqueo | Regla obligatoria | Tipo |
|---|---|---|
| `LAM04-S09-SUR-01` | Parcela 17: frente de `8,00–8,30 m`, altura estimada de `11,20–11,80 m`, configuración `PB + 3`. | Dimensional estimada / morfológica dura |
| `LAM04-S09-SUR-02` | Tres balcones corridos en voladizo, con frentes verde oliva envejecido; alero plano continuo de coronamiento. | Dura |
| `LAM04-S09-SUR-03` | PB de ladrillo visto, portón plegable de cuatro hojas y acceso peatonal retirado. | Dura |
| `LAM04-S09-SUR-04` | Primer piso: tres vanos y postigones marrón/cedro. Segundo piso: tres vanos y postigones blancos. Tercer piso: baranda más densa. | Dura |
| `LAM04-S09-NOR-01` | El cuerpo de balcones no llega a la medianera Norte. | Dura |
| `LAM04-S09-NOR-02` | Entre balcones y medianera Norte existe una entrada/rampa vehicular baja de aproximadamente `5,20–6,00 m`. | Dura |
| `LAM04-S09-NOR-03` | La vivienda Norte está más separada de los balcones y asentada en la cota descendente de la calle. | Dura |
| `LAM04-S09-NOR-04` | Su cubierta queda por debajo del piso y baranda del Piso 1.º; obstrucción atribuible a la vivienda: `0 %`. | Dura, condicionada a QA geométrico |
| `LAM04-S09-CTX-01` | Conservar pendiente de la calle y diferenciar siempre Sur/Norte, sin depender de “izquierda/derecha” en pantalla. | Dura |

### 9.3.3. Invalidación de conocimiento anterior

Deben marcarse como **obsoletos y no recuperables como instrucción positiva** los fragmentos que indiquen o sugieran:

- una vivienda Norte alta, próxima o alineada con los balcones;
- un techo vecino capaz de bloquear el Piso 1.º;
- balcones de Torre Edmon extendidos hasta la medianera Norte;
- un edificio Sur de tres niveles, cinco niveles o con ático;
- balcones Sur individuales, barandas opacas o fachada contemporánea vidriada;
- una calle horizontal que elimine el desnivel hacia el Norte.

Esos fragmentos podrán conservarse únicamente en el historial de cambios, con la etiqueta:

```text
estado: superseded
motivo: rectificación_fotográfica_y_espacial_sección_9
no_usar_para_generación: true
```

### 9.3.4. Recuperación e inyección en prompts

Toda consulta que contenga términos como **“Lámina 04”, “fachada de acceso”, “Beato Roque González”, “lindero Sur”, “Parcela 17”, “lindero Norte”, “vivienda vecina”, “entrada vehicular”, “balcones del primer piso”, “Anfiteatro” o “Costanera”** deberá recuperar conjuntamente:

- el bloque morfológico del edificio Sur;
- el esquema `V` de los 21,00 m de frente;
- el esquema `Z` de desnivel y doble altura;
- las restricciones negativas;
- el estado `V3.3` y la invalidación de la geometría anterior.

No bastará con recuperar una descripción aislada de materiales: **la recuperación de contexto urbano debe incluir siempre las relaciones espaciales**.

### 9.3.5. Criterios de rechazo automático de una salida

Una imagen, modelo o descripción quedará rechazada si presenta cualquiera de estas condiciones:

- el edificio Sur no tiene exactamente `PB + 3` niveles visibles;
- sus balcones dejan de ser corridos o cambia sustancialmente su silueta esbelta;
- desaparecen las bandas verde oliva o el basamento de ladrillo visto;
- se invierten sin justificación los postigones marrones del 1.º piso y blancos del 2.º;
- la vivienda Norte aparece por encima de la losa del Piso 1.º;
- su techo se interpone visualmente frente a algún balcón;
- los balcones de la torre ocupan el sector del acceso vehicular;
- se elimina o reduce el fuelle Norte de aproximadamente 5–6 m;
- la pendiente de la calle se representa de manera incompatible con la fotografía.

---

### Dictamen final de la Sección 9

1. **Lindero Sur:** queda fijada una reconstrucción documental de **frente angosto, PB de ladrillo visto y tres balcones corridos verdes**, con una altura estimada de **11,20–11,80 m** y una configuración estricta de **cuatro niveles visibles**.
2. **Lindero Norte:** la vivienda deberá representarse **más baja y más separada**, reconociendo el acceso vehicular como fuelle horizontal y la caída topográfica de la calle.
3. **Visuales:** la vivienda Norte **no obstaculiza el Piso 1.º ni los niveles superiores**. Toda versión que mantenga el techo alto o pegado a los balcones queda descartada.
4. **Control de calidad:** las dimensiones estimadas del edificio Sur permanecen sujetas a una eventual medición in situ; las relaciones morfológicas y espaciales corregidas, en cambio, quedan **bloqueadas en `V3.3`** para modelado, prompting, recuperación RAG y aprobación de la Lámina 04.