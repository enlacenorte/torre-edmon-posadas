# AGENTS.md — REGLAS DE OPERACIÓN OBLIGATORIAS

> **Alcance:** toda sesión de DeepSeek Harness en esta máquina (`i5-6400`, **7,70 GB RAM**, GPU integrada).
> **Origen:** bloqueo total del sistema por agotamiento de memoria (2026-10-20). Ver `sistema/TELEMETRIA.md`.
> **Carácter:** reglas duras, no sugerencias. Si una acción las viola, **no se ejecuta**: se informa y se propone alternativa.
> **Vigencia:** todos los proyectos, no sólo éste.

---

## R0 — REGLA MADRE

**Ninguna operación puede comprometer más memoria que la que el sistema puede sostener.**

Antes de cualquier tarea pesada se aplica esta cuenta:

```
5,25 GB  = margen libre real (7,70 − Windows − DSH − Blender en reposo)
−1,50 GB = reserva de seguridad intocable
= 3,75 GB de techo absoluto para escenas y procesos de trabajo
```

Si la operación proyectada no entra en **3,75 GB**, se rechaza.

---

## R1 — INSTANCIA ÚNICA DE BLENDER

1. **Prohibido** lanzar una segunda instancia de Blender (ni `-b`, ni `--background`, ni subprocess)
   mientras la GUI del usuario esté abierta.
2. **Prohibido** usar `subprocess`/`Popen` para abrir Blender, FreeCAD, LibreOffice u otro programa
   de escritorio pesado desde el Python de Blender.
3. Si hace falta análisis en segundo plano: **se pide permiso**, se cierra la GUI primero y se
   vuelve a abrir después. Nunca simultáneo.

## R2 — LÍMITE DE CARGA DE ARCHIVOS

| Tamaño del archivo | Acción permitida |
|---|---|
| ≤ 50 MB | Carga directa normal. |
| 50–250 MB | Carga con advertencia; medir memoria antes y después. |
| 250–500 MB | **Sólo metadatos** (cabecera, índice, lectura por bloques). Nunca importar entero. |
| > 500 MB | **Prohibido cargar.** Se inspecciona por metadatos o se procesa fuera de línea. |

**Caso concreto prohibido:** `costa_posadas_base.blend` (1,9 GB, 183.774 objetos) **no se abre nunca**
en esta máquina. Se consulta su índice con `bpy.data.libraries.load()` (no carga geometría) o se
re-importa el `.skp` por colecciones en archivos chicos.

## R3 — PRESUPUESTO DE ESCENA

- Escena de trabajo: **≤ 2,5 GB** residentes. Nunca más de 3,75 GB.
- Objetos por escena: **≤ 15.000**. Más que eso → dividir por planta/ambiente.
- Mallas: millones de caras sólo por partes, nunca el edificio completo.
- Texturas: **máximo 2K**. Prohibido 4K/8K.
- Subdivisión: niveles ≤ 2. Prohibido hair, volúmenes y displacement pesado en escenas grandes.

## R4 — CONCURRENCIA

1. **Un solo trabajo pesado a la vez.** Termina uno, empieza el siguiente.
2. **Máximo 1 trabajo en segundo plano** (`job_*`), y se cancela en cuanto cumple su función.
3. Prohibido en paralelo: Blender + render + conversión Office + indexado + antivirus.
4. Prohibido el fan-out masivo (workflows con muchos subagentes) en esta máquina.
5. Antes de lanzar algo pesado: `job_list` para verificar que no hay nada corriendo.

## R5 — CONTROL DE MEMORIA ANTES Y DESPUÉS

**Antes** de tocar Blender o cualquier archivo > 50 MB:

```powershell
(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB   # GB libres
```

- **< 1,5 GB libres** → abortar la operación y avisar.
- **< 2,0 GB libres** → sólo tareas livianas.

**Después:** verificar que la memoria volvió al nivel previo. Si no, cerrar lo que quedó abierto.

## R6 — RENDER

