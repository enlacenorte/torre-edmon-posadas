---
title: "Relevamiento 2026-10-20 — Estado del Material del Proyecto"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesión 2026-10-20)"
version: "1.0.0"
updated: "2026-10-20"
tags:
  - relevamiento
  - torre-edmon
  - edificio-edmond
  - material
  - auditoria
---

# 📋 Relevamiento de Material — 2026-10-20

> **Objeto:** inventariar y verificar todo el material disponible del proyecto, en las cuatro
> ubicaciones donde vive, y determinar cuál es la fuente de verdad geométrica.
> **Resultado:** el proyecto **ya tiene base métrica** y **ya tiene un modelo 3D operable**.
> No hay que reconstruir nada desde cero.

---

## 1. Las cuatro capas de material

| Capa | Ruta | Aporte |
|---|---|---|
| Archivos de trabajo | `Desktop\animacion edificio\Antigravity` | SKP, DWG/DXF, plano, brief, RAG |
| Marketing | `Desktop\animacion edificio` | Imágenes, logos, videos, prompts |
| **Memoria y verdad** | `D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana` | **Modelo métrico + trabajo 3D previo** |
| Obra | `Desktop\Fideicomiso Torre Costa Posadas` | Cocheras, fundaciones, folleto, renders 8K |

## 2. Activo principal hallado

- **`edificio_edmond_cad_exacto.blend` — 935 KB.** Escena CAD-exacta de la Unidad A.
  Reemplaza al `.blend` crudo de 1.918 MB, que **no puede abrirse** en este equipo (8 GB de RAM).
- **`geometria_cad_unidad_a.json`** — 1.193 segmentos y 126 cotas extraídas del DWG `PLANTA TIPO KURY.dwg`.
- **`planta_tipo_grounding.json`** — modelo métrico completo de Unidades A y B.

## 3. Correcciones verificadas

- **[HECHO | 2026-10-20]:** `kury_clean.dxf` **es válido y está en metros**. La geometría de la planta
  vive en el entorno `x 3898–3937 / y 337–360`. Las entidades sueltas a `x ≈ 8900` inflaban el
  bounding box y hacían parecer el archivo corrupto. *(Corrige un diagnóstico erróneo previo.)*
- **[HECHO | 2026-10-20]:** El SKP es **SketchUp 2023** (`{23.0.419}`), 63,0 MB, con **tres copias idénticas**
  (Antigravity, Downloads, D:\Usuario_Administrator\Downloads) y **una recuperación truncada** de 17,8 MB
  (`D:\Recovered_PhotoRec.1172`). No existen `.skb`.
