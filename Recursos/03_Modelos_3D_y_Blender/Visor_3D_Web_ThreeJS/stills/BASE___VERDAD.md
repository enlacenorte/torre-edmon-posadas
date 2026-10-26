---
title: "Base de verdad — geometría y programa del Depto A"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesión 2026-10-21)"
version: "1.0.0"
updated: "2026-10-21"
tags:
  - torre-edmond
  - geometria
  - planos
  - programa
  - renders
---

# 📐 BASE DE VERDAD — Depto A, Piso 10

> **Para qué sirve:** es la fuente de datos que alimenta todo render. Si algo de acá no está
> respaldado, va marcado como tal. **No inventar lo que no está.**

---

## 1. Fuentes consultadas

| Fuente | Ruta | Qué aporta |
|---|---|---|
| Dossier maestro | `DOSSIER_TORRE_EDMOND.md` §2, §3 | Métricas globales, auditoría de cotas |
| Relevamiento | `relevamiento\RELEVAMIENTO.md` | Material y correcciones |
| **Plano amoblado** | `relevamiento\plano_A.png` | **Disposición real del mobiliario** |
| Geometría del DWG | `web\datos\interior_A.json` | **378 segmentos de muro**, bbox 15,19 × 17,41 m, alto 2,60 |
| Cotas del DWG | `geometria_cad_unidad_a.json` | 126 cotas (131 brutas, casi todas duplicadas) |
| Renders del proyecto | `Desktop\animacion edificio\Imagenes\` | Acabado, materiales, mobiliario |
| Renders del desarrollador | `Desktop\Fideicomiso Torre Costa Posadas\Kuri\` | Referencia secundaria (otro inmueble) |

---

## 2. Geometría verificada

| Dato | Valor | Confianza |
|---|---:|---|
| Ancho de unidad (entre caras) | **13,62 m** | ALTA — medido en el DXF |
| Módulo entre ejes | 13,95 m | ALTA |
| Fondo de balcón | **2,78 m** | ALTA — cota propia del proyectista |
| Altura libre | **2,60 m** | ALTA |
| Frente vidriado | **11,43 m** | ALTA |
| Borde de balcón | **11,75 m** | ALTA |
| Fondo interior | 14,77 m | ALTA |
| Cota total de piso | 29,305 × 29,27 m | ALTA |

**[HECHO | 2026-10-20]** El "frente social de 14,00 m" **no existe** en el plano. La cota mayor es
13,945 m. Queda descartado.

**[HECHO | 2026-10-20]** Vanos: **3**, separados por 2 mochetas de H°A° de 0,25 × 0,80 m.

### Orientación

- Balcón al **NE (47,1°)**; el sol se pone al **OSO**.
- Golden hour: sol a 6–8°, azimut 255–262°, **rasante lateral desde el oeste**.
- **El sol no entra de frente por el balcón.** Cielo en crepúsculo cálido, sin disco solar.

---

## 3. Programa y cotas declaradas

**[ADVERTENCIA | 2026-10-20]** De esta tabla, **sólo `3,33` y `2,78` están respaldadas por cotas
propias del CAD**. El resto son estimaciones de una sesión anterior y **no son mediciones**.

| Ambiente | Cotas declaradas | Superficie |
|---|---|---:|
| Living / Estar | 5,40 × 6,18 m | ~33,37 m² |
| Comedor | 4,90 × 5,40 m | ~26,46 m² |
| Cocina | 3,70 × 4,20 m | ~15,54 m² |
| Master Suite | 6,24 × 3,33 m | ~20,78 m² |
| Baño suite | 4,17 × 1,40 m | ~5,84 m² |
| Dormitorio 2 | 4,98 × 3,21 m | ~15,99 m² |
| Baño secundario | 4,17 × 1,40 m | ~5,84 m² |
| Hall distribuidor | 3,24 × 2,45 m | ~7,94 m² |
| Toilette | 1,60 × 1,16 m | ~1,86 m² |
| Lavadero | 2,64 × 1,90 m | ~4,50 m² |
| **Parrilla (nicho)** | **1,80 × 2,15 m** | — |
| **Barra exterior** | **1,40 × 0,60 m** | — |
| Balcón técnico | 6,08 × 2,69 y 5,88 × 1,10 m | — |

Superficies oficiales (planilla del estudio): **165,63 m²** cubiertos + **32,66 m²** balcón =
**198,29 m²** para pisos 1–10.

---

## 4. Balcón — lectura del plano amoblado

**[HECHO | 2026-10-21]** Extraído de `plano_A.png` (recortes en `relevamiento\_zoom\`).

Corre a lo largo de todo el frente, con el ventanal corrido como único límite con el social.

**De izquierda a derecha, según el plano:**

1. Reposera individual, en ángulo.
2. Sofá de dos cuerpos con respaldo, apoyado contra el ventanal.
3. Dos tumbonas / bancos de listones, enfrentadas.
4. Mesa de comedor exterior para **6**, con sillas.
5. **Barra exterior (1,40 × 0,60 m) contra el extremo derecho**, junto al **nicho de parrilla
   (1,80 × 2,15 m)**.

**Estructura:** dos columnas de **hormigón visto** interrumpen el ventanal.

**Piso:** porcelanato gran formato brillante, no deck de madera.

**Plantas:** macetas individuales. **No hay canteros** ni canteros corridos.

---

## 5. Cocina — resuelto

**[DECISIÓN | 2026-10-21 — confirmado por el comitente]** La cocina es **lineal contra el muro
más una isla libre como mesada**. No es una cosa o la otra: son las dos.

| Elemento | Descripción |
|---|---|
| Corrida principal | Lineal, **contra el muro derecho**, alacenas de roble claro piso a techo |
| Isla | **Libre**, exenta, **usada como mesada de trabajo** — no adosada a la pared |
| Mesada | Calacatta, veta suave, canto recto (no waterfall) |
| Electrodomésticos | Integrados, negro mate |
| Banquitos | Del lado exterior de la isla |

Esto explica la aparente contradicción: el plano amoblado dibuja la corrida lineal y el render de
marketing muestra la isla en primer plano. **Ambas son correctas y conviven.**

---

## 6. Materiales canónicos

Ver `ESTILO_CANONICO.md` §2. Resumen: porcelanato gran formato marfil satinado, roble claro en
plafones y muebles, Calacatta veta suave, perfilería negro mate, bronce cepillado, cortinas de
lino, bouclé beige.

**Balcón:** piso de porcelanato, columnas de hormigón visto, mimbre/rattan con almohadones
blancos, parrilla de acero inoxidable con mesada de granito negro.

---

## 7. Qué falta y cómo conseguirlo

| Falta | Cómo |
|---|---|
| Cotas por ambiente | Medir cada recinto en el DXF (hay 378 segmentos ya extraídos) |
| Posición exacta de la parrilla | Cotas del nicho en el DWG + recorte del plano |
| Layout definitivo de cocina | Confirmar plano vs render |
| Mobiliario de dormitorios y baños | El plano amoblado los muestra; falta leerlos con zoom |
| Verificación del SKP | 63 MB, SketchUp 2023 — no abrir en esta máquina (R2) |

---

## 8. Regla de uso

**[REGLA | 2026-10-21]** Ningún prompt puede afirmar algo que no esté en este documento o en las
referencias de `Imagenes\`. Si un dato falta, se busca en el plano; si no está en el plano, se
deja fuera de la imagen.
