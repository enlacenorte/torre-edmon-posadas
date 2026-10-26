# -*- coding: utf-8 -*-
"""
Generador de Guía y Formato Storyboard para Google Flow (Imagen + Veo 3.1)
Proyecto: Torre Edmon - Walkthrough Audiovisual
"""

import os
import json

BASE_DIR = r"D:\Proyecto viseo torre edmon"

# Cargar el compilado existente
with open(os.path.join(BASE_DIR, "pipeline_walkthrough_compilado.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

secuencias = data["secuencias"]

# Mapeo de audio nativo y dirección de cámara específica para Google Flow / Veo 3.1
audio_and_flow_specs = {
    "S00a": {
        "lens": "24mm Ultra Wide",
        "cam_direction": "Slow ascending drone pull-up and forward tilt",
        "ambient_audio": "Gentle river breeze, rustling subtropical tree leaves, distant warm sunset atmosphere",
        "lighting": "Golden hour sunlight reflecting warm orange and gold off the Paraná river surface"
    },
    "S00b": {
        "lens": "35mm Eye Level",
        "cam_direction": "Smooth handheld walking forward along the coastal promenade",
        "ambient_audio": "Distant river water lapping, subtle evening city breeze, calm street footsteps",
        "lighting": "Soft diffused overcast daylight, warm ambient glow"
    },
    "S00c": {
        "lens": "50mm Cinematic",
        "cam_direction": "Static architectural telephoto framing over tree canopy",
        "ambient_audio": "Subtle distant breeze, distant birds calling in the river canyon",
        "lighting": "Late afternoon sun illuminating the white rounded balcony facades and bronze spine"
    },
    "S01": {
        "lens": "24mm Wide",
        "cam_direction": "Push-in starting inside brushed stainless steel elevator cabin as doors slide open smoothly into foyer",
        "ambient_audio": "Soft hydraulic elevator chime, smooth metallic sliding door glide, footsteps on oak floor",
        "lighting": "Warm recessed ceiling LED cove light (3000K), soft shadows"
    },
    "S02": {
        "lens": "24mm Cinematic One-Point Perspective",
        "cam_direction": "Smooth slow dolly forward along the main axis entering the 84 sqm open living-dining",
        "ambient_audio": "Acoustic warmth of open interior, subtle rustle of linen curtains, distant muffled river breeze",
        "lighting": "Dramatic golden hour sunlight streaming low through the floor-to-ceiling glass wall, raking warm wood grain"
    },
    "S03": {
        "lens": "28mm Wide",
        "cam_direction": "Slow graceful pan left to right across the living area and walnut slatted media wall",
        "ambient_audio": "Quiet interior luxury ambiance, soft evening warmth",
        "lighting": "Warm horizontal sunset beams illuminating linen upholstery and oak coffee table"
    },
    "S04": {
        "lens": "24mm Wide",
        "cam_direction": "Smooth gimbal glide crossing through open sliding glass door onto the covered terrace, gentle pan",
        "ambient_audio": "Transition to outdoor river breeze, subtle distant boat hum, rustle of treetops below",
        "lighting": "Glowing sunset sky over water, warm white ceiling downlights"
    },
    "S05": {
        "lens": "35mm Medium Wide",
        "cam_direction": "Smooth 45-degree orbital arc around the 8-seat walnut dining table",
        "ambient_audio": "Subtle warm room acoustic resonance, soft evening atmosphere",
        "lighting": "Warm bronze pendant lighting overhead, golden sunset background through panoramic glass"
    },
    "S06": {
        "lens": "35mm Medium",
        "cam_direction": "Lateral tracking dolly moving smoothly along the black granite kitchen island",
        "ambient_audio": "Quiet kitchen interior, soft hum of high-end integrated refrigeration",
        "lighting": "Warm 3000K LED under-cabinet strip lighting, soft western ambient bounce"
    },
    "S07": {
        "lens": "28mm",
        "cam_direction": "Static wide architectural framing with subtle micro push-in",
        "ambient_audio": "Clean silent modern laundry room atmosphere",
        "lighting": "Neutral crisp 4000K architectural lighting, pure clean white cabinetry"
    },
    "S08": {
        "lens": "24mm Corridor Perspective",
        "cam_direction": "Smooth dolly forward centered along the private bedroom hallway",
        "ambient_audio": "Quiet muffled footsteps on herringbone oak floor, serene private suite atmosphere",
        "lighting": "Linear ceiling cove indirect lighting, warm and cozy evening glow"
    },
    "S09": {
        "lens": "24mm Wide",
        "cam_direction": "Gentle push-in towards the twin linen beds and northeast window",
        "ambient_audio": "Peaceful bedroom stillness, distant gentle bird chirping",
        "lighting": "Soft fading northeast ambient daylight, warm bedside lamp glow"
    },
    "S10": {
        "lens": "28mm Wide",
        "cam_direction": "Smooth slow push-in towards the round backlit mirror and oak vanity",
        "ambient_audio": "Serene spa-like silence, subtle air diffusion",
        "lighting": "Circumferential soft warm halo lighting behind mirror, illuminated porcelain tile"
    },
    "S11": {
        "lens": "24mm Wide",
        "cam_direction": "Wide static establishing framing with gentle slow breathing motion",
        "ambient_audio": "Calm quiet dusk ambiance",
        "lighting": "Blue hour twilight visible outside window, warm golden interior desk lamp"
    },
    "S12": {
        "lens": "24mm Wide Reveal",
        "cam_direction": "Slow cinematic dolly reveal gliding into the master suite towards the king bed",
        "ambient_audio": "Deep quiet luxury bedroom acoustic, gentle evening silence",
        "lighting": "Warm concealed headboard cove lighting, deep twilight sky outside"
    },
    "S13": {
        "lens": "24mm Continuous Tracking",
        "cam_direction": "Continuous fluid tracking shot through walk-in closet shelving into master ensuite bathtub",
        "ambient_audio": "Subtle spa atmosphere, delicate footstep glide",
        "lighting": "Integrated vertical LED shelf lighting, opulent warm vanity glow"
    },
    "S14": {
        "lens": "24mm Cinematic Pull-Back",
        "cam_direction": "Slow atmospheric pull-back from terrace edge towards the apartment interior",
        "ambient_audio": "Cool evening river breeze, subtle distant city lights murmur from Encarnación across water",
        "lighting": "Deep blue hour sky, warm interior living room glowing behind glass like a lantern"
    }
}

google_flow_storyboard = []

for shot in secuencias:
    sid = shot["id"]
    spec = audio_and_flow_specs.get(sid, {
        "lens": "24mm",
        "cam_direction": shot["camara"],
        "ambient_audio": "Subtle river breeze and warm interior ambiance",
        "lighting": shot["iluminacion"]
    })
    
    # Prompt optimizado para Google Flow (Imagen 4 / Veo 3.1)
    flow_prompt = (
        f"Cinematic 4K architectural video. {shot['titulo']}. "
        f"{shot['prompt_still_midjourney'].split('--ar')[0].strip()} "
        f"Camera: {spec['cam_direction']}, {spec['lens']}. "
        f"Lighting: {spec['lighting']}. "
        f"Visual style: High-end luxury architectural realism, herringbone oak, walnut cabinetry, floor-to-ceiling glass, 8k resolution, photorealistic."
    )
    
    entry = {
        "scene_id": sid,
        "title": shot["titulo"],
        "duration_seconds": shot["duracion_segundos"],
        "aspect_ratio": "16:9",
        "camera_spec": spec["cam_direction"],
        "lens": spec["lens"],
        "lighting_mood": spec["lighting"],
        "flow_veo_prompt": flow_prompt,
        "native_audio_prompt": spec["ambient_audio"],
        "keyframe_image_reference": "barranca.JPG" if "00" in sid else "Hero_S02_Living.png"
    }
    google_flow_storyboard.append(entry)

# Guardar JSON para Google Flow
flow_json_path = os.path.join(BASE_DIR, "google_flow_torre_edmon.json")
with open(flow_json_path, "w", encoding="utf-8") as f:
    json.dump({
        "project_name": "Torre Edmon - Walkthrough Audiovisual",
        "platform": "Google Flow (Imagen 4 + Veo 3.1)",
        "total_duration_sec": sum(s["duration_seconds"] for s in google_flow_storyboard),
        "global_style_anchor": "Luxury riverside architectural walkthrough, Torre Edmon Posadas Argentina, warm minimalism, herringbone oak, walnut, floor-to-ceiling glass, sunset river Paraná.",
        "scenes": google_flow_storyboard
    }, f, ensure_ascii=False, indent=2)

print("[OK] JSON para Google Flow generado:", flow_json_path)

# Generar Guía Visual Markdown para copiar/pegar en Google Flow
guide_md_path = os.path.join(BASE_DIR, "guia_google_flow.md")
with open(guide_md_path, "w", encoding="utf-8") as f:
    f.write("# 🎬 GUÍA DE EJECUCIÓN EN GOOGLE FLOW (Imagen 4 + Veo 3.1)\n\n")
    f.write("**Proyecto:** Torre Edmon - Video Walkthrough Oficial\n")
    f.write("**Ubicación:** Posadas, Misiones, Argentina (Costanera frente al Río Paraná)\n")
    f.write(f"**Total Escenas:** {len(google_flow_storyboard)} tomas ordenadas (99 segundos)\n\n")
    f.write("---\n\n")
    f.write("## 🚀 PASO A PASO PARA TRABAJAR EN GOOGLE FLOW\n\n")
    f.write("1. **Abrir Google Flow:** Ingresa a [flow.google](https://flow.google) o en tu entorno de Google Labs / Veo Studio.\n")
    f.write("2. **Subir los Assets de Referencia:**\n")
    f.write("   - Sube `barranca.JPG` como referencia visual del entorno real y la costa.\n")
    f.write("   - Sube `333.PNG` como referencia del plano de distribución.\n")
    f.write("3. **Generar el Keyframe Maestro (Hero Image):**\n")
    f.write("   - Genera primero la toma **S02 (Living-Comedor con vista al río Paraná)** usando el prompt de Imagen 4.\n")
    f.write("   - Fija esa imagen como **Anchor de Estilo / Character & Scene Consistency**.\n")
    f.write("4. **Generar las Tomas de Video con Veo 3.1:**\n")
    f.write("   - Copia y pega el **Prompt de Video** y el **Audio Nativo** en cada celda del Storyboard.\n\n")
    f.write("---\n\n")
    f.write("## 📋 STORYBOARD Y PROMPTS PARA GOOGLE FLOW\n\n")
    
    for s in google_flow_storyboard:
        f.write(f"### 📍 Toma `{s['scene_id']}`: {s['title']}\n\n")
        f.write(f"- **⏱️ Duración sugerida:** `{s['duration_seconds']}s` | **Formato:** `{s['aspect_ratio']}`\n")
        f.write(f"- **🎥 Movimiento de Cámara:** {s['camera_spec']} ({s['lens']})\n")
        f.write(f"- **☀️ Iluminación:** {s['lighting_mood']}\n\n")
        f.write("#### 📝 Prompt para Google Flow (Veo 3.1 / Imagen 4):\n")
        f.write(f"```text\n{s['flow_veo_prompt']}\n```\n\n")
        f.write("#### 🔊 Audio Nativo (Veo 3.1 Audio Prompt):\n")
        f.write(f"```text\n{s['native_audio_prompt']}\n```\n\n")
        f.write("---\n\n")

print("[OK] Guía Markdown para Google Flow generada:", guide_md_path)
