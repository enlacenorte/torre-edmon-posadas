# Auditoría Forense RedTeam v101 — Anfiteatro Manuel Antonio Ramírez (Posadas, Misiones)

Comparación empírica del modelo Blender `v100` (`94_construir_blender_canonico_v100.py`, `06J_blender_beauty.png`, `verif_z1_paseo_anfi_300m.png`, `verif_z4_interior_anfiteatro.png`) y del render `06J_Costanera_Curva_v100_Seedream5_Pro.png` frente a fotografía aérea/calle real, datos OpenStreetMap (`_ground/relevamiento_v100/osm_topografia_450m.json`) y fuentes públicas verificadas.

---

## 1. Veredicto Crítico: Ascensor Panorámico y Flanco Real

| Ítem | Realidad Empírica Verificada | Estado en `v100` | Estado en `06J_Seedream5_Pro` |
|---|---|---|---|
| **Flanco del ascensor panorámico** | **Flanco ESTE (Sureste)** del escenario (izquierda mirando hacia el sur desde Costanera / lado Rotonda Cabral / ex-estación). Inaugurado oct-nov 2024 (~15 m de recorrido vertical, vistas al Paraná). | **OK** (`asc_center = (122.40, 12.53)` en `94_construir_blender_canonico_v100.py`) | **ERROR_CRITICO** (alucinó una torre negra en el flanco **OESTE**, entre escenario y Torre Edmon, por oclusión desde `CAM_01`) |
| **Geometría del ascensor + lobby + puente superior** | Fuste antracita sobre base hormigón beige, banda vertical vidriada gris-celeste en mitad centro-izquierda hacia el río; **lobby 1 nivel vidriado desplazado al ESTE** con 3 canteros bajos; **cabezal negro horizontal al ras del tope** con puente vidriado hacia el **OESTE** por encima de la baranda del escenario. | **ERROR_CRITICO** (lobby enterrado dentro del fuste; bloque macizo ficticio `Anfi_NucleoEscaleras_BaseHorm` de `9.8 m` tapando la torre al Este) | **ERROR_CRITICO** |
| **Escalera adosada** | **Del lado OESTE (lado escenario)** del fuste del ascensor, adosada al torreón semicilíndrico gris pizarra (`~8–10` peldaños de hormigón abiertos hacia el pasto). | **ERROR_CRITICO** (`Anfi_EscaleraAdosada_Peld_*` colocada al Este del bloque ficticio en `esc_nuc_pos = (124.65, 9.51)`) | N/A |

**Evidencia fotográfica local:** `kf_stock_2`, `kf_stock_4`, `crop_elev_stage`, `images.jpg`, `videoframe_314.png`.

---

## 2. Coordenadas CAD 7.89° Verificadas (`latlon_to_cad789`)

Transformación en `94_construir_blender_canonico_v100.py` (`LAT0=-27.35351`, `LON0=-55.8940528`, rotación `7.89°` + offset `(23.1, 12.0)`):

