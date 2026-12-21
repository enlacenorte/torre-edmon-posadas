# 01. FUENTE CANÓNICA ARQUITECTÓNICA INTEGRAL — TORRE EDMON (EDICIÓN ARMONIZADA V108)

> **Nivel de Autoridad:** `P0_CANON_MAESTRO_INTEGRAL` (Armoniza la envolvente exterior congelada V107 con el juego ejecutivo definitivo de planos `1B`, `2B`, `3B`, `A-05`, `Carpinterías 01–04` y declara **OBSOLETOS** los anteproyectos preliminares de julio 2020 `Planta Baja.pdf` y `Planta Subsuelo.pdf`).
> **Fuente Geométrica Programática Única:** [`01_GEOMETRIA_MAESTRA_EDMON.json`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/CANON_DEFINITIVO/01_GEOMETRIA_MAESTRA_EDMON.json). Toda herramienta 3D (Three.js/Blender), prompt IA y validador **DEBE** leer las coordenadas desde este archivo único.

---

## 1. SISTEMA ÚNICO DE COORDENADAS GLOBALES (`X, Y, Z`)

Un único marco métrico `1:1` compartido por la envolvente exterior (`torre_edmon_cad_limpia.blend` / `exterior_v107.glb`) y **los 5 niveles interiores navegables** (`SS`, `PB`, `EP`, `P10`, `P14`), eliminando cualquier inversión espejo o desfasaje de ejes:

- **Eje `X` (Oeste → Este, ancho del fuste = `28,91 m`):**
  - `X = -11,50 .. 0,00 m`: Playa trasera cubierta de cocheras (Oeste / Retiro `5,18 m` hacia Ángel Acuña).
  - `X = 0,00 .. 14,455 m`: **Ala Oeste = Unidad B (`10B`)**. Fachada lateral real exterior en `X = 0,56 m`.
  - `X = 14,455 m`: **Eje de Simetría / Espina Central** (muro divisorio entre Unidades A y B).
  - `X = 14,455 .. 28,91 m`: **Ala Este = Unidad A (`10A`)**. Fachada lateral real exterior en `X = 28,35 m`.
  - `X = 28,91 .. 36,40 m`: Patio del Árbol Patrimonial Ybirá Pitá, pórtico peatonal `414`, rampas vehiculares y vereda.
  - `X = 36,40 .. 46,50 m`: **Calle Beato Roque González 414** (al Este / SE).
- **Eje `Y` (Sur → Norte, profundidad torre = `17,30 m`):**
  - `Y < 0,00 m`: **Edificio Lindero Sur (Parcela 17)** apoyado a tope en medianera `Y = 0,00 m` (altura real `10,15 m`).
  - `Y = 0,00 .. 14,24 m`: Cuerpo cerrado de la torre (Contrafrente Sur `Y = 0,00` → Frente Vidriado Social `Y = 14,24`).
  - `Y = 14,24 .. 17,30 m`: **Balcones en voladizo a `90,00°`** alineados a ras con las fachadas laterales (`X = 0,56` y `X = 28,35`, **CERO estructura envolviendo el ventanal lateral del living**) y **baranda 100% vidrio laminado puro transparente (`h = 1,00 m`, sin metal ni otro material)**.
  - `Y > 17,30 m`: Barranca frondosa, Av. Costanera y **Río Paraná** (al Norte / NE).
- **Eje `Z` (Cotas `NPT` reales):**
  - **Subsuelo (`SS`):** `NPT -2,80 m` (`22` cocheras `a1..a22`, plano ejecutivo `1B`).
  - **Planta Baja (`PB`):** `NPT ±0,00 m` (`17` cocheras `b1..b17` + Hall doble altura `5,23 m`, plano ejecutivo `2B` + `01 Carpintería`).
  - **Entrepiso (`EP`):** `NPT +2,80 m` (`16` cocheras `c1..c16` + Gym/Bauleras, plano ejecutivo `3B` + `02 Carpintería`).
  - **Pisos Tipo (`P1..P13`, referencia `P10`):** losa `P1` en `+5,62 m`, paso `3,06 m` (`P10` = `+33,16 m`), altura libre interior `2,70 m` (`A-05` + `03 Carpintería`).
  - **Terraza / Rooftop (`P14`):** `NPT +47,00 m` (piscina en "T" `25 m`, pérgola `57` lamas, Gym, SUM, `04 Carpintería`).
