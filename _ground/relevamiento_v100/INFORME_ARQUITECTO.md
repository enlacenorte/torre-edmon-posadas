# INFORME DEL ARQUITECTO JEFE — AUDITORÍA FORENSE 06I Y CANON ARQUITECTÓNICO DE TORRE EDMON Y ENTORNO (v100)

> **Propósito:** Diagnóstico forense de los 3 fallos críticos reportados por el cliente en el render `06I` (`06I_blender_beauty.png` y `06I_Costanera_Curva_Seedream5_Pro.png`) y especificación arquitectónica paramétrica lista para modelado canónico en Blender de Torre Edmon, el Anfiteatro Municipal Manuel Antonio Ramírez, los hitos cívicos del Parque Paraguayo y los edificios vecinos.
> **Archivo paramétrico maestro:** [`especificacion_arquitectonica_real.json`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/relevamiento_v100/especificacion_arquitectonica_real.json)

---

## 0. Sistema de Coordenadas Canónico `(U, V, Z)` y Orientación Real

| Eje | Fórmula desde SKP (`Costa Posadas-Modelo 3D.skp`) | Dirección geográfica real (`7.89°` rotación) | Referentes urbanos verificados |
| :--- | :--- | :--- | :--- |
| **`+U`** | `(x * 0.99053 + y * (-0.13729)) + 42.873` | **Este-Sureste** (`~97.89°`) | Calle Beato Roque González (`U ≈ 41.3..43.1 m`), Escenario Alcibíades Alarcón (`U ≈ 80.6..124.5 m`) |
| **`-U`** | `U < 0` | **Oeste-Noroeste** | Vivienda baja vecina, Pasaje Rocha, Rotonda Costanera y Roca |
| **`+V`** | `(x * 0.13729 + y * 0.99053) + 73.808` | **Norte-Noreste** (`~7.89°`, perp. al río) | Barranca Norte (`V > 17.41 m`), Av. Costanera (`V ~ 50..80 m`), Río Paraná (`V > 75 m`) |
| **`-V`** | `V < 0` | **Sur-Suroeste** (cuesta arriba) | Lindero Sur Parcela 17 (`V = -16..0 m`), Museo Cambas, Legislatura, Villa Sarita |
| **`Z`** | `z_skp` | **Cota vertical (m)** | PB `Z = 15.38`, Entrepiso `18.18`, P1 `20.61`, P14 Deck `62.371`, Pérgola `65.962`, Sala máq. `71.349` |

---

## 1. Fallo 1 en `06I`: "En la terraza del edificio solo se ve la mitad de la estructura tipo pérgola de un solo lado"

