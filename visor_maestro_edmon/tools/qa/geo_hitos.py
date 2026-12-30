#!/usr/bin/env python3
"""
geo_hitos.py — Verificacion geodesica V155:
1. Consistencia de 05_GEO_CANON.json <-> visor_maestro_edmon/canon/geo_canon.json <-> 01_GEOMETRIA_MAESTRA_V135.json.
2. Ausencia de azimut viejo (47.1) o segundo origen (U_LAT0 / 27°21'11.4") en archivos vivos.
3. Precision de hitos (Monolito, Solano Lopez, Anfiteatro, San Roque) respecto de proyeccion ll2xy OSM (<= 1.5 m).
4. Prueba unitaria de efemerides solares NOAA en visor/v136/sol.js (solsticio verano/invierno y ocaso).
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
CANON_GEO = ROOT / r"_ground\CANON_DEFINITIVO\05_GEO_CANON.json"
VISOR_GEO = ROOT / r"visor_maestro_edmon\canon\geo_canon.json"
GEOM_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V135.json"
HITOS_JSON = ROOT / r"visor_maestro_edmon\canon\hitos_v155.json"

ACTIVE_FILES = [
    ROOT / r"_ground\CANON_DEFINITIVO\00_FUENTE_CANONICA_V135.md",
    GEOM_JSON,
    CANON_GEO,
    VISOR_GEO,
    ROOT / "140_construir_maestro_v135.py",
    ROOT / r"visor_maestro_edmon\visor\index.html",
    ROOT / r"visor_maestro_edmon\tools\servir_visor.mjs",
    ROOT / r"visor_maestro_edmon\visor\v136\ext_v151_parque.js",
]

STALE_RE = re.compile(r"47[.,]1\s*°|tower_front_plus_y_azimuth_deg[\"']?\s*[:=]\s*47\.1|-27\.3531667|27°21'11\.4")


def ll2xy(geo: dict, lon: float, lat: float) -> tuple[float, float]:
    o = geo["origen"]
    p = geo["proyeccion_local"]
    az = math.radians(float(geo["orientacion"]["az_plus_y_deg"]))
    dE = (lon - o["lon0"]) * p["m_lon"]
    dN = (lat - o["lat0"]) * p["m_lat"]
    u = dE * math.cos(az) - dN * math.sin(az)
    v = dE * math.sin(az) + dN * math.cos(az)
    c = p["centro_modelo"]
    return c[0] + u + p["dx_anchor_m"], c[1] + v + p["dy_anchor_m"]


def test_sol_js() -> dict:
    # Prueba unitaria en Node con mock minimo de THREE.Vector3/Color
    script = r"""
const { posicionSolarNOAA, horasClaveDia } = await import('file:///C:/Proyecto%20Antigravity%20Edmon/visor_maestro_edmon/visor/v136/sol.js');
const hDic = horasClaveDia({ month: 12, day: 21 });
const dicMed = posicionSolarNOAA({ month: 12, day: 21, hourLocal: hDic.mediodiaH });
const hJun = horasClaveDia({ month: 6, day: 21 });
const junMed = posicionSolarNOAA({ month: 6, day: 21, hourLocal: hJun.mediodiaH });
const dicOcaso = posicionSolarNOAA({ month: 12, day: 21, hourLocal: hDic.ocasoH });
console.log(JSON.stringify({ hDic, dicMed: { az: dicMed.azDeg, el: dicMed.elevDeg }, junMed: { az: junMed.azDeg, el: junMed.elevDeg }, dicOcaso: { az: dicOcaso.azDeg, el: dicOcaso.elevDeg } }));
"""
    # Loader hook para mapear 'three' al archivo vendor real
    loader_code = """
import { pathToFileURL } from 'node:url';
export async function resolve(specifier, context, next) {
  if (specifier === 'three') return { url: pathToFileURL('C:/Proyecto Antigravity Edmon/visor_maestro_edmon/visor/vendor/three.module.js').href, shortCircuit: true };
  return next(specifier, context);
}
"""
    reg_code = (
        "import { register } from 'node:module';\n"
        f"register('data:text/javascript,' + encodeURIComponent({json.dumps(loader_code)}));\n"
    )
    out = subprocess.check_output(
        ["node", "--input-type=module", "-e", reg_code + "\n" + script],
        text=True,
        stderr=subprocess.PIPE,
    ).strip()
    data = json.loads(out.splitlines()[-1])
    ok = (
        abs(data["dicMed"]["el"] - 86.1) < 1.5
        and (data["dicMed"]["az"] < 12 or data["dicMed"]["az"] > 348 or abs(data["dicMed"]["az"] - 180) < 12)
        and abs(data["junMed"]["el"] - 39.2) < 1.5
        and abs(data["dicOcaso"]["az"] - 243.5) < 3.0
    )
    return {"ok": ok, **data}


def main() -> None:
    errors = []
    geo = json.loads(CANON_GEO.read_text(encoding="utf-8"))
    vgeo = json.loads(VISOR_GEO.read_text(encoding="utf-8"))
    geom = json.loads(GEOM_JSON.read_text(encoding="utf-8"))
    hitos = json.loads(HITOS_JSON.read_text(encoding="utf-8"))

    # 1. Consistencia canon
    az = float(geo["orientacion"]["az_plus_y_deg"])
    if abs(az - 6.85) > 0.05:
        errors.append(f"az_plus_y_deg != 6.85: {az}")
    if geo["origen"]["lat0"] != vgeo["origen"]["lat0"] or geo["orientacion"]["az_plus_y_deg"] != vgeo["orientacion"]["az_plus_y_deg"]:
        errors.append("geo_canon.json en visor difiere de 05_GEO_CANON.json")
    if abs(float(geom["geo_verified"]["tower_front_plus_y_azimuth_deg"]) - 6.85) > 0.05:
        errors.append("01_GEOMETRIA_MAESTRA_V135.json tiene azimut distinto de 6.85")

    # 2. Cero residuos de 47.1 o U_LAT0 en archivos vivos
    stale_hits = []
    for p in ACTIVE_FILES:
        if not p.exists():
            errors.append(f"Falta archivo activo: {p}")
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for ln, line in enumerate(txt.splitlines(), 1):
            if "Retira el origen" in line or "corrige el azimut heredado" in line:
                continue
            if STALE_RE.search(line):
                stale_hits.append(f"{p.name}:{ln}: {line.strip()[:100]}")
    if stale_hits:
        errors.append(f"Referencias obsoletas 47.1/U_LAT0: {stale_hits}")

    # 3. Hitos OSM <= 1.5 m
    hitos_report = {}
    for k, h in hitos.get("hitos", {}).items():
        ox, oy = ll2xy(geo, h["lon"], h["lat"])
        mx, my = h["model_xy"]
        err = round(math.hypot(ox - mx, oy - my), 3)
        hitos_report[k] = {"osm_xy": [round(ox, 2), round(oy, 2)], "model_xy": [mx, my], "error_m": err}
        if err > 1.5:
            errors.append(f"Hito {k} excede 1.5 m: {err} m")

    # 4. Efemerides solares
    sol_res = test_sol_js()
    if not sol_res["ok"]:
        errors.append(f"sol.js fallo validacion solar: {sol_res}")

    res = {
        "gate": "geo_hitos_v155",
        "status": "PASS" if not errors else "FAIL",
        "az_plus_y_deg": az,
        "origen": geo["origen"],
        "hitos": hitos_report,
        "sol_noaa": sol_res,
        "errors": errors,
    }
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if not errors else 2)


if __name__ == "__main__":
    main()
