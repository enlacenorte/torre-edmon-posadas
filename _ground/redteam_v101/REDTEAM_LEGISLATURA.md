# Auditoría Forense RedTeam (`v100` → `v101`): Complejo Legislativo de Misiones y Circuito Vial Parque Paraguayo

**Rol:** Arquitecto Forense RedTeam  
**Sistema de Coordenadas:** `CAD789` (`LAT0 = -27.35351`, `LON0 = -55.8940528`, `az_plus_v_deg = 47.1°`, `az_plus_u_deg = 137.1°`; rotación de grilla respecto al Norte geográfico real documentada en `geodetic_audit_note` de `osm_topografia_450m.json`).  
**Nota de orientación local:** En la nomenclatura urbana/canónica del proyecto, `-V` corresponde al frente **Sur** (hacia calle Constituyentes Provinciales) y `+V` al **Norte** (hacia Museo Regional Aníbal Cambas y Parque Paraguayo).

---

## 1. Diagnóstico Visual y Causa Raíz de Anomalías en `v100`

La inspección conjunta de `94_construir_blender_canonico_v100.py`, `osm_topografia_450m.json` y los renders `verif_z2_legislatura_parque.png`, `verif_z5_parque360_S.png` y `videoframe_10875.png` revela seis fallas estructurales concretas:

| ID | Severidad | Hallazgo en `v100` | Evidencia / Causa Raíz Exacta |
| :--- | :--- | :--- | :--- |
| **RT-01** | **CRÍTICA** | El estacionamiento de la Legislatura desaparece bajo el césped hasta tocar los 4 pilares | `94_construir_blender_canonico_v100.py` (líneas 1120–1121, 1129) extruye `way/327342023` usando una cota fija `zl = terrain_z(88.0, -251.0) = 18.392 m` entre `zl - 0.2` (`18.192 m`) y `zl + 0.05` (`18.442 m`). Pero en el centro del estacionamiento (`V = -281.2`), `terrain_z` sube a `18.754 m`: **la losa quedó `0.312 m` enterrada bajo el terreno**. |
| **RT-02** | **CRÍTICA** | Bloque gigante gris claro liso a la izquierda en `verif_z2_legislatura_parque.png` | Es el **Edificio Güembé** (`way/490972491`, 18 pisos, `h = 58.0 m`, `U=[9.9..37.9]`, `V=[-269.9..-244.0]`), justo al Oeste de Roque González. `CAM_02` en `(45.0, -330.0, 42.0)` (línea 1276) disparó a media altura dentro del cañón entre Güembé, Marwa (`11P`) y Malka (`10P`), convirtiendo a Güembé en un muro ciego ocupando el tercio izquierdo del encuadre. |
| **RT-03** | **ALTA** | 4 pilares sobredimensionados (`26.4 m` de ancho), sin dintel, marquesina, escalinata ni ventanas en las alas | Líneas 1123–1126 ubican `pu = [76.0, 83.5, 92.5, 100.0]` (`U=74.8..101.2`, `V=-271.2..-267.5`). En OSM (`way/260607554`), el pórtico saliente Sur mide exactamente **`15.75 m` (`U=[79.46..95.21]`)**. Además faltan el entablamento superior que une los 4 pilares, la marquesina, la escalinata y los vanos verticales de las alas de 3 niveles. |
| **RT-04** | **ALTA** | Calles asfaltadas de servicio frente y detrás de la Legislatura aparecen como franja de ripio naranja | `way/327342025` (`V=-278..-275`), `way/327342024` (`V=-228.5..-226.5`) y `way/639902373` (`U=129..130`) están dentro de `park_paths_stairs_and_rocha` y caen en el `else: m_ripio_anfi` de la línea 1155. Deben usar `m_asfalto`. |
| **RT-05** | **CRÍTICA** | Falta la promenade curva terracota/ocre `way/304386940` en la circunvalación del Parque | Línea 1150 busca `wid == 304386940` dentro de `park_paths_stairs_and_rocha`, pero en `osm_topografia_450m.json` ese polígono vive en **`anfiteatro_internal_paths[16]`**. Nunca se generó. |
| **RT-06** | **MEDIA** | Torre Anexo (`way/361792506`) y remate vidriado como prismas negros ciegos descalzados de la pendiente | En el Anexo (`V=-329.6..-294.05`), `terrain_z` vale `18.880 m` (`+0.49 m` respecto a `zl=18.392 m`). Tanto el Anexo 10P/11P como el cuerpo superior retraído carecen de modulación de muro cortina/montantes y el núcleo Norte 1944/1948 (`#F2EFE9`) carece de vanos históricos. |