| Entidad OSM | `way_id` | BBox / Coordenadas CAD 7.89° `(U, V)` [m] | Desvío detectado en `v100` |
|---|---|---|---|
| **Escenario "Alcibíades Alarcón"** | `262982263` | `U=[80.59, 124.52]`, `V=[5.27, 39.59]`, centro `(100.65, 19.82)`, cuerda `44.27 m`, `stage_fwd=(0.1233, 0.9924)` (`82.92°`) | `v100` usó `stage_fwd=(0.4191, 0.9080)` (`65.22°`): **rotado `17.70°` en sentido horario** |
| **Lengüeta puente central (foso)** | `262982263` (`v2..v5`) | `(92.37, 13.80) -> (88.41, 8.36) -> (91.04, 6.62) -> (95.20, 12.45)` | `v100` omitió el puente central a nivel de piso y creó 2 trampolines flotantes a `Z=10.1 m` |
| **Convergencia radial real de la olla** | `262982274/277/278/280` | **`bowl_origin = (103.71, 35.08)`**; escaleras radiales de `r=31.8..33.2 m` a `r=54.5..58.3 m` | `v100` usó `bowl_origin = (92.0, -4.0)` (**desplazado `11.71 m` O y `39.08 m` S**, total `40.8 m`) |
| **Anillo inferior / exterior olla** | `262982296` / `262982301` | Interno `r=30.4..33.4 m`; superior `r=52.4..58.9 m` | `v100` modeló gradas entre `r=17.5..41.0 m` centradas en `(92, -4)` |
| **Acceso pórtico Sur** | `262982276` / `262982279` | `r=67.9..80.3 m` alrededor de `U≈88.8..91.6, V≈-44.3..-31.1` | `v100` colocó 14 bloques `Anfi_DeambCol_*` en arco de `156°` a `r=43.2 m` |
| **Perímetro exterior / Muro SO** | `262986402` / `143286912` | Outer `U=[48.42, 136.14], V=[-48.33, 39.76]`; Muro SO `U=[48.42, 117.36], V=[-48.33, 31.66]` | Muro piedra mora + ladrillo visto SO (`143286912`): **OK** |
| **Sanitarios SE** | `262986396` | `U=[114.65, 125.65], V=[-32.22, -22.15]`, centro `(120.15, -27.19)` | **OK** en ubicación |
| **Escalera Este 40p / PARE Este** | `262986400` / `262982288` | Escalera `(122.8, 1.4)->(146.5, 4.7)`; `PARE` Este `U=[146.51, 163.46], V=[4.68, 18.43]` | **ERROR_CRITICO** en `verif_z1`: la escalera flota como cinta celeste sobre un talud dentado |
| **Conexión ascensor / sendero E** | `327341472` / `262986398` | `327341472`: `(122.5, 13.7)->(136.1, 1.9)`; `262986398`: `(122.1, -7.5)->(122.8, 1.4)` | Soportado por traza OSM junto a `asc_center=(122.40, 12.53)` |
| **Distancias a Torre Edmon** | Ref. Edmon NE `(28.91, 17.41)` | `51.75 m` al borde O del escenario `(80.59, 20.06)`; `24.16 m` al perímetro exterior O `(48.42, 31.66)` | **OK** georreferenciación general; distancia arco trasero `v13` a baranda Costanera `= 26.95 m` |

---

## 3. Lista de Hallazgos Clasificados (`OK` / `ERROR_CRITICO` / `MEJORA_DETALLE`)

### `OK`
1. **Lado del ascensor en `v100`:** `asc_center=(122.40, 12.53)` coincide con el flanco Este real (`kf_stock_2`, `kf_stock_4`).
2. **Muro perimetral SO (`Anfi_MuroPiedraMora/Ladrillo` sobre `way 143286912`):** Coincide con `sv_bal.jpg` y `sv_explanada.jpg` (piedra mora rematada con 3–4 hiladas de ladrillo visto).
3. **Implantación geodésica macro del complejo y distancia a Edmon:** Encaje Costanera–Anfiteatro–Edmon consistente con `07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png` y `osm_topografia_450m.json`.

### `ERROR_CRITICO`
1. **Alucinación de ascensor en flanco OESTE (`06J_Costanera_Curva_v100_Seedream5_Pro.png`):** El render IA repite el error de `06I`, dibujando una torre negra de ascensor entre el escenario y Torre Edmon.
2. **Desplazamiento del cuenco, rotación de `17.7°` y recorte de terreno (`verif_z1_paseo_anfi_300m.png`, `verif_z4_interior_anfiteatro.png`):** Al desplazar `bowl_origin=(92.0, -4.0)` respecto de `(103.71, 35.08)` y rotar el eje `stage_fwd`, la excavación del terreno no coincide con la olla: un montículo verde entierra el foso, media gradería inferior y el ala Este, y deja flotando `Anfi_EscaleraEste_262986400`.
3. **Puente doble flotante a `Z=10.1 m` (`Escenario_PuenteOlla_0/1`):** En la realidad (`videoframe_314.png`, `crop_topdown_anfi`, `images (1).jpg`, OSM `v2..v5`) existe **1 único puente peatonal central a nivel del piso del escenario**, nunca dos pasarelas a altura de cubierta.
4. **Bloque ficticio `Anfi_NucleoEscaleras_BaseHorm` (`9.8 m`) + inversión de escalera adosada:** Tapa la torre real en `verif_z1` y desplaza el lobby y la escalera al lado contrario (el lobby vidriado de 1 nivel está al Este con 3 canteros; la escalera adosada abierta de 8–10 peldaños está al Oeste junto al torreón del escenario).
5. **Paleta de la olla (`verif_z4_interior_anfiteatro.png`):** Fotos 2024–2025 (`kf_stock_2/4`, `videoframe_314`, `sv_bal`) muestran **hormigón gris claro/medio (`#8E969E–#AAB6C9`)** como color dominante de los 5 sectores, reservando el **turquesa/teal (`#22A68C`)** únicamente para las ~5–6 primeras gradas centrales y el fino coronamiento superior, celeste claro para la rampa/escalera exterior NO/O, y baldosa rojo terracota en el anillo peatonal superior. `v100` saturó ~60% de las gradas y todas las escaleras radiales en celeste/turquesa.
6. **Basamento, bajorrelieves y voladizo del escenario + cuña ocre en `06J_blender_beauty.png`:**
   - `Anfi_Nivel2_TerrazOcre` sobresale al Oeste como una cuña durazno flotante inexistente (`barranca.JPG` muestra barranca verde limpia).
   - `Anfi_MuralPanel_*` son bloques gruesos salientes en lugar de paños pintados continuos sobre el muro basal con albardilla roja.
   - Los **3 paneles bajorrelieve ocre/terracota/crema** van embutidos en la planta baja abierta **debajo del escenario**, separados del mural de Costanera por talud verde libre.
   - El cuerpo del escenario en `v100` es un prisma macizo pizarra (`3.2..10.0 m`) con 5 postes sueltos y baranda de vidrio azul sólido, en lugar de galería abierta inferior + 2 niveles retraídos de camarines + **2 torreones semicilíndricos laterales** + **columnas negras acodadas con jabalcones** continuadas en 4 mástiles + **baranda superior de malla metálica transparente (~1.8–2.0 m)**.

