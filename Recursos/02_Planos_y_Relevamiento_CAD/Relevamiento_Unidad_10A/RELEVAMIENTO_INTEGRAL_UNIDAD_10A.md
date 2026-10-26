# 🏛️ RELEVAMIENTO ARQUITECTÓNICO INTEGRAL — UNIDAD 10 A (PISO 10) · TORRE EDMON

> **Documento Maestro de Ingeniería Inversa CAD, Relevamiento Métrico, Altimétrico, Espacial y de Equipamiento**
> **Edificio:** **Torre Edmon** (Posadas, Misiones, Argentina)
> **Desarrolla y Construye:** **Fideicomiso Costa Posadas** · Fiduciario: **Rubén Carreño** (WhatsApp: `+54 9 376 476-5431`)
> **Comercializa:** **Inmobiliaria Río Paraná** ([https://inmobiliaria-rioparana.vercel.app/](https://inmobiliaria-rioparana.vercel.app/) · Email: `inmobiliariarp@gmail.com`)
> **Dirección de Acceso Exclusivo:** **Calle Beato Roque González**, Barrio Villa Sarita, Posadas, Misiones (Frente al Parque República del Paraguay y al Río Paraná)

---

## 1. Síntesis Ejecutiva y Metodología del Relevamiento

El presente documento constituye el **relevamiento técnico integral y definitivo de la Unidad 10 A (Piso 10, Departamento A)** de **Torre Edmon**. Para alcanzar precisión milimétrica sin depender de estimaciones visuales, se construyó y ejecutó una suite de **9 scripts forenses en Python y Blender Headless** ([`Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/)) utilizando las mejores herramientas disponibles en el sistema y en la red:

| Herramienta / Motor | Versión / Fuente | Aplicación en el Relevamiento de la Unidad 10 A | Artefacto de Datos Generado |
| :--- | :--- | :--- | :--- |
| **`ezdxf` + `matplotlib`** | `1.4.5` / `3.11.2` | Lectura directa del archivo CAD [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf) (derivado de [`EJECUTIVO KURI BELEN.dwg`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/EJECUTIVO%20KURI%20BELEN.dwg)): extracción de **73 capas**, **126 cotas (`DIMENSION`)**, **514 bloques (`INSERT`)** y cálculo de áreas de polilíneas cerradas (`c-PISOS`, `C-CIELORRASO`). | [`dxf_inventario.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/dxf_inventario.json), [`unidad_a_medicion_dxf.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_medicion_dxf.json), [`unidad_a_equipamiento_bloques.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_equipamiento_bloques.json) |
| **`PyMuPDF` (`fitz`)** | `1.25+` | Extracción de textos vectoriales, cotas y tablas de superficies de los 6 planos PDF oficiales ([`PLANTA_TIPO_OFICIAL_A05.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/PLANTA_TIPO_OFICIAL_A05.pdf), [`KURI_180220-p_TIPO_1_10.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/KURI_180220-p_TIPO_1_10.pdf), [`KURI_180220-Superficies.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/KURI_180220-Superficies.pdf), [`KURI_180220-Cortes_A_B.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/KURI_180220-Cortes_A_B.pdf)) y rasterización a PNG en alta resolución ($4764 \times 3368\text{ px}$). | [`pdf_textos.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/pdf_textos.json), [`PLANTA_TIPO_OFICIAL_A05_full.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/PLANTA_TIPO_OFICIAL_A05_full.png) |
| **Blender Headless** | `4.2.16 LTS` | Auditoría geométrica automatizada (`-b -P`) de los **46 objetos 3D** contenidos en [`edificio_edmond_cad_exacto.blend`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/01_Modelos_3D_y_Escenas_Blender/edificio_edmond_cad_exacto.blend) para contrastar el modelo 3D actual contra el plano CAD ejecutivo. | [`07_blender_inspeccion.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/07_blender_inspeccion.py) |
| **OpenStreetMap Overpass API** | API Geodésica en vivo | Relevamiento georreferenciado de ejes viales, rumbos (`bearing`) y distancias reales desde la parcela (`-27.35351, -55.8940528`) hacia **Calle Beato Roque González**, **Parque República del Paraguay**, **Anfiteatro Manuel Antonio Ramírez** y **Río Paraná**. | [`osm_entorno.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/osm_entorno.json) |

### Planos Técnicos Generados en este Relevamiento
- **Plano Técnico Zonificado y Acotado de la Unidad 10 A:** [`plano_relevamiento_integral_10A.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/plano_relevamiento_integral_10A.png)
- **Render Vectorial Monocromo CAD de la Unidad 10 A:** [`dxf_unidad_A.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/dxf_unidad_A.png)
- **Render Vectorial Monocromo de la Planta Tipo Completa (Unidades A + B):** [`dxf_planta_tipo_completa.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/dxf_planta_tipo_completa.png)
- **Plano Ejecutivo Oficial A-05 (2025) en Alta Definición:** [`PLANTA_TIPO_OFICIAL_A05_full.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/PLANTA_TIPO_OFICIAL_A05_full.png)

---

## 2. Hallazgo Documental Crítico: Evolución del Proyecto (2017 vs. 2025) y Conciliación de Superficies

El cruce forense de los archivos del repositorio reveló que conviven **dos generaciones documentales del proyecto**, cuya distinción es indispensable para cualquier render, memoria técnica o pieza comercial:

1. **Anteproyecto 2017 (`KURI_180220-*.pdf`, fechados `18-jul-17`, Estudio Kuri):**
   - Planta en "L" asimétrica de 2 dormitorios + 1 suite por semipiso.
   - Contiene la **progresión altimétrica oficial de niveles de piso terminado (NPT)** desde Subsuelo ($-1,58\text{ m}$) hasta Azotea ($+48,38\text{ m}$) y la planilla municipal de superficies ([`KURI_180220-Superficies.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/KURI_180220-Superficies.pdf)).
2. **Proyecto Ejecutivo y Comercial Vigente 2025 ([`PLANTA_TIPO_OFICIAL_A05.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/PLANTA_TIPO_OFICIAL_A05.pdf) fechado `21-nov-2025`, [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf) y [`Folleto_Oficial_Torre_Edmon_33pag.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Folleto_Comercial_y_Brochure/Folleto_Oficial_Torre_Edmon_33pag.pdf) pág. 7):**
   - Planta de **simetría bilateral espejada** de **$29,305\text{ m}$** de frente total ($29,29\text{ m}$ acotados en lámina `A-05`), con dos semipisos pasantes de **3 dormitorios (2 de ellos en suite)** y **palier privado exclusivo**.
   - **Ubicación de la Unidad 10 A en la planta:** Ocupa el **semipiso izquierdo (sector Oeste / Noroeste)**, lindero al retiro parquizado de **$10,09\text{ m}$** donde se preserva el **Árbol Patrimonial Histórico**. La Unidad 10 B ocupa el semipiso derecho (sector Este, hacia el Anfiteatro).

### Tabla de Conciliación de Superficies de la Unidad 10 A

| Concepto / Fuente de Medición | Superficie Cubierta | Superficie Balcón (Semicubierta) | Superficie Total Unidad 10 A | Observación Técnica |
| :--- | :---: | :---: | :---: | :--- |
| **1. Polígonos Netos de Solado CAD (`c-PISOS` en `kury_clean.dxf`)** | $151,19\text{ m}^2$ | $33,82\text{ m}^2$ | **$185,01\text{ m}^2$** | Área neta de piso alfombrable/embaldosable interior + balcón (excluyendo espesor de muros, tabiques y placares). |
| **2. Planilla Técnica Pisos 1° al 10° (`KURI_180220-Superficies.pdf`)** | $165,63\text{ m}^2$ | $32,66\text{ m}^2$ | **$198,29\text{ m}^2$** | Superficie propia técnica de planta tipo Pisos 1 a 10 (incluye muros interiores y perimetrales). |
| **3. Planilla Técnica Variante Amplia (`KURI_180220-Superficies.pdf`)** | $173,33\text{ m}^2$ | $35,18\text{ m}^2$ | **$208,96\text{ m}^2$** | Superficie bruta del semipiso con expansión completa de3 dormitorios. |
| **4. Superficie Comercial Oficial ([`Folleto_Oficial_Torre_Edmon_33pag.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Folleto_Comercial_y_Brochure/Folleto_Oficial_Torre_Edmon_33pag.pdf) pág. 7)** | $\approx 184,18\text{ m}^2$ | $33,82\text{ m}^2$ | **$218,00\text{ m}^2$** | **Valor comercial oficial de venta para la Unidad A** ($218\text{ m}^2$ propios vs. $217\text{ m}^2$ de la Unidad B; el $1\text{ m}^2$ adicional de la Unidad A proviene del mayor ancho de su Dormitorio 3: $3,97\text{ m}$ vs. $3,00\text{ m}$ en B). |

---

## 3. Altimetría Exacta, Orientación Solar y Visuales del Piso 10

### 3.1 Posición Altimétrica de la Unidad 10 A
De acuerdo con el plano oficial [`KURI_180220-p_TIPO_1_10.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/KURI_180220-p_TIPO_1_10.pdf) y el expediente de cotas del terreno sobre la barranca de Villa Sarita:

* **Progresión de Niveles de Piso Terminado (NPT) en Planos:**
  * Subsuelo Cocheras: $\text{NPT } -1,58\text{ m}$
  * Planta Baja (Acceso por **Calle Beato Roque González**): $\text{NPT } +0,07\text{ m a } +1,11\text{ m}$ ($+96,77\text{ m s.n.m.}$)
  * Entrepiso Cocheras: $\text{NPT } +3,54\text{ m}$
  * Planta SUM y Piscina (Piso 0): $\text{NPT } +6,08\text{ m}$
  * Piso 1° al Piso 9°: $\text{NPT } +9,08\text{ m}$ a $+33,08\text{ m}$ (paso modular exacto de **$3,00\text{ m}$** de losa a losa)
  * **PISO 10 (UNIDAD 10 A):** **$\text{NPT } +36,08\text{ m}$** sobre el cero del proyecto (**$+36,08\text{ m}$** en plano técnico / **$+33,20\text{ m a } +36,08\text{ m}$** sobre nivel de vereda).
* **Altura Libre Interior de la Unidad 10 A:**
  * Luz entre losas: **$3,00\text{ m}$**.
  * Altura libre bajo cielorraso aplicado en Estar-Comedor y Dormitorios (`C-CIELORRASO APLICADO`): **$2,75\text{ m a } 2,80\text{ m}$**.
  * Altura libre bajo cielorraso suspendido de yeso en Hall, Baños y Cocina (`C-CIELORRASO SUSP YESO`): **$2,50\text{ m a } 2,60\text{ m}$**.
* **Cota Absoluta Geodésica del Piso 10:**
  * Nivel de Piso 10: **$+132,85\text{ m s.n.m.}$** (adoptando $+36,08\text{ m}$ sobre cota de umbral $+96,77\text{ m s.n.m.}$; o $+129,97\text{ m s.n.m.}$ al eje de $+33,20\text{ m}$).
  * Elevación real sobre el paseo de la **Av. Costanera** ($+85,00\text{ m s.n.m.}$): **$+47,85\text{ m}$**.
  * Elevación real sobre el espejo de agua del **Río Paraná** ($+83,00\text{ m s.n.m.}$): **$+49,85\text{ m}$** (equivalente visual a un **piso 16** respecto de la cota ribereña).

### 3.2 Orientación Geográfica y Asoleamiento por Fachada (Verificado con OSM y Brújula de Folleto)
Según la brújula del plano comercial ([`folleto_planta_tipo_p7.jpg`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/03_Folleto_Comercial_y_Brochure/Paginas_JPG/folleto_planta_tipo_p7.jpg)) y los ejes viales de OpenStreetMap ([`osm_entorno.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/osm_entorno.json)):

1. **Fachada Principal / Balcón Corrido (Abajo en el plano):**
   - **Orientación:** **Norte / Noreste (N–NE)** hacia la curva del Río Paraná y la silueta de Encarnación (Paraguay).
   - **Ambientes que ventilan e iluminan:** Gran Estar-Comedor ($10,14\text{ m}$ de frente vidriado) y Cocina Abierta ($3,39\text{ m}$).
   - **Comportamiento lumínico:** Recibe sol rasante matutino y luz natural directa controlada durante el día, con el alero del balcón de **$2,78\text{ m}$ de profundidad** actuando como parasol pasivo en las horas de cenit.
2. **Fachada Lateral Izquierda / Retiro de 10,09 m (Izquierda en el plano):**
   - **Orientación:** **Oeste / Noroeste (O–NO)** sobre el jardín lateral propio y la copa del **Árbol Patrimonial preservado**.
   - **Ambientes que ventilan e iluminan:** Ventanal lateral del Living ($4,05\text{ m}$), Dormitorio 2 ($3,21\text{ m}$), Baño Secundario ($1,40\text{ m}$) y Dormitorio 1 / Master Suite ($3,33\text{ m}$).
   - **Comportamiento lumínico:** Luz cálida dorada de atardecer (*Golden Hour* vespertino) filtrada en los pisos inferiores por el follaje del árbol histórico y totalmente despejada en la altura del Piso 10 ($+36,08\text{ m}$).
3. **Fachada de Contrafrente Urbano (Arriba en el plano):**
   - **Orientación:** **Sur / Suroeste (S–SO)** hacia **Calle Beato Roque González** y el tejido residencial de Villa Sarita / centro de Posadas.
   - **Ambientes que ventilan e iluminan:** Baño en Suite Principal (ventana de $1,50\text{ m}$), Dormitorio 3 en Suite ($3,97\text{ m}$), Baño de Suite 3 y Balcón Técnico ($5,88 \times 1,15\text{ m}$).
   - **Comportamiento lumínico:** Luz difusa homogénea sin encandilamiento y ventilación cruzada garantizada Norte–Sur en toda la unidad.

---

## 4. Relevamiento Métrico Local por Local — Unidad 10 A (13 Ambientes)

A continuación se detalla el relevamiento exhaustivo de los **13 ambientes que componen la Unidad 10 A**, cruzando las cotas impresas en la lámina ejecutiva [`PLANTA_TIPO_OFICIAL_A05.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_PDF_Originales/PLANTA_TIPO_OFICIAL_A05.pdf) con las cotas vectoriales y áreas de polígonos cerrados extraídas de [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf):

| # | Local / Ambiente | Sector Funcional | Cota Plano `A-05` ($L \times A$) | Cotas Exactas CAD (`kury_clean.dxf`) | Área Piso Neto CAD (`c-PISOS`) | Área Cielorraso CAD | Especificaciones Espaciales y Constructivas |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | **Balcón Corrido Aterrazado con Parrilla** | Expansión Exterior | $12,24 \times 2,78\text{ m}$ | Ancho total polígono: $12,45\text{ m}$ · Prof.: $2,78\text{ m}$ · Nicho parrilla: $2,093 \times 0,684\text{ m}$ | **$33,82\text{ m}^2$** | $33,82\text{ m}^2$ (losa vista) | Baranda continua de vidrio templado laminado sin parantes; esquinas exteriores curvas; parrilla individual con tiraje propio sobre medianera Este. |
| **2** | **Gran Estar – Comedor Principal** | Área Social | $10,14 \times 6,18\text{ m}$ *(Living: $4,05\text{ m}$)* | Ancho libre: $10,142\text{ m}$ · Prof. máx: $6,25\text{ m}$ · Columna frente: $0,23 \times 0,81\text{ m}$ | **$47,93\text{ m}^2$** | **$57,58\text{ m}^2$** *(unificado con cocina)* | Doble aventanamiento de piso a techo (frente de $10,14\text{ m}$ al balcón + ventana lateral de $3,254\text{ m}$ sobre retiro Oeste). |
| **3** | **Cocina Abierta Integrada + Isla** | Área Social / Servicio | $3,39 \times 4,09\text{ m}$ | Paso de trabajo: $2,093\text{ m}$ · Isla/barra: $0,691\text{ m}$ · Mesada mural: $0,600\text{ m}$ · Paso a puerta balcón: $1,263\text{ m}$ | **$15,52\text{ m}^2$** *(con office/lavadero)* | Integrado en los $57,58\text{ m}^2$ | Isla desayunadora central con anafe de 4 hornallas; mesada con bacha doble Johnson; **puerta propia de salida directa al balcón** (enfrentada al sector de la parrilla). |
| **4** | **Lavadero Independiente** | Servicio | $2,64 \times 1,99\text{ m}$ | Largo CAD: $2,636\text{ m}$ · Ancho: $1,99\text{ m}$ | $\approx 5,25\text{ m}^2$ *(incluido en bloque húmedo)* | $5,02\text{ m}^2$ | Mesada con pileta de lavar, espacio para lavarropas/secarropas y **puerta de servicio** hacia el Palier Técnico común. |
| **5** | **Palier Privado de Recepción** | Acceso Principal | $1,91 \times 2,27\text{ m}$ | Ancho: $1,91\text{ m}$ · Prof.: $2,27\text{ m}$ · Puerta de ingreso a unidad: $0,90\text{ m}$ (`PUNTOMAD 90`) | $\approx 4,33\text{ m}^2$ | $3,09\text{ m}^2$ | El **Ascensor Principal** posee **puerta automática corrediza solidaria con la cabina** (no tiene puerta batiente/manual separada), abriendo directamente al palier privado exclusivo de la Unidad 10 A. |
| **6** | **Toilette de Recepción** | Área Social | $1,60 \times 1,12\text{ m}$ | Polígono interior: $1,58 \times 1,12\text{ m}$ | **$1,86\text{ m}^2$** *($1,77\text{ m}^2$ útiles)* | $1,79\text{ m}^2$ | Inodoro + vanitory de diseño (`BACHA INCEPA 42x42`); ubicado estratégicamente junto al palier privado. |
| **7** | **Hall y Paso Distribuidor Íntimo** | Circulación Íntima | $3,24 \times 2,46\text{ m}$ + pasillo $1,10\text{ m}$ | Pasillo longitudinal: $7,75 \times 1,10\text{ m}$ (`0.989 m` a `1.104 m`) | **$13,86\text{ m}^2$** | **$13,37\text{ m}^2$** | Separa acústica y visualmente la recepción social de los 3 dormitorios mediante puerta de corte. |
| **8** | **Dormitorio 2 (Frente Oeste)** | Área Íntima | $4,99 \times 3,21\text{ m}$ | Largo libre sin placard: $4,113\text{ m}$ · Ancho: $3,22\text{ m}$ · Placard: $0,60\text{ m}$ prof. | **$14,52\text{ m}^2$** | **$15,19\text{ m}^2$** | Ventanal hacia el retiro lateral Oeste (vista a la copa del Árbol Patrimonial); placard empotrado de piso a techo; cama doble o 2 camas twin. |
| **9** | **Baño Secundario Completo** | Área Íntima | $4,17 \times 1,40\text{ m}$ | Largo CAD: $4,15\text{ m}$ · Ancho: $1,41\text{ m}$ | **$5,71\text{ m}^2$** | **$5,32\text{ m}^2$** | Mesada con bacha, inodoro, bidet y receptáculo de ducha/bañera al fondo con ventilación natural al Oeste. |
| **10** | **Dormitorio 1 — Master Suite + Vestidor** | Suite Principal | $6,24 \times 3,33\text{ m}$ | Dormitorio libre: $4,007 \times 3,33\text{ m}$ + Paso $0,568\text{ m}$ + Vestidor: $1,649 \times 3,33\text{ m}$ | **$22,29\text{ m}^2$** *(Dorm.)* + **$8,59\text{ m}^2$** *(Vestidor)* | **$21,63\text{ m}^2$** *(Dorm. + Vestidor)* | Ubicado en la esquina Suroeste; cuenta con **vestidor pasante doble enfrentado** (*walk-in closet*) previo al ingreso al baño en suite. |
| **11** | **Baño en Suite Principal (Master Bath)** | Suite Principal | $4,46 \times 1,44\text{ m}$ | Compartimento ducha/hidro: $1,00\text{ m}$ · Ventana posterior: $1,50\text{ m}$ | **$6,34\text{ m}^2$** | **$6,16\text{ m}^2$** | Doble confort: bañera de hidromasaje + box de ducha independiente (`FV SMILE DUCHA 1`), mesada amplia, inodoro, bidet y ventilación directa al contrafrente. |
| **12** | **Dormitorio 3 en Suite (Contrafrente)** | Suite Junior / Huéspedes | $3,97 \times 2,60\text{ m}$ *(prof. total $5,10\text{ m}$)* | Ancho CAD: $4,087\text{ m}$ · Largo libre: $2,60\text{ m}$ (polígono en "L" de $4,09 \times 5,11\text{ m}$) | **$13,27\text{ m}^2$** | **$12,48\text{ m}^2$** | **Diferencial exclusivo de la Unidad A:** suite completa en el sector posterior central con placard propio y baño privado integrado. |
| **13** | **Baño Privado de Suite 3** | Suite Junior / Huéspedes | $2,74 \times 1,26\text{ m}$ | Largo interior CAD: $2,018\text{ m}$ a $2,74\text{ m}$ · Ancho: $1,26\text{ m}$ | **$3,32\text{ m}^2$** | **$3,38\text{ m}^2$** | Baño completo con ducha, inodoro y lavatorio de uso exclusivo del Dormitorio 3. |

> **Áreas Comunes de Servicio en el Piso 10 (contiguas a la Unidad 10 A):**
> - **Palier Técnico y de Servicio:** $1,84 \times 3,55\text{ m}$ ($1,835\text{ m}$ de ancho en CAD), comunica la puerta de servicio del lavadero con el **Ascensor de Servicio/Camillero** y la **Escalera Presurizada contra Incendios**.
> - **Balcón Técnico Común (Contrafrente):** $5,88 \times 1,15\text{ m}$ (ampliado a $6,08 \times 2,96\text{ m}$ con sector de condensadoras de aire acondicionado VRV/Split, ocultas de las visuales principales).

---

## 5. Inventario Forense de Equipamiento, Artefactos, Carpinterías y Estructura (CAD Blocks)

Del procesamiento automatizado de los **80 bloques CAD (`INSERT`)** alojados dentro de las coordenadas de la Unidad A ([`unidad_a_equipamiento_bloques.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_equipamiento_bloques.json)), se relevaron las marcas, modelos y dimensiones exactas especificadas por la dirección de obra:

### 5.1 Equipamiento Gastronómico, Sanitario y Griferías
| Categoría | Nombre Exacto del Bloque CAD | Capa CAD | Cant. en Unidad 10 A | Ubicación Exacta en Planta | Especificación Técnica / Marca |
| :--- | :--- | :--- | :-: | :--- | :--- |
| **Cocina (Isla)** | `00 - ANAFE DOMEC 4 HORNALLAS` | `A_Equipamiento` | **1** | $(3919.31, 344.84)$ | Anafe empotrable **Domec** de 4 hornallas sobre isla desayunadora central. |
| **Cocina (Mesada)** | `00 - PILETA JOHNSON QUADRA Q084 A` | `A_Equipamiento` | **1** | $(3921.65, 346.66)$ | Pileta doble de acero inoxidable **Johnson Acero línea Quadra Q084A** ($84 \times 43\text{ cm}$). |
| **Cocina (Frío)** | `HELADERA 70` | `A_Equipamiento` | **1** | $(3921.66, 344.27)$ | Nicho para heladera de alta gama ($70\text{ cm}$ de módulo base). |
| **Balcón (Asador)** | `PARRILLA` | `A_Equipamiento` | **1** | $(3921.74, 342.19)$ | Parrilla individual a carbón/leña de $2,09 \times 0,68\text{ m}$ con frente de acero inoxidable. |
| **Sanitarios (Bachas)** | `00 - BACHA INCEPA 85061 42x42x16` | `A_Sanitarios` | **2** | $(3911.49, 353.39)$ y $(3916.76, 352.31)$ | Bacha de apoyo cuadrada **Incepa mod. 85061** de $42 \times 42 \times 16\text{ cm}$ en Toilette y Baño Secundario. |
| **Sanitarios (Bañeras/Hidro)** | `Bañera con Hidromasaje` | `A_Sanitarios` | **3** | Master Bath $(3911.33, 359.35)$, Baño 2 y Suite 3 | Hidromasaje / bañera anatómica en baños principales. |
| **Grifería Ducha** | `00 - FV SMILE DUCHA 1` | `A_Sanitarios` | **1** | $(3909.61, 359.33)$ | Flor de ducha y mezcladora monocomando **FV línea Smile** en box de ducha de Master Suite. |
| **Artefactos WC/Bidet** | `Inodoro` / `Bidet` / `Lavatorio` | `A_Sanitarios` | **6** | Toilette, Baño 2, Master Bath y Baño Suite 3 | Losa sanitaria línea premium en los 4 locales húmedos sanitarios de la unidad. |

### 5.2 Carpinterías Interiores, Exteriores y Accesos Especiales
* **Acceso desde Ascensor Principal (Puerta Automática de Cabina):** El ascensor principal cuenta con **puerta automática corrediza solidaria con la propia cabina** (no posee puerta batiente ni manual de rellano separada), abriendo directamente al Palier Privado exclusivo de la unidad.
* **Puerta de Salida de Cocina al Balcón:** La Cocina Integrada dispone de una **puerta propia de salida directa al balcón** en el extremo Este del frente social (en el paso de $1,263\text{ m}$ entre la isla y la mesada), comunicando directamente la cocina con el sector de la **Parrilla**.
* **Puertas de Ingreso desde Palier y Servicio (`PUNTOMAD 90 120 726`):** **2 unidades** de $0,90\text{ m}$ de ancho de paso — ubicadas en el ingreso desde el Palier Privado $(3917.52, 348.72)$ y en el acceso técnico desde el lavadero $(3921.67, 350.61)$.
* **Puertas Interiores de Madera (`PM 80 120 726` y `P23`):** **4 unidades** de $0,80\text{ m}$ de paso en acceso a Master Suite $(3914.37, 354.51)$, Dormitorio 2 $(3914.37, 351.23)$, Dormitorio 3 $(3918.25, 354.50)$ y corte de Hall, más puertas de $0,70\text{ m}$ en baños y toilette.
* **Ventanales Exteriores de Aluminio (`A_Carpinteria` / `M-CARPINTERIA`):**
  * **Frente al Balcón (Norte-Noreste):** Ventanales corredizos de piso a techo con Doble Vidriado Hermético (**DVH**) en el Gran Estar-Comedor ($10,14\text{ m}$) + **puerta vidriada de salida al balcón en la Cocina** ($3,39\text{ m}$ de frente).
  * **Lateral Oeste (Retiro Árbol Patrimonial):** Paño fijo/corredizo en Living ($3,25\text{ m}$) + ventanas corredizas con DVH en Dormitorio 2 y Master Suite.
  * **Contrafrente Sur (Calle Beato Roque González):** Ventana de $1,50\text{ m}$ en Baño Suite Principal + ventanal en Dormitorio 3 en Suite.

### 5.3 Mobiliario de Referencia y Estructura en el CAD
* **Estar Principal:** 1 Sofá principal de 3 cuerpos (`Sofa 3 cuerpos` en $3909.39, 343.62$) + 2 sillones individuales enfrentados (`Sofa 1 cuerpo`) + mesa ratona central (`MESA RATONA` en $3909.39, 345.17$).
* **Comedor Principal:** Mesa de comedor rectangular para 8–10 comensales (`MESA` en $3915.72, 344.27$) rodeada de 8 sillas (`SILLA2`).
* **Dormitorios:**
  * **Master Suite:** Cama King Size de 2 plazas (`Cama 2p` en $3911.98, 356.71$) mirando hacia el Oeste + 2 módulos de vestidor enfrentados.
  * **Dormitorio 2:** 2 camas individuales twin (`Cama 1p` en $3910.45, 348.88$ y $3910.45, 350.48$) con mesa de luz central.
  * **Dormitorio 3 en Suite:** 1 cama individual/queen (`Cama 1p` en $3916.71, 356.69$).
* **Columnas y Tabiques de Hormigón Armado (`E_Columnas H°A°`):**
  * **15 elementos estructurales** dentro de la huella de la Unidad A, destacándose la columna exenta del frente vidriado del Living-Comedor de **$0,23 \times 0,81\text{ m}$** en $(3912.66, 342.98)$ y los tabiques portantes del núcleo de ascensores y medianera central.

---

## 6. Diagnóstico del Modelo 3D Actual (`edificio_edmond_cad_exacto.blend`) vs. Realidad CAD

La auditoría ejecutada con **Blender 4.2.16 LTS** mediante [`07_blender_inspeccion.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/07_blender_inspeccion.py) sobre [`edificio_edmond_cad_exacto.blend`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/01_Modelos_3D_y_Escenas_Blender/edificio_edmond_cad_exacto.blend) determinó con exactitud qué parte de la Unidad 10 A está construida en 3D y qué falta modelar:

| Parámetro Auditado | Estado Actual en `edificio_edmond_cad_exacto.blend` | Realidad CAD (`PLANTA_TIPO_OFICIAL_A05.pdf` / `kury_clean.dxf`) | Brecha Detectada y Acción Requerida |
| :--- | :--- | :--- | :--- |
| **Frente Modelado (Eje X)** | $14,00\text{ m}$ ($x = -7,0\text{ a } +7,0\text{ m}$) | $13,60\text{ m}$ libres interiores ($14,65\text{ m}$ medio ancho total de torre) | ✅ Proporción frontal muy cercana (desvío $< 3\%$). |
| **Profundidad del Balcón (Eje Y)** | $2,80\text{ m}$ ($y = -3,125\text{ a } -0,325\text{ m}$) | **$2,78\text{ m}$** ($12,24 \times 2,78\text{ m}$) | ✅ Exacto ($2\text{ cm}$ de diferencia). Falta curvar las aristas exteriores e incorporar el nicho de la **Parrilla** ($2,09 \times 0,68\text{ m}$) en el extremo Este. |
| **Profundidad del Estar-Comedor-Cocina** | **Solo $3,45\text{ m}$** ($y = -0,325\text{ a } +3,125\text{ m}$) cerrando con un muro ficticio `Muro_Fondo` | **$6,18\text{ m}$** de profundidad real ($47,93\text{ m}^2$ estar + $15,52\text{ m}^2$ cocina) | ⚠️ **El modelo `.blend` actual está truncado a la mitad del living** ($3,45\text{ m}$ en vez de $6,18\text{ m}$). Debe desplazarse el muro de fondo $2,73\text{ m}$ hacia atrás para restituir la espacialidad real. |
| **Sector Posterior (Palier, Toilette, Lavadero y 3 Dormitorios / 3 Baños)** | **No modelados ($0\%$)** — el `.blend` contiene únicamente los 46 objetos del frente social | Profundidad adicional de **$11,80\text{ m}$** que aloja Palier Privado, Toilette, Lavadero, Hall, Master Suite con Vestidor, Dormitorio 2, Baño 2 y Dormitorio 3 en Suite | 🔧 **Oportunidad de expansión 3D:** Con las coordenadas exactas extraídas en [`unidad_a_medicion_dxf.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_medicion_dxf.json), se puede extruir programáticamente el $100\%$ de la planta de la Unidad 10 A en Blender en menos de un minuto. |

---

## 7. Hoja de Ruta Recomendada para Producción Visual y Gemelo Digital 3D de la Unidad 10 A

Con este relevamiento completo y las herramientas ya instaladas en el proyecto, el flujo óptimo para producir los entregables de **Torre Edmon** (bajo el mandato de estética **Dreamina / Pinterest Luxury**, estación **Primavera permanente** y **Reels solo con música de fondo**) es el siguiente:

1. **Reconstrucción 3D Completa de los 13 Ambientes en Blender 4.2 LTS:**
   - Utilizar un script Python en Blender que lea directamente los polígonos de [`kury_clean.dxf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Archivos_CAD_DWG_DXF/kury_clean.dxf) (capas `A_Mampostería`, `E_Columnas H°A°`, `A_Carpinteria`, `c-PISOS`) y levante a **$2,80\text{ m}$** de altura libre los **13 ambientes completos** de la Unidad 10 A (incluyendo la Master Suite, el Vestidor, los 3 baños, el Palier Privado y la Parrilla del balcón).
2. **Vestimenta de Interiores (Staging Boutique) con Add-ons Instalados:**
   - **Texturas PBR Reales (`ambientcg_importer` + `polyhavenassets`):** Porcelanato rectificado $120 \times 60\text{ cm}$ en los $151,19\text{ m}^2$ de piso interior, deck/porcelanato antideslizante en los $33,82\text{ m}^2$ del balcón, cuarzo blanco veteado en la isla de cocina de $2,09\text{ m}$ y madera natural misionera en revestimientos.
   - **Mobiliario de Diseño (`blenderkit` + `sketchup_importer`):** Equipar el Estar de $10,14 \times 6,18\text{ m}$, la Master Suite de $6,24 \times 3,33\text{ m}$ y el Balcón con Parrilla respetando las posiciones exactas de [`unidad_a_equipamiento_bloques.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_equipamiento_bloques.json).
3. **Renderizado Fotorrealista y Tour Virtual 360° (`Pannellum 2.5.7`):**
   - Posicionar 5 cámaras equirrectangulares $360^\circ$ ($8192 \times 4096$) con `simple_camera_manager` a $+1,65\text{ m}$ sobre el nivel de piso del Piso 10 ($+36,08\text{ m}$):
     1. *Balcón Corrido y Parrilla* (mirando al Río Paraná y Encarnación).
     2. *Gran Estar-Comedor* ($10,14 \times 6,18\text{ m}$).
     3. *Cocina Integrada con Isla* ($3,39 \times 4,09\text{ m}$).
     4. *Master Suite + Vestidor + Baño con Hidromasaje* ($6,24 \times 3,33\text{ m}$).
     5. *Dormitorio 2 / Suite 3*.
   - Conectar los 5 panoramas en el visor web ya instalado en [`Recursos/08_Sitio_Web_Oficial/tour360/index.html`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/08_Sitio_Web_Oficial/tour360/index.html).
4. **Refinamiento Ultrarrealista (Acabado Dreamina / Pinterest) y Reels:**
   - **Prioridad 1 (Costo `$0.00`):** **Google GenAI** (`Imagen 3` / `Gemini Omni 1.1 Flash` / `Veo 2`).
   - **Prioridad 2 (Respaldo a 720p + Upscale local gratuito):** **FAL.AI** (`Flux Pro` / `Kling` / `MiniMax`) preservando la geometría exacta mediante pases Canny/Depth de Blender.
   - **Montaje de Reels (`Remotion` + `FFmpeg`):** Edición vertical $9:16$ únicamente con **música instrumental de fondo** (sin locución ni textos sobreimpresos).

---

## 8. Índice de Archivos Generados en el Relevamiento de la Unidad 10 A

Todos los activos técnicos, datasets JSON, scripts reproducibles y planos en alta resolución quedaron organizados en [`Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/):

* **Planos e Imágenes Técnicas (`img/`):**
  * [`plano_relevamiento_integral_10A.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/plano_relevamiento_integral_10A.png) — Plano maestro zonificado y acotado de los 13 ambientes de la Unidad 10 A.
  * [`dxf_unidad_A.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/dxf_unidad_A.png) — Render técnico vectorial limpio del CAD ejecutivo de la Unidad A.
  * [`dxf_planta_tipo_completa.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/dxf_planta_tipo_completa.png) — Render técnico vectorial de la Planta Tipo completa (Unidades A y B).
  * [`PLANTA_TIPO_OFICIAL_A05_full.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/PLANTA_TIPO_OFICIAL_A05_full.png) — Rasterización 300 DPI de la lámina oficial `A-05` (2025).
  * [`KURI_180220-p_TIPO_1_10_full.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/KURI_180220-p_TIPO_1_10_full.png) — Rasterización 300 DPI del plano de niveles Pisos 1° al 10° ($\text{NPT } +36,08\text{ m}$).
  * [`KURI_180220-Superficies_full.png`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/img/KURI_180220-Superficies_full.png) — Rasterización 300 DPI de la planilla municipal de superficies.
* **Datasets Estructurados (`data/`):**
  * [`unidad_a_medicion_dxf.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_medicion_dxf.json) — Cotas vectoriales y áreas de todos los polígonos cerrados de la Unidad A.
  * [`unidad_a_equipamiento_bloques.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/unidad_a_equipamiento_bloques.json) — Inventario y coordenadas de los 80 bloques de equipamiento, sanitarios, carpinterías, muebles y columnas de la Unidad A.
  * [`dxf_inventario.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/dxf_inventario.json) — Inventario general del archivo `kury_clean.dxf`.
  * [`pdf_textos.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/pdf_textos.json) — Textos y cotas extraídos de los 6 planos PDF originales.
  * [`osm_entorno.json`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/data/osm_entorno.json) — Relevamiento geodésico de calles y puntos de interés en un radio de $350\text{ m}$.
* **Scripts Forenses Reproducibles (`scripts/`):**
  * [`01_dxf_inventario.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/01_dxf_inventario.py) · [`02_pdf_textos.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/02_pdf_textos.py) · [`03_pdf_a_png.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/03_pdf_a_png.py) · [`04_dxf_unidad_a.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/04_dxf_unidad_a.py) · [`05_listar_poligonos_A.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/05_listar_poligonos_A.py) · [`06_render_unidad_a.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/06_render_unidad_a.py) · [`07_blender_inspeccion.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/07_blender_inspeccion.py) · [`08_osm_entorno.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/08_osm_entorno.py) · [`09_plano_acotado_10A.py`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Relevamiento_Unidad_10A/scripts/09_plano_acotado_10A.py).
