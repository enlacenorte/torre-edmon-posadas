#!/usr/bin/env python3
"""
qa_canon_v135_guard.py — Compuerta Determinista Anti-Alucinación V109 (Croquis 14/12/2026)
------------------------------------------------------------------------------------------
Valida antes de cualquier script 3D, render o prompt de video/imagen:
  1. `--verify-baseline`: integridad SHA-256 + read-only de costa_posadas_maestro_v107_hd.blend,
     esquema obligatorio de 01_GEOMETRIA_MAESTRA_V109.json, existencia de canon V109 y cuarentena
     limpia de Reels_V111_Hyperreal_Fal y legacy V106.
  2. `--check-script <ruta>`: audita scripts Python o archivos de prompt contra regresiones V109
     (piscina en T, 57 lamas, península 4 butacas, barrotes metálicos, puente enfrente, keyframes
     generativos tipo nano-banana-pro/edit en video).
  3. `--check-text "<texto>"`: audita un prompt inline (y verifica <= 60 palabras con --video-prompt).

Exit codes: 0 = PASS, 2 = BLOCKED.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
MASTER_V107_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\costa_posadas_maestro_v107_hd.blend"
MASTER_V107_SHA256 = "90C1704E2FB155EDAA5F53D418EF4DC89CC7CDFF3987F96ACCCB4F0B7DEE1DC6"
GEOM_V135_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V135.json"
CANON_V135_MD = ROOT / r"_ground\CANON_DEFINITIVO\00_FUENTE_CANONICA_V135.md"
GEO_CANON_JSON = ROOT / r"_ground\CANON_DEFINITIVO\05_GEO_CANON.json"
VISOR_GEO_CANON_JSON = ROOT / r"visor_maestro_edmon\canon\geo_canon.json"
QUARANTINED_ACTIVE_PATHS = [
    Path(r"C:\Torre_Edmon_Studio\04_Aprobados_HD_4K\Reels_V111_Hyperreal_Fal"),
    ROOT / "106_reconstruccion_canonica_alta_densidad_v106.py",
    ROOT / "107_hiperrealismo_nativo_gemini_v106.py",
]

NEGATIVE_CONTEXT_RE = re.compile(
    r"(zero|no|not|sin|cero|prohibid[oa]|omit|never|nunca|except|elimina|reemplaza|negativ|forbidden|lindero|neighbor|parcela\s*17)",
    re.IGNORECASE,
)

FORBIDDEN_PATTERNS_V135 = [
    (
        "V109_OBSOLETE_T_POOL_25M",
        re.compile(r"(piscina\s+(infinita\s+)?en\s+[\"']?T[\"']?|T-shaped\s+(rooftop\s+)?(infinity\s+)?pool|infinity\s+pool\s+25\s*m|25\s*m\s+(T-shaped|infinity))", re.IGNORECASE),
        "V109: Prohibida la piscina infinita en 'T' de 25m. Usar pileta rectangular 3,50x9,00m centrada entre soláriums.",
    ),
    (
        "V109_OBSOLETE_57_SLAT_PERGOLA",
        re.compile(r"(57\s*(lamas|viguetas|-?slat)|p[eé]rgola\s+casetonada\s+blanca|bilateral\s+white\s+coffered\s+concrete\s+pergola)", re.IGNORECASE),
        "V109: Prohibida la pérgola de 57 lamas. Usar galería semicubierta 3,21m con columnas cilíndricas y cubierta de borde curvo (+50,13).",
    ),
    (
        "V109_OBSOLETE_PENINSULA_4_STOOLS",
        re.compile(r"(pen[ií]nsula\s+(desayunadora\s+)?(calacatta\s+)?(de\s+)?2[.,]38|4\s+(butacas|barstools)|waterfall\s+kitchen\s+peninsula)", re.IGNORECASE),
        "V109: Prohibida la península de 2,38x0,90m con 4 butacas. Usar cocina lineal contra espina + barra 0,74m (2 banquetas) + nicho HE.",
    ),
    (
        "V109_METALLIC_RAILING_ON_EDMON",
        re.compile(r"(metal\s+balusters|metallic\s+railing|barandas?\s+met[aá]licas?|barrotes\s+verticales|vertical-picket)", re.IGNORECASE),
        "V109: Prohibidas barandas metálicas o barrotes en Torre Edmon (SIEMPRE vidrio laminado puro h=1,11m).",
    ),
    (
        "V109_BRIDGE_IN_FRONT",
        re.compile(r"(bridge\s+(directly\s+)?in\s+front\s+of|puente\s+(internacional\s+)?enfrente\s+del\s+edificio)", re.IGNORECASE),
        "V135/V155: Prohibido colocar el Puente San Roque González enfrente del edificio (azimut real verificado: 134,7° SE, 127,85° a la derecha de la fachada río +Y y 37,85° desde fachada calle +X).",
    ),
    (
        "GEO_AZIMUTH_CONSISTENCY",
        re.compile(r"(?:tower_front_plus_y_azimuth_deg[\"']?\s*[:=]\s*(?!6\.85\b)[0-9]+(?:\.[0-9]+)?|frente\s*\+Y\s*a\s*47[.,]1)", re.IGNORECASE),
        "V155 GEO_AZIMUTH_CONSISTENCY: El azimut verificado de fachada río (+Y) es 6.85° NNE verdadero (05_GEO_CANON.json); prohibido 47.1°.",
    ),
    (
        "V109_GENERATIVE_VIDEO_KEYFRAME",
        re.compile(r"(nano-banana-pro/edit.*keyframe|Reels_V111_Hyperreal_Fal)", re.IGNORECASE),
        "V109: Prohibido generar keyframes de video con modelos generativos de imagen o referenciar Reels_V111 en cuarentena.",
    ),
    (
        "V109_QUARANTINE_V106_REF",
        re.compile(r"(costa_posadas_maestro_v106_hd|Blender_Studio_Nat_V106|legacy_v105_v106)", re.IGNORECASE),
        "Referencia a artefactos V105/V106 en cuarentena.",
    ),
    (
        "V135_BLACK_ALUMINUM_FRAMES",
        re.compile(r"(marcos?|carpinter[ií]a|frames?|window\s+frames?|aluminium?\s+frames?)[^.\n]{0,40}(negr[oa]s?|black|antracita|anthracite|bronce\s+oscuro)", re.IGNORECASE),
        "V135: la carpinteria de aluminio es aluminio anodizado natural (#C3C7CA), NUNCA negro/antracita.",
    ),
    (
        "V135_NICHO_HE",
        re.compile(r"(nicho\s+(de\s+)?heladera|\bHE\b\s+niche)", re.IGNORECASE),
        "V135: la heladera es de DOS PUERTAS de espalda al muro exterior con la mesada extendida junto a ella (no hay nicho HE).",
    ),
    (
        "V135_ELEVATOR_DOUBLE_DOOR",
        re.compile(r"(ascensor|elevator)[^.\n]{0,40}(doble\s+puerta|double\s+door|puertas\s+opuestas)", re.IGNORECASE),
        "V135: ascensores A y B tienen UNA sola puerta por nivel, cara Sur.",
    ),
    (
        "V135_GRILL_AT_BALCONY_END",
        re.compile(r"parrilla\s+(al\s+final|en\s+el\s+extremo)\s+del\s+balc[oó]n|grill\s+at\s+the\s+(far\s+)?end\s+of\s+the\s+balcony", re.IGNORECASE),
        "V135: la parrilla esta junto a la cocina y a continuacion queda balcon libre (1,16 m).",
    ),
    (
        "V135_GYM_ONLY_TERRACE",
        re.compile(r"(gym|gimnasio)\s+(solo|only)\s+(en\s+)?(terraza|rooftop)", re.IGNORECASE),
        "V135: hay GYM en el Entrepiso (+2,80) ademas del salon/gym de terraza.",
    ),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def is_read_only(path: Path) -> bool:
    return not bool(os.stat(path).st_mode & stat.S_IWRITE)


def verify_baseline() -> dict:
    errors = []
    checks = {}

    # 1. Master V107 blend (immutable environment base)
    if not MASTER_V107_BLEND.exists():
        errors.append(f"Missing immutable base blend: {MASTER_V107_BLEND}")
    else:
        got = sha256_file(MASTER_V107_BLEND)
        ro = is_read_only(MASTER_V107_BLEND)
        checks["v107_base_blend"] = {"sha256_match": got == MASTER_V107_SHA256, "read_only": ro}
        if got != MASTER_V107_SHA256:
            errors.append(f"V107 base blend SHA-256 mismatch: got {got}")
        if not ro:
            errors.append("V107 base blend is NOT read-only (+R)")

    # 2. V109 Geometry JSON schema validation
    if not GEOM_V135_JSON.exists():
        errors.append(f"Missing V109 geometry JSON: {GEOM_V135_JSON}")
    else:
        data = json.loads(GEOM_V135_JSON.read_text(encoding="utf-8"))
        req_keys = [
            "version", "decisions_F0", "geo_verified", "niveles_npt",
            "tower_envelope", "columns_ha_planta_tipo", "vertical_cores_plumb",
            "cocina_v135", "balcon_v135", "terraza_p14_v109", "overrides_croquis", "p1_planta_2do_piso",
        ]
        missing = [k for k in req_keys if k not in data]
        cols_n = len(data.get("columns_ha_planta_tipo", []))
        railing_h = data.get("tower_envelope", {}).get("balcony_railing_pure_glass_h")
        p1_z = data.get("niveles_npt", {}).get("P1")
        bridge_az = data.get("geo_verified", {}).get("bridge_azimuth_from_lot_deg")
        checks["geom_v135_schema"] = {
            "missing_keys": missing,
            "columns_ha_count": cols_n,
            "balcony_railing_h": railing_h,
            "p1_npt": p1_z,
            "bridge_az_deg": bridge_az,
        }
        if missing:
            errors.append(f"Missing required keys in V109 JSON: {missing}")
        if cols_n < 20:
            errors.append(f"Expected >= 20 structural H°A° columns, got {cols_n}")
        if railing_h != 1.11:
            errors.append(f"Expected V109 railing height 1.11m, got {railing_h}")
        if p1_z != 5.72:
            errors.append(f"Expected V109 P1 NPT 5.72m, got {p1_z}")
        az_y = data.get("geo_verified", {}).get("tower_front_plus_y_azimuth_deg")
        checks["geo_azimuth_consistency"] = {"geom_az_y": az_y, "geo_canon_exists": GEO_CANON_JSON.exists()}
        if az_y is None or abs(float(az_y) - 6.85) > 0.1:
            errors.append(f"GEO_AZIMUTH_CONSISTENCY: expected 6.85 +/- 0.1 in 01_GEOMETRIA_MAESTRA_V135.json, got {az_y}")
        if GEO_CANON_JSON.exists():
            gc = json.loads(GEO_CANON_JSON.read_text(encoding="utf-8"))
            gc_az = float(gc.get("orientacion", {}).get("az_plus_y_deg", -1))
            checks["geo_azimuth_consistency"]["geo_canon_az_y"] = gc_az
            if abs(gc_az - 6.85) > 0.1:
                errors.append(f"GEO_AZIMUTH_CONSISTENCY: expected 6.85 +/- 0.1 in 05_GEO_CANON.json, got {gc_az}")
            if VISOR_GEO_CANON_JSON.exists():
                vc = json.loads(VISOR_GEO_CANON_JSON.read_text(encoding="utf-8"))
                vc_az = float(vc.get("orientacion", {}).get("az_plus_y_deg", -1))
                if abs(vc_az - gc_az) > 1e-4:
                    errors.append(f"GEO_AZIMUTH_CONSISTENCY: visor geo_canon.json ({vc_az}) != 05_GEO_CANON.json ({gc_az})")
        else:
            errors.append(f"Missing unified geo canon JSON: {GEO_CANON_JSON}")

    # 3. Canon V109 markdown
    checks["canon_v135_md"] = CANON_V135_MD.exists()
    if not checks["canon_v135_md"]:
        errors.append(f"Missing V109 canon markdown: {CANON_V135_MD}")

    # 4. Quarantine cleanliness (including Reels_V111)
    leaked = [str(p) for p in QUARANTINED_ACTIVE_PATHS if p.exists()]
    checks["quarantine_clean"] = len(leaked) == 0
    if leaked:
        errors.append(f"Quarantined artifacts still in active folders: {leaked}")

    return {
        "gate": "qa_canon_v135_guard:verify_baseline",
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "checks": checks,
    }


def check_text(content: str, source_label: str, video_prompt: bool = False) -> dict:
    violations = []
    for line_no, line in enumerate(content.splitlines(), start=1):
        for rule_id, pat, msg in FORBIDDEN_PATTERNS_V135:
            if pat.search(line):
                if NEGATIVE_CONTEXT_RE.search(line):
                    continue
                violations.append({
                    "rule": rule_id,
                    "line": line_no,
                    "snippet": line.strip()[:140],
                    "message": msg,
                })
    if video_prompt:
        words = len(content.split())
        if words > 60:
            violations.append({
                "rule": "V109_VIDEO_PROMPT_TOO_LONG",
                "line": 1,
                "snippet": f"{words} words (max 60)",
                "message": "Regla R2: El prompt de video V2V debe tener <= 60 palabras (solo materiales, luz y clima).",
            })
    return {
        "gate": "qa_canon_v135_guard:check_content",
        "source": source_label,
        "status": "PASS" if not violations else "FAIL",
        "violations": violations,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Torre Edmon V109 Anti-Hallucination Guard")
    ap.add_argument("--verify-baseline", action="store_true")
    ap.add_argument("--check-script", type=str)
    ap.add_argument("--check-text", type=str)
    ap.add_argument("--video-prompt", action="store_true", help="Enforce <=60 word limit for V2V video prompts")
    args = ap.parse_args()

    results = []
    if args.verify_baseline:
        results.append(verify_baseline())
    if args.check_script:
        p = Path(args.check_script)
        if not p.exists():
            print(json.dumps({"overall": "FAIL", "error": f"File not found: {p}"}, indent=2))
            sys.exit(2)
        results.append(check_text(p.read_text(encoding="utf-8", errors="ignore"), str(p), args.video_prompt))
    if args.check_text:
        results.append(check_text(args.check_text, "<inline>", args.video_prompt))
    if not results:
        results.append(verify_baseline())

    overall = "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL"
    print(json.dumps({"overall": overall, "results": results}, indent=2, ensure_ascii=False))
    sys.exit(0 if overall == "PASS" else 2)


if __name__ == "__main__":
    main()
