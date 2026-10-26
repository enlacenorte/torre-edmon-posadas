import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(ROOT / "data" / "unidad_a_medicion_dxf.json", encoding="utf-8"))
keep = ("c-PISOS", "A_Mampostería", "A_Revoques", "0.3", "--03", "0.2")
for p in sorted([p for p in d["polys"] if p["unidad"] == "A" and p["layer"] in keep], key=lambda p: -p["area"]):
    print(f"{p['layer']:16s} {p['area']:7.2f} m2  {p['w']:5.2f}x{p['h']:5.2f}  c=({p['cx']},{p['cy']}) n={p['n']}")
