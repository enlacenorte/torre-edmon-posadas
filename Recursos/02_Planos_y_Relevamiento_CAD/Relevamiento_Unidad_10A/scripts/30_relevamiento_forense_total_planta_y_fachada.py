# -*- coding: utf-8 -*-
"""
30_relevamiento_forense_total_planta_y_fachada.py
Extrae la verdad geométrica 100% completa desde:
1. kury_clean.dxf:
   - Planta Tipo completa (Unidad A + Unidad B + Parte de Servicio: Lavaderos A/B, Palieres Privados A/B,
     Palier Técnico/Servicio, Caja de Escalera Presurizada, Ascensor 1, Ascensor 2, Plenos, Balcón Técnico).
   - Planta Baja, Subsuelo, Entrepiso y Cortes/Fachadas (todos los bloques grandes *U... en kury_clean.dxf):
     Escalera de entrada (ESC. ENTRADA), rampas peatonales (10%), rampa vehicular a PB/EP (6%),
     rampa vehicular a Subsuelo (-1.40 / -2.50, 15-16%), Hall de acceso, Foyer, Árbol Patrimonial,
     Calle Beato Roque González (lateral) y Pasaje continuación Calle Rocha (frente al río).
2. Costa Posadas-Modelo 3D.skp:
   - Coordenadas exactas (X, Y, Z) y (U, V, Z) de las 6 escenas guardadas (Escena0..Escena5) por el estudio.
   - Coordenadas exactas del Anfiteatro Manuel Antonio Ramírez (2 ANFITEATRO), Calle Beato Roque González,
     Pasaje continuación Calle Rocha, Escalera de acceso, Rampas vehiculares y Torre.
"""
import os
import sys
import json
import math
import pathlib
import ezdxf
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos")
DXF_PATH = ROOT / "02_Planos_y_Relevamiento_CAD" / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf"
OUT_JSON = ROOT / "02_Planos_y_Relevamiento_CAD" / "relevamiento_forense_total_planta_y_fachada.json"

doc = ezdxf.readfile(str(DXF_PATH))
msp = doc.modelspace()

def poly_metrics(e):
    try:
        pts = [(p[0], p[1]) for p in e.get_points("xy")]
    except Exception:
        return None
    if len(pts) < 3:
        return None
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    area = 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
    return {
        "layer": e.dxf.layer,
        "xmin": round(float(x.min()), 3),
        "xmax": round(float(x.max()), 3),
        "ymin": round(float(y.min()), 3),
        "ymax": round(float(y.max()), 3),
        "w": round(float(x.max() - x.min()), 3),
        "h": round(float(y.max() - y.min()), 3),
        "cx": round(float(x.mean()), 2),
        "cy": round(float(y.mean()), 2),
        "area": round(float(area), 2),
    }

polys_3900 = []
polys_7800 = []
for e in msp.query("LWPOLYLINE"):
    m = poly_metrics(e)
    if not m or m["area"] < 0.4:
        continue
    if 3895 <= m["cx"] <= 3945 and 335 <= m["cy"] <= 368:
        polys_3900.append(m)
    elif 7810 <= m["cx"] <= 7860 and 670 <= m["cy"] <= 702:
        polys_7800.append(m)

print(f"Polys in 3900 cluster: {len(polys_3900)}, in 7800 cluster: {len(polys_7800)}")
for p in sorted(polys_3900, key=lambda z: (z["layer"], z["cx"], z["cy"])):
    if "PISO" in p["layer"].upper() or "CIELO" in p["layer"].upper() or p["area"] > 1.2:
        print(f"  3900 [{p['layer']:22s}] X=[{p['xmin']:7.2f}..{p['xmax']:7.2f}] Y=[{p['ymin']:6.2f}..{p['ymax']:6.2f}] | W={p['w']:6.3f} x H={p['h']:6.3f} | Area={p['area']:6.2f} m2")

print("\nPolys in 7800 cluster (c-PISOS / C-CIELORRASO):")
for p in sorted(polys_7800, key=lambda z: (z["layer"], z["cx"], z["cy"])):
    if "PISO" in p["layer"].upper() or "CIELO" in p["layer"].upper() or p["area"] > 1.2:
        print(f"  7800 [{p['layer']:22s}] X=[{p['xmin']:7.2f}..{p['xmax']:7.2f}] Y=[{p['ymin']:6.2f}..{p['ymax']:6.2f}] | W={p['w']:6.3f} x H={p['h']:6.3f} | Area={p['area']:6.2f} m2")

# Check inserts in 3900 and 7800
inserts_3900 = []
inserts_7800 = []
all_model_inserts = []
for e in msp.query("INSERT"):
    ix, iy = float(e.dxf.insert.x), float(e.dxf.insert.y)
    item = {"name": e.dxf.name, "layer": e.dxf.layer, "x": round(ix, 2), "y": round(iy, 2)}
    all_model_inserts.append(item)
    if 3895 <= ix <= 3945 and 335 <= iy <= 368:
        inserts_3900.append(item)
    elif 7810 <= ix <= 7860 and 670 <= iy <= 702:
        inserts_7800.append(item)

