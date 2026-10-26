---
title: "Dossier Maestro — Torre Edmond"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesión 2026-10-20)"
version: "1.0.0"
updated: "2026-10-20"
tags:
  - dossier
  - torre-edmond
  - arquitectura
  - metricas
  - continuidad
---

> 📌 **Documento maestro de continuidad.** Espejo de `D:\Proyecto Deepseek Torre Edmon\DOSSIER_TORRE_EDMOND.md`.
> Si hay divergencia entre ambos, prevalece el del proyecto: se edita allí primero y se replica acá.

# DOSSIER MAESTRO — TORRE EDMOND

**Documento único de continuidad.** Todo lo relevado, verificado y corregido al **20/10/2026**.
Si retomás el proyecto más adelante, alcanza con leer este archivo.

| | |
|---|---|
| **Proyecto** | Torre Edmond / Torre Edmon / Torre Costa Posadas / Edificio Kuri |
| **Vehículo** | Fideicomiso Costa Posadas |
| **Ubicación** | Fin de calle Roque González, barranca de la Costanera, Posadas, Misiones |
| **Estado de obra** | Fundaciones / bases (según brief) — la memoria interna dice "edificación activa" |
| **Foco** | Departamento A, piso 10 — área social integrada |
| **Versión del dossier** | 1.0 — 20/10/2026 |
| **Carpeta de trabajo** | `D:\Proyecto Deepseek Torre Edmon` |
| **Memoria del ecosistema** | Bóveda Obsidian: `D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana` |

---

## 0. CÓMO RETOMAR (leer primero)