- **[HECHO | 2026-10-20]:** Existen planos de **PB, subsuelo, entrepiso y cocheras** en
  `Fideicomiso Torre Costa Posadas\COSTA POSADAS FUNDACION\Cocheras definitivo\` (6 planos, con y sin coches),
  y planos por nivel en `Fideicomiso Kuri\` (`p BAJA`, `p SUB`, `p TIPO 1 10`, `p TIPO 11 13`, `p Superficies`).
- **[HECHO | 2026-10-20]:** Renders oficiales del desarrollador en 8K en `Fideicomiso Torre Costa Posadas\Kuri\`
  (`EXT-OP02 A/D/F/H/J`, `INT- C`, `INT- E`).

## 4. Discrepancias abiertas

| Tema | Valores en conflicto |
|---|---|
| Niveles tipo | 13 (memoria) / 11 (A-05 "2da a 12ava") / 12 (A-04 "2do al 13avo") |
| Frente social | 13,60 m (Doble Auditoría) vs **14,00 m** (Grounding + CAD) |
| Balcón | 12,24 × 2,78 (34,03 m²) vs **14,00 × 2,80 (39,20 m²)** |
| Superficie unidad | ~190 m² (cálculo) vs ~220 m² (comercial) |
| Calle | "Av. Roque Pérez" (brief) vs **Roque González** (planos y memoria) |

> **Pista para los niveles:** existen dos plantas tipo distintas (`TIPO 1 10` y `TIPO 11 13`) más un
> `Acta acuerdo vecinos calle Rocha altura máxima`. Los pisos 11–13 probablemente tengan otra tipología.

## 6. Cierre de superficies y tipología — `KURI_180220-Superficies.pdf`

- **[HECHO | 2026-10-20]:** La lámina **"Superficies: 1, 1-10, 11-13"** confirma **tres tipologías**:

| Tipología | Cubierta | Balcón/terraza | Total | Proyección |
| :-- | --: | --: | --: | --: |
| Piso 1 | 82,91 + 96,24 (dos unidades) | 54,07 + 34,64 | — | — |
| Pisos 1–10 | **165,63 m²** | 32,66 m² | ~198,29 m² | 27,68 · 11,40 (proy. semipiso) |
| Pisos 11–13 | **173,33 m²** | 35,18 m² | **208,96 m²** | 27,65 (proy. terraza) |

- **[HECHO | 2026-10-20]:** Verificación geométrica propia: el polígono de la unidad 11–13 mide **173,3 m²**
  con la escala calibrada contra la cifra rotulada (1 m ≈ 336 unidades PDF). La planilla es coherente.
- **[DECISIÓN | 2026-10-20]:** Los pisos **11–13 son tipología distinta y más grande** (con terraza proyectada).
  Queda explicada la triple cifra de niveles: **13** totales · **12** en A-04 (2°–13°) · **11** en A-05 (2°–12°, sólo el tipo chico).
- **[CORRECCIÓN | 2026-10-20]:** Se abandonan las cifras internas de **~156 m² cubiertos / ~190 m² totales**.
  Las oficiales son **165,63 / 198,29** (tipo 1–10) y **173,33 / 208,96** (tipo 11–13).
- **[PENDIENTE | 2026-10-20]:** Conciliar 208,96 m² con la superficie vendible de la memoria descriptiva.

## 7. Auditoría de cotas contra el CAD (medición propia, 2026-10-20)

- **[HECHO | 2026-10-20]:** Medición directa del DXF sobre la Unidad A (parseo por streaming, sin abrir Blender):

| Elemento | Medido |
| :-- | --: |
| Fachada oeste (cara interior) | `x = 3908,38` |
| Medianera (cara) | `x = 3922,00` |
| **Ancho de unidad** | **13,62 m** |
| Frente vidriado | **11,43 m** (`y = 343,57`) |
| Borde de balcón | **11,75 m** (`y = 341,20`) |
| Profundidad de balcón | **2,37 – 2,80 m** |
| Fondo interior | 14,77 m |
| Cota total de piso | 29,305 × 29,27 m |

- **[HECHO | 2026-10-20]:** Control cruzado: **13,62 + 2,06 (medianera con las dos parrillas) + 13,62 = 29,30 m**,
  que coincide con la cota total del piso (29,305 m). Y 13,62 × 14,77 = 201 m² brutos → ~166 m² cubiertos,
  consistente con los 165,63 m² de la planilla oficial.

> ⚠️ **[CORRECCIÓN | 2026-10-20]:** El **"frente social de 14,00 m"** registrado en `Grounding_RAG`
> y en la Memoria IA **no se sostiene contra el CAD**. La unidad mide **13,62 m** de ancho y el vidriado
> **11,4–12,0 m**. El dato previo de `Doble Auditoría` (**13,60 m**) era el correcto; la corrección a
> 14,00 m lo empeoró. Los 14,00 m parecen corresponder al ancho **incluida la medianera**.
> El balcón tampoco es 14,00 × 2,80: es **11,75 m de borde × 2,37–2,80 m**, es decir **~33–35 m²**.

## 8. Próximo paso inmediato

1. Leer `KURI_180220-Superficies.pdf` → conciliar 190 vs 220 m².
2. Resolver la tipología de los pisos 11–13.
3. Abrir `edificio_edmond_cad_exacto.blend` y auditar qué le falta contra el DXF.

---

**Documento completo:** `D:\Proyecto Deepseek Torre Edmon\relevamiento\RELEVAMIENTO.md`
**Reglas de operación de la máquina:** [[Normas de Recursos de Hardware - DeepSeek Harness]]
