---
title: "Estilo canonico — Torre Edmond / Fideicomiso Costa Posadas"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesion 2026-10-21)"
version: "1.0.0"
updated: "2026-10-21"
tags:
  - torre-edmond
  - direccion-de-arte
  - estilo
  - renders
  - golden-hour
---

# 🎨 ESTILO CANÓNICO DEL PROYECTO

> **Norma [REGLA | 2026-10-21]:** todo render, still o clip de este proyecto debe poder
> confundirse con los que ya existen. Si un render nuevo introduce otro piso, otra carpintería,
> otra paleta u otra luz, **está mal** aunque sea una imagen linda: sugiere otro inmueble.
>
> Este documento manda sobre cualquier prompt suelto. `web/stills/PROMPTS.md` hereda de acá.

---

## 0. Referencias vinculantes

Toda imagen nueva se juzga contra estas, en este orden:

| # | Archivo | Qué aporta |
|---|---|---|
| 0 | `C:\Users\Administrator\Desktop\animacion edificio\Imagenes\` | **FUENTE DE VERDAD del proyecto.** Balcón, cocina, living, dormitorio, hall, piscina, gimnasio, solárium, folleto y plantas |
| 1 | `Imagenes\balcon.png` | **El balcón real, en golden hour.** Piso de porcelanato, columnas de hormigón, mimbre, macetas |
| 2 | `Imagenes\render_cocina_hacia_social_dreamina.jpg` | **El acabado "dreamina"** y la cocina real vista hacia el social |
| 3 | `Edificio Edmond\render_fotorrealista_definitivo_unidad_a.jpg` | Living/comedor/cocina, golden hour |
| 4 | `Edificio Edmond\control_base_living_frente.png` + `control_depth_living_frente.png` | Geometría canónica del living (par control+depth) |
| 5 | `Imagenes\444.JPG` | La torre desde la calle, fachada completa |

> **[REGLA | 2026-10-21]** Las referencias #2 y #3 que se usaron antes (`Kuri\INT- C` e `INT- E`)
> son de **Costa Posadas**, no del Depto A. Sirven como atmósfera, **no** como geometría ni
> mobiliario. Usarlas como base produjo canteros inexistentes, una isla inventada en el río y la
> parrilla desaparecida. **Quedan degradadas a referencia secundaria.**

**[HECHO | 2026-10-21]** Las paletas de abajo se extrajeron por muestreo de píxeles sobre las
referencias del proyecto (`herramientas/paleta_referencias.py`), no fueron elegidas a ojo.

---

## 1. Paleta canónica

### Neutros de arquitectura

| Rol | HEX | Muestra |
|---|---|---|
| Muro yeso / limewash, luz | `#E0D9CE` | 10,3 % de la referencia |
| Muro en sombra | `#C8BBAA` | |
| Techo | `#F2EDE4` | |
| Blanco de carpintería y abertura | `#F6F3EB` | 14,3 % |

### Maderas — roble natural, nunca oscuro

| Rol | HEX |
|---|---|
| Roble iluminado | `#A98F71` (23,8 % de la referencia) |
| Roble veta / medio | `#9D8365` |
| Roble en sombra | `#855D33` |
| Ranura / sombra profunda entre listones | `#594129` (21,3 %) |

> **Prohibido:** wengue, nogal oscuro, roble teñido, melamina, madera de tono anaranjado saturado.

### Piedra y piso

| Rol | HEX |
|---|---|
| Calacatta — fondo | `#F3EFE6` |
| Calacatta — veta suave | `#B9AE9B` |
| Porcelanato gran formato | `#EDE6DB` |
| Reflejo especular del piso | `#F6F3EB` |

> **Prohibido:** mármoles con veta dramática (negro, verde, dorado intenso), travertino con
> huecos marcados, microcemento, cemento alisado.

### Metales y herrajes

| Rol | HEX |
|---|---|
| Perfilería de ventana, negro mate | `#1C1B19` |
| Bronce cepillado / grifería | `#8C6F4E` |
| Acero inoxidable (parrilla) | `#A8ABAD` |

### Textiles

| Rol | HEX |
|---|---|
| Lino sheer (cortinas) | `#E8E0D2` |
| Bouclé del sofá y sillas | `#C7B59E` |
| Alfombra de lana cruda | `#CDBFAC` |

### Exterior / atmósfera

