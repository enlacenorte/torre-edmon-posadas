"""Inventario completo de kury_clean.dxf con ezdxf: textos, cotas, bloques, capas.
Salida: ../data/dxf_inventario.json
"""
import json, sys, collections
from pathlib import Path
import ezdxf

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
DXF = ROOT.parent / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf"
OUT = ROOT / "data"; OUT.mkdir(exist_ok=True)

doc = ezdxf.readfile(DXF)
msp = doc.modelspace()
print("DXF", doc.dxfversion, "units($INSUNITS)=", doc.header.get("$INSUNITS"))

types = collections.Counter(e.dxftype() for e in msp)
print("Tipos:", dict(types))

texts, dims, inserts = [], [], []
layer_count = collections.Counter()
for e in msp:
    layer_count[e.dxf.layer] += 1
    t = e.dxftype()
    if t in ("TEXT", "MTEXT"):
        txt = e.dxf.text if t == "TEXT" else e.plain_text()
        p = e.dxf.insert
        texts.append({"t": txt.strip(), "x": round(p.x, 3), "y": round(p.y, 3), "layer": e.dxf.layer,
                      "h": round((e.dxf.get("height", 0) if t == "TEXT" else e.dxf.get("char_height", 0)) or 0, 3)})
    elif t == "DIMENSION":
        try:
            m = e.get_measurement()
            m = round(m if isinstance(m, (int, float)) else abs(m), 3)
        except Exception:
            m = None
        d1, d2 = e.dxf.get("defpoint2"), e.dxf.get("defpoint3")
        dims.append({"m": m, "override": e.dxf.get("text", ""), "layer": e.dxf.layer,
                     "p1": [round(d1.x, 3), round(d1.y, 3)] if d1 else None,
                     "p2": [round(d2.x, 3), round(d2.y, 3)] if d2 else None,
                     "txtpos": [round(e.dxf.text_midpoint.x, 3), round(e.dxf.text_midpoint.y, 3)] if e.dxf.hasattr("text_midpoint") else None})
    elif t == "INSERT":
        p = e.dxf.insert
        inserts.append({"block": e.dxf.name, "x": round(p.x, 3), "y": round(p.y, 3), "layer": e.dxf.layer,
                        "rot": round(e.dxf.get("rotation", 0), 1),
                        "sx": round(e.dxf.get("xscale", 1), 3), "sy": round(e.dxf.get("yscale", 1), 3)})

# textos dentro de bloques (rótulos de locales suelen estar en bloques)
block_texts = []
for ins in msp.query("INSERT"):
    try:
        for v in ins.virtual_entities():
            if v.dxftype() in ("TEXT", "MTEXT"):
                txt = v.dxf.text if v.dxftype() == "TEXT" else v.plain_text()
                p = v.dxf.insert
                block_texts.append({"t": txt.strip(), "x": round(p.x, 3), "y": round(p.y, 3), "block": ins.dxf.name})
    except Exception:
        pass

json.dump({"types": types, "layers": layer_count, "texts": texts, "block_texts": block_texts,
           "dims": dims, "inserts": inserts}, open(OUT / "dxf_inventario.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1, default=dict)
print(f"textos={len(texts)} textos_en_bloques={len(block_texts)} cotas={len(dims)} inserts={len(inserts)}")
print("Bloques más usados:", collections.Counter(i['block'] for i in inserts).most_common(25))
