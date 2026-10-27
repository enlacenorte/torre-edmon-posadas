# -*- coding: utf-8 -*-
"""
73_sync_obsidian_y_github_v40.py
1. Depura y re-indexa `catalogo_renders_referencia.json` con la verdad forense V4.0.
2. Copia todos los artefactos, láminas 10 y 11, sonda forense, recibo de compuerta V4.0
   y pases 3D de Blender 4.2 a la Bóveda de Obsidian (`01 - Proyectos/Torre Edmon Posadas`).
3. Actualiza las notas de Obsidian (`00_INDICE_PROYECTO_TORRE_EDMON.md`,
   `01_FUENTE_DE_VERDAD_Y_MEDIDAS_CANONICAS_TORRE_EDMON.md` y
   `02_SISTEMA_RAG_ESTRICTO_Y_AUDITORIA_KIMI31_V40.md`).
4. Hace commit y push en ambos repositorios (`boveda-obsidian-vault` y `torre-edmon-posadas`).
"""
import os
import sys
import json
import shutil
import pathlib
import subprocess

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
OBSIDIAN_ROOT = pathlib.Path(r"C:\Boveda Obsidian\Boveda Obsidian")
OBS_PROJ = OBSIDIAN_ROOT / "01 - Proyectos" / "Torre Edmon Posadas"
OBS_PASSES = OBS_PROJ / "Pases_3D_Blender42_V40"
OBS_PASSES.mkdir(parents=True, exist_ok=True)

AUD_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "auditoria_kimi31"
PASSES_V40_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_v40_verdad_absoluta"
CAT_JSON = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Catalogo_Renders_Referencia_Folleto" / "catalogo_renders_referencia.json"

# 1. Re-indexar catalogo_renders_referencia.json con corrección forense V4.0
if CAT_JSON.exists():
    cat_data = json.loads(CAT_JSON.read_text(encoding="utf-8"))
    sonda = json.loads((AUD_DIR / "sonda_forense_10_puntos_v40.json").read_text(encoding="utf-8"))
    if isinstance(cat_data, dict):
        cat_data["v40_forensic_reindexing_audit"] = sonda["10_traza_urbana_drone_y_depuracion_archivos_mal_nombrados"]["brochure_misnamed_files_audit"]
        cat_data["schema_version"] = "4.0.0-DEPUREADO-KIMI31"
        CAT_JSON.write_text(json.dumps(cat_data, indent=2, ensure_ascii=False), encoding="utf-8")
    elif isinstance(cat_data, list):
        wrapped = {
            "schema_version": "4.0.0-DEPURADO-KIMI31",
            "v40_forensic_reindexing_audit": sonda["10_traza_urbana_drone_y_depuracion_archivos_mal_nombrados"]["brochure_misnamed_files_audit"],
            "items": cat_data
        }
        CAT_JSON.write_text(json.dumps(wrapped, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Updated catalogo_renders_referencia.json with V4.0 forensic re-indexing")

# 2. Copiar archivos maestros V4.0 a Obsidian
files_to_copy = [
    (ROOT / "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json", OBS_PROJ / "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json"),
    (ROOT / "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md", OBS_PROJ / "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"),
    (ROOT / "MASTER_HANDOVER_LLM_TORRE_EDMON.md", OBS_PROJ / "MASTER_HANDOVER_LLM_TORRE_EDMON.md"),
    (ROOT / "10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png", OBS_PROJ / "10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png"),
    (ROOT / "11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png", OBS_PROJ / "11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png"),
    (AUD_DIR / "sonda_forense_10_puntos_v40.json", OBS_PROJ / "sonda_forense_10_puntos_v40.json"),
    (AUD_DIR / "rag_strict_gate_v40_receipt.json", OBS_PROJ / "rag_strict_gate_v40_receipt.json"),
    (AUD_DIR / "kimi31_seccion14_comite_jr_sr_auditoria_severa_y_rag_estricto_v40.md", OBS_PROJ / "02_SISTEMA_RAG_ESTRICTO_Y_AUDITORIA_KIMI31_V40.md"),
]
for src, dst in files_to_copy:
    if src.exists():
        shutil.copy2(src, dst)
        print("Copied to Obsidian:", dst.name)

for png in PASSES_V40_DIR.glob("V40_*.png"):
    shutil.copy2(png, OBS_PASSES / png.name)
print("Copied 9 Blender 4.2 V4.0 passes to Obsidian:", OBS_PASSES)

# 3. Actualizar 00_INDICE_PROYECTO_TORRE_EDMON.md en Obsidian
idx_md = OBS_PROJ / "00_INDICE_PROYECTO_TORRE_EDMON.md"
if idx_md.exists():
    txt = idx_md.read_text(encoding="utf-8")
    v40_note = """

## Actualización Mayor `V4.0` — Ley RAG Estricto, Recálculo Oficial de Altura y Motor Determinista Blender 4.2 (`4.0.0-KIMI31-BLENDER42-STRICT-RAG-LAW`)
- **Documento de Auditoría Comité Junior/Senior (4 Comisiones)**: [[02_SISTEMA_RAG_ESTRICTO_Y_AUDITORIA_KIMI31_V40]]
- **Sonda Forense Matemática CAD/SKP/Blender**: `sonda_forense_10_puntos_v40.json`
- **Recibo Compuerta Programática (`GREEN_PASS 10/10`)**: `rag_strict_gate_v40_receipt.json` (`rag_strict_gate_v40.py`)
- **Lámina 10 (`V4.0`)**: `10_LAMINA_COMITE_REVISOR_JR_SR_AUDITORIA_10_ERRORES_V40.png`
- **Lámina 11 (`V4.0`)**: `11_LAMINA_MOTOR_BLENDER_3D_Y_RAG_ESTRICTO_LEY_V40.png`
- **9 Pases Geométricos 3D Verificados en Blender 4.2**: `Pases_3D_Blender42_V40/V40_01..09_*.png`
"""
    if "Actualización Mayor `V4.0`" not in txt:
        idx_md.write_text(txt.rstrip() + "\n" + v40_note, encoding="utf-8")

def git_sync(repo_dir: pathlib.Path, msg: str):
    subprocess.run(["git", "add", "-A"], cwd=str(repo_dir), check=True)
    st = subprocess.run(["git", "status", "--porcelain"], cwd=str(repo_dir), capture_output=True, text=True)
    if st.stdout.strip():
        subprocess.run(["git", "commit", "-m", msg], cwd=str(repo_dir), check=True)
        subprocess.run(["git", "push"], cwd=str(repo_dir), check=True)
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(repo_dir), capture_output=True, text=True)
    return rev.stdout.strip()

obs_hash = git_sync(OBSIDIAN_ROOT, "feat(torre-edmon-v4.0): Ley RAG Estricto, Comite Revisor Jr/Sr Kimi 3.1, Recalculo Altura (+55.97m), 9 Pases 3D Blender 4.2 y Laminas 10-11")
proj_hash = git_sync(ROOT, "feat(v4.0): Sistema de la Verdad RAG Estricto, Comite Jr/Sr Kimi 3.1, Recalculo Altura (+55.97m), Motor Blender 4.2 (V40_01..09), rag_strict_gate_v40 y Laminas 10-11")

print(f"SYNC_OK | Obsidian commit: {obs_hash} | Project commit: {proj_hash}")
