# -*- coding: utf-8 -*-
"""
Pipeline de compilación y ejecución para el proyecto de video Torre Edmon.
Integra y ordena todos los archivos JSON y de texto del proyecto.
"""

import os
import json

BASE_DIR = r"D:\Proyecto viseo torre edmon"
SUB_DIR = os.path.join(BASE_DIR, "json descriptivos de una unidad")

def cargar_archivos():
    archivos = {
        "flujo": os.path.join(SUB_DIR, "1  flujo de trabajo.txt"),
        "master_desc": os.path.join(SUB_DIR, "2 Master description.txt"),
        "espacial_v01": os.path.join(SUB_DIR, "3 unidad_A.json (modelo espacial v0.1.json"),
        "espacial_v02": os.path.join(SUB_DIR, "unidad_A_v0.2.json.json"),
        "fachada": os.path.join(SUB_DIR, "fachada_v0.1.json.json"),
        "walkthrough": os.path.join(SUB_DIR, "4. walkthrough_v1.json (script de secuencias).json"),
        "style_guide": os.path.join(SUB_DIR, "5. Style guide (consistencia entre secuencias).json"),
        "stills_qwen": os.path.join(SUB_DIR, "Qwen_json_20260828_64ljsz0m9.json"),
        "descripcion_general": os.path.join(BASE_DIR, "descripcion.txt"),
    }
    return archivos

def procesar_pipeline():
    archivos = cargar_archivos()
    
    print("================================================================")
    print("   EJECUCIÓN DEL PIPELINE AUDIOVISUAL - TORRE EDMON")
    print("================================================================\n")
    
    with open(archivos["espacial_v02"], "r", encoding="utf-8", errors="replace") as f:
        espacial_v02 = json.load(f)
        
    with open(archivos["fachada"], "r", encoding="utf-8", errors="replace") as f:
        fachada = json.load(f)
        
    with open(archivos["style_guide"], "r", encoding="utf-8", errors="replace") as f:
        style_guide = json.load(f)
        
    with open(archivos["walkthrough"], "r", encoding="utf-8", errors="replace") as f:
        walkthrough = json.load(f)
        
    with open(archivos["stills_qwen"], "r", encoding="utf-8", errors="replace") as f:
        stills_qwen = json.load(f)

    mj_params = "--ar 16:9 --v 7 --seed 20260829 --sw 120 --no people,text,watermark"
    video_style_base = walkthrough.get("style_base", "")

    stills_dict = {item["id"]: item["prompt_en"] for item in stills_qwen.get("stills", [])}
    walkthrough_dict = {shot["id"]: shot for shot in walkthrough.get("shots", [])}
    
    orden_ids = [
        "S00a", "S00b", "S00c", 
        "S01", "S02", "S03", "S04", "S05", "S06", "S07", 
        "S08", "S09", "S10", "S11", "S12", "S13", "S14"
    ]
    
    detalles_shots = {
        "S00a": {"titulo": "Entorno Aéreo Drone / Barranca y Río", "amb": ["exterior"], "cam": "drone ascendente", "dur_s": 6, "luz": "golden hour"},
        "S00b": {"titulo": "Nivel Calle / Paseo Costero y Escaleras", "amb": ["exterior"], "cam": "handheld sutil", "dur_s": 5, "luz": "soft overcast"},
        "S00c": {"titulo": "Fachada Frontal Torre Edmon", "amb": ["exterior"], "cam": "fija frontal", "dur_s": 5, "luz": "late afternoon"},
    }

    compilado = []
    total_duracion = 0
    
    for shot_id in orden_ids:
        if shot_id in walkthrough_dict:
            w_shot = walkthrough_dict[shot_id]
            titulo = w_shot.get("titulo", "")
            cam = w_shot.get("cam", "")
            dur = w_shot.get("dur_s", 5)
            luz = w_shot.get("luz", "")
            amb = w_shot.get("amb", [])
            prompt_video = w_shot.get("prompt_en", "")
        elif shot_id in detalles_shots:
            d = detalles_shots[shot_id]
            titulo = d["titulo"]
            cam = d["cam"]
            dur = d["dur_s"]
            luz = d["luz"]
            amb = d["amb"]
            prompt_video = stills_dict.get(shot_id, "")
        else:
            titulo = f"Shot {shot_id}"
            cam = "standard"
            dur = 5
            luz = "natural"
            amb = []
            prompt_video = ""

        total_duracion += dur
        prompt_still_raw = stills_dict.get(shot_id, prompt_video)
        
        prompt_mj_completo = f"{prompt_still_raw} {mj_params}"
        prompt_video_completo = f"{video_style_base} Shot {shot_id}: {prompt_video}. Camera movement: {cam}. Lighting: {luz}."

        item_compilado = {
            "id": shot_id,
            "titulo": titulo,
            "ambientes": amb,
            "duracion_segundos": dur,
            "camara": cam,
            "iluminacion": luz,
            "prompt_still_midjourney": prompt_mj_completo,
            "prompt_video_ia": prompt_video_completo,
        }
        compilado.append(item_compilado)

    print(f"-> Se compilaron {len(compilado)} tomas cinematográficas.")
    print(f"-> Duración estimada del video final: {total_duracion} segundos ({total_duracion/60:.2f} minutos).\n")

    output_json = os.path.join(BASE_DIR, "pipeline_walkthrough_compilado.json")
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump({
            "proyecto": "Torre Edmon - Unidad A",
            "duracion_total_segundos": total_duracion,
            "guia_estilo": style_guide,
            "datos_unidad": espacial_v02["meta"],
            "secuencias": compilado
        }, f, ensure_ascii=False, indent=2)
    print(f"[OK] Archivo JSON final generado: {output_json}")

    output_md = os.path.join(BASE_DIR, "guion_y_prompts_ejecucion.md")
    with open(output_md, "w", encoding="utf-8") as f:
        f.write("# GUION TÉCNICO Y PROMPTS DE EJECUCIÓN - TORRE EDMON\n\n")
        f.write("**Proyecto:** Torre Edmon (Posadas, Misiones, Argentina)\n\n")
        f.write("**Unidad:** Unidad A (Piso 10 - 247 m² útiles)\n\n")
        f.write(f"**Duración total estimada:** {total_duracion} segundos (~{total_duracion//60}:{total_duracion%60:02d} min)\n\n")
        f.write("**Herramientas recomendadas:** Stills (Midjourney v7 / Flux) | Video (Google Veo 3 / Runway Gen-4 / Sora)\n\n")
        f.write("---\n\n")
        f.write("## 🎬 SECUENCIA ORDENADA DE TOMAS\n\n")
        
        for item in compilado:
            f.write(f"### Shot `{item['id']}`: {item['titulo']}\n")
            f.write(f"- **Duración:** {item['duracion_segundos']} s | **Cámara:** {item['camara']} | **Luz:** {item['iluminacion']}\n")
            f.write(f"- **Ambientes:** {', '.join(item['ambientes']) if item['ambientes'] else 'Exterior'}\n\n")
            f.write("#### 📸 Prompt para Still (Midjourney / Flux):\n")
            f.write(f"```text\n{item['prompt_still_midjourney']}\n```\n\n")
            f.write("#### 🎥 Prompt para Video (Img2Vid / Text2Vid):\n")
            f.write(f"```text\n{item['prompt_video_ia']}\n```\n\n")
            f.write("---\n\n")
            
    print(f"[OK] Guion en Markdown generado: {output_md}")
    print("\nProceso de ejecución del pipeline completado con éxito.")

if __name__ == "__main__":
    procesar_pipeline()
