#!/usr/bin/env python3
"""tags_a_prompt.py — Imprime los tags canonicos del visor 3D como bloque de texto para prompts.

Uso:
  python tags_a_prompt.py            # bloque legible para pegar/leer antes de generar imagenes o videos
  python tags_a_prompt.py --json     # JSON crudo
Fuente: _ground/CANON_DEFINITIVO/04_TAGS_OBJETOS_VISOR.json (espejo escrito por el visor al guardar).
"""
import json
import sys
from pathlib import Path

CANON = Path(__file__).resolve().parents[2] / "_ground" / "CANON_DEFINITIVO" / "04_TAGS_OBJETOS_VISOR.json"


def main() -> None:
    doc = json.loads(CANON.read_text(encoding="utf-8"))
    tags = doc.get("tags", [])
    if "--json" in sys.argv:
        print(json.dumps(tags, ensure_ascii=False, indent=2))
        return
    print(f"# TAGS CANONICOS DEL PROYECTO ({len(tags)}) — aplicar siempre, sin repetir al usuario")
    for t in tags:
        mats = ", ".join(t.get("materiales") or [t.get("material", "?")])
        if t.get("alcance") == "material":
            alc = f"TODOS los elementos de material {mats}"
        else:
            nivel = (t.get("anclaje") or {}).get("nivel_estimado", "")
            alc = f"elemento puntual ({mats}, zona r={t.get('radio_m', 2.5)} m, {nivel})"
        print(f"- [{t.get('id')}] {t.get('nombre', '')}: {alc}\n    {t.get('texto', '')}")


if __name__ == "__main__":
    main()