- **Conversión exacta a Three.js (`Y-up` / glTF):** `three_x = X`, `three_y = Z_local`, `three_z = -Y`.

---

## 2. ORIENTACIÓN REAL DE FACHADA CALLE BEATO ROQUE GONZÁLEZ 414 (3 PORTONES)

Observando desde **Calle Beato Roque González (`X = +42 m`) mirando hacia el edificio (`-X`, Oeste)**:
1. **EXTREMO IZQUIERDO (Sur, `Y = 0,00 .. 3,45 m`, pegado a medianera Edificio Lindero Sur):**
   - **Portón Vehicular #1 (`INGRESO VEHICULAR +2,80`)**: rampa ascendente al **Entrepiso (`EP +2,80`, 16 cocheras `c1..c16`)**.
2. **CENTRO-IZQUIERDA (`Y = 3,45 .. 11,20 m`):**
   - Frente vidriado + **Árbol Patrimonial Ybirá Pitá** + acceso peatonal (`NP -0,07 → NP ±0,00`).
3. **CENTRO-DERECHA (`Y = 11,20 .. 16,40 m`):**
   - **Pórtico `414`** + escalinata de 7 escalones + ingreso al **Hal de Acceso doble altura (`5,23 m`)**.
4. **EXTREMO DERECHO (Norte, `Y = 16,68 .. 24,10 m`, los 2 portones vehiculares conjuntos):**
   - **Portón Vehicular #2 (`Y = 16,68 .. 20,15 m`)**: ingreso directo a nivel a las **17 cocheras de Planta Baja (`b1..b17`, `NP ±0,00`)**.
   - **Portón Vehicular #3 (`Y = 20,45 .. 23,90 m`, borde Norte)**: rampa descendente hacia las **22 cocheras del Subsuelo (`a1..a22`, `NP -2,80`)** junto a la Cabina Trafo.

> **Total oficial de cocheras verificadas:** `22 (SS) + 17 (PB) + 16 (EP) = 55 cocheras`.

---

## 3. PLOMO VERTICAL INQUEBRANTABLE DE LOS 4 NÚCLEOS (SS · PB · EP · P10 · P14)

| Núcleo | `X` (m) | `Y` (m) | Apertura `SS (-2,80)` | Apertura `PB (±0,00)` | Apertura `EP (+2,80)` | Apertura `P10 (10A+10B)` | Estado `P14` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ascensor Principal A** (Eje `C`, Unidad A) | `19,65 .. 21,60` | `8,20 .. 10,47` | Oeste (`-X`) a Hall `20 m²` | Oeste (`-X`) a Hal de Acceso | Oeste (`-X`) a Hall EP | **Este (`+X`) directo a Hall Privado 10A (`1,91 m`)** | Caja ciega (remate técnico) |
| **Ascensor Principal B** (Eje `F`, Unidad B) | `7,31 .. 9,26` | `8,20 .. 10,47` | Este (`+X`) a Hall `20 m²` | Este (`+X`) a Hal de Acceso | Este (`+X`) a Hall EP | **Oeste (`-X`) directo a Hall Privado 10B (`1,88 m`)** | Caja ciega (remate técnico) |
| **Escalera Presurizada** (`4,15 × 2,66 m`) | `14,80 .. 18,95` | `4,55 .. 7,21` | Hall Servicio SS | Hall Técnico PB | Hall EP | Palier Técnico Común (`10A ↔ 10B`) | **Acceso directo a Terraza P14** |
| **Ascensor de Servicio** (`1,90 × 2,21 m`) | `10,85 .. 12,75` | `4,85 .. 7,06` | Hall Servicio SS | Hall Servicio PB | Hall Servicio EP | Palier Técnico Común (`10A ↔ 10B`) | **Único ascensor que abre a Terraza P14** |