---

## 2. Realidad Arquitectónica y Orientación Cardinal por Edificio

### 2.1 Edificio Principal — Cámara de Representantes (`way/260607554`)

* **Dirección real:** Constituyentes Provinciales 1980 (entre Roque González y Av. Alberdi), Posadas, Misiones.
* **Evolución histórica verificada:**
  * **1944 / 1948:** Construido originalmente en 1944 por el Ing. Juan Coll para la Fiesta Nacional de la Yerba Mate (OSM consigna `start_date=1948`).
  * **1955:** Adaptado como sede de la Legislatura Provincial.
  * **2012–2014:** Reconstrucción e intervención integral (Arqs. Sandra R. Fogar y Alejandro Rodríguez, documentado en UNNE ADNea), preservando el núcleo histórico hacia el interior/Norte y consolidando el frente cívico contemporáneo hacia Constituyentes Provinciales.
* **Confirmación inequívoca de orientación cardinal (Frente Sur vs. Contrafrente Norte):**
  * La fachada monumental de **4 pilares revestidos en piedra/revoque rojizo-tostado (`#B39178`) + atrio vidriado oscuro (`#202726`)** mira **al SUR (`-V`)**, hacia `estacionamiento_legislatura` (`way/327342023`) y `Constituyentes Provinciales` (`way/43573483`), **NO hacia el Norte / Parque Paraguayo**.
  * **Doble prueba:**
    1. **Geometría OSM (`way/260607554`):** Su borde Sur presenta un perfil escalonado simétrico con saliente central exacto de `15.75 m` (`U=79.46..95.21`, `V=-269.57..-268.82`):
       * Ala Oeste: `(59.01, -264.47) -> (73.01, -263.80)`
       * Escalón Oeste: `(73.10, -265.67) -> (79.26, -265.37)`
       * **Pórtico Central Saliente:** `(79.46, -269.57) -> (87.33, -269.20) -> (95.21, -268.82)`
       * Escalón Este: `(95.05, -265.41) -> (103.18, -265.02)`
       * Ala Este: `(103.11, -263.48) -> (118.65, -262.75)`
    2. **Evidencia fotográfica (`Camara-de-Representantes-Misiones-en-2025.jpg`, Wikimedia Commons / `guia_visual_fotografica_6_zonas.json`):** Tomada desde el frente Sur/SE sobre Constituyentes Provinciales, mostrando los 4 pilares y detrás-izquierda la silueta en altura del **Edificio Güembé** (`U=[9.9..37.9]`, `V=[-269.9..-244.0]`).
* **Cotas DEM `terrain_z`:**
  * Pórtico Sur (`V=-269.5`): `18.614 m`
  * Centro (`V=-251.0`): `18.392 m` (`zl`)
  * Contrafrente Norte (`V=-233.5`): `18.182 m`
* **Especificación geométrica y material exacta para `v101`:**
  * **Portico Sur de 4 Pilares (`U=79.5..95.2`):** 4 pilares monumentales alineados al plano Sur del saliente OSM (centros aproximados `U = [80.7, 85.1, 89.6, 94.0]`, sección estimada `~1.6 x 2.0 m`) en `#B39178`, apoyados sobre **basamento/escalinata** (`+0.60 m`) y coronados por un **dintel/entablamento horizontal unificador** (`Z = +14.6..+15.6 m` sobre cota Sur) con friso institucional/escudo provincial.
  * **Atrio Central Vidriado:** Retranqueado inmediatamente detrás de los 4 pilares (`U=79.8..94.8`), muro cortina `#202726` de **4 niveles visibles** con montantes metálicos (`#3A4046`), **marquesina/alero de acceso** en PB sobre la escalinata principal.
  * **Alas Laterales Sur (Oeste y Este):** 3 niveles (`height=15 m` en OSM), en mampostería cálida `#C4A48B`/`#B39178` con **ritmo vertical de ventanales oscuros** (`#202726`), eliminando la caja blanca ciega actual.
  * **Volumen Superior Retraído:** Piso alto vidriado sobre `U=70.0..106.0`, `V=-261.0..-242.0`, `Z=zl+14.8..18.0 m` con grilla de montantes verticales y losa de remate.
  * **Contrafrente Norte Histórico (`1944/1948`):** Proyección central Norte `U=[81.93..92.86]`, `V=[-233.60..-233.08]`, frente a la calle interna `way/327342024` y al Museo Cambas (`way/255443034`). Conserva lenguaje claro/marfil (`#F2EFE9`) con vanos verticales simétricos y cornisa clásica.

