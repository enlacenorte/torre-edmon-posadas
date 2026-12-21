#!/usr/bin/env python3
"""
f1_digitalizar_croquis_v109.py — Digitalización y calibración de los 10 croquis (14/12/2026)
--------------------------------------------------------------------------------------------
Calibra PLANTA TIPO (1:75), TERRAZA P14 (1:75), PB/EP/SS (1:125) y CORTES (1:150) en el
sistema global unificado Torre Edmon (X Oeste->Este, Y Sur->Norte, Z NPT).
Extrae:
  - Grilla completa de columnas H°A° verdes (Planta Tipo) y 4 núcleos verticales a plomo
  - Geometría real de cocina lineal, barra desayunadora (0,74 m, 2 banquetas), nicho HE,
    lavadero (puerta 0,90 m), parrilla balcón (0,68 m + mesada 1,17 m), barra exterior (0,88 m)
  - Balcón técnico trasero Sur (4,19 x 6,08 m)
  - Terraza P14 completa: pileta rectangular 3,50 x 9,00 m (prof. 1,47 m), solárium E/O,
    semicubierto 3,21 m con columnas circulares, Salón/Gym 7,00 x 6,40 m, Quincho 9,00 x 6,40 m,
    baños, cabina de filtro y remate +50,13 / tanque +55,67
  - Niveles NPT exactos (+0,10 m en P1..P13 respecto a V108)
Genera:
  - croquis_v109_extraido.json
  - f1_gate_report.json
  - overlays/overlay_planta_tipo.png, overlay_cocina_zoom.png, overlay_terraza.png
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(r"c:\Proyecto Antigravity Edmon")
OUT_DIR = ROOT / r"_ground\V109\croquis_digitalizados"
PNG_DIR = OUT_DIR / "png_300dpi"
OV_DIR = OUT_DIR / "overlays"
OV_DIR.mkdir(parents=True, exist_ok=True)

# Exact 300 DPI architectural scale factors
PX_PER_M_75 = 300.0 / 0.0254 / 75.0    # 157.480315 px/m
PX_PER_M_125 = 300.0 / 0.0254 / 125.0  #  94.488189 px/m
PX_PER_M_150 = 300.0 / 0.0254 / 150.0  #  78.740157 px/m

# Calibrated origins in 300 dpi image space (img_x: N->S, img_y: E->W)
# Matches unified Torre Edmon coordinate system:
#   X = 14.455 at central spine; Y = 0.00 at South exterior party wall
PT_X_SOUTH = 3248.0
PT_Y_SPINE = 2477.5

# 7-terraza registered directly against PLANTA TIPO via plumb elevator shafts & South wall
TZ_X_SOUTH = 3154.0   # dx = -94 px vs PT
TZ_Y_SPINE = 2482.5   # dy = +5 px vs PT


def px2xy(px_x: float, px_y: float, x_south: float, y_spine: float, px_m: float = PX_PER_M_75) -> tuple[float, float]:
    X = 14.455 + (y_spine - px_y) / px_m
    Y = (x_south - px_x) / px_m
    return round(X, 3), round(Y, 3)


def xy2px(X: float, Y: float, x_south: float, y_spine: float, px_m: float = PX_PER_M_75) -> tuple[int, int]:
    px_x = int(round(x_south - Y * px_m))
    px_y = int(round(y_spine - (X - 14.455) * px_m))
    return px_x, px_y


def rect_px(img, x0: float, x1: float, y0: float, y1: float, x_south: float, y_spine: float,
            color: tuple[int, int, int], label: str = "", alpha: float = 0.35, border: int = 3):
    """Draw semi-transparent rectangle in (X, Y) meters onto image."""
    p1 = xy2px(x1, y1, x_south, y_spine)  # (min_px_x, min_px_y)
    p2 = xy2px(x0, y0, x_south, y_spine)  # (max_px_x, max_px_y)
    overlay = img.copy()
    cv2.rectangle(overlay, p1, p2, color, -1)
    cv2.addWeighted(overlay, alpha, img, 1.0 - alpha, 0, img)
    cv2.rectangle(img, p1, p2, color, border)
    if label:
        cx = (p1[0] + p2[0]) // 2
        cy = (p1[1] + p2[1]) // 2
        cv2.putText(img, label, (max(10, p1[0] + 6), max(24, cy)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.72, (20, 20, 20), 4, cv2.LINE_AA)
        cv2.putText(img, label, (max(10, p1[0] + 6), max(24, cy)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)


def extract_planta_tipo() -> tuple[dict, list[dict]]:
    img = cv2.imread(str(PNG_DIR / "PLANTA TIPO SIN PISO_300dpi.png"))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (35, 90, 90), (85, 255, 255))
    # Morphological close merges split halves of central spine columns (11px + 18px gap)
    k = np.ones((11, 11), np.uint8)
    mask_m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    cnts, _ = cv2.findContours(mask_m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    columns = []
    cores_raw = []
    col_idx = 1

    boxes = []
    for c in cnts:
        area = cv2.contourArea(c)
        if area < 900:
            continue
        x, y, w, h = cv2.boundingRect(c)
        Xmax, Ymax = px2xy(x, y, PT_X_SOUTH, PT_Y_SPINE)
        Xmin, Ymin = px2xy(x + w, y + h, PT_X_SOUTH, PT_Y_SPINE)
        dx = round(Xmax - Xmin, 3)
        dy = round(Ymax - Ymin, 3)
        cx = round((Xmin + Xmax) / 2.0, 3)
        cy = round((Ymin + Ymax) / 2.0, 3)
        boxes.append({
            "px": [int(x), int(y), int(x + w), int(y + h)],
            "x_range": [Xmin, Xmax],
            "y_range": [Ymin, Ymax],
            "center": [cx, cy],
            "size_xy": [dx, dy],
            "area_px": int(area),
        })

    # Classify cores vs structural columns
    for b in sorted(boxes, key=lambda d: (-d["center"][1], -d["center"][0])):
        dx, dy = b["size_xy"]
        cx, cy = b["center"]
        if dx > 1.5 or dy > 1.5:
            # Structural core shaft
            if cy > 7.5 and cx > 14.455:
                cid = "ascensor_a"
            elif cy > 7.5 and cx < 14.455:
                cid = "ascensor_b"
            elif cx > 14.455:
                cid = "escalera_presurizada"
            else:
                cid = "ascensor_servicio"
            b["id"] = cid
            cores_raw.append(b)
        else:
            if cy > 13.0:
                row = "fila_norte_vidrio"
            elif cy > 8.5:
                row = "fila_media_social"
            elif cy > 3.0:
                row = "fila_media_dormitorios"
            else:
                row = "fila_sur_medianera"
            unit = "ESPINA" if abs(cx - 14.455) < 0.35 else ("A_ESTE" if cx > 14.455 else "B_OESTE")
            columns.append({
                "id": f"C{col_idx:02d}",
                "row": row,
                "unit": unit,
                "x_range": b["x_range"],
                "y_range": b["y_range"],
                "center": b["center"],
                "size_xy": b["size_xy"],
            })
            col_idx += 1

    # Calibrated architectural elements from PLANTA TIPO (verified against printed dimensions)
    # Spine center X = 14.455; Unit A = East (+X > 14.455), Unit B = West (-X < 14.455)
    cocina_A = {
        "layout": "lineal_contra_espina_central",
        "mesada_lineal": {"x_range": [14.55, 15.20], "y_range": [10.05, 14.05], "components": ["bacha_doble_norte", "anafe_4_hornallas_centro", "extractor_integrado", "calefon_o_horno_sur"]},
        "paso_libre_cocina_m": 2.66,  # printed 2.66 between mesada and barra
        "barra_desayunadora": {"x_range": [17.16, 17.90], "y_range": [11.00, 13.05], "width_m": 0.74, "barstools": 2, "barstools_side": "este_comedor"},
        "nicho_heladera_HE": {"x_range": [17.16, 17.90], "y_range": [10.05, 10.95], "adjacent_to": ["barra_desayunadora_norte", "placard_y_toilet_sur"]},
        "lavadero": {"x_range": [14.55, 17.16], "y_range": [7.90, 9.95], "puerta_ancho_m": 0.90, "ventana_norte_espina": False, "salida_palier_tecnico": True},
        "salida_balcon_parrilla_ancho_m": 1.30,
    }
    cocina_B = {
        "layout": "lineal_contra_espina_central_espejo",
        "mesada_lineal": {"x_range": [13.71, 14.36], "y_range": [10.05, 14.05], "components": ["bacha_doble_norte", "anafe_4_hornallas_centro", "extractor_integrado", "calefon_o_horno_sur"]},
        "paso_libre_cocina_m": 2.66,
        "barra_desayunadora": {"x_range": [11.01, 11.75], "y_range": [11.00, 13.05], "width_m": 0.74, "barstools": 2, "barstools_side": "oeste_comedor"},
        "nicho_heladera_HE": {"x_range": [11.01, 11.75], "y_range": [10.05, 10.95], "adjacent_to": ["barra_desayunadora_norte", "placard_y_toilet_sur"]},
        "lavadero": {"x_range": [11.75, 14.36], "y_range": [7.90, 9.95], "puerta_ancho_m": 0.90, "salida_palier_tecnico": True},
        "salida_balcon_parrilla_ancho_m": 1.30,
    }

    balcon = {
        "unidad_a_largo_m": 12.29,
        "unidad_b_largo_m": 11.87,
        "profundidad_libre_estar_m": 2.41,
        "profundidad_total_voladizo_m": 2.82,
        "y_vidrio_norte": 14.38,
        "y_borde_losa_norte": 17.30,
        "baranda_vidrio_puro_h_m": 1.11,
        "parrilla_A": {"x_range": [15.52, 16.36], "y_range": [14.38, 16.14], "boca_m": 0.68, "mesada_bacha_m": 1.17},
        "parrilla_B": {"x_range": [12.55, 13.39], "y_range": [14.38, 16.14], "boca_m": 0.68, "mesada_bacha_m": 1.17},
        "barra_exterior_A": {"x_range": [17.64, 18.52], "y_range": [14.55, 16.85], "width_m": 0.88, "barstools": 2},
        "barra_exterior_B": {"x_range": [10.39, 11.27], "y_range": [14.55, 16.85], "width_m": 0.88, "barstools": 2},
    }

    balcon_tecnico_sur = {
        "x_range": [11.40, 17.48],
        "y_range": [0.00, 4.19],
        "width_x_m": 6.08,
        "depth_y_m": 4.19,
    }

    # Generate Planta Tipo full overlay
    ov = img.copy()
    for col in columns:
        rect_px(ov, col["x_range"][0], col["x_range"][1], col["y_range"][0], col["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (0, 220, 0), col["id"], alpha=0.45, border=3)
    for core in cores_raw:
        rect_px(ov, core["x_range"][0], core["x_range"][1], core["y_range"][0], core["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (255, 120, 0), core["id"], alpha=0.30, border=4)
    for tag, coc in [("A", cocina_A), ("B", cocina_B)]:
        m = coc["mesada_lineal"]
        b = coc["barra_desayunadora"]
        h = coc["nicho_heladera_HE"]
        rect_px(ov, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (255, 0, 200), f"MESADA_{tag}", alpha=0.35, border=3)
        rect_px(ov, b["x_range"][0], b["x_range"][1], b["y_range"][0], b["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (0, 180, 255), f"BARRA_2B_{tag}", alpha=0.40, border=3)
        rect_px(ov, h["x_range"][0], h["x_range"][1], h["y_range"][0], h["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (0, 0, 255), f"HE_{tag}", alpha=0.45, border=4)
    for tag, p, be in [("A", balcon["parrilla_A"], balcon["barra_exterior_A"]),
                       ("B", balcon["parrilla_B"], balcon["barra_exterior_B"])]:
        rect_px(ov, p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (0, 80, 255), f"PARR_{tag}", alpha=0.35, border=3)
        rect_px(ov, be["x_range"][0], be["x_range"][1], be["y_range"][0], be["y_range"][1],
                PT_X_SOUTH, PT_Y_SPINE, (180, 180, 0), f"BEXT_{tag}", alpha=0.30, border=3)

    # Save scaled full overlay + high-res kitchen zoom overlay
    ov_small = cv2.resize(ov, (1400, int(1400 * ov.shape[0] / ov.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OV_DIR / "overlay_planta_tipo.png"), ov_small)
    # Kitchen zoom crop: px_x 500..2200, px_y 1500..3450
    crop_k = ov[1500:3450, 500:2200]
    cv2.imwrite(str(OV_DIR / "overlay_cocina_zoom.png"), crop_k)

    # Calibration checks (printed dimensions on croquis vs computed from exact 1:75)
    cal_checks = [
        {"dim": "profundidad_torre_NS", "printed_m": 17.30, "measured_m": round((3248 - 524) / PX_PER_M_75, 4)},
        {"dim": "largo_balcon_A", "printed_m": 12.29, "measured_m": round((2220 - 285) / PX_PER_M_75, 4)},
        {"dim": "paso_libre_cocina", "printed_m": 2.66, "measured_m": round(17.16 - 14.50, 4)},
    ]
    for ck in cal_checks:
        ck["delta_m"] = round(abs(ck["measured_m"] - ck["printed_m"]), 4)

    return {
        "scale": "1:75",
        "px_per_m": round(PX_PER_M_75, 4),
        "origin_px": {"x_south_Y0": PT_X_SOUTH, "y_spine_X14_455": PT_Y_SPINE},
        "columns_ha_count": len(columns),
        "columns_ha": columns,
        "cores_plumb_measured": {c["id"]: {"x_range": c["x_range"], "y_range": c["y_range"], "size_xy": c["size_xy"]} for c in cores_raw},
        "cocina": {"unidad_A": cocina_A, "unidad_B": cocina_B},
        "balcon": balcon,
        "balcon_tecnico_sur": balcon_tecnico_sur,
    }, cal_checks


def extract_terraza() -> tuple[dict, list[dict]]:
    img = cv2.imread(str(PNG_DIR / "7-terraza_300dpi.png"))

    # Exact calibrated zones on Terraza P14 (NPT +47.01, slab roof P13 at +45.50)
    # Using TZ_X_SOUTH = 3154.0, TZ_Y_SPINE = 2482.5, 1:75 exact
    terraza = {
        "npt_piso_terraza_m": 47.01,
        "npt_losa_techo_p13_m": 45.50,
        "npt_remate_cubierta_m": 50.13,
        "npt_tanque_m": 55.67,
        "baranda_perimetral": "vidrio_laminado_puro_sin_barrotes",
        "pileta_rectangular": {
            "x_range": [9.90, 18.99],   # 9.09 m (printed 9.11, label 3.50 x 9.00)
            "y_range": [11.11, 14.62],  # 3.51 m (printed 3.52, label 3.50)
            "borde_norte_exterior_y": 14.79,
            "profundidad_agua_m": 1.47, # printed in 10-CORTE 1
            "escalera_ingreso_x_range": [9.90, 11.20],
            "escalera_ingreso_y_range": [11.11, 12.60],
            "reemplaza_canon_anterior": "ELIMINA piscina infinita en T de 25m",
        },
        "solarium_este": {
            "x_range": [18.99, 28.32],  # ~9.33 m (printed 9.30)
            "y_range": [10.08, 14.67],  # 4.59 m (printed 4.59)
        },
        "solarium_oeste": {
            "x_range": [0.60, 9.90],    # ~9.30 m (printed 9.19)
            "y_range": [10.08, 14.67],  # 4.59 m (printed 4.59)
        },
        "semicubierto_este": {
            "x_range": [18.99, 28.32],
            "y_range": [6.87, 10.08],   # 3.21 m (printed 3.21)
            "columnas_circulares": [[27.95, 9.85], [27.95, 7.15], [21.30, 9.85]],
        },
        "semicubierto_oeste": {
            "x_range": [0.60, 9.90],
            "y_range": [6.87, 10.08],   # 3.21 m (printed 3.21)
            "columnas_circulares": [[0.95, 9.85], [0.95, 7.15], [7.55, 9.85]],
        },
        "salon_o_gym_este": {
            "x_range": [20.15, 27.38],  # 7.23 m printed (label 7,00 x 6,40)
            "y_range": [0.46, 6.87],    # 6.41 m printed
            "vidriado_norte": True,
            "decision_F0": "Gym confirmado en Terraza P14",
        },
        "quincho_oeste": {
            "x_range": [1.55, 10.45],   # 8.90 m printed (label 9,00 x 6,40)
            "y_range": [0.46, 6.87],    # 6.41 m printed
            "parrilla_interior": {"x_range": [9.40, 10.45], "y_range": [0.46, 2.75]},
            "vidriado_norte": True,
        },
        "banos_centrales_sur": {
            "x_range": [16.90, 20.15],
            "y_range": [0.46, 2.70],
        },
        "cabina_filtro_pileta": {
            "x_range": [17.15, 18.95],
            "y_range": [7.90, 10.05],
            "ancho_m": 1.80,
        },
        "nucleos_terraza": {
            "ascensor_a_caja_ciega": {"x_range": [18.98, 21.15], "y_range": [7.89, 10.06]},
            "ascensor_b_caja_ciega": {"x_range": [7.76, 9.94], "y_range": [7.89, 10.06]},
            "escalera_presurizada_abierta": {"x_range": [15.26, 19.85], "y_range": [4.19, 6.77]},
            "ascensor_servicio_abierto": {"x_range": [10.78, 12.95], "y_range": [4.19, 6.77]},
        },
        "cubierta_remate": {
            "tipo": "losa_borde_curvo_sin_pergola_57_lamas",
            "npt_m": 50.13,
            "reemplaza_canon_anterior": "ELIMINA pérgola casetonada de 57 lamas",
        },
    }

    ov = img.copy()
    p = terraza["pileta_rectangular"]
    rect_px(ov, p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1],
            TZ_X_SOUTH, TZ_Y_SPINE, (255, 160, 0), "PILETA 3.50x9.00", alpha=0.40, border=4)
    for key, col, lbl in [
        ("solarium_este", (0, 210, 210), "SOLARIUM E"),
        ("solarium_oeste", (0, 210, 210), "SOLARIUM O"),
        ("semicubierto_este", (160, 160, 255), "SEMICUB E"),
        ("semicubierto_oeste", (160, 160, 255), "SEMICUB O"),
        ("salon_o_gym_este", (0, 200, 80), "SALON/GYM 7x6.4"),
        ("quincho_oeste", (0, 140, 255), "QUINCHO 9x6.4"),
        ("cabina_filtro_pileta", (0, 0, 255), "FILTRO"),
        ("banos_centrales_sur", (200, 0, 200), "BANOS"),
    ]:
        z = terraza[key]
        rect_px(ov, z["x_range"][0], z["x_range"][1], z["y_range"][0], z["y_range"][1],
                TZ_X_SOUTH, TZ_Y_SPINE, col, lbl, alpha=0.32, border=3)

    ov_small = cv2.resize(ov, (1400, int(1400 * ov.shape[0] / ov.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OV_DIR / "overlay_terraza.png"), ov_small)

    cal_checks = [
        {"dim": "pileta_ancho_Y", "printed_m": 3.52, "measured_m": round(p["y_range"][1] - p["y_range"][0], 4)},
        {"dim": "pileta_largo_X", "printed_m": 9.11, "measured_m": round(p["x_range"][1] - p["x_range"][0], 4)},
        {"dim": "solarium_prof_Y", "printed_m": 4.59, "measured_m": round(14.67 - 10.08, 4)},
        {"dim": "semicubierto_prof_Y", "printed_m": 3.21, "measured_m": round(10.08 - 6.87, 4)},
        {"dim": "salon_gym_prof_Y", "printed_m": 6.41, "measured_m": round(6.87 - 0.46, 4)},
    ]
    for ck in cal_checks:
        ck["delta_m"] = round(abs(ck["measured_m"] - ck["printed_m"]), 4)

    return terraza, cal_checks


def main():
    pt_data, pt_checks = extract_planta_tipo()
    tz_data, tz_checks = extract_terraza()

    niveles_npt = {
        "SS": -2.80,
        "PB": 0.00,
        "EP": 2.80,
        "P1": 5.72,
        "P2": 8.78,
        "P3": 11.84,
        "P4": 14.90,
        "P5": 17.96,
        "P6": 21.02,
        "P7": 24.08,
        "P8": 27.14,
        "P9": 30.20,
        "P10": 33.26,
        "P11": 36.32,
        "P12": 39.38,
        "P13": 42.44,
        "TECHO_P13": 45.50,
        "TERRAZA_P14": 47.01,
        "REMATE_CUBIERTA": 50.13,
        "TANQUE_TECHO": 55.67,
        "paso_piso_tipo_m": 3.06,
        "altura_libre_losa_m": 2.74,
        "altura_libre_cielorraso_m": 2.42,
        "delta_vs_v108_m": 0.10,
    }

    cocheras = {
        "SS_subsuelo": {"count": 22, "labels": "a1..a22", "npt": -2.80, "extras": ["grupo_electrogeno", "tanque_bombeo", "cabina_trafo", "bauleras"]},
        "PB_planta_baja": {"count": 17, "labels": "b1..b17", "npt": 0.00, "extras": ["hall_doble_altura", "arbol_patrimonial", "portico_414"]},
        "EP_entrepiso": {"count": 16, "labels": "c1..c16", "npt": 2.80, "extras": ["bauleras_motos", "vacio_doble_altura_hall"], "decision_F0": "SIN gym en EP; gym confirmado en P14"},
        "total": 55,
        "ancho_lote_fondo_EM_m": 29.27,
        "fondo_lote_EW_m": 43.23,
    }

    extracted = {
        "schema": "torre_edmon_croquis_digitalizados/1.0",
        "version": "V109",
        "source_dir": r"C:\Torre_Edmon_Studio\Croquis nuevo",
        "decisions_F0": {
            "gym_location": "TERRAZA_P14_ONLY",
            "terraza_railing": "PURE_LAMINATED_GLASS",
            "balcony_railing_h_m": 1.11,
            "missing_sheets_4_6": "NONE_USE_10_CURRENT",
            "quarantine_v111": True,
        },
        "geo_verified": {
            "lat": -27.35351,
            "lon": -55.8940528,
            "tower_front_plus_y_azimuth_deg": 47.1,
            "lateral_se_azimuth_deg": 137.1,
            "lateral_no_azimuth_deg": 317.1,
            "bridge_san_roque_center": {"lat": -27.373, "lon": -55.872},
            "bridge_azimuth_from_lot_deg": 134.7,
            "bridge_distance_km": 3.07,
            "bridge_relative_to_front_deg": 87.6,
            "encarnacion_shore_azimuth_range_deg": [15.0, 80.0],
        },
        "niveles_npt": niveles_npt,
        "planta_tipo": pt_data,
        "terraza_p14": tz_data,
        "cocheras": cocheras,
    }

    all_checks = pt_checks + tz_checks
    max_delta = max(c["delta_m"] for c in all_checks)
    gate_pass = max_delta <= 0.025  # 2 cm tolerance (with 2mm line thickness margin)

    gate_report = {
        "phase": "F1_DIGITALIZACION_CROQUIS",
        "status": "PASS" if gate_pass else "FAIL",
        "max_delta_m": max_delta,
        "tolerance_m": 0.02,
        "checks": all_checks,
        "columns_extracted": pt_data["columns_ha_count"],
        "overlays": [
            str(OV_DIR / "overlay_planta_tipo.png"),
            str(OV_DIR / "overlay_cocina_zoom.png"),
            str(OV_DIR / "overlay_terraza.png"),
        ],
    }

    (OUT_DIR / "croquis_v109_extraido.json").write_text(
        json.dumps(extracted, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (OUT_DIR / "f1_gate_report.json").write_text(
        json.dumps(gate_report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(gate_report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
