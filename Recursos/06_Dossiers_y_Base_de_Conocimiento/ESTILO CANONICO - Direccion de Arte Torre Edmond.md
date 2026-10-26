---
title: "Estilo canónico — Dirección de arte de Torre Edmond"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesión 2026-10-21)"
version: "1.0.0"
updated: "2026-10-21"
tags:
  - torre-edmond
  - edificio-edmond
  - direccion-de-arte
  - estilo
  - renders
  - golden-hour
  - costa-posadas
---

# 🎨 Estilo canónico — Torre Edmond / Fideicomiso Costa Posadas

**[REGLA | 2026-10-21]** Todo render, still o clip del proyecto debe parecer del mismo inmueble
que los renders ya aprobados. Si introduce otro piso, otra carpintería, otra paleta u otra luz,
**se descarta aunque sea una imagen linda**: sugiere otra propiedad.

Documento vinculante completo en el proyecto:
`D:\Proyecto Deepseek Torre Edmon\web\stills\ESTILO_CANONICO.md`

---

## Referencias que mandan

| # | Archivo | Aporte |
|---|---|---|
| 1 | `Edificio Edmond\render_fotorrealista_definitivo_unidad_a.jpg` | **Look maestro.** Living/comedor/cocina, golden hour |
| 2 | `Kuri\INT- C.jpg` (Costa Posadas, 8K) | Luz neutra, mobiliario, piso |
| 3 | `Kuri\INT- E.jpg` (Costa Posadas, 8K) | Balcón, sofito, rattan, baranda |
| 4 | `Edificio Edmond\render_social_cocina_unidad_a_golden_hour.jpg` | Living+cocina golden hour |
| 5 | `Edificio Edmond\control_base_living_frente.png` + `control_depth_living_frente.png` | Geometría canónica del living |

Los renders oficiales 8K están en
`C:\Users\Administrator\Desktop\Fideicomiso Torre Costa Posadas\Kuri\`
(`EXT-OP02 A/D/F/H/J`, `INT- C`, `INT- E`).

---

## Paleta (extraída por muestreo, no elegida a ojo)

**[HECHO | 2026-10-21]** Valores obtenidos con `herramientas/paleta_referencias.py` sobre la
referencia #1 y las #2/#3.

| Rol | HEX |
|---|---|
| Muro yeso luz / sombra | `#E0D9CE` / `#C8BBAA` |
| Techo | `#F2EDE4` |
| Blanco de carpintería | `#F6F3EB` |
| Roble iluminado / veta / sombra | `#A98F71` / `#9D8365` / `#855D33` |
| Ranura entre listones | `#594129` |
| Calacatta fondo / veta | `#F3EFE6` / `#B9AE9B` |
| Porcelanato | `#EDE6DB` |
| Negro mate de perfilería | `#1C1B19` |
| Bronce cepillado | `#8C6F4E` |
| Lino sheer / bouclé / lana | `#E8E0D2` / `#C7B59E` / `#CDBFAC` |
| Cielo golden hour | `#C9764F`→`#E8A05C`→`#F2B57A` (alto→medio→horizonte) |
| Haze cálido | `#EAD7BE` |
| Río Paraná / reflejo | `#7E8C93` / `#C98F63` |
| Vegetación | `#4A5B3A` |

---

## Luz

**[REGLA | 2026-10-21]** **Golden hour es el valor por defecto.** Otra luz sólo si se pide.

- Sol a 6–8° de altura, azimut 255–262° (OSO), **rasante lateral desde el oeste**.
- **[HECHO | 2026-10-20]** El balcón mira al NE (47°) y el sol se pone al OSO: el sol **nunca**
  entra de frente por el balcón. Fachada en sombra cálida, luz raking lateral.
- El cielo sobre el río va en crepúsculo cálido **sin disco solar**. Un sol poniéndose sobre el
  río es un error de sitio, no una licencia artística.
- Variantes permitidas: `neutral-day`, `blue-hour`, `night`. Cambia la luz, **no** los materiales.

---

## Conflictos resueltos entre fuentes

| Tema | Conflicto | Resolución |
|---|---|---|
| Piso interior | `INT- C` muestra madera en tablas; la referencia #1 y los prompts, porcelanato | **Gana porcelanato gran formato.** La madera queda para el deck del balcón |
| Baranda del balcón | `INT- E` muestra remate de madera; la #1 y el 3D, vidrio laminado | **Gana vidrio sin remate** |

---

## Acabado

**[DECISIÓN | 2026-10-21]** "Dreamina hiperrealista": fotografía editorial tipo Architectural
Digest, microdetalle real (porosidad, veta, grano de madera, fibras del bouclé), grano sutil,
reflejos finos, exposición neutra. Prohibido el look CGI plástico, videogame o render de SketchUp.

---

## Aplicación

- `web/stills/PROMPTS.md` hereda el bloque de estilo y las prohibiciones.
- `herramientas/still_living.py` arma el prompt desde ese archivo y aplica `--luz golden` por
  defecto.
- Geometría siempre desde el par control+depth. Nunca inventar la planta.
- Verificación contra la referencia #1 antes de aceptar un still.

---

## Contexto de bloqueo (2026-10-21)

**[HECHO | 2026-10-21]** La generación con `gemini-3-pro-image` está bloqueada: la key de prueba
devuelve `free_tier_requests, limit: 0` en **todos** los modelos de imagen. Requiere facturación
habilitada en el proyecto de Google. No es un problema de prompt ni de script — el pipeline corre
completo hasta la API.

**[HECHO | 2026-10-21]** El fallo `0xC0000142` de `pwsh` en esta máquina era **el sandbox de DSH**,
no Windows. Con acceso pleno funciona. Un reinicio no lo arregla.