### 2.2 Edificio Anexo Administrativo (`way/361792506`)

* **Ubicación exacta:** Acera **SUR** de Constituyentes Provinciales (`U=[99.61..113.62]`, `V=[-329.60..-294.05]`; frente `14.01 m`, profundidad `35.55 m`), adyacente a **Edificio Malka** (`way/492375908`, 10P, `33.0 m`) y **Edificio Marwa** (`way/492375907`, 11P, `36.0 m`).
* **Altura y niveles:** OSM registra `building:levels=10`; fuentes locales (Economis) reportan **11 pisos** (PB + pisos altos administrativos/comisiones). Altura de modelado `36.0–39.0 m` sobre cota local **`terrain_z = 18.880 m`**.
* **Corrección `v101`:** Desplantar zócalo/subsuelo desde `Z=17.8 m` hasta `terrain_z + 37.5 m`, con hall/marquesina Norte mirando a Constituyentes (`V=-294.05`) y muro cortina articulado con carpintería de aluminio (`#3A4046`) y vidrio (`#202726` / `#4B5B68`).

### 2.3 Explanada Cívica, Estacionamiento y Entorno Inmediato

* **Estacionamiento Legislatura (`way/327342023`):** `U=[56.10..132.29]`, `V=[-287.21..-275.26]`, cota DEM `18.754 m`. Debe adaptarse punto a punto a `terrain_z(x, y) + 0.08 m` con pavimento de hormigón/asfalto claro y demarcación.
* **Explanada Peatonal Sur y Mástiles (`V=-275.3..-269.6`):** Franja intermedia de plaza seca con losetas/terracota, escalinata de ingreso, rampas y **3 mástiles de banderas** sobre el flanco Sur/Este.
* **Monumento *"Misiones en el Bicentenario"*:** Coordenada OSM `(135.16, -282.92)`, `terrain_z = 18.775 m`, en la esquina SE del estacionamiento/explanada sobre Constituyentes y Alberdi.
* **Torres vecinas que encuadran el conjunto:**
  * **Edificio Güembé (`way/490972491`):** 18P, `58.0 m`, `U=[9.9..37.9]`, `V=[-269.9..-244.0]` (Roque González 698) — requiere bandas horizontales de balcones y ventanas por piso.
  * **Torre El Faro (`way/419551920`):** 20P, `64.0 m`, `U=[158.5..186.5]`, `V=[-318.3..-291.8]`.
  * **Los Arándanos (`way/423001661`):** 9P, `29.0 m`, `U=[8.5..24.4]`, `V=[-209.6..-190.5]`.
  * **Museo Regional Aníbal Cambas (`way/255443034`):** `U=[54.00..95.07]`, `V=[-223.57..-190.99]`.

---

## 3. Circuito Vial Exacto (Ida y Vuelta) y Circunvalación Parque Paraguayo

Verificado mediante atributos `oneway` de `osm_topografia_450m.json` e inspección de `videoframe_10875.png`:

### 3.1 Sentido IDA: Legislatura → Circunvalación Parque Paraguayo → Anfiteatro / Torre Edmon
1. **Egreso Sur Legislatura (`Constituyentes Provinciales` / `Estacionamiento`):** `way/327342023` + calle interna `way/327342025` (`V=-276.8`, `18.702 m`) hacia `Constituyentes` (`way/43573483`, `oneway=yes E->W`, `18.836 m`) o retorno vía `General Frías` (`way/43573591`, `oneway=yes W->E`) hacia **Av. Alberdi**.
2. **Av. Juan Bautista Alberdi (`way/43573479` → `way/340590822`, `oneway=yes Sur → Norte`):** Bordea por el Este la Legislatura, el Museo Cambas y el Parque Paraguayo hasta girar al NO en la circunvalación.
3. **Rulo / Bifurcación `Sargento Cabral` (`way/1021041026`, `way/255443036`, `way/1021041027`, `oneway=yes Este → Oeste`, `U=[43..125]`, `V=[-85..-76]`, `terrain_z = 16.340 m`):**
   * En `videoframe_10875.png`, el rulo abre en dos ramas (`1021041026` Norte y `255443036` Sur) encerrando una **isleta en forma de gota/triángulo curvo con demarcación de chevrones amarillos**, dentro de la cual se ubica el **Monolito de Asperón Rojo** `(86.36, -79.77)`.
   * Al Norte del rulo corre la **promenade curva terracota-ocre `way/304386940` (`#E5A172`, ancho `4.8 m`)** hasta el extremo Norte `V=-44.3` (`15.912 m`), intersectada en `U=80.3..92.4` por el **eje peatonal pavimentado `642675678`/`642675679`** hacia el arco de acceso del **Anfiteatro**.
