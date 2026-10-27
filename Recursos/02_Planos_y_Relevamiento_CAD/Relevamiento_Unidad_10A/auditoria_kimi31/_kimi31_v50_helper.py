# -*- coding: utf-8 -*-
import os
import sys
import json
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")

api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
if not api_key:
    print("ERROR: Missing OPENROUTER_API_KEY")
    sys.exit(1)

sonda_path = sys.argv[1]
out_md = sys.argv[2]
with open(sonda_path, "r", encoding="utf-8") as f:
    sonda = json.load(f)

prompt = f"""Eres Kimi 3.1 (Arquitecto de Sistemas Espaciales 3D, Ingeniero de Visión por Computadora / Raycasting y Director Técnico BIM/ArchViz del Proyecto Torre Edmon / Fideicomiso Costa Posadas).

El usuario nos plantea este desafío estratégico fundamental:
"Kimi 3.1 como podriamos implementar levantar aunque sea en forma segmentada y o parcial todos los elementos relevantes en la arquitectura y en el entorno urbano y construir un rag real y no solo una orden o declaratoria sino de puro codigo con normas estrictas, sencillo, sin roces para poder confiar en su uso para generacion de videos e imagenes. no me importa que te pases la noche relevando, calculando, procesando y controlando, lo importante es una solucion brillante, facil de implementar, ligera y precisa"

Aquí tienes la verdad métrica y catastral ya relevada en nuestro sistema (`sonda_forense_10_puntos_v40.json`):
```json
{json.dumps(sonda, indent=2, ensure_ascii=False)}
```

Tu misión es diseñar la especificación técnica completa y brillante de la **SECCIÓN 15 (`V5.0`): MOTOR RAG ESPACIAL SEGMENTADO EN PURO CÓDIGO (`edmon_spatial_rag_v50.py` + `edmon_spatial_db.sqlite`) PARA IMÁGENES Y VIDEOS SIN ALUCINACIONES**, estructurada en 5 bloques ejecutivos:

1. **POR QUÉ FALLAN LOS RAGS DECLARATIVOS DE TEXTO EN IMAGEN/VIDEO Y LA SOLUCIÓN BRILLANTE (`SPATIAL SCENE-GRAPH RAG EN PURO CÓDIGO`)**:
   - Explica el fenómeno de *Token Leakage* (si un prompt declarativo menciona "la planta baja no se ve porque la tapa la barranca" o "las gradas del anfiteatro están tapadas por el paredón", el codificador de texto de los modelos de imagen/video lee los tokens "planta baja" y "gradas del anfiteatro" y los dibuja igual).
   - Cómo un **RAG Espacial en Puro Código** resuelve esto de raíz mediante **Frustum Culling + Raycast Z-Buffer Occlusion + Proyección de Normales**: el motor en Python calcula matemáticamente desde las coordenadas `(X, Y, Z)` de la cámara qué segmentos 3D son visibles, qué porcentaje de pantalla ocupan `[x0, y0, x1, y1]`, bajo qué ángulo normal se ven (ej. balcones a 90° de perfil desde el Anfiteatro), y **suprime del prompt todo segmento con visibilidad = 0%** (como la PB o las gradas del Anfiteatro desde la Costanera), haciendo físicamente imposible que la IA los alucine.

2. **TAXONOMÍA Y RELEVAMIENTO SEGMENTADO DE LOS 28 ELEMENTOS ARQUITECTÓNICOS Y URBANOS (`edmon_spatial_db.sqlite`)**:
   - Define los 28 nodos/segmentos 3D atómicos divididos en 4 capas modulares (Capa 1: `URB_ENTORNO` [13 segmentos: Río, Talud basalto, Costanera 7 franjas, Barranca 17.23m, Escalera zig-zag con 85% oclusión vegetal, Pasaje Rocha y casas bajas oclusoras, Calle Beato Roque González en cul-de-sac sin bajada, Lindero Sur 3P 1/3 ancho, Árbol patrimonial junto a medianera Sur, Lindero Norte bajo con fuelle vehicular de 5-6m, Gran Paredón Estructural del Escenario + Mural + Torre Ascensor, Olla de Gradas del Anfiteatro, Explanada Superior y Parque Paraguayo]; Capa 2: `ARQ_EXTERIOR` [5 segmentos: Subsuelo -2.80m, Basamento PB Doble Altura +5.62m/+7.02m, Fuste 13 Plantas Iguales a plomo 0.00° +44.97m, Balcones al Río 47.1° NE con baranda curva, Fachada Este Roque González 137.1° SE]; Capa 3: `ARQ_TERRAZA_P14` [5 segmentos: Deck +47.00m, Piscina en T 25m al ras sin catarata, Pabellones Gym/Núcleo/SUM/Pérgola +50.58m, Conductos negros +51.12m, Sala de Máquinas +55.97m]; Capa 4: `ARQ_INTERIORES_CAD` [5 segmentos: Hall PB con Ascensores separados 9.02m sobre muro RootG213, Estar-Comedor 13.60m, Cocina 3.39x4.09m con horno hacia -X interior y machón en T, Balcón y Parrilla 12.24x2.78m, Master Suite 6.24x3.33m con ventana parcial 1.80m sin balcón]).

3. **MOTOR DE COMPILACIÓN MULTIMODAL DETERMINISTA PARA IMAGEN Y VIDEO (4 PASES POR CÁMARA / FRAME)**:
   - Explica cómo para cada una de las 16 cámaras canónicas (o para una trayectoria continua de cámara `t ∈ [0, 1]` en video para OpenMontage / Kling / Veo / Wan / ControlNet) el motor genera automáticamente y en segundos:
     - Pase 1 (`RGB Workbench Shaded`): Masas, materiales y sombras reales en Blender 4.2.
     - Pase 2 (`Semantic ID Color Mask`): Máscara determinista por color único para cada uno de los 28 segmentos.
     - Pase 3 (`Structural Canny / Line-Art + Z-Depth`): Bordes geométricos exactos (plomo 0.00°, ventana 54%, horno a -X, ascensores a 9.02m) + mapa de profundidad métrico.
     - Pase 4 (`Compiled Spatial RAG Packet JSON`): Receta lista para inyectar a cualquier API de imagen o video sin fricción.

4. **VALIDADOR POST-GENERACIÓN EN PURO CÓDIGO (`verify_generated_image_or_video()`)**:
   - Cómo el propio motor verifica automáticamente con OpenCV/NumPy/PIL cualquier imagen o frame generado contra la máscara semántica y de bordes (control de plomo vertical Hough/gradiente, control de máscara de agua sin catarata bajo la losa del Piso 14°, control de oclusión verde en la base desde Costanera).

5. **FLUJO DE USO SIN ROCES EN 1 COMANDO CLI (`python edmon_spatial_rag_v50.py --view <ID> | --video-path <ID>`)**:
   - Cómo cualquier operador o agente futuro usa el motor con un solo comando ligero, rápido y 100% determinista.
"""

payload = {
    "model": "moonshotai/kimi-k2.5",
    "messages": [
        {"role": "system", "content": "Eres Kimi 3.1, Arquitecto de Sistemas Espaciales 3D, Ingeniero de Raycasting/ControlNet y Auditor Principal de Torre Edmon. Responde en español técnico riguroso, claro y accionable."},
        {"role": "user", "content": prompt}
    ],
    "temperature": 0.2,
    "max_tokens": 8000
}

req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://torre-edmon-posadas.local",
        "X-Title": "Torre Edmon Spatial RAG V5.0"
    },
    method="POST"
)

with urllib.request.urlopen(req, timeout=180) as resp:
    data = json.loads(resp.read().decode("utf-8"))

msg = data["choices"][0]["message"]
content = msg.get("content", "")
reasoning = msg.get("reasoning", "") or msg.get("reasoning_content", "")

with open(out_md, "w", encoding="utf-8") as f:
    f.write(content)

print(f"KIMI_V50_OK: content_chars={len(content)}, reasoning_chars={len(reasoning)}")
