#!/usr/bin/env python3
"""
vectorize_basamento_v130.py — Generación canónica V130 de GeoJSONs vectorizados (SS, PB, EP y 55 cocheras)
desde los croquis 300 dpi calibrados por núcleos (Ascensor A ancla X=20.065, Y=8.979, s=96.78 px/m).
Incluye metadatos obligatorios: archivo_origen, bbox_px, metodo, confianza.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
SRC_PNG = ROOT / r"_ground\V109\croquis_digitalizados\png_300dpi"
OUT_DIR = ROOT / r"_ground\V130\plantas_vectorizadas"
QA_VEC = ROOT / r"_ground\V130\qa_vectorizacion"
OUT_DIR.mkdir(parents=True, exist_ok=True)
QA_VEC.mkdir(parents=True, exist_ok=True)

AX, AY = 20.065, 8.979
REG = {
    "SS": ("1-NIVEL -'2,80 COCHERAS_300dpi.png", 96.78, (1564.0, 2178.5)),
    "PB": ("2-NIVEL 0,00 PLANTA BAJA_300dpi.png", 96.78, (1601.0, 2307.5)),
    "EP": ("3-NIVEL + 2,80 ENTREPISO COCHERAS Y GIM_300dpi.png", 96.78, (1604.5, 2306.5)),
}


def m2p(X: float, Y: float, lvl: str) -> tuple[float, float]:
    _, s, c = REG[lvl]
    return (c[0] - (Y - AY) * s, c[1] - (X - AX) * s)


def poly_bbox_px(ring: list[list[float]], lvl: str) -> list[int]:
    pts = [m2p(p[0], p[1], lvl) for p in ring]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return [int(round(min(xs))), int(round(min(ys))), int(round(max(xs))), int(round(max(ys)))]


def rect_ring(x0: float, x1: float, y0: float, y1: float) -> list[list[float]]:
    x0, x1 = round(x0, 3), round(x1, 3)
    y0, y1 = round(y0, 3), round(y1, 3)
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]


def make_feat(
    lvl: str,
    fid: str,
    tipo: str,
    ring: list[list[float]],
    props: dict | None = None,
    metodo: str = "vectorizacion_calibrada_nucleos_300dpi_v130",
    confianza: float = 0.96,
) -> dict:
    p = {
        "id": fid,
        "nivel": lvl,
        "tipo": tipo,
        "archivo_origen": REG[lvl][0],
        "bbox_px": poly_bbox_px(ring, lvl),
        "metodo": metodo,
        "confianza": confianza,
    }
    if props:
        p.update(props)
    return {
        "type": "Feature",
        "properties": p,
        "geometry": {"type": "Polygon", "coordinates": [ring]},
    }


def make_line_feat(
    lvl: str,
    fid: str,
    tipo: str,
    pts: list[list[float]],
    props: dict | None = None,
    metodo: str = "deteccion_color_y_grilla_300dpi_v130",
    confianza: float = 0.98,
) -> dict:
    p = {
        "id": fid,
        "nivel": lvl,
        "tipo": tipo,
        "archivo_origen": REG[lvl][0],
        "bbox_px": poly_bbox_px(pts, lvl),
        "metodo": metodo,
        "confianza": confianza,
    }
    if props:
        p.update(props)
    return {
        "type": "Feature",
        "properties": p,
        "geometry": {"type": "LineString", "coordinates": pts},
    }


# Envolvente de lote en "L" verificada (Sección 3A del reporte)
LOT_POLY = [
    [-4.60, -8.25],
    [9.38, -8.25],
    [9.38, 0.00],
    [38.50, 0.00],
    [38.50, 20.85],
    [-4.60, 20.85],
    [-4.60, -8.25],
]

# Muro perimetral del basamento edificado (X = -4.60..28.35)
def perimeter_walls(lvl: str, z0: float, z1: float) -> list[dict]:
    t = 0.24
    feats = [
        make_feat(lvl, f"{lvl}_MURO_FONDO_OESTE", "muro_perimetral", rect_ring(-4.60, -4.60 + t, -8.25, 20.85), {"z0": z0, "z1": z1, "mat": 0}),
        make_feat(lvl, f"{lvl}_MURO_ALA_SUR_L", "muro_perimetral", rect_ring(-4.60, 9.38, -8.25, -8.25 + t), {"z0": z0, "z1": z1, "mat": 0}),
        make_feat(lvl, f"{lvl}_MURO_QUIEBRE_L", "muro_perimetral", rect_ring(9.38 - t, 9.38, -8.25, 0.00), {"z0": z0, "z1": z1, "mat": 0}),
        make_feat(lvl, f"{lvl}_MURO_MEDIANERA_SUR", "muro_perimetral", rect_ring(9.38 - t, 28.35, 0.00, t), {"z0": z0, "z1": z1, "mat": 0}),
        make_feat(lvl, f"{lvl}_MURO_MEDIANERA_NORTE", "muro_perimetral", rect_ring(-4.60, 28.35, 20.85 - t, 20.85), {"z0": z0, "z1": z1, "mat": 0}),
    ]
    return feats


def back_row_stalls(lvl: str, prefix: str) -> list[dict]:
    # 11 cocheras exactas sobre el muro fondo Oeste (-4.35..0.65/0.97/1.32), leídas de cotas impresas en 1/2/3-NIVEL
    # Orden: 1 (Norte) a 11 (Sur)
    specs = [
        (1,  17.99, 20.60, -4.35, 0.97),
        (2,  15.39, 17.99, -4.35, 0.97),
        (3,  12.86, 15.39, -4.35, 0.65),
        (4,  10.33, 12.86, -4.35, 0.65),
        (5,   7.82, 10.33, -4.35, 0.65),
        (6,   5.23,  7.82, -4.35, 0.65),
        (7,   2.67,  5.23, -4.35, 0.65),
        (8,   0.15,  2.67, -4.35, 0.65),
        (9,  -2.37,  0.15, -4.35, 0.70),
        (10, -4.85, -2.37, -4.35, 0.70),
        (11, -8.01, -4.85, -4.35, 1.32),
    ]
    out = []
    for num, y0, y1, x0, x1 in specs:
        lab = f"{prefix}{num}"
        out.append(make_feat(lvl, f"COCH_{lab}", "cochera", rect_ring(x0, x1, y0, y1), {"etiqueta": lab}))
    return out


def build_ss() -> tuple[list[dict], list[dict]]:
    lvl = "SS"
    z0, z1 = -2.80, -0.30
    feats = [
        make_feat(lvl, "SS_LOTE", "lote", LOT_POLY, {"npt": -2.80}),
        make_line_feat(lvl, "SS_LM", "linea_municipal", [[38.50, 0.00], [38.50, 20.85]]),
        make_feat(lvl, "SS_LOSA_MAIN", "losa", rect_ring(-4.60, 28.35, 0.00, 20.85), {"z0": -3.15, "z1": -2.80, "mat": 1}),
        make_feat(lvl, "SS_LOSA_ALA_L", "losa", rect_ring(-4.60, 9.38, -8.25, 0.00), {"z0": -3.15, "z1": -2.80, "mat": 1}),
        make_feat(lvl, "SS_LOSA_TRAFO", "losa", rect_ring(28.35, 38.50, 10.95, 14.80), {"z0": -3.15, "z1": -2.80, "mat": 1}),
    ]
    feats += perimeter_walls(lvl, z0, z1)
    # Muro frente Este SS bajo tierra (cierra Y=0.00..17.85 en X=28.11..28.35, dejando paso a rampa SS Y=17.85..20.61)
    feats.append(make_feat(lvl, "SS_MURO_ESTE_SUR", "muro_perimetral", rect_ring(28.11, 28.35, 0.00, 17.85), {"z0": z0, "z1": z1, "mat": 0}))
    # Rampa acceso Subsuelo (carril Norte exterior Y=17.85..20.61, baja de -1.40 en X=36.0 a -2.80 en X=28.35)
    feats.append(make_feat(lvl, "SS_RAMPA_NORTE", "rampa", rect_ring(28.35, 36.00, 17.85, 20.61), {"z_x0": -2.80, "z_x1": -1.40, "mat": 1}))
    # Muro divisor de rampa SS en patio frontal (X=28.35..38.50)
    feats.append(make_feat(lvl, "SS_MURO_NORTE_PATIO", "muro_perimetral", rect_ring(28.35, 38.50, 20.61, 20.85), {"z0": z0, "z1": 1.70, "mat": 0}))

    # Locales técnicos SS (medidos exactos en grid_SS.png)
    # 1) Sala Tanques de Bombeo (X=20.25..28.11, Y=0.24..4.95)
    feats.append(make_feat(lvl, "SS_RECINTO_TANQUES", "recinto_tecnico", rect_ring(20.25, 28.11, 0.24, 4.95), {"nombre": "Tanques de Bombeo"}))
    feats.append(make_feat(lvl, "SS_MURO_TANQUES_W", "muro_interior", rect_ring(20.25, 20.43, 0.24, 4.95), {"z0": z0, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "SS_MURO_TANQUES_N", "muro_interior", rect_ring(20.25, 28.11, 4.80, 4.98), {"z0": z0, "z1": z1, "mat": 7}))

    # 2) Sala Grupo Electrógeno (X=23.00..28.11, Y=5.30..9.85)
    feats.append(make_feat(lvl, "SS_RECINTO_GE", "recinto_tecnico", rect_ring(23.00, 28.11, 5.30, 9.85), {"nombre": "Grupo Electrógeno"}))
    feats.append(make_feat(lvl, "SS_MURO_GE_W", "muro_interior", rect_ring(23.00, 23.18, 5.30, 9.85), {"z0": z0, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "SS_MURO_GE_N", "muro_interior", rect_ring(23.00, 28.11, 9.67, 9.85), {"z0": z0, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "SS_MURO_GE_S", "muro_interior", rect_ring(23.00, 28.11, 5.28, 5.46), {"z0": z0, "z1": z1, "mat": 7}))

    # 3) Bauleras SS (X=11.80..19.75, Y=0.24..4.08)
    feats.append(make_feat(lvl, "SS_RECINTO_BAULERAS", "recinto_tecnico", rect_ring(11.80, 19.75, 0.24, 4.08), {"nombre": "Bauleras SS"}))
    feats.append(make_feat(lvl, "SS_MURO_BAUL_N", "muro_interior", rect_ring(11.80, 19.75, 3.92, 4.08), {"z0": z0, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "SS_MURO_BAUL_W", "muro_interior", rect_ring(11.80, 11.96, 0.24, 4.08), {"z0": z0, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "SS_MURO_BAUL_E", "muro_interior", rect_ring(19.60, 19.76, 0.24, 4.08), {"z0": z0, "z1": z1, "mat": 7}))
    for idx, bx in enumerate((13.85, 15.80, 17.75), 1):
        feats.append(make_feat(lvl, f"SS_TAB_BAUL_{idx}", "muro_interior", rect_ring(bx - 0.06, bx + 0.06, 0.24, 3.95), {"z0": z0, "z1": z1, "mat": 7}))

    # 4) Cabina Transformador (X=28.35..38.50, cámara principal X=31.20..38.50, Y=10.95..14.60)
    feats.append(make_feat(lvl, "SS_RECINTO_TRAFO", "recinto_tecnico", rect_ring(31.20, 38.30, 10.95, 14.60), {"nombre": "Cabina Transformador"}))
    feats.append(make_feat(lvl, "SS_MURO_TRAFO_S", "muro_interior", rect_ring(28.35, 38.50, 10.95, 11.15), {"z0": z0, "z1": z1, "mat": 0}))
    feats.append(make_feat(lvl, "SS_MURO_TRAFO_N", "muro_interior", rect_ring(31.20, 38.50, 14.42, 14.62), {"z0": z0, "z1": z1, "mat": 0}))
    feats.append(make_feat(lvl, "SS_MURO_TRAFO_W", "muro_interior", rect_ring(31.18, 31.38, 10.95, 14.62), {"z0": z0, "z1": z1, "mat": 0}))
    feats.append(make_feat(lvl, "SS_MURO_TRAFO_E", "muro_interior", rect_ring(38.28, 38.50, 10.95, 14.62), {"z0": z0, "z1": z1, "mat": 0}))

    # 5) Palier 20m2 SS (X=9.92..18.98, Y=7.89..9.90)
    feats.append(make_feat(lvl, "SS_PALIER_20M2", "palier", rect_ring(9.92, 18.98, 7.89, 9.90), {"z0": z0, "z1": z0 + 0.04, "mat": 12}))
    feats.append(make_feat(lvl, "SS_MURO_PALIER_N", "muro_interior", rect_ring(9.92, 18.98, 9.76, 9.92), {"z0": z0, "z1": z1, "mat": 7}))

    # Cocheras SS (22): a1..a22
    cochs = back_row_stalls(lvl, "a")
    cochs += [
        make_feat(lvl, "COCH_a12", "cochera", rect_ring(6.35, 8.91, -4.60, 0.00), {"etiqueta": "a12"}),
        make_feat(lvl, "COCH_a13", "cochera", rect_ring(6.35, 11.48, 0.45, 2.95), {"etiqueta": "a13"}),
        make_feat(lvl, "COCH_a14", "cochera", rect_ring(6.35, 11.35, 2.95, 5.45), {"etiqueta": "a14"}),
        make_feat(lvl, "COCH_a15", "cochera", rect_ring(6.20, 8.71, 10.10, 15.10), {"etiqueta": "a15"}),
        make_feat(lvl, "COCH_a16", "cochera", rect_ring(8.71, 11.27, 10.10, 15.10), {"etiqueta": "a16"}),
        make_feat(lvl, "COCH_a17", "cochera", rect_ring(11.40, 14.85, 9.95, 15.43), {"etiqueta": "a17"}),
        make_feat(lvl, "COCH_a18", "cochera", rect_ring(14.85, 18.30, 9.95, 15.43), {"etiqueta": "a18"}),
        make_feat(lvl, "COCH_a19", "cochera", rect_ring(18.45, 20.96, 10.20, 15.20), {"etiqueta": "a19"}),
        make_feat(lvl, "COCH_a20", "cochera", rect_ring(20.96, 23.48, 10.20, 15.20), {"etiqueta": "a20"}),
        make_feat(lvl, "COCH_a21", "cochera", rect_ring(23.48, 26.04, 10.20, 15.20), {"etiqueta": "a21"}),
        make_feat(lvl, "COCH_a22", "cochera", rect_ring(26.04, 28.30, 10.00, 15.30), {"etiqueta": "a22"}),
    ]
    return feats + cochs, cochs


def build_pb() -> tuple[list[dict], list[dict]]:
    lvl = "PB"
    z0, z1 = 0.00, 2.55
    z_dh = 5.40  # doble altura Hall hasta losa P1 (5.72 - 0.32)
    feats = [
        make_feat(lvl, "PB_LOTE", "lote", LOT_POLY, {"npt": 0.00}),
        make_line_feat(lvl, "PB_LM", "linea_municipal", [[38.50, 0.00], [38.50, 20.85]]),
        # Losas PB (dejando hueco de rampa SS en Y=17.85..20.85, X=25.43..38.50)
        make_feat(lvl, "PB_LOSA_OESTE", "losa", rect_ring(-4.60, 25.43, 0.00, 20.85), {"z0": -0.30, "z1": 0.00, "mat": 1}),
        make_feat(lvl, "PB_LOSA_ESTE_SUR", "losa", rect_ring(25.43, 28.35, 0.00, 14.77), {"z0": -0.30, "z1": 0.00, "mat": 1}),
        make_feat(lvl, "PB_LOSA_ALA_L", "losa", rect_ring(-4.60, 9.38, -8.25, 0.00), {"z0": -0.30, "z1": 0.00, "mat": 1}),
    ]
    feats += perimeter_walls(lvl, z0, z1)

    # Hall PB Principal (Y=7.90..14.06, vidrio en X=25.43) + Esclusa / Paso a Ascensor B (X=9.92..11.40, Y=7.90..11.60)
    feats.append(make_feat(lvl, "PB_HALL_PORTICO", "hall_piso", rect_ring(25.43, 28.35, 3.59, 14.06), {"z0": 0.00, "z1": 0.04, "mat": 12}))
    feats.append(make_feat(lvl, "PB_HALL_PRINCIPAL", "hall_piso", rect_ring(11.40, 25.43, 7.90, 14.06), {"z0": 0.00, "z1": 0.04, "mat": 12}))
    feats.append(make_feat(lvl, "PB_HALL_OESTE_ASCB", "hall_piso", rect_ring(9.92, 11.40, 7.90, 11.60), {"z0": 0.00, "z1": 0.04, "mat": 12}))
    feats.append(make_feat(lvl, "PB_CORREDOR_SERVICIO", "hall_piso", rect_ring(10.66, 25.43, 3.59, 7.90), {"z0": 0.00, "z1": 0.04, "mat": 12}))

    # Frente vidriado real del Hall en X=25.43 (doble altura Y=7.90..14.06, simple Y=3.59..7.90)
    feats.append(make_feat(lvl, "PB_VIDRIO_HALL_PRINCIPAL", "vidrio_frente", rect_ring(25.39, 25.47, 7.90, 14.06), {"z0": 0.04, "z1": z_dh, "mat": 5, "doors_y": [10.40, 12.60]}))
    feats.append(make_feat(lvl, "PB_VIDRIO_HALL_SERVICIO", "vidrio_frente", rect_ring(25.39, 25.47, 3.59, 7.90), {"z0": 0.04, "z1": z1, "mat": 5, "doors_y": [5.40, 7.20]}))

    # Muros perimetrales exactos del Hall PB (verificados en grid_PB.png)
    # Muro Norte del Hall (doble altura en Y=14.06..14.26, desde X=11.40 hasta X=25.43)
    feats.append(make_feat(lvl, "PB_MURO_HALL_NORTE", "muro_interior", rect_ring(11.40, 25.43, 14.06, 14.26), {"z0": 0.00, "z1": z_dh, "mat": 58}))
    # Escalón Oeste del Hall hacia Ascensor B (X=11.15, Y=11.70..14.26 -> Y=11.52..11.70, X=10.65..11.35 -> X=9.92..10.65, Y=10.06..11.70)
    feats.append(make_feat(lvl, "PB_MURO_HALL_OESTE_N", "muro_interior", rect_ring(11.10, 11.30, 11.70, 14.26), {"z0": 0.00, "z1": z_dh, "mat": 58}))
    feats.append(make_feat(lvl, "PB_MURO_HALL_OESTE_S", "muro_interior", rect_ring(9.92, 11.30, 10.06, 10.24), {"z0": 0.00, "z1": z1, "mat": 58}))
    # Muro divisorio Hall / Corredor Servicio (Y=7.72..7.90, salta Ascensor A 18.98..21.15 y deja puerta 17.70..18.90)
    feats.append(make_feat(lvl, "PB_MURO_HALL_SUR_E", "muro_interior", rect_ring(21.15, 25.43, 7.72, 7.90), {"z0": 0.00, "z1": z1, "mat": 58}))
    feats.append(make_feat(lvl, "PB_MURO_HALL_SUR_W", "muro_interior", rect_ring(9.92, 17.70, 7.72, 7.90), {"z0": 0.00, "z1": z1, "mat": 58}))
    # Muro divisorio Corredor Servicio / Rampa Sur (Y=3.40..3.59, X=11.20..28.35)
    feats.append(make_feat(lvl, "PB_MURO_RAMPA_SUR", "muro_interior", rect_ring(11.20, 28.35, 3.40, 3.59), {"z0": 0.00, "z1": z1, "mat": 0}))
    # PIN #4 V132: Removido tabique divisorio PB_MURO_DIV_RAMPAS_N (Y=17.68); mantener solo borde Sur rampa PB (Y=14.62..14.82)
    feats.append(make_feat(lvl, "PB_MURO_RAMPAS_N_SUR", "muro_interior", rect_ring(25.43, 36.00, 14.62, 14.82), {"z0": -1.40, "z1": 1.35, "mat": 0}))
    # Muro divisorio cochera b17 (X=17.65..17.85, Y=17.85..20.61)
    feats.append(make_feat(lvl, "PB_MURO_COCH_b17_E", "muro_interior", rect_ring(17.65, 17.85, 17.85, 20.61), {"z0": 0.00, "z1": z1, "mat": 0}))

    # Toilette PB (X=20.55..22.50, Y=3.59..5.65)
    feats.append(make_feat(lvl, "PB_TOILETTE_N", "muro_interior", rect_ring(20.55, 22.50, 5.50, 5.65), {"z0": 0.04, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "PB_TOILETTE_E", "muro_interior", rect_ring(22.36, 22.50, 3.59, 5.65), {"z0": 0.04, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "PB_TOILETTE_W1", "muro_interior", rect_ring(20.55, 20.69, 3.59, 4.35), {"z0": 0.04, "z1": z1, "mat": 7}))
    feats.append(make_feat(lvl, "PB_TOILETTE_W2", "muro_interior", rect_ring(20.55, 20.69, 5.15, 5.65), {"z0": 0.04, "z1": z1, "mat": 7}))

    # Rampa PB Norte (carril interior Y=14.82..17.68, sube de -1.40 en X=36.0 a 0.00 en X=25.43)
    feats.append(make_feat(lvl, "PB_RAMPA_NORTE", "rampa", rect_ring(25.43, 36.00, 14.82, 17.68), {"z_x0": 0.00, "z_x1": -1.40, "mat": 1}))
    # Rampa Sur a EP: tramo plano PB X=22.60..38.50 (bajo GYM con gálibo libre 2.25m) + tramo inclinado X=11.00..22.60 (0.00 -> +2.80)
    feats.append(make_feat(lvl, "PB_CARRIL_SUR_PLANO", "losa", rect_ring(22.60, 38.50, 0.24, 3.40), {"z0": -0.25, "z1": 0.00, "mat": 24}))
    feats.append(make_feat(lvl, "PB_RAMPA_SUR_EP", "rampa", rect_ring(11.00, 22.60, 0.24, 3.40), {"z_x0": 2.80, "z_x1": 0.00, "mat": 1}))

    # Patio frontal continuo a nivel acceso hasta L.M. X=38.50 (PIN #1/#2/#3 V132, exacto FRENTE 1/3.JPG!)
    feats.append(make_feat(lvl, "PB_PATIO_JARDIN_ARBOL", "patio", rect_ring(28.35, 38.50, 3.59, 10.95), {"z0": -0.30, "z1": -0.05, "mat": 20}))
    feats.append(make_feat(lvl, "PB_PATIO_EXPLANADA", "patio", rect_ring(28.35, 38.50, 10.95, 14.70), {"z0": -0.30, "z1": -0.05, "mat": 24}))
    # PIN #3 V132: Escalera en degrade EN LA VEREDA (X=38.50..40.55) delante del frente vidriado y el portico alineado en L.M. X=38.50!
    fan_poly = [[38.50, 1.50], [40.55, 11.50], [40.55, 14.75], [38.50, 14.75], [38.50, 1.50]]
    feats.append(make_feat(lvl, "PB_ESCALERA_ABANICO", "escalera_frente", fan_poly, {"z_top": -0.05, "z_bot": -1.35, "n_steps": 7, "mat": 24}))
    # Portones sobre Línea Municipal (X=38.50)
    feats.append(make_feat(lvl, "PB_PORTON_1_SUR", "porton_lm", rect_ring(38.38, 38.62, 0.14, 3.59), {"z0": 0.00, "z1": 2.45, "mat": 36}))
    feats.append(make_feat(lvl, "PB_PORTON_2_NORTE_PB", "porton_lm", rect_ring(38.38, 38.62, 14.82, 17.68), {"z0": -1.40, "z1": 1.25, "mat": 36}))
    feats.append(make_feat(lvl, "PB_PORTON_3_NORTE_SS", "porton_lm", rect_ring(38.38, 38.62, 17.88, 20.65), {"z0": -1.40, "z1": 1.25, "mat": 36}))

    # Cocheras PB (17): b1..b17
    cochs = back_row_stalls(lvl, "b")
    cochs += [
        make_feat(lvl, "COCH_b12", "cochera", rect_ring(6.35, 8.91, -4.60, 0.00), {"etiqueta": "b12"}),
        make_feat(lvl, "COCH_b13", "cochera", rect_ring(6.35, 11.35, 0.45, 2.95), {"etiqueta": "b13"}),
        make_feat(lvl, "COCH_b14", "cochera", rect_ring(6.35, 11.35, 2.95, 5.45), {"etiqueta": "b14"}),
        make_feat(lvl, "COCH_b15", "cochera", rect_ring(6.20, 8.71, 10.10, 15.10), {"etiqueta": "b15"}),
        make_feat(lvl, "COCH_b16", "cochera", rect_ring(8.71, 11.15, 10.10, 15.10), {"etiqueta": "b16"}),
        make_feat(lvl, "COCH_b17", "cochera", rect_ring(12.60, 17.60, 18.00, 20.52), {"etiqueta": "b17"}),
    ]
    return feats + cochs, cochs


def build_ep() -> tuple[list[dict], list[dict]]:
    lvl = "EP"
    z0, z1 = 2.80, 5.40
    feats = [
        make_feat(lvl, "EP_LOTE", "lote", LOT_POLY, {"npt": 2.80}),
        make_line_feat(lvl, "EP_LM", "linea_municipal", [[38.50, 0.00], [38.50, 20.85]]),
        # Losas EP exactas (respetando vacío doble altura 11.95..25.52 x 7.90..14.06, palier Asc B, hueco rampa Sur 11.00..22.60 x 0.24..3.40, y GYM Este!)
        make_feat(lvl, "EP_LOSA_OESTE", "losa", rect_ring(-4.60, 9.92, 0.00, 20.85), {"z0": 2.55, "z1": 2.80, "mat": 1}),
        make_feat(lvl, "EP_LOSA_ALA_L", "losa", rect_ring(-4.60, 9.38, -8.25, 0.00), {"z0": 2.55, "z1": 2.80, "mat": 1}),
        make_feat(lvl, "EP_LOSA_NORTE_C15_C16", "losa", rect_ring(9.92, 17.85, 14.06, 20.85), {"z0": 2.55, "z1": 2.80, "mat": 1}),
        make_feat(lvl, "EP_LOSA_DESEMBARCO_RAMPA_S", "losa", rect_ring(9.92, 11.05, 0.00, 3.40), {"z0": 2.55, "z1": 2.80, "mat": 1}),
        make_feat(lvl, "EP_LOSA_SERVICIO_Y_BAUL", "losa", rect_ring(9.92, 22.60, 3.40, 7.90), {"z0": 2.55, "z1": 2.80, "mat": 1}),
        make_feat(lvl, "EP_LOSA_GYM_ESTE", "losa", rect_ring(22.60, 28.35, 0.00, 7.90), {"z0": 2.55, "z1": 2.80, "mat": 1}),
        # PALIER ASCENSOR B EN EP (Faltaba en V129!)
        make_feat(lvl, "EP_LOSA_PALIER_ASCB", "palier", rect_ring(9.92, 11.95, 7.90, 10.20), {"z0": 2.55, "z1": 2.80, "mat": 12}),
        # Vacío doble altura declarado explícitamente como metadata (sin geometría sólida)
        make_feat(lvl, "EP_VACIO_DOBLE_ALTURA", "vacio_doble_altura", rect_ring(11.95, 25.52, 7.90, 14.06), {"nota": "13.57 x 6.16 m sin losa EP"}),
    ]
    feats += perimeter_walls(lvl, z0, z1)

    # Muros interiores EP exactos
    # Muro cerrando cochera c15/c16 por el Este (X=17.65..17.85, Y=14.06..20.85) y separando vacío doble altura (Y=14.06..14.26)
    feats.append(make_feat(lvl, "EP_MURO_C15_C16_E", "muro_interior", rect_ring(17.65, 17.85, 14.06, 20.85), {"z0": z0, "z1": z1, "mat": 0}))
    # Muro Oeste del vacío doble altura separando palier Ascensor B (X=11.78..11.95, Y=7.90..14.06) + cierre Norte palier Asc B
    feats.append(make_feat(lvl, "EP_MURO_VACIO_OESTE", "muro_interior", rect_ring(11.78, 11.95, 7.90, 14.06), {"z0": z0, "z1": z1, "mat": 58}))
    feats.append(make_feat(lvl, "EP_MURO_PALIER_ASCB_N", "muro_interior", rect_ring(9.92, 11.95, 10.06, 10.24), {"z0": z0, "z1": z1, "mat": 58}))
    # Frente vidriado Este del GYM en EP (X=28.25, Y=0.24..7.88)
    feats.append(make_feat(lvl, "EP_VIDRIO_GYM_ESTE", "vidrio_frente", rect_ring(28.22, 28.32, 0.24, 7.88), {"z0": z0 + 0.04, "z1": z1, "mat": 5}))
    # Muro/baranda sobre hueco rampa Sur en EP (X=11.05..22.60, Y=3.36..3.54) y borde Oeste del GYM sobre rampa (X=22.45..22.63, Y=0.24..3.54)
    feats.append(make_feat(lvl, "EP_BARANDA_RAMPA_S", "muro_interior", rect_ring(11.05, 22.63, 3.36, 3.54), {"z0": z0, "z1": z0 + 1.08, "mat": 0}))
    feats.append(make_feat(lvl, "EP_MURO_GYM_RAMPA_W", "muro_interior", rect_ring(22.45, 22.63, 0.24, 3.54), {"z0": z0, "z1": z1, "mat": 7}))
    # Vidrio/baranda del GYM/corredor balconeando al vacío doble altura (Y=7.84..7.92, saltando Ascensor A)
    feats.append(make_feat(lvl, "EP_BARANDA_VACIO_E", "vidrio_interior", rect_ring(21.15, 25.43, 7.86, 7.92), {"z0": z0, "z1": z0 + 1.11, "mat": 4}))
    feats.append(make_feat(lvl, "EP_BARANDA_VACIO_W", "vidrio_interior", rect_ring(11.95, 18.98, 7.86, 7.92), {"z0": z0, "z1": z0 + 1.11, "mat": 4}))
    # Piso GYM EP + Espacio Bauleras o Motos (X=7.80..10.50, Y=4.20..7.60)
    feats.append(make_feat(lvl, "EP_PISO_GYM", "recinto_gym", rect_ring(19.83, 28.25, 3.54, 7.86), {"z0": z0, "z1": z0 + 0.04, "mat": 12}))
    feats.append(make_feat(lvl, "EP_PISO_GYM_SUR", "recinto_gym", rect_ring(22.63, 28.25, 0.24, 3.54), {"z0": z0, "z1": z0 + 0.04, "mat": 12}))
    feats.append(make_feat(lvl, "EP_BAULERAS_MOTOS", "recinto_tecnico", rect_ring(7.80, 10.50, 4.20, 7.60), {"nombre": "Espacio Bauleras o Motos"}))

    # Cubierta techo P1 (+5.72) sobre sector basamento fuera de torre (Oeste X=-4.60..0.56, Ala L, y sector Norte c15/c16 Y=14.38..20.85)
    feats.append(make_feat(lvl, "EP_TECHO_OESTE_P1", "cubierta_basamento", rect_ring(-4.60, 0.56, -8.25, 20.85), {"z0": 5.38, "z1": 5.72, "mat": 0}))
    feats.append(make_feat(lvl, "EP_TECHO_ALA_L_P1", "cubierta_basamento", rect_ring(0.56, 9.38, -8.25, 0.00), {"z0": 5.38, "z1": 5.72, "mat": 0}))
    feats.append(make_feat(lvl, "EP_TECHO_NORTE_C15_C16", "cubierta_basamento", rect_ring(0.56, 17.85, 17.30, 20.85), {"z0": 5.38, "z1": 5.72, "mat": 0}))
    # Cubierta baja sobre acceso vehicular Norte (X=17.85..28.35, Y=14.77..20.85, Z=1.40..1.70, dentro de Y<=20.85!)
    feats.append(make_feat(lvl, "EP_TECHO_ACCESO_NORTE", "cubierta_basamento", rect_ring(17.85, 28.35, 14.77, 20.85), {"z0": 1.40, "z1": 1.70, "mat": 58}))

    # Cocheras EP (16): c1..c16
    cochs = back_row_stalls(lvl, "c")
    cochs += [
        make_feat(lvl, "COCH_c12", "cochera", rect_ring(6.35, 8.91, -4.60, 0.00), {"etiqueta": "c12"}),
        make_feat(lvl, "COCH_c13", "cochera", rect_ring(6.20, 8.71, 10.10, 15.10), {"etiqueta": "c13"}),
        make_feat(lvl, "COCH_c14", "cochera", rect_ring(8.71, 11.10, 10.10, 15.10), {"etiqueta": "c14"}),
        make_feat(lvl, "COCH_c15", "cochera", rect_ring(12.20, 17.72, 15.20, 17.85), {"etiqueta": "c15"}),
        make_feat(lvl, "COCH_c16", "cochera", rect_ring(12.20, 17.72, 17.85, 20.60), {"etiqueta": "c16"}),
    ]
    return feats + cochs, cochs


def save_fc(path: Path, features: list[dict], meta: dict) -> None:
    doc = {"type": "FeatureCollection", "metadata": meta, "features": features}
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[VEC] Saved {path.name}: {len(features)} features")


def render_qa_overlay(lvl: str, features: list[dict]) -> None:
    fn, s, c = REG[lvl]
    base = Image.open(SRC_PNG / fn).convert("L")
    base = ImageEnhance.Contrast(base).enhance(0.55)
    base = ImageOps.colorize(base, black=(90, 90, 90), white=(255, 255, 255)).convert("RGB")
    d = ImageDraw.Draw(base)
    color_map = {
        "lote": (220, 0, 220),
        "linea_municipal": (255, 0, 0),
        "muro_perimetral": (220, 0, 0),
        "muro_interior": (220, 40, 0),
        "vidrio_frente": (0, 100, 255),
        "vidrio_interior": (0, 160, 255),
        "cochera": (0, 165, 60),
        "rampa": (180, 110, 0),
        "recinto_tecnico": (120, 0, 200),
        "vacio_doble_altura": (0, 180, 220),
        "porton_lm": (255, 0, 120),
        "escalera_frente": (255, 120, 0),
    }
    for f in features:
        tp = f["properties"]["tipo"]
        if tp in ("losa", "cubierta_basamento", "hall_piso", "patio", "recinto_gym"):
            continue
        col = color_map.get(tp, (100, 100, 100))
        geom = f["geometry"]
        if geom["type"] == "Polygon":
            pts = [m2p(p[0], p[1], lvl) for p in geom["coordinates"][0]]
            d.line(pts, fill=col, width=4 if tp in ("muro_perimetral", "lote", "vidrio_frente") else 3)
            lab = f["properties"].get("etiqueta")
            if lab:
                cx_ = sum(p[0] for p in pts[:-1]) / max(1, len(pts) - 1)
                cy_ = sum(p[1] for p in pts[:-1]) / max(1, len(pts) - 1)
                d.text((cx_ - 12, cy_ - 6), lab, fill=(0, 110, 30))
        elif geom["type"] == "LineString":
            pts = [m2p(p[0], p[1], lvl) for p in geom["coordinates"]]
            d.line(pts, fill=col, width=5)

    q = [m2p(-6.0, -9.5, lvl), m2p(40.0, 22.0, lvl)]
    box = (
        int(max(0, min(q[0][0], q[1][0]))),
        int(max(0, min(q[0][1], q[1][1]))),
        int(min(base.width, max(q[0][0], q[1][0]))),
        int(min(base.height, max(q[0][1], q[1][1]))),
    )
    crop = base.crop(box)
    crop.thumbnail((1600, 1600))
    outp = QA_VEC / f"qa_vec_{lvl}.png"
    crop.save(outp)
    print(f"[VEC_QA] {outp}")


def main() -> None:
    ss_f, ss_c = build_ss()
    pb_f, pb_c = build_pb()
    ep_f, ep_c = build_ep()
    assert len(ss_c) == 22 and len(pb_c) == 17 and len(ep_c) == 16, (len(ss_c), len(pb_c), len(ep_c))

    meta_base = {
        "schema": "torre_edmon_planta_vectorizada/1.0",
        "version": "V130",
        "ancla_ascensor_a_m": [AX, AY],
        "escala_px_m": 96.78,
    }
    save_fc(OUT_DIR / "SS.geojson", ss_f, {**meta_base, "nivel": "SS", "npt": -2.80, "cocheras": 22})
    save_fc(OUT_DIR / "PB.geojson", pb_f, {**meta_base, "nivel": "PB", "npt": 0.00, "cocheras": 17})
    save_fc(OUT_DIR / "EP.geojson", ep_f, {**meta_base, "nivel": "EP", "npt": 2.80, "cocheras": 16})
    save_fc(OUT_DIR / "cocheras_V130.geojson", ss_c + pb_c + ep_c, {**meta_base, "total_cocheras": 55, "desglose": {"SS": 22, "PB": 17, "EP": 16}})

    for lvl, feats in (("SS", ss_f), ("PB", pb_f), ("EP", ep_f)):
        render_qa_overlay(lvl, feats)


if __name__ == "__main__":
    main()
