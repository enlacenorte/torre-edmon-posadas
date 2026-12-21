#!/usr/bin/env python3
"""
113_ejecutar_v2v_wan_vace_v109.py — Orquestador V2V "Caja Confinada" V109 (Wan 2.2 VACE)
----------------------------------------------------------------------------------------
Consume los paquetes de control renderizados por Blender (112_render_animatic_y_pases_v109.py):
  depth.mp4 + lineart.mp4 + clay_beauty.mp4 + ref_start.png + prompt.txt (<=60w) + negative.txt

Modos de ejecución:
  --generate-colab-notebook : Crea Torre_Edmon_V109_Wan22_VACE_Colab_L4.ipynb 100% ejecutable
                              para correr Wan 2.2 Fun VACE A14B FP8 (Comfy-Org oficial) en
                              Colab L4 (~US$0.05/clip) o A100 con Drive montado (CERO gasto API).
  --pack-shot <shot_id>     : Empaqueta beauty_frames/ y depth_frames/ de Blender en
                              clay_beauty.mp4, depth.mp4 y lineart.mp4 (H.264 720x1280 @ 16fps)
                              y verifica compuerta V109 sobre prompt.txt.
  --pack-all                : Empaqueta y valida las 6 tomas declaradas en shots_manifest_v109.json.
  --upscale-local <shot_id> : Escala v2v_wan_vace_720p.mp4 localmente a 1080x1920 ($0.00) y
                              ejecuta compuerta forense F8 (frame_qa_v109.py).
  --upscale-all             : Escala localmente y valida todas las tomas que tengan v2v_wan_vace_720p.mp4.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import cv2

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
SHOTS_BASE = Path(r"C:\Torre_Edmon_Studio\05_V109_Reels\shots")
MANIFEST = SHOTS_BASE / "shots_manifest_v109.json"
COLAB_DIR = Path(r"C:\Torre_Edmon_Studio\05_V109_Reels\colab")
GUARD_SCRIPT = ROOT / "qa_canon_v109_guard.py"
QA_SCRIPT = ROOT / "frame_qa_v109.py"


def check_guard(prompt_path: Path) -> None:
    res = subprocess.run(
        [sys.executable, str(GUARD_SCRIPT), "--verify-baseline", "--check-script", str(prompt_path), "--video-prompt"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise SystemExit(f"BLOCKED by qa_canon_v109_guard.py on {prompt_path}")


def _encode_png_sequence_h264(png_dir: Path, pattern: str, out_mp4: Path, fps: int = 16, crf: int = 16) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH")
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps),
        "-pattern_type", "sequence",
        "-start_number", "0",
        "-i", str(png_dir / pattern),
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {out_mp4}: {res.stderr}")


def build_control_videos(shot_dir: Path, fps: int = 16) -> dict:
    """Packs Blender beauty_frames & depth_frames into H.264 clay_beauty.mp4, depth.mp4, and lineart.mp4."""
    beauty_dir = shot_dir / "beauty_frames"
    depth_dir = shot_dir / "depth_frames"
    b_files = sorted(beauty_dir.glob("frame_*.png"))
    d_files = sorted(depth_dir.glob("depth_*.png"))
    if not b_files:
        raise FileNotFoundError(f"No beauty frames found in {beauty_dir}")
    if len(d_files) != len(b_files):
        raise RuntimeError(f"Frame count mismatch in {shot_dir.name}: beauty={len(b_files)}, depth={len(d_files)}")

    sample = cv2.imread(str(b_files[0]))
    H, W = sample.shape[:2]

    clay_mp4 = shot_dir / "clay_beauty.mp4"
    line_mp4 = shot_dir / "lineart.mp4"
    depth_mp4 = shot_dir / "depth.mp4"

    with tempfile.TemporaryDirectory(prefix="edmon_v109_pack_") as tmp:
        tmp_p = Path(tmp)
        b_seq = tmp_p / "b"
        l_seq = tmp_p / "l"
        d_seq = tmp_p / "d"
        b_seq.mkdir()
        l_seq.mkdir()
        d_seq.mkdir()

        for idx, (bf, df) in enumerate(zip(b_files, d_files)):
            im = cv2.imread(str(bf))
            cv2.imwrite(str(b_seq / f"f_{idx:04d}.png"), im)

            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(g, 35, 110)
            line_bgr = cv2.cvtColor(255 - edges, cv2.COLOR_GRAY2BGR)
            cv2.imwrite(str(l_seq / f"f_{idx:04d}.png"), line_bgr)

            dim = cv2.imread(str(df))
            if dim.shape[:2] != (H, W):
                dim = cv2.resize(dim, (W, H), interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(d_seq / f"f_{idx:04d}.png"), dim)

        _encode_png_sequence_h264(b_seq, "f_%04d.png", clay_mp4, fps=fps, crf=16)
        _encode_png_sequence_h264(l_seq, "f_%04d.png", line_mp4, fps=fps, crf=16)
        _encode_png_sequence_h264(d_seq, "f_%04d.png", depth_mp4, fps=fps, crf=14)

    return {
        "shot": shot_dir.name,
        "frames": len(b_files),
        "resolution": f"{W}x{H}",
        "fps": fps,
        "clay_beauty_kb": round(clay_mp4.stat().st_size / 1024, 1),
        "lineart_kb": round(line_mp4.stat().st_size / 1024, 1),
        "depth_kb": round(depth_mp4.stat().st_size / 1024, 1),
        "ref_start": str(shot_dir / "ref_start.png"),
    }


def run_fal_vace_depth(shot_dir: Path, seed: int = 1092026) -> dict:
    """Runs fal-ai/wan-vace-14b/depth strictly at 720p (9:16, 81f @ 16fps) consuming Blender depth.mp4."""
    import fal_client

    if not os.environ.get("FAL_KEY"):
        raise RuntimeError("FAL_KEY not set. Run via secrets_loader.py run -- ...")

    depth_mp4 = shot_dir / "depth.mp4"
    prompt_p = shot_dir / "prompt.txt"
    neg_p = shot_dir / "negative.txt"
    if not depth_mp4.exists():
        raise FileNotFoundError(f"Missing Blender F6 depth.mp4: {depth_mp4}")

    check_guard(prompt_p)
    prompt_txt = prompt_p.read_text(encoding="utf-8").strip()
    neg_txt = neg_p.read_text(encoding="utf-8").strip()

    print(f"[FAL VACE] Uploading {depth_mp4.name} ({depth_mp4.stat().st_size/1024:.1f} KB) for {shot_dir.name}...", flush=True)
    video_url = fal_client.upload_file(str(depth_mp4))
    print(f"[FAL VACE] Submitting fal-ai/wan-vace-14b/depth (720p, 9:16, 81f, preprocess=False, seed={seed})...", flush=True)

    def _on_queue_update(update):
        if hasattr(update, "logs") and update.logs:
            for lg in update.logs:
                msg = lg.get("message") if isinstance(lg, dict) else str(lg)
                print(f"  [fal] {msg}", flush=True)

    result = fal_client.subscribe(
        "fal-ai/wan-vace-14b/depth",
        arguments={
            "video_url": video_url,
            "preprocess": False,
            "prompt": prompt_txt,
            "negative_prompt": neg_txt,
            "resolution": "720p",
            "aspect_ratio": "9:16",
            "num_frames": 81,
            "frames_per_second": 16,
            "match_input_num_frames": True,
            "match_input_frames_per_second": True,
            "num_inference_steps": 30,
            "guidance_scale": 5.0,
            "shift": 5.0,
            "sampler": "unipc",
            "acceleration": "regular",
            "enable_prompt_expansion": False,
            "enable_safety_checker": True,
            "video_quality": "high",
            "video_write_mode": "balanced",
            "seed": seed,
        },
        with_logs=True,
        on_queue_update=_on_queue_update,
    )

    out_url = result["video"]["url"]
    out_mp4 = shot_dir / "v2v_wan_vace_720p.mp4"
    urllib.request.urlretrieve(out_url, str(out_mp4))
    meta = {
        "shot": shot_dir.name,
        "endpoint": "fal-ai/wan-vace-14b/depth",
        "resolution": "720p",
        "seed": result.get("seed", seed),
        "est_cost_usd": 0.50,
        "output_mp4": str(out_mp4),
        "size_mb": round(out_mp4.stat().st_size / 1e6, 2),
    }
    (shot_dir / "fal_vace_receipt.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[FAL VACE OK] {shot_dir.name} -> {out_mp4} ({meta['size_mb']} MB)", flush=True)
    return meta


def upscale_and_qa_shot(shot_dir: Path) -> dict:
    """Upscales v2v_wan_vace_720p.mp4 to 1080x1920 locally ($0.00) and runs F8 frame_qa_v109.py."""
    in_mp4 = shot_dir / "v2v_wan_vace_720p.mp4"
    if not in_mp4.exists():
        raise FileNotFoundError(f"Missing V2V output: {in_mp4}")

    out_1080 = shot_dir / "v2v_wan_vace_1080x1920.mp4"
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH")

    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(in_mp4),
        "-an",
        "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0.0",
        "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(out_1080),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg upscale failed: {res.stderr}")

    qa_res = subprocess.run(
        [sys.executable, str(QA_SCRIPT), "--shot-dir", str(shot_dir), "--generated-mp4", str(in_mp4)],
        capture_output=True, text=True,
    )
    return {
        "shot": shot_dir.name,
        "upscaled_1080p": str(out_1080),
        "qa_returncode": qa_res.returncode,
        "qa_report": json.loads(qa_res.stdout) if qa_res.stdout.strip().startswith("{") else qa_res.stdout,
    }


def generate_colab_notebook() -> Path:
    COLAB_DIR.mkdir(parents=True, exist_ok=True)
    nb_path = COLAB_DIR / "Torre_Edmon_V109_Wan22_VACE_Colab_L4.ipynb"

    cell_setup_md = [
        "# Torre Edmon V109 — Pipeline V2V 'Caja Confinada' (Wan 2.2 Fun VACE A14B FP8 en Colab L4 / A100)\n",
        "\n",
        "**Arquitectura 100% canónica V109 (Cero APIs de pago, ~US$0.05/clip en Colab L4):**\n",
        "- Geometría fija 100% desde Blender (`depth.mp4` logarítmico + `lineart.mp4` + `clay_beauty.mp4` a `720×1280 @ 16fps`, 81 frames = 5.06 s).\n",
        "- Motor oficial nativo **ComfyUI Core (`WanVaceToVideo` + `TrimVideoLatent`)** sin nodos externos frágiles.\n",
        "- Pesos verificados de **Comfy-Org/Wan_2.2_ComfyUI_Repackaged** (`wan2.2_fun_vace_high_noise_14B_fp8_scaled` + `low_noise` + `LightX2V 4-step LoRA` + `UMT5-XXL FP8` + `Wan 2.1 VAE`), cacheados en Google Drive.\n",
        "- Salida guardada automáticamente en `MyDrive/Torre_Edmon_V109/shots/<shot_id>/v2v_wan_vace_720p.mp4`.\n",
        "\n",
        "### Instrucciones rápidas (Entorno de ejecución → Cambiar tipo de entorno → **GPU L4** o **A100**)\n",
        "1. Ejecutá **Entorno de ejecución → Ejecutar todas** (`Ctrl+F9`).\n",
        "2. Esperá ~5–8 min la primera vez (descarga y cacheo de pesos en Drive; en sesiones futuras es instantáneo) + ~1,5 min por toma en L4.\n",
        "3. Al terminar, las 6 tomas `v2v_wan_vace_720p.mp4` quedan en tu Drive listas para QA forense F8 (`frame_qa_v109.py`) y escalado local gratuito a `1080×1920`.\n",
    ]

    cell_1_mount = [
        "# 1. Montar Google Drive, verificar GPU y comprobar paquetes F6\n",
        "import os, glob, subprocess\n",
        "from pathlib import Path\n",
        "from google.colab import drive\n",
        "\n",
        "drive.mount('/content/drive')\n",
        "print(subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv']).decode())\n",
        "\n",
        "DRIVE_ROOT = Path('/content/drive/MyDrive/Torre_Edmon_V109')\n",
        "SHOTS_DIR = DRIVE_ROOT / 'shots'\n",
        "MODEL_CACHE = DRIVE_ROOT / 'models_cache'\n",
        "MODEL_CACHE.mkdir(parents=True, exist_ok=True)\n",
        "\n",
        "shots = sorted([Path(p) for p in glob.glob(str(SHOTS_DIR / 'R*')) if Path(p).is_dir()])\n",
        "assert shots, f'No se encontraron carpetas R* en {SHOTS_DIR}. Verificá la ruta en Drive.'\n",
        "print(f'Paquetes F6 encontrados ({len(shots)}):')\n",
        "for s in shots:\n",
        "    has_d = (s / 'depth.mp4').exists()\n",
        "    has_l = (s / 'lineart.mp4').exists()\n",
        "    has_p = (s / 'prompt.txt').exists()\n",
        "    done = (s / 'v2v_wan_vace_720p.mp4').exists()\n",
        "    print(f'  - {s.name}: depth={has_d} lineart={has_l} prompt={has_p} | ya_renderizado={done}')\n",
    ]

    cell_2_install = [
        "# 2. Instalar ComfyUI oficial (sin custom nodes externos -> 0 conflictos de dependencias)\n",
        "import os, subprocess\n",
        "\n",
        "COMFY_DIR = '/content/ComfyUI'\n",
        "if not os.path.exists(COMFY_DIR):\n",
        "    subprocess.run(['git', 'clone', '--depth', '1', 'https://github.com/comfyanonymous/ComfyUI.git', COMFY_DIR], check=True)\n",
        "\n",
        "subprocess.run([\n",
        "    'pip', 'install', '-q', '--upgrade',\n",
        "    '-r', f'{COMFY_DIR}/requirements.txt',\n",
        "    'huggingface_hub[hf_transfer]', 'av', 'imageio[ffmpeg]'\n",
        "], check=True)\n",
        "print('ComfyUI listo en', COMFY_DIR)\n",
    ]

    cell_3_models = [
        "# 3. Descargar y cachear modelos Wan 2.2 Fun VACE A14B FP8 en Google Drive (se descarga 1 sola vez)\n",
        "import os\n",
        "from pathlib import Path\n",
        "from huggingface_hub import hf_hub_download\n",
        "\n",
        "os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '1'\n",
        "\n",
        "REPO_WAN22 = 'Comfy-Org/Wan_2.2_ComfyUI_Repackaged'\n",
        "MODELS_SPEC = [\n",
        "    (REPO_WAN22, 'split_files/diffusion_models/wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors', 'diffusion_models', 'wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors'),\n",
        "    (REPO_WAN22, 'split_files/diffusion_models/wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors', 'diffusion_models', 'wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors'),\n",
        "    (REPO_WAN22, 'split_files/loras/wan2.2_t2v_lightx2v_4steps_lora_v1.1_high_noise.safetensors', 'loras', 'wan2.2_t2v_lightx2v_4steps_lora_v1.1_high_noise.safetensors'),\n",
        "    (REPO_WAN22, 'split_files/loras/wan2.2_t2v_lightx2v_4steps_lora_v1.1_low_noise.safetensors', 'loras', 'wan2.2_t2v_lightx2v_4steps_lora_v1.1_low_noise.safetensors'),\n",
        "    (REPO_WAN22, 'split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors', 'text_encoders', 'umt5_xxl_fp8_e4m3fn_scaled.safetensors'),\n",
        "    (REPO_WAN22, 'split_files/vae/wan_2.1_vae.safetensors', 'vae', 'wan_2.1_vae.safetensors'),\n",
        "]\n",
        "\n",
        "for repo, remote_path, subdir, fname in MODELS_SPEC:\n",
        "    cache_sub = MODEL_CACHE / subdir\n",
        "    cache_sub.mkdir(parents=True, exist_ok=True)\n",
        "    cached_file = cache_sub / fname\n",
        "    if not cached_file.exists():\n",
        "        print(f'Descargando {fname} desde {repo}...')\n",
        "        dl_path = hf_hub_download(repo_id=repo, filename=remote_path, local_dir=str(MODEL_CACHE / '_hf_tmp'))\n",
        "        os.replace(dl_path, cached_file)\n",
        "    else:\n",
        "        print(f'Cache HIT: {fname} ({cached_file.stat().st_size / 1e9:.2f} GB)')\n",
        "\n",
        "    comfy_target = Path('/content/ComfyUI/models') / subdir / fname\n",
        "    comfy_target.parent.mkdir(parents=True, exist_ok=True)\n",
        "    if comfy_target.is_symlink() or comfy_target.exists():\n",
        "        comfy_target.unlink()\n",
        "    comfy_target.symlink_to(cached_file)\n",
        "\n",
        "print('Todos los modelos Wan 2.2 Fun VACE A14B FP8 enlazados en ComfyUI.')\n",
    ]

    cell_4_server = [
        "# 4. Iniciar servidor ComfyUI headless en GPU (--lowvram optimo para L4 24GB con MoE 14B)\n",
        "import subprocess, time, urllib.request, json\n",
        "\n",
        "COMFY_URL = 'http://127.0.0.1:8188'\n",
        "log_file = open('/content/comfyui_server.log', 'w')\n",
        "comfy_proc = subprocess.Popen(\n",
        "    ['python3', '/content/ComfyUI/main.py', '--listen', '127.0.0.1', '--port', '8188', '--lowvram', '--disable-auto-launch'],\n",
        "    stdout=log_file, stderr=subprocess.STDOUT\n",
        ")\n",
        "\n",
        "ready = False\n",
        "for attempt in range(90):\n",
        "    try:\n",
        "        with urllib.request.urlopen(f'{COMFY_URL}/object_info/WanVaceToVideo', timeout=3) as r:\n",
        "            info = json.loads(r.read().decode())\n",
        "            if 'WanVaceToVideo' in info:\n",
        "                ready = True\n",
        "                break\n",
        "    except Exception:\n",
        "        time.sleep(2)\n",
        "\n",
        "if not ready:\n",
        "    print(open('/content/comfyui_server.log').read()[-3000:])\n",
        "    raise RuntimeError('ComfyUI no arranco en 180s')\n",
        "\n",
        "print('ComfyUI API ACTIVA en', COMFY_URL, '| Nodo WanVaceToVideo verificado OK')\n",
    ]

    cell_5_run = [
        "# 5. Ejecutar lote V2V 'Caja Confinada' V109 sobre las 6 tomas (720x1280 @ 16fps, 81 frames)\n",
        "import json, shutil, time, urllib.request\n",
        "from pathlib import Path\n",
        "\n",
        "# === CONFIGURACION DE PRODUCCION V109 ===\n",
        "CONTROL_FILE = 'depth.mp4'   # 'depth.mp4' (recomendado log-depth Blender) o 'lineart.mp4'\n",
        "VACE_STRENGTH = 0.85         # Bloqueo geometrico V109 (rango recomendado: 0.80 - 0.95)\n",
        "USE_FAST_LORA = True         # True = LightX2V 8 pasos (CFG 1.0, ~90s/clip en L4) | False = 20 pasos (CFG 3.5)\n",
        "SEED_BASE = 1092026\n",
        "FORCE_RERUN = False          # True para sobreescribir clips ya existentes en Drive\n",
        "ONLY_SHOTS = []              # Ej: ['R1_S1_dron_aproximacion_NE'] para probar 1 sola toma primero; [] = las 6\n",
        "\n",
        "COMFY_IN = Path('/content/ComfyUI/input')\n",
        "COMFY_OUT = Path('/content/ComfyUI/output')\n",
        "\n",
        "def build_vace_workflow(shot_id: str, control_filename: str, prompt_text: str, negative_text: str, seed: int) -> dict:\n",
        "    steps = 8 if USE_FAST_LORA else 20\n",
        "    split_step = 4 if USE_FAST_LORA else 10\n",
        "    cfg = 1.0 if USE_FAST_LORA else 3.5\n",
        "    shift = 5.0 if USE_FAST_LORA else 8.0\n",
        "\n",
        "    wf = {\n",
        "        '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors', 'weight_dtype': 'default'}},\n",
        "        '2': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors', 'weight_dtype': 'default'}},\n",
        "        '3': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'umt5_xxl_fp8_e4m3fn_scaled.safetensors', 'type': 'wan', 'device': 'default'}},\n",
        "        '4': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'wan_2.1_vae.safetensors'}},\n",
        "        '5': {'class_type': 'CLIPTextEncode', 'inputs': {'text': prompt_text, 'clip': ['3', 0]}},\n",
        "        '6': {'class_type': 'CLIPTextEncode', 'inputs': {'text': negative_text, 'clip': ['3', 0]}},\n",
        "        '7': {'class_type': 'LoadVideo', 'inputs': {'file': control_filename}},\n",
        "        '8': {'class_type': 'GetVideoComponents', 'inputs': {'video': ['7', 0]}},\n",
        "        '9': {\n",
        "            'class_type': 'WanVaceToVideo',\n",
        "            'inputs': {\n",
        "                'positive': ['5', 0],\n",
        "                'negative': ['6', 0],\n",
        "                'vae': ['4', 0],\n",
        "                'width': 720,\n",
        "                'height': 1280,\n",
        "                'length': 81,\n",
        "                'batch_size': 1,\n",
        "                'strength': VACE_STRENGTH,\n",
        "                'control_video': ['8', 0],\n",
        "            },\n",
        "        },\n",
        "    }\n",
        "\n",
        "    if USE_FAST_LORA:\n",
        "        wf['10'] = {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': 'wan2.2_t2v_lightx2v_4steps_lora_v1.1_high_noise.safetensors', 'strength_model': 1.0}}\n",
        "        wf['11'] = {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['2', 0], 'lora_name': 'wan2.2_t2v_lightx2v_4steps_lora_v1.1_low_noise.safetensors', 'strength_model': 1.0}}\n",
        "        high_src, low_src = ['10', 0], ['11', 0]\n",
        "    else:\n",
        "        high_src, low_src = ['1', 0], ['2', 0]\n",
        "\n",
        "    wf['12'] = {'class_type': 'ModelSamplingSD3', 'inputs': {'model': high_src, 'shift': shift}}\n",
        "    wf['13'] = {'class_type': 'ModelSamplingSD3', 'inputs': {'model': low_src, 'shift': shift}}\n",
        "    wf['14'] = {\n",
        "        'class_type': 'KSamplerAdvanced',\n",
        "        'inputs': {\n",
        "            'model': ['12', 0],\n",
        "            'add_noise': 'enable',\n",
        "            'noise_seed': seed,\n",
        "            'steps': steps,\n",
        "            'cfg': cfg,\n",
        "            'sampler_name': 'euler',\n",
        "            'scheduler': 'simple',\n",
        "            'positive': ['9', 0],\n",
        "            'negative': ['9', 1],\n",
        "            'latent_image': ['9', 2],\n",
        "            'start_at_step': 0,\n",
        "            'end_at_step': split_step,\n",
        "            'return_with_leftover_noise': 'enable',\n",
        "        },\n",
        "    }\n",
        "    wf['15'] = {\n",
        "        'class_type': 'KSamplerAdvanced',\n",
        "        'inputs': {\n",
        "            'model': ['13', 0],\n",
        "            'add_noise': 'disable',\n",
        "            'noise_seed': seed,\n",
        "            'steps': steps,\n",
        "            'cfg': cfg,\n",
        "            'sampler_name': 'euler',\n",
        "            'scheduler': 'simple',\n",
        "            'positive': ['9', 0],\n",
        "            'negative': ['9', 1],\n",
        "            'latent_image': ['14', 0],\n",
        "            'start_at_step': split_step,\n",
        "            'end_at_step': 10000,\n",
        "            'return_with_leftover_noise': 'disable',\n",
        "        },\n",
        "    }\n",
        "    wf['16'] = {'class_type': 'TrimVideoLatent', 'inputs': {'samples': ['15', 0], 'trim_amount': ['9', 3]}}\n",
        "    wf['17'] = {'class_type': 'VAEDecode', 'inputs': {'samples': ['16', 0], 'vae': ['4', 0]}}\n",
        "    wf['18'] = {'class_type': 'CreateVideo', 'inputs': {'images': ['17', 0], 'fps': 16.0}}\n",
        "    wf['19'] = {'class_type': 'SaveVideo', 'inputs': {'video': ['18', 0], 'filename_prefix': f'edmon_v109/{shot_id}', 'format': 'mp4'}}\n",
        "    return wf\n",
        "\n",
        "def submit_and_wait(workflow: dict, shot_id: str) -> Path:\n",
        "    payload = json.dumps({'prompt': workflow}).encode('utf-8')\n",
        "    req = urllib.request.Request(f'{COMFY_URL}/prompt', data=payload, headers={'Content-Type': 'application/json'})\n",
        "    try:\n",
        "        with urllib.request.urlopen(req, timeout=30) as r:\n",
        "            resp = json.loads(r.read().decode())\n",
        "    except urllib.error.HTTPError as e:\n",
        "        raise RuntimeError(f'ComfyUI rechazo workflow para {shot_id}: {e.read().decode()}')\n",
        "\n",
        "    pid = resp['prompt_id']\n",
        "    t0 = time.time()\n",
        "    while True:\n",
        "        with urllib.request.urlopen(f'{COMFY_URL}/history/{pid}', timeout=15) as r:\n",
        "            hist = json.loads(r.read().decode())\n",
        "        if pid in hist:\n",
        "            entry = hist[pid]\n",
        "            status = entry.get('status', {})\n",
        "            if status.get('status_str') == 'error':\n",
        "                raise RuntimeError(f'Error ejecutando {shot_id}: {json.dumps(status, indent=2)}')\n",
        "            outputs = entry.get('outputs', {}).get('19', {})\n",
        "            for key in ('images', 'videos', 'gifs'):\n",
        "                items = outputs.get(key, [])\n",
        "                if items:\n",
        "                    info = items[0]\n",
        "                    sub = info.get('subfolder', '')\n",
        "                    return COMFY_OUT / sub / info['filename'] if sub else COMFY_OUT / info['filename']\n",
        "            raise RuntimeError(f'Salida no encontrada en nodo 19 para {shot_id}: {outputs}')\n",
        "        elapsed = int(time.time() - t0)\n",
        "        if elapsed % 20 == 0:\n",
        "            print(f'  [{shot_id}] procesando V2V... ({elapsed}s)', flush=True)\n",
        "        time.sleep(5)\n",
        "\n",
        "target_shots = [s for s in shots if not ONLY_SHOTS or s.name in ONLY_SHOTS]\n",
        "for idx, sdir in enumerate(target_shots):\n",
        "    out_drive = sdir / 'v2v_wan_vace_720p.mp4'\n",
        "    if out_drive.exists() and not FORCE_RERUN:\n",
        "        print(f'[SKIP] {sdir.name} ya existe en Drive ({out_drive.stat().st_size/1e6:.2f} MB)')\n",
        "        continue\n",
        "\n",
        "    src_ctrl = sdir / CONTROL_FILE\n",
        "    assert src_ctrl.exists(), f'Falta {src_ctrl}'\n",
        "    in_name = f'{sdir.name}_{CONTROL_FILE}'\n",
        "    shutil.copy2(src_ctrl, COMFY_IN / in_name)\n",
        "\n",
        "    prompt_txt = (sdir / 'prompt.txt').read_text(encoding='utf-8').strip()\n",
        "    neg_txt = (sdir / 'negative.txt').read_text(encoding='utf-8').strip()\n",
        "\n",
        "    print(f'\\n=== [{idx+1}/{len(target_shots)}] Iniciando {sdir.name} (control={CONTROL_FILE}, strength={VACE_STRENGTH}) ===')\n",
        "    t_start = time.time()\n",
        "    wf = build_vace_workflow(sdir.name, in_name, prompt_txt, neg_txt, SEED_BASE + idx)\n",
        "    out_local = submit_and_wait(wf, sdir.name)\n",
        "    shutil.copy2(out_local, out_drive)\n",
        "    print(f'[OK] {sdir.name} -> {out_drive} ({out_drive.stat().st_size/1e6:.2f} MB) en {time.time()-t_start:.1f}s')\n",
    ]

    cell_6_preview = [
        "# 6. Previsualizacion directa en Colab de las tomas renderizadas\n",
        "from IPython.display import HTML, display\n",
        "import base64\n",
        "\n",
        "cards = []\n",
        "for sdir in shots:\n",
        "    mp4 = sdir / 'v2v_wan_vace_720p.mp4'\n",
        "    if mp4.exists():\n",
        "        b64 = base64.b64encode(mp4.read_bytes()).decode('ascii')\n",
        "        cards.append(\n",
        "            f'<div style=\"display:inline-block;margin:8px;text-align:center;vertical-align:top\">'\n",
        "            f'<div style=\"font:600 12px monospace;margin-bottom:4px\">{sdir.name}</div>'\n",
        "            f'<video width=\"240\" controls loop muted autoplay playsinline src=\"data:video/mp4;base64,{b64}\"></video>'\n",
        "            f'</div>'\n",
        "        )\n",
        "display(HTML(''.join(cards) if cards else '<p>Sin clips generados aun.</p>'))\n",
    ]

    nb = {
        "nbformat": 4,
        "nbformat_minor": 0,
        "metadata": {
            "colab": {"provenance": [], "gpuType": "L4"},
            "kernelspec": {"name": "python3", "display_name": "Python 3"},
            "accelerator": "GPU",
        },
        "cells": [
            {"cell_type": "markdown", "metadata": {}, "source": cell_setup_md},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell_1_mount},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell_2_install},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell_3_models},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell_4_server},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell_5_run},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell_6_preview},
        ],
    }
    nb_path.write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[F7] Generated executable Colab L4 notebook: {nb_path} ({nb_path.stat().st_size} bytes)")
    return nb_path


def main():
    ap = argparse.ArgumentParser(description="Torre Edmon V109 V2V Wan VACE Orchestrator")
    ap.add_argument("--generate-colab-notebook", action="store_true")
    ap.add_argument("--pack-shot", type=str, default="")
    ap.add_argument("--pack-all", action="store_true")
    ap.add_argument("--upscale-local", type=str, default="")
    ap.add_argument("--upscale-all", action="store_true")
    ap.add_argument("--fal-vace-shots", nargs="+", default=[], help="Shot IDs to run on fal-ai/wan-vace-14b/depth (720p)")
    ap.add_argument("--i-confirm-paid-budget", type=float, default=0.0, help="Explicit USD budget cap confirmed by user")
    args = ap.parse_args()

    if args.generate_colab_notebook:
        generate_colab_notebook()

    if args.fal_vace_shots:
        est_total = 0.50 * len(args.fal_vace_shots)
        if args.i_confirm_paid_budget < est_total:
            raise SystemExit(
                f"BLOCKED: estimated cost US${est_total:.2f} exceeds --i-confirm-paid-budget US${args.i_confirm_paid_budget:.2f}"
            )
        out = []
        for idx, sid in enumerate(args.fal_vace_shots):
            out.append(run_fal_vace_depth(SHOTS_BASE / sid, seed=1092026 + idx))
        print(json.dumps({"fal_vace_results": out, "est_total_usd": est_total}, indent=2))

    if args.pack_shot:
        sdir = SHOTS_BASE / args.pack_shot
        check_guard(sdir / "prompt.txt")
        info = build_control_videos(sdir)
        print(json.dumps(info, indent=2))

    if args.pack_all:
        cfg = json.loads(MANIFEST.read_text(encoding="utf-8"))
        fps = int(cfg["render_spec"]["fps"])
        results = []
        for s in cfg["shots"]:
            sdir = SHOTS_BASE / s["id"]
            check_guard(sdir / "prompt.txt")
            results.append(build_control_videos(sdir, fps=fps))
        print(json.dumps({"packed_shots": results}, indent=2))

    if args.upscale_local:
        sdir = SHOTS_BASE / args.upscale_local
        print(json.dumps(upscale_and_qa_shot(sdir), indent=2, ensure_ascii=False))

    if args.upscale_all:
        cfg = json.loads(MANIFEST.read_text(encoding="utf-8"))
        out = []
        for s in cfg["shots"]:
            sdir = SHOTS_BASE / s["id"]
            if (sdir / "v2v_wan_vace_720p.mp4").exists():
                out.append(upscale_and_qa_shot(sdir))
        print(json.dumps({"upscaled_and_qa": out}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