---

## 4. ARMONIZACIÓN INTERIOR ↔ EXTERIOR DE PLANTA TIPO PISO 10 (`10A` + `10B` + SERVICIO)

### A) Las 5 Columnas de Aberturas Laterales (Idénticas en `X = 0,56` Unidad B y `X = 28,35` Unidad A)
1. **Baño Master (`Y = 0,98 .. 1,78 m`):** `V 1` (`0,80 × 1,30 m`, antepecho `1,03 m`).
2. **Master Suite (`Y = 3,06 .. 5,03 m`):** `V 2` (`2,05 × 2,44 m`, unificada 100% entre `03 Carpintería` y malla exterior 3D).
3. **Baño Secundario (`Y = 5,90 .. 6,70 m`):** `V 1` (`0,80 × 1,30 m`, antepecho `1,03 m`).
4. **Dormitorio 2 (`Y = 7,20 .. 9,27 m`):** `V 2` (`2,07 × 2,44 m`).
5. **Living / Estar (`Y = 10,77 .. 14,04 m`):** `PV 1` (`3,27 × 2,40 m`, **100% despejado al exterior, CERO continuación lateral de balcón**).

### B) Candados Funcionales y Circulación Piso 10 (`10A` y espejo `10B`)
- **Gran Ambiente Social (`13,60 m` frente):** Living (`4,05 m` prof.) + Comedor (`6,18 m` prof.) + Cocina integrada (`3,53 × 4,09 m`), 100% abierto sin tabiques.
- **Cocina 100% transitable:**
  - **Alacenas superiores de pared a pared** (`Y = 10,20 .. 14,15 m`) sobre el muro medianero central con **extractor integrado y disimulado** al ras sobre el anafe.
  - **Heladera doble puerta Inox (`HE`) + Columna de Hornos** visibles en el nicho interior (`Y = 9,75 .. 10,60 m`).
  - **Isla / Península desayunadora Calacatta (`2,38 × 0,90 m`)** con **4 butacas cómodas** (`0,58 m` entre ejes), tapa lisa sin anafe.
  - **PASO LIBRE OBLIGATORIO `>= 1,28 m`** (`Y = 12,96 .. 14,24 m`) entre la punta Norte de la isla y el frente vidriado para circular sin obstáculos entre Comedor, Cocina y puerta-ventana `PV 4 (1,35 × 2,40 m)` hacia la Parrilla.
- **Accesos, Baño Social (Toilette) y Pasillo Distribuidor:**
  - Ascensor Principal abre directo al **Hall Privado (`1,91 m`)** abierto hacia Comedor/Living y con puerta `P 2` al **Pasillo Distribuidor de `7,75 m`**.
  - **Toilette Social (`1,60 × 1,12 m`)** pegado al ascensor con puerta `P 4 (0,75 × 2,20 m)` abriendo hacia el sector social/comedor.
  - **Cruce `10A ↔ 10B`:** Cocina → Lavadero (`2,64 × 1,99 m`) → puerta `P 1` al **Palier Técnico Común** (Escalera Presurizada + Ascensor de Servicio + Balcón Técnico VRV `6,08 m`) → Lavadero espejo → Cocina de la otra unidad.
- **Balcón (`12,24 × 2,78 m` por unidad):** esquina recta a `90°` a ras del edificio (`X = 0,56` y `X = 28,35`), **baranda 100% vidrio puro sin metal**, **Parrilla** (`2,09 × 0,68 m`) + **Mesadita exterior con bacha de lavado y grifería** (`1,45 × 0,62 m`) + barra exterior con 2 banquetas.
