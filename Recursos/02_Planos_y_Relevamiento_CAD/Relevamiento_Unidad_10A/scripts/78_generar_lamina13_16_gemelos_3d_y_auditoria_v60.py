# -*- coding: utf-8 -*-
"""
78_generar_lamina13_16_gemelos_3d_y_auditoria_v60.py
Genera la Lámina Técnica 13 Oficial (3600 x 2550 px):
`13_LAMINA_16_GEMELOS_DIGITALES_3D_BLENDER_Y_AUDITORIA_KIMI31_V60.png`
Mostrando:
- Los 16 Gemelos Digitales 3D dedicados 1-a-1 de Blender 4.2 (`passes_rag_v60_16vistas_completas/`)
  junto con sus miniaturas de Máscara Semántica Flat Color ID y Mapa Estructural Canny con Plomo 0,00°.
- La Tabla Maestra de Bloqueo Determinista V6.0 (64 Pases 3D · 28 Segmentos · SQLite Ray-AABB · Kimi 3.1 Lock).
"""
import os
import sys
import json
import pathlib
from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
OUT_V60 = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_rag_v60_16vistas_completas"
AUD_DIR = ROOT / "Recursos" / "02_Planos_y_Relevamiento_CAD" / "Relevamiento_Unidad_10A" / "auditoria_kimi31"
BRAIN_DIR = pathlib.Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
VAULT_LAMINAS = pathlib.Path(r"C:\Boveda Obsidian\Boveda Obsidian\01 - Proyectos\Torre Edmon Posadas\01_Laminas_Maestras")

W, H = 3600, 2550
img = Image.new("RGB", (W, H), (11, 15, 23))
draw = ImageDraw.Draw(img)

def font(size, bold=False, mono=False):
    try:
        if mono:
            return ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf", size)
        return ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf", size)
    except Exception:
        return ImageFont.load_default()

f_h1 = font(38, bold=True)
f_h2 = font(24, bold=True)
f_sub = font(19, bold=False)
f_card_t = font(17, bold=True)
f_card_b = font(14, bold=False)
f_mono = font(14, bold=True, mono=True)
f_sm = font(13, bold=False)

# Header Banner
draw.rectangle([0, 0, W, 132], fill=(17, 24, 39))
draw.line([0, 132, W, 132], fill=(56, 189, 248), width=4)
draw.text((42, 22), "LÁMINA 13 — LOS 16 GEMELOS DIGITALES 3D DEDICADOS 1-A-1 (BLENDER 4.2) Y MOTOR RAG ESPACIAL V6.0", font=f_h1, fill=(248, 250, 252))
draw.text((42, 76), "MODO /GOAL · LLM OBLIGATORIO Y PREDETERMINADO: KIMI 3.1 (moonshotai/kimi-k2.5) · 64 PASES DETERMINISTAS (16 RGB 3D + 16 SEMANTIC ID + 16 Z-DEPTH + 16 CANNY 0,00°) · CERO CÁMARAS COMPARTIDAS", font=f_sub, fill=(125, 211, 252))

# Badge derecha
draw.rounded_rectangle([2970, 22, 3558, 110], radius=12, fill=(6, 78, 59), outline=(52, 211, 153), width=3)
draw.text((2995, 34), "CERTIFICACIÓN KIMI 3.1 V6.0: GREEN_PASS", font=f_h2, fill=(167, 243, 208))
draw.text((2995, 70), "16 VISTAS 3D 1:1 · 28 SEGMENTOS · SQLITE + RAY-AABB", font=f_mono, fill=(236, 253, 245))

packets_data = json.loads((AUD_DIR / "compiled_spatial_rag_v50_packets.json").read_text(encoding="utf-8"))
pkts = packets_data["compiled_camera_packets"]

