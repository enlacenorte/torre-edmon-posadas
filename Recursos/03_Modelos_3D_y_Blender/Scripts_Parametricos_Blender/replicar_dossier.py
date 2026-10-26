"""Replica el dossier del proyecto en la bóveda de Obsidian, con frontmatter y enlaces.

Uso:  python replicar_dossier.py
Regla: se edita primero el archivo del PROYECTO y se replica hacia la bóveda.
"""
import os
import sys

SRC = r"D:\Proyecto Deepseek Torre Edmon\DOSSIER_TORRE_EDMOND.md"
DST = r"D:\Boveda Obsidian Inmobiliaria\Inmobiliaria Rio Parana\Edificio Edmond\DOSSIER MAESTRO - Torre Edmond.md"

FRONT = """---
title: "Dossier Maestro — Torre Edmond"
category: "Edificio Edmond"
author: "DeepSeek Harness (sesión 2026-10-20)"
version: "1.0.0"
updated: "2026-10-20"
tags:
  - dossier
  - torre-edmond
  - arquitectura
  - metricas
  - continuidad
---

> 📌 **Documento maestro de continuidad.** Espejo de `D:\\Proyecto Deepseek Torre Edmon\\DOSSIER_TORRE_EDMOND.md`.
> Si hay divergencia entre ambos, prevalece el del proyecto: se edita allí primero y se replica acá.

"""

FOOTER = """
---

## 🔗 Ver también

- [[RELEVAMIENTO 2026-10-20 - Estado del Material del Proyecto]]
- [[Grounding_RAG_Arquitectonico_Edificio_Edmond]]
- [[Doble_Auditoria_Arquitectonica_y_Pipeline_Blender]]
- [[Normas de Recursos de Hardware - DeepSeek Harness]]
- [[Normas Operativas y Confinamiento]]
- [[🧠 Memoria IA]]

## 🚩 Estado de confianza de este documento

| Bloque | Confianza |
| :-- | :-- |
| Identidad, actores y ubicación | Alta |
| Programa y circulaciones | Alta |
| Geometría medida (13,62 m y derivadas) | **Alta — medición propia sobre CAD** |
| Superficies oficiales por tipología | **Alta — planilla del estudio** |
| Asignación cubierta / balcón / proyección | Media — deducida por posición, no rotulada por el autor |
| Cotas de ambientes individuales | Media — pendiente de revalidación |
| Altura libre (2,60 m) | Media — falta corte |
| Materiales y terminaciones | Media — intención de proyecto, no pliego |

> ⚠️ **No modelar con 14,00 m de frente.** El ancho real es **13,62 m**.
"""


def main():
    if not os.path.exists(SRC):
        print("no existe el dossier de origen:", SRC)
        return 1
    body = open(SRC, encoding="utf-8").read()
    out = FRONT + body + FOOTER
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    with open(DST, "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("replicado en la bóveda: %s (%d bytes, %d líneas)" % (DST, len(out.encode("utf-8")), out.count("\n") + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
