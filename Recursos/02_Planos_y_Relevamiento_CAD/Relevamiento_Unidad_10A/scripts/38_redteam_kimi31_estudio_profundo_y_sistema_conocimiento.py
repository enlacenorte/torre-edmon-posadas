import os
import sys
import json

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
from kimi_agent import query_kimi

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_AUD_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"
os.makedirs(REPO_AUD_DIR, exist_ok=True)

prompt = """Actúa como un RED-TEAM MULTIDISCIPLINARIO SENIOR DE ÉLITE integrado por:
1. Director Senior de Arquitectura Forense y Relevamiento CAD/BIM.
2. Especialista Senior en Urbanismo, Geotecnia, Altimetría IGM y Morfología Costera (Posadas / Río Paraná).
3. Director de Arte Senior en Visualización Arquitectónica de Lujo (ArchViz Quiet Luxury / Estilo Dreamina & Pinterest High-End Real Estate).
4. Arquitecto Principal de Sistemas RAG, Geometría Determinista (Blender/CAD) y Pipelines Generativos Controlados (ControlNet / Depth / Lineart / IP-Adapter).

IMPORTANTE PARA TU RAZONAMIENTO INTERNO (thinking): Sé sumamente conciso en tu bloque thinking (menos de 500 palabras) para dedicar la totalidad de los tokens de salida al ESTUDIO PROFUNDO, DESPIADADO Y DEFINITIVO en Markdown.

### CONTEXTO Y MANDATO DEL USUARIO
El usuario ha rechazado el último render de la cocina (`17_render_unidad10a_cocina_integrada_isla_calacatta.png` v4) y ha emitido una directiva estructural crítica:
> "vi el render nuevo de la cocina y sigue sin ajustarse a los planos y diseños, las imagenes que estas renderizando tampoco se estan ajustando del todo al estilo propuesto ni a la decoracion ni muebles de departamentos de lujo ni a la representacin tipo dreamina o pinterest de unidades de alto valor. usar nuevamente Kimi 3.1 para que conforme nuevamente un redteam de un equipo senior y 1-recabar informacion de todo lo que se hizo en este proyecto, en todas mis observaciones previas, en todos los errores anteriores en las soluciones practicadas y en todo lo que sigue fallando. no estas considerando el diseño fiel de la planta de departamento.... no quiero una respuesta rapida, quiero un estudio profundo de lo que hicimos y la busqueda de soluciones no solo para que me generes unos renders sino para que de aqui en mas poseas un sistema robusto de conocimiento del proyecto y de relevamiento de datos precisos para la generacion en posteriores interacciones de renders que se ajusten a los preceptos. volver a realizar un estudio del barrio, la zona, ubicacion, vistas, distancias, alturas, como asi la morfologia precisa de la barranca, la costanera, el anfiteatro, el parque paraguayo, la estructura del edificio.... dato, si miramos de frente la entrada del edificio a su izquierda existe un edificio de departamentos de tres plantas y a la derecha siendo la ultima propiedad en esquina y donde finaliza la calle por encontrarse la barranca se encuentra una vivienda de dos plantas"

---

### DOSSIER DE EVIDENCIA PRIMARIA VERIFICADA (VERDAD DOCUMENTAL INQUEBRANTABLE)

#### A. AUDITORÍA FORENSE DE POR QUÉ FALLARON LAS ITERACIONES PREVIAS (CAUSAS RAÍZ)
1. **Envenenamiento de Contexto (RAG Poisoning en documentos antiguos del repositorio)**:
   - Archivos previos (`ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES.md`, `Grounding_RAG_Arquitectonico_Edificio_Edmond.md`, `Doble_Auditoria_Arquitectonica_y_Pipeline_Blender.md`, `CATALOGO_RENDERS_REFERENCIA_FOLLETO.md`) contenían alucinaciones graves que fueron tomadas como verdad por scripts posteriores:
     a) En `Doble_Auditoria_Arquitectonica_y_Pipeline_Blender.md` (línea 50) decía: *"Muro ciego lateral oeste: La pared detrás del sofá (muro oeste) es de mampostería sólida de piso a techo (NO ENVOLVENTE)"*. ¡FALSO! En `PLANTA_TIPO_OFICIAL_A05.pdf` y `kury_clean.dxf`, la pared lateral Oeste del living tiene un **gran ventanal corredizo de `3,25 m × 2,28 m`**.
     b) En `ESTUDIO_URBANISTICO_TERRITORIAL_Y_SIGHTLINES.md` afirmaba que el Anfiteatro estaba al "Noroeste (338,5° NNO)" a la izquierda del balcón. ¡FALSO! El **Anfiteatro Manuel Antonio Ramírez está al ESTE / NORESTE (`U = +125,49 m`)**, es decir, **a la DERECHA mirando desde el balcón hacia el río** y **a la IZQUIERDA mirando desde la Costanera/río hacia el edificio** (`zoom_barranca_real.jpg`).
     c) En `Catalogo_Renders_Referencia_Folleto` y `CATALOGO_RENDERS_REFERENCIA_FOLLETO.md`, 12 de las 30 imágenes del folleto oficial tenían **nombres de archivo falsos o desfasados** respecto a su contenido visual real:
        - `01_ref_fachada_general_barranca_costanera.png` NO es una fachada: es el plano coloreado de la Planta Tipo.
        - `02_ref_volumetria_aerea_torre_rio_parana.png` y `04_ref_fachada_acceso_calle_beato_roque.png` son vistas desde la Av. Costanera al pie de la barranca mirando hacia arriba a la torre.
        - `06_ref_detalle_arquitectonico_balcones.png` NO es un detalle de balcones: es la vista exacta tomada desde el interior de las gradas del Anfiteatro Manuel Antonio Ramírez mirando hacia el Oeste a la fachada lateral Este de Torre Edmon.
        - `09_ref_perspectiva_peatonal_roque_gonzalez.png`, `11_ref_fachada_crepuscular_golden_hour.png` y `17_ref_lobby_nocturno_iluminacion_calida.png` son los renders oficiales de la **Fachada de Acceso sobre Calle Beato Roque González (`N° 414`)** (con la terraza-jardín vidriada y árbol a la izquierda, la escalinata peatonal de 7 alzadas y pórtico `414` al centro, y el portón vehicular a la derecha).
        - `12_ref_torre_completa_eje_vertical.png` es solo el logotipo `TE - Torre Edmon`.
        - `13_ref_foyer_acceso_rampa_cocheras.png` es solo una portada gráfica con texto `"HALL DE ACCESO"`.
2. **Historial de Errores en los Renders Generados y Observaciones del Usuario**:
   - **Iteración 1 (Subagente IA de imagen puro sin anclaje geométrico)**:
     - Colocó el edificio en una ochava/esquina vehicular inexistente; en otro render lo plantó al nivel del suelo de la Costanera ignorando la barranca de `~17-20 m`; metió las 2 columnas/conductos negros dentro del agua de la piscina del piso 14; dibujó copas de árboles a la altura del piso 14 (`+60 m` sobre el río); y omitió el ventanal lateral de los sillones en el living.
   - **Iteración 2 (Scripts Blender `19` de reparación apresurada)**:
     - Puso el acceso y hall sobre el frente Norte en vez del lateral Este sobre Calle Beato Roque González (`N° 414`) mientras el frente de balcones da al Pasaje de la continuación de la Calle Rocha; acercó la costa de Encarnación como si estuviera a 200 m en lugar de `2,5–3,5 km`; convirtió el terreno del edificio en una "isla" rodeada de agua; puso el Anfiteatro del lado equivocado; y rotó el edificio en la vista de terraza.
   - **Iteración 3 y 4 de la Cocina (`17_render_unidad10a_cocina_integrada_isla_calacatta.png` v1..v4)**:
     - `v1/v2` (IA sin plano): No reflejaba el diseño del departamento; carecía de puerta al lavadero y de salida independiente al balcón desde la cocina; faltaba el área de horno empotrado; y el balcón no tenía la parrilla.
     - `v3` (Blender `Workbench` procedural): Cajas planas sin texturas ni mobiliario de lujo.
     - `v4` (`35_regenerar_render17_cocina_fiel_plano.py`): Reutilizó un viejo render de anteproyecto descartado (`INT-G-min.jpg`) que tenía orientación invertida (espejada), pared de ladrillo visto rústico, alacenas bajas color crema económicas sin alacenas superiores, cocina de pie en vez de torre de horno empotrado y microondas, y cero estética de lujo.

#### B. ESTUDIO PROFUNDO DEL BARRIO, ZONA, CATASTRO, LINDEROS, BARRANCA Y VISTAS
1. **Datos Catastrales, Mensura y Normativa Municipal (`zoom_croquis_lotes_divididos.jpg`, `Acta acuerdo vecinos calle rocha altura maxima.pdf` Escritura N° 151/2018, `Ordenanza HCD N° 492/2022`)**:
   - **Nomenclatura Catastral**: Provincia de Misiones, Municipio de Posadas (04), Departamento Capital (01), **Sección 001, Chacra 0166, Manzana 0214, Parcelas 18, 19, 20, 21 y 22** (unificación de los **Lotes 4, 5, 6, 7 y 8** de la subdivisión del Lote "O").
   - **Dimensiones del Lote Unificado**: Superficie total = **`1.025,50 m²`**:
     - Frente Este (`Lado B-C`) sobre **Calle Beato Roque González (`Calle 41`, N° 414)**: **`21,00 m`**.
     - Frente Norte (`Lado A-B`) sobre **Pasaje de la continuación de la Calle Rocha (`Calle 8` / Pasaje La Rivera)**: **`43,30 m`**.
     - Contrafrente Oeste (`Lado A-E`) lindando con Lote 3: **`26,50 m`**.
     - Lindero Sur (`Lado D-E` + quiebre `C-D`) lindando con propiedad de **Yamaguchi Hnos. (Parcela 17)**: **`8,30 m`** al Oeste + tramo de **`35,00 m`** al Sur.
   - **Ordenanza HCD N° 492/2022 (Expte. 6715-K-2017)**: Autoriza la excepción de indicadores urbanísticos para las Parcelas 18, 19, 20, 21 y 22 de la Manzana 214, fijando un **retiro de frente de `6,50 m`** respecto del Pasaje La Rivera / continuación de Calle Rocha (`3,85 m` a Línea Municipal en plano CAD + ancho del pasaje).
2. **Configuración Exacta de la Cuadra, el Pasaje de la Calle Rocha y los Linderos Reales (`Dato del Usuario` + `Croquis de Relevamiento Agrim. Oscar José Camblong` en Escritura N° 151/2018)**:
   - **La Calle Beato Roque González (`41`)** corre de Sur a Norte desde la Calle Sgto. Cabral (`12`) y **finaliza (se corta) al llegar al borde de la barranca**, donde nace hacia el Oeste el **Pasaje peatonal de la continuación de la Calle Rocha (`8`)**.
   - **Mirando de frente la fachada de entrada de Torre Edmon desde la Calle Beato Roque González (`mirando hacia el Oeste, U = -1`)**:
     - **A su IZQUIERDA (hacia el Sur, rumbo a Calle Sgto. Cabral `12`, Parcela 17 / Lote `Yamaguchi Hnos.`)**: existe un **edificio de departamentos de 3 plantas** (`~9,50 a 10,50 m` de altura), adyacente al sector de la terraza-jardín del SUM de Torre Edmon.
     - **A su DERECHA (hacia el Norte, siendo la última propiedad en esquina donde finaliza la calle Beato Roque González por encontrarse la barranca y el Pasaje de la continuación de la Calle Rocha — Parcela 9 del Croquis de Relevamiento, Casa N° 430)**: se encuentra una **vivienda de 2 plantas** (`≤ 8,50 m / 9,00 m` de altura).
     - **El Pasaje de la continuación de la Calle Rocha (`8`) y la Servidumbre Real Perpetua de Vista (Escritura N° 151/2018)**: Entre el frente Norte de Torre Edmon y el borde del talud de la barranca se ubican el **Pasaje peatonal de la continuación de la Calle Rocha (`1,15 m a 2,45 m` de paso libre)** y la hilera de viviendas bajas preexistentes (`Parcelas 1 a 18` del Croquis de Camblong, regularizadas por Ordenanza XIV N° 44/2015). Mediante la **Escritura Pública N° 151 (22/05/2018)**, los propietarios de esas viviendas constituyeron a favor del inmueble de María Mercedes Kuri (**Fundo Dominante: Torre Edmon**) una **SERVIDUMBRE REAL PERPETUA DE VISTA**, obligándose a **no elevar ninguna construcción por encima de los `8,50 m` / `9,00 m` de altura** tomados desde la cota del pasaje peatonal.
     - **Implicancia Visual Directa**: En los primeros 2 niveles (`PB` y `1° Piso`), frente al Pasaje de la Calle Rocha existen las viviendas bajas (incluyendo la vivienda de 2 plantas en la esquina de Beato Roque González). A partir de los **`+8,50 m / +9,00 m` (desde el 2°/3° Piso hasta el Piso 14°)**, Torre Edmon emerge limpia por encima de los techos bajos con **vista perpetua e inobstruible** hacia la barranca, la Costanera y el Río Paraná.
3. **Morfología Geotécnica y Altimétrica de la Barranca y Estructura del Edificio (`Informe Fundaciones Ing. Augusto J. Leoni, Oct 2022` + `Planos Kuri`)**:
   - **Cotas IGM Reales del Terreno y Subsuelos**:
     - Boca de sondeos en el lote: **Pozo 1 = `+98,70 m`**, **Pozo 2 = `+98,70 m`**, **Pozo 3 = `+97,90 m`**.
     - **2° Subsuelo (Nivel de Fundación)**: **Cota IGM `+94,20 m`** (`NPT -5,76 m` relativo). Apoyado directamente sobre **roca basáltica alveolar sana de la Formación Serra Geral** (recuperación de testigos `90–100%`, peso específico $\gamma = 2,17\text{ tn/m}^3$, resistencia a compresión simple $q_u = 34\text{ MPa}$, módulo de deformación del macizo $E = 854\text{ MPa}$, tensión admisible en platea rígida $q_{\text{adm}} = 60\text{ tn/m}^2$ o bases aisladas $497\text{ tn/m}^2$, y roca basáltica masiva $q_u \ge 50\text{ MPa}$ a cota `+89,00 m / +91,00 m`).
     - **1° Subsuelo**: **Cota IGM `+96,70 m`** (`NPT -2,88 m` relativo; `17 cocheras` en subsuelos + bauleras).
     - **Planta Baja / S.U.M. / Accesos**: `NPT +0,00 m` (Hall de Entrada y `6 cocheras` cubiertas) y `NPT +1,20 m` (Salón S.U.M. de `98,87 m²` + `96,24 m²` + Office/Baños `34,64 m²` + Expansión descubierta `82,91 m²` sobre Beato Roque González), equivalente a **Cota IGM `~+99,50 a +100,70 m`**.
     - **Morfología de la Barranca (`Cortes A-A y B-B` de Leoni + `zoom_barranca_real.jpg`)**: Desde la corona superior (`~+98,70 m`), tras las casas bajas del Pasaje Rocha, la barranca basáltica desciende hacia el Norte en un **talud escalonado densamente vegetado** (árboles nativos, palmeras pindó, muros de contención de piedra basáltica y una escalinata pública peatonal que baja desde la esquina de Beato Roque González hasta la vereda de la Costanera) hasta alcanzar la **Av. Costanera Monseñor Jorge Kemerer (`Cota IGM ~+83,00 a +85,00 m`)** y el **Río Paraná (`Cota ~+83,00 m`)**. El desnivel topográfico real entre la Planta Baja de Torre Edmon y la Costanera es de **`15,00 m a 18,70 m`**.
     - **Estratigrafía Vertical de la Torre (`14 niveles sobre PB + 2 Subsuelos = 16 niveles totales`)**:
       - **Pisos 1° a 10° (Planta Tipo Semipisos A y B)**: `10 niveles` con paso de losa de `2,88 m`. En `KURI_180220-Superficies.pdf` las superficies por planta tipo son: Unidad A (Oeste) = `165,63 m²` cubiertos + `27,68 m²` balcón = **`193,31 m²` propios**; Unidad B (Este) = `106,21 m²` + `113,82 m²` + `24,55 m²` + `11,40 m²` (según polígonos de cómputo, totalizando semipiso simétrico de `~193 m²`); Palier y circulaciones comunes = **`32,66 m²`**. El **Piso 10°** está a **`NPT +30,28 m`** sobre PB (**`~46,00 m a 48,00 m` sobre la Av. Costanera y el Río Paraná**).
       - **Pisos 11° a 13° (Semipisos Retirados con Terrazas Escalonadas)**: Como muestran los `Cortes A-A y B-B` (`Figura 1 y Figura 2` del Informe de Fundaciones) y el plano `KURI_180220-p TIPO 11 13.pdf` (`NPT +39,08 m`, `+42,08 m`, `+45,08 m`), en los pisos 11°, 12° y 13° el frente Norte se retira escalonadamente generando terrazas jardín (`173,33 m²` y `208,96 m²` cubiertos, balcones-terraza de `27,65 m²` y `35,18 m²`, palier común de `25,00 m²`).
       - **Piso 14° (Terraza de Amenities / Rooftop)**: `NPT +41,80 m` / `+45,08 m` (`~58,00 a 60,00 m` por encima del nivel del río). Compuesta por Gimnasio panorámico vidriado al Oeste, Quincho cubierto con parrilla y barra al Centro-Sur, Solárium con pérgola y **Piscina de borde infinito sobre la esquina Noreste** (con las 2 columnas/conductos negros verticales ubicadas en el deck seco FUERA del agua).
4. **Geometría Exacta de Hitos Vecinos, Distancias y Conos Visuales**:
   - **Anfiteatro Manuel Antonio Ramírez**: Ubicado al **ESTE / NORESTE (`U = +125,49 m`)** cruzando la calle Beato Roque González (`06_ref_detalle_arquitectonico_balcones.png` muestra la torre vista desde adentro de las gradas del Anfiteatro mirando al Oeste).
     - Desde los balcones/terraza mirando al Norte (Río): el Anfiteatro queda **hacia la DERECHA (Este)**.
     - Desde la Costanera o el Río mirando al Sur (hacia el edificio): el Anfiteatro queda **hacia la IZQUIERDA (Este)** de Torre Edmon (`zoom_barranca_real.jpg`).
   - **Parque República del Paraguay**: Ubicado en la meseta alta inmediatamente al **ESTE / SURESTE** detrás del Anfiteatro (`U = +150 a +450 m`).
   - **Río Paraná y Ciudad de Encarnación (Paraguay)**: Ancho real del cauce frente al edificio = **`2.500 m a 2.850 m` (`2,5 a 2,85 km`)**. Costa de Encarnación en acimut `35° a 55° NE` a **`2,8 a 3,8 km` de distancia** (horizonte lejano con bruma atmosférica subtropical). Puente Internacional San Roque González de Santa Cruz hacia el Este (`75°–85° E`) a **`~2,3 km`**.

---

#### C. RELEVAMIENTO MILIMÉTRICO DE LA UNIDAD 10 A Y SU COCINA + ESTÁNDAR DE LUJO DREAMINA / PINTEREST (`PLANTA_TIPO_OFICIAL_A05.pdf` + `18_ref` a `23_ref`)
1. **Geometría Fiel y Flujos de la Cocina de la Unidad 10 A (`4,40 m × 2,75 m` = `12,10 m²`)**:
   - **Ubicación en la Planta**: Ocupa el cuadrante Centro-Norte de la Unidad A, inmediatamente al Este del Comedor (`ESTAR-COMEDOR 7,26 × 5,32 m`), al Norte del `LAVADERO (2,64 × 1,99 m)` y al Sur del sector Este del `BALCÓN (10,25 × 2,65 m)` donde se ubica la `PARRILLA`.
   - **Los 4 Bordes Arquitectónicos Obligatorios de la Cocina (Unidad 10 A)**:
     1. **Borde Oeste (Integración con el Comedor)**: **Isla / Barra desayunadora monolítica en mármol Calacatta con caída en cascada (waterfall)** de `~2,60 m × 0,90 m`, con **3 a 4 banquetas altas de cuero color suela y estructura negra mate** del lado del comedor (`19_ref`, `20_ref`, `21_ref`). En el extremo Sur de este eje se aloja el nicho panelado en madera para la **Heladera (`HE`)** de doble puerta.
     2. **Borde Sur (Fondo de la Cocina — Acceso al Lavadero)**: **Puerta de paso interior hacia el `LAVADERO` independiente (`2,64 × 1,99 m`)**, el cual cuenta con mesada de granito/cuarzo, pileta de lavar profunda, espacio para lavarropas (`LR`) y puerta de servicio propia hacia el **Palier Técnico (`montacargas + escalera incombustible`)**.
     3. **Borde Este (Muro Medianero Central entre Unidad A y Unidad B)**: Frente principal de trabajo de `4,40 m` de desarrollo con:
        - **Bajo mesada y alacenas superiores de piso a cielorraso en madera de nogal/roble americano cálido** de veta vertical continua, sin tiradores a la vista (sistema uñero / push-open), con **tira LED cálida (`2700K–3000K`) embutida bajo alacena y en garganta superior de cielorraso** (`19_ref_cocina_gourmet_isla_calacatta.png`).
        - **Mesada y alzada continua (backsplash de piso a alacena) en mármol/cuarzo Calacatta blanco con vetado gris cálido y dorado suave**, con **bacha doble de acero inoxidable submontada**, grifería monocomando negra mate/bronce cepillado de arco alto y **anafe vitrocerámico/inducción o gas gourmet de 4 hornallas**.
        - **Columna / Torre de Hornos Empotrados (`Área de Horno Empotrado`)**: Columna vertical en carpintería de madera nogal que aloja a media altura el **horno eléctrico empotrado de acero/vidrio negro y el microondas empotrado en torre** (`19_ref_cocina_gourmet_isla_calacatta.png`).
     4. **Borde Norte (Frente hacia el Balcón — Salida Independiente y Parrilla)**:
        - La cocina posee su **propia puerta-ventana corrediza de piso a techo en carpintería de aluminio negro anodizado (`salida independiente al balcón`)**, separada del ventanal del comedor por el machón estructural revestido donde se apoya la barra exterior.
        - Al cruzar esa salida independiente hacia el balcón (`22_ref_balcon_aterrazado_parrilla_asador.png` y `PLANTA_TIPO_OFICIAL_A05.pdf`), a la derecha (contra el tabique divisorio Este del balcón) se encuentra el **núcleo de PARRILLA / ASADOR GOURMET con frente de cierre, mesada y bacha de apoyo**, y a la izquierda (contra el machón entre cocina y comedor) la **barra exterior en madera y piedra con 2 banquetas altas** mirando hacia el río!
2. **Por qué los renders anteriores no alcanzaban el nivel "Dreamina / Pinterest Luxury" y cómo solucionarlo de raíz**:
   - El estilo de unidades de alto valor (*Quiet Luxury Subtropical*, *Architectural Digest*, *Dreamina / Pinterest Luxury Real Estate*) exige:
     - **Materialidad PBR de Alta Gama**: Porcelanato de gran formato (`120×120 cm`) tono piedra arena/travertino cálido con reflejos especulares suaves; carpinterías de madera nogal/roble natural con veta vertical continua (`wall panels` alistonados y frentes de alacena); piedra natural Calacatta con veta orgánica continua en cascada (`waterfall island`); textiles ricos (sofá curvo/en L en bouclé color hueso/champagne, alfombra de pelo corto tejida artesanal, cortinas de lino translúcido de piso a techo en rieles ocultos en garganta de yeso).
     - **Iluminación Arquitectónica Multicapa**: Luz natural dorada oblicua (*Golden Hour* o *Soft Morning Daylight*) entrando por los ventanales Norte y Oeste + gargantas lineales LED (`2700K`) en cielorraso + tiras LED bajo alacenas + luminarias colgantes minimalistas sobre isla y mesa de comedor (`18_ref`, `19_ref`, `20_ref`, `21_ref`, `22_ref`).

---

### ESTRUCTURA OBLIGATORIA DEL ESTUDIO PROFUNDO A ENTREGAR (RED-TEAM KIMI 3.1)

Redacta un documento maestro exhaustivo, técnico, riguroso y definitivo con las siguientes 6 secciones completas:

1. **SECCIÓN 1: AUDITORÍA HISTÓRICA E INVENTARIO FORENSE DE FALLAS, OBSERVACIONES DEL USUARIO Y ENVENENAMIENTO DE CONTEXTO (POST-MORTEM INTEGRAL)**
   - Tabla cronológica completa de todo lo hecho en el proyecto, cada observación del usuario, cada error detectado (frente en esquina, edificio a nivel de Costanera, antenas dentro de la piscina, árboles en piso 14, falta de ventanal lateral Oeste en sillones, acceso mal ubicado, río estrecho tipo canal, edificio en isla, anfiteatro del lado incorrecto, rotación de terraza, cocina sin puerta a lavadero ni salida independiente al balcón ni torre de horno empotrado ni parrilla exterior, estética pobre no-Dreamina).
   - Diagnóstico técnico de las 3 causas raíz: (1) *RAG Poisoning* en documentos antiguos y nombres erróneos del catálogo de 30 imágenes; (2) *Brecha Geometría vs. Estética* entre Blender básico e IA libre; (3) *Uso de assets obsoletos* (`INT-G-min.jpg`).
   - Tabla de **Depuración del Catálogo de 30 Imágenes del Folleto (`01_ref` a `30_ref`)**: qué dice el nombre del archivo vs. qué muestra realmente la imagen y cómo debe usarse cada una.

2. **SECCIÓN 2: ESTUDIO DEFINITIVO DEL BARRIO, CATASTRO, LINDEROS REALES, CALLE CORTADA, SERVIDUMBRE DE VISTA Y MORFOLOGÍA DE LA BARRANCA**
   - Relevamiento catastral y legal exacto (`Manzana 214, Parcelas 18 a 22 = Lotes 4 a 8 = 1.025,50 m²`, `Ordenanza 492/2022`, `Escritura N° 151/2018`).
   - Anatomía exacta de la **Calle Beato Roque González (`41`, N° 414)** y sus vecinos mirando de frente la entrada del edificio (hacia el Oeste):
     - **Izquierda (Sur)**: Edificio de departamentos de 3 plantas (`Lote Yamaguchi Hnos.`).
     - **Derecha (Norte, última propiedad en esquina donde finaliza la calle contra la barranca)**: Vivienda de 2 plantas (`Parcela 9, Casa N° 430`, tope perpetuo `8,50 m / 9,00 m`).
     - **Frente Norte sobre el Pasaje de la continuación de la Calle Rocha (`8`) / Pasaje La Rivera**: Hilera de viviendas bajas (`Parcelas 1 a 18`) bajo Servidumbre Real Perpetua de Vista (`≤ 8,50 m`) y despegue visual libre desde el 2°/3° piso.
   - Morfología geotécnica y altimétrica IGM de la barranca basáltica (`Formación Serra Geral`, cotas `+98,70 m` terreno, `+96,70 m` 1°SS, `+94,20 m` 2°SS, `+83,00/+85,00 m` Costanera y Río Paraná, `Cortes A-A y B-B` de Leoni).
   - Matriz de orientación cardinal, distancias reales y conos visuales (`Sightlines`): Anfiteatro Manuel Antonio Ramírez (`Este/Noreste, U = +125,49 m`), Parque República del Paraguay (`Este/Sureste`), Av. Costanera (`Norte, al pie de la barranca`), Río Paraná (`2,5 a 2,85 km` de ancho) y Encarnación (`2,8 a 3,8 km NE`).

3. **SECCIÓN 3: ESTRUCTURA INTEGRAL DEL EDIFICIO Y RELEVAMIENTO MILIMÉTRICO DE LA PLANTA TIPO (UNIDADES A Y B + NÚCLEO DE SERVICIO + PISOS 11° A 14°)**
   - Estratigrafía completa de los 16 niveles (`2 Subsuelos + PB/SUM + Pisos 1°-10° Tipo + Pisos 11°-13° Retirados con Terrazas + Piso 14° Amenities`).
   - Desglose dimensional y funcional completo de la Planta Tipo (`PLANTA_TIPO_OFICIAL_A05.pdf` + `KURI_180220-Superficies.pdf` + `kury_clean.dxf`): Núcleo de circulación dual (Palier Privado con 2 ascensores principales vs. Palier Técnico de Servicio con montacargas y escalera incombustible), Unidad A (Oeste) y Unidad B (Este).

4. **SECCIÓN 4: ANATOMÍA ARQUITECTÓNICA Y DE INTERIORISMO DE LA UNIDAD 10 A (FOCO CRÍTICO: COCINA INTEGRADA, LAVADERO, TORRE DE HORNO EMPOTRADO, SALIDA INDEPENDIENTE Y PARRILLA EN BALCÓN)**
   -Especificación milimétrica de los 4 bordes de la Cocina de la Unidad 10 A (`4,40 × 2,75 m`) conciliando el plano `PLANTA_TIPO_OFICIAL_A05.pdf` con los renders oficiales de lujo `18_ref`, `19_ref`, `20_ref`, `21_ref` y `22_ref`.
   - Especificación del Estándar de Interiorismo, Decoración y Mobiliario **Dreamina / Pinterest Quiet Luxury** (materiales PBR, marcas/tipologías de mobiliario contemporáneo de alto valor, iluminación a tres capas, estilismo arquitectónico).

5. **SECCIÓN 5: ARQUITECTURA DEL SISTEMA ROBUSTO DE CONOCIMIENTO DEL PROYECTO (`SINGLE SOURCE OF TRUTH`) Y PIPELINE HÍBRIDO DE GENERACIÓN DE RENDERS**
   - Diseño del sistema permanente de conocimiento (`SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json`) que elimina para siempre el *RAG Poisoning* y las contradicciones entre sesiones.
   - Arquitectura del **Pipeline Híbrido Geometría-Fiel + Estética Dreamina/Pinterest** en 4 etapas:
     1. *Paso 1 (Anclaje CAD/3D Determinista)*: Extracción de cámara, máscara de bordes/profundidad y posición exacta de aberturas/muros desde el plano oficial (`PLANTA_TIPO_OFICIAL_A05.pdf` / `kury_clean.dxf` / `Costa Posadas-Modelo 3D.skp`).
     2. *Paso 2 (Inyección de Referencia Visual Canónica)*: Vinculación obligatoria con el par exacto del catálogo depurado (`01_ref` a `30_ref`) como referencia de materiales e interiorismo.
     3. *Paso 3 (Síntesis Fotorealista High-End / Estilo Dreamina & Pinterest Luxury)*: Prompting estructurado con bloqueo geométrico de los 4 bordes de cada ambiente y especificación de mobiliario de lujo.
     4. *Paso 4 (Compuerta Forense de Validación Pre-Entrega — Checklist de 15 Puntos)*: Ningún render se entrega al usuario si falla un solo ítem del plano o del entorno urbano.

6. **SECCIÓN 6: MATRIZ DE RECETAS CANÓNICAS DE CÁMARA Y PROMPTS DE ALTA PRECISIÓN PARA FUTURAS INTERACCIONES**
   - Recetas listas para usar en cualquier sesión futura para: (1) Cocina Integrada Unidad 10 A (con isla Calacatta, torre de horno empotrado, puerta al lavadero, salida independiente al balcón y parrilla exterior), (2) Living-Comedor Unidad 10 A (con ventanal lateral Oeste `3,25×2,28 m`, balcón Norte y costa de Encarnación a `2,8 km`), (3) Fachada de Acceso sobre Calle Beato Roque González `N° 414` (con el edificio de 3 plantas a la izquierda, la vivienda de 2 plantas a la derecha en la esquina de la barranca, la escalinata central y las 2 rampas vehiculares), (4) Vista General desde la Av. Costanera / Río Paraná (con la barranca de `17-20 m`, el Pasaje Rocha y el Anfiteatro a la izquierda/Este), y (5) Terraza Piso 14° (con piscina al Noreste, columnas negras fuera del agua, Anfiteatro abajo a la derecha/Este y copas de árboles `40 m` más abajo).
"""

print("Consultando a Kimi 3.1 Pro para el Estudio Profundo y Sistema Robusto de Conocimiento...")
response = query_kimi(prompt=prompt, max_tokens=16384)

out_repo = os.path.join(REPO_AUD_DIR, "kimi31_estudio_profundo_y_sistema_conocimiento.md")
out_art = os.path.join(OUT_DIR, "kimi31_estudio_profundo_y_sistema_conocimiento.md")

with open(out_repo, "w", encoding="utf-8") as f:
    f.write(response)
with open(out_art, "w", encoding="utf-8") as f:
    f.write(response)

print(f"Guardado exitoso ({len(response)} caracteres) en:\n  - {out_repo}\n  - {out_art}")