| Rol | HEX |
|---|---|
| Cielo golden hour — alto | `#C9764F` |
| Cielo golden hour — medio | `#E8A05C` |
| Cielo golden hour — horizonte | `#F2B57A` |
| Haze cálido | `#EAD7BE` |
| Río Paraná | `#7E8C93` |
| Reflejo del sol en el agua | `#C98F63` |
| Vegetación subtropical | `#4A5B3A` |

> **Prohibido:** cielos azul saturado tipo postal, atardeceres magenta/violeta, HDR con halos.

---

## 2. Materiales — especificación

| Elemento | Especificación cerrada |
|---|---|
| Piso interior | Porcelanato gran formato **120 × 120 cm**, acabado satinado, junta 2 mm, tono marfil cálido |
| Piso de balcón | Porcelanato símil madera, mismo tono que el interior pero mate |
| Paredes | Yeso con limewash texturado fino, sin papel, sin pintura plástica |
| Techo | Placa de yeso, **sin molduras**, altura libre **2,60 m** |
| Plafón acústico | Listones de roble de **20 mm cada 40 mm**, veta vertical, TV integrada |
| Cocina | Alacena roble chapa natural, isla Calacatta con **waterfall** en ambos frentes |
| Ventanas | Aluminio **negro mate**, perfil mínimo, corredizas de piso a techo |
| Vidrio | Laminado, transparencia alta, sin tonalidad verde ni azul |
| Baranda de balcón | Vidrio laminado sin marcos, zócalo de aluminio, **sin remate de madera** en el Depto A |
| Cortinas | Lino sheer, piso a techo, riel oculto en el techo |
| Iluminación | Downlights empotrados 3000 K + coves indirectos 2700 K |

---

## 3. Mobiliario canónico por ambiente

- **Living:** sofá modular curvo en bouclé beige, mesa ratona baja de travertino, alfombra de
  lana cruda, TV integrada al plafón de roble, planta subtropical en maceta de cerámica.
- **Comedor:** mesa de roble macizo para 8, sillas de bouclé beige con patas de acero negro,
  pendant lineal de bronce.
- **Cocina:** isla Calacatta, tres banquitos de madera y metal, electrodomésticos negro mate,
  grifería de bronce, campana oculta.
- **Balcón:** parrilla de acero inoxidable con mesada de granito negro, comedor exterior para 6,
  sofá exterior, sillones de rattan, macetas con plantas subtropicales.
- **Dormitorio:** cama king con respaldo tapizado, dos mesas de luz de roble, placard de roble
  piso a techo, alfombra de lana, cortina sheer.
- **Baño:** Calacatta en paredes, vanitory flotante de roble, dos bachas de apoyo, espejo
  retroiluminado, grifería de bronce, shower de vidrio.

---

## 4. Luz — golden hour por defecto

**[REGLA | 2026-10-21]** Si el pedido no especifica otra luz, **es golden hour.** Sin excepción.

### Golden hour canónica del sitio

| Parámetro | Valor |
|---|---|
| Altura del sol | **6–8°** sobre el horizonte |
| Azimut | **255–262° (OSO)** |
| Temperatura | 2700–3000 K en interiores, 3200–3600 K en el exterior |
| Dirección | **Rasante lateral desde el oeste**, nunca frontal por el balcón |

> ⚠️ **Regla de sitio [HECHO | 2026-10-20]:** el balcón mira al **NE (47°)** y el sol se pone al
> **OSO**. El sol **no entra de frente por el balcón**. La fachada queda en sombra cálida y recibe
> luz rasante por el lateral oeste. El cielo sobre el río va en **crepúsculo cálido, sin disco
> solar visible**. Cualquier render con un sol poniéndose sobre el río está mal para este sitio.

### Variantes permitidas (sólo si se piden)

| Variante | Uso |
|---|---|
| `neutral-day` | Día nublado luminoso, como INT- C / INT- E de Costa Posadas |
| `blue-hour` | Crepúsculo azul, luces interiores encendidas |
| `night` | Nocturno con ciudad iluminada |

---

## 5. Cámara y óptica

- **24 mm** tilt-shift, verticales perfectamente corregidas, dos puntos de fuga.
- Altura de ojo **1,60 m** en interiores; **1,65 m** en balcón.
- Regla de tercios, sin fisheye, sin gran angular extremo.
- Profundidad de campo suave sólo en el fondo (ventanal y ciudad).

---

## 6. Acabado — "dreamina hiperrealista"

Fotografía de arquitectura editorial, tipo Architectural Digest:

- Microdetalle real: porosidad del porcelanato, veta de la piedra, grano de la madera, fibras
  del bouclé, huellas de uso mínimas.