VIEWS_16 = [
    ("01_fachada_entrada_edificio", "01. Fachada Entrada (Roque González 414)", "PB Doble Altura + 13 Pisos + P14 (+55,97m s/PB | +57,37m s/calle inf.) · Plomo 0,00° · Árbol izq."),
    ("02_hall_entrada_y_ascensores", "02. Hall PB y Ascensores a 9,02 m Libres", "Ascensor B (RootG214) e Izq. + Tabique Nogal 9,02 m (RootG213) + Ascensor A (RootG93) Der."),
    ("03_area_social_departamento", "03. Área Social Integrada 10A (6,18 × 13,60 m)", "Estar-Comedor hacia Isla Calacatta y Balcón Norte · Altura libre 2,65 m · Plano A-05."),
    ("04a_vista_balcon_hacia_rio", "04a. Balcón Terraza 12,24 × 2,78 m al Río", "Orientación 47,1° NE hacia el Río Paraná · Baranda continua de vidrio curvo sin muros ciegos."),
    ("04b_vista_balcon_hacia_parrilla", "04b. Balcón hacia Parrilla Inox Central", "Frente de parrilla en acero inox sobre tabique divisorio central · Machón estructural en 'T'."),
    ("05_vista_cocina_e_isla_mesada", "05. Cocina 10A: Horno a -X + Machón en T", "Alacena punta a punta · Isla 2,55×1,05 m (4 banq.) · Horno en pared der. mirando a -X + Machón T."),
    ("06_vista_frontal_desde_anfiteatro", "06. Vista desde Explanada del Anfiteatro", "Fachada Este de frente (137,1° SE) · Balcones apuntando 90° a la derecha (Río) · Gradas der."),
    ("07_vista_frontal_desde_costanera", "07. Vista desde Av. Costanera (Oclusión Real)", "PB 100% oculta por Rocha y barranca (17,23 m) · Escalera en verde · Paredón tapa 100% gradas."),
    ("08_vista_frontal_desde_embarcacion_rio", "08. Vista desde Embarcación en el Río Paraná", "13 pisos de frente al río (+73,20 m s/Río) · Talud basalto + barranca continua · Cero bajada calle."),
    ("09_vista_aerea_edificio", "09. Vista Aérea de Dron (Traza Urbana Fija)", "Rocha, Roque González, Escalera en eje, Lindero 3P Sur, Anfiteatro Este y Parque Paraguayo Norte."),
    ("10_vista_aerea_terraza", "10. Vista Aérea Terraza Piso 14° Completa", "Planta completa 28,91×17,29 m (+47,00 m) · Piscina en T 25 m al ras (Cero catarata) · Plomo 0,00°."),
    ("11_vista_terraza_a_piscina", "11. Terraza Piso 14° hacia Piscina en T 25m", "Canal infinito frontal de 25,00×1,16 m + cuenco 7,76×1,90 m al ras del borde mirando al río."),
    ("12_vista_desde_gym_hacia_terraza", "12. Desde Gimnasio Oeste (56,07 m²) a Terraza", "Interior del Gym vidriado Oeste con máquinas mirando hacia la pérgola, solárium y piscina en T."),
    ("13_vista_camastros_y_piscina", "13. Solárium, Conductos Secos y Piscina", "Reposeras sobre deck WPC · 2 Conductos negros de parrillas (RootG229/G230) en seco (+51,12 m)."),
    ("14_vista_del_sum", "14. SUM Este (44,17 m²) y Pérgola 57 Vigas", "Quincho climatizado Este con barra/parrilla hacia la pérgola casetonada de 57 viguetas (+50,58 m)."),
    ("15_vista_master_bedroom", "15. Master Bedroom (6,24 × 3,33 m · Ventana 54%)", "Ventana parcial centrada 1,80×1,50 m (54% del muro de 3,33 m, sin balcón) · Cama King c/tabique suite."),
]

# Grid 4x4 para las 16 vistas (cada celda muestra: RGB 3D grande a la izq + Semantic ID arriba der + Canny Edges abajo der + metadatos RAG)
GRID_X0, GRID_Y0 = 36, 152
CELL_W, CELL_H = 872, 488
GAP_X, GAP_Y = 12, 12