1. **No abrir** `costa_posadas_base.blend` (1.918 MB, 183.774 objetos). No entra en esta máquina. Ver §10.
2. El punto de partida digital es **`edificio_edmond_cad_exacto.blend` (935 KB)**, en `Edificio Edmond\` de la bóveda.
3. La geometría de referencia está en **`kury_clean.dxf`**, que **sí es válido** y está **en metros** (§6.1).
4. La escala es **13,62 m de ancho de unidad** (§3.1). Cualquier modelo con 14,00 m está mal.
5. Las superficies oficiales están en **`KURI_180220-Superficies.pdf`** (§3.3).

---

## 1. IDENTIDAD DEL PROYECTO

### 1.1 Nombres — todos son el mismo edificio

| Nombre | Dónde aparece |
|---|---|
| **Torre Edmon** | brief comercial (`Datos.txt`) |
| **Torre Edmond / Edificio Edmond** | ficha interna, bóveda, carpeta de trabajo |
| **Torre Costa Posadas** | fideicomiso, campaña |
| **Edificio Kuri / Curi** | planos, legajo municipal, nombre coloquial del desarrollador |

Sinónimos confirmados; no son proyectos distintos. *(Desambiguación: no confundir con el histórico Edificio Altagracia de la familia Kuri.)*

### 1.2 Actores

| Rol | Actor |
|---|---|
| Desarrollador / fiduciario | Fideicomiso Costa Posadas |
| Fiduciario administrador | Rubén Mario Carreño (Mat. 141 / 144) |
| Comercialización exclusiva | Inmobiliaria Río Paraná — `inmobiliariarp@gmail.com` — Jujuy 2255 PB, Posadas |
| Proyecto y dirección de obra | Estudio Steyer Arquitectura |
| Modalidad | Construcción al costo, cuotas ajustadas por índice CAC |

### 1.3 Ubicación y entorno

- **Dirección:** fin de **calle Roque González**, en el remate sobre la barranca de la Costanera de Posadas.
  *(La `Doble Auditoría` menciona "Coronel López N° 2146 esquina Roque González". El brief decía "Av. Roque Pérez": **dato erróneo**.)*
- **Coordenadas:** `-27.35351, -55.8940528`
- **Frente:** Paseo de la Costanera, Río Paraná y skyline de Encarnación del otro lado.
- **Lateral noroeste (Unidad A):** calle Roque González y **Anfiteatro Manuel Antonio Ramírez**.
  El anfiteatro está **enfrente del acceso**: **nunca se lo ve de frente desde el balcón**, sólo asomándose al borde lateral o por ventanas de esa fachada.
- **Lateral sureste (Unidad B):** barranca natural parquizada con senderos.
- **Topografía:** implantado sobre la barranca; el paseo costero inferior casi no se percibe salvo mirando hacia abajo desde la baranda.

---

## 2. PROGRAMA ARQUITECTÓNICO

### 2.1 Volumetría

| Nivel | Uso |
|---|---|
| Subsuelo (N.P.T. −2,70) | Cocheras (14 plazas + sala de máquinas cisterna) |
| Planta Baja (N.P.T. ±0,00) | Acceso peatonal y vehicular de jerarquía + 16 cocheras (`1B`) |
| Entrepiso (N.P.T. +2,80 m en `3A` / +6,08 m en `Planta SUM`) | 16 cocheras (`c1`–`c16`) + bauleras al Este + Gym y Salón Social al Oeste (en anteproyecto 2020: `PLANTA S.U.M` de 366,73 m²) |
| Pisos 1–10 | Planta tipo A — **165,63 m²** cubiertos + 32,66 m² balcón (**198,29 m²** en planilla; **218,00 m²** comerciales Unidad A) |
| Pisos 11–13 | Planta tipo B — **173,33 m²** cubiertos + 35,18 m² balcón (**208,96 m²** en planilla) |
| Rooftop / Piso 14 (N.P.T. +47,00 m / `Z_SKP = 62,37 m`) | **412,26 m² útiles** (`G4`): Piscina panorámica en "T" de **25,00 m** (49,75 m² espejo neto), 2 islas de Solárium (8 reposeras), Galería bajo pérgola casetonada (99,23 m², 2 comedores ext.), Pabellón Oeste **Gym** (56,07 m²), Núcleo Central con sanitarios/office (63,88 m²) y Pabellón Este **Quincho/SUM** (44,17 m²) + Sala de Máquinas (`Z_SKP = 71,35 m`). Ver [`RELEVAMIENTO_TERRAZA_Y_AMENITIES_TORRE_EDMON.md`](file:///c:/Proyecto%20Antigravity%20Edmon/RELEVAMIENTO_TERRAZA_Y_AMENITIES_TORRE_EDMON.md). |

**Total: 13 pisos residenciales.** Altura libre de piso a techo: **2,60 m**.

### 2.2 Unidades

- **Dos semipisos en espejo por piso** (A y B), simetría bilateral respecto del muro medianero central.
- **Unidad A:** lateral noroeste, hacia Roque González y el anfiteatro.
- **Unidad B:** lateral sureste, hacia la barranca interna.
- Programa: 3 dormitorios (1 en suite) + 2 baños + toilette + lavadero + cocina abierta + comedor + estar + balcón corrido con parrilla individual.

### 2.3 Circulaciones verticales — **sin palieres principales**

- **2 ascensores privados** con desembarque **directo al interior** de cada unidad (A y B). No hay palier común ni compartido.
- **1 ascensor de servicio** junto a la escalera de escape presurizada.
- **Núcleo posterior común:** escalera de servicio, ascensor de servicio y depósito de residuos / balcón técnico.
- **Acceso de servicio** independiente desde el palier técnico posterior hacia el lavadero de cada unidad.

> Esto es una seña de identidad del proyecto: **no inventar palieres**. Cualquier render que muestre un hall común está mal.

---

## 3. MÉTRICAS

### 3.1 Geometría medida sobre el CAD *(confianza ALTA — medición propia)*

| Elemento | Valor |
|---|---:|
| Fachada oeste (cara interior) | `x = 3908,38` |
| Medianera (cara) | `x = 3922,00` |
| **Ancho de la unidad** | **13,62 m** |
| **Frente vidriado** | **11,43 m** |
| **Borde de balcón** | **11,75 m** |
| Profundidad de balcón | 2,37 – 2,99 m |
| Fondo interior | 14,77 m |
| Cota total del piso | 29,305 × 29,27 m |
| Cota explícita en zona social | 10,142 m |

**Controles que cierran:**
- 13,62 + 2,06 (medianera con las dos parrillas) + 13,62 = **29,30 m** = cota total del piso.
- 13,62 × 14,77 = 201 m² brutos → ≈ **166 m²** cubiertos ≈ **165,63 m²** oficiales.
- 35,18 m² de balcón ÷ 11,75 m de frente = **2,99 m** de profundidad.

### 3.2 Superficies oficiales *(confianza ALTA — planilla del estudio)*

Lámina `KURI_180220-Superficies.pdf` — "Superficies: 1, 1-10, 11-13":

| Tipología | Cubierta | Balcón / terraza | Total | Proyección |
|---|---:|---:|---:|---:|
| **`PLANTA S.U.M` (columna izq.)** | **98,87 m²** (`48 SALON`) + **96,24 m²** (Salón Oeste) + **34,64 m²** (`49 BAÑOS`+`50 OFFICE`) + **54,07 m²** (Hall) | **82,91 m²** (Galería Norte $23,84\times 3,36\text{ m}$) | **366,73 m²** | — |
| **Pisos 1–10** | **165,63 m²** | 32,66 m² | ~198,29 m² | 27,68 · 11,40 m² |
| **Pisos 11–13** | **173,33 m²** | 35,18 m² | **208,96 m²** | 27,65 m² |

Verificado por recálculo de polígonos del PDF: la unidad 11–13 mide 173,3 m² con la escala calibrada
contra la propia cifra (1 m ≈ 336 unidades PDF). **La planilla es coherente consigo misma.**

> **Resolución definitiva (25/10/2026):** La primera columna de `KURI_180220-Superficies.pdf` lleva al pie el rótulo explícito **`PLANTA S.U.M`** y concuerda 1:1 con [`Planta SUM.pdf`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/02_Planos_y_Relevamiento_CAD/Planos_Arquitectura_General_PDF/Planta%20SUM.pdf) ($\text{NPT } +6,08\text{ m}$). En el legajo ejecutivo `3A` (`2023/2025`, $\text{NP } +2,80\text{ m}$), el ala Este de ese nivel pasó a alojar 16 cocheras (`c1`–`c16`) + bauleras, mientras que los amenities principales (Piscina en "T" de 25 m, Solárium, Pérgola, Gym y Quincho climatizado) se consolidaron en la **Azotea / Piso 14** (`G234[0-terraza]` en `Costa Posadas-Modelo 3D.skp`). Ver [`RELEVAMIENTO_TERRAZA_Y_AMENITIES_TORRE_EDMON.md`](file:///c:/Proyecto%20Antigravity%20Edmon/RELEVAMIENTO_TERRAZA_Y_AMENITIES_TORRE_EDMON.md).

#### Superficie comercial — dato del desarrollador *(confianza ALTA)*

El **folleto oficial**, página 7 "PLANTA TIPO — Unidades Funcionales", declara textualmente:

> **Unidad A — 218,00 m² propios**
> **Unidad B — 217,00 m² propios**

Y en características: *"Acceso privado por ascensor · Vista al Río Paraná · Tres dormitorios en suite ·
Parrilla · Balcón"*.

**Estas son las superficies comerciales del proyecto**, y son las que usan el brief (217–218 m²) y la
estrategia de marketing de la bóveda (217 y 218 m²). La unidad A es 1 m² mayor que la B, lo que es
coherente con que su tercer dormitorio sea más ancho (3,97 m vs 3,00 m).

**Reconciliación con la planilla técnica:**

| Concepto | Valor |
|---|---:|
| Cubierta + semicubierta (planilla del estudio) | **208,96 m²** |
| Superficie propia declarada (folleto) | **218,00 m² (A) · 217,00 m² (B)** |
| Diferencia | **≈ 9 m²** |

> La diferencia de ~9 m² coincide con la **proporción de áreas comunes de servicio** (palier técnico,
> escalera, ascensor de servicio, balcón técnico/depósito de residuos). La hipótesis de trabajo es:
> **217/218 m² = superficie propia + proporción de comunes de servicio**, mientras que la planilla
> mide sólo cubierta + semicubierta.
>
> **Pendiente de confirmar** con la **memoria descriptiva / planilla de prehorizontalidad**, que es el
> documento legal que desglosa superficie propia y proporción de comunes. Es el único que cierra el tema.

> ⚠️ **No usar 165,63 ni 173,33 m² como superficie de la unidad.** Esos son valores de *cubierta* de la
> planilla técnica. La superficie de la unidad es **217–218 m²**.

### 3.3 Cotas de ambientes *(confianza BAJA — ver §3.4: sólo dos están respaldadas por el CAD)*

| Ambiente | Cotas declaradas | Superficie |
|---|---|---:|
| Living / Estar | 5,40 × 6,18 m | ~33,37 m² |
| Comedor | 4,90 × 5,40 m | ~26,46 m² |
| Cocina | 3,70 × 4,20 m | ~15,54 m² |
| Master Suite | 6,24 × 3,33 m | ~20,78 m² |
| Baño suite | 4,17 × 1,40 m | ~5,84 m² |
| Dormitorio 2 | 4,98 × 3,21 m | ~15,99 m² |
| Dormitorio 3 (A / B) | 3,97 × 2,48 / 3,00 × 2,48 m | 9,85 / 7,44 m² |
| Baño secundario | 4,17 × 1,40 m | ~5,84 m² |
| Hall distribuidor | 3,24 × 2,45 m | ~7,94 m² |
| Toilette | 1,60 × 1,16 (A) / 1,66 × 1,16 (B) | ~1,86 m² |
| Lavadero | 2,64 × 1,90 (A) / 2,64 × 1,56 (B) | ~4,50 m² |
| Palier técnico | 1,84 × 3,33 m | — |
| Balcón técnico | 6,08 × 2,69 y 5,88 × 1,10 m | — |
| Parrilla (nicho) | 1,80 × 2,15 m | — |
| Barra exterior | 1,40 × 0,60 m | — |

> Las tres primeras filas (living, comedor, cocina) suman 75,37 m², pero **el ancho de unidad medido
> es 13,62 m**, no 14,00. Hay que revalidar estas cotas una por una contra el DXF antes de modelar.
> Las de servicio y suite son plausibles y no entran en conflicto con la medición global.

### 3.4 Auditoría de cotas del CAD *(20/10/2026 — resultado)*

El DWG contiene **131 cotas**, pero la planta está dibujada **dos veces** (dos copias a ~3.917 m de
distancia), así que casi todas aparecen duplicadas. La capa **`Cotas`** —las cotas propias del
proyectista para la Unidad A— tiene **sólo nueve valores**:

| Cota | Interpretación |
|---|---|
| **2,781 m** | **Fondo de balcón** (línea `x = 3912,54`, `y 341,20 → 343,99`) |
| **3,328 m** | Ancho de un ambiente del sector izquierdo |
| 3,217 m | Ambiente del sector izquierdo |
| 4,041 · 4,115 · 4,134 m | Anchos de los ambientes del sector izquierdo |
| 1,804 m | Paso / abertura |
| 0,568 · 0,617 m | Elementos menores |

**Resultado:** de todas las cotas de la tabla §3.3, **sólo `3,33` y `2,78` están respaldadas por el CAD**.
Las demás —`6,24` · `4,98` · `3,97` · `5,40` · `6,18` · `4,90` · `3,70` · `4,20`— **no figuran como cotas
en el plano**: son estimaciones de una sesión anterior, no mediciones.

**Corolarios:**
- El **balcón tiene 2,78 m de fondo confirmados** (la cifra original del prompt era correcta;
  los 2,80 del Grounding y los 2,37 que medí al filo de losa quedan descartados).
- **No existe ninguna cota de 14,00 m** en el plano. La mayor es **13,945 m**, que probablemente mida
  entre ejes o corresponda a la otra unidad. El frente social de 14,00 m queda **definitivamente
  descartado**.
- El ancho medido entre caras (13,62 m) y la cota de 13,945 m difieren un **2,3%**: es la diferencia
  entre medir entre caras de muro o entre ejes. **Usar 13,62 m para el interior y 13,95 m para el módulo.**

> **Conclusión de la Etapa 1:** la tabla de ambientes del `Grounding_RAG` **no es una fuente confiable**.
> Sólo los valores globales (ancho, fondo de balcón) están verificados. Para modelar hay que **medir
> cada ambiente en el CAD**, no tomar la tabla.

### 3.5 Vanos y estructura

- **3 vanos** separados por 2 mochetas de H°A° de **0,25 × 0,80 m**.
- Posiciones declaradas: `X = −8,725` y `X = −3,825` *(a revalidar: presuponen un eje de 14 m)*.
- Capa `CYPE` en el DWG indica cálculo estructural; no se relevó su contenido.

---

## 4. INVENTARIO DE FUENTES

### 4.1 Capa 1 — Archivos de trabajo
`C:\Users\Administrator\Desktop\animacion edificio\Antigravity`

| Archivo | Tamaño | Rol | Estado |
|---|---:|---|---|
| `costa_posadas_base.blend` | 1.918 MB | Escena completa | ⛔ **Prohibido cargar** |
| `Costa Posadas-Modelo 3D.skp` | 63,0 MB | Modelo 3D **SketchUp 2023** | ⚠️ por colecciones |
| `kury_clean.dxf` | 18,6 MB | Plano **en metros**, 73 capas | ✅ **Válido** |
| `PLANTA TIPO KURY.dwg` | 4,1 MB | CAD A-04, 126 cotas | ✅ Fuente CAD |
| `kury_input.dwg` | 4,1 MB | **Duplicado exacto** (MD5 `5235E960…`) | ➖ Redundante |
| `333.jfif` | 2,2 MB | Planta tipo renderizada | ✅ Referencia |
| `Datos.txt` | 5,2 KB | Brief (rev. 20/10/2026 11:05) | ✅ Vigente |
| `RAG_Departamento_A…Dreamina.md` | 19,5 KB | Especificación de fidelidad (802 líneas) | ✅ Vigente |
| `sketchup_importer-0.27` | 54 MB | Importador SKP + DLLs | ➖ No registrado en Blender |

**SketchUp:** un solo documento, **SketchUp 2023** (`{23.0.419}`). Tres copias idénticas
(Antigravity, `Downloads`, `D:\Usuario_Administrator\Downloads`) y una **recuperación truncada** de 17,8 MB
en `D:\Recuperados_PhotoRec.1172`. **No existen `.skb`.**

### 4.2 Capa 2 — Carpeta madre
`C:\Users\Administrator\Desktop\animacion edificio`

| Archivo | Contenido |
|---|---|
| `PLANTA TIPO.pdf` | Hoja **A-05**, **1:100**, 2025-11-21, "PLANTA TIPO 2DA A 12AVA", **vectorial** |
| `Prompt explicacion del proyecto y modelado.txt` | Brief completo + rol del asistente |
| `Prompt animacion interiores clips 6 segundos.txt` | Guion de 6 clips FPV (**medidas: usar con cautela**) |
| `Imagenes\` (23) | Renders propios y Gemini/Dreamina, planos PNG |
| `Logos\` (12) | Edmon, Costa Posadas, Río Paraná |
| `Videos\` (6) | **Dron de la Costanera y el Anfiteatro**, clips generados |

### 4.3 Capa 3 — Bóveda Obsidian *(memoria del ecosistema)*
`D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana`

| Carpeta | Contenido clave |
|---|---|
| `00 - Dashboard\🧠 Memoria IA.md` | Registro canónico de hechos y decisiones |
| `Edificio Edmond\` (37) | **`edificio_edmond_cad_exacto.blend` (935 KB)** · `geometria_cad_unidad_a.json` (1.193 segmentos) · `planta_tipo_grounding.json` · `Grounding_RAG…md` · `Doble_Auditoria…md` · renders y pases depth |
| `Fideicomiso Kuri\` | **`p BAJA`**, **`p SUB`**, **`p TIPO 1 10`**, **`p TIPO 11 13`**, **`p Superficies`** · estudio de fundaciones · geotécnico · **Acta notarial 25/09/2018** |
| `01 - Proyectos\Estandares y Guias\` | Gobernanza: `Normas Operativas y Confinamiento`, `Normas de Recursos de Hardware` |

### 4.4 Capa 4 — Fideicomiso / obra
`C:\Users\Administrator\Desktop\Fideicomiso Torre Costa Posadas`

| Carpeta | Contenido |
|---|---|
| Raíz | `FOLLETO TORRE EDMON-2.pdf` (13 MB) · `FOLLETO-2 (1).pdf` (14,7 MB) · DDJJ de fideicomiso |
| `COSTA POSADAS FUNDACION\` | `general.pdf`, `total.pdf` y **`Cocheras definitivo\`**: 6 planos (subsuelo, PB y entrepiso, con y sin coches) |
| `Kuri\` | **Renders oficiales 8K**: `EXT-OP02 A/D/F/H/J`, `INT- C`, `INT- E` |

### 4.5 Capa 5 — Proyecto digital
`D:\Proyecto Deepseek Torre Edmon`

| Archivo | Rol |
|---|---|
| `DOSSIER_TORRE_EDMOND.md` | **Este documento** |
| `AGENTS.md` | Reglas de operación (R0–R11) |
| `relevamiento\RELEVAMIENTO.md` | Relevamiento técnico completo con método |
| `sistema\TELEMETRIA.md` + `telemetria.json` | Medición del hardware |
| `herramientas\` | 5 scripts de análisis sin dependencias externas |
| `relevamiento\*.png` | Planos y lámina de superficies anotada |

---

## 5. LÍNEA DE TIEMPO DOCUMENTAL

| Fecha | Documento | Qué aporta |
|---|---|---|
| **25/09/2018** | Acta notarial de acuerdo con vecinos (calle Rocha, altura máxima) | Condicionante de altura. Escaneada con OCR. **6 años previa a los planos.** |
| **03/11/2023** | DWG **A-04** "PLANTA TIPO 2do AL 13avo PISO", 1:150 | 126 cotas en metros, 73 capas, instalaciones y CYPE |
| **21/11/2025** | PDF **A-05** "PLANTA TIPO 2DA A 12AVA", 1:100 | Versión vigente del plano tipo chico |
| **2025–2026** | `p BAJA`, `p SUB`, `p TIPO 1 10`, `p TIPO 11 13`, `p Superficies` | Planos por nivel + superficies oficiales |
| **18/09/2026** | Sesión previa: Grounding RAG, auditoría, modelo CAD-exacto, renders | Modelo métrico y 3D |
| **20/10/2026** | **Este dossier** | Consolidación, correcciones y estado |

> El progreso de la documentación (2018 → 2023 → 2025) explica las inconsistencias: los documentos
> describen **etapas distintas del mismo proyecto**.

---

## 6. CORRECCIONES REGISTRADAS

### 6.1 El DXF **no** estaba corrupto
Un análisis previo lo declaró inválido porque el *bounding box* de todas las capas daba una franja de
10,6:1. La causa eran **entidades sueltas a x ≈ 8900**. La planta real vive en **x 3898–3937, y 337–360**,
está **en metros** y renderiza correctamente. **El DXF es fuente geométrica válida.**

### 6.2 El frente social es 13,62 m, no 14,00 m
El `Grounding_RAG` y la `Memoria IA` registraban **14,00 m lineales**. La medición del CAD da **13,62 m**
de ancho y **11,43 m** de vidriado. El dato anterior de la `Doble Auditoría` (**13,60 m**) era correcto;
la "corrección" a 14,00 m lo empeoró (probablemente incluyó la medianera).
**El balcón tampoco es 14,00 × 2,80**, sino ≈ **11,75 × 2,37–2,99** (**33–35 m²**), coherente con los
35,18 m² oficiales.

### 6.3 Las superficies cambiaron
| | Antes | Ahora (oficial) |
|---|---|---|
| Cubierta tipo 1–10 | ~156 m² | **165,63 m²** |
| Total con balcón | ~190 m² | **~198 m²** |
| Tipo 11–13 | — | **208,96 m²** |

### 6.4 Los "niveles tipo" no eran una contradicción: son tres tipologías
- **13** → total de pisos residenciales.
- **12** → el DWG A-04 abarca 2° a 13° (incluye ambos tipos).
- **11** → el PDF A-05 documenta sólo el tipo chico.
- **Pisos 11–13 son otra planta, más grande, con terraza proyectada.** Existen dos plantas tipo distintas
  (`TIPO 1 10` y `TIPO 11 13`).

### 6.5 El "estar de 10,14 m²" era una longitud
El guion de video decía "10,14 sqm". En el CAD existe una cota de **10,142 m** en la zona social.
Era una **longitud leída como superficie**. Las medidas de los prompts de video **no son confiables**.

### 6.6 La calle es Roque González
El brief decía "Av. Roque Pérez". Planos, memoria y domicilio legal dicen **Roque González**.

---

## 7. PREGUNTAS ABIERTAS

| # | Pregunta | Cómo se cierra |
|---|---|---|
| 1 | ¿Las cotas de living/comedor/cocina del Grounding son correctas? | ✅ **Resuelto: no.** De la tabla, sólo `3,33` y `2,78` figuran como cotas en el CAD; el resto son estimaciones. Hay que medir ambiente por ambiente (§3.4) |
| 2 | ¿Profundidad real de balcón: 2,37 / 2,80 / 2,99 m? | ✅ **Resuelto: 2,781 m** — cota explícita de la capa `Cotas` (§3.4) |
| 3 | ¿Qué dice el Acta de 2018 sobre altura máxima? | OCR limpio del documento |
| 4 | Altura libre real y espesor de losa | Cortes del A-04 / pedir al estudio |
| 5 | ¿El `cad_exacto.blend` usó 13,62 m o 14,00 m? | Abrirlo y medir |
| 6 | ¿Los 217/218 m² propios incluyen la proporción de comunes de servicio? | **Memoria descriptiva / planilla de prehorizontalidad** (§3.2) |
| 7 | Norte geográfico en el plano | Deducido de la memoria; falta el símbolo |
| 8 | Contenido de la capa `CYPE` (estructura) | Exportar del DWG |

---

## 8. ESTADO DEL PROYECTO DIGITAL

### 8.1 Lo que ya existe
- ✅ Geometría CAD en metros, verificada (DXF).
- ✅ Superficies oficiales por tipología.
- ✅ Modelo 3D del edificio completo (SKP 2023 → blend), **no operable en esta máquina**.
- ✅ Escena CAD-exacta de la Unidad A (**935 KB**), operable.
- ✅ Modelo métrico documentado (`planta_tipo_grounding.json`).
- ✅ Renders previos y pases de profundidad para ControlNet.
- ✅ Dirección de arte definida (warm minimalism, golden hour, calacatta, roble, herrería negra).

### 8.2 Lo que falta
- ❌ Modelo 3D del **área social** con la escala corregida (13,62 m).
- ❌ Cortes y alturas verificadas.
- ❌ Materiales PBR aplicados y validados.
- ❌ Iluminación fotográfica (golden hour).
- ❌ Render final y animación.

---

## 9. PRÓXIMOS PASOS

### Etapa 1 — Cerrar la verdad geométrica *(liviano, sin Blender)*
1. Medir en el DXF cada ambiente del §3.3 y corregir el `Grounding_RAG`.
2. Definir criterio de profundidad de balcón.
3. OCR del Acta de 2018.

### Etapa 2 — Auditar el modelo existente *(requiere ≥3 GB de RAM libre)*
4. Abrir `edificio_edmond_cad_exacto.blend`, medir, comparar con el CAD.
5. Corregir a 13,62 m si hace falta.

### Etapa 3 — Completar la escena
6. Importar del `.skp` **sólo** colecciones de mobiliario (una por vez), previa activación de `sketchup_importer`.
7. Reutilizar los 152 materiales del blend crudo **por nombre**, sin cargar la escena.

### Etapa 4 — Imagen
8. Look-dev en **EEVEE Next 1280×720**.
9. Render final **1920×1080** Cycles CPU, 3 hilos, 128–256 muestras + denoise.
10. Animación por clips de 6 s a 1280×720.

---

## 10. REGLAS DE OPERACIÓN DE ESTA MÁQUINA

**Hardware:** i5-6400 (4/4) · **7,70 GB RAM** · Intel HD 530 (sin GPU dedicada) · C: con 4,4 GB libres · D: con 1,6 TB.

**Reglas duras** (detalle en `AGENTS.md`, R0–R11):

1. **Una sola instancia de Blender.** Prohibido abrir un segundo proceso.
2. **> 500 MB: prohibido cargar.** 250–500 MB: sólo metadatos.
3. **El `.blend` de 1,9 GB no se abre nunca.**
4. **≤ 15.000 objetos, ≤ 2,5 GB, texturas ≤ 2K.**
5. **Una tarea pesada por vez**, máximo 1 job en segundo plano.
6. **Medir RAM antes**: < 1,5 GB libre → abortar; < 2 GB → sólo tareas livianas.
7. **Render**: 1280×720 EEVEE para iterar; 1920×1080 Cycles CPU 3 hilos para final. **Prohibido 4K/8K.**
8. **Herramientas livianas primero**: texto → parser → importación parcial → importación completa.
9. **La bóveda es memoria obligatoria**: leer antes, escribir siempre, con etiquetas de proveniencia.

*Origen: el sistema se colgó y reinició el 20/10/2026 por abrir un segundo Blender con el `.blend` de 1,9 GB.
Ver `sistema/TELEMETRIA.md`.*

---

## 11. GLOSARIO DE RUTAS CLAVE

```
C:\Users\Administrator\Desktop\animacion edificio\
├── Antigravity\                      ← archivos de trabajo (SKP, DWG, DXF, plano, brief)
│   ├── Costa Posadas-Modelo 3D.skp        63,0 MB   SketchUp 2023
│   ├── kury_clean.dxf                     18,6 MB   PLANO EN METROS · válido
│   ├── PLANTA TIPO KURY.dwg                4,1 MB   A-04 · 126 cotas
│   ├── costa_posadas_base.blend          1.918 MB   ⛔ NO ABRIR
│   └── 333.jfif                            2,2 MB   planta tipo renderizada
├── PLANTA TIPO.pdf                                 A-05 · 1:100 · vectorial
├── Imagenes\  Logos\  Videos\                      marketing y contexto
└── ..

