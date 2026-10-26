# TELEMETRÍA DEL SISTEMA — 2026-10-20

> Relevamiento de hardware y software de la máquina donde corre DeepSeek Harness,
> realizado a raíz del bloqueo por agotamiento de memoria (la máquina reinició).
> Datos obtenidos vía WMI/CIM y lectura directa de archivos.

---

## 1. HARDWARE

| Componente | Valor | Comentario |
|---|---|---|
| **CPU** | Intel Core i5-6400 @ 2.70 GHz | 4 núcleos / 4 hilos, sin SMT. Arquitectura 2015. |
| **RAM** | **8,0 GB** (7,70 GB visibles) — 1 módulo 2133 MHz | Un solo canal. **Este es el límite duro de todo.** |
| **GPU** | Intel HD Graphics 530 (integrada) | VRAM 1,0 GB **compartida con la RAM**. |
| **Almacenamiento C:** | 111,7 GB total — **4,4 GB libres** | Casi lleno. Afecta pagefile y actualizaciones. |
| **Almacenamiento D:** | 1.863 GB total — 1.605 GB libres | Sano. Es donde deben vivir los proyectos. |
| **SO** | Windows 10 Pro 19045, 64 bits (instalado 07/04/2022) | |
| **Pagefile** | `D:\pagefile.sys` — **4.864 MB asignados**, automático | Insuficiente para picos de 3+ GB. |
| **Memoria virtual total** | 12,4 GB (RAM + pagefile) | Techo real del sistema. |

### Capacidad gráfica
- GPU **integrada**, sin aceleración dedicada: **Cycles GPU no es viable**.
- EEVEE usa la iGPU; renders 4K/8K con muestras altas **no son realistas** en esta máquina.
- La VRAM (1 GB) sale de los mismos 8 GB de RAM: cada textura grande resta memoria al sistema.

---

## 2. SOFTWARE

| Software | Versión | Estado |
|---|---|---|
| Blender | 4.2.16 LTS (`C:\Program Files\Blender Foundation\Blender 4.2`) | Conectado por MCP vía add-on 1.8 (protocolo 14) |
| Node.js | v22.15.0 | Runtime de DSH |
| DeepSeek Harness | checkout en `D:\Deepseek\resources\app.asar\dsh` | GUI web en 127.0.0.1 |
| Python | bundled DSH (numpy, pandas, Pillow, openpyxl, python-docx, python-pptx) | Para Office y análisis |
| PowerShell | 5.1.19041 | Disponible |

### Estado del entorno
- Bibliotecas de assets de Blender (Poly Haven / Sketchfab / Poly Pizza): **desactivadas**.
- Generadores 3D (Tripo, Hunyuan3D, Hyper3D, Meshy): **desactivados**.
- Add-on `sketchup_importer` instalado pero **no registrado** (importar `.skp` requiere activarlo).

---

## 3. DIAGNÓSTICO DEL BLOQUEO

### Qué pasó
1. Blender del usuario abierto con una escena normal: **~0,4 GB**.
2. El agente lanzó un **segundo** proceso de Blender (`-b`) para inspeccionar
   `costa_posadas_base.blend` (**1,9 GB**, 183.774 objetos).
3. Ese segundo proceso llegó a **3,1–3,3 GB** de memoria residente.
4. Se sumó `pwsh` + DSH + servicios de Windows.
5. Total demandado ≈ **8,2–8,6 GB** sobre 7,70 GB físicos → *thrashing* de pagefile,
   el sistema dejó de responder y **reinició** (uptime posterior: 3 minutos).

### Causa raíz
**Dos instancias de Blender + un archivo de 1,9 GB no entran en 8 GB de RAM.**
No fue un error de Blender: fue una decisión de operación que ignoró el presupuesto de memoria.

### Cálculo del presupuesto (referencia permanente)

```
RAM física disponible .................. 7,70 GB
Windows 10 + servicios ................. 1,80 GB
DSH (node + MCP + GUI) ................. 0,25 GB
Blender GUI en reposo .................. 0,40 GB
----------------------------------------------------
Margen realmente libre para trabajo .... 5,25 GB
Reserva de seguridad (no tocar) ........ 1,50 GB
----------------------------------------------------
PRESUPUESTO MÁXIMO DE ESCENA ........... 3,75 GB
```

Una escena de proyecto debe quedar **por debajo de 2,5 GB** para que el render
y el viewport no empujen al sistema al límite.

---

## 4. ESTADO DEL MATERIAL DEL PROYECTO

| Recurso | Tamaño | ¿Cargable? |
|---|---|---|
| `costa_posadas_base.blend` | **1,9 GB** | **NO** — requiere ~3,2 GB sólo para abrir. Prohibido en esta máquina. |
| `Costa Posadas-Modelo 3D.skp` | 63 MB | Sí, pero explota en 183k objetos al importar. Importar por colecciones. |
| `kury_clean.dxf` | 18,6 MB | Sí como texto (parseo), nunca como escena completa. |
| `PLANTA TIPO.pdf` | 0,4 MB | Sí. |
| `333.jfif` | 2,2 MB | Sí. |

Existe **1,6 TB libres en D:**, por lo que el espacio de disco no es el problema:
el recurso escaso es la memoria.

---

## 5. ACCIONES DE MITIGACIÓN RECOMENDADAS (hardware/OS)

No requieren comprar nada, salvo la primera:

1. **Ampliar RAM a 16 GB** (segundo módulo de 8 GB). Es la única solución de fondo:
   duplica el techo y además habilita doble canal (mejora notable en Blender).
2. **Ampliar el pagefile a 12–16 GB fijos en D:** (hoy 4,8 GB automáticos).
   Evita el congelamiento total ante un pico: degrada rendimiento en lugar de tumbar el sistema.
3. **Liberar espacio en C:** (4,4 GB libres es crítico). Mover cachés y temporales a D:.
4. **Fijar el directorio temporal de Blender en D:** (`BLENDER_USER_CONFIG` / preferencias).
5. Activar `sketchup_importer` sólo cuando se vaya a importar, y hacerlo por partes.

---

*Telemetría generada automáticamente. Los valores de memoria son los del momento de la medición
y varían con las aplicaciones abiertas.*
