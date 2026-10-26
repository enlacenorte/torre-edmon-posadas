import os
import io
import base64
import requests
from PIL import Image

OUT_DIR = r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos\Renders_Canonicos_V36_Kimi31"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REF_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Catalogo_Renders_Referencia_Folleto"
os.makedirs(OUT_DIR, exist_ok=True)

tasks = [
    (
        "03_area_social_departamento.jpg",
        "03. Área Social Departamento (13,60 × 6,18 m)",
        os.path.join(REF_DIR, "18_ref_gran_living_comedor_vista_rio_parana.png"),
        "Wide-angle 24mm Tilt-Shift interior architectural photograph of the expansive open-plan Social Area (Living + Dining + Integrated Kitchen, 13.60m total length × 6.18m width in the dining/reception zone and 4.05m in the living zone) on the 10th floor of Torre Edmon, Posadas. Crucially: both the main North facade AND the lateral wall by the living room sofas feature large floor-to-ceiling black anodized aluminum sliding glass windows flooding the wide room with natural daylight. Through the continuous North glass wall and across the 2.78m-deep glass-railing terrace balcony, the vast Río Paraná (2.5 to 2.85 km wide) stretches to the distant low horizon of Encarnación. Ultra-luxury Poliform/Minotti interior design: large L-shaped bouclé sofa, Calacatta marble coffee table, 8-10 seat sculptural Canaletto walnut dining table with designer leather chairs, recessed 2700K linear LED ceiling coves, wide-plank oak/porcelain flooring, 8k photorealistic ArchViz, strictly parallel verticals."
    ),
    (
        "04a_vista_balcon_hacia_el_rio.jpg",
        "04a. Vista de Balcón hacia el Río Paraná",
        os.path.join(REF_DIR, "05_ref_balcones_aterrazados_perspectiva_norte.png"),
        "Photorealistic architectural photograph from the 10th-floor covered terrace balcony (12.24m × 2.78m, 34.03 m², ~46m above the river) of Torre Edmon looking North/Northeast towards the Río Paraná. In the foreground on the wide porcelain terrace deck: luxury outdoor lounge seating (teak wood and warm grey Belgian linen sofa, travertine coffee table) behind a frameless laminated glass balustrade. Far below at the base of the green vegetated cliff (barranca): the curving Av. Costanera of Posadas (with its terracotta-red and cream tiled promenade, green bike lane, and palm boulevard) and to the right-below the fan-shaped bowl of the Anfiteatro Manuel Antonio Ramírez. Across the vast 2.5–2.85 km wide Río Paraná, the white cable-stayed San Roque González International Bridge and the skyline of Encarnación appear at true distant scale on the horizon under a golden sunset sky. 24mm Tilt-Shift lens, 8k ArchViz."
    ),
    (
        "14_vista_sum_piso14.jpg",
        "14. Vista del S.U.M. / Quincho en Piso 14°",
        os.path.join(REF_DIR, "28_ref_sum_quincho_social_climatizado.png"),
        "Wide-angle 24mm Tilt-Shift interior/exterior architectural photograph of the 14th-Floor Rooftop S.U.M. / Quincho Social Climatizado (located at the top crown Piso 14° of Torre Edmon, ~62m above the river). Ultra-luxury Poliform/Minotti social lounge and gourmet barbecue space: bespoke built-in Argentine stainless-steel and dark Dekton stone grill (parrilla gourmet), Calacatta/Nero Marquina marble bar island with designer cognac leather barstools, a long solid Canaletto walnut dining table for 12 guests with sculptural pendant lighting, and a plush lounge seating area. Floor-to-ceiling black aluminum sliding glass doors open wide onto the 14th-floor rooftop terrace deck and crystal-clear Infinity Pool, showcasing the high-altitude frontal view (~62m elevation) over the vast Río Paraná at golden hour. 8k photorealistic ArchViz."
    ),
    (
        "15_vista_master_bedroom_departamento.jpg",
        "15. Vista de la Master Bedroom Suite Principal",
        os.path.join(REF_DIR, "23_ref_master_suite_dormitorio_principal.png"),
        "Wide-angle 24–28mm Tilt-Shift interior architectural photograph of the Master Bedroom Suite (Dormitorio Principal en Suite, 3.90m × 3.50m clear bedroom + walk-in closet & en-suite bathroom) on the 10th floor of Torre Edmon, designed to Poliform / Minotti / Dreamina Ultra-Luxury standards. King-size low-profile bed upholstered in warm taupe bouclé with layered Belgian linen bedding, backed by a floor-to-ceiling bespoke headboard wall combining fluted Canaletto walnut wood panels, backlit natural travertine stone, and warm 2700K indirect LED coves; floating walnut nightstands with minimalist smoked-glass/brass pendant lamps; wide-plank natural oak flooring with a soft silk/wool area rug. Through the floor-to-ceiling black aluminum sliding glass doors opening onto the private glass-railing terrace balcony: a serene high-altitude panoramic view (~46m above water) across the vast 2.5–2.85 km wide Río Paraná under warm golden light. 8k photorealistic ArchViz."
    ),
]