### 1.1 Diagnóstico Forense
- **Verdad del proyecto oficial:** La pérgola superior del Piso 14 (`G234` en SKP / `Planta SUM.pdf` / `terraza_piso14_cad_exacto.blend` / `EXT-OP02-*`) es **continua y bilateral** en ambos lados (`U = 0.119..28.799 m`, longitud total `28.680 m`), articulada alrededor del núcleo central (`G234_sub26`: `U = [10.667, 19.777]`, `V = [3.011, 6.914]`, `Z = [65.627, 71.349]`).
- **¿El NPZ o `92_` cortó la pérgola?** **NO.**
  - En [`edificio_completo_meshes_uvz_v80_clean.npz`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/04_Fotografia_Dron_y_Renders/Pases_ControlNet_y_ZDepth/passes_maestros_3d/edificio_completo_meshes_uvz_v80_clean.npz), `MAT_LOSAS_Y_MUROS_BLANCOS` en la franja de pérgola (`Z = [65.45..66.05]`, `V = [6.8..10.4]`) contiene **1,194 triángulos completos y simétricos**:
    - Ala Oeste (`U < 10.67`): **412 triángulos** (`U = [0.119, 10.579]`)
    - Núcleo medio (`10.67..19.78`): **383 triángulos**
    - Ala Este (`U > 19.78`): **399 triángulos** (`U = [19.849, 28.799]`)
  - En [`92_generar_pase_3d_costanera_curva_v90.py`](file:///c:/Proyecto%20Antigravity%20Edmon/92_generar_pase_3d_costanera_curva_v90.py), el filtro `rm_camastros` (`Z <= 63.45`, `V = [11.15..14.85]`) no tocó la pérgola (`Z >= 65.49`).
- **Causa raíz real en `06I`:**
  1. Desde la cámara baja `C06I = (-62, 128, 14.5)` (nivel Costanera a ~140 m, mirando `+23.5°` hacia arriba), la pérgola (`V = 6.98..10.31`) se ubica retraída `4.6..7.1 m` detrás del borde frontal de la baranda/losa P14 (`V = 14.80..17.41`, `Z = 62.57..63.57`).
  2. Sobre el **ala Oeste** (lado derecho en imagen, `U = 0.12..10.6`), el ángulo oblicuo deja ver por debajo de la esquina abierta Oeste (`U = 0.119`) exponiendo claramente las celosías y columnas.
  3. Sobre el **ala Este** (lado izquierdo en imagen, `U = 19.8..28.8`), el escorzo extremo casi colineal con la viga frontal (`h = 0.25 m`) y el antepecho P14 aplasta el calado de la pérgola contra el volumen oscuro del SUM/Gym en una hendidura de `2-3 px` (`06I_blender_beauty.png`).
  4. Al interpretar ese pase ambiguo, **Seedream 5 Pro** eliminó el ala Este e inventó una caja volada unilateral exclusivamente sobre el ala Oeste en `06I_Costanera_Curva_Seedream5_Pro.png`.

### 1.2 Geometría Exacta `(U, V, Z)` de la Terraza P14 (`G234`)

| Elemento (`Costa Posadas-Modelo 3D.skp`) | `U [m]` | `V [m]` | `Z [m]` | Medidas / Detalle |
| :--- | :--- | :--- | :--- | :--- |
| **Losa base P14** (`G234_sub46`) | `0.000 .. 28.913` | `0.114 .. 17.405` | `60.354 .. 60.971` | `28.913 × 17.291 × 0.617 m` |
| **Solado porcelanato** (`G234_sub33`) | `0.480 .. 28.434` | `0.303 .. 14.863` | `62.371 .. 62.571` | Deck transitable |
| **Baranda vidrio** (`G234_sub78`) | `0.545 .. 28.369` | `0.303 .. 14.798` | `61.871 .. 63.571` | Coronamiento vidrio `Z = 63.571 m` |
| **Piscina infinita** (`G234_sub20`) | `1.956 .. 26.956` | `11.357 .. 14.663` | `62.231` | Espejo `25.000 × 3.306 m` |
| **Losa cubierta / viga pérgola** (`G234_sub80`) | `0.119 .. 28.799` | `0.808 .. 10.306` | `65.493 .. 65.712` | Viga frontal Norte en `V = [10.196, 10.306]` |
| **6 Vanos calados en losa** (`G234_sub80`) | Ver tabla abajo | `7.164 .. 9.606` | `65.493 .. 65.712` | 6 rectángulos continuos Oeste → Este |
| **Celosías parasoles** (`G234_sub89`) | `1.611 .. 27.149` | `6.984 .. 9.786` | `65.712 .. 65.962` | **57 lamas** (`0.100 m` ancho, paso `0.450-0.500 m`) + 2 largueros |
| **5 Columnas cilíndricas** (`Ø 0.189 m`) | Centros: `0.932, 5.658, 14.494, 23.294, 28.044` | `9.911 .. 10.100` | `62.371 .. 65.547` | `G234_sub8, 45, 14, 3, 21` |
| **Sala de máquinas núcleo** (`G234_sub26`) | `10.667 .. 19.777` | `3.011 .. 6.914` | `65.627 .. 71.349` | Volumen técnico central |

**Desglose exacto de los 6 vanos calados en `G234_sub80` (todos en `V = [7.164, 9.606]`):**
1. Vano 1 (Oeste): `U = [1.979, 5.979]` (`4.000 × 2.442 m`)
2. Vano 2 (Oeste): `U = [6.579, 10.579]` (`4.000 × 2.442 m`)
3. Vano 3 (Centro-Oeste): `U = [11.199, 14.599]` (`3.400 × 2.442 m`)
4. Vano 4 (Centro-Este): `U = [15.399, 20.289]` (`4.890 × 2.442 m`)
5. Vano 5 (Este): `U = [20.939, 23.469]` (`2.530 × 2.442 m`)
6. Vano 6 (Este): `U = [24.149, 27.149]` (`3.000 × 2.442 m`)

**Solución:** Conservar la geometría bilateral intacta, reforzar el contraste lumínico de la viga blanca frontal `V = 10.20..10.31` frente al fondo retranqueado `V = 0.3..6.9` y especificar explícitamente en el prompt IA que la pérgola superior blanca es continua y simétrica de extremo a extremo (`28.7 m`).

---

## 2. Fallo 2 en `06I`: "En la base del edificio aparece una construcción grande que se eleva que es inexistente en el proyecto"

### 2.1 Diagnóstico Forense
La supuesta "construcción grande elevada" (`33.43 × 29.26 × 7.85 m`, escalonada desde `Z = 14.58` hasta `Z = 23.23 m` sobresaliendo `5.00 m` al Oeste de `U = 0` y `3.52 m` al Norte frente a `V = 17.41`) **NO proviene de `Meseta_Cerro_Pelon`** (que solo llega a `Z = 14.20 m`), sino de **grupos auxiliares/borrador de `Costa Posadas-Modelo 3D.skp` exportados sin filtrar dentro de `edificio_completo_meshes_uvz_v80_clean.npz`**:

| Grupo / Instancia SKP | Capa SKP / Material | `U [m]` | `V [m]` | `Z [m]` | Efecto espurio en `06I` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`G240`** (16 caras) | `0-Mamp. Bas` / `[Color H07]` | `-5.00 .. 28.43` | `-8.33 .. 20.93` | `15.38 .. 23.23` | **Caja envolvente gigante** ocultada en `23_` línea 38 pero dejada activa en `84_`/`92_`. Incluye muro Norte `V = 20.93`, Oeste `U = -5.00`, muesca `U = [18.62..28.08]` y techo `f14` a `Z = 23.23` (`154 tris` dentro del P1!). |
| **`G238`** (8 caras) | `Layer0` / `[Color D08]` | `-5.00 .. 28.08` | `-8.33 .. 20.93` | `14.58 .. 15.38` | Losa podio sobredimensionada. |
| **`G237`** (33 caras) | `0-LOSA ENTREP` | `-5.00 .. 28.03` | `-8.33 .. 20.75` | `17.78 .. 18.18` | Losa borrador de Entrepiso sobresaliente. |
| **`G239`** (1292 caras) | `2-PLANTA TIPO` | `-5.00 .. 28.91` | `-8.33 .. 20.91` | `20.59 .. 22.23` | Losa P1 extendida + **`136 tris` falsos en `MAT_VIDRIO_BARANDAS`** (`U = [10.08..18.83], V = [17.42..20.75], Z = [21.23..22.23]`). |
| **`G15`** (12 caras) | `ENTORNO GENERAL` | `-4.99 .. 38.47` | `-8.33 .. 20.94` | `12.10 .. 14.58` | Basamento borrador inferior. |
| **`G111, G231, G80_ext`** | `0-Mamp. Bas` / `3-Muros 0.15` | `14.34 .. 28.91` | `10.77 .. 20.75` | `15.38 .. 23.23` | Tabiques sueltos proyectados hasta `V = 20.75`. |
| **`G9..G12, I0, I1, I9`** | `BLOQUES ENTORNO` / `1-CAD PB` | `-9.33 .. 42.13` | `-50.77 .. 25.21` | `15.38 .. 37.40` | Bloques vecinos y CAD mezclados dentro del mismo NPZ de Torre Edmon. |

En total, `MAT_LOSAS_Y_MUROS_BLANCOS` en `v80_clean.npz` contiene **`769` triángulos espurios** fuera de `[0..28.95, 0..17.42]` con `U < 28.95, Z <= 24.0`, más **`154` triángulos** del techo `Z = 23.23` de `G240` atravesando el Piso 1, más **`136` triángulos** en `MAT_VIDRIO_BARANDAS` con `V > 17.42`.

### 2.2 Arquitectura Real de la Base de Torre Edmon y Regla de Limpieza
- **Torre principal limpia:** Cae a plomo dentro de **`U = [0.00, 28.91]`, `V = [0.00, 17.41]`** desde PB (`Z = 15.38`), Entrepiso (`Z = 18.18`) y Piso 1 (`Z = 20.61`), SIN ningún cuerpo de `5 m` al Oeste (`U < 0`) ni podio saliente `3.52 m` al Norte (`V > 17.41`).
- **Hall de Acceso Doble Altura (`Z = 15.38..20.61`, `h = 5.23 m`):** Carpintería vidriada retraída `3.32 m` bajo el cuerpo de torre al Norte (`V = 14.09`, `U = [17.68, 25.05]`) y frente Este acristalado hacia Beato Roque González (`U = 25.15`, `V = [3.35, 14.09]`).
- **Frente calle Beato Roque González (`U ≈ 41.3..45 m`) y Ala Baja de Cocheras Este (`U = [28.08, 41.47]`, `V = [-0.06, 20.93]`, `Z = [12.10, 17.89]`):** Grupos legítimos `G13, G14, G37, G38..G46 (5-Portones), G226..G228` — frente de ~21 m en `Planta Baja.pdf` con vereda/rampa peatonal + Árbol Patrimonial al Sur-Este, escalera central de 7 peldaños al Hall (`NPT +0.07 -> +0.90 -> +0.98`), y rampa vehicular 16% descendente al Norte-Este (`V = 14.48..20.93`) hacia `17` cocheras PB + `13` cocheras EP + Subsuelo.
- **Limpieza inmediata recomendada:** Re-exportar desde SKP excluyendo `G240, G239, G238, G237, G15, G111, G231, G80_ext, G9..12, I0, I1, I9` (o aplicar el filtro booleano NumPy detallado en `especificacion_arquitectonica_real.json -> reglas_limpieza_npz`), y restringir `Meseta_Cerro_Pelon` en `92_` a `V <= 0` y `U <= 0` sin invadir el frente Norte `V > 0`.

---

## 3. Fallo 3 en `06I`: "El anfiteatro no posee ese diseño... esa torre aislada en realidad va incorporada y es un ascensor con escaleras al lado"

### 3.1 Diseño Arquitectónico Real — Anfiteatro Municipal Manuel Antonio Ramírez & Escenario Alcibíades Alarcón
- **Datos base:** Inaugurado 1962 (Arq. Jorge "Cacho" Pomar e Ing. Eugenio Beghé), capacidad `4,000–5,000` espectadores sentados (`~7,000` máx.). Escenario OSM `way 262982263`: `E = [58.04, 100.79]`, `N = [-17.78, 19.08]` (`42.8 × 36.9 m`) → **`U = [80.6, 124.5]`, `V = [5.3, 39.6]`**; conjunto SKP `I6/G3`: `U = [81.11, 141.82]`, `V = [-11.24, 47.16]`.
- **1. Basamento hacia Costanera (Norte):**
  - Muro de contención inferior paralelo a Av. Costanera (`~2.2–2.6 m` sobre vereda), revestido con **mural artístico multicolor** de motivos misioneros y albardilla/remate superior continuo de **terracota roja**.
  - **Escalinata peatonal diagonal** en el extremo Este del muro inferior comunicando vereda Costanera con la terraza intermedia ajardinada (talud verde arbolado).
  - **Segundo nivel de muros bajo el escenario:** 3 paneles retranqueados en bajorrelieve color **ocre/terracota** inmediatamente debajo de la cáscara curva del escenario.
- **2. Escenario Alcibíades Alarcón:**
  - Volumen trasero curvo/semicilíndrico de **2 niveles** hacia el río en **gris pizarra azulado (`#3D4A59`)**.
  - **Cubierta superior plana** trapezoidal/curva (`~35–42 m` de frente) con baranda perimetral de vidrio templado (NO bóveda ni arcos parabólicos inventados), **4 mástiles metálicos esbeltos** de iluminación en el borde frontal y **2 puentes/pasarelas centrales** conectando el techo del escenario hacia las gradas.
- **3. Torre de Ascensor Panorámico INTEGRADA + Núcleo de Escaleras Adosado:**
  - **Posición real:** Retranqueada sobre la terraza verde/murales e **incorporada al flanco Este del escenario** (NUNCA aislada en la vereda Costanera como `Anfi_Torre_Ascensor_Negra` en `92_`).
  - **Ascensor:** Fuste prismático negro/antracita mate (`~12–15 m` estimados desde terraza hasta cubierta) con **franja vertical blanca descentrada**, cubo de **lobby vidriado en planta baja**, y **remate superior horizontal en voladizo que enlaza físicamente con la estructura del escenario**.
  - **Escaleras adosadas:** Inmediatamente al lado del ascensor (entre la torre del ascensor y el lateral Este del escenario `#3D4A59`) se adosa un **núcleo semicilíndrico / abierto de hormigón visto y tramos de escalera** con barandas metálicas comunicando Costanera, camarines y nivel superior.
- **4. Olla Interior, Coronamiento `ANFITEATRO` y Explanada Superior:**
  - **5 sectores radiales** de gradas de hormigón divididos por **4 escaleras radiales**; pasillos centrales y anillo superior en **azul turquesa/celeste vibrante**, sectores altos laterales en hormigón oscuro/franjas rojo terracota.
  - **Coronamiento Parque Paraguayo:** Deambulatorio semicircular superior con pórtico curvo blanco y letras corpóreas 3D blancas separadas **`ANFITEATRO`** (leídas al revés **`ORTAETIFNA`** desde la Costanera/río).
  - **Explanada Superior SO** (`-27.3538357, -55.8935637`): Solado de grava marrón rojiza bordeado por muro bajo de **piedra mora** basáltica con remate de ladrillo visto, luminarias globo coloniales y portón de hierro negro hacia Beato Roque González.

---

## 4. Hitos Cívicos, Monumentos, Vecinos Inmediatos y Skyline de Villa Sarita

### 4.1 Hitos Cívicos y Culturales
| Hito | `way` OSM | Niveles / Altura | Dimensiones `(E × N)` | Ubicación `UV` estimada (`±1 m`) | Materialidad y morfología clave |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Legislatura (Edificio Histórico)** | `260607554` | `3` niveles / `15.0 m` | `62.0 × 37.9 m` | `U = [57.6, 118.6]`, `V = [-269.6, -233.1]` (`d = 273.4 m`) | Construcción 1944/1948, fachada ecléctica/historicista **blanca/marfil**, pórtico columnado clásico. |
| **Legislatura (Anexo Moderno)** | `361792506` | `10` niveles (`~36-40 m` est.) | `18.6 × 36.9 m` | `U = [99.6, 113.6]`, `V = [-329.6, -294.0]` (`d = 333.4 m`) | Prisma contemporáneo **retraído** detrás del histórico (Constituyentes Prov. 1980), muro cortina de vidrio azul-grisáceo y acero. |
| **Museo Regional Aníbal Cambas** | `255443034` | Núcleo 1940 + **2 alas de 3 pisos** (2016, `~10.5-12 m` est.) | `43.5 × 35.8 m` | `U = [54.0, 95.1]`, `V = [-223.6, -191.0]` (`d = 225.0 m`) | Núcleo histórico ladrillero + **dos alas laterales de 3 niveles** con grandes paños vidriados hacia el Parque Paraguayo. |
| **Monolito de Asperón (1929)** | — | Obelisco/pirámide escalonada | — | Parque Paraguayo (eje Museo Cambas–Anfiteatro; coord. puntual inferida) | **Piedra asperón roja** misionera sobre basamento escalonado + placas conmemorativas de **bronce**. |
| **Escultura El Guitarrista** | — | `3.5 m` altura | — | Explanada Superior SO del Anfiteatro (coord. puntual inferida) | Acero inoxidable cepillado (Gerónimo Rodríguez) sobre pedestal bajo. |

### 4.2 Vecinos Inmediatos y Bug de Posicionamiento Detectado en `edmon_canon_limpio_v80.blend`
- **Lindero Sur (Parcela 17):** Frente `8.00–8.30 m` (nominal `8.30 m`), **`PB + 3` pisos (`4` niveles visibles)**, altura **`11.20–11.80 m` (nominal `11.50 m`)**; PB retranqueada de ladrillo terracota (`60%` portón plegable 4 hojas madera oscura + `40%` porche cubierto), `3` losas voladas verde oliva (P1 postigones cedro marrón, P2 postigones blancos en 3 paños, P3 barrotes densos + alero).
  - **Ubicación real:** Medianera Sur de Torre Edmon **`V = [-16.0, 0.0]`**, frente sobre Roque González (`U = [24..41]`). *(Advertencia: en `edmon_canon_limpio_v80.blend`, `Vecino_Sur_3Pisos_Oliva` fue colocado erróneamente en `X = [29..42], Y = [9..23]`, colisionando con las cocheras Este de Edmon; debe reubicarse al bloque `-V`).*
- **Lindero Oeste/Norte (`Casa_Norte_2Plantas`):** Vivienda baja `1-2` plantas con techo de chapa a dos aguas (`Z_cumbrera ≈ 18.80 m < Z_P1 = 20.61 m`), separada por un **retiro/rampa vehicular de `5.20–6.00 m`** → **0% obstrucción visual** de fachada P1+. En `edmon_canon_limpio_v80.blend` figura en `X = [-10.50, -0.50], Y = [10.00, 22.00], Z = [13.60, 18.80]`.
- **Bloques cercanos Roque González / Sur:** `way 966743856` (`5` niveles, `U = [14.3, 37.3], V = [-67.8, -45.5], d = 68.8 m`) y `way 968805440` (`10` niveles / `45.0 m`, `U = [19.4, 35.6], V = [-136.3, -109.9], d = 137.8 m`).

### 4.3 Torres del Skyline de Villa Sarita (`osm_entorno.json` + relevamiento)
- **Torre Güembé** (`way 490972491`, Roque González 664/698): **18 pisos** + PB doble altura + subsuelo (`~58-62 m` est.), exenta, `U = [10.0, 37.9], V = [-269.9, -244.0]` (`d = 266.4 m`).
- **Edificio Marwa** (`way 492375907`, Constituyentes 1957): **11 niveles OSM / 12 comerciales** (`~35-38 m` est.), `U = [81.5, 90.7], V = [-320.4, -294.4]` (`d = 328.0 m`).
- **Edificio Malka** (`way 492375908`, Constituyentes 1945): **10 niveles** (`~31-34 m` est.), `U = [90.4, 99.9], V = [-320.3, -294.2]` (`d = 329.7 m`).
- **Edificio Aura 965** (Alberdi 965): **9 niveles** (8 pisos deptos + PB/1ro cocheras + rooftop amenities, `~29-31 m` est.), estética industrial hormigón visto + carpintería negra (sin huella nombrada en `osm_entorno.json`).
- **Torre El Faro** (`way 419551920`, Alberdi 715): **20 niveles** (`~64-68 m` est.), `U = [158.5, 186.5], V = [-318.3, -291.8]` (`d = 351.7 m`).
- **Edificio Los Arándanos** (`way 423001661`, Hernández): **9 niveles**, `U = [8.5, 24.4], V = [-209.6, -190.5]` (`d = 210.6 m`).
- **Jazmines de la Costa** (`way 306027245`, Costanera): **7 niveles**, `U = [256.3, 286.1], V = [-212.6, -181.0]` (`d = 323.9 m`).
- **Edificio La Villete** (`way 972337737`): **12 niveles / `48.0 m`**, `U = [-198.3, -172.9], V = [-178.5, -164.0]` (`d = 277.4 m`).
- **Brisas del Paraná** (`way 824589725`): **9 niveles / `40.0 m`**, `U = [-320.2, -306.7], V = [-119.7, -93.2]` (`d = 358.0 m`).