- Grano fotográfico sutil y leve caída de nitidez en los bordes.
- Reflejos finos y correctos en vidrio, piedra y piso.
- Exposición neutra, negros con detalle, sin oversaturation.

**Prohibido:** look CGI plástico, videogame, render de SketchUp, denoise agresivo que aplana,
HDR con halos, nitidez excesiva de smartphone.

---

## 7. Prohibiciones de consistencia

Un render se rechaza si aparece cualquiera de estas:

1. **Otra arquitectura:** columnas nuevas, arcos, vigas vistas, ventanas, puertas o ambientes
   que no existen en el plano.
2. **Otro piso:** madera en tablas dentro del living (el interior es porcelanato gran formato).
3. **Otra carpintería:** ventanas de aluminio natural, blanco o madera; perfiles anchos.
4. **Otra paleta:** grises fríos, azules, verdes saturados, dorados brillantes.
5. **Otra luz:** sol frontal por el balcón, disco solar sobre el río, atardecer violeta.
6. **Otro inmueble:** cualquier elemento que remita a otra torre o a una casa.
7. **Contaminación:** gente, mascotas, texto, logos, watermark, interfaz, carteles.
8. **Clutter:** objetos de más, decoración recargada, plantas de plástico visibles.

---

## 8. Cómo se aplica

- **Prompts:** `web/stills/PROMPTS.md` toma de acá el bloque de estilo y las prohibiciones.
- **Generación:** `herramientas/still_living.py` arma el prompt desde `PROMPTS.md` y usa
  `--luz golden` (por defecto) | `neutral-day` | `blue-hour`.
- **Geometría:** siempre desde el par control+depth del living o desde el render del visor.
  Nunca inventar la planta.
- **Verificación:** antes de aceptar un still, compararlo contra la referencia #1.
- **Entrega [REGLA | 2026-10-21]:** toda imagen generada se **muestra en el chat**, dentro de la
  respuesta, en el mismo turno en que se produce — no alcanza con dejarla en disco ni con
  nombrar el archivo. Siempre acompañada de: el enlace al archivo, el prompt usado
  (`stillN_vM_prompt.txt`) y una lectura breve de qué salió y qué se aparta del canon.

---

## 9. Bitácora

- **[DECISIÓN | 2026-10-21]** Se adopta `render_fotorrealista_definitivo_unidad_a.jpg` como
  referencia maestra de acabado, y los `INT- C` / `INT- E` de Costa Posadas como referencia de
  materiales, mobiliario de balcón y luz neutra.
- **[DECISIÓN | 2026-10-21]** Golden hour es el valor por defecto de todo render del proyecto.
- **[CONFLICTO RESUELTO | 2026-10-21]** `INT- C` (Costa Posadas) muestra piso de madera en tablas
  dentro del living; la referencia #1 y `PROMPTS.md` muestran porcelanato gran formato. **Gana el
  porcelanato** para el interior del Depto A; la madera se reserva al deck del balcón.
- **[CONFLICTO RESUELTO | 2026-10-21]** `INT- E` muestra baranda con remate de madera; la
  referencia #1 y el modelo 3D usan vidrio laminado sin remate. **Gana el vidrio sin remate.**
- **[DECISIÓN | 2026-10-21]** Se adopta `Desktop\animacion edificio\Imagenes\` como **fuente de
  verdad** del proyecto. Reemplaza a los `INT- C` / `INT- E` de Costa Posadas, que quedan como
  referencia secundaria de atmósfera.
- **[CORRECCIÓN | 2026-10-21]** El balcón real (`balcon.png`) contradice lo que se había supuesto:
  - Piso de **porcelanato gran formato brillante**, no deck de madera.
  - **Columnas de hormigón visto** gris, no muros blancos.
  - Mobiliario de **mimbre/rattan con almohadones blancos** y puf tejido.
  - **Plantas en macetas individuales. No existen canteros ni canteros corridos.**
  - El **río es agua abierta**: no hay islas, bancos de arena ni islotes frente al edificio.
- **[CORRECCIÓN | 2026-10-21]** La parrilla va **empotrada en el extremo derecho del balcón**, con
  mesada de granito negro. Si desaparece en un render, el render está mal.
- **[REGLA | 2026-10-21]** Nunca usar una imagen de otro inmueble como base de img2img con fuerza
  alta: el modelo rellena los huecos e inventa arquitectura. Para el balcón, base = `balcon.png` y
  fuerza ≤ 0,6.