4. **Roque González tramo Norte (`way/43573581`, `oneway=no`, `V=-80.8..+15.6`):** Sube en doble sentido bordeando la Explanada SW del Anfiteatro y Torre Edmon hasta Pasaje Rocha.

### 3.2 Sentido VUELTA: Torre Edmon / Anfiteatro → Legislatura
1. **Roque González tramo Norte (`way/43573581`, `oneway=no`):** Desciende `Norte → Sur` hasta el empalme Oeste de Sargento Cabral (`V=-80.8`).
2. **Roque González tramos medio y Sur (`way/282646944` → `way/318677076`, `oneway=yes Norte → Sur`):** Flanqueada al Este por Parque Paraguayo, Museo Cambas y Legislatura, y al Oeste por Los Arándanos (`9P`) y Edificio Güembé (`18P`).
3. **Constituyentes Provinciales (`way/43573483`, `oneway=yes E->W`) / General Frías (`way/43573591`, `oneway=yes W->E`):** Reingresa al frente Sur y estacionamiento de la Legislatura / Av. Alberdi.

### 3.3 Corrección Obligatoria de Materiales Viales (`v101`)
* **`m_asfalto` (`#383B40`):** `way/327342024` (calle interna entre Legislatura y Cambas), `way/327342025` (acceso estacionamiento), `way/639902373` (borde `U=129..130`).
* **`m_plazoleta` (`#E5A172`, ancho `4.8 m`):** `way/304386940` leído desde `street_network.anfiteatro_internal_paths[16]` (o búsqueda unificada por `osm_way_id`).
* **`m_vereda_h` / `m_plazoleta`:** Ejes pavimentados del Parque (`642675675`, `642675676`, `642675678`, `642675679`).
* **`m_ripio_anfi`:** Reservar estrictamente para la explanada SW no pavimentada del Anfiteatro.

---

## 4. Especificación de Cámaras de Verificación (`v101`)

Reemplazar la única cámara encajonada `CAM_02` por tres tomas especializadas + ajuste menor de `CAM_05_S`:

| Cámara `v101` | Posición `CAD789` | Target `CAD789` | Lente | Cobertura Forense |
| :--- | :--- | :--- | :--- | :--- |
| **`CAM_02A_Legislatura_Frente_Constituyentes`** | `(124.0, -289.0, 21.2)` | `(74.0, -254.0, 26.5)` | `24 mm` | Toma cívica desde Constituyentes y Alberdi análoga a `Camara-de-Representantes-Misiones-en-2025.jpg`: Mon. Bicentenario, estacionamiento, plaza seca y mástiles, 4 pilares `#B39178` con entablamento y marquesina, alas con ventanales, cuerpo superior retraído y Güembé `18P` atrás-izquierda sin tapar la escena. |
| **`CAM_02B_Circuito_Legislatura_Parque`** | `(148.0, -286.0, 48.0)` | `(72.0, -110.0, 16.0)` | `21 mm` | Drone despejado sobre la esquina Constituyentes/Alberdi (libre de Anexo `10P` y El Faro `20P`): encuadra Legislatura + salida por Alberdi + Parque Paraguayo + Rulo + Anfiteatro + Torre Edmon. |
| **`CAM_02C_Vuelta_Circunvalacion_Anfi`** | `(128.0, -96.0, 21.0)` | `(72.0, -32.0, 16.0)` | `22 mm` | Verifica el rulo de Sargento Cabral (`1021041026`/`255443036`), isleta de chevrones amarillos con Monolito de Asperón Rojo, promenade `#E5A172` (`304386940`), cruce axial hacia el arco `ANFITEATRO` y retorno por Roque González. |
| **`CAM_05_Parque360_S_Cambas_Leg`** | `(86.4, -108.0, z_pq + 1.5)` | `(86.4, -225.0, 16.0)` | `20 mm` | Vista hacia el Sur desde Parque Paraguayo: sendero pavimentado `642675675`, Museo Cambas, calle asfaltada `327342024`, contrafrente histórico Norte (`#F2EFE9`) de la Legislatura y Anexo `10P`. |
