# -*- coding: utf-8 -*-
"""
74_consulta_kimi31_arquitectura_rag_espacial_codigo_v50.py
Invoca a Kimi 3.1 a través del módulo oficial `kimi_agent` de la skill `kimi3-coder`
para auditar y documentar la Sección 15 (V5.0): Motor RAG Espacial Segmentado en Puro Código
(`edmon_spatial_rag_v50.py` + `edmon_spatial_db.sqlite` + `compiled_spatial_rag_v50_packets.json`).
"""
import os
import sys
import json
import pathlib
import requests

sys.stdout.reconfigure(encoding="utf-8")

KIMI_SKILL_SCRIPTS = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts"
sys.path.insert(0, KIMI_SKILL_SCRIPTS)
import kimi_agent  # carga automáticamente la configuración del proveedor

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
AUD_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "auditoria_kimi31"
SONDA_JSON = AUD_DIR / "sonda_forense_10_puntos_v40.json"
OUT_MD = AUD_DIR / "kimi31_seccion15_motor_rag_espacial_segmentado_puro_codigo_v50.md"

provider, api_key, base_url, _ = kimi_agent.resolve_provider_and_config("openrouter", "moonshotai/kimi-k2.5")
sonda = json.loads(SONDA_JSON.read_text(encoding="utf-8"))