| Uso | Resolución | Motor | Muestras |
|---|---|---|---|
| Vista previa / look-dev | 1280×720 | EEVEE Next | — |
| Iteración | 1920×1080 | EEVEE Next | 64 |
| Final | 1920×1080 (máx. 2560 de ancho) | Cycles **CPU**, 3 hilos | 128–256 + denoise |

- **Prohibido 4K/8K**, prohibido Cycles GPU (no hay GPU dedicada), prohibido `--threads 4`
  (deja la máquina inusable).
- Toda animación se valida primero con *viewports* del render, no con el render completo.

## R7 — HERRAMIENTAS LIVIANAS PRIMERO

Orden de preferencia para inspeccionar material:

1. Lectura de texto / cabeceras binarias (Python, `read`, `grep`).
2. Parseo específico del formato (PDF, DXF, ZIP, imágenes).
3. Importación parcial en Blender.
4. Importación completa — **último recurso**, y sólo si R2 lo permite.

Nunca abrir un archivo en un programa para "ver qué tiene" si se puede leer su estructura.

## R8 — HIGIENE DE ARCHIVOS Y PROCESOS

- Los proyectos y temporales viven en **D:** (1,6 TB libres). C: está casi lleno (4,4 GB).
- Configurar el directorio temporal de Blender en D:.
- Borrar logs, previews y `.blend1` de trabajo al cerrar cada etapa.
- Al terminar la sesión: ningún proceso de Blender, Python o Node colgado.

## R9 — CONFIRMACIÓN OBLIGATORIA

Se debe **pedir confirmación explícita** antes de:

- Abrir un archivo > 250 MB.
- Lanzar cualquier proceso en segundo plano.
- Iniciar un render de más de 5 minutos.
- Ejecutar más de 3 operaciones pesadas seguidas.

## R10 — SI EL SISTEMA SE PONE LENTO

1. Detener de inmediato lo que se está ejecutando.
2. Cerrar Blender y cualquier proceso propio.
3. Informar al usuario qué se estaba haciendo y cuánta memoria se consumía.
4. No reintentar la misma operación igual: reformularla en partes más chicas.

---

## CHECKLIST RÁPIDO (antes de cada acción pesada)

```
[ ] ¿Hay una sola instancia de Blender?
[ ] ¿El archivo pesa menos de 250 MB?
[ ] ¿Hay más de 1,5 GB de RAM libre?
[ ] ¿Es la única tarea pesada en curso?
[ ] ¿Conozco cómo cortar la operación si se traba?
```

Si alguna respuesta es **no** → no se ejecuta.

---

## R11 — MEMORIA PERSISTENTE: BÓVEDA DE OBSIDIAN

La bóveda **es el cerebro y la memoria del ecosistema** en este equipo, no un archivo accesorio.

**Ruta canónica:** `D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana`

Obligaciones:

1. **Leer primero.** Antes de rehacer cualquier análisis, buscar en la bóveda si ya existe:
   `Edificio Edmond\`, `Fideicomiso Kuri\`, `00 - Dashboard\🧠 Memoria IA.md`,
   `01 - Proyectos\Estandares y Guias\`.
2. **Escribir siempre.** Todo hallazgo, corrección, decisión o norma nueva se registra en la bóveda,
   además del entregable local.
3. **Respetar la convención de proveniencia:** toda afirmación lleva
   `[HECHO | fecha]`, `[DECISIÓN | fecha]`, `[HIPÓTESIS EN CUARENTENA | fecha]` o `[REGLA | fecha]`.
4. **Frontmatter YAML** en las notas nuevas (`title`, `category`, `author`, `version`, `updated`, `tags`).
5. **No reescribir notas ajenas**: para actualizar, editar y añadir sección fechada; nunca borrar historia.

---

## NOTA PARA EL USUARIO

Este archivo se aplica automáticamente a los proyectos que se abran en
`D:\Proyecto Deepseek Torre Edmon`. Para que rija en **todos** los proyectos futuros,
copiarlo a la carpeta de cada nuevo proyecto (o pegarlo en el primer mensaje de la sesión).