### `MEJORA_DETALLE`
1. **Pórtico `ANFITEATRO` (`Anfi_DeambCol_*` y `Anfi_Letra_*`):** Reemplazar la columnata semicircular de 14 prismas blancos (`156°`, `r=43.2 m`) por el pórtico compacto sobre el eje central (`casilla` de mampostería terracota + columnas y viga gris azulado oscuro + letras 3D blancas separadas `ANFITEATRO`, visibles invertidas `ORTAETIFNA` desde Costanera).
2. **Escalera de barranca y muro mural "El Pescador de la Ribera":** Incorporar la lectura limpia de la transición entre vereda interna de Costanera, mural continuo inferior (incluyendo el sector de escalinata con el mural *"El Pescador de la Ribera"* de Fernando Gross, ~60 m²) y el sendero/escalera antiguo de piedra arbolado detrás/Este del ascensor.

---

## 4. Fuentes Inspeccionadas y Citas
- **Código y renders `v100`:** `c:\Proyecto Antigravity Edmon\94_construir_blender_canonico_v100.py`, `c:\Proyecto Antigravity Edmon\95_render_seedream5_v100_06J.py`, `06J_blender_beauty.png`, `verif_z1_paseo_anfi_300m.png`, `verif_z4_interior_anfiteatro.png`, `06J_Costanera_Curva_v100_Seedream5_Pro.png`.
- **Fotografía local real:** `c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Drone_Anfiteatro_Costanera\images.jpg`, `images (1).jpg`, `videoframe_10875.png`, `videoframe_314.png`, `catalogo_drone_anfiteatro.json` (`kf_stock_1..4`, `kf_wm_1`, `kf_wm_3`), `barranca.JPG`, capturas StreetView (`sv_bal`, `sv_exact`, `sv_explanada`), `07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png`. *(Nota: `dron_Costanera_de_Posadas_Anfiteatro_Manuel_Antonio_Ramirez.mp4` resultó ser animación CGI de Torre Edmon y fue descartado como evidencia empírica del anfiteatro).*
- **Cartografía y documentación técnica:** `_ground/relevamiento_v100/osm_topografia_450m.json`, `especificacion_arquitectonica_real.json`, `INFORME_ARQUITECTO.md`, `INFORME_INGENIERO.md`, `INFORME_FOTOGRAFO.md`, `INFORME_AGRIMENSOR_TOPOGRAFO.md`, `_ground/corpus_canonico/06_CONTRADICCIONES_RESUELTAS_Y_PROHIBICIONES.md`.
- **Verificación web:** Notas periodísticas de Misiones/Posadas y Turismo Posadas / Wikipedia sobre inauguración del ascensor panorámico (oct–nov 2024), Escenario "Alcibíades Alarcón" (inaugurado 17/02/1962, Arq. Jorge Pomar e Ing. Eugenio Beghé), mural *"El Pescador de la Ribera"* (Fernando Gross, ~60 m²) y murales de Costanera en Av. Obispo Kemerer (Sofía Vogler).
