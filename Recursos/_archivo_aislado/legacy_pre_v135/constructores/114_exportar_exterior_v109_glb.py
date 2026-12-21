#!/usr/bin/env python3
"""
114_exportar_exterior_v109_glb.py — Exporta costa_posadas_maestro_v109.blend -> exterior_v109.glb
-------------------------------------------------------------------------------------------------
Exporta la escena exterior completa V109 (Entorno inmutable V107 sin puente viejo + Torre Edmon V109
con 21 columnas/barandas 1.11m/Terraza pileta 3.50x9.00m + Contexto Geo real Encarnacion + Puente
San Roque Gonzalez en 134.7 deg SE) a edmon_3d_vercel/assets/exterior_v109.glb + exterior_meta.json.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
import bpy

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
MASTER_V109 = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\costa_posadas_maestro_v109.blend"
VERCEL_ASSETS = ROOT / r"edmon_3d_vercel\assets"
OUT_GLB = VERCEL_ASSETS / "exterior_v109.glb"
OUT_META = VERCEL_ASSETS / "exterior_meta.json"


def main():
    bpy.ops.wm.open_mainfile(filepath=str(MASTER_V109))

    # Remove hidden legacy bridge placeholders if any survived override, and remove cameras/lights from GLB
    to_select = []
    for o in list(bpy.data.objects):
        if o.hide_render or o.hide_viewport or o.name.startswith("Puente_SanRoque_"):
            o.hide_viewport = True
            o.hide_render = True
            continue
        if o.type in ("MESH", "EMPTY"):
            to_select.append(o)

    bpy.ops.object.select_all(action="DESELECT")
    for o in to_select:
        try:
            o.select_set(True)
        except Exception:
            pass

    # Export GLB with standard glTF 2.0 (Y-up automatic: three_x=X, three_y=Z, three_z=-Y)
    # Note: export_apply=True evaluates linked collection instances cleanly into GLB!
    bpy.ops.export_scene.gltf(
        filepath=str(OUT_GLB),
        export_format="GLB",
        use_selection=False,
        use_visible=True,
        use_renderable=True,
        export_yup=True,
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_materials="EXPORT",
        export_texcoords=False,
        export_normals=True,
        export_draco_mesh_compression_enable=False,
    )
    size_mb = OUT_GLB.stat().st_size / (1024 * 1024)
    print(f"[EXPORT_GLB] Exported {OUT_GLB} ({size_mb:.2f} MB)")

    # Write updated exterior_meta.json with verified V109 cameras (in glTF Y-up: x=X, y=Z_world, z=-Y)
    # Z_PB_WORLD = 15.61 -> P10 = 48.87, Terraza P14 = 62.62, Remate = 65.74
    meta = {
        "source_blend": "costa_posadas_maestro_v109.blend",
        "glb_file": "exterior_v109.glb",
        "version": "V109_CROQUIS_2026_12_14",
        "balcony_flush_corners_m": [0.56, 28.35],
        "pure_glass_balustrades": True,
        "balcony_railing_h_m": 1.11,
        "rooftop_pool_m": [3.50, 9.00],
        "bridge_azimuth_deg": 134.7,
        "cameras_gltf": [
            {
                "name": "CAM_V109_Aerea_Puente_SE",
                "pos": [-120.0, 92.0, -52.0],
                "target": [35.0, 44.0, -20.0],
                "lens_mm": 22.0
            },
            {
                "name": "CAM_V109_Fachada_Norte_Dron",
                "pos": [-38.0, 56.0, -98.0],
                "target": [14.455, 42.0, -14.0],
                "lens_mm": 24.0
            },
            {
                "name": "CAM_V109_Terraza_Pileta_3x9",
                "pos": [34.0, 74.0, -28.0],
                "target": [14.455, 62.6, -11.0],
                "lens_mm": 22.0
            },
            {
                "name": "CAM_V109_Peatonal_Costanera",
                "pos": [-26.0, 12.0, -128.0],
                "target": [14.455, 36.0, -14.0],
                "lens_mm": 24.0
            },
            {
                "name": "CAM_V109_Acceso_Calle_414",
                "pos": [50.0, 18.2, -16.0],
                "target": [28.3, 22.0, -12.0],
                "lens_mm": 22.0
            },
            {
                "name": "CAM_V109_Balcon_P10_Encarnacion",
                "pos": [22.0, 50.5, -16.4],
                "target": [22.0, 42.0, -1800.0],
                "lens_mm": 24.0
            },
            {
                "name": "CAM_V109_Balcon_P10_Puente_SE",
                "pos": [22.0, 50.5, -16.4],
                "target": [3081.0, 45.0, -128.0],
                "lens_mm": 32.0
            }
        ]
    }
    OUT_META.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    # Sync canonical V109 JSONs to Vercel assets
    shutil.copy2(ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V109.json", VERCEL_ASSETS / "canon.json")
    shutil.copy2(ROOT / r"_ground\CANON_DEFINITIVO\02_SISTEMA_ETIQUETADO_RENDERS_VIDEOS_EDMON.json", VERCEL_ASSETS / "tags.json")

    # Remove old exterior_v107.glb from Vercel deployment folder so we don't upload 23MB dead weight
    old_glb = VERCEL_ASSETS / "exterior_v107.glb"
    if old_glb.exists():
        old_glb.unlink()
        print("[EXPORT_GLB] Removed obsolete exterior_v107.glb from edmon_3d_vercel/assets")

    print("[EXPORT_GLB] Synced canon.json, tags.json, and exterior_meta.json (V109)")


if __name__ == "__main__":
    main()