for idx, (cid, title_short, desc_rule) in enumerate(VIEWS_16):
    r, c = divmod(idx, 4)
    x0 = GRID_X0 + c * (CELL_W + GAP_X)
    y0 = GRID_Y0 + r * (CELL_H + GAP_Y)
    x1 = x0 + CELL_W
    y1 = y0 + CELL_H

    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(19, 28, 46), outline=(51, 65, 85), width=2)
    draw.rounded_rectangle([x0, y0, x1, y0 + 38], radius=10, fill=(30, 41, 59))
    draw.text((x0 + 12, y0 + 8), title_short, font=f_card_t, fill=(250, 204, 21))

    pkt = pkts.get(cid, {})
    vis_n = pkt.get("visible_segments_count", 0)
    occ_n = pkt.get("occluded_and_purged_segments_count", 0)
    sha_s = pkt.get("packet_sha256_short", "")[:8]
    draw.text((x1 - 245, y0 + 10), f"VIS:{vis_n} | OCC:{occ_n} | #{sha_s}", font=f_mono, fill=(74, 222, 128))

    # Imagen principal RGB 3D (580 x 345)
    rgb_p = OUT_V60 / f"{cid}_rgb_3d.png"
    sem_p = OUT_V60 / f"{cid}_semantic_id.png"
    can_p = OUT_V60 / f"{cid}_canny_edges.png"

    im_rgb = Image.open(rgb_p).convert("RGB").resize((580, 345), Image.Resampling.LANCZOS)
    im_sem = Image.open(sem_p).convert("RGB").resize((262, 168), Image.Resampling.LANCZOS)
    im_can = Image.open(can_p).convert("RGB").resize((262, 168), Image.Resampling.LANCZOS)

    img.paste(im_rgb, (x0 + 10, y0 + 46))
    draw.rectangle([x0 + 10, y0 + 46, x0 + 590, y0 + 391], outline=(56, 189, 248), width=1)
    draw.rectangle([x0 + 14, y0 + 50, x0 + 215, y0 + 74], fill=(11, 15, 23))
    draw.text((x0 + 20, y0 + 53), "BLENDER 4.2 RGB 3D 1:1", font=f_sm, fill=(125, 211, 252))

    img.paste(im_sem, (x0 + 598, y0 + 46))
    draw.rectangle([x0 + 598, y0 + 46, x0 + 860, y0 + 214], outline=(74, 222, 128), width=1)
    draw.rectangle([x0 + 602, y0 + 50, x0 + 772, y0 + 72], fill=(11, 15, 23))
    draw.text((x0 + 606, y0 + 52), "SEMANTIC ID MASK", font=f_sm, fill=(74, 222, 128))

    img.paste(im_can, (x0 + 598, y0 + 223))
    draw.rectangle([x0 + 598, y0 + 223, x0 + 860, y0 + 391], outline=(250, 204, 21), width=1)
    draw.rectangle([x0 + 602, y0 + 227, x0 + 792, y0 + 249], fill=(11, 15, 23))
    draw.text((x0 + 606, y0 + 229), "CANNY + PLOMO 0,00°", font=f_sm, fill=(250, 204, 21))

    # Pie técnico de la celda
    ext = pkt.get("camera_extrinsics_uvz_m", {})
    pos_s = ext.get("position", [0, 0, 0])
    tgt_s = ext.get("target", [0, 0, 0])
    lens_s = ext.get("lens_mm", 24)
    draw.text((x0 + 12, y0 + 400), desc_rule, font=f_card_b, fill=(226, 232, 240))
    draw.text(
        (x0 + 12, y0 + 426),
        f"CAM UVZ=({pos_s[0]}, {pos_s[1]}, {pos_s[2]}m) -> TGT=({tgt_s[0]}, {tgt_s[1]}, {tgt_s[2]}m) | Lente={lens_s}mm | 4 Pases V60",
        font=f_mono,
        fill=(148, 163, 184),
    )
    occ_list = [o["id"] for o in pkt.get("occluded_and_purged_segments", [])]
    if occ_list:
        draw.text((x0 + 12, y0 + 452), f"Purgados Oclusión 3D (0%): {', '.join(occ_list[:3])}", font=f_sm, fill=(248, 113, 113))
    else:
        draw.text((x0 + 12, y0 + 452), "Visibilidad Directa Verificada en Frustum 3D (Zero Token Leakage)", font=f_sm, fill=(52, 211, 153))