C:\Users\Administrator\Desktop\Fideicomiso Torre Costa Posadas\
├── COSTA POSADAS FUNDACION\Cocheras definitivo\  6 planos de cocheras
├── Kuri\                                          renders oficiales 8K
└── FOLLETO TORRE EDMON-2.pdf

D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana\
├── 00 - Dashboard\🧠 Memoria IA.md                 registro canónico
├── Edificio Edmond\                               ⭐ modelo CAD-exacto 935 KB
├── Fideicomiso Kuri\                              planos por nivel + superficies
└── 01 - Proyectos\Estandares y Guias\             gobernanza

D:\Proyecto Deepseek Torre Edmon\
├── DOSSIER_TORRE_EDMOND.md                        ⭐ ESTE DOCUMENTO
├── AGENTS.md                                      reglas de operación
├── relevamiento\                                  relevamiento + imágenes
├── sistema\                                       telemetría
└── herramientas\                                  scripts de análisis
```

---

## BITÁCORA

| Fecha | Sesión | Qué se hizo |
|---|---|---|
| 18/09/2026 | previa | Modelo métrico, `Grounding_RAG`, escena CAD-exacta, renders |
| 20/10/2026 · 1 | Relevamiento | Inventario de las 4 capas · telemetría del equipo · reglas `AGENTS.md` · primer veredicto del DXF (erróneo) |
| 20/10/2026 · 2 | Superficies | Planilla oficial · descubrimiento de las 3 tipologías · corrección de áreas |
| 20/10/2026 · 3 | Auditoría CAD | DXF validado · ancho 13,62 m · balcón 2,78 m · tabla de ambientes desmentida · **este dossier** |

**Estado al cierre del 20/10/2026:** Blender cerrado, sin procesos colgados.
Pendiente inmediato: medir los ambientes uno por uno en el CAD y reescribir la tabla del §3.3.

---

## ANEXO — MÉTODO Y HERRAMIENTAS

| Herramienta | Para qué |
|---|---|
| `pdf_text.py` | Extrae texto de plots CAD en PDF (decodifica la fuente con offset `+0x1D`) |
| `pdf_paths.py` | Renderiza los trazos vectoriales de un PDF a PNG |
| `pdf_annotate.py` | Superpone los textos sobre el dibujo (para ubicar rótulos sin etiqueta) |
| `pdf_areas.py` | Calcula áreas de los polígonos de un PDF |
| `dxf_measure.py` | Mide muros y ejes del DXF por streaming (memoria mínima) |

Todas son Python puro + Pillow/numpy. No requieren Blender ni dependencias externas.

**Procedimiento usado:** lectura de estructura → parseo específico del formato → verificación cruzada
entre dos fuentes independientes → registro con etiqueta de proveniencia.

---



---

## 12. RECORRIDO VIRTUAL EN THREE.JS (20/10/2026)

Aplicacion web autocontenida en `web/` que reconstruye el sitio con **datos reales**.

### 12.1 Estudio del emplazamiento (fuentes verificadas)

| Dato | Valor | Fuente |
|---|---|---|
| Direccion | 342, Roque Gonzalez, Posadas | Nominatim |
| Rumbo del balcon | **47,1 grados (NE)** | calculo propio sobre coords |
| Anfiteatro (escenario Alcibiades Alarcon) | **61 m, rumbo 48,8** | OpenStreetMap |
| Parque Republica del Paraguay | 242 m, rumbo 147,8 | OpenStreetMap |
| Encarnacion (centro) | 3.513 m, rumbo 47,1 | calculo propio |
| Edificios del barrio | **1.154** con alturas | Overpass/OSM |
| Edificios de Encarnacion | **10.393** | Overpass/OSM |
| Ancho del Parana en el sector | ~1,6 km | modelo |

Torres reales detectadas: Torre Puerta Real 69 m, Torre El Faro 60 m, Edificio La Villette 48 m.

### 12.2 Sol (algoritmo NOAA, 20/10/2026)

| Hora | Altura | Azimut |
|---|---:|---:|
| 17:30 | 17,7 | 267,0 |
| 18:00 | 11,1 | 263,7 |
| **18:20 (golden hour)** | **6,7** | **261,5** |
| 18:40 | 2,3 | 259,3 |
| 19:00 (puesta) | -2,1 | 257,0 |

> **Hallazgo:** el balcon mira al NE y el sol se pone al OSO. **El sol de la tarde NO entra
> de frente por el balcon**: la fachada queda en sombra y recibe luz rasante por el lateral oeste.
> El "atardecer sobre el rio" del brief no es fisicamente posible en este sitio.
> La hora dorada frontal es la del **amanecer** (azimut ~58-100 grados).

### 12.3 Contenido

- `web/index.html` — interfaz
- `web/js/escena.js` — cielo, sol, terreno, rio, ciudad, torre, interior, recorrido
- `web/js/constructores.js` — extrusores de geometria
- `web/datos/barrio.json` — 1.154 edificios + 142 vias del barrio real
- `web/datos/encarnacion.json` — 10.393 edificios de la margen paraguaya
- `web/datos/interior_A.json` — **378 segmentos de muro extraidos del DWG**
- `web/lib/` — three.js r160 local (funciona sin internet)

### 12.4 Estado

Funciona: cielo con sol y halo, ciudad real, skyline de Encarnacion, torre, planta real del
departamento, barandas de vidrio, luces interiores, vistas por URL (`?vista=planta|exterior|balcon`).

Pendiente: mobiliario definitivo por ambiente, recorrido cinemático completo, materiales PBR,
y calibrar la camara del balcon (la composicion todavia deja mucho terreno en el encuadre).

### 12.5 Como abrirlo

```
cd web
python -m http.server 8123
```
y abrir http://127.0.0.1:8123/


*Fin del dossier. Actualizar la fecha y la versión en cada revisión. No borrar correcciones anteriores:
marcarlas como superadas y explicar por qué.*

---

## 🔗 Ver también

- [[RELEVAMIENTO 2026-10-20 - Estado del Material del Proyecto]]
- [[Grounding_RAG_Arquitectonico_Edificio_Edmond]]
- [[Doble_Auditoria_Arquitectonica_y_Pipeline_Blender]]
- [[Normas de Recursos de Hardware - DeepSeek Harness]]
- [[Normas Operativas y Confinamiento]]
- [[🧠 Memoria IA]]

## 🚩 Estado de confianza de este documento

| Bloque | Confianza |
| :-- | :-- |
| Identidad, actores y ubicación | Alta |
| Programa y circulaciones | Alta |
| Geometría medida (13,62 m y derivadas) | **Alta — medición propia sobre CAD** |
| Superficies oficiales por tipología | **Alta — planilla del estudio** |
| Asignación cubierta / balcón / proyección | Media — deducida por posición, no rotulada por el autor |
| Cotas de ambientes individuales | Media — pendiente de revalidación |
| Altura libre (2,60 m) | Media — falta corte |
| Materiales y terminaciones | Media — intención de proyecto, no pliego |

> ⚠️ **No modelar con 14,00 m de frente.** El ancho real es **13,62 m**.
