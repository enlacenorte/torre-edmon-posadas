# Informe Técnico de Agrimensura y Topografía — Torre Edmon y Entorno Costero-Cívico (Posadas, Misiones)

**Entregables del relevamiento `v100`:**
- Dataset vectorial + grilla DEM transformada a `(U, V, Z)`: [`osm_topografia_450m.json`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/relevamiento_v100/osm_topografia_450m.json) (`1.69 MB`)
- Memoria técnica: [`INFORME_AGRIMENSOR_TOPOGRAFO.md`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/relevamiento_v100/INFORME_AGRIMENSOR_TOPOGRAFO.md)

---

## 1. Fuentes Reales Consultadas y Anclajes del Proyecto

| Fuente / API | Alcance y Parámetros Consultados | Volumen Obtenido |
| :--- | :--- | :--- |
| **Overpass API (OpenStreetMap)** (`https://overpass-api.de/api/interpreter`) | 1) Radio `around:750` m desde `(-27.3538, -55.8930)`<br>2) BBox amplio `-27.3625,-55.9035,-27.3465,-55.8840` (`water`, `coastline`, `highway`, `building`, `leisure`, `landuse`, `barrier`, `tourism`, `historic`) | Fusionado: `40,350` nodos, `5,001` ways, `72` relaciones |
| **Nominatim OSM** (`https://nominatim.openstreetmap.org/search`) | Consultas nominales: `Beato Roque Gonzalez 414`, `Anfiteatro Manuel Antonio Ramirez`, `Parque Republica del Paraguay`, `Camara de Representantes de Misiones`, `Museo Regional Anibal Cambas` | `7` registros verificados con IDs OSM y `lat/lon` |
| **Open-Meteo Elevation API** (`https://api.open-meteo.com/v1/elevation`, Copernicus DEM `GLO-90`) | Grilla regular cada `25 m` en `U=[-450, 500]`, `V=[-425, 225]` + `14` hitos verificados | `1,053` puntos de grilla (`0` nulos) + `14` hitos |
| **Open-Elevation API** (`https://api.open-elevation.com/api/v1/lookup`, SRTM) | Verificación cruzada parcial sobre grilla (limitada a `600` puntos por rate limit HTTP `429`) | `600` puntos superpuestos (`mediana OM - OE = -3.38 m`) |
| **Anclajes locales del proyecto** | [`canon_torre_edmon.json`](file:///c:/Proyecto%20Antigravity%20Edmon/canon_torre_edmon.json), [`89_pilar3_motor_20_pases_maestros_uhd_v83.py`](file:///c:/Proyecto%20Antigravity%20Edmon/89_pilar3_motor_20_pases_maestros_uhd_v83.py), [`92_generar_pase_3d_costanera_curva_v90.py`](file:///c:/Proyecto%20Antigravity%20Edmon/92_generar_pase_3d_costanera_curva_v90.py), `edificio_completo_meshes_uvz_v80_clean.npz`, [`vistas.yaml`](file:///c:/Proyecto%20Antigravity%20Edmon/vistas.yaml), [`ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES.md`](file:///c:/Proyecto%20Antigravity%20Edmon/ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES.md), `edmon_base_canonica_v1.blend`, `costa_posadas_base.blend` | Datums, bounding boxes NPZ (`TOWER_P1_TOP U=[-0.0002,28.9135], V=[-0.0620,20.9086]`) y cámaras verificadas en Blender `4.2.16 LTS` |

> **Nota sobre modelos Blender (`costa_posadas_base.blend` y `edmon_base_canonica_v1.blend`):** La inspección headless en Blender `4.2.16 LTS` confirmó que `costa_posadas_base.blend` (`183,774` objetos, unidad `METRIC`, `scale_length=1.0`, `custom_keys={}`) carece de metadatos EPSG/BlenderGIS y utiliza el mismo sistema métrico local importado desde SketchUp (`Z_skp_raw`: puerta PB `_C-PUERTA1` en `Z=[21.23, 23.20]`, base `15.38`, `6` cámaras `Cam: Escena0..Escena5`), mientras que `edmon_base_canonica_v1.blend` (`7,244` objetos, `7` cámaras) aplica un offset vertical de `+3.32 m` (`Z_blend_canonico = Z_local + 3.32`).

---

## 2. Ecuación Exacta de Transformación `LatLonElev <-> (U, V, Z)`

### 2.1 Datum Geodésico y Proyección Local Métrica
- **Origen catastral de referencia (Torre Edmon, Sección `001`, Chacra `0166`, Manzana `0214`, Parcelas `18-22`, `1,025.50 m²`):**
  - `LAT0 = -27.35351°`
  - `LON0 = -55.8940528°`
- **Factores de escala métrica WGS84 en `LAT0 = -27.35351°`:**
  - `M_PER_DEG_LAT = 110,809.1068 m/°`
  - `M_PER_DEG_LON = 98,942.6354 m/°`
- **Desplazamiento plano Este-Norte `(dE, dN)` respecto a `(LAT0, LON0)`:**
  - `dE = (lon - (-55.8940528)) * 98942.6354`
  - `dN = (lat - (-27.35351)) * 110809.1068`

### 2.2 Transformación Horizontal Canon / `v90` (`+V = 47.1°` NE, `+U = 137.1°` SE)
Centrado sobre la geometría NPZ de `edificio_completo_meshes_uvz_v80_clean.npz` (`U_SYM = 14.4567`, `V0 = 10.4233`, con esquina SW del cuerpo en `(0, 0)` y P1 en `U=[0, 28.9135], V=[0.1180, 20.9086]`):

- **Directa `LatLon -> (U, V)`:**
  - `U = 0.680721 * dE - 0.732543 * dN + 14.4567`
  - `V = 0.732543 * dE + 0.680721 * dN + 10.4233`
- **Inversa `(U, V) -> LatLon`:**
  - `dE =  0.680721 * (U - 14.4567) + 0.732543 * (V - 10.4233)`
  - `dN = -0.732543 * (U - 14.4567) + 0.680721 * (V - 10.4233)`
  - `lat = -27.35351 + dN / 110809.1068`
  - `lon = -55.8940528 + dE / 98942.6354`

### 2.3 Transformación Vertical (`Z_msnm <-> Z_local <-> Z_blend`)
El sistema vertical `v90` / NPZ / SketchUp raw fija el espejo del Río Paraná (`+83.00 m s.n.m.`, cota oficial embalse Yacyretá) en `Z_local = -3.50 m`, lo que define un offset constante de **`86.50 m`**:

- `Z_local = Z_msnm - 86.50`
- `Z_msnm = Z_local + 86.50`
- `Z_blend_canonico = Z_local + 3.32` (en `edmon_base_canonica_v1.blend`)

Comprobación de cotas de control en el modelo:
- **Río Paraná (`Rio_Parana_Cauce` en `v90`):** `+83.00 m s.n.m.` -> `Z_local = -3.50 m` (coincidencia exacta).
- **Av. Costanera (tramo Punta Gómez):** `~+84.70 m s.n.m.` -> `Z_local = -1.80 m` (`v90`: `-1.86..-1.72 m`; `canon`: `-1.85..-1.65 m`).
- **Terreno natural s/ ensayo Leoni (Roque González 414):** `+97.90..+98.70 m s.n.m.` -> `Z_local = +11.40..+12.20 m` (calle/PB proyecto `+99.50..+100.70 m`, PB canónica `Z_local = +15.38 m` = `+101.88 m s.n.m.`).
- **Losa P1 (`TOWER_P1_TOP`):** `Z_local = +21.23 m` (`+107.73 m s.n.m.`), paso típico `+3.058 m`, coronamiento `Z_local = +71.35 m` (`+157.85 m s.n.m.`).

### 2.4 Hallazgo Crítico de Auditoría Geodésica: Discrepancia de ~39.2°–40.2° respecto al Trazado Catastral Real
Al proyectar las vías y parcelas reales de OSM sobre el sistema canon (`47.1°`), se detectó una diferencia angular sistemática entre dos convenciones del proyecto:
- **Trazado catastral real (OSM + SketchUp + láminas dron):** Calle Roque González (`way/43573581`, azimut `~6.9°`/`186.9°`) y la parcela/lindero sur (`way/966718823`, azimut `~6.7°`/`96.7°`) orientan el solar y los balcones de Torre Edmon hacia **`~6.9°–7.9°` NNE** (mientras la Costanera cruza en diagonal a `~119°` SE antes de rodear Punta Gómez).
- **Sistema canon / `v90` (`47.1°` / `137.1°`):** Rota la torre `~39.2°–40.2°` en sentido horario para hacer paralelo `+U` al borde curvo de Punta Gómez (`CTRL_MEDIAN`) y situar el Escenario del Anfiteatro (`way/262982263`) exactamente en `U=[43.58, 91.43] m` (coincidiendo con `U=43,5..91,4 m` documentado en `canon_torre_edmon.json`).
- **Resolución aplicada:** Toda la geometría en `osm_topografia_450m.json` se entrega transformada al sistema canon `v90` (`47.1°`/`137.1°`) para compatibilidad directa con el motor 3D, conservando además `lat/lon` exactos en cada vértice y las coordenadas `u_cad_real / v_cad_real` (`7.9°`) en los hitos de control.

---

## 3. Verificación de Cobertura (`>= 300 m` Antes y Después sobre Costanera)

Tomando como centro el Escenario del Anfiteatro (`anfiteatro_escenario_centro`, `U = 73.42 m`, `V = 55.96 m`):
- **Extremo Noroeste (antes de llegar al Anfiteatro):** `U_min = -488.30 m` (incluye `Rotonda Costanera y Roca`, `way/220436171`, `U=[-488.30, -409.65]`) -> **`561.72 m` de cobertura aguas arriba** (`>= 300 m` VERIFICADO).
- **Extremo Sudeste (después de pasar el Anfiteatro):** `U_max = +1,100.19 m` (incluye `Rotonda Costanera / Cabral / Punta Gómez`, `way/158608707`, `U=[605.75, 634.63]` y continuación `way/209291346`) -> **`1,026.77 m` de cobertura aguas abajo** (`>= 300 m` VERIFICADO).
- **Grilla DEM de elevaciones:** `U=[-450, +500] m`, `V=[-425, +225] m`, paso `25 m` (`1,053` puntos, `0` valores nulos).

---

## 4. Inventario Catastral y Vial Relevado

### 4.1 Paseo Costero y Ribera del Río Paraná
- **Calzadas dobles de Av. Costanera (Obispo/Monseñor Kemerer):** `way/256915413` (carril norte sentido río, `oneway=yes`, `lanes=2`, `U=[-439.45, 622.99]`) y `way/262982261` (carril sur sentido parque/barranca, `oneway=yes`, `lanes=2`, `U=[-412.76, 605.75]`), más prolongaciones SE `way/43573657` y `way/209291346`.
- **Rotondas / Empalmes:** `Rotonda Costanera y Roca` (`way/220436171`, `U=[-488.30, -409.65]`) y rotonda SE en Punta Gómez (`way/158608707`, `U=[605.75, 634.63]`).
- **Cantero central, barandas y veredas:** `way/306027243` (`traffic_island / grass`, `U=[-426.49, 610.44]`), `way/306027244` (baranda metálica costera, `U=[-448.93, 483.09]`), vereda paseo ribereño `way/327153157` y vereda lado barranca `way/282729334`.
- **Línea de agua / ribera real del Río Paraná (`rel/49550`, Embalse Yacyretá):** `way/396089471` (`U=[-491.29, -140.75]`) y `way/396089469` (`U=[-140.75, 1032.56]`, `76` vértices bordeando Punta Gómez frente a Torre Edmon y Anfiteatro en `V ~ 85..116 m`).

### 4.2 Acceso Torre Edmon, Pasaje Peatonal Rocha y Linderos
- **Calle Beato Roque González (`Calle 41`):** `way/43573581` (`U=[26.31, 88.57], V=[-48.82, 24.73]`, culmina en cul-de-sac superior junto al solar), continuada al sur por `way/282646944` y `way/318677076`. Nota Nominatim: el nodo de dirección `414` (`way/282641640`, interpolación par) cae en `U=49.48, V=-7.13`.
- **Pasaje Peatonal Rocha:** `way/304457985` (`footway` desde Roque González `U=[20.26, 26.31], V=[19.13, 24.73]`), `way/304457986` (`steps`, `11` nodos descendiendo la barranca por el borde norte del solar `U=[-2.25, 20.26], V=[19.13, 63.47]`) y `way/262982293` (conexión final a vereda Costanera `V=[63.47, 86.77]`).
- **Linderos inmediatos y edificios vecinos:** Lindero Sur (`way/966718823`, `U=[17.90, 39.83], V=[-15.50, 5.02]` y `way/966718822`), `Edificio Siry` (`way/966743856`, `5` niveles, `Cabral 2002`), Linderos Norte al pie de barranca (`way/493024495`, `way/493024496`). En el radio de `520 m` se vectorizaron **`761` edificios** completos.

### 4.3 Anfiteatro Manuel Antonio Ramírez (`rel/3532467`)
- **Perímetro total y muro superior:** `way/262986402` (`U=[21.65, 125.66], V=[23.29, 78.85]`) y muro `way/143286912` (`barrier=wall`, `V=[-3.37, 41.67]`).
- **Escenario Alcibíades Alarcón:** `way/262982263` (`U=[43.58, 91.43], V=[48.91, 78.85]`), sanitarios `way/262986396` (`U=[109.56, 119.35]`), y **`18` escalinatas y senderos radiales** internos (`way/262982271..301`, `way/262986397..401`, `way/304386940`, `way/327341472`).

### 4.4 Parque República del Paraguay, Legislatura y Red Vial
- **Parque (`way/255443035`, `U=[2.29, 319.51], V=[-206.41, 78.31]`):** incluye **`650` árboles** individuales mapeados (`natural=tree`), `17` polígonos verdes/plazoletas (`Plazoleta Miguel Ángel "Gato" Sánchez` `rel/3753174`, `Plazoleta Ntra. Sra. de la Anunciación` `rel/3532438`), **`49` senderos/escaleras/accesos** y **`10` hitos/monumentos**:
  - **Museo Regional Aníbal Cambas:** `way/255443034` (`U=[167.41, 218.48], V=[-152.07, -101.87]`, centro Nominatim `-27.3555431, -55.8937234`).
  - **Monolito de Asperón / Gratitud Paraguaya (1927):** `node/6028900163` (`U=121.50, V=-20.73`).
  - **Monumentos:** Mariscal Solano López (`node/3127060700`), Sarmiento (`node/12357225842`), San Martín (`node/3107932134`), Misiones en el Bicentenario (`node/3340871267`), Mirador Vicente Cidade (`node/2698597599`).
- **Legislatura (Cámara de Representantes, Constituyentes Provinciales 1980):** Palacio histórico `1948` (`way/260607554`, `3` niveles, `15 m`, `U=[197.85, 262.20], V=[-181.11, -120.14]`), Anexo `10` niveles (`way/361792506`, `U=[267.34, 300.47], V=[-205.80, -169.48]`) y estacionamiento público (`way/327342023`).
- **Red vial en radio `620 m` (`63` tramos, `25` calles nominadas):** `Alberdi`, `Alfonso de Arrechea`, `Arrechea`, `Avenida General Roca`, `Avenida Olegario Víctor Andrade`, `Avenida Teresa de Calcuta`, `Calle 47A`, `Calle 49A`, `Combate de Mbororé`, `Constituyentes Provinciales` (ex Ivanowski), `Eugenio Ramírez`, `General Frías`, `Guayrá`, `Hernández`, `Moritán`, `Mutinelli`, `Nicomedes Castro`, `Pasaje 47A`, `Pasaje Valdéz`, `Pedernera`, `Ramón García`, `Roque González`, `Sargento Cabral`, `Troazzi`, `Ángel Acuña`. *(Nota: en la captura ampliada hasta `~1,150 m` aparecen además `Avenida Roque Pérez`, `Colón` y `Bajada Vieja`; las calles `Polonia` y `Hernandarias` quedan fuera de este cuadrante de Villa Sarita/Centro).*

---

## 5. Calibración DEM y Comportamiento de la Barranca

| Hito Verificado | `(U_v90, V_v90)` | `OM_raw` (`m`) | `OM + 3.0 m` (`m`) | Cota Oficial / Proyecto (`m s.n.m.`) | Observación Técnica |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Espejo Río Paraná** (`156` pts `V>=140`) | `(-19.59, 170.75)` | `80.0` | **`83.0`** | `+83.00` | Offset exacto de `+3.00 m` entre Copernicus GLO-90 y cota oficial Yacyretá (`Z_local=-3.50`) |
| **Costanera frente a Edmon** | `(-1.19, 92.88)` | `84.0` | `87.0` | `~+84.70` | Celda `90 m` promedia parte del pie de barranca (`Z_local=-1.80`) |
| **Escenario Anfiteatro** | `(73.42, 55.96)` | `92.0` | `95.0` | `+86..+90` | Transición entre escenario inferior y gradas |
| **Torre Edmon (solar)** | `(14.46, 10.42)` | `105.0` | `108.0` | `+97.9..+101.88` | DSM incluye masas construidas/copas en celda `90 m` |
| **Parque Paraguayo / Monolito / Cambas** | `(121.50, -20.73)` | `108..114` | `111..117` | `~+104.50` | Meseta superior arbolada; techo de copa DSM `+6..+12 m` sobre terreno natural |
| **Legislatura (Histórica / Anexo)** | `(229.82, -150.63)` | `115.0` | `118.0` | `~+106.00` | DSM capta volumen edilicio (`15 m` + torre `10P`) |

En `osm_topografia_450m.json` se preservan simultáneamente `z_dem_openmeteo_raw_m`, `z_dem_openelevation_raw_m` (cuando existe), `z_msnm_calibrada` (`+3.00 m` de corrección de datum respecto al Paraná) y `z_local_calibrada` (`z_msnm_calibrada - 86.50`), junto con las cotas oficiales de referencia en `verified_anchors` y los `6` marcadores de cámara (`01A, 06A, 06I, 07A, 08A, 09A`) en `canonical_viewpoints`.
