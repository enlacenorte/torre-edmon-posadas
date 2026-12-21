"""Extrae del canon V135 los datos de puertas/portones que el visor anima (V136).

No usa Blender: lee el canon JSON, las plantas vectorizadas y el geojson de puertas,
y escribe visor_maestro_edmon/canon/puertas_animadas_v136.json.
El visor (v136/puertas.js) busca en la malla horneada las hojas fijas y las reemplaza por hojas animadas.
"""
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAESTRO = ROOT / "visor_maestro_edmon"
CANON = json.loads((ROOT / "_ground/CANON_DEFINITIVO/01_GEOMETRIA_MAESTRA_V135.json").read_text(encoding="utf-8"))
VEC = ROOT / "_ground/V130/plantas_vectorizadas"
BUILDER = (ROOT / "140_construir_maestro_v135.py").read_text(encoding="utf-8")

npt = CANON["niveles_npt"]
env = CANON["tower_envelope"]

# --- puertas interiores (mismo criterio que el constructor) ---
m = re.search(r"DOOR_OVERRIDES = (\{.*?\n    \})", BUILDER, re.S)
overrides = ast.literal_eval(m.group(1).replace("\r", ""))
puertas = json.loads((MAESTRO / "canon/puertas_v111_snapped.geojson").read_text(encoding="utf-8"))
EXCL = {"PTA_COMUN_BALCON_TEC", "PTA_COMUN_ESCALERA", "PTA_COMUN_ASC_SERV", "PTA_A_ASC_PALIER", "PTA_B_ASC_PALIER"}
interiores = []
for f in puertas["features"]:
    pid = f["properties"]["id"]
    if pid in EXCL:
        continue
    p0, p1 = overrides.get(pid, tuple(map(tuple, f["geometry"]["coordinates"][:2])))
    interiores.append({"id": pid, "p0": list(p0), "p1": list(p1), "h": float(f["properties"].get("altura_m", 2.10)),
                       "hoja": "COCINA_LAV" not in pid})
interiores.append({"id": "PTA_B_INGRESO_CIRC", "p0": [6.06, 7.95], "p1": [7.05, 7.95], "h": 2.10, "hoja": True})

# --- portones y vidrios de frente (plantas vectorizadas) ---
portones, vidrios = [], []
for lv in ("SS", "PB", "EP"):
    doc = json.loads((VEC / f"{lv}.geojson").read_text(encoding="utf-8"))
    for f in doc["features"]:
        pr = f["properties"]
        if f["geometry"]["type"] != "Polygon":
            continue
        ring = f["geometry"]["coordinates"][0]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        box = {"x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys)}
        if pr.get("tipo") == "porton_lm":
            portones.append({"id": pr.get("id"), "nivel": lv, **box, "z0": float(pr["z0"]), "z1": float(pr["z1"])})
        elif pr.get("tipo") == "vidrio_frente" and pr.get("id") in ("PB_VIDRIO_HALL_PRINCIPAL", "PB_VIDRIO_HALL_SERVICIO"):
            vidrios.append({"id": pr["id"], **box, "z0": float(pr["z0"]), "z1": float(pr["z1"]), "doors_y": pr.get("doors_y")})

out = {
    "version": "V136",
    "generado_por": "tools/extraer_puertas_v136.py",
    "niveles": {k: npt[k] for k in ["SS", "PB", "EP"] + [f"P{i}" for i in range(1, 14)]},
    "paso_piso": npt["paso_piso_tipo_m"],
    "interiores": interiores,
    "balcon": {"y_gl": env["y_north_glazing"], "segmentos": [[11.15, 12.56], [16.35, 17.76]], "niveles": [f"P{i}" for i in range(1, 14)]},
    "portones": portones,
    "vidrios_hall": vidrios,
    "nucleos": {k: {"x": v["x_range"], "y": v["y_range"]} for k, v in CANON["vertical_cores_plumb"].items()},
    "terraza": {
        "z": npt["TERRAZA_P14"],
        "no_ir": [{"id": "pileta", "x": [9.60, 19.30], "y": [10.85, 14.95]}],
    },
}
dest = MAESTRO / "canon/puertas_animadas_v136.json"
dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"OK {dest} · interiores={len(interiores)} portones={len(portones)} vidrios={len(vidrios)}")