prompt = f"""Eres Kimi 3.1 (`moonshotai/kimi-k2.5` Multimodal Thinking), Arquitecto de Sistemas Espaciales 3D, Ingeniero de Visión por Computadora / Raycasting y Director Técnico BIM/ArchViz del Proyecto Torre Edmon / Fideicomiso Costa Posadas.

El usuario nos plantea este requerimiento clave:
"Kimi 3.1 como podriamos implementar levantar aunque sea en forma segmentada y o parcial todos los elementos relevantes en la arquitectura y en el entorno urbano y construir un rag real y no solo una orden o declaratoria sino de puro codigo con normas estrictas, sencillo, sin roces para poder confiar en su uso para generacion de videos e imagenes. no me importa que te pases la noche relevando, calculando, procesando y controlando, lo importante es una solucion brillante, facil de implementar, ligera y precisa"

Ya hemos implementado y puesto en producción el motor ejecutable `edmon_spatial_rag_v50.py` junto con la base de datos espacial `edmon_spatial_db.sqlite` (28 segmentos 3D atómicos relevados con coordenadas métricas exactas `U, V, Z`), el motor de Raycasting 3D y Frustum Culling en NumPy (`compiled_spatial_rag_v50_packets.json`), los 16 paquetes multimodales de imagen (`*_structural_edges.png` + `*_semantic_hud.png`) y las 3 trayectorias interpoladas de video (`VID_01`, `VID_02`, `VID_03`).

Aquí tienes los datos forenses verificados del sistema (`sonda_forense_10_puntos_v40.json`):
```json
{json.dumps(sonda, indent=2, ensure_ascii=False)}
```

Redacta la **SECCIÓN 15 (`V5.0`): ARQUITECTURA Y MANUAL DE LEY DEL MOTOR RAG ESPACIAL SEGMENTADO EN PURO CÓDIGO (`edmon_spatial_rag_v50.py` + `edmon_spatial_db.sqlite`) PARA GENERACIÓN DE IMÁGENES Y VIDEOS SIN ALUCINACIONES**, organizada en 5 secciones técnicas profundas:

1. **DIAGNÓSTICO DE RAÍZ: POR QUÉ FALLA UN RAG DECLARATIVO DE TEXTO Y CÓMO LO RESUELVE UN RAG ESPACIAL 3D EJECUTABLE (`ZERO TOKEN LEAKAGE`)**:
   - Explica por qué los codificadores de texto de difusión (CLIP/T5 en Flux, Midjourney, Kling, Veo, Wan) sufren *contaminación semántica* (*Token Leakage*) cuando un prompt menciona un objeto para decir que "no se ve" (ej. mencionar "la planta baja está tapada por la barranca" o "las gradas del anfiteatro están tapadas por el paredón" provoca que el modelo dibuje la planta baja o las gradas).
   - Explica cómo `edmon_spatial_rag_v50.py` resuelve esto en **puro código matemático** mediante **Ray-AABB Intersection + Frustum Culling + Normal Dot-Product**: cuando la cámara se ubica en la Costanera (`Z = -0,15 m`), los rayos hacia `ARQ_15_BASAMENTO_PB` chocan contra `URB_04_BARRANCA` y `URB_06_PASAJE_ROCHA` (`visibilidad = 0%`), y los rayos hacia `URB_12_ANFITEATRO_OLLA_GRADAS` chocan contra `URB_11_ANFITEATRO_PAREDON_ESCENARIO` (`visibilidad = 0%`). El código **purga físicamente esos segmentos del prompt compilado** e inyecta sus términos en la lista de bloqueo duro (`banned_tokens_enforced`).

2. **CATÁLOGO DE LOS 28 SEGMENTOS 3D ATÓMICOS RELEVADOS EN `edmon_spatial_db.sqlite` (4 CAPAS MODULARES)**:
   - Documenta en tablas técnicas con sus IDs, cajas 3D `(U, V, Z)` en metros, vectores normales, colores semánticos `#HEX` y reglas de oclusión:
     - **Capa 1 (`URB_ENTORNO` — 13 segmentos)**: `URB_01_RIO_PARANA` a `URB_13_EXPLANADA_SUPERIOR_Y_PARQUE_PARAGUAYO`.
     - **Capa 2 (`ARQ_EXTERIOR` — 5 segmentos)**: `ARQ_14_SUBSUELO` a `ARQ_18_FACHADA_LATERAL_ESTE_HACIA_ANFITEATRO` (mostrando cómo el producto escalar de la normal distingue automáticamente vista frontal `0°` vs. perfil lateral `90°` de los balcones desde el Anfiteatro).
     - **Capa 3 (`ARQ_TERRAZA_P14` — 5 segmentos)**: `ARQ_19_P14_LOSA_Y_DECK` (`+47,00 m`) a `ARQ_23_P14_CORONAMIENTO_SALA_MAQUINAS` (`+55,97 m s/PB | +57,37 m s/calle inf. | +73,20 m s/Río`), incluyendo `ARQ_20_P14_PISCINA_INFINITA_EN_T_SIN_CATARATA`.
     - **Capa 4 (`ARQ_INTERIORES_CAD` — 5 segmentos)**: `INT_24_HALL_PB_ASCENSORES_SEPARADOS_902M` (`RootG214` y `RootG93` a `9,02 m` libres / `11,25 m` a eje sobre `RootG213`), `INT_25_ESTAR_COMEDOR_10A` (`6,18 × 13,60 m`), `INT_26_COCINA_10A` (alacena punta a punta, isla 4 banquetas, horno en muro derecho mirando a `-X` interior y machón en "T"), `INT_27_BALCON_10A` (`12,24 × 2,78 m`) e `INT_28_MASTER_BEDROOM_10A` (`6,24 × 3,33 m`, ventana parcial `1,80 × 1,50 m` = 54% sin balcón).

3. **COMPILADOR MULTIMODAL DE IMAGEN (16 VISTAS CANÓNICAS) Y VIDEO (3 TRAYECTORIAS INTERPOLADAS 3D)**:
   - Explica los 4 artefactos que `edmon_spatial_rag_v50.py` compila para cada cámara y cómo las trayectorias `VID_01_DRONE_ORBIT_ANFITEATRO_A_COSTANERA`, `VID_02_NAVEGACION_RIO_A_COSTANERA_OCLUSION_REAL` y `VID_03_RECORRIDO_TERRAZA_P14_PISCINA_EN_T_SIN_CATARATA` interpolan matemáticamente `(pos_t, target_t)` en `t ∈ [0, 1]` respetando la regla de generación 720p (`1280×720`) + escalado local a 4K a costo `$0.00`.

4. **AUDITORÍA POST-GENERACIÓN EN PURO CÓDIGO (`verify_render_compliance()`)**:
   - Explica el control automático de dominancia de plomo vertical (`0,00°`), ausencia de fuga de tokens y bloqueo de anomalías.
"""

r = requests.post(
    f"{base_url}/chat/completions",
    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    json={
        "model": "moonshotai/kimi-k2.5",
        "temperature": 0.2,
        "max_tokens": 12000,
        "messages": [{"role": "user", "content": prompt}],
    },
    timeout=240,
)
r.raise_for_status()
j = r.json()
msg = j["choices"][0]["message"]
content = msg.get("content", "")
reasoning = msg.get("reasoning", "") or msg.get("reasoning_content", "")

with open(OUT_MD, "w", encoding="utf-8") as f:
    if reasoning:
        f.write("> **Razonamiento Interno de Kimi 3.1 (`kimi-k2.5`) — Diseño del Motor RAG Espacial V5.0**:\n>\n")
        for line in reasoning.splitlines():
            f.write(f"> {line}\n")
        f.write("\n---\n\n")
    f.write(content)

print(f"KIMI_V50_SAVED: {OUT_MD} | content_chars={len(content)} | reasoning_chars={len(reasoning)}")