# Footer Architecture Summary Strip
FY0 = 2160
draw.rounded_rectangle([36, FY0, W - 36, H - 28], radius=14, fill=(17, 24, 39), outline=(56, 189, 248), width=3)
draw.text((64, FY0 + 18), "ARQUITECTURA DE LEY EN PURO CÓDIGO V6.0 — FLUJO OBLIGATORIO PARA CUALQUIER IMAGEN O VIDEO FUTURO DE TORRE EDMON", font=f_h2, fill=(250, 204, 21))

cols_text = [
    (
        "1. BASE DE DATOS ESPACIAL SQLITE + RAY-AABB 3D",
        [
            "• Archivo: edmon_spatial_db.sqlite (28 Segmentos 3D Atómicos en metros).",
            "• 4 Capas Modulares: URB_ENTORNO (13), ARQ_EXTERIOR (5), ARQ_TERRAZA_P14 (5), ARQ_INTERIORES_CAD (5).",
            "• Raycasting Slab Method en NumPy: elimina del prompt todo elemento con visibilidad = 0% (Zero Token Leakage).",
            "• Ejemplo Costanera (Vista 07): purga 100% la PB, el árbol y las gradas del Anfiteatro tapadas por el Paredón.",
        ],
    ),
    (
        "2. 16 GEMELOS DIGITALES 3D 1-A-1 (64 PASES BLENDER 4.2)",
        [
            "• Directorio: passes_rag_v60_16vistas_completas/ (Cero cámaras compartidas entre las 16 vistas).",
            "• Por cada vista: *_rgb_3d.png + *_semantic_id.png + *_zdepth.png + *_canny_edges.png (Plomo 0,00°).",
            "• Alturas Oficiales: +44,97m (Losa s/P13) · +47,00m (Deck y Piscina en T 25m) · +50,58m (SUM/Gym/Pérgola)",
            "  · +55,97m ≈ 56,00m s/PB (+57,37m s/calle inf. -1,40m | +73,20m sobre Costanera y Río Paraná).",
        ],
    ),
    (
        "3. BLOQUEO OBLIGATORIO KIMI 3.1 (moonshotai/kimi-k2.5)",
        [
            "• LLM Predeterminado y Obligatorio: Kimi 3.1 (moonshotai/kimi-k2.5 vía OpenRouter).",
            "• Compuertas Ejecutables en Verde: rag_strict_gate_v40.py (10/10) + edmon_spatial_rag_v50.py (16/16).",
            "• Video 3D Continuo: 3 trayectorias interpoladas en (U,V,Z) a 720p API -> 4K Upscale Local ($0.00).",
            "• Auditoría Multimodal Kimi 3.1: Sección 16 certificada sobre las 16 escenas 3D y 16 máscaras semánticas.",
        ],
    ),
]

for c_idx, (ctitle, bullets) in enumerate(cols_text):
    cx = 64 + c_idx * 1165
    draw.text((cx, FY0 + 62), ctitle, font=f_card_t, fill=(125, 211, 252))
    by = FY0 + 94
    for b in bullets:
        draw.text((cx, by), b, font=f_card_b, fill=(226, 232, 240))
        by += 28

out_root = ROOT / "13_LAMINA_16_GEMELOS_DIGITALES_3D_BLENDER_Y_AUDITORIA_KIMI31_V60.png"
img.save(out_root, "PNG", optimize=True)
if VAULT_LAMINAS.exists():
    img.save(VAULT_LAMINAS / out_root.name, "PNG", optimize=True)

# Preview < 45 KB para inspección visual segura en contexto:
prev = img.resize((1280, 906), Image.Resampling.LANCZOS)
prev_path = BRAIN_DIR / "13_LAMINA_16_GEMELOS_DIGITALES_3D_BLENDER_Y_AUDITORIA_KIMI31_V60_preview.jpg"
for q in [48, 40, 34, 28, 24]:
    prev.save(prev_path, "JPEG", quality=q, optimize=True)
    if prev_path.stat().st_size < 45000:
        break

print("Saved:", out_root, "bytes:", out_root.stat().st_size)
print("Preview:", prev_path, "bytes:", prev_path.stat().st_size)
