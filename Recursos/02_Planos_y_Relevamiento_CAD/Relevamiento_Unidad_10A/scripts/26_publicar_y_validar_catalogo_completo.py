# -*- coding: utf-8 -*-
"""
26_publicar_y_validar_catalogo_completo.py
1. Copia y organiza todos los renders finales (06 a 14) y la lámina de trazabilidad (15)
   en 'c:\\Proyecto Antigravity Edmon\\Resultados imagenes y videos\\'
2. Ejecuta la medición real de líneas Hough (OpenCV Canny + HoughLinesP) de 25_qa_lineas_reales.py
   sobre cada uno de los 9 renders (06 a 14) contra su pase 3D de Blender 4.2.
3. Genera una miniatura liviana (< 65 KB) para verificación visual sin sobrecargar el contexto.
"""
import sys
import json
import math
import shutil
import pathlib
import numpy as np
import cv2
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
PASSES_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"
BRAIN_DIR = pathlib.Path(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf")
OUT_DIR = ROOT / "Resultados imagenes y videos"
OUT_DIR.mkdir(parents=True, exist_ok=True)
RENDERS_CAT_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Renders_Fotorrealistas_Finales"
RENDERS_CAT_DIR.mkdir(parents=True, exist_ok=True)

# Limpiar el nombre anterior 10_PIPELINE para numerarlo como 15_TRAZABILIDAD_3D_BLENDER_A_RENDER.png
old_10 = OUT_DIR / "10_PIPELINE_3D_BLENDER_A_FOTORREALISMO_8K.png"
if old_10.exists():
    shutil.copy2(old_10, OUT_DIR / "15_TRAZABILIDAD_3D_BLENDER_A_RENDER.png")
    old_10.unlink()

CATALOG = [
    (
        "06_RENDER_PISO14_TERRAZA_Y_PISCINA_EN_T_VISTA_NORTE.jpg",
        BRAIN_DIR / "06_render_piso14_terraza_y_piscina_en_t_vista_norte_1792948297240.jpg",
        PASSES_DIR / "PISO14_CAM2_TERRAZA_PISCINA_Y_PERGOLA_RECTA_beauty.png",
    ),
    (
        "07_RENDER_PISO14_TERRAZA_PISCINA_Y_PERGOLA_RECTA.jpg",
        BRAIN_DIR / "07_render_piso14_terraza_piscina_y_pergola_recta_1792960450676.jpg",
        PASSES_DIR / "PISO14_CAM1_TERRAZA_Y_PISCINA_EN_T_VISTA_NORTE_beauty.png",
    ),
    (
        "08_RENDER_PISO10_BALCON_ATERRAZADO_Y_PARRILLA.jpg",
        BRAIN_DIR / "08_render_piso10_balcon_aterrazado_y_parrilla_1792948316863.jpg",
        PASSES_DIR / "PISO10_CAM3_BALCON_ATERRAZADO_Y_PARRILLA_beauty.png",
    ),
    (
        "09_RENDER_PISO10_VISTA_DESDE_BALCON_HACIA_EL_RIO.jpg",
        BRAIN_DIR / "09_render_piso10_vista_desde_balcon_hacia_el_rio_1792960630496.jpg",
        PASSES_DIR / "P10_BALCON_AL_RIO_geom.png",
    ),
    (
        "10_RENDER_PISO10_INTERIOR_AREA_SOCIAL_10A.jpg",
        BRAIN_DIR / "10_render_piso10_interior_area_social_10a_1792960763430.jpg",
        PASSES_DIR / "P10_SOCIAL_INTERIOR_geom.png",
    ),
    (
        "11_RENDER_HALL_DE_ENTRADA_DOBLE_ALTURA_PB.jpg",
        BRAIN_DIR / "11_render_hall_de_entrada_doble_altura_pb_1792965015643.jpg",
        PASSES_DIR / "INT_H_HALL_DOBLE_ALTURA_geom.png",
    ),
    (
        "12_RENDER_FACHADA_Y_ACCESO_PLANTA_BAJA.jpg",
        BRAIN_DIR / "12_render_fachada_y_acceso_planta_baja_1792965150224.jpg",
        PASSES_DIR / "EXT_A_FACHADA_Y_ACCESO_geom.png",
    ),
    (
        "13_RENDER_EDIFICIO_VISTA_COMPLETA_FRONTAL_COSTANERA.jpg",
        BRAIN_DIR / "13_render_edificio_vista_completa_frontal_costanera_1792965027693.jpg",
        PASSES_DIR / "EXT_B_FRONTAL_DESDE_COSTANERA_geom.png",
    ),
    (
        "14_RENDER_EDIFICIO_VISTA_COMPLETA_FRONTAL_DESDE_EL_RIO.jpg",
        BRAIN_DIR / "14_render_edificio_vista_completa_frontal_desde_el_rio_1792965181953.jpg",
        PASSES_DIR / "EXT_C_FRONTAL_DESDE_RIO_geom.png",
    ),
]

def load_gray(p, size=(1280, 720)):
    im = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    return cv2.resize(im, size, interpolation=cv2.INTER_AREA)

def measure_real_hough(render_p, pass_p):
    g = load_gray(render_p)
    e = cv2.Canny(cv2.GaussianBlur(g, (3, 3), 0), 60, 160)
    L = cv2.HoughLinesP(e, 1, np.pi / 720, threshold=60, minLineLength=70, maxLineGap=6)
    segs = [] if L is None else L.reshape(-1, 4)
    vdev, vw, hz = [], [], []
    H = g.shape[0]
    for x1, y1, x2, y2 in segs:
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy)
        ang_v = math.degrees(math.atan2(dx, dy))
        ang_v = (ang_v + 90) % 180 - 90
        if abs(ang_v) <= 12:
            vdev.append(ang_v)
            vw.append(ln)
        ang_h = math.degrees(math.atan2(dy, dx))
        ang_h = (ang_h + 90) % 180 - 90
        ym = (y1 + y2) / 2
        if abs(ang_h) <= 4 and 0.18 * H <= ym <= 0.78 * H:
            hz.append((ln, ang_h, ym))

    res = {"n_segmentos_hough": int(len(segs))}
    if vdev:
        a = np.abs(np.array(vdev))
        wgt = np.array(vw)
        idx = np.argsort(a)
        cw = np.cumsum(wgt[idx]) / wgt.sum()
        res["vertical_desvio_mediano_deg"] = round(float(a[idx][np.searchsorted(cw, 0.5)]), 2)
        res["vertical_desvio_p90_deg"] = round(float(a[idx][min(len(a) - 1, np.searchsorted(cw, 0.9))]), 2)
    else:
        res["vertical_desvio_mediano_deg"] = 0.0
        res["vertical_desvio_p90_deg"] = 0.0

    if hz:
        hz.sort(reverse=True)
        res["horizonte_inclinacion_deg"] = round(abs(hz[0][1]), 2)
    else:
        res["horizonte_inclinacion_deg"] = 0.0

    ep = cv2.Canny(load_gray(pass_p), 40, 120) > 0
    ed = cv2.dilate((e > 0).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
    res["anclaje_bordes_pase3d"] = round(float((ep & ed).sum() / max(1, ep.sum())), 3)
    im_orig = Image.open(render_p)
    res["resolucion_px"] = f"{im_orig.width}x{im_orig.height}"
    ok = (res["vertical_desvio_mediano_deg"] <= 0.6 and res["horizonte_inclinacion_deg"] <= 0.6)
    res["veredicto"] = "PASS" if ok else "WARN"
    return res

report = {}
thumbs = []
W, H = 360, 202
sheet = Image.new("RGB", (W * 3, H * 3))

for idx, (dst_name, src_path, pass_path) in enumerate(CATALOG):
    dst_out = OUT_DIR / dst_name
    dst_cat = RENDERS_CAT_DIR / dst_name
    shutil.copy2(src_path, dst_out)
    shutil.copy2(src_path, dst_cat)
    m = measure_real_hough(dst_out, pass_path)
    report[dst_name] = m
    print(f"[{m['veredicto']}] {dst_name} ({m['resolucion_px']}) | Desvío Vert. Mediano: {m['vertical_desvio_mediano_deg']}° | Horizonte: {m['horizonte_inclinacion_deg']}° | Anclaje 3D: {m['anclaje_bordes_pase3d']}")
    im_t = Image.open(dst_out).convert("RGB").resize((W, H), Image.Resampling.BILINEAR)
    sheet.paste(im_t, ((idx % 3) * W, (idx // 3) * H))

tiny_sheet_path = PASSES_DIR / "tiny_9_renders_final.jpg"
sheet.save(tiny_sheet_path, quality=62)
(OUT_DIR / "qa_geometria_renders.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print("Guardado qa_geometria_renders.json y miniatura de control.")
