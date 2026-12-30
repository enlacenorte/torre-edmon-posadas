# Informe Técnico de Ingeniería Civil, Vial y de Estructuras — Relevamiento Costanera Posadas y Entorno Cívico (Torre Edmon v100)

**Sector:** Villa Sarita / Punta Gómez — Av. Costanera Monseñor Jorge Kemerer (`700 m` relevados: `350 m` Oeste a `350 m` Sureste centrados en Escenario Alcibíades Alarcón) + Circuito Cívico Superior (`Legislatura ↔ Parque Paraguayo ↔ Anfiteatro ↔ Beato Roque González ↔ Pasaje Rocha`).  
**Anclaje Geográfico WGS84:** `LAT = -27.35351`, `LON = -55.8940528` (parcela Torre Edmon, `~18.3 m` al Oeste del eje de Calle Beato Roque González N° 414).  
**Archivo Paramétrico Estructurado:** [`ingenieria_vial_estructuras.json`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/relevamiento_v100/ingenieria_vial_estructuras.json)

---

## 1. Sistema de Referencia, Datums Verticales y Calibración para Blender v100

### 1.1 Ejes Horizontales (`UV`) y Transformación desde OSM
- **Eje `+V` (`47.1°` NE):** Perpendicular a la fachada balcón de Torre Edmon mirando hacia la Av. Costanera, Río Paraná y Encarnación.
- **Eje `+U` (`137.1°` SE):** Paralelo al frente largo de la torre hacia Calle Beato Roque González y el Anfiteatro.
- **Calibración `UV0` (OSM) vs `v80/v90` (NPZ):**
  - En el origen WGS84 (`-27.35351, -55.8940528` → `UV0 = (0, 0)`), OSM sitúa el eje de Calle Roque González (`WAY 43573581`) entre `U0 = 11.85..73.94 m`, el Escenario Alcibíades Alarcón (`WAY 262982263`) en `U0 = 29.13..76.90 m, V0 = 38.47..68.37 m` y la Calzada Sur Costanera frente al escenario en `U0 = 51.90 m, V0 = 73.68 m`.
  - En los scripts Blender `v80/v90` (`edificio_completo_meshes_uvz_v80_clean.npz` + `92_generar_pase_3d_costanera_curva_v90.py`), la huella de Torre Edmon se ubica en `U_v80 = [0.00, 28.91]`, `V_v80 = [0.00, 17.29]` (centro `14.45, 8.65`), desplazando Roque González a `U = 41.2..56.5 m` y el Anfiteatro a `U = 42..96 m, V = 62..76.5 m`.
  - **Regla para v100:** Toda la geometría vial y de escollera debe referirse a una **polilínea continua única de 700 m** derivada de OSM `WAY 262982261` / `256915413`, manteniendo la transición curvilínea exacta y ajustando el anclaje de parcela sin traslapar el murallón del Anfiteatro con la barranca natural bajo Torre Edmon.

### 1.2 Tabla Unificada de Cotas Verticales (`IGM` vs `SKP Raw` vs `Blender v90/v100`)

