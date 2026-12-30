#!/usr/bin/env python3
"""
extraer_logo_edmon.py — Vectoriza el logo oficial de Torre Edmón desde la imagen maestra
de alta resolución (Torre Edmon 1.jfif, 1984x2146) hacia contornos 2D limpios con huecos
(outer CCW, holes CW) listos para extrusión 3D en Three.js (ExtrudeGeometry).

Genera:
  - visor_maestro_edmon/visor/v136/logo_torre_edmon_data.js
  - (opcional) --preview <ruta.png> para inspección visual superpuesta
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import Polygon
from shapely.validation import make_valid

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
IMG_SRC = ROOT / r"Recursos\01_Identidad_y_Branding\Logos_Torre_Edmon\Torre Edmon 1.jfif"
OUT_JS = ROOT / r"visor_maestro_edmon\visor\v136\logo_torre_edmon_data.js"


def extract_mask(img_bgr: np.ndarray) -> np.ndarray:
    """Segmenta el logo dorado/bronce sobre fondo blanco puro sin cerrar hendiduras finas."""
    diff_white = np.linalg.norm(255.0 - img_bgr.astype(np.float32), axis=2)
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1].astype(np.float32)

    # Umbral nítido que preserva los reflejos dorados claros sin unir serifas ni ranuras entre columnas
    mask = ((diff_white > 32.0) | ((diff_white > 18.0) & (sat > 20.0))).astype(np.uint8) * 255

    # Rellenar únicamente micro-pinholes internos (< 30 px²) por brillos especulares sin dilatar hacia afuera
    inv = cv2.bitwise_not(mask)
    n_h, lbl_h, stats_h, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    for i in range(1, n_h):
        if stats_h[i, cv2.CC_STAT_AREA] < 30:
            mask[lbl_h == i] = 255

    # Eliminar motas diminutas aisladas (< 35 px²)
    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    clean = np.zeros_like(mask)
    for i in range(1, n_labels):
        if stats[i, cv2.CC_STAT_AREA] >= 35:
            clean[labels == i] = 255
    return clean


def mask_to_polygons(mask: np.ndarray, simplify_px: float, min_area_px: float, min_hole_px: float) -> list[Polygon]:
    """Convierte máscara binaria a polígonos Shapely válidos con huecos limpios."""
    pad = 8
    padded = cv2.copyMakeBorder(mask, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    contours, hierarchy = cv2.findContours(padded, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hierarchy is None:
        return []
    hierarchy = hierarchy[0]

    polys: list[Polygon] = []
    for idx, h in enumerate(hierarchy):
        if h[3] != -1:
            continue
        cnt = contours[idx].reshape(-1, 2).astype(np.float64) - pad
        if len(cnt) < 3:
            continue
        holes = []
        child = h[2]
        while child != -1:
            hcnt = contours[child].reshape(-1, 2).astype(np.float64) - pad
            if len(hcnt) >= 3 and cv2.contourArea(contours[child]) >= min_hole_px:
                holes.append(hcnt)
            child = hierarchy[child][0]

        poly = Polygon(cnt, holes)
        if not poly.is_valid:
            poly = make_valid(poly)

        geoms = list(poly.geoms) if hasattr(poly, "geoms") else [poly]
        for g in geoms:
            if not isinstance(g, Polygon) or g.area < min_area_px:
                continue
            gs = g.simplify(simplify_px, preserve_topology=True)
            if not gs.is_valid:
                gs = make_valid(gs)
            sub_geoms = list(gs.geoms) if hasattr(gs, "geoms") else [gs]
            for sg in sub_geoms:
                if isinstance(sg, Polygon) and sg.area >= min_area_px:
                    polys.append(sg)
    return polys


def orient_ring(coords: list[tuple[float, float]], ccw: bool) -> list[list[float]]:
    """Devuelve anillo sin duplicar el punto final, orientado CCW (outer) o CW (hole) en coords matemáticas."""
    pts = list(coords[:-1])
    if len(pts) < 3:
        return []
    # Área con signo (shoelace)
    area2 = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area2 += x0 * y1 - x1 * y0
    is_ccw = area2 > 0
    if is_ccw != ccw:
        pts.reverse()
    return [[round(x, 4), round(y, 4)] for x, y in pts]


def poly_to_normalized(
    polys: list[Polygon],
    cx: float,
    cy: float,
    scale: float,
    min_hole_area_norm: float = 1e-6,
) -> list[dict]:
    """Normaliza coordenadas imagen (col derecha, row abajo) -> plano 3D local (x derecha, y arriba, altura total = 1.0)."""
    out = []
    for p in polys:
        ext_pts = [((x - cx) * scale, (cy - y) * scale) for x, y in p.exterior.coords]
        ext = orient_ring(ext_pts, ccw=True)
        if len(ext) < 3:
            continue
        holes_out = []
        for interior in p.interiors:
            if Polygon(interior).area * (scale * scale) < min_hole_area_norm:
                continue
            h_pts = [((x - cx) * scale, (cy - y) * scale) for x, y in interior.coords]
            hr = orient_ring(h_pts, ccw=False)
            if len(hr) >= 3:
                holes_out.append(hr)
        item = {"o": ext}
        if holes_out:
            item["h"] = holes_out
        out.append(item)
    return out


def render_preview(img_bgr: np.ndarray, mask: np.ndarray, mono_polys: list[Polygon], word_polys: list[Polygon], out_png: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPoly

    fig, axes = plt.subplots(1, 2, figsize=(12, 6.5), dpi=160)
    axes[0].imshow(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    axes[0].set_title("Original (Torre Edmon 1.jfif)")
    axes[0].axis("off")

    axes[1].set_facecolor("#eee5d5")  # M_IvoryPlaster background preview
    for polys, color in [(mono_polys, "#cfa068"), (word_polys, "#b8824c")]:
        for p in polys:
            axes[1].add_patch(MplPoly(np.array(p.exterior.coords), closed=True, facecolor=color, edgecolor="#4a2e12", linewidth=0.6))
            for h in p.interiors:
                axes[1].add_patch(MplPoly(np.array(h.coords), closed=True, facecolor="#eee5d5", edgecolor="#4a2e12", linewidth=0.5))
    h_img, w_img = img_bgr.shape[:2]
    axes[1].set_xlim(-20, w_img + 20)
    axes[1].set_ylim(h_img + 20, -20)
    axes[1].set_aspect("equal")
    axes[1].set_title(f"Vector 3D ({len(mono_polys)} isotipo + {len(word_polys)} texto)")
    axes[1].axis("off")
    plt.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_png, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--simplify-mono", type=float, default=2.2, help="Tolerancia Douglas-Peucker (px) para isotipo")
    ap.add_argument("--simplify-word", type=float, default=1.4, help="Tolerancia Douglas-Peucker (px) para texto")
    ap.add_argument("--preview", type=Path, default=None, help="Guardar PNG comparativo")
    args = ap.parse_args()

    img = cv2.imread(str(IMG_SRC))
    if img is None:
        raise FileNotFoundError(f"No se encontró la imagen del logo: {IMG_SRC}")

    mask = extract_mask(img)
    rows = np.where(mask.sum(axis=1) > 0)[0]
    cols = np.where(mask.sum(axis=0) > 0)[0]
    x0, x1 = int(cols[0]), int(cols[-1])
    y0, y1 = int(rows[0]), int(rows[-1])
    w_full = x1 - x0
    h_full = y1 - y0
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    scale = 1.0 / h_full  # altura total normalizada = 1.0

    # Separar isotipo (arriba) y texto TORRE EDMON (abajo) por el hueco horizontal real
    row_sums = mask.sum(axis=1)
    gap = [y for y in range(int(y0 + h_full * 0.72), int(y0 + h_full * 0.90)) if row_sums[y] == 0]
    split_y = gap[len(gap) // 2] if gap else int(y0 + h_full * 0.84)

    mask_mono = mask.copy()
    mask_mono[split_y:, :] = 0
    mask_word = mask.copy()
    mask_word[:split_y, :] = 0

    mono_polys = mask_to_polygons(mask_mono, simplify_px=args.simplify_mono, min_area_px=120.0, min_hole_px=60.0)
    word_polys = mask_to_polygons(mask_word, simplify_px=args.simplify_word, min_area_px=80.0, min_hole_px=40.0)

    mono_norm = poly_to_normalized(mono_polys, cx, cy, scale)
    word_norm = poly_to_normalized(word_polys, cx, cy, scale)

    n_pts_mono = sum(len(p["o"]) + sum(len(h) for h in p.get("h", [])) for p in mono_norm)
    n_pts_word = sum(len(p["o"]) + sum(len(h) for h in p.get("h", [])) for p in word_norm)
    n_holes_mono = sum(len(p.get("h", [])) for p in mono_norm)
    n_holes_word = sum(len(p.get("h", [])) for p in word_norm)

    payload = {
        "source": "Recursos/01_Identidad_y_Branding/Logos_Torre_Edmon/Torre Edmon 1.jfif",
        "aspect": round(w_full / h_full, 5),
        "monogram": mono_norm,
        "wordmark": word_norm,
    }

    js_text = (
        "// Generado automáticamente por tools/extraer_logo_edmon.py desde el logo oficial Torre Edmon 1.jfif\n"
        "// Coordenadas normalizadas centradas en (0, 0) con altura total = 1.0 (outer CCW, holes CW).\n"
        f"export const LOGO_TORRE_EDMON_DATA = {json.dumps(payload, separators=(',', ':'))};\n"
    )
    OUT_JS.write_text(js_text, encoding="utf-8")

    if args.preview:
        render_preview(img, mask, mono_polys, word_polys, args.preview)

    print(json.dumps({
        "bbox": [x0, y0, x1, y1],
        "aspect": payload["aspect"],
        "split_y": split_y,
        "monogram": {"shapes": len(mono_norm), "holes": n_holes_mono, "points": n_pts_mono},
        "wordmark": {"shapes": len(word_norm), "holes": n_holes_word, "points": n_pts_word},
        "js_bytes": len(js_text.encode("utf-8")),
        "out_js": str(OUT_JS),
    }, indent=2))


if __name__ == "__main__":
    main()
