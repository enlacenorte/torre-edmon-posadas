# Relevamiento Arquitectónico Integral — Terraza Panorámica (Piso 14), Piscina, Solárium, Gym y Amenities de Basamento (Torre Edmon / Costa Posadas)

> **Estado del Documento:** Relevamiento Técnico Definitivo Auditado (`2026-10-25`)
> **Ubicación del Inmueble:** Calle Beato Roque González (entre Gral. Paz y Colón), Barrio Villa Blosset / Costanera, Posadas, Misiones
> **Lámina Técnica Maestra:** [`plano_relevamiento_terraza_y_amenities.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/plano_relevamiento_terraza_y_amenities.png)
> **Datos Crudos Extraídos (3D SKP):** [`g234_terraza_inventario.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/data/g234_terraza_inventario.json) · [`skp_rooftop_items.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/data/skp_rooftop_items.json)

> **Carácter Dominial y Funcional:** La totalidad de la **Terraza / Azotea (Piso 14)**, al igual que el **Hall de Entrada en Planta Baja**, constituye un **Área 100% Común de uso compartido del edificio** (no posee división en unidades funcionales A ni B).

---

## 1. Sistema de Etiquetado de Fuentes (Provenance Tags)

Para garantizar trazabilidad forense absoluta entre el modelo tridimensional maestro, los planos vectoriales ejecutivos, las planillas de superficies y el folleto oficial, cada dimensión y especificación lleva su etiqueta de origen:

| Etiqueta | Fuente Primaria Auditada | Nivel de Certeza Geométrica |
| :--- | :--- | :--- |
| **`[SKP-3D]`** | Extracción directa en Python (`sketchup.cp314-win_amd64.pyd`) del grupo maestro **`G234` (`layer: 0-terraza`)** y conductos **`RootG229/G230` (`4-Parrillas`)** dentro de [`Costa Posadas-Modelo 3D.skp`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/Costa%20Posadas-Modelo%203D.skp) (90 subgrupos + 39 instancias rotados ortogonalmente `-7,891°`). | **Exactitud milimétrica ($\pm 0,01\text{ m}$)** en coordenadas ortogonales $(U, V, Z)$ del edificio. |
| **`[CAD]`** | Planos vectoriales [`Planta SUM.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_Arquitectura_General_PDF/Planta%20SUM.pdf), [`3A-COCHERAS ENTREPISO SIN COCHESl.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Set_Ejecutivo_Numerado_1_a_6/3A-COCHERAS%20ENTREPISO%20SIN%20COCHESl.pdf) y [`KURI_180220-p 11 a 13.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_KURI_180220_Completos/KURI_180220-p%2011%20a%2013.pdf). | **Exacto** según cotas explícitas de cada etapa proyectual (2020 vs. 2023/2025). |
| **`[PLANILLA]`** | Tabla oficial de superficies [`KURI_180220-Superficies.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_KURI_180220_Completos/KURI_180220-Superficies.pdf) (columna izquierda rotulada al pie como **`PLANTA S.U.M`**). | **Exacto** para el cómputo de áreas del nivel S.U.M / Entrepiso. |
| **`[RENDER]`** | Láminas oficiales de Amenities en [`Brochure_Arquitectura_Costa_Posadas.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/05_Documentacion_Legal_y_Folletos/Brochure_Arquitectura_Costa_Posadas.pdf) (págs. 29–32: [`brochure_arq_p30.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p30.png), [`brochure_arq_p31.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p31.png), [`brochure_arq_p32.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p32.png)) y [`27_ref_piscina_infinita_rooftop_vista_parana.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/04_Fotografia_Dron_y_Renders/Catalogo_Renders_Referencia_Folleto/27_ref_piscina_infinita_rooftop_vista_parana.png). | **Confirmación visual 1:1** de materialidades, equipamiento deportivo y mobiliario exterior modelados en `G234`. |

---

## 2. Altimetría General y Cotas Verticales de la Azotea (`[SKP-3D]`)

El relevamiento completo en el eje vertical $Z$ del archivo [`Costa Posadas-Modelo 3D.skp`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/Costa%20Posadas-Modelo%203D.skp) permite vincular las cotas absolutas del modelo ($Z_{\text{SKP}}$) con el Nivel de Piso Terminado ($\text{NPT}$) referido a la Planta Baja de acceso ($\text{PB} = Z_{\text{SKP}}\ 15,38\text{ m} \equiv \text{NPT } +0,00\text{ m}$):

| Nivel / Elemento Constructivo | Grupo / Capa en SKP | Cota Absoluta $Z_{\text{SKP}}$ | Cota Relativa $\text{NPT}$ (sobre PB) | Altura / Desnivel Local |
| :--- | :--- | :---: | :---: | :--- |
| **Planta Baja (Acceso y Cocheras PB)** | `1-CAD PB` / `0-COLUMNAS PB` | $15,38\text{ m}$ | **$\pm 0,00\text{ m}$** | Nivel de referencia de planta baja `[SKP-3D]` |
| **Losa de Entrepiso (Cocheras / Gym 3A)** | `0-LOSA ENTREP` | $18,18\text{ m}$ | **$+2,80\text{ m}$** | Coincide exacto con `NP +2,80 m` en plano `3A` `[CAD]` |
| **13 Niveles Residenciales (Pisos 1 a 13)** | `Componente#6` + 10×`#2` + `#4` | $20,60\text{ a }60,35\text{ m}$ | **$+5,22\text{ a }+44,97\text{ m}$** | Paso modular entre losas $\Delta Z = 3,057\text{ m}$ `[SKP-3D]` |
| **Losa Estructural Base de Azotea (Piso 14)** | `G46` (`0-LOSA`) | $60,35\text{ a }60,97\text{ m}$ | **$+44,97\text{ a }+45,59\text{ m}$** | Losa estructural y sub-base de piscina ($28,91 \times 17,29\text{ m}$) |
| **Fondo del Cuenco de Piscina** | `G4` (base bajo `G20`) | **$60,97\text{ m}$** | **$+45,59\text{ m}$** | **$1,40\text{ m}$** por debajo del deck de solárium ($62,37\text{ m}$) |
| **Nivel del Espejo de Agua (Piscina)** | `G20` (`9-Agua`) | **$62,23\text{ m}$** | **$+46,85\text{ m}$** | Tirante de agua neto: **$1,26\text{ m}$** ($0,14\text{ m}$ bajo el deck) |
| **Piso Terminado de Terraza, Solárium y Gym/SUM** | `G4` (`0-terraza`) | **$62,37\text{ m}$** | **$+46,99\text{ m} \approx +47,00\text{ m}$** | Nivel principal de circulación de toda la Azotea (Piso 14) |
| **Coronamiento de Borde Perimetral / Vereda** | `G33` (`[0012_Bisque]`) | $62,57\text{ m}$ | **$+47,19\text{ m}$** | Cordón/zócalo perimetral de $+0,20\text{ m}$ sobre el deck |
| **Baranda Perimetral Vidriada de Azotea** | `G78` + `Componente#12` | $61,87\text{ a }63,57\text{ m}$ | **$+46,49\text{ a }+48,19\text{ m}$** | Altura libre de protección sobre el deck: **$1,20\text{ m}$** |
| **Muretes de Sobrerrecorrido de Ascensores** | `G25` (Oeste) y `G6` (Este) | $62,37\text{ a }63,87\text{ m}$ | **$+47,00\text{ a }+48,49\text{ m}$** | Altura de volumen en terraza: **$1,50\text{ m}$** (con apliques LED) |
| **Dintel de Carpinterías Corredizas (Gym y SUM)** | `6-Carp. Terraza` (`G1..G51`) | $62,37\text{ a }64,68\text{ m}$ | **$+47,00\text{ a }+49,30\text{ m}$** | Altura de paso de hojas corredizas: **$2,31\text{ m}$** (hoja $2,22\text{ m}$) |
| **Paños Fijos Superiores (Banderolas Vidriadas)** | `G81` a `G88` | $64,84\text{ a }65,49\text{ m}$ | **$+49,46\text{ a }+50,11\text{ m}$** | Paños vidriados superiores de **$0,65\text{ m}$** sobre el dintel |
| **Cielorraso Interior y Fondo de Pérgola** | `G79` / `6-Columnas` / `I30–I36` | **$65,49\text{ a }65,55\text{ m}$** | **$+50,11\text{ a }+50,17\text{ m}$** | Altura libre interior / bajo pérgola: **$3,12\text{ a }3,18\text{ m}$** |
| **Viguetas y Coronamiento de Pérgola Casetonada** | `G80` (`Diferencia`) / `G89` | $65,71\text{ a }65,96\text{ m}$ | **$+50,33\text{ a }+50,58\text{ m}$** | Canto superior de pérgola a **$+3,59\text{ m}$** sobre el deck |
| **Remate de Conductos de Parrillas (x2)** | `RootG229` y `RootG230` | **$66,50\text{ m}$** | **$+51,12\text{ m}$** | Chimeneas gemelas negras (**$+4,13\text{ m}$** sobre el deck) |
| **Coronamiento de Sala de Máquinas y Tanques** | `G26` (`Layer0`) | **$65,63\text{ a }71,35\text{ m}$** | **$+50,25\text{ a }+55,97\text{ m}$** | Punto más alto del edificio (**$+8,98\text{ m}$** sobre el deck) |

---

## 3. Desglose Arquitectónico de la Azotea / Rooftop (Piso 14, `NPT +47,00 m`)

Al rotar el grupo maestro `G234[0-terraza]` exactamente **`-7,891°`** (vector unitario longitudinal $U = (0,990531, -0,137290)$ de Oeste a Este, calibrado entre los ejes de las columnas extremas `G8` y `G21`; vector transversal $V = (0,137290, 0,990531)$ de Contrafrente Sur-Oeste a Frente Río Paraná Nor-Este), toda la planta de azotea queda perfectamente ortogonal dentro de un rectángulo estructural de **$28,91\text{ m} \times 17,29\text{ m}$** (`G46`, `499,85 m²`) y una plataforma útil de terraza de **$27,95\text{ m} \times 14,75\text{ m}$** (`G4`, `412,26 m²`).

La planta se organiza en **dos franjas funcionales paralelas al Río Paraná**:
1. **Franja Sur-Oeste Cubierta y Climatizada ($V = 0,11\text{ a }6,93\text{ m}$, profundidad $\approx 6,82\text{ m}$):** integrada por tres volúmenes contiguos (Pabellón Vidriado Oeste, Núcleo Central de Acceso/Servicios y Pabellón Vidriado Este).
2. **Franja Nor-Este Semicubierta y Descubierta frente al Río ($V = 6,85\text{ a }14,86\text{ m}$, profundidad $\approx 8,01\text{ m}$):** integrada por la Galería bajo Pérgola Casetonada con dos comedores exteriores, los dos Soláriums en isla con 8 reposeras y la Piscina Panorámica en "T" de $25,00\text{ m}$ de frente.

---

### 3.1. Piscina Panorámica en "T" con Borde Infinito (`G20` + `G4` · `[SKP-3D]` + `[RENDER]`)

El análisis de los vértices únicos del grupo **`G20` (`layer: 9-Agua`, material `[Water Dark Blue]`)** y de los recortes del deck **`G4` (`0-terraza`)** demuestra que la piscina de azotea posee una **planta simétrica en forma de "T"** diseñada para combinar un carril frontal continuo de borde infinito de $25\text{ m}$ con una piscina central amplia flanqueada por dos islas de solárium:

* **Frente Continuo de Borde Infinito al Río Paraná ($V = 14,66\text{ m}$):**
  * Se extiende desde $U = 1,96\text{ m}$ (extremo Oeste) hasta $U = 26,96\text{ m}$ (extremo Este) $\rightarrow$ **Largo total exacto = $25,00\text{ m}$** `[SKP-3D]`.
* **Tres Sectores Hidráulicos Integrados (Planta en "T"):**
  1. **Canal Lateral Oeste (frente al Solárium Oeste):**
     * Coordenadas: $U \in [1,96..10,76\text{ m}]$ (**$8,80\text{ m}$ de largo**) $\times$ $V \in [13,26..14,66\text{ m}]$ (**$1,40\text{ m}$ de ancho**).
     * Superficie de espejo de agua: **$12,32\text{ m}^2$**.
  2. **Cuenco Central Principal (entre ambas islas de Solárium):**
     * Coordenadas: $U \in [10,76..18,52\text{ m}]$ (**$7,76\text{ m}$ de ancho longitudinal**) $\times$ $V \in [11,36..14,66\text{ m}]$ (**$3,30\text{ m}$ de ancho transversal**).
     * Superficie de espejo de agua: **$25,61\text{ m}^2$**.
     * **2 Escaleras Romanas Sumergidas Enfrentadas (`G4`):** En los bordes Oeste ($U = 10,76\text{ a }11,96\text{ m}$) y Este ($U = 17,32\text{ a }18,52\text{ m}$) del cuenco central se desarrollan sendas escalinatas sumergidas de **4 peldaños de $0,30\text{ m}$ de huella cada uno** ($1,20\text{ m}$ de desarrollo horizontal por escalera) y contrahuellas de $\approx 0,28\text{ m}$ ($Z = 62,09 \rightarrow 61,81 \rightarrow 61,53 \rightarrow 61,25 \rightarrow 60,97\text{ m}$) `[SKP-3D]`.
  3. **Canal Lateral Este (frente al Solárium Este):**
     * Coordenadas: $U \in [18,52..26,96\text{ m}]$ (**$8,44\text{ m}$ de largo**) $\times$ $V \in [13,26..14,66\text{ m}]$ (**$1,40\text{ m}$ de ancho**).
     * Superficie de espejo de agua: **$11,82\text{ m}^2$**.
* **Superficie Neta Total del Espejo de Agua (`G20`):**
  $$12,32\text{ m}^2 + 25,61\text{ m}^2 + 11,82\text{ m}^2 = \mathbf{49,75\text{ m}^2} \text{ netos}$$
  *(Dentro de un rectángulo envolvente de $25,00 \times 3,30\text{ m} = 82,50\text{ m}^2$; volumen estimado de agua a tirante completo de $1,26\text{ m}$: $\approx 60\text{ m}^3$ / $60.000\text{ litros}$).*

---

### 3.2. Solárium en Dos Islas de Porcelanato Gris y 8 Reposeras (`G4` + `6-Reposeras` · `[SKP-3D]` + `[RENDER]`)

Encastradas en los recodos Oeste y Este de la piscina en "T" ($V \in [11,36..13,26\text{ m}]$, prolongándose hacia el Sur hasta $V = 10,31\text{ m}$) se ubican las **dos plataformas de Solárium** revestidas en placas de porcelanato gris oscuro (`[Polished Concrete Old]` en SKP, visibles en [`brochure_arq_p30.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p30.png) y [`brochure_arq_p31.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p31.png)) con borde blanco atérmico de $0,15\text{ m}$ (`[Quartz Light Grey]`):

| Sector de Solárium | Coordenadas de Isla ($U \times V$) | Superficie de Isla | Equipamiento de Reposeras (`Espreguicadeiras#2` y `#3`) | Posición Exacta $U$ de cada Reposera ($0,80 \times 1,86\text{ m}$, $h=0,57\text{ m}$) |
| :--- | :---: | :---: | :--- | :--- |
| **Solárium Oeste** (frente al Gym) | $U \in [1,96..10,76\text{ m}]$ ($8,80\text{ m}$) $\times$ $V \in [11,36..13,26\text{ m}]$ ($1,90\text{ m}$) | **$16,72\text{ m}^2$** (+ faja sur de $8,80\times 1,05\text{ m}$) | **4 Reposeras** en 2 pares con estructura de madera y colchoneta blanca (`I6, I10` + `I5, I13`) | • Par 1: `I6` ($U=2,16..2,96\text{ m}$) y `I10` ($U=3,22..4,02\text{ m}$)<br>• Par 2: `I5` ($U=5,20..6,00\text{ m}$) y `I13` ($U=6,26..7,06\text{ m}$)<br>• Todas en $V \in [10,78..12,64\text{ m}]$ |
| **Solárium Este** (frente al Quincho/SUM) | $U \in [18,52..26,96\text{ m}]$ ($8,44\text{ m}$) $\times$ $V \in [11,36..13,26\text{ m}]$ ($1,90\text{ m}$) | **$16,04\text{ m}^2$** (+ faja sur de $8,44\times 1,05\text{ m}$) | **4 Reposeras** en 2 pares simétricos (`I9, I12` + `I8, I11`) | • Par 3: `I9` ($U=22,31..23,11\text{ m}$) y `I12` ($U=23,38..24,18\text{ m}$)<br>• Par 4: `I8` ($U=25,23..26,03\text{ m}$) y `I11` ($U=26,39..27,19\text{ m}$)<br>• Todas en $V \in [10,67..12,53\text{ m}]$ |

---

### 3.3. Galería Semicubierta, Pérgola Casetonada de 5 Columnas y 2 Comedores Exteriores (`[SKP-3D]` + `[RENDER]`)

Entre la línea de fachada vidriada de los pabellones cubiertos ($V = 6,85\text{ m}$) y el inicio del sector de solárium/piscina ($V = 10,31\text{ m}$) se desarrolla una **Galería Semicubierta continua** de **$28,68\text{ m}$ de largo $\times$ $3,46\text{ m}$ de ancho** (**$99,23\text{ m}^2$ semicubiertos**):

1. **Estructura de Pérgola Casetonada de Hormigón (`G80:Diferencia` + `G89`):**
   * Cubre toda la banda $U \in [0,12..28,80\text{ m}]$ hasta $V = 10,31\text{ m}$ (cota de fondo de losa $Z = 65,50\text{ m}$, altura libre **$3,13\text{ a }3,18\text{ m}$** sobre el deck).
   * Cuenta con **57 viguetas transversales (`G89`)** de **$0,10\text{ m}$ de espesor $\times$ $0,25\text{ m}$ de altura** ($Z = 65,71..65,96\text{ m}$) y **$2,81\text{ m}$ de luz libre** ($V = 6,98\text{ a }9,79\text{ m}$), moduladas cada **$0,45\text{ m}$ a eje** ($0,35\text{ m}$ de separación libre entre viguetas) desde $U = 1,61\text{ m}$ hasta $U = 27,15\text{ m}$.
2. **5 Columnas Cilíndricas de Hormigón Visto (`layer: 6-Columnas`, $\varnothing = 0,19\text{–}0,20\text{ m}$, altura $3,18\text{ m}$):**
   * Alineadas sobre el eje **$V = 10,00\text{ m}$** ($V \in [9,91..10,10\text{ m}]$):
     * **Columna 1 (`G8`, extremo Oeste):** $U = 0,935\text{ m}$ ($U \in [0,84..1,03\text{ m}]$).
     * **Columna 2 (`G45`, intermedia Oeste):** $U = 5,655\text{ m}$ ($U \in [5,56..5,75\text{ m}]$) $\rightarrow$ luz entre Col. 1 y Col. 2 = **$4,72\text{ m}$**.
     * **Columna 3 (`G14`, eje central):** $U = 14,495\text{ m}$ ($U \in [14,40..14,59\text{ m}]$) $\rightarrow$ luz entre Col. 2 y Col. 3 = **$8,84\text{ m}$**.
     * **Columna 4 (`G3`, intermedia Este):** $U = 23,295\text{ m}$ ($U \in [23,20..23,39\text{ m}]$) $\rightarrow$ luz entre Col. 3 y Col. 4 = **$8,80\text{ m}$**.
     * **Columna 5 (`G21`, extremo Este):** $U = 28,045\text{ m}$ ($U \in [27,95..28,14\text{ m}]$) $\rightarrow$ luz entre Col. 4 y Col. 5 = **$4,75\text{ m}$**.
3. **Iluminación Exterior Integrada en Pérgola y Muros:**
   * **7 Spots LED embutidos en cielorraso (`I30` a `I36`, `spot lamp`, $\varnothing = 0,24\text{ m}$):** alineados en $V = 8,50..8,74\text{ m}$ ($Z = 65,50\text{ m}$) en las posiciones $U = 1,63\text{ m}$, $6,35\text{ m}$, $10,37\text{ m}$, $14,99\text{ m}$, $20,61\text{ m}$, $23,79\text{ m}$ y $27,98\text{ m}$.
   * **8 Apliques Bidireccionales en Pilares de Fachada (`G56` a `G63`, $0,08 \times 0,11 \times 0,13\text{ m}$):** instalados a $Z = 64,35\text{ m}$ ($+1,98\text{ m}$ sobre el piso) en $V = 6,93..7,04\text{ m}$.
4. **2 Comedores Exteriores Bajo Pérgola (`Outdoor Table Set`, `I7` e `I4`):**
   * **Comedor Exterior Oeste (`I7`, frente al Pabellón Oeste):** $U \in [2,75..5,67\text{ m}]$ $\times$ $V \in [7,96..9,88\text{ m}]$ (envolvente de **$2,92 \times 1,92\text{ m}$**, $h = 0,84\text{ m}$), compuesto por mesa rectangular para **6 comensales** y 6 sillas con apoyabrazos (visible en [`brochure_arq_p31.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p31.png)).
   * **Comedor Exterior Este (`I4`, frente al Pabellón Este):** $U \in [23,33..26,25\text{ m}]$ $\times$ $V \in [7,99..9,91\text{ m}]$ (envolvente simétrica de **$2,92 \times 1,92\text{ m}$** para **6 comensales**).
5. **2 Volúmenes Bajos de Sobrerrecorrido de Ascensores (`G25` y `G6`, `layer: 6-ASC`) y Jardineras (`I37`, `I38`):**
   * **Pleno Ascensor Oeste (`G25`):** $U \in [7,70..9,93\text{ m}]$ (**$2,23\text{ m}$**) $\times$ $V \in [7,99..10,21\text{ m}]$ (**$2,22\text{ m}$**), altura **$1,50\text{ m}$** ($Z = 62,37..63,87\text{ m}$), equipado con **7 apliques ovalados tipo tortuga (`G70` a `G77`)** a $Z = 63,60\text{ m}$ y flanqueado al Este por la jardinera **`I37` (`House+plant_11#1`)** de **$0,62 \times 1,44\text{ m}$** ($U = 9,93..10,55\text{ m}, V = 8,36..9,80\text{ m}$).
   * **Pleno Ascensor Este (`G6`):** $U \in [18,95..21,18\text{ m}]$ (**$2,23\text{ m}$**) $\times$ $V \in [7,99..10,21\text{ m}]$ (**$2,22\text{ m}$**), altura **$1,50\text{ m}$**, equipado con **7 apliques ovalados (`G64` a `G69`, `G75`)** y flanqueado al Oeste por la jardinera **`I38`** de **$0,62 \times 1,44\text{ m}$** ($U = 18,33..18,95\text{ m}, V = 8,36..9,80\text{ m}$), exactamente como se observa en [`brochure_arq_p30.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p30.png).

---

### 3.4. Los Tres Volúmenes Cubiertos Climatizados de la Azotea (`[SKP-3D]` + `[RENDER]`)

La mitad Sur-Oeste de la azotea ($V = 0,11\text{ a }6,93\text{ m}$) alberga **$164,12\text{ m}^2$ cubiertos totales**, divididos en dos pabellones vidriados en esquina con piso de madera clara (`[Wood Floor Light]1`) y un núcleo central de mampostería:

#### A. Pabellón Vidriado Oeste — Gimnasio Panorámico / Fitness Center (`56,07 m²` · `[SKP-3D]` + `[RENDER]`)
* **Ubicación y Dimensiones:** Ocupa el ala Oeste ($U \in [1,64..10,73\text{ m}] \rightarrow 9,09\text{ m}$ exteriores / **$8,90\text{ m}$ útiles**; $V \in [0,30..6,80\text{ m}] \rightarrow$ **$6,30\text{ m}$ útiles**; superficie cubierta = **$56,07\text{ m}^2$**; altura libre = **$3,12\text{ m}$** hasta cielorraso `G79`).
* **Cerramientos Vidriados Corredizos en "L" (`layer: 6-Carp. Terraza`, aluminio anodizado `[Metal Seamed]` + vidrio `[Translucent Glass Dark Green]1`):**
  * **Frente Nor-Este hacia la Piscina ($V = 6,73..6,94\text{ m}$, largo total $8,79\text{ m}$):** dividido por el pilar intermedio `G31` ($0,30 \times 0,23\text{ m}$ en $U = 5,61..5,91\text{ m}$) en dos grandes vanos corredizos:
    * **Vano Frontal Izquierdo (`G47` + hojas `G22, G51, G38`):** **$3,67\text{ m}$ de ancho** ($U = 1,94..5,61\text{ m}$, 3 hojas corredizas de $1,22\text{ m} \times 2,22\text{ m}$) + paño fijo superior `G82` ($3,67 \times 0,65\text{ m}$).
    * **Vano Frontal Derecho (`G1` + hojas `G42, G37, G18, G9`):** **$4,82\text{ m}$ de ancho** ($U = 5,91..10,73\text{ m}$, 4 hojas corredizas de $1,22\text{ m} \times 2,22\text{ m}$) + paño fijo superior `G83` ($4,82 \times 0,65\text{ m}$).
  * **Lateral Oeste hacia la Ciudad ($U = 1,63..1,84\text{ m}$, largo total $6,29\text{ m}$):** dividido por el pilar intermedio `G49` ($0,23 \times 0,30\text{ m}$ en $V = 3,41..3,71\text{ m}$) en dos vanos corredizos simétricos:
    * **Vano Lateral Sur (`G11` + hojas `G0, G35`):** **$2,99\text{ m}$ de ancho** ($V = 0,41..3,41\text{ m}$, 2 hojas de $1,49\text{ m}$) + banderola `G86` ($2,99 \times 0,65\text{ m}$).
    * **Vano Lateral Norte (`G5` + hojas `G7, G40`):** **$2,99\text{ m}$ de ancho** ($V = 3,71..6,70\text{ m}$, 2 hojas de $1,49\text{ m}$) + banderola `G88` ($2,99 \times 0,65\text{ m}$).
  * **Muro Sur de Contrafrente (`G55`):** Mampostería ciega de $9,28\text{ m}$ de largo $\times 0,21\text{ m}$ de espesor ($V = 0,11..0,32\text{ m}$).
* **Equipamiento Confirmado en Renders (`brochure_arq_p31.png` y `p32.png`):** Cinta de correr profesional con pantalla, elíptico, máquina de remo en madera (`WaterRower`), banco plano/inclinado con barra olímpica, rack doble de mancuernas y balones medicinales sobre solado de madera clara.

#### B. Núcleo Central de Acceso, Sanitarios, Office, Escalera y Sala de Máquinas (`63,88 m²` · `[SKP-3D]`)
* **Envolvente General (`G19` + `G34`):** Se ubica entre ambos pabellones vidriados ($U \in [10,73..20,11\text{ m}] \rightarrow$ **$9,38\text{ m}$ de ancho** $\times$ $V \in [0,11..6,93\text{ m}] \rightarrow$ **$6,81\text{ m}$ de profundidad**; superficie cubierta = **$63,88\text{ m}^2$**).
* **Subdivisión Interna Exacta según Mallas de Muros `G19` y `G34`:**
  1. **Hall / Vestíbulo de Acceso a Terraza (`G19` centro):** $U \in [12,96..15,38\text{ m}]$ (**$2,42\text{ m}$**) $\times$ $V \in [4,42..6,85\text{ m}]$ (**$2,43\text{ m} \approx 5,88\text{ m}^2$**), vinculado directamente a la galería exterior mediante la **puerta vidriada central `G15`** de **$1,00\text{ m}$ de ancho $\times 2,00\text{ m}$ de alto** ($U = 14,25..15,25\text{ m}, V = 6,78\text{ m}$).
  2. **Batería de Sanitarios / Vestuario de Azotea (`G19` ala Oeste):** $U \in [10,73..12,96\text{ m}]$ (**$2,23\text{ m}$**) $\times$ $V \in [2,53..6,85\text{ m}]$ (**$4,32\text{ m} \rightarrow 9,63\text{ m}^2$**), contigua al Gimnasio Panorámico.
  3. **Office / Cocina de Apoyo y Parrilla Interior (`G19` ala Este):** $U \in [15,38..19,86\text{ m}]$ (**$4,48\text{ m}$**) $\times$ $V \in [4,42..6,85\text{ m}]$ (**$2,43\text{ m} \rightarrow 10,89\text{ m}^2$**), contigua al Quincho/SUM Este.
  4. **Caja de Escalera Presurizada y Plenos Técnicos Posteriores (`G34`):** $U \in [10,92..19,37\text{ m}]$ (**$8,45\text{ m}$**) $\times$ $V \in [0,11..3,15\text{ m}]$ (**$3,04\text{ m} \rightarrow 25,69\text{ m}^2$**), con tabiques internos en $U = 16,95\text{ m}$ y $U = 18,16\text{ m}$ y circulación en $V = 1,76..3,01\text{ m}$.
* **Sobre-elevación de Sala de Máquinas y Reserva de Agua (`G26`):**
  * Se eleva directamente sobre la mitad delantera del núcleo central: $U \in [10,67..19,78\text{ m}]$ (**$9,11\text{ m}$**) $\times$ $V \in [3,01..6,91\text{ m}]$ (**$3,90\text{ m} \rightarrow 35,53\text{ m}^2$ de planta**), desde $Z = 65,63\text{ m}$ hasta el coronamiento máximo del edificio en **$Z = 71,35\text{ m}$** (**$5,72\text{ m}$ de altura propia**; $\text{NPT } +55,97\text{ m}$).

#### C. Pabellón Vidriado Este — Quincho / SUM Social Climatizado (`44,17 m²` · `[SKP-3D]`)
* **Ubicación y Dimensiones:** Ocupa el ala Este ($U \in [19,86..27,19\text{ m}] \rightarrow 7,33\text{ m}$ exteriores / **$7,00\text{ m}$ útiles**; $V \in [0,30..6,80\text{ m}] \rightarrow$ **$6,31\text{ m}$ útiles**; superficie cubierta = **$44,17\text{ m}^2$**; altura libre = **$3,12\text{ m}$**).
* **Cerramientos Vidriados Corredizos en "L" (`layer: 6-Carp. Terraza`):**
  * **Frente Nor-Este hacia la Piscina ($V = 6,73..6,94\text{ m}$, largo total $7,03\text{ m}$):** dividido al centro por el pilar `G48` ($0,30 \times 0,23\text{ m}$ en $U = 23,23..23,53\text{ m}$) en **dos vanos corredizos idénticos**:
    * **Vano Frontal Izquierdo (`G27` + hojas `G32, G13, G17`):** **$3,37\text{ m}$ de ancho** ($U = 19,86..23,23\text{ m}$, 3 hojas de $1,12\text{ m} \times 2,22\text{ m}$) + banderola `G85` ($3,37 \times 0,65\text{ m}$).
    * **Vano Frontal Derecho (`G36` + hojas `G12, G39, G41`):** **$3,37\text{ m}$ de ancho** ($U = 23,53..26,89\text{ m}$, 3 hojas de $1,12\text{ m} \times 2,22\text{ m}$) + banderola `G84` ($3,37 \times 0,65\text{ m}$).
  * **Lateral Este hacia el Río / Costanera ($U = 26,99..27,20\text{ m}$, largo total $6,29\text{ m}$):** dividido por el pilar `G44` ($0,23 \times 0,30\text{ m}$ en $V = 3,41..3,71\text{ m}$) en **dos vanos corredizos simétricos de $2,99\text{ m}$**:
    * **Vano Lateral Sur (`G10` + hojas `G16, G23`):** **$2,99\text{ m}$** ($V = 0,41..3,41\text{ m}$, 2 hojas de $1,49\text{ m}$) + banderola `G87` ($2,99 \times 0,65\text{ m}$).
    * **Vano Lateral Norte (`G24` + hojas `G50, G29`):** **$2,99\text{ m}$** ($V = 3,71..6,70\text{ m}$, 2 hojas de $1,49\text{ m}$) + banderola `G81` ($2,99 \times 0,65\text{ m}$).
  * **Muro Sur de Contrafrente (`G52`):** Mampostería ciega de $10,01\text{ m}$ de largo $\times 0,24\text{ m}$ de espesor ($V = 0,11..0,35\text{ m}$).

---

### 3.5. Conductos Gemelos de Extracción de Parrillas (`RootG229` y `RootG230` · `layer: 4-Parrillas` · `[SKP-3D]`)

En el eje central del borde Nor-Este de la terraza se elevan los dos conductos verticales de extracción de humos de las parrillas de los niveles residenciales inferiores, modelados en color negro mate (`[0136_Charcoal]2`) y visibles en el render [`brochure_arq_p30.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/brochure_arq_p30.png):
* **Conducto Oeste (`RootG230`, columna de extracción Oeste):** $U \in [12,55..13,39\text{ m}]$ ($0,84\text{ m}$) $\times$ $V \in [14,47..16,30\text{ m}]$ ($1,83\text{ m}$), rematando en **$Z = 66,50\text{ m}$** ($+4,13\text{ m}$ sobre el nivel de terraza).
* **Conducto Este (`RootG229`, columna de extracción Este):** $U \in [15,52..16,36\text{ m}]$ ($0,84\text{ m}$) $\times$ $V \in [14,47..16,30\text{ m}]$ ($1,83\text{ m}$), rematando en **$Z = 66,50\text{ m}$** (separación libre entre ambos plenos = **$2,13\text{ m}$**).

---

## 4. Conciliación Histórica y Funcional: `PLANTA S.U.M` (2020) vs. `Entrepiso 3A` (2023/25) vs. `Rooftop Piso 14`

El cruce de la planilla [`KURI_180220-Superficies.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_KURI_180220_Completos/KURI_180220-Superficies.pdf), el plano [`Planta SUM.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_Arquitectura_General_PDF/Planta%20SUM.pdf), el plano ejecutivo [`3A-COCHERAS ENTREPISO SIN COCHESl.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Set_Ejecutivo_Numerado_1_a_6/3A-COCHERAS%20ENTREPISO%20SIN%20COCHESl.pdf) y el modelo 3D comercial [`Costa Posadas-Modelo 3D.skp`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/Costa%20Posadas-Modelo%203D.skp) resuelve de forma definitiva la incógnita histórica del Dossier Maestro sobre el llamado "Piso 1 / Planta S.U.M":

### 4.1. Etapa 1 — Anteproyecto KURI (`18/02/2020`): Nivel `PLANTA S.U.M` ($\text{NPT } +6,08\text{ m}$ · `[PLANILLA]` + `[CAD]`)
En la planilla [`KURI_180220-Superficies.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/KURI_180220-Superficies_full.png), la primera columna de la izquierda está rotulada explícitamente al pie como **`PLANTA S.U.M`** y corresponde palabra por palabra al plano [`Planta SUM.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/Planta_SUM.png):

| Código en Planilla `KURI_180220` | Designación en `Planta SUM.pdf` | Dimensiones Acotadas en CAD | Superficie Oficial `[PLANILLA]` |
| :--- | :--- | :---: | :---: |
| **`48 SALON`** | Salón S.U.M Principal (Ala Este) | **$13,55\text{ m} \times 10,64\text{ m}$** (+ galería Este de $2,64\text{ m}$) | **$98,87\text{ m}^2$** |
| **`49 BAÑOS` + `50 OFFICE`** | Batería de Sanitarios H/M/Disc. + Office de apoyo | Núcleo húmedo al sur del Salón 48 | **$34,64\text{ m}^2$** |
| *(Fila inferior izq.)* | Salón Oeste (`ESPACIO A DEFINIR` junto a árbol) | **$6,57\text{ m} \times 10,74\text{ m}$** (polígono trapecial Oeste) | **$96,24\text{ m}^2$** |
| *(Fila central)* | Hall Distribuidor de Ascensores ($\text{NPT } +6,08\text{ m}$) | Paso libre de **$2,56\text{ m}$** de ancho frente a 2 ascensores | **$54,07\text{ m}^2$** |
| *(Fila inferior der.)* | Galería / Terraza Semicubierta Norte (`ESPACIO A DEFINIR`) | **$23,84\text{ m} \times 3,36\text{ m}$** sobre frente Norte | **$82,91\text{ m}^2$** |
| **Total Nivel `PLANTA S.U.M`** | Suma de áreas computadas del basamento social (2020) | — | **$366,73\text{ m}^2$** |

### 4.2. Etapa 2 — Legajo Ejecutivo `3A` (`2023/2025`): Nivel `PLANTA DE ENTREPISO` ($\text{NP } +2,80\text{ m}$ · `[CAD]`)
En el juego ejecutivo numerado ([`3A-COCHERAS ENTREPISO SIN COCHESl.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Terraza_Amenities/img/Entrepiso_3A_Gym_Cocheras.png)), el nivel de Entrepiso ($\text{NP } +2,80\text{ m}$, coincidente con la losa `0-LOSA ENTREP` a $Z = 18,18\text{ m}$ sobre $\text{PB} = 15,38\text{ m}$ en el SKP) se optimizó funcionalmente en dos mitades:
* **Mitad Este y Sur (Estacionamiento Vehicular y Bauleras):** Reemplazó el antiguo Salón 48 por **16 cocheras cubiertas (`c1` a `c16`)** servidas por rampa vehicular + sector **`ESPACIO BAULERAS O MOTOS`** acotado en **$3,93\text{ m} \times 2,54\text{ m}$** ($9,98\text{ m}^2$).
* **Mitad Oeste (Amenities de Entrepiso junto al Árbol Patrimonial):** Mantuvo en el ala Oeste un salón de **`GYM`** vidriado con baño propio, patio interno y un **Salón Social / SUM frontal** con toilette accesible y expansión a balcón curvo sobre la ochava Oeste.

### 4.3. Etapa 3 — Configuración Comercial y Modelo 3D Maestro (`Costa Posadas-Modelo 3D.skp` + Folleto 2025)
En el modelo 3D maestro (`G234[0-terraza]`) y en el brochure comercial (`Brochure_Arquitectura_Costa_Posadas.pdf`, págs. 29–32), la totalidad del programa recreativo premium (**Piscina Panorámica en "T" de $25,00\text{ m}$ con borde infinito**, **2 Islas de Solárium con 8 reposeras**, **Galería bajo Pérgola Casetonada con 2 comedores exteriores**, **Gimnasio Panorámico de $56,07\text{ m}^2$** en el Pabellón Vidriado Oeste y **Quincho / SUM Climatizado de $44,17\text{ m}^2$** en el Pabellón Vidriado Este) se consolida en el **Piso 14 / Azotea ($\text{NPT } +47,00\text{ m}$)**, aprovechando la visual ininterrumpida de $180^\circ$ hacia el Río Paraná a casi $50\text{ m}$ de altura.

---

## 5. Cuadro Resumen Maestro de Superficies de la Azotea (Piso 14 · `NPT +47,00 m`)

| Sector de la Azotea (Grupo en `G234[0-terraza]`) | Tipo de Superficie | Dimensiones Principales ($U \times V$) | Superficie Auditada ($\text{m}^2$) | Etiqueta de Fuente |
| :--- | :--- | :---: | :---: | :---: |
| **1. Pabellón Vidriado Oeste — Gimnasio (Fitness Center)** | Cubierta climatizada | $8,90\text{ m} \times 6,30\text{ m}$ ($h=3,12\text{ m}$) | **$56,07\text{ m}^2$** | `[SKP-3D]` + `[RENDER]` |
| **2. Núcleo Central (Hall + Sanitarios $9,63\text{ m}^2$ + Office $10,89\text{ m}^2$ + Esc. $25,69\text{ m}^2$)** | Cubierta común / servicio | $9,38\text{ m} \times 6,81\text{ m}$ ($h=3,12\text{ m}$) | **$63,88\text{ m}^2$** | `[SKP-3D]` (`G19` + `G34`) |
| **3. Pabellón Vidriado Este — Quincho / SUM Climatizado** | Cubierta climatizada | $7,00\text{ m} \times 6,31\text{ m}$ ($h=3,12\text{ m}$) | **$44,17\text{ m}^2$** | `[SKP-3D]` (`6-Carp.`) |
| **Subtotal Superficie Cubierta en Azotea (Piso 14)** | **Cubierta** | **$25,45\text{ m} \times 6,81\text{ m}$ (envolvente)** | **$164,12\text{ m}^2$** | **`[SKP-3D]`** |
| **4. Galería de Expansión bajo Pérgola Casetonada (incluye 2 comedores ext.)** | Semicubierta (pérgola $h=3,18\text{ m}$) | $28,68\text{ m} \times 3,46\text{ m}$ (5 col. $\varnothing 0,20\text{ m}$) | **$99,23\text{ m}^2$** | `[SKP-3D]` (`G80` + `G89`) |
| **5. Islas de Solárium en Porcelanato Gris (Oeste + Este, 8 reposeras)** | Descubierta (solárium seco) | Oeste: $8,80\times 1,90\text{ m}$ · Este: $8,44\times 1,90\text{ m}$ | **$32,76\text{ m}^2$** | `[SKP-3D]` (`G4` + `I5–I13`) |
| **6. Piscina Panorámica en "T" con Borde Infinito (incluye 2 escaleras $4\times 0,30\text{ m}$)** | Espejo de agua descubierto | $25,00\text{ m}$ frente $\times 3,30\text{ m}$ centro / $1,40\text{ m}$ lat. | **$49,75\text{ m}^2$** | `[SKP-3D]` (`G20` · prof. $1,40\text{ m}$) |
| **7. Circulaciones Perimetrales Descubiertas, Plenos `G25/G6` y Bordes `G33`** | Descubierta de apoyo | Perímetro sobre plataforma útil `G4` | **$66,40\text{ m}^2$** | `[SKP-3D]` (`G4` + `G33`) |
| **Total Plataforma Útil de Terraza (`G4` en Piso 14)** | **Total Azotea Útil** | **$27,95\text{ m} \times 14,75\text{ m}$** | **$412,26\text{ m}^2$** | **`[SKP-3D]` (`0-terraza`)** |
| **Total Losa Estructural de Azotea (`G46` con voladizos de pérgola)** | **Total Losa Bruta** | **$28,91\text{ m} \times 17,29\text{ m}$** | **$499,85\text{ m}^2$** | **`[SKP-3D]` (`0-LOSA`)** |
| **Sobre-elevación Sala de Máquinas y Tanques (`G26`, $\text{NPT } +55,97\text{ m}$)** | Técnica sobre azotea | $9,11\text{ m} \times 3,90\text{ m} \times 5,72\text{ m}$ de alto | **$35,53\text{ m}^2$** | `[SKP-3D]` ($Z=65,63..71,35\text{ m}$) |
