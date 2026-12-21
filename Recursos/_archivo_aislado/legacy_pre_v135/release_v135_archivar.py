#!/usr/bin/env python3
"""release_v135_archivar.py - archiva TODO el material pre-V135 (sin borrar: Recursos/_archivo_aislado/legacy_pre_v135)."""
import shutil
from pathlib import Path

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
ARCH = ROOT / r"Recursos\_archivo_aislado\legacy_pre_v135"
ARCH.mkdir(parents=True, exist_ok=True)
moved = []

def mv(src: Path, sub: str):
    if not src.exists():
        return
    dst_dir = ARCH / sub
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    if dst.exists():
        dst = dst_dir / (src.stem + "__dup" + src.suffix)
    shutil.move(str(src), str(dst))
    moved.append(f"{sub}/{src.name}")

# 1) constructores previos (110..139) -> el unico vigente es 140_construir_maestro_v135.py
for p in sorted(ROOT.glob("1[1-3][0-9]_*.py")) + [ROOT / "110_construir_v109_desde_json.py"]:
    if p.name.startswith("140_"):
        continue
    mv(p, "constructores")
for n in ("frame_qa_v109.py", "qa_canon_v109_guard.py", "make_builder_v135.py"):
    mv(ROOT / n, "scripts_v109")

# 2) documentos raiz heredados (todos describen canon V1xx anterior)
for p in ROOT.glob("*.md"):
    if p.name == "AGENTS.md":
        continue
    mv(p, "docs_raiz")
for p in ROOT.glob("[0-9][0-9]_LAMINA_*.png"):
    mv(p, "laminas_legacy")
for n in ("canon_torre_edmon.json", "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json", "zoom_a05_area_social_y_cocina_cotas.jpg"):
    mv(ROOT / n, "docs_raiz")

# 3) canon definitivo: solo queda V135 + tags
CAN = ROOT / r"_ground\CANON_DEFINITIVO"
keep = {"00_FUENTE_CANONICA_V135.md", "01_GEOMETRIA_MAESTRA_V135.json", "04_TAGS_OBJETOS_VISOR.json"}
for p in CAN.iterdir():
    if p.is_file() and p.name not in keep and p.name != "build_canon_v135.py":
        mv(p, "canon_definitivo")
# V109 digitalizado y V130 (la extraccion vectorial V130 de SS/PB/EP/cocheras SIGUE vigente: las laminas no cambiaron)
V109D = ROOT / r"_ground\V109\croquis_digitalizados"
for n in ("croquis_v109_extraido.json", "f1_digitalizar_croquis_v109.py", "f1_gate_report.json"):
    mv(V109D / n, "ground_v109")
mv(V109D / "overlays", "ground_v109")

# 4) modelos Blender previos
MB = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender"
keep_blend = {"costa_posadas_maestro_v107_hd.blend", "torre_edmon_integral_v135.blend", "edmon_assets_kit.blend", "Costa Posadas-Modelo 3D.skp"}
for p in MB.iterdir():
    if p.is_file() and p.name not in keep_blend:
        mv(p, "modelos_blender")

# 5) visor: glb sueltos y canon yaml OCR heredado
VA = ROOT / r"visor_maestro_edmon\assets"
for p in list(VA.glob("[0-1][0-9]_*.glb")) + [VA / "plano_f04_calibrado_p10.jpg"]:
    mv(p, "visor_assets")
VC = ROOT / r"visor_maestro_edmon\canon"
for n in ("hallazgos.yaml", "niveles.yaml", "fuentes.yaml", "auditoria_geometria_v112.json", "osm_anchor_v111.json"):
    mv(VC / n, "visor_canon")
mv(ROOT / r"visor_maestro_edmon\tools\verificar_canon.py", "visor_tools")
for p in (ROOT / r"visor_maestro_edmon\capturas_qa").glob("qa_v134_*.png"):
    mv(p, "visor_qa")

# 6) app Vercel 'plano 3d' V109: se archiva su fuente (se publica solo una redireccion al visor V135)
E3 = ROOT / "edmon_3d_vercel"
for sub in ("assets", "static"):
    mv(E3 / sub, "edmon_3d_vercel_v109")
mv(E3 / "index.html", "edmon_3d_vercel_v109")

print(f"archivados {len(moved)} elementos -> {ARCH}")
(ARCH / "INDICE_ARCHIVADO.txt").write_text("\n".join(moved), encoding="utf-8")

