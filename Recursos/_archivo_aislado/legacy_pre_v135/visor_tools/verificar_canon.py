#!/usr/bin/env python3
"""Compuerta automática G0/G1 del proyecto Torre Edmón Canónico.

Comprueba:
  * que los PDF primarios sigan intactos (tamaño y SHA-256);
  * que sigan siendo raster sin capa de texto (si PyMuPDF está disponible);
  * coherencia de niveles y referencias de hallazgos;
  * que no se exporte geometría sin aprobación humana explícita.

Uso:
  python tools/verificar_canon.py
  python tools/verificar_canon.py --json

Salida 0 = integridad válida. Que no haya geometría exportable NO es un error:
es la compuerta de verdad funcionando.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CROQUIS = Path(r"C:\Torre_Edmon_Studio\Croquis nuevo")
ESTADOS_HALLAZGO = {
    "CONFLICTO", "OBSERVADO_EN_FUENTE", "EN_REVISION", "PROXY",
    "EXCLUIDO_DEL_CANON", "DECLARACION_USUARIO",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_yaml(path: Path, errors: list[str]) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as exc:  # YAML inválido: reporte legible
        errors.append(f"{path.name}: YAML inválido: {exc}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path.name}: la raíz debe ser un mapa YAML")
        return {}
    return data


def walk_fuente_refs(value: Any) -> list[str]:
    refs: list[str] = []
    if isinstance(value, dict):
        for k, v in value.items():
            if k == "fuentes" and isinstance(v, list):
                refs.extend(x for x in v if isinstance(x, str) and re.fullmatch(r"F-\d{2}", x))
            else:
                refs.extend(walk_fuente_refs(v))
    elif isinstance(value, list):
        for v in value:
            refs.extend(walk_fuente_refs(v))
    return refs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--croquis", type=Path, default=DEFAULT_CROQUIS)
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args()
    errors: list[str] = []
    warnings: list[str] = []

    fuentes = load_yaml(ROOT / "canon" / "fuentes.yaml", errors)
    niveles = load_yaml(ROOT / "canon" / "niveles.yaml", errors)
    hallazgos = load_yaml(ROOT / "canon" / "hallazgos.yaml", errors)

    # ---------- G0: fuentes primarias ----------
    ids: dict[str, dict[str, Any]] = {}
    total_bytes = 0
    verified_sources = 0
    for f in fuentes.get("fuentes", []) or []:
        fid = f.get("id")
        if not isinstance(fid, str) or not re.fullmatch(r"F-\d{2}", fid):
            errors.append(f"fuente con id inválido: {fid!r}")
            continue
        if fid in ids:
            errors.append(f"id de fuente duplicado: {fid}")
        ids[fid] = f
        name = f.get("archivo", "")
        if not name or Path(name).name != name:
            errors.append(f"{fid}: nombre de archivo no permitido: {name!r}")
            continue
        pdf = args.croquis / name
        if not pdf.is_file():
            errors.append(f"{fid}: falta el original {pdf}")
            continue
        size = pdf.stat().st_size
        total_bytes += size
        if size != f.get("bytes"):
            errors.append(f"{fid}: tamaño esperado {f.get('bytes')} != real {size}")
        digest = sha256(pdf)
        if digest != str(f.get("sha256", "")).lower():
            errors.append(f"{fid}: SHA-256 no coincide; el original cambió o el registro está mal")
            continue
        verified_sources += 1
        if f.get("creator") is not None and f.get("creator") != "Microsoft: Print to PDF":
            warnings.append(f"{fid}: productor inesperado")
        try:
            import pymupdf as fitz  # type: ignore
            with fitz.open(pdf) as doc:
                if doc.page_count != 1:
                    errors.append(f"{fid}: se esperaba 1 página, hay {doc.page_count}")
                page = doc[0]
                chars = len("".join(page.get_text("text").split()))
                drawings = len(page.get_drawings())
                if chars != 0:
                    errors.append(f"{fid}: apareció capa de texto ({chars} caracteres); revisar cambios")
                if drawings != 0:
                    errors.append(f"{fid}: aparecieron dibujos vectoriales ({drawings}); revisar cambios")
        except ImportError:
            warnings.append("PyMuPDF no disponible: solo se verificaron tamaño y SHA-256")
        except Exception as exc:
            errors.append(f"{fid}: no se pudo inspeccionar el PDF: {exc}")
    expected_ids = {f"F-{i:02d}" for i in range(1, 11)}
    if set(ids) != expected_ids:
        errors.append(f"se esperaban fuentes {sorted(expected_ids)}, hay {sorted(ids)}")
    if total_bytes != fuentes.get("control", {}).get("tamano_bytes_total"):
        errors.append("la suma de bytes no coincide con control.tamano_bytes_total")
    if len(ids) != 10:
        errors.append(f"se esperaban 10 fuentes, hay {len(ids)}")

    # ---------- G1: niveles ----------
    pisos = niveles.get("pisos", []) or []
    expected_floor_ids = ["SS", "PB", "EP"] + [f"P{i:02d}" for i in range(1, 14)]
    if [p.get("id") for p in pisos] != expected_floor_ids:
        errors.append("niveles: secuencia de ids inesperada")
    cotas: list[float] = []
    for p in pisos:
        c = p.get("cota_m")
        if not isinstance(c, (int, float)):
            errors.append(f"niveles: cota no numérica en {p.get('id')}")
        else:
            cotas.append(float(c))
        for ref in p.get("fuentes", []) or []:
            if ref not in ids:
                errors.append(f"niveles: {p.get('id')} referencia fuente inexistente {ref}")
    if cotas:
        if any(b <= a for a, b in zip(cotas, cotas[1:])):
            errors.append("niveles: las cotas deben ser estrictamente crecientes")
        pasos = [round(b - a, 4) for a, b in zip(cotas[3:], cotas[4:])]  # P1->P2 ... P12->P13
        if len(pasos) == 12 and any(abs(x - 3.06) > 1e-6 for x in pasos):
            errors.append(f"niveles: paso P1..P13 no constante 3.06: {pasos}")
    if niveles.get("estado") == "APROBADO_HUMANO" and not niveles.get("aprobado_por"):
        errors.append("niveles: APROBADO_HUMANO exige aprobado_por y fecha")
    if niveles.get("aprobado_humano") is True and niveles.get("estado") != "APROBADO_HUMANO":
        errors.append("niveles: aprobado_humano=true pero estado no es APROBADO_HUMANO")

    # ---------- referencias de hallazgos ----------
    seen_h: set[str] = set()
    counts: dict[str, int] = {}
    for h in hallazgos.get("hallazgos", []) or []:
        hid = h.get("id")
        if not isinstance(hid, str) or not re.fullmatch(r"H-\d{3}", hid):
            errors.append(f"hallazgo con id inválido: {hid!r}")
            continue
        if hid in seen_h:
            errors.append(f"hallazgo duplicado: {hid}")
        seen_h.add(hid)
        estado = h.get("estado")
        counts[estado] = counts.get(estado, 0) + 1
        if estado not in ESTADOS_HALLAZGO:
            errors.append(f"{hid}: estado inválido {estado!r}")
        for field in ("titulo", "evidencia_final"):
            if field not in h:
                errors.append(f"{hid}: falta campo {field}")
        for ref in walk_fuente_refs(h):
            if ref not in ids:
                errors.append(f"{hid}: referencia a fuente inexistente {ref}")
    if not seen_h:
        errors.append("hallazgos: lista vacía o ilegible")

    # ---------- compuerta de geometría exportable ----------
    # Cualquier futura medición geométrica aprobada debe vivir en canon/geometria/*.yaml
    # con estado APROBADO_HUMANO, aprobado_por y fecha_aprobacion.
    geo_dir = ROOT / "canon" / "geometria"
    aprobadas: list[str] = []
    adoptadas: list[str] = []
    if geo_dir.exists():
        for path in sorted(list(geo_dir.glob("*.yaml")) + list(geo_dir.glob("*.yml"))):
            data = load_yaml(path, errors)
            for item in (data.get("primitivas") or data.get("elementos") or []):
                if not isinstance(item, dict):
                    continue
                estado_item = item.get("estado")
                if estado_item == "APROBADO_HUMANO":
                    if not item.get("aprobado_por") or not item.get("fecha_aprobacion"):
                        errors.append(f"{path.name}: primitiva aprobada sin aprobado_por/fecha_aprobacion: {item.get('id')}")
                    else:
                        aprobadas.append(str(item.get("id")))
                elif estado_item == "ADOPTADO_POR_DELEGACION":
                    # Autorización expresa del propietario para seguir con interpretación,
                    # NO equivale a verificación métrica ni a aprobación humana técnica.
                    if not item.get("autorizado_por") or not item.get("acta") or not item.get("confianza"):
                        errors.append(f"{path.name}: primitiva delegada sin autorizado_por/acta/confianza: {item.get('id')}")
                    else:
                        adoptadas.append(str(item.get("id")))
                elif estado_item not in (None, "HIPOTESIS", "CANDIDATO_NO_APROBADO", "RECHAZADO", "CONFLICTO"):
                    errors.append(f"{path.name}: estado de primitiva no reconocido {estado_item!r} en {item.get('id')}")
    exportable = bool(aprobadas) and not errors
    exportable_interpretado = bool(adoptadas) and not errors
    evidence_dir = ROOT / "evidence" / "ocr"
    ocr_files = sorted(p.name for p in evidence_dir.glob("*.txt")) if evidence_dir.exists() else []
    if len(ocr_files) < 10:
        warnings.append(f"evidence/ocr contiene {len(ocr_files)} textos; se esperaban al menos 10")

    report = {
        "proyecto": "Torre Edmon",
        "verificador": "torre-edmon/verificar_canon/1",
        "fuentes_verificadas": verified_sources,
        "fuentes_registradas": len(ids),
        "bytes_originales": total_bytes,
        "niveles_registrados": len(pisos),
        "estado_niveles": niveles.get("estado"),
        "hallazgos_por_estado": counts,
        "primitivas_aprobadas": len(aprobadas),
        "primitivas_aprobadas_humano": len(aprobadas),
        "primitivas_adoptadas_por_delegacion": len(adoptadas),
        "geometria_exportable": "SI" if exportable else "NO",
        "geometria_exportable_como_interpretacion": "SI" if exportable_interpretado else "NO",
        "errores": errors,
        "avisos": warnings,
        "resultado": "OK" if not errors else "FALLA",
    }
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("Torre Edmón · verificación de canon")
        print(f"  fuentes verificadas : {report['fuentes_verificadas']}/{report['fuentes_registradas']} (tamaño + SHA-256)")
        print(f"  bytes originales    : {total_bytes}")
        print(f"  niveles registrados : {report['niveles_registrados']} · estado {report['estado_niveles']}")
        print(f"  hallazgos           : {counts}")
        print(f"  primitivas aprobadas humano: {len(aprobadas)} · adoptadas por delegación: {len(adoptadas)}")
        print(f"  geometria_exportable: {report['geometria_exportable']}")
        print(f"  geometria_exportable_como_interpretacion: {report['geometria_exportable_como_interpretacion']}")
        for w in warnings:
            print(f"  AVISO: {w}")
        for e in errors:
            print(f"  ERROR: {e}")
        print(f"RESULTADO: {report['resultado']}")
        if report["resultado"] == "OK" and report["geometria_exportable"] == "NO":
            print("  La compuerta estricta sigue cerrada: no existe geometría aprobada por humano.")
        if report["resultado"] == "OK" and report["geometria_exportable_como_interpretacion"] == "SI":
            print("  ATENCIÓN: hay primitivas adoptadas por delegación; son interpretación de trabajo, no canon verificado.")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
