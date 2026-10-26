# ESTADO — Primer still del living (gemini-3-pro-image)

**Fecha:** 2026-10-20 · **Estado:** BLOQUEADO por entorno, no por el proyecto.

---

## Qué pasó

`pwsh` no arranca en esta máquina: **5 de 5 intentos** terminan en `0xC0000142`
(STATUS_DLL_INIT_FAILED), sin una sola línea de salida, incluso con un comando trivial
(`"test"`). Las herramientas que no lanzan procesos (lectura de archivos, búsqueda) funcionan
normal, así que no es el sandbox ni el disco.

Consecuencias:

- No se puede medir RAM (R5).
- No se puede lanzar Python → no hay POST a `gemini-3-pro-image`.
- No se puede lanzar un navegador headless → no hay captura del visor.
- Blender MCP también está desconectado (`Could not connect to Blender`).

**El still NO se generó.** No se gastó ninguna llamada paga.

---

## Hallazgo importante — los stills del visor no sirven

Todo lo que hay en `web/stills/` y `web/cap_*.png` son **capturas de pantalla con el overlay
HTML encima** (título, panel "Datos del emplazamiento", barra "Recorrido completo / Área social /
Balcón"). Peor: los tres `*_depth.png` **no son mapas de profundidad**, son la pantalla
"CONSTRUYENDO EL SITIO REAL" — se capturaron antes de que terminara `iniciar()`.

El código del modo depth **sí existe y está bien** (`escena.js`, `matProfundidad` + `?depth`
dentro de `aplicarStill()`). Lo que falta es una captura correcta.

**[HECHO | 2026-10-20]** La bóveda ya tenía el material bueno, en
`D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana\Edificio Edmond\`:

| Archivo | Qué es |
|---|---|
| `control_base_living_frente.png` | Clay render del living — **referencia de geometría** |
| `control_depth_living_frente.png` | Su mapa de profundidad — par válido |
| `render_social_cocina_unidad_a_golden_hour.jpg` | Fotorrealista del social ya terminado |
| `render_cad_exacto_unidad_a_social.jpg` | Fotorrealista del social ya terminado |

> ⚠️ **Antes de pagar una generación nueva, mirá esos dos `.jpg`.** Puede que el still
> buscado ya exista.

Ojo: en la bóveda hay `.png` que en realidad son **webp o jpeg**. El script detecta el MIME
real por magic bytes, porque declararlo mal hace fallar la API.

---

## Qué quedó hecho (en disco, sobrevive al reinicio)

1. **`herramientas/still_living.py`** — pipeline en dos etapas.
   - `--captura`: sirve `web/`, screenshotea `?still=3&captura=1` con Chrome/Edge headless
     (`--use-angle=swiftshader --enable-unsafe-swiftshader`), valida que no sea la pantalla de
     carga y reintenta con 15 s y 30 s de tiempo virtual.
   - `--generar`: arma el prompt desde `PROMPTS.md` §3 + bloque de estilo, manda geometría y
     depth, guarda `living_vN.png` y `living_vN_prompt.txt`.
   - `--ref` / `--depth` permiten saltear la captura y usar el par de la bóveda.
   - Corta por R5 bajo 1,5 GB de RAM, y no gasta la llamada si la referencia está mal.
   - **Nunca se pudo ejecutar.** Sintaxis revisada a ojo, sin verificación real.

2. **`web/index.html`** — modo captura: con `?captura` oculta título, panel de datos, barra y
   estado. Aditivo, no toca escena, poses ni cámara.

3. `PROMPTS.md` y el dossier **no se tocaron** (pedido explícito).

---

## Qué hacer después del reinicio

**Primero**, verificar que el shell volvió:

```powershell
pwsh -Command "$PSVersionTable.PSVersion"
```

Si sale la versión, seguir. Si vuelve `0xC0000142`, el reinicio no alcanzó: hay que reparar la
instalación de PowerShell.

**Camino A (recomendado, sin navegador):** usar el par de la bóveda.

```powershell
$env:GEMINI_API_KEY = "..."
& "C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe" `
  herramientas\still_living.py --generar `
  --ref   "D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana\Edificio Edmond\control_base_living_frente.png" `
  --depth "D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana\Edificio Edmond\control_depth_living_frente.png"
```

**Camino B (encuadre del visor):**

```powershell
python herramientas\still_living.py --captura
python herramientas\still_living.py --generar
```

---

## Reintento tras el reinicio — 20:34

**[HECHO | 2026-10-20 20:34]** La máquina se reinició (la URL del GUI de DSH cambió de
`:53843` a `:49905`). **El problema persiste:** `pwsh` sigue muriendo con `0xC0000142`, sin
salida, incluso con un comando trivial. Blender MCP sigue desconectado. No hay `*.log` de DSH
que registre el fallo.

**[HIPÓTESIS EN CUARENTENA | 2026-10-20]:** el reinicio descarta al sistema operativo como
causa. Que DSH (Electron) funcione, que la lectura de archivos funcione, y que **todo** proceso
hijo muera al inicializar DLL apunta a cómo esta build de DSH lanza procesos en esta máquina —
probablemente el wrapper de sandbox de Windows. No verificado.

**Salida práctica:** `generar_still_living.cmd` en la raíz del proyecto. Doble clic: verifica el
Python del runtime, toma el par de la bóveda y genera. No hace falta tipear nada.

---

## Resuelto el shell, bloqueado por cuota — 2026-10-21

**[HECHO | 2026-10-21]:** La causa de `0xC0000142` era **el sandbox de DSH**, no Windows ni la
máquina. Con acceso pleno (`danger-full-access`) PowerShell 5.1 arranca normalmente. El reinicio
del 20/10 no podía arreglarlo porque no era un problema del sistema operativo. *(Hipótesis de
cuarentena del 20/10 → confirmada.)*

**[HECHO | 2026-10-21]:** La `GEMINI_API_KEY` no sobrevive al reinicio si está definida sólo en la
sesión. En el entorno no hay ninguna variable de credenciales.

**[HECHO | 2026-10-21]:** La key provista autentica correctamente y lista **63 modelos**, entre
ellos `gemini-3-pro-image`, `gemini-3-pro-image-preview`, `gemini-3.1-flash-image`,
`gemini-3.1-flash-lite-image` y `gemini-2.5-flash-image`. Pero **todos los modelos de imagen
responden HTTP 429 con `free_tier_requests, limit: 0`** — no es un límite por minuto, es cuota
cero. Probado con `gemini-3-pro-image` y con `gemini-3.1-flash-image`, mismo resultado.

> **Conclusión:** falta **facturación habilitada** en el proyecto de Google Cloud asociado a la
> key. No es un problema del script ni del prompt. Detalle: la key empieza con `AQ.`, no con
> `AIza`, que es el prefijo de las API keys de AI Studio — conviene confirmar de qué superficie
> salió y generar una en [aistudio.google.com/apikey](https://aistudio.google.com/apikey) con
> facturación activa.

**[SEGURIDAD | 2026-10-21]:** la key quedó escrita en el transcript de la sesión. Conviene
rotarla cuando se resuelva la facturación.

---

## Vista desde el balcón hacia afuera — 2026-10-21 11:30

Pedido: una imagen del balcón mirando hacia el río. **No se pudo generar** (sigue `limit: 0`).

**[HECHO | 2026-10-21]:** El script ahora sirve para cualquiera de los 6 encuadres:
`--still 1..6` elige a la vez la pose del visor y la sección de `PROMPTS.md`. El mapa de
profundidad pasó a ser **opcional** (`--depth none`), y los archivos se nombran por encuadre
(`still4_geo.png`, `still4_v1.png`).

**[HECHO | 2026-10-21]:** La pose 4 del visor (`balcon`) estaba mal compuesta: 55 % de cielo y un
cuarto de terreno, sin baranda ni parrilla en cuadro. Se corrigió a
`p [-0.4, 1.64, 6.05] t [0.9, 1.56, 16.0] fov 58`. La geometría del balcón va de z = 5,93 a
8,70, con la baranda en 8,53.

**[HECHO | 2026-10-21]:** Chrome servía `escena.js` desde caché del perfil persistente, así que
los cambios de pose **no se reflejaban** en la captura (dos capturas con métricas idénticas).
Se corrigió borrando el perfil en cada corrida y con `--disk-cache-size=1`.

**[HIPÓTESIS EN CUARENTENA | 2026-10-21]:** Aun corregida, la vista del visor sigue sin mostrar
baranda ni mobiliario: el balcón aparece muy oscuro y el cielo domina. Puede ser calibración de
la pose, del mobiliario o de la luz del sector; requiere revisión aparte.

**[DECISIÓN | 2026-10-21]:** Para la vista de balcón hacia afuera se usa como referencia de
composición `Kuri\INT- E.jpg` (vista exterior del balcón, Costa Posadas), sin depth. Es la única
referencia válida del encuadre: `control_base_balcon_parrilla.png` está vacía y
`render_edmond_fiel_cad_balcon.png` está casi negra.

---

## Pendiente

- [ ] **Habilitar facturación** en el proyecto de Google (bloqueante único).
- [ ] Generar el still: `herramientas\still_living.py --generar --modelo gemini-3-pro-image --ref … --depth …`
- [ ] Recalibrar la pose 4 del visor (el balcón no se ve).
- [ ] Registrar los hallazgos en la bóveda (R11).
- [ ] Decidir si los renders existentes del living ya satisfacen la necesidad.
- [ ] Rotar la API key expuesta en el chat.
