# -*- coding: utf-8 -*-
"""
27_sonda_verdad_cad_skp_4_errores.py
Extrae la verdad geométrica exacta en 'Costa Posadas-Modelo 3D.skp' y 'kury_clean.dxf'
sobre los 4 errores denunciados por el usuario:
1. Frente lineal entre medianeras vs. falsa ochava: posición de 'BLOQUES ENTORNO' a ambos lados del lote.
2. Altura real de la barranca: cota Z de Planta Baja (Z_PB) vs. cota Z de '4 COSTANERA' y '2 ANFITEATRO' y '1 TOPOGRAFIA'.
3. Posición exacta del agua de la piscina (G20 en G234) vs. los 2 conductos negros (RootG229/G230).
4. Ventanal lateral del living en la pared Oeste/Noroeste del Depto. 10 A en el piso tipo de SKP y en kury_clean.dxf.
"""
import os
import sys
import json
import pathlib
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
SKP_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios" / "sketchup_importer"
os.add_dll_directory(str(SKP_DIR))
sys.path.insert(0, str(SKP_DIR))
import sketchup

SKP_PATH = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelo_Maestro_Blender" / "Costa Posadas-Modelo 3D.skp"
UX, UY, U0, V0 = 0.99053, -0.13729, -42.873, -73.808
VX, VY = -UY, UX

def to_uvz(pts):
    u = (pts[:, 0] * UX + pts[:, 1] * UY) - U0
    v = (pts[:, 0] * VX + pts[:, 1] * VY) - V0
    z = pts[:, 2]
    return np.column_stack([u, v, z])

model = sketchup.Model.from_file(str(SKP_PATH))
comp_defs = {c.name: c for c in model.component_definitions}
root_groups = list(model.entities.groups)
root_instances = list(model.entities.instances)

def get_pts_uvz(entities, parent_mat, max_depth=4):
    pts = []
    for f in entities.faces:
        vs, _, _ = f.tessfaces
        if vs:
            arr = np.array(vs, dtype=np.float64)
            w = (parent_mat @ np.hstack([arr, np.ones((len(arr), 1))]).T).T[:, :3]
            pts.append(to_uvz(w))
    if max_depth > 0:
        for g in entities.groups:
            gmat = parent_mat @ np.array(g.transform, dtype=np.float64)
            pts.extend(get_pts_uvz(g.entities, gmat, max_depth - 1))
        for ins in entities.instances:
            imat = parent_mat @ np.array(ins.transform, dtype=np.float64)
            cname = ins.definition.name if ins.definition else ""
            cdef = comp_defs.get(cname) or comp_defs.get(cname[:-6] if cname.lower().endswith("_proxy") else cname)
            if cdef is not None:
                pts.extend(get_pts_uvz(cdef.entities, imat, max_depth - 1))
    return pts

out = {"capas_entorno": {}, "bloques_vecinos": [], "piscina_vs_conductos": {}, "piso_tipo_ventanas_oeste": []}

for idx, g in enumerate(root_groups):
    lay = g.layer.name if g.layer else "0"
    if lay in ("1 TOPOGRAFIA", "2 ANFITEATRO", "4 COSTANERA", "BLOQUES ENTORNO", "ENTORNO GENERAL") or idx in (229, 230):
        pts_list = get_pts_uvz(g.entities, np.array(g.transform, dtype=np.float64), max_depth=3)
        if not pts_list:
            continue
        arr = np.vstack(pts_list)
        bbox = {
            "idx": idx, "layer": lay,
            "u_min": round(float(arr[:, 0].min()), 2), "u_max": round(float(arr[:, 0].max()), 2),
            "v_min": round(float(arr[:, 1].min()), 2), "v_max": round(float(arr[:, 1].max()), 2),
            "z_min": round(float(arr[:, 2].min()), 2), "z_max": round(float(arr[:, 2].max()), 2),
        }
        if idx in (229, 230):
            out["piscina_vs_conductos"][f"Conducto_G{idx}"] = bbox
        elif lay == "BLOQUES ENTORNO":
            out["bloques_vecinos"].append(bbox)
        else:
            out["capas_entorno"].setdefault(lay, []).append(bbox)

# Piscina G20 dentro de G234
g234 = root_groups[234]
g234_mat = np.array(g234.transform, dtype=np.float64)
for sidx, sg in enumerate(g234.entities.groups):
    pts_sg = get_pts_uvz(sg.entities, g234_mat @ np.array(sg.transform, dtype=np.float64), max_depth=3)
    if not pts_sg:
        continue
    arr = np.vstack(pts_sg)
    if sidx in (19, 20, 21) or (arr[:, 1].max() > 13.8 and arr[:, 2].max() < 63.0):
        out["piscina_vs_conductos"][f"G234_sub{sidx}"] = {
            "u_min": round(float(arr[:, 0].min()), 2), "u_max": round(float(arr[:, 0].max()), 2),
            "v_min": round(float(arr[:, 1].min()), 2), "v_max": round(float(arr[:, 1].max()), 2),
            "z_min": round(float(arr[:, 2].min()), 2), "z_max": round(float(arr[:, 2].max()), 2),
        }

# Ventanas en pared lateral Oeste (U cerca de 0.0..1.5 m) en planta tipo (root_instances[20])
if len(root_instances) > 20:
    ins = root_instances[20]
    imat = np.array(ins.transform, dtype=np.float64)
    for f in ins.definition.entities.faces:
        mname = f.material.name if f.material else "Default"
        vs, _, _ = f.tessfaces
        if vs:
            arr = to_uvz((imat @ np.hstack([np.array(vs), np.ones((len(vs), 1))]).T).T[:, :3])
            if arr[:, 0].min() < 1.2 and ("glass" in mname.lower() or "translucent" in mname.lower()):
                out["piso_tipo_ventanas_oeste"].append({
                    "mat": mname,
                    "u": [round(float(arr[:, 0].min()), 2), round(float(arr[:, 0].max()), 2)],
                    "v": [round(float(arr[:, 1].min()), 2), round(float(arr[:, 1].max()), 2)],
                    "z": [round(float(arr[:, 2].min()), 2), round(float(arr[:, 2].max()), 2)],
                })

out_p = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d" / "verdad_cad_skp_4_errores.json"
out_p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False)[:3500])
