# GUION Y BIBLIA TÉCNICA — REEL 02 "CAMINO A CASA" (GOLDEN RETRIEVER · TORRE EDMÓN)

> **Formato:** Vertical **`9:16`** · `24 fps CFR` · Duración estimada: **`~68 s`** (Intro `4,2 s` + 8 secuencias de `7,5 s` con crossfade `0,5 s` + Outro `4,5 s`).
> **Cumplimiento obligatorio:** [BRIEF_REEL_TORRE_EDMON_9x16.md](file:///C:/Proyecto%20Antigravity%20Edmon/_ground/BRIEF_REEL_TORRE_EDMON_9x16.md) + Candados P0 V135 de `AGENTS.md`.
> **Entregables:** `C:\Users\enlac.DESKTOP-21V7ONG\OneDrive\Desktop\videos proyecto\Reel_02_Golden\`

---

## 0. Asset Fijo del Perro (Consistencia Obligatoria en TODAS las Tomas)
- **Archivo maestro:** `Reel_02_Golden\00_asset_perro\golden_retriever_canonico.jpg`
- **Ficha de identidad fija (NO cambiar entre secuencias):**
  - Raza: **Golden Retriever adulto grande** (macho, porte noble y atlético).
  - Pelaje: dorado miel cálido (`#C69553`–`#E2BF84`), pecho y cola plumosa ligeramente más claros.
  - Rasgo distintivo fijo: **collar de cuero marrón tabaco con pequeña chapa circular de bronce dorada** (sin texto legible artificial).
  - Expresión: feliz, orejas caídas suaves, boca ligeramente abierta con sonrisa alegre natural.
- **Mecanismo técnico:** en cada generación `gflow image i2i --model nano3` se pasan **DOS referencias fijas**: `--ref <captura_V154>` + `--ref <golden_retriever_canonico.jpg>`, garantizando la geometría exacta de Posadas/Torre Edmón Y el mismo perro exacto en las 8 tomas.

---

## 1. Logos Oficiales y Reglas Duras Aplicadas
- **Intro (`4,2 s`):** `Edmond-removebg-preview.png` emergiendo entre las hojas que se corren de `Gotas de lluvia entre hojas tropicales.png` + `POSADAS · COSTANERA`.
- **Outro (`4,5 s`):** `Inmobiliaria_Rio_Parana_dorado_sin_fondo-removebg-preview.png` con barrido dorado + `POSADAS · COSTANERA`.
- **Tráfico real:**
  - Calle de acceso (Roque González): **muy poco tráfico** (fondo de calle).
  - Calle Rocha: **0 vehículos** (paseo peatonal angosto).
- **Cero humo / cero parrillas extra:** solo parrilla fija de obra sin humo (lo único permitido con vapor sutil es el mate).
- **Cartel exterior:** único `TORRE / EDMON` fijo en el relieve del tanque (cero duplicados ni texto flotante).

---

## 2. Desglose de Secuencias, Óptica, Cámaras y Micro-Guiones (`0–8 s`)

| # | Secuencia | Fuente V154 (glTF Y-up) | Lente / Plano | Movimiento de Cámara | Iluminación (DoP / K) | Micro-guion `0–8 s` |
|---|---|---|---|---|---|---|
| **S1** | **Parque Paraguayo · Estatua Mariscal Solano López** | `pos: [62, 1.8, 114]` → `target: [74, 2.2, 98]` | `24 mm` rect., plano medio bajo (altura perro) | *Tracking lateral* suave acompañando el trote | Golden hour cálida filtrada por lapachos y palmeras | El Golden corre feliz sobre la vereda ancha del parque pasando al lado del monumento de Solano López; peatones sonríen al verlo. |
| **S2** | **Cruce junto al Monolito / Obelisco** | `pos: [68, 1.4, 86]` → `target: [80, 3.0, 74]` | `24 mm` rect., plano entero | *Dolly-in* suave a baja altura + leve giro | Golden hour lateral | Se detiene junto al monolito de piedra roja y palmeras, gira la cabeza atento mirando a ambos lados antes de cruzar seguro hacia el edificio. |
| **S3** | **Explanada del Anfiteatro hacia Torre Edmón** | `pos: [52, 2.0, 26]` → `target: [28, 8.0, -8]` | `22 mm` rect., plano general dinámico | *Tracking* frontal-diagonal acompañando su trote | Golden hour dorada | El Golden trota alegre por la explanada frente al anfiteatro y cruza la calle tranquila hacia el edificio; transeúntes se sorprenden y sonríen. |
| **S4** | **Llegada al Portón Abierto y Auto Bajando de EP** | `pos: [44.5, 1.8, -16.5]` → `target: [31.0, 2.2, -11.5]` | `22 mm` rect., plano medio abierto | *Slider* suave lateral derecho→izquierdo | Atardecer cálido (2700K en pórtico) | Con el portón frontal abierto, el perro frena y mira feliz la torre; un auto baja despacio desde la cochera del 1° piso (EP) y el chofer le sonríe desde la ventanilla. *(Calle Roque González casi vacía, calle Rocha 0 autos).* |
| **S5** | **Entrada al Hall PB de Mármol Negro y Ascensor** | `pos: [29.2, 1.6, -10.6]` → `target: [18.5, 1.9, -10.6]` | `18 mm` rect., plano entero interior | *Gimbal push-in* suave siguiendo al perro | 2700K spots + LED cálido sobre mármol negro | El Golden cruza las puertas de aluminio `#C3C7CA`, el portero en la recepción de piedra lo saluda con una sonrisa cálida y el perro camina contento hacia el ascensor abierto con indicador `PB`. |
| **S6** | **Llegada al Piso 10 · Living y Comedor** | `pos: [24.2, 34.7, -11.8]` → `target: [16.5, 34.4, -14.0]` | `18 mm` rect., plano medio | *Tracking* suave acompañando su ingreso | Golden hour + 2700K garganta LED | Sale tranquilo hacia el living del piso 10, pasa ágil junto a la mesa servida (con mate y termo, flores, tablet) rumbo a la puerta-ventana abierta al balcón. |
| **S7** | **Balcón P10 · Gran Sillón Exterior** | `pos: [23.8, 34.8, -14.2]` → `target: [19.8, 34.4, -22.0]` | `20 mm` rect., plano medio cálido | *Arc dolly* lento acercándose | Golden hour rasante | Sale al balcón con baranda de vidrio y aluminio `#C3C7CA`, se sube cómodo y se tira feliz sobre el gran sillón exterior apoyando la cabeza en sus patas mientras mira el río. |
| **S8** | **Horizonte del Paraná · Velero con Spinnaker** | `pos: [22.4, 35.0, -14.7]` → `target: [19.8, 34.3, -28.0]` | `20 mm` rect., POV balcón hacia río | *Dolly-in* sereno sobre la baranda | Puesta de sol dorada sobre Encarnación | Desde su mirada (borde del sillón, mate y termo en mesita lateral), un velero elegante con su **spinnaker desplegado** navega majestuosamente sobre el río Paraná dorado frente a Encarnación. |