| Elemento / Nivel | Cota IGM (`m s.n.m.`) | Cota SKP Raw (`m`) | Cota Blender v90 (`m`) | Fuente / Nota Técnica |
|---|---:|---:|---:|---|
| **Espejo normal Río Paraná (EBY)** | `+83.00` | `-9.97` a `-8.00` | `-3.50` | Nivel normal embalse Yacyretá (Posadas) |
| **Av. Costanera — Calzada asfalto** | `+84.50` a `+84.70` | `-1.85` a `-1.65` | `-1.86` | Resguardo hidráulico EBY `+1.50..+1.70 m` |
| **Paseo costero — Solado / Cordón / Baranda** | `+84.70` / `+84.90` / `+85.80` | `-1.75` a `-1.65` | `-1.76` / `-1.58` / `-0.78` | Vereda terracota+crema + zócalo + pasamanos |
| **Anfiteatro — Murallón basal (base → cornisa)** | `+84.70` → `+89.90` | — | `-1.78` → `+5.40` | Muro frontal con mural sobre Costanera |
| **Anfiteatro — Escenario / Edificio posterior** | `+86.00` / `+95.00..+100.50` | — | `+5.75` → `+16.20` | Escenario + cuerpo curvo 2 niveles `#3D4A59` |
| **Torre Edmon — 2° Subsuelo / Punta Pilotes** | `+94.20` / `+89.00` | — | — | Informe Geotécnico Ing. Leoni (Basalto sano) |
| **Torre Edmon — 1° Subsuelo / Terreno natural** | `+96.70` / `+97.90..+98.70` | — | — | Roca Serra Geral (`RQD 90-100%`) |
| **Torre Edmon — Planta Baja (Hall `+0.00 m`)** | `+99.50` a `+100.70` | `+15.38` | `+15.38` | `Z_blend_canonico = Z_skp_raw + 3.32` en canon JSON; NPZ v80/v90 conserva `+15.38` |
| **Roque González (Esq. Cabral → Cul-de-sac N)** | `+100.00` → `+96.86` | `15.31` → `14.11` | `~+13.50..+14.85` | Pendiente descendente `S→N` (`3.3% a 5.2%`) |
| **Meseta Parque Paraguayo / Museo Cambas** | `+100.00` a `+104.50` | — | `+14.20` | Cota máxima en Museo Cambas (`+104.50 m`) |
| **Torre Edmon — Coronamiento Piso 14** | `+141.30` | `+71.35` | `+63.57` (baranda) / `+71.35` | `55.97 m` s/ PB; `~73.2 m` s/ Costanera |

---

## 2. Murallón de Piedras y Escollera Costera (Franja 7: Cota `+84.70 m` → `+83.00 m`)

> **Restricción Dura de Ingeniería y Paisajismo:** Desde la viga/cordón de baranda (`borde exterior Franja 6`) hasta el espejo del Río Paraná (`Franja 7`), el revestimiento es **100% mineral (`0` árboles, `0` palmeras, `0` arbustos)**. Cualquier vegetación fuera de la baranda invalida el modelo.

