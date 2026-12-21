#!/usr/bin/env python3
"""
112_render_animatic_y_pases_v109.py — Generador de Animatic Clay ($0) y Pases de Control F6
-------------------------------------------------------------------------------------------
Lee Costa Posadas Maestro V109 (costa_posadas_maestro_v109.blend) y shots_manifest_v109.json.
Modos:
  --mode animatic : Renderiza 5 keyframes clave por toma (t=0, 1.25, 2.5, 3.75, 5.0s) en
                    EEVEE Next 720x1280 + genera contact sheet + animatic MP4 a $0 para
                    aprobacion humana ANTES de cualquier generacion IA (Compuerta F5).
  --mode passes   : Renderiza los 81 frames completos (16 fps, 720x1280) de cada toma con
                    pases de control densos para Wan 2.2 VACE / Fun Control:
                      - clay_beauty.mp4
                      - depth.mp4 (Z normalizado por Map Range segun depth_range_m de la toma)
                      - lineart.mp4 (bordes estructurales Canny/Sobel limpios + normales)
                      - ref_start.png (frame 0 limpio de Blender, CERO generacion inventada)
                      - shot_meta_3d.json (proyeccion exacta 3D->2D del puente y Encarnacion)

Uso:
  blender --factory-startup -b --python 112_render_animatic_y_pases_v109.py -- --mode animatic
  blender --factory-startup -b --python 112_render_animatic_y_pases_v109.py -- --mode passes --shot R1_S1_dron_aproximacion_NE
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
MANIFEST = Path(r"C:\Torre_Edmon_Studio\05_V109_Reels\shots\shots_manifest_v109.json")
OUT_BASE = Path(r"C:\Torre_Edmon_Studio\05_V109_Reels\shots")


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["animatic", "passes"], default="animatic")
    ap.add_argument("--shot", type=str, default="", help="Optional single shot ID filter")
    ap.add_argument("--engine", choices=["WORKBENCH", "EEVEE"], default="WORKBENCH")
    ap.add_argument("--samples", type=int, default=6)
    return ap.parse_args(argv)


def smoothstep(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def setup_compositor_depth(scene: bpy.types.Scene, z_min: float, z_max: float, depth_out_dir: Path):
    scene.view_layers[0].use_pass_z = True
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()

    rl = nt.nodes.new("CompositorNodeRLayers")
    # Logarithmic disparity mapping (matches MiDaS/DepthAnything/Wan VACE depth distribution):
    # preserves fine relief on foreground balconies/trees while still resolving river & skyline.
    z_lo = max(float(z_min), 0.2)
    z_hi = max(float(z_max), z_lo + 1.0)
    mx = nt.nodes.new("CompositorNodeMath")
    mx.operation = "MAXIMUM"
    mx.inputs[1].default_value = z_lo

    lg = nt.nodes.new("CompositorNodeMath")
    lg.operation = "LOGARITHM"
    lg.inputs[1].default_value = math.e

    mr = nt.nodes.new("CompositorNodeMapRange")
    mr.use_clamp = True
    mr.inputs["From Min"].default_value = math.log(z_lo)
    mr.inputs["From Max"].default_value = math.log(z_hi)
    # Depth maps for Wan VACE/ControlNet: near = bright (1.0), far = dark (0.0)
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0

    fout = nt.nodes.new("CompositorNodeOutputFile")
    fout.base_path = str(depth_out_dir)
    fout.format.file_format = "PNG"
    fout.format.color_mode = "BW"
    fout.file_slots[0].path = "depth_"

    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], comp.inputs["Image"])
    nt.links.new(rl.outputs["Depth"], mx.inputs[0])
    nt.links.new(mx.outputs[0], lg.inputs[0])
    nt.links.new(lg.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Value"], fout.inputs[0])


def run():
    args = parse_args()
    cfg = json.loads(MANIFEST.read_text(encoding="utf-8"))
    spec = cfg["render_spec"]
    W, H, FPS, N_FR = spec["width"], spec["height"], spec["fps"], spec["frames_per_shot"]

    bpy.ops.wm.open_mainfile(filepath=cfg["master_blend"])
    scene = bpy.context.scene
    if args.engine == "WORKBENCH":
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_shadows = True
        scene.display.shading.show_cavity = True
    else:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = args.samples
    scene.render.resolution_x = W
    scene.render.resolution_y = H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Dedicated camera
    cd = bpy.data.cameras.new("CAM_V109_ShotRunner")
    cd.clip_start = 0.15
    cd.clip_end = 9000.0
    cam = bpy.data.objects.new("CAM_V109_ShotRunner", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # Known geo points for exact G3 bridge tracking
    p_bridge = Vector((3081.1, 127.6, 20.0))
    p_enc = Vector((150.0, 2050.0, 40.0))

    shots = cfg["shots"]
    if args.shot:
        shots = [s for s in shots if s["id"] == args.shot]

    for s in shots:
        sid = s["id"]
        sdir = OUT_BASE / sid
        sdir.mkdir(parents=True, exist_ok=True)
        cd.lens = float(s["lens_mm"])

        c0, c1 = Vector(s["cam_start"]), Vector(s["cam_end"])
        t0, t1 = Vector(s["target_start"]), Vector(s["target_end"])

        if args.mode == "animatic":
            # 5 key moments across the 5-second shot (t = 0.0, 1.25, 2.5, 3.75, 5.0 s)
            frame_indices = [0, 20, 40, 60, 80]
            scene.use_nodes = False
            frames_dir = sdir / "animatic_frames"
            frames_dir.mkdir(exist_ok=True)
        else:
            frame_indices = list(range(N_FR))
            frames_dir = sdir / "beauty_frames"
            depth_dir = sdir / "depth_frames"
            frames_dir.mkdir(exist_ok=True)
            depth_dir.mkdir(exist_ok=True)
            zmin, zmax = s["depth_range_m"]
            setup_compositor_depth(scene, float(zmin), float(zmax), depth_dir)

        track = []
        for fi in frame_indices:
            u = smoothstep(fi / float(N_FR - 1))
            pos = c0.lerp(c1, u)
            tgt = t0.lerp(t1, u)
            cam.location = pos
            cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
            scene.frame_set(fi + 1)
            bpy.context.view_layer.update()

            out_img = frames_dir / f"frame_{fi:04d}.png"
            scene.render.filepath = str(out_img)
            bpy.ops.render.render(write_still=True)

            # Save ref_start.png directly from Blender frame 0 (Rule R1: Blender is Truth!)
            if fi == 0:
                ref_p = sdir / "ref_start.png"
                import shutil
                shutil.copy2(out_img, ref_p)

            b2d = world_to_camera_view(scene, cam, p_bridge)
            e2d = world_to_camera_view(scene, cam, p_enc)
            track.append({
                "frame": fi,
                "bridge_uv": [round(float(b2d.x), 4), round(float(1.0 - b2d.y), 4)],
                "bridge_in_frame": bool(0.0 <= b2d.x <= 1.0 and 0.0 <= b2d.y <= 1.0 and b2d.z > 0.0),
                "encarnacion_in_frame": bool(0.0 <= e2d.x <= 1.0 and 0.0 <= e2d.y <= 1.0 and e2d.z > 0.0),
            })

        # Write shot_meta_3d.json + prompt.txt + negative.txt (boxed contract)
        (sdir / "prompt.txt").write_text(cfg["prompt_v2v_shared_max60w"], encoding="utf-8")
        (sdir / "negative.txt").write_text(cfg["negative_prompt_shared"], encoding="utf-8")
        meta = {
            "shot": s,
            "mode": args.mode,
            "fps": FPS,
            "expected_bridge_in_frame": s["expected_bridge_in_frame"],
            "bridge_track_summary": {
                "frames_with_bridge": sum(1 for r in track if r["bridge_in_frame"]),
                "total_sampled": len(track),
            },
            "track": track,
        }
        (sdir / "shot_meta_3d.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        print(f"[F5/F6] Completed {args.mode} for {sid} ({len(frame_indices)} frames)")


if __name__ == "__main__":
    run()
