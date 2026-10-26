# Torre Edmond — Proyecto Deepseek

Carpeta de trabajo del proyecto. **El documento principal es el dossier.**

## Empezar por acá

| Documento | Qué es |
|---|---|
| **[DOSSIER_TORRE_EDMOND.md](DOSSIER_TORRE_EDMOND.md)** | ⭐ **Dossier maestro.** Todo lo relevado, verificado y corregido. Autosuficiente: alcanza con leerlo para retomar. |
| [AGENTS.md](AGENTS.md) | Reglas de operación obligatorias de esta máquina (R0–R11). |
| [relevamiento/RELEVAMIENTO.md](relevamiento/RELEVAMIENTO.md) | Relevamiento técnico con método y detalle por fuente. |
| [sistema/TELEMETRIA.md](sistema/TELEMETRIA.md) | Hardware, software y diagnóstico del incidente de memoria. |

## Estructura

```
.
├── DOSSIER_TORRE_EDMOND.md     ← documento maestro
├── AGENTS.md                   ← reglas de operación
├── relevamiento/
│   ├── RELEVAMIENTO.md
│   ├── 333_plano.jpg           planta tipo
│   ├── plano_A.png             departamento A
│   ├── plano_A_nucleo.png      núcleo de circulaciones
│   └── superficies_anotado.png lámina oficial de superficies con rótulos ubicados
├── sistema/
│   ├── TELEMETRIA.md
│   └── telemetria.json
└── herramientas/
    ├── pdf_text.py             texto de plots CAD en PDF
    ├── pdf_paths.py            trazos vectoriales de PDF a PNG
    ├── pdf_annotate.py         textos superpuestos al dibujo
    ├── pdf_areas.py            áreas de polígonos de un PDF
    ├── dxf_measure.py          medición de muros y ejes del DXF
    └── replicar_dossier.py     replica el dossier maestro en la bóveda
```

## Sincronización con la bóveda

El dossier vive en dos lugares. **Se edita primero el del proyecto y se replica:**

```powershell
python herramientas\replicar_dossier.py
```

## Tres datos que no hay que olvidar

1. **El ancho de la unidad es 13,62 m**, no 14,00 m.
2. **No abrir `costa_posadas_base.blend`** (1.918 MB): no entra en esta máquina. Usar
   `edificio_edmond_cad_exacto.blend` (935 KB) de la bóveda.
3. **La bóveda de Obsidian es la memoria del proyecto**:
   `D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana`.

---

*Última actualización: 20/10/2026*