print(f"\nInserts in 3900: {len(inserts_3900)}, in 7800: {len(inserts_7800)}")

# Inspect major blocks in doc.blocks
major_blocks = {}
print("\nMajor blocks in DXF:")
for b in doc.blocks:
    if b.name.startswith("*Model") or b.name.startswith("*Paper"):
        continue
    ents = list(b)
    if len(ents) >= 30:
        txts = []
        dims = []
        b_polys = []
        for e in ents:
            if e.dxftype() in ("TEXT", "MTEXT"):
                t = e.dxf.text if e.dxftype() == "TEXT" else e.text
                ins = e.dxf.insert
                txts.append({"text": t.strip(), "x": round(float(ins.x), 2), "y": round(float(ins.y), 2), "layer": e.dxf.layer})
            elif e.dxftype() == "DIMENSION":
                try:
                    val = round(float(e.get_measurement()), 3)
                    dp = e.dxf.defpoint
                    dims.append({"val": val, "text": e.dxf.text, "x": round(float(dp.x), 2), "y": round(float(dp.y), 2), "layer": e.dxf.layer})
                except Exception:
                    pass
            elif e.dxftype() == "LWPOLYLINE":
                pm = poly_metrics(e)
                if pm and pm["area"] >= 1.0:
                    b_polys.append(pm)
        if txts or dims or len(ents) > 100:
            major_blocks[b.name] = {"ents_count": len(ents), "texts": txts, "dims": dims, "polys": b_polys}
            sample_t = [x["text"] for x in txts[:8]]
            sample_d = [x["val"] for x in dims[:10]]
            print(f"  Block {b.name:18s}: {len(ents):5d} ents | {len(txts):3d} txts {sample_t} | {len(dims):3d} dims {sample_d}")

# Also check dimensions in modelspace
dims_3900 = []
dims_7800 = []
for e in msp.query("DIMENSION"):
    try:
        val = round(float(e.get_measurement()), 3)
        dp = e.dxf.defpoint
        item = {"val": val, "text": e.dxf.text, "x": round(float(dp.x), 2), "y": round(float(dp.y), 2), "layer": e.dxf.layer}
        if 3890 <= dp.x <= 3950:
            dims_3900.append(item)
        elif 7800 <= dp.x <= 7865:
            dims_7800.append(item)
    except Exception:
        pass
print(f"\nModelspace dims in 3900: {len(dims_3900)}, in 7800: {len(dims_7800)}")
for d in sorted(dims_3900, key=lambda z: (z["x"], z["y"])):
    print(f"  Dim 3900 ({d['x']:7.2f}, {d['y']:6.2f}) [{d['layer']}]: {d['val']} m (txt='{d['text']}')")
for d in sorted(dims_7800, key=lambda z: (z["x"], z["y"])):
    print(f"  Dim 7800 ({d['x']:7.2f}, {d['y']:6.2f}) [{d['layer']}]: {d['val']} m (txt='{d['text']}')")

# 3. Convert the 6 SketchUp scenes to (U, V, Z) and inspect where they look!
UX, UY, U0, V0 = 0.99053, -0.13729, -42.873, -73.808
VX, VY = -UY, UX

def w_to_uvz(pt):
    x, y, z = pt
    u = (x * UX + y * UY) - U0
    v = (x * VX + y * VY) - V0
    return (round(float(u), 2), round(float(v), 2), round(float(z), 2))

skp_scenes = [
    ("Escena0", (67.895, -10.319, 68.025), (-39.675, -56.067, 36.298)),
    ("Escena1", (-57.105, -43.108, 73.890), (0.516, -83.506, 32.515)),
    ("Escena2", (-58.985, -39.998, 81.046), (-7.560, -73.328, 27.114)),
    ("Escena3", (-9.606, -43.949, 78.348), (-65.693, -77.471, 29.413)),
    ("Escena4", (-9.566, -42.134, 83.244), (-60.420, -72.200, 26.905)),
    ("Escena5", (-71.719, -50.568, 76.176), (37.003, -77.140, 29.871)),
]
print("\nSketchUp Saved Scenes in (U, V, Z):")
skp_scenes_uvz = []
for name, eye_w, tgt_w in skp_scenes:
    e_uvz = w_to_uvz(eye_w)
    t_uvz = w_to_uvz(tgt_w)
    print(f"  {name}: eye_UVZ={e_uvz} -> target_UVZ={t_uvz}")
    skp_scenes_uvz.append({"name": name, "eye_w": eye_w, "target_w": tgt_w, "eye_uvz": e_uvz, "target_uvz": t_uvz})

OUT_JSON.write_text(json.dumps({
    "polys_3900": polys_3900,
    "polys_7800": polys_7800,
    "inserts_3900": inserts_3900,
    "inserts_7800": inserts_7800,
    "dims_3900": dims_3900,
    "dims_7800": dims_7800,
    "major_blocks": major_blocks,
    "skp_scenes_uvz": skp_scenes_uvz,
}, ensure_ascii=False, indent=2), encoding="utf-8")
print("\nSaved complete forensic JSON:", OUT_JSON)