def try_generate_gemini(prompt, ref_path):
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=api_key)
    ref_img = Image.open(ref_path).convert("RGB")
    for model_name in [
        "gemini-2.5-flash-image-preview",
        "gemini-2.0-flash-preview-image-generation",
        "gemini-3.1-flash-image-preview",
    ]:
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=[ref_img, f"Using this architectural reference for layout and material spirit, generate a new 16:9 photorealistic 8K architectural render: {prompt}"],
                config=types.GenerateContentConfig(response_modalities=["TEXT", "IMAGE"]),
            )
            for part in resp.candidates[0].content.parts:
                if part.inline_data and part.inline_data.data:
                    im = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
                    print(f"Success with Gemini model {model_name}!")
                    return im
        except Exception as e:
            print(f"Gemini {model_name} error:", str(e)[:180])
    # Also try imagen-3.0-generate-002
    for im_model in ["imagen-3.0-generate-002", "imagen-3.0-generate-001"]:
        try:
            res = client.models.generate_images(
                model=im_model,
                prompt=prompt,
                config=types.GenerateImagesConfig(number_of_images=1, aspect_ratio="16:9"),
            )
            for g in res.generated_images:
                im = Image.open(io.BytesIO(g.image.image_bytes)).convert("RGB")
                print(f"Success with {im_model}!")
                return im
        except Exception as e:
            print(f"Imagen {im_model} error:", str(e)[:180])
    return None

def try_generate_openrouter(prompt, ref_path):
    or_key = os.getenv("OPENROUTER_API_KEY")
    if not or_key:
        return None
    with open(ref_path, "rb") as f:
        b64_ref = base64.b64encode(f.read()).decode("utf-8")
    for model_name in [
        "google/gemini-2.5-flash-image",
        "google/gemini-2.5-flash-image",
        "black-forest-labs/flux.2-pro",
        "black-forest-labs/flux.2-flex",
    ]:
        try:
            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {or_key}", "Content-Type": "application/json"},
                json={
                    "model": model_name,
                    "modalities": ["image", "text"],
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64_ref}"}},
                                {"type": "text", "text": f"Generate a 16:9 photorealistic 8K architectural render following this reference and specification: {prompt}"}
                            ]
                        }
                    ]
                },
                timeout=90
            )
            if r.status_code == 200:
                j = r.json()
                msg = j.get("choices", [{}])[0].get("message", {})
                imgs = msg.get("images", [])
                if imgs:
                    url_data = imgs[0].get("image_url", {}).get("url", "")
                    if "base64," in url_data:
                        raw = base64.b64decode(url_data.split("base64,")[1])
                        im = Image.open(io.BytesIO(raw)).convert("RGB")
                        print(f"Success with OpenRouter {model_name}!")
                        return im
                # Check content parts
                content = msg.get("content")
                if isinstance(content, list):
                    for part in content:
                        if part.get("type") == "image_url":
                            u = part.get("image_url", {}).get("url", "")
                            if "base64," in u:
                                raw = base64.b64decode(u.split("base64,")[1])
                                return Image.open(io.BytesIO(raw)).convert("RGB")
            else:
                print(f"OpenRouter {model_name} HTTP {r.status_code}:", r.text[:180])
        except Exception as e:
            print(f"OpenRouter {model_name} exc:", str(e)[:180])
    return None

def try_generate_hf(prompt):
    hf_token = os.getenv("HF_TOKEN")
    if not hf_token:
        return None
    for model_id in ["black-forest-labs/FLUX.1-schnell", "stabilityai/stable-diffusion-xl-base-1.0"]:
        try:
            r = requests.post(
                f"https://router.huggingface.co/hf-inference/models/{model_id}",
                headers={"Authorization": f"Bearer {hf_token}"},
                json={"inputs": prompt, "parameters": {"width": 1344, "height": 768}},
                timeout=90
            )
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
                print(f"Success with HuggingFace {model_id}!")
                return im
            else:
                print(f"HF {model_id} HTTP {r.status_code}:", r.text[:160])
        except Exception as e:
            print(f"HF {model_id} exc:", str(e)[:160])
    return None

for fn, title, ref_p, pr in tasks:
    dst = os.path.join(OUT_DIR, fn)
    if os.path.exists(dst) and os.path.getsize(dst) > 50000:
        print("Already exists:", dst)
        continue
    print("Generating:", fn)
    im = try_generate_openrouter(pr, ref_p) or try_generate_gemini(pr, ref_p) or try_generate_hf(pr)
    if im:
        im = im.resize((1376, 768), Image.Resampling.LANCZOS)
        im.save(dst, "JPEG", quality=92)
        im.save(os.path.join(BRAIN_DIR, fn), "JPEG", quality=92)
        print("Saved:", dst, im.size)
    else:
        print("FAILED to generate:", fn)
