#!/usr/bin/env python3
"""
qa_canon_v107_guard.py — Compuerta Determinista Anti-Alucinacion (Baseline Congelada V107)
------------------------------------------------------------------------------------------
Valida antes de cualquier render o script (exteriores o interiores):
  1. `--verify-baseline`: integridad SHA-256, atributo solo-lectura y cuarentena limpia V107.
  2. `--check-script <ruta>`: audita scripts Python o prompts contra regresiones de los 8 candados P0.
  3. `--check-text "<texto>"`: audita un prompt inline antes de enviarlo a un motor de imagen/video.

Exit codes: 0 = PASS (JSON en verde), 2 = BLOCKED (violacion detectada).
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
MASTER_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\costa_posadas_maestro_v107_hd.blend"
MASTER_BLEND_SHA256 = "90C1704E2FB155EDAA5F53D418EF4DC89CC7CDFF3987F96ACCCB4F0B7DEE1DC6"

APPROVED_V107 = {
    "H01_Fachada_Frontal_NE_34.jpg": "5AC84CEF72839CD7",
    "H02_Aerea_Hero_Costanera_Anfiteatro.jpg": "0778BF018D9F086D",
    "H03_Peatonal_Costanera_Contrapicado.jpg": "C89D17C61E78E7B5",
    "H04_Fachada_Lateral_SE_Cristal.jpg": "3524612132DD3E19",
    "H05_Acceso_PB_Roque_Gonzalez_414.jpg": "CC9B1D2C1177ED42",
    "H06_Rooftop_P14_Pergola_Piscina_T.jpg": "60B38229550160C5",
}

QUARANTINED_ROOT_FILES = [
    ROOT / "106_reconstruccion_canonica_alta_densidad_v106.py",
    ROOT / "106b_fix_p2_y_reborde_v106.py",
    ROOT / "107_hiperrealismo_nativo_gemini_v106.py",
    ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\costa_posadas_maestro_v106_hd.blend",
]

# Reglas de bloqueo deterministas sobre prompts o scripts
NEGATIVE_CONTEXT_RE = re.compile(
    r"(zero|no|not|sin|cero|prohibid[oa]|omit|never|nunca|except|lindero|neighbor|parcela\s*17|only\s+on\s+neighbor)",
    re.IGNORECASE,
)

FORBIDDEN_PATTERNS = [
    (
        "P0_1_METALLIC_RAILING_ON_EDMON",
        re.compile(r"(keep\s+the\s+slim.*metallic\s+railing|barandas?\s+met[aá]licas?\s+(en|para|de)\s+(los\s+balcones|torre\s+edmon)|vertical-picket\s+metallic\s+railings\s*\(0\.92|barrotes\s+verticales\s+reales\s+cada)", re.IGNORECASE),
        "Prohibido usar barandas metálicas/barrotes en Torre Edmon (SIEMPRE cristal laminado transparente h=1.00 m a 90°).",
    ),
    (
        "P0_3_BLIND_DELETE_PARRILLAS",
        re.compile(r'o\.name\.startswith\(["\']Balcon_["\']\)', re.IGNORECASE),
        "Prohibido borrar en bloque objetos Balcon_* sin reconstruir las 26 parrillas + mesadas.",
    ),
    (
        "P0_4_SAWTOOTH_SLAB_SLICING",
        re.compile(r"0\.15\s*<\s*rel_z\s*<\s*2\.65", re.IGNORECASE),
        "Prohibido recortar triángulos de losa por rel_z (provoca el falso efecto de desnivel diagonal).",
    ),
    (
        "P0_QUARANTINE_REF",
        re.compile(r"(costa_posadas_maestro_v106_hd|Blender_Studio_Nat_V106|Blender_Studio_Nat_V105|legacy_v105_v106)", re.IGNORECASE),
        "Referencia a artefacto V105/V106 en cuarentena. Usar únicamente costa_posadas_maestro_v107_hd.blend y Blender_Studio_Nat_V107.",
    ),
    (
        "P0_MISNAMED_BROCHURE_REF",
        re.compile(r"(12_ref_torre_completa|13_ref_foyer_acceso)", re.IGNORECASE),
        "Imagen mal nombrada del folleto (logo / separador gráfico, no es arquitectura).",
    ),
    (
        "P0_INTERIOR_PARTITION_HALLUCINATION",
        re.compile(r"(tabiques?\s+divisorios?\s+entre\s+living|partition\s+walls?\s+dividing\s+(the\s+)?living)", re.IGNORECASE),
        "Prohibido compartimentar el gran ambiente social diáfano (13.60 m Living + Comedor + Cocina).",
    ),
    (
        "P0_INVENTED_GARDEN_BEHIND_EDMON",
        re.compile(r"(private\s+grass\s+garden\s+behind|jard[ií]n\s+privado\s+detr[aá]s\s+de\s+torre\s+edmon)", re.IGNORECASE),
        "Prohibido agregar un jardín inexistente detrás o alrededor de Torre Edmon.",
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

    # 1. Master blend
    if not MASTER_BLEND.exists():
        errors.append(f"Missing master blend: {MASTER_BLEND}")
    else:
        got = sha256_file(MASTER_BLEND)
        ro = is_read_only(MASTER_BLEND)
        checks["master_blend"] = {"sha256_match": got == MASTER_BLEND_SHA256, "read_only": ro}
        if got != MASTER_BLEND_SHA256:
            errors.append(f"Master blend SHA-256 mismatch: expected {MASTER_BLEND_SHA256}, got {got}")
        if not ro:
            errors.append("Master blend is NOT read-only (+R protection missing)")

    # 2. Approved V107 exterior renders
    v107_dir = ROOT / r"Resultados imagenes y videos\Blender_Studio_Nat_V107\02_hiperrealista_nativo"
    checks["approved_renders"] = {}
    for fname, exp16 in APPROVED_V107.items():
        p = v107_dir / fname
        if not p.exists():
            errors.append(f"Missing approved V107 render: {p}")
            continue
        got16 = sha256_file(p)[:16]
        ro = is_read_only(p)
        checks["approved_renders"][fname] = {"sha256_16_match": got16 == exp16, "read_only": ro}
        if got16 != exp16:
            errors.append(f"Render {fname} SHA256_16 mismatch: expected {exp16}, got {got16}")
        if not ro:
            errors.append(f"Render {fname} is NOT read-only")

    # 3. Quarantine cleanliness
    leaked = [str(p) for p in QUARANTINED_ROOT_FILES if p.exists()]
    checks["quarantine_clean"] = len(leaked) == 0
    if leaked:
        errors.append(f"Quarantined V106 files still in active root: {leaked}")

    # 4. Local AGENTS.md & Canon P0 section 5
    agents_md = ROOT / "AGENTS.md"
    canon_md = ROOT / r"_ground\CANON_DEFINITIVO\00_FUENTE_CANONICA_INDISCUTIBLE_TORRE_EDMON.md"
    checks["agents_md_present"] = agents_md.exists()
    checks["canon_section5_present"] = canon_md.exists() and "ERRADICACIÓN DEFINITIVA DE ERRORES AUDITADOS V106" in canon_md.read_text(encoding="utf-8", errors="ignore")
    if not checks["agents_md_present"]:
        errors.append("Missing workspace AGENTS.md")
    if not checks["canon_section5_present"]:
        errors.append("Missing V107 Section 5 in canonical ground truth markdown")

    return {
        "gate": "qa_canon_v107_guard:verify_baseline",
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "checks": checks,
    }


def check_text(content: str, source_label: str) -> dict:
    violations = []
    for line_no, line in enumerate(content.splitlines(), start=1):
        for rule_id, pat, msg in FORBIDDEN_PATTERNS:
            if pat.search(line):
                # Allow explicit negative instructions (e.g. "STRICTLY ZERO metallic railings")
                if rule_id in ("P0_1_METALLIC_RAILING_ON_EDMON", "P0_INTERIOR_PARTITION_HALLUCINATION", "P0_INVENTED_GARDEN_BEHIND_EDMON"):
                    if NEGATIVE_CONTEXT_RE.search(line):
                        continue
                # Allow V107 builder itself when it explicitly comments why it replaces Balcon_* with HD parrillas
                if rule_id == "P0_3_BLIND_DELETE_PARRILLAS" and "reconstruimos TODOS los balcones" in content:
                    continue
                violations.append({
                    "rule": rule_id,
                    "line": line_no,
                    "snippet": line.strip()[:140],
                    "message": msg,
                })
    return {
        "gate": "qa_canon_v107_guard:check_content",
        "source": source_label,
        "status": "PASS" if not violations else "FAIL",
        "violations": violations,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Torre Edmon V107 Anti-Hallucination Guard")
    ap.add_argument("--verify-baseline", action="store_true", help="Verify V107 read-only hashes and quarantine")
    ap.add_argument("--check-script", type=str, help="Audit a Python script or prompt file")
    ap.add_argument("--check-text", type=str, help="Audit an inline prompt string")
    args = ap.parse_args()

    results = []
    if args.verify_baseline:
        results.append(verify_baseline())
    if args.check_script:
        p = Path(args.check_script)
        if not p.exists():
            print(json.dumps({"status": "FAIL", "error": f"File not found: {p}"}, indent=2, ensure_ascii=False))
            sys.exit(2)
        results.append(check_text(p.read_text(encoding="utf-8", errors="ignore"), str(p)))
    if args.check_text:
        results.append(check_text(args.check_text, "<inline>"))

    if not results:
        results.append(verify_baseline())

    overall = "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL"
    out = {"overall": overall, "results": results}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    sys.exit(0 if overall == "PASS" else 2)


if __name__ == "__main__":
    main()
