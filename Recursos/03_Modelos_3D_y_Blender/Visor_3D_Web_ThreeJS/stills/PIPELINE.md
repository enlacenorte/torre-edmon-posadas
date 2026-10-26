---
title: "Pipeline de stills — Torre Edmond"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesión 2026-10-21)"
version: "1.0.0"
updated: "2026-10-21"
tags:
  - torre-edmond
  - pipeline
  - renders
  - fal
  - escalado
---

# 🔁 PIPELINE DE STILLS — cómo se produce cada imagen

> **Objetivo:** producir una imagen fotorrealista coherente para cada espacio del edificio,
> con el mismo método reproducible, sin inventar arquitectura.

---

## La regla que costó 12 generaciones descubrir

**[HECHO | 2026-10-21]** `flux` en modo img2img **no convierte un render 3D en fotografía**.
Conserva el aspecto de render. La calidad del resultado la define **la imagen base**, no el prompt.

| Base usada | Resultado |
|---|---|
| Render de arcilla del 3D (gris) | Gris plano. El modelo lo copia |
| Render 3D con materiales | Sigue pareciendo render |
| Render 3D con cielo y agua | Mejor composición, todavía render |
| **Foto/render fotorrealista del proyecto** | **Fotorrealista** |

> **[REGLA | 2026-10-21]** La base de toda generación debe ser **una imagen ya fotorrealista**
> del proyecto. El 3D sirve para geometría, cámaras y medidas — **no como semilla de imagen**.

---

## Flujo por espacio

1. **Elegir base**: la mejor imagen fotorrealista existente de ese espacio
   (`Desktop\animacion edificio\Imagenes\`).
2. **Verificar el canon**: materiales y mobiliario contra `ESTILO_CANONICO.md`.
3. **Prompt**: sección correspondiente de `PROMPTS.md` + luz (golden por defecto).
4. **Generar**: `fal_still.py --still N --sin-control --fuerza 0.55-0.65`.
   Fuerza baja: conserva la composición real. Fuerza alta inventa.
5. **Verificar** contra la lista de 7 puntos de `PROMPTS.md`.
6. **Guardar**: `stillN_vM.png` + `stillN_vM_prompt.txt`.

Para geometría nueva (objetos que no están en ninguna foto): modelarlos en el `.blend`
y renderizarlos — pero ese render se usa como **referencia de posición y medida**, no como base.

---

## Inventario de espacios y su estado

| # | Espacio | Base | Estado | Archivo |
|---|---|---|---|---|
| 4 | Balcón | `balcon.png` + inpaint | **Cerrado** | `still4_v11.png` (con parrilla) |
| 3 | Living / comedor | `Living.png` | **Hecho** | `still3_v1.png` |
| 2 | Cocina | `render_cocina_hacia_social_dreamina.jpg` | **Hecho** (revisar isla) | `still2_v1.png` |
| 5 | Dormitorio | `Habitacion.jfif` | **Hecho**, salió en hora azul | `still5_v1.png` |
| 6 | Baño | `render_bano_master_suite_definitivo.jpg` | **Hecho**, piedra beige en vez de Calacatta | `still6_v1.png` |
| 1 | Hall de acceso | `Hall acceso.jfif` | **Hecho** | `still1_v1.png` |
| 7 | Piscina | `Piscina.jfif` | **Hecho**, quedó en hora azul | `still7_v2.png` |
| 8 | Solárium | `solarium1.png` | **Hecho** | `still8_v1.png` |
| 9 | Gimnasio | `gimnasio1.png` | **Hecho** | `still9_v1.png` |
| 10 | Frente del edificio | `444.JPG` | **Pendiente**: la base es chica y con auto/peatones | `still10_v2.png` |

> **Nadie empieza de cero.** Cada espacio tiene al menos una imagen fotorrealista de base.

### Desvíos a corregir

- **Piscina y dormitorio**: salieron en hora azul, no en golden hour (la base ya era nocturna).
- **Baño**: la piedra salió beige, no Calacatta con veta gris-dorada.
- **Frente del edificio**: la base (`444.JPG`, 653×547) tiene auto y peatones y poca resolución.
  Necesita otra base (`333.PNG` o `toma 2 ultima.png`) o un render desde el 3D.

---

## Lo que falta del 3D

**[HECHO | 2026-10-21]** `edificio_edmond_cad_exacto.blend` contiene **sólo el Depto A**.
No tiene hall, piscina, solárium, gimnasio ni frente de entrada. Esos espacios se resuelven
**sólo con imágenes de referencia**, sin geometría 3D.

---

## La parrilla: caso abierto

- Medidas y posición: **documentadas** (nicho 1,80 × 2,15 m; boca 1,40 m; barra 1,40 × 0,50).
- Modelada en 3D: sí, en `bl_balcon_v2.py` / `bl_balcon_v3.py` (en memoria, no guardada).
- Fotografía real: **no existe** en el proyecto.
- **Pendiente:** integrarla a `still4_v4.png`. El camino correcto es **inpainting** sobre esa
  imagen con una máscara en el extremo derecho, no regenerar el balcón entero.

---

## Scripts

| Script | Para qué |
|---|---|
| `herramientas\fal_still.py` | Genera con fal (depth / img2img / texto) |
| `herramientas\bl_balcon_v3.py` | Render del balcón con cielo, agua y vidrio real |
| `herramientas\bl_parrilla_modelo.py` | Modela el frente de parrilla |
| `herramientas\recorte.py` | Amplía zonas de planos |
| `herramientas\paleta_referencias.py` | Extrae paleta de una imagen |