El cruzamiento entre [`cmp_06I_Krea3_Edit.jpg`](file:///C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/e6747a0b-b4fd-47c0-8be9-a620527a25c2/scratch/cmp_06I_Krea3_Edit.jpg) (destacado por el cliente), la lámina `08_LAMINA_MORFOLOGIA_MATERIALES_Y_DISENO_COSTANERA_POSADAS.png` y las fotografías aéreas/peatonales reales (`Costanera_Posadas_Real\images (2).jpg`, `images (3).jpg`, `images (5).jpg`, `2472_1322098044.jpg`, `videoframe_10875.png`) define **dos tipologías reales de defensa costera contiguas**:

### 2.1 Tipología A — Escollera de Piedra Basáltica Angular (Punta Gómez y Base Anfiteatro: `s = -80 m .. +130 m`)
Es la observada en primer plano continuo en `cmp_06I_Krea3_Edit.jpg` e `images (3).jpg`:
- **Geometría de sección:**
  - Coronamiento en viga-cordón de hormigón visto (`ancho = 0.28 m`, `alzada = 0.20 m` sobre solado terracota, cota superior `+84.90 m IGM`).
  - **Talud continuo inclinado a `30°–38°`** (`1.3H:1V` a `1.7H:1V`) que desciende **`1.70 m` verticales** desde la base de la viga de borde (`+84.70 m`) hasta el nivel de agua (`+83.00 m`), con un desarrollo horizontal emergente de **`2.20 a 3.20 m`** y prolongación sumergida hasta pie de escollera (`~+80.50 m`, total horizontal `4.5–6.0 m`).
- **Especificación material:** Enrocado grueso de **piedra basáltica / piedra mora angular** (`d50 = 0.35–0.85 m`, espesor de coraza `0.80–1.10 m`) en tonos gris antracita (`#2C2E33`) con vetas marrón-rojizas ferruginosas del basalto misionero (`#3B2F2D / #4A3A35`), apoyado sobre geotextil no tejido y filtro granular de piedra partida sobre terraplén EBY.
- **Baranda Tipo B:** Postes metálicos **verticales rectos** gris claro galvanizado cada `1.80–2.00 m`, altura `0.90 m` sobre cordón (`1.10 m` sobre solado), con pasamanos superior tubular (`Ø ~60 mm`) y `3` caños horizontales intermedios (`Ø ~25 mm`).

### 2.2 Tipología B — Manta de Bloques Articulados Ocre + Pie Basáltico (Bahías Oeste `s < -80 m` y Sureste `s > +130 m`)
Documentada en `08_LAMINA` Panel 2B, `caption.jpg`, `2472_1322098044.jpg` e `images (5).jpg`:
- **Geometría:** Mismo resguardo (`+84.70 m` → `+83.00 m`) e inclinación (`30°–35°`), dividida en dos bandas:
  - **Tercio superior/medio (`1.50–2.20 m` horiz.):** Manta de bloques premoldeados articulados de hormigón color ocre/arena (`#9E8462`) sobre geotextil.
  - **Tercio inferior húmedo y sumergido (`2.00–3.00 m` horiz.):** Pie rompedor de olas en escollera basáltica angular (`#2C2E33`).
- **Baranda Tipo A (`images (5).jpg`):** Postes metálicos gris oscuro inclinados/trapezoidales con cartela base atornillada cada `1.80–2.00 m`, pasamanos superior plano/ovalado ancho gris claro y `3` varillas horizontales (`h = 1.05–1.10 m` sobre solado).

---

## 3. Sección Transversal y Trazado de Av. Costanera (`700 m`: `s = -350 m` a `+350 m`)

### 3.1 Esquema de Perfil Transversal Tipo (Sur → Norte)

```text
BARRANCA / ANFITEATRO                                                                      RÍO PARANÁ
[+86..+100 m]    F1       F2 (2 carr.)    F3 (Med.)    F4 (2 carr.+dárs.)   F5 (Bici+Caz.)      F6 (Paseo Ancho)        F7 (0% ÁRBOLES)
                  |        |    |          |   |        |    |     |         |     |     |       |                  |    \
  Talud verde /   | Horm.  | Asfalto 6.2m  |Césp|       | Asf. 6.4m + 2.3m |Bici |Caz. |       | Baldosas Terrac. |Bar. \ Escollera Basalto
  Muro Anfi.  ====|=======||=============||====||=======|==========|========||=====|=====|=======|==================|=====\\  30°-38°
                1.5m      |    6.20m     |2.6-4.5|      |      6.40m (+2.3) |1.8m |1.2m |       |    4.20-4.80m    |1.1m  \\~~~~~~ +83.00m
                       Cordón #E5B822   Poste Doble    Cordón #E5B822       #3B6E4C Bancas      #A8483B + #E2D8C5   Farol   \ Pie sumergido
                                        Recto h=9.5m   (Dársena paralela)          c/40m        Guardas c/6.5m      Verde
```

### 3.2 Especificación de las 7 Franjas y Mobiliario Urbano
1. **Franja 1 — Vereda Interna (`1.40–2.20 m`, típica `1.50 m`):** Hormigón gris cepillado, adosada al pie natural de la barranca bajo Torre Edmon y al **murallón basal corto del Anfiteatro (`U_v90 = 42..96 m`)**; se ensancha en desembarco de Escalera 113p (`s = -70 m`) y Escalera 40p (`s = +50 m`).
2. **Franja 2 — Calzada Sur sentido SE (`6.20 m`, `2 × 3.10 m`):** Asfalto (`#4A4E54`), pendiente de bombeo `2.0%`, `maxspeed = 30 km/h`, **cordones amarillos (`#E5B822`)** ambos bordes (`h = 0.12–0.14 m`), línea central discontinua blanca (`3 m / 6 m`) y cebras blancas `PARE` en `WAY 262982293` (`s = -70 m`) y `WAY 262982288` (`s = +50 m`).
3. **Franja 3 — Mediana Central (`2.60 m` en ápex Punta Gómez; `4.50–6.20 m` en rectas):** Cinta verde de césped confinada por cordones amarillos `#E5B822`. Porta **columnas metálicas RECTAS dobles** (`h = 8.5–10.5 m`, brazo recto transversal perpendicular al eje, `2` luminarias LED cálidas) cada **`26–30 m`** alternadas con palmeras Pindó en tramos amplios. *(Prohibidos brazos curvos en V/Y).*
4. **Franja 4 — Calzada Norte sentido NW (`6.40 m` + dársena paralela `2.30 m`):** `2` carriles asfaltados más bahía longitudinal discontinua de estacionamiento paralelo junto al cordón Norte (`images (2).jpg`, `images (3).jpg`), demarcada con línea blanca de borde continua e interrumpida en sendas `PARE`.
5. **Franja 5 — Bicisenda + Cazuelas y Bancas (`2.50–3.20 m`):**
   - **Bicisenda bidireccional (`1.70–1.90 m`):** Hormigón pintado acrílico verde **`#3B6E4C`**, línea discontinua central blanca y pictogramas blancos de bicicleta.
   - **Banda de cazuelas y mobiliario (`1.00–1.30 m`):** Alcorques de arbolado urbano (lapachos rosados / especies nativas cada `10–15 m`) + columnas rectas simples hacia calzada Norte + **bancas urbanas escasas (`c/ 35–50 m`)** de listones negros (`#232325`) sobre patas blancas (`#ECEEEF`), emplazadas junto al borde bicisenda/cazuelas **mirando hacia el Río Paraná**.
6. **Franja 6 — Paseo Peatonal Costero Ancho (`4.20–4.80 m` típico; `8.0–12.0 m` en plaza oeste):** Pavimento de **baldosas calcáreas ranuradas rojo terracota (`#A8483B`)** en paños cuadrangulares delimitados por **guardas crema (`#E2D8C5`)** cada `4.5–6.5 m`. Incluye **farolas peatonales bajas (`h = 3.20–3.60 m`)** verde oscuro (`#1E4628`) con difusor cónico invertido LED cálido cada **`15–20 m`** próximas a la baranda.
7. **Franja 7 — Escollera Mineral y Río (`3.50–5.50 m` horiz.):** Según Sección 2 (`0%` árboles).

### 3.3 Trazado Planimétrico Real OSM (`s = -350 m` a `+350 m`)

| Estación `s_rel` (`m`) | Latitud / Longitud | `UV0` (`u0, v0`) `m` | Azimut (`°`) | Radio `R` (`m`) | Sep. Eje Sur↔Norte (`m`) | Sep. Sur↔Bicisenda (`m`) | Sep. Sur↔Paseo Costa (`m`) | Hito / Empalme Vial |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| `-350.0` | `-27.3521513, -55.8963441` | `(-264.24, -63.72)` | `97.8°` | Recto | `12.25` | `15.71` | `29.67` | Tramo Oeste / plaza costera ancha |
| `-300.0` | `-27.3522130, -55.8958431` | `(-225.52, -32.08)` | `97.8°` | Recto | `12.13` | `17.30` | `24.70` | Empalme **C. Eugenio Ramírez (`WAY 303459750`)** + Destacamento |
| `-250.0` | `-27.3522967, -55.8953476` | `(-185.39, -2.48)` | `106.9°` | `-167.7` | `12.75` | `17.84` | `24.03` | Curva derecha transición a recta Villa Sarita |
| `-200.0` | `-27.3524887, -55.8948919` | `(-139.17, +16.07)` | `118.4°` | Recto | `13.42` | `19.13` | `23.03` | Recta aproximación Oeste |
| `-100.0` | `-27.3529184, -55.8940019` | `(-44.47, +48.20)` | `118.4°` | Recto | `12.39` | `16.65` | `20.11` | Frente Oeste Torre Edmon |
| `-70.0` | `-27.353048, -55.893735` | `(-17.29, +57.42)` | `118.7°` | `-1690.5` | `12.11` | `16.41` | `19.01` | **Senda `PARE` Oeste (`WAY 262982293`) + Pie Escalera 113p** |
| `0.0` | `-27.3534002, -55.8931496` | `(+51.90, +73.68)` | `128.3°` | `-586.5` | `8.92` | `14.05` | `17.12` | **Centro frente Escenario Alcibíades Alarcón** |
| `+50.0` | `-27.3537040, -55.8927759` | `(+101.65, +77.89)` | `144.6°` | **`-57.6`** | `10.07` | `12.61` | `16.00` | **Ápex Punta Gómez + `PARE` Este (`WAY 262982288`) + Esc. 40p** |
| `+100.0` | `-27.3541325, -55.8926194` | `(+146.88, +56.98)` | **`165.0°`** | Recto | `11.74` | `14.32` | `19.39` | Recta giro SE (`46.6°` de deflexión acumulada) |
| `+200.0` | `-27.3549978, -55.8923299` | `(+236.43, +12.84)` | `152.5°` | `+110.4` | `12.59` | `15.11` | `20.09` | Contracurva izquierda hacia bahía SE |
| `+300.0` | `-27.3557056, -55.8917027` | `(+335.97, +5.00)` | `140.1°` | Recto | `11.28` | `14.09` | `18.22` | Bahía SE paralela a sector Parque / Troazzi |
| `+350.0` | `-27.3560577, -55.8913853` | `(+385.83, +1.50)` | `142.7°` | `-2319.3` | `11.68` | `14.17` | `17.80` | Límite Este relevamiento (`+350 m`) |

---

## 4. Circuito Vial Cívico (`Legislatura ↔ Parque Paraguayo ↔ Anfiteatro ↔ Beato Roque González ↔ Barranca`)

### 4.1 Pavimentos, Sentidos y Geometría por Arteria (Verificación OSM + Foto Terreno)
- **Calle Beato Roque González (`Calle 41`):**
  - *Cuadra Norte frente Torre Edmon (`WAY 43573581`, `96.1 m`, `az 186.9°`, `oneway=no`):* **Asfalto** (`foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg` y OSM), calzada `~7.0–7.5 m`, veredas de hormigón/laja, culmina en **cul-de-sac** sobre la barranca / Pasaje Rocha. Desciende **`3.14 m` (`+100.00 m` → `+96.86 m IGM`, pendiente longitudinal `3.3% a 5.2%`)**; sus 3 portones vehiculares acompañan ese declive (`Z_SKP = 15.31 m` Sur → `14.11 m` Norte).
  - *Tramo hacia Parque/Legislatura (`WAY 282646944`, `103.3 m`, `2 carriles, oneway=yes`; `WAY 318677076`, `624.6 m`, `parking:lane:both=parallel`):* Carpeta asfáltica (`maxspeed 40 km/h`).
- **Calle Sargento Cabral (`WAY 143890973/1021041026/255443036`, `az ~277°`) y Calle Alberdi (`WAY 340590822/43573479`, `az ~356°–7°`):** Ambas con carpeta **asfáltica**, `oneway=yes`, `maxspeed 40 km/h` (Alberdi sur con estacionamiento paralelo izq. / diagonal 45° der.).
- **Calle Constituyentes Provinciales / ex Ivanowski (`WAY 43573483/1113047612`):** Carpeta **asfáltica**, `oneway=yes`; alberga el conjunto de la **Cámara de Representantes / Legislatura** (`N° 1980/1925`: edificio histórico neoclásico blanco `1944–1948` de `3` niveles y `h = 15 m` `WAY 260607554` + torre/anexo vidriado de `10` niveles `WAY 361792506` + playa de estacionamiento en hormigón `WAY 327342023` y calles internas de servicio asfaltadas `WAY 327342024/25`).
- **Circunvalación Parque Paraguayo y Explanada Anfiteatro:** Camino superior curvo de hormigón iluminado (`WAY 304386940`, `165.6 m`) + tramos internos asfaltados con señalización vial y miradores de baldosas terracota/ocre (`videoframe_10875.png`). La explanada superior frente al acceso al Anfiteatro es un playón de **tierra compactada / grava marrón** con vereda perimetral de hormigón (`streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg`).
- **Situación real del empedrado tradicional:** Aunque Villa Sarita conserva sustrato histórico de empedrado, **todo el circuito vehicular inmediato citado presenta carpeta asfáltica sobre la traza** (`asfalto` / `asfalto sobre empedrado`); el empedrado visto (`surface=sett`) queda restringido a pasajes periféricos internos como `Pasaje 53A` (`WAY 350269315`).

### 4.2 Obras de Contención y Escalinatas de Bajada por la Barranca
1. **Muro perimetral de piedra mora y ladrillo (Roque González / Explanada Anfiteatro):** Mampostería de **piedra mora / basalto misionero** (`h = 0.90–1.30 m`) rematada por **`3–4` hiladas de ladrillo macizo rojo visto** formando albardilla, y portada con letras corpóreas blancas **`ANFITEATRO`** mirando al Parque.
2. **Geotecnia y pantalla en lindero Sur de Torre Edmon (`Informe Ing. Leoni`):** Basalto alveolar y masivo Formación Serra Geral (`γ = 2.17 tn/m³`, `qu = 34–50 MPa`, `E = 854 MPa`, `c = 1.45 MPa`, `φ = 32°`, `RQD 90–100%` desde `+94.20 m`); contención de subsuelos contra lindero Sur (`18.50 m`) mediante pilotes perforados `Ø = 0.60 m` (punta en `+89.00 m`) con anclajes postensados inclinados `20°`.
3. **Escalera Pasaje Rocha / Norte Torre Edmon (`WAY 304457986`):** **`113 escalones`** en hormigón con baranda e iluminación (`len = 63.3 m`, sin rampa), conecta fin de Calle Roque González (`+100.00/+96.86 m`) con senda `PARE` Oeste (`+84.70 m`), salvando `~15.3 m` de barranca.
4. **Escalera Este Anfiteatro (`WAY 262986400`):** **`40 escalones`** en hormigón con baranda e iluminación (`len = 29.9 m`, sin rampa), vincula plataforma Este / ascensor con senda `PARE` Este en Costanera.

---

## 5. Complejo Estructural del Anfiteatro "Manuel Antonio Ramírez"

Basado en `Drone_Anfiteatro_Costanera/images.jpg`, `images (1).jpg`, `videoframe_10875.png`, `cmp_06I_Krea3_Edit.jpg` y `92_generar_pase_3d_costanera_curva_v90.py`:
- **Cimentación y Murallón Basal (`U_v90 = 42..96 m`, `len ~50–54 m`):** Empotrado en el macizo basáltico de la barranca. Sobre la vereda interna de Costanera (`+84.70 m`) se eleva un **paredón basal corto (`h = 4.8–5.4 m`)** compuesto por zócalo de piedra mora/hormigón, mural policromo misionero y cornisa superior clara/roja (`+89.90 m`). *(Regla crítica: NO extender este muro hacia el Oeste frente a Torre Edmon, donde la barranca debe permanecer como talud verde natural).*
- **Hemiciclo de Gradas:** **5 sectores radiales** en abanico de hormigón armado pintado (terracota en flancos laterales, beige/durazno en sector central), divididos por **4 escaleras radiales** (`WAY 262982271..280`, tramos de `20 escalones` con pasamanos metálicos) y separados del escenario por un foso atravesado por un **puente/pasarela peatonal central**.
- **Edificio Escenario "Alcibíades Alarcón" (`WAY 262982263`, cuerda `~47.8 m`):** Cuerpo curvo posterior de **2 niveles en gris pizarra (`#3D4A59`)** apoyado sobre el murallón basal mediante un pórtico rítmico de **columnas metálicas verticales negras (`#1A1A1A`)** en voladizo parcial hacia Costanera. Plataforma superior trapezoidal de borde curvo abierta hacia el río (sin cúpula cerrada), con `4+` mástiles verticales traseros para pantalla/malla acústica y parrilla de iluminación.
- **Torre Ascensor Panorámico y Anexo Este (`U_v90 = 91.0..94.6 m, V_v90 = 69.5..73.4 m`):** Prisma vertical metálico/acristalado (`~3.6 × 3.7 m`, `h ~23.3 m` sobre vereda Costanera) en azul-pizarra oscuro con franja vertical blanca (capacidad `10–12` personas, vincula vereda `+84.70 m` con nivel escenario/platea baja), acompañado a su flanco izquierdo/Este por un **pabellón anexo vidriado de 2 niveles** sobre basamento de hormigón, bloque de sanitarios (`WAY 262986396`) y el arranque de la **Escalera Este de 40 escalones (`WAY 262986400`)**.
