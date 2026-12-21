#!/usr/bin/env python3
"""
116_construir_maestro_15capas.py — Exportador Maestro Torre Edmon (15 Capas GLB Independientes)
-----------------------------------------------------------------------------------------------
Genera 15 capas GLB modulares en C:\Proyecto Antigravity Edmon\visor_maestro_edmon\assets\:
  Bloque A (Edificio):
    01_estructura_losas.glb
    02_paredes_exteriores_carpinterias.glb
    03_tabiques_interiores_p10.glb      (71 muros HSV + 24 puertas/dinteles con snap exacto)
    04_ambientes_p10.glb                (30 recintos Unidad A/B + comunes)
    05_nucleos_y_escalera.glb           (4 nucleos huecos + escalera 0.26x0.17x18 real)
    06_terraza_p14.glb                  (pileta 3.50x9.00, cubierta curva +50.13, banos 2 cub.)
    07_gym_p14_equipamiento.glb         (equipamiento completo Gym P14)
    08_basamento_55_cocheras.glb        (55 cocheras en huella L + rampas)
  Bloque B (Entorno Real anclado al Lindero Sur en azimut real 6.85 deg NNE):
    09_entorno_terreno_barranca.glb
    10_entorno_costanera.glb
    11_entorno_anfiteatro.glb
    12_entorno_parque_paraguayo.glb
    13_entorno_edificaciones_vecinas.glb
    14_entorno_vegetacion.glb           (650 arboles OSM + barranca + Arbol Patrimonial)
    15_entorno_rio_paraguay_puente.glb  (Rio Parana + costa Paraguay + Puente 134.71 deg SE)
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
MAESTRO = ROOT / "visor_maestro_edmon"
ASSETS = MAESTRO / "assets"
QA_DIR = MAESTRO / "capturas_qa"
GEOM_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V109.json"
MUROS_GJ = MAESTRO / r"canon\muros_v110_espesor_real.geojson"
PUERTAS_GJ = MAESTRO / r"canon\puertas_v111_snapped.geojson"
ANCHOR_JSON = MAESTRO / r"canon\osm_anchor_v111.json"
AMBIENTES_GJ = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\A_INTERIORES\P01_P13_PLANTA_TIPO\ambientes.geojson")
COCHERAS_GJ = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\A_INTERIORES\SS_PB_EP_BASAMENTO\cocheras_y_recintos_SS_PB_EP.geojson")
OSM_WGS84 = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\B_ENTORNO\B5_osm_entorno_wgs84.geojson")
OSM_RAW = ROOT / r"_ground\relevamiento_v100\osm_topografia_450m.json"
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_maestro_15capas.blend"

ASSETS.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

LAT0, LON0 = -27.35351, -55.8940528
M_LAT, M_LON = 110809.1068, 98942.6354
AZ_RAD = math.radians(6.85)
ANCHOR = json.loads(ANCHOR_JSON.read_text(encoding="utf-8"))
DX_ANC, DY_ANC = float(ANCHOR["dx_anchor_m"]), float(ANCHOR["dy_anchor_m"])


def ll2xy(lon: float, lat: float) -> tuple[float, float]:
    dE = (lon - LON0) * M_LON
    dN = (lat - LAT0) * M_LAT
    x = dE * math.cos(AZ_RAD) - dN * math.sin(AZ_RAD) + 14.455 + DX_ANC
    y = dE * math.sin(AZ_RAD) + dN * math.cos(AZ_RAD) + 8.65 + DY_ANC
    return x, y


def terrain_z(tx: float, ty: float) -> float:
    if ty <= 18.0:
        return -1.35
    if ty >= 118.0:
        return -18.20
    if ty >= 82.0:
        t = (ty - 82.0) / (118.0 - 82.0)
        return -16.00 * (1.0 - t) + (-18.20) * t
    t = (ty - 18.0) / (82.0 - 18.0)
    s = t * t * (3.0 - 2.0 * t)
    return -1.35 * (1.0 - s) + (-16.00) * s


def s2l(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(h: str, a: float = 1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (s2l(r), s2l(g), s2l(b), a)


def make_mat(name: str, hex_c: str, metallic: float = 0.0, roughness: float = 0.55, alpha: float = 1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(hex_c, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 0.99 and hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m


def _set_m(verts, idx: int):
    seen = set()
    for v in verts:
        for f in v.link_faces:
            if f not in seen:
                seen.add(f)
                f.material_index = idx


def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
        return
    m = Matrix.Translation(((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    _set_m(ret["verts"], mat_idx)


def add_cyl(bm, x, y, z0, z1, r, segs=14, mat_idx=0):
    h = abs(z1 - z0)
    if h < 1e-4:
        return
    m = Matrix.Translation((x, y, (z0 + z1) * 0.5))
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h, matrix=m)
    _set_m(ret["verts"], mat_idx)


def add_poly(bm, pts_xy: list[tuple[float, float]], z0: float, z1: float, mat_idx: int = 0):
    if len(pts_xy) < 3:
        return
    verts = [bm.verts.new((float(x), float(y), z0)) for x, y in pts_xy]
    try:
        f = bm.faces.new(verts)
    except ValueError:
        return
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    ret = bmesh.ops.extrude_face_region(bm, geom=[f])
    ext_v = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=ext_v, vec=Vector((0.0, 0.0, z1 - z0)))
    _set_m(verts + ext_v, mat_idx)


def add_ramp(bm, x0, x1, y0, y1, z_x0, z_x1, thick=0.22, mat_idx=1):
    pts = [
        (x0, y0, z_x0 - thick), (x1, y0, z_x1 - thick), (x1, y1, z_x1 - thick), (x0, y1, z_x0 - thick),
        (x0, y0, z_x0),         (x1, y0, z_x1),         (x1, y1, z_x1),         (x0, y1, z_x0),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]:
        try:
            f = bm.faces.new([vs[i] for i in fi])
            f.material_index = mat_idx
        except ValueError:
            pass


def add_hollow_core(bm, cx0, cx1, cy0, cy1, z0, z1, door_face: str | None, dw: float, dh: float, mat_idx=1):
    t = 0.22
    for face, cond_x, a0, a1, b0, b1 in [
        ("S", True, cx0, cx1, cy0, cy0 + t),
        ("N", True, cx0, cx1, cy1 - t, cy1),
        ("W", False, cy0, cy1, cx0, cx0 + t),
        ("E", False, cy0, cy1, cx1 - t, cx1),
    ]:
        if door_face == face:
            mid = (a0 + a1) * 0.5
            d0, d1 = mid - dw * 0.5, mid + dw * 0.5
            if cond_x:
                add_box(bm, a0, d0, b0, b1, z0, z1, mat_idx)
                add_box(bm, d1, a1, b0, b1, z0, z1, mat_idx)
                add_box(bm, d0, d1, b0, b1, z0 + dh, z1, mat_idx)
            else:
                add_box(bm, b0, b1, a0, d0, z0, z1, mat_idx)
                add_box(bm, b0, b1, d1, a1, z0, z1, mat_idx)
                add_box(bm, b0, b1, d0, d1, z0 + dh, z1, mat_idx)
        else:
            if cond_x:
                add_box(bm, a0, a1, b0, b1, z0, z1, mat_idx)
            else:
                add_box(bm, b0, b1, a0, a1, z0, z1, mat_idx)


def finish_and_export(name: str, bm, mats: list, col, fname: str):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    used = sorted({p.material_index for p in me.polygons})
    remap = {}
    for ni, oi in enumerate(used):
        if oi < len(mats):
            me.materials.append(mats[oi])
            remap[oi] = ni
    for p in me.polygons:
        p.material_index = remap.get(p.material_index, 0)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    outp = ASSETS / fname
    bpy.ops.export_scene.gltf(
        filepath=str(outp), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=True, export_cameras=False, export_lights=False,
        export_materials="EXPORT", export_texcoords=False, export_normals=True,
    )
    print(f"[M15] {fname}: {outp.stat().st_size / 1024:.1f} KB")
    return obj


def main():
    data = json.loads(GEOM_JSON.read_text(encoding="utf-8"))
    npt, env, cols_ha, cores = data["niveles_npt"], data["tower_envelope"], data["columns_ha_planta_tipo"], data["vertical_cores_plumb"]
    cocina, balcon, btec, tz, lat_ops = data["cocina_v109"], data["balcon_v109"], data["balcon_tecnico_sur"], data["terraza_p14_v109"], data["lateral_openings_harmonized"]
    x_min, x_mid, x_max = env["x_min"], env["x_mid"], env["x_max"]
    y_s, y_gl, y_be = env["y_south"], env["y_north_glazing"], env["y_balcony_edge"]
    rail_h, step_z = env["balcony_railing_pure_glass_h"], npt["paso_piso_tipo_m"]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    col_all = bpy.data.collections.new("Maestro_15_Capas")
    scene.collection.children.link(col_all)

    mats = [
        make_mat("M_Ivory", "#EDE6DB", 0.0, 0.72),                  # 0
        make_mat("M_Concrete", "#96928A", 0.0, 0.80),               # 1
        make_mat("M_OakSoffit", "#A98F71", 0.0, 0.45),              # 2
        make_mat("M_AluarBlack", "#171A1F", 0.85, 0.28),            # 3
        make_mat("M_GlassRail", "#B8DDE0", 0.0, 0.05, alpha=0.35),  # 4
        make_mat("M_GlassWin", "#8EB5C4", 0.0, 0.08, alpha=0.42),   # 5
        make_mat("M_OakFloor", "#C8AB87", 0.0, 0.42),               # 6
        make_mat("M_WallInt", "#E9E3D8", 0.0, 0.78),                # 7
        make_mat("M_Calacatta", "#F2EFE9", 0.0, 0.25),              # 8
        make_mat("M_Walnut", "#5A3B26", 0.0, 0.46),                 # 9
        make_mat("M_Inox", "#C4CACF", 0.92, 0.22),                  # 10
        make_mat("M_Refractory", "#3A281E", 0.0, 0.90),             # 11
        make_mat("M_Travertine", "#D8C9B4", 0.0, 0.58),             # 12
        make_mat("M_PoolWater", "#19A8C6", 0.0, 0.05, alpha=0.80),  # 13
        make_mat("M_PoolTile", "#1A7692", 0.0, 0.35),               # 14
        make_mat("M_GymRubber", "#23262B", 0.0, 0.86),              # 15
        make_mat("M_GymSteel", "#1C2026", 0.82, 0.30),              # 16
        make_mat("M_GymAccent", "#C85A32", 0.15, 0.45),             # 17
        make_mat("M_GymMirror", "#C6D5DC", 0.96, 0.05),             # 18
        make_mat("M_ParkYellow", "#E6B83A", 0.0, 0.70),             # 19
        make_mat("M_Terrain", "#506947", 0.0, 0.92),                # 20
        make_mat("M_Asphalt", "#34383E", 0.0, 0.85),                # 21
        make_mat("M_CostaneraGrass", "#5E824B", 0.0, 0.88),         # 22
        make_mat("M_AnfiConcrete", "#ACA89E", 0.0, 0.82),           # 23
        make_mat("M_CivicBldg", "#D8CFC0", 0.0, 0.75),              # 24
        make_mat("M_Neighbor", "#C8C4BC", 0.0, 0.78),               # 25
        make_mat("M_LinderoBrick", "#9D5B45", 0.0, 0.82),           # 26
        make_mat("M_TreeFoliage", "#395D32", 0.0, 0.85),            # 27
        make_mat("M_TreeTrunk", "#5B432C", 0.0, 0.90),              # 28
        make_mat("M_RiverParana", "#285873", 0.05, 0.14),           # 29
        make_mat("M_ParaguayShore", "#557249", 0.0, 0.88),          # 30
        make_mat("M_ZoneSocial", "#4F81BD", 0.0, 0.6, alpha=0.35),  # 31
        make_mat("M_ZoneCocina", "#D97B29", 0.0, 0.6, alpha=0.35),  # 32
        make_mat("M_ZoneDorm", "#5B9B65", 0.0, 0.6, alpha=0.35),    # 33
        make_mat("M_ZoneBano", "#49A8B8", 0.0, 0.6, alpha=0.35),    # 34
        make_mat("M_ZoneCirc", "#B5A642", 0.0, 0.6, alpha=0.35),    # 35
    ]

    objs = {}

    # 01. ESTRUCTURA Y LOSAS (Basamento L + 21 cols + losas P1..P13 + Techo P13 + Portico 414)
    bm = bmesh.new()
    for z_fl, th in [(npt["SS"], 0.35), (npt["PB"], 0.30)]:
        add_box(bm, -11.50, 28.91, 0.00, 17.30, z_fl - th, z_fl, 1)
        add_box(bm, -11.50, 2.46, -8.22, 0.00, z_fl - th, z_fl, 1)
    add_box(bm, -11.50, 19.50, 0.00, 17.30, npt["EP"] - 0.25, npt["EP"], 1)
    add_box(bm, -11.50, 2.46, -8.22, 0.00, npt["EP"] - 0.25, npt["EP"], 1)
    add_box(bm, -11.50, -11.20, -8.22, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm, -11.50, 2.46, -8.22, -7.92, npt["SS"], npt["P1"], 0)
    add_box(bm, 2.16, 2.46, -8.22, 0.00, npt["SS"], npt["P1"], 0)
    add_box(bm, 2.46, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)
    add_box(bm, -11.50, 20.00, 17.00, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm, 28.35, 33.80, 11.20, 16.40, 5.23, 5.72, 1)
    add_box(bm, 33.20, 33.80, 11.20, 11.75, 0.00, 5.23, 1)
    add_box(bm, 33.20, 33.80, 15.85, 16.40, 0.00, 5.23, 1)
    for col in cols_ha:
        add_box(bm, col["x_range"][0], col["x_range"][1], col["y_range"][0], col["y_range"][1], npt["SS"], npt["TECHO_P13"], 1)
    for z_fl in [npt[f"P{i}"] for i in range(1, 14)] + [npt["TECHO_P13"]]:
        z_bot = z_fl - 0.32
        add_box(bm, x_min, x_max, btec["y_range"][1], y_gl, z_bot, z_fl, 0)
        add_box(bm, x_min, btec["x_range"][0], y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm, btec["x_range"][1], x_max, y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm, btec["x_range"][0], btec["x_range"][1], y_s, btec["y_range"][1], z_bot + 0.08, z_fl, 1)
        add_box(bm, x_min, x_mid - 0.85, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm, x_mid + 0.85, x_max, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm, x_mid - 0.85, x_mid + 0.85, y_gl - 0.40, y_gl + 0.15, z_fl - 0.40, z_fl, 0)
    objs["01"] = finish_and_export("SM_01_Estructura_Losas", bm, mats, col_all, "01_estructura_losas.glb")

    # 02. PAREDES EXTERIORES, CARPINTERIAS, BARANDAS 1.11m, PLAFONES Y PARRILLAS
    bm = bmesh.new()
    for i in range(1, 14):
        z0, z1 = npt[f"P{i}"], npt[f"P{i}"] + 2.74
        z_ceil = z0 + step_z - 0.40
        add_box(bm, x_min, btec["x_range"][0], y_s, y_s + 0.22, z0, z1, 0)
        add_box(bm, btec["x_range"][1], x_max, y_s, y_s + 0.22, z0, z1, 0)
        for xb0, xb1 in [(btec["x_range"][0] - 0.18, btec["x_range"][0]), (btec["x_range"][1], btec["x_range"][1] + 0.18)]:
            add_box(bm, xb0, xb1, y_s, 0.70, z0, z1, 0)
            add_box(bm, xb0, xb1, 0.70, 2.30, z0, z0 + 1.10, 0)
            add_box(bm, xb0, xb1, 0.70, 2.30, z0 + 2.44, z1, 0)
            xm = (xb0 + xb1) * 0.5
            add_box(bm, xm - 0.02, xm + 0.02, 0.70, 2.30, z0 + 1.10, z0 + 2.44, 5)
            add_box(bm, xb0, xb1, 2.30, btec["y_range"][1], z0, z1, 0)
        for x_lat, x_in in [(x_min, x_min + 0.22), (x_max - 0.22, x_max)]:
            cur_y = y_s
            for op in lat_ops:
                oy0, oy1 = op["y_range"]
                if oy0 > cur_y:
                    add_box(bm, x_lat, x_in, cur_y, oy0, z0, z1, 0)
                add_box(bm, x_lat, x_in, oy0, oy1, z0, z0 + op["sill_z"], 0)
                add_box(bm, x_lat, x_in, oy0, oy1, z0 + op["head_z"], z1, 0)
                xm = (x_lat + x_in) * 0.5
                add_box(bm, xm - 0.02, xm + 0.02, oy0, oy1, z0 + op["sill_z"], z0 + op["head_z"], 5)
                add_box(bm, xm - 0.04, xm + 0.04, oy0, oy0 + 0.06, z0 + op["sill_z"], z0 + op["head_z"], 3)
                add_box(bm, xm - 0.04, xm + 0.04, oy1 - 0.06, oy1, z0 + op["sill_z"], z0 + op["head_z"], 3)
                cur_y = oy1
            if cur_y < y_gl:
                add_box(bm, x_lat, x_in, cur_y, y_gl, z0, z1, 0)
        for wx0, wx1 in [(x_min + 0.36, x_mid - 1.05), (x_mid + 1.05, x_max - 0.36)]:
            add_box(bm, wx0, wx1, y_gl - 0.05, y_gl, z0 + 0.04, z0 + 2.42, 5)
            add_box(bm, wx0, wx1, y_gl - 0.14, y_gl + 0.02, z0 + 2.42, z1, 0)
            add_box(bm, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0, z0 + 0.06, 3)
            add_box(bm, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0 + 2.36, z0 + 2.42, 3)
            for k in range(8):
                mx = wx0 + (wx1 - wx0) * (k / 7.0)
                add_box(bm, mx - 0.03, mx + 0.03, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)
        add_box(bm, x_min + 0.08, x_mid - 0.90, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm, x_mid + 0.90, x_max - 0.08, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm, x_min, x_mid - 0.85, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm, x_min + 0.015, x_min + 0.04, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        add_box(bm, x_mid + 0.85, x_max, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        for pkey, bkey in [("parrilla_A", "barra_exterior_A"), ("parrilla_B", "barra_exterior_B")]:
            p = balcon[pkey]
            px0, px1, py0, py1 = p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1]
            add_box(bm, px0, px1, py0, py1, z0, z0 + 0.90, 0)
            add_box(bm, px0 + 0.08, px1 - 0.08, py0 + 0.15, py1 - 0.12, z0 + 0.90, z0 + 1.55, 11)
            add_box(bm, px0, px1, py0, py1, z0 + 1.55, z_ceil, 0)
            add_box(bm, px0, px1, py1, min(py1 + 0.65, y_be - 0.35), z0 + 0.84, z0 + 0.90, 8)
            be = balcon[bkey]
            add_box(bm, be["x_range"][0], be["x_range"][1], be["y_range"][0], be["y_range"][1], z0 + 0.86, z0 + 0.94, 8)
            add_box(bm, be["x_range"][0] + 0.10, be["x_range"][1] - 0.10, be["y_range"][0] + 0.10, be["y_range"][1] - 0.10, z0, z0 + 0.86, 9)
    objs["02"] = finish_and_export("SM_02_Paredes_Exteriores", bm, mats, col_all, "02_paredes_exteriores_carpinterias.glb")

    # 03. TABIQUES INTERIORES P10 (71 muros HSV depurados + 24 dinteles/jambas con snap exacto + cocina fija)
    bm = bmesh.new()
    z10 = npt["P10"]
    add_box(bm, x_min + 0.05, x_max - 0.05, btec["y_range"][1], y_gl, z10 - 0.05, z10 + 0.03, 6)
    add_box(bm, x_min + 0.05, btec["x_range"][0], y_s + 0.05, btec["y_range"][1], z10 - 0.05, z10 + 0.03, 6)
    add_box(bm, btec["x_range"][1], x_max - 0.05, y_s + 0.05, btec["y_range"][1], z10 - 0.05, z10 + 0.03, 6)
    add_box(bm, btec["x_range"][0], btec["x_range"][1], y_s, btec["y_range"][1], z10 - 0.05, z10 + 0.02, 12)
    muros_doc = json.loads(MUROS_GJ.read_text(encoding="utf-8"))
    for f in muros_doc["features"]:
        ring = f["geometry"]["coordinates"][0]
        pts = [(p[0], p[1]) for p in (ring[:-1] if ring[0] == ring[-1] else ring)]
        if f["properties"]["tipo"] == "muro_mamposteria":
            add_poly(bm, pts, z10 + 0.03, z10 + 2.74, 7)
    puertas_doc = json.loads(PUERTAS_GJ.read_text(encoding="utf-8"))
    for f in puertas_doc["features"]:
        p0, p1 = f["geometry"]["coordinates"]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.2:
            continue
        nx, ny = -dy / L * 0.055, dx / L * 0.055
        add_poly(bm, [(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)], z10 + 2.20, z10 + 2.74, 7)
        for px, py in (p0, p1):
            add_box(bm, px - 0.035, px + 0.035, py - 0.035, py + 0.035, z10 + 0.03, z10 + 2.20, 9)
    for ukey in ("unidad_A", "unidad_B"):
        c = cocina[ukey]
        m, b, h = c["mesada_lineal"], c["barra_desayunadora"], c["nicho_heladera_HE"]
        add_box(bm, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z10 + 0.03, z10 + 0.86, 9)
        add_box(bm, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z10 + 0.86, z10 + 0.91, 8)
        add_box(bm, b["x_range"][0], b["x_range"][1], b["y_range"][0], b["y_range"][1], z10 + 0.03, z10 + 0.86, 9)
        add_box(bm, b["x_range"][0] - 0.03, b["x_range"][1] + 0.03, b["y_range"][0], b["y_range"][1], z10 + 0.86, z10 + 0.92, 8)
        add_box(bm, h["x_range"][0] + 0.04, h["x_range"][1] - 0.04, h["y_range"][0] + 0.04, h["y_range"][1] - 0.04, z10 + 0.03, z10 + 1.98, 10)
    objs["03"] = finish_and_export("SM_03_Tabiques_Interiores_P10", bm, mats, col_all, "03_tabiques_interiores_p10.glb")

    # 04. AMBIENTES P10 (30 zonas coloreadas suaves por categoria)
    bm = bmesh.new()
    amb_doc = json.loads(AMBIENTES_GJ.read_text(encoding="utf-8"))
    for f in amb_doc["features"]:
        t = f["properties"]["tipo_ambiente"].lower()
        mi = 31 if ("estar" in t or "comedor" in t) else (32 if ("cocina" in t or "lavadero" in t) else (33 if ("dorm" in t or "vest" in t) else (34 if ("bano" in t or "toilet" in t) else 35)))
        ring = f["geometry"]["coordinates"][0]
        pts = [(p[0], p[1]) for p in (ring[:-1] if ring[0] == ring[-1] else ring)]
        add_poly(bm, pts, z10 + 0.05, z10 + 0.08, mi)
    objs["04"] = finish_and_export("SM_04_Ambientes_P10", bm, mats, col_all, "04_ambientes_p10.glb")

    # 05. NUCLEOS HUECOS + ESCALERA REAL (0.26 x 0.17 x 18 en todos los pisos clave + P10 completo)
    bm = bmesh.new()
    for cname, cinfo in cores.items():
        cx0, cx1, cy0, cy1 = cinfo["x_range"][0], cinfo["x_range"][1], cinfo["y_range"][0], cinfo["y_range"][1]
        z_top = npt["TANQUE_TECHO"] if cname in ("escalera_presurizada", "ascensor_servicio") else npt["REMATE_CUBIERTA"]
        # En P1..P13 abrir vanos reales
        for i in range(1, 14):
            zi = npt[f"P{i}"]
            df = "E" if cname in ("ascensor_a", "ascensor_servicio") else "W"
            dw = 1.20 if cname == "ascensor_servicio" else (1.00 if cname == "escalera_presurizada" else 0.90)
            add_hollow_core(bm, cx0, cx1, cy0, cy1, zi, zi + step_z, df, dw, 2.20, 1)
        # Basamento y P14
        add_hollow_core(bm, cx0, cx1, cy0, cy1, npt["SS"], npt["P1"], None, 1.0, 2.2, 1)
        p14f = "E" if cname == "ascensor_servicio" else ("W" if cname == "escalera_presurizada" else None)
        add_hollow_core(bm, cx0, cx1, cy0, cy1, npt["TECHO_P13"], z_top, p14f, 1.20 if cname == "ascensor_servicio" else 1.00, 2.20, 1)
    # Escalera 2 tramos real en P10 (y P1..P13)
    esc = cores["escalera_presurizada"]
    ex0, ex1, ey0, ey1 = esc["x_range"][0] + 0.24, esc["x_range"][1] - 0.24, esc["y_range"][0] + 0.24, esc["y_range"][1] - 0.24
    ymid = (ey0 + ey1) * 0.5
    for i in range(1, 14):
        zi = npt[f"P{i}"]
        for s in range(9):
            sx0 = ex0 + 0.95 + s * 0.26
            add_box(bm, sx0, sx0 + 0.26, ey0, ymid - 0.04, zi + s * 0.17, zi + (s + 1) * 0.17, 1)
        add_box(bm, ex1 - 1.15, ex1, ey0, ey1, zi + 1.38, zi + 1.53, 1)
        for s in range(9):
            sx1 = ex1 - 1.15 - s * 0.26
            add_box(bm, sx1 - 0.26, sx1, ymid + 0.04, ey1, zi + 1.53 + s * 0.17, zi + 1.53 + (s + 1) * 0.17, 1)
    objs["05"] = finish_and_export("SM_05_Nucleos_y_Escalera", bm, mats, col_all, "05_nucleos_y_escalera.glb")

    # 06. TERRAZA P14 (Pileta 3.50x9.00, 6 cols circ., cubierta curva +50.13, banos 2 cub.)
    bm = bmesh.new()
    z_p13_top, z_tz, z_rem, z_tanq = npt["TECHO_P13"], npt["TERRAZA_P14"], npt["REMATE_CUBIERTA"], npt["TANQUE_TECHO"]
    p = tz["pileta_rectangular"]
    px0, px1, py0, py1 = p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1]
    se, so = tz["solarium_este"], tz["solarium_oeste"]
    add_box(bm, se["x_range"][0], se["x_range"][1], se["y_range"][0], se["y_range"][1], z_p13_top, z_tz, 12)
    add_box(bm, so["x_range"][0], so["x_range"][1], so["y_range"][0], so["y_range"][1], z_p13_top, z_tz, 12)
    add_box(bm, px0, px1, 10.08, py0, z_p13_top, z_tz, 12)
    add_box(bm, px0 - 0.15, px1 + 0.15, py1, p["borde_norte_exterior_y"], z_p13_top, z_tz, 0)
    add_box(bm, x_min, x_max, 0.46, 10.08, z_p13_top, z_tz, 12)
    z_pb = z_tz - p["profundidad_agua_m"]
    add_box(bm, px0, px1, py0, py1, z_pb - 0.15, z_pb, 14)
    add_box(bm, px0, px0 + 0.12, py0, py1, z_pb, z_tz, 14)
    add_box(bm, px1 - 0.12, px1, py0, py1, z_pb, z_tz, 14)
    add_box(bm, px0, px1, py0, py0 + 0.12, z_pb, z_tz, 14)
    add_box(bm, px0, px1, py1 - 0.12, py1, z_pb, z_tz, 14)
    add_box(bm, px0 + 0.12, px1 - 0.12, py0 + 0.12, py1 - 0.12, z_tz - 0.15, z_tz - 0.08, 13)
    for s in range(5):
        add_box(bm, px0 + 0.12 + s * 0.24, px0 + 0.36 + s * 0.24, py0 + 0.12, py0 + 1.40, z_pb, z_tz - 0.22 - s * 0.24, 14)
    y_tz_n = p["borde_norte_exterior_y"]
    add_box(bm, x_min, x_max, y_tz_n - 0.03, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm, x_min, x_min + 0.03, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm, x_max - 0.03, x_max, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    for skey in ("semicubierto_este", "semicubierto_oeste"):
        for cx, cy in tz[skey]["columnas_circulares"]:
            add_cyl(bm, cx, cy, z_tz, z_rem - 0.35, 0.16, 16, 0)
    for zkey in ("salon_o_gym_este", "quincho_oeste"):
        zb = tz[zkey]
        zx0, zx1, zy0, zy1 = zb["x_range"][0], zb["x_range"][1], zb["y_range"][0], zb["y_range"][1]
        add_box(bm, zx0, zx1, zy0, zy0 + 0.22, z_tz, z_rem - 0.35, 0)
        add_box(bm, zx0, zx0 + 0.20, zy0, zy1, z_tz, z_rem - 0.35, 0)
        add_box(bm, zx1 - 0.20, zx1, zy0, zy1, z_tz, z_rem - 0.35, 0)
        add_box(bm, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.40, 5)
        for k in range(5):
            mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
            add_box(bm, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.35, 3)
    qp = tz["quincho_oeste"]["parrilla_interior"]
    add_box(bm, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][1], z_tz, z_tz + 0.92, 8)
    add_box(bm, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][0] + 1.15, z_tz + 1.55, z_rem - 0.35, 0)
    add_box(bm, 16.90, 20.15, 0.46, 0.66, z_tz, z_rem - 0.35, 0)
    add_box(bm, 16.90, 17.08, 0.46, 2.70, z_tz, z_rem - 0.35, 0)
    add_box(bm, 18.45, 18.60, 0.46, 2.70, z_tz, z_rem - 0.35, 7)
    add_box(bm, 19.97, 20.15, 0.46, 2.70, z_tz, z_rem - 0.35, 0)
    cf = tz["cabina_filtro_pileta"]
    add_box(bm, cf["x_range"][0], cf["x_range"][1], cf["y_range"][0], cf["y_range"][1], z_tz, z_rem - 0.35, 0)
    roof_pts = [(x_min, 0.30), (x_max, 0.30)] + [(x_max - (k / 16.0) * (x_max - x_min), 10.05 + 0.75 * math.sin(math.pi * k / 16.0)) for k in range(17)]
    add_poly(bm, roof_pts, z_rem - 0.35, z_rem, 0)
    add_box(bm, 10.65, 19.85, 4.10, 7.20, z_rem, z_tanq, 0)
    objs["06"] = finish_and_export("SM_06_Terraza_P14", bm, mats, col_all, "06_terraza_p14.glb")

    # 07. GYM P14 EQUIPAMIENTO
    bm = bmesh.new()
    zg = z_tz
    add_box(bm, 20.38, 27.16, 0.70, 6.72, zg, zg + 0.03, 15)
    add_box(bm, 20.80, 26.80, 0.70, 0.74, zg + 0.15, zg + 2.35, 18)
    for tx in (21.35, 22.75, 24.15):
        add_box(bm, tx - 0.42, tx + 0.42, 4.45, 6.15, zg + 0.03, zg + 0.22, 16)
        add_box(bm, tx - 0.32, tx + 0.32, 4.55, 6.00, zg + 0.22, zg + 0.24, 15)
        add_box(bm, tx - 0.40, tx - 0.32, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm, tx + 0.32, tx + 0.40, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm, tx - 0.42, tx + 0.42, 5.75, 6.05, zg + 1.25, zg + 1.42, 16)
        add_box(bm, tx - 0.26, tx + 0.26, 5.74, 5.78, zg + 1.28, zg + 1.39, 17)
    for bx in (25.45, 26.45):
        add_box(bm, bx - 0.26, bx + 0.26, 4.85, 5.95, zg + 0.03, zg + 0.12, 16)
        add_cyl(bm, bx, 5.70, zg + 0.15, zg + 0.65, 0.24, 14, 17)
        add_box(bm, bx - 0.05, bx + 0.05, 5.05, 5.15, zg + 0.12, zg + 0.95, 16)
        add_box(bm, bx - 0.12, bx + 0.12, 4.95, 5.22, zg + 0.95, zg + 1.02, 15)
        add_box(bm, bx - 0.05, bx + 0.05, 5.65, 5.75, zg + 0.12, zg + 1.08, 16)
        add_box(bm, bx - 0.28, bx + 0.28, 5.62, 5.78, zg + 1.08, zg + 1.14, 16)
    for px in (21.10, 22.50):
        for py in (1.05, 2.05):
            add_box(bm, px - 0.04, px + 0.04, py - 0.04, py + 0.04, zg + 0.03, zg + 2.25, 16)
    add_box(bm, 21.06, 22.54, 1.01, 1.09, zg + 2.18, zg + 2.26, 16)
    add_box(bm, 21.06, 22.54, 2.01, 2.09, zg + 2.18, zg + 2.26, 17)
    add_box(bm, 20.75, 22.85, 1.50, 1.55, zg + 1.15, zg + 1.20, 10)
    for dx in (20.85, 22.75):
        add_cyl(bm, dx, 1.525, zg + 0.95, zg + 1.40, 0.20, 14, 15)
    for bnx in (23.75, 25.15):
        add_box(bm, bnx - 0.22, bnx + 0.22, 1.85, 3.05, zg + 0.03, zg + 0.42, 16)
        add_box(bm, bnx - 0.18, bnx + 0.18, 1.80, 3.10, zg + 0.42, zg + 0.50, 15)
    add_box(bm, 26.45, 26.95, 1.45, 3.75, zg + 0.03, zg + 0.82, 16)
    for k in range(8):
        add_cyl(bm, 26.68, 1.60 + k * 0.28, zg + 0.82, zg + 0.95, 0.08, 10, 10)
    add_box(bm, 20.90, 22.70, 2.85, 3.55, zg + 0.03, zg + 0.06, 17)
    add_box(bm, 20.90, 22.70, 3.75, 4.25, zg + 0.03, zg + 0.06, 17)
    objs["07"] = finish_and_export("SM_07_Gym_P14", bm, mats, col_all, "07_gym_p14_equipamiento.glb")

    # 08. BASAMENTO 55 COCHERAS + RAMPAS
    bm = bmesh.new()
    add_ramp(bm, 12.00, 33.80, 0.30, 3.30, npt["EP"], 0.00, 0.22, 1)
    add_ramp(bm, 24.00, 33.80, 14.00, 17.00, npt["SS"], -1.35, 0.22, 1)
    coch_doc = json.loads(COCHERAS_GJ.read_text(encoding="utf-8"))
    z_map = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"]}
    for f in coch_doc["features"]:
        if f["properties"].get("tipo") != "cochera":
            continue
        zc = z_map[f["properties"]["nivel"]]
        ring = f["geometry"]["coordinates"][0]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        x0, x1 = max(-11.15, min(xs)), max(xs)
        y0, y1 = max(-7.85, min(ys)), min(16.95, max(ys))
        if y1 - y0 < 0.8:
            continue
        add_box(bm, x0, x1, y0, y0 + 0.08, zc + 0.01, zc + 0.03, 19)
        add_box(bm, x0, x1, y1 - 0.08, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm, x0, x0 + 0.08, y0, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm, x1 - 0.08, x1, y0, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm, x0 + 0.40, x0 + 0.56, y0 + 0.35, y1 - 0.35, zc + 0.01, zc + 0.12, 1)
    objs["08"] = finish_and_export("SM_08_Basamento_Cocheras", bm, mats, col_all, "08_basamento_55_cocheras.glb")

    # =========================================================================
    # BLOQUE B: ENTORNO REAL SEPARADO EN 7 CAPAS (anclado a Lindero Sur, 6.85 deg)
    # =========================================================================
    osm_doc = json.loads(OSM_WGS84.read_text(encoding="utf-8"))
    osm_raw = json.loads(OSM_RAW.read_text(encoding="utf-8"))

    # 09. TERRENO Y BARRANCA
    bm = bmesh.new()
    nx, ny = 40, 40
    xg = [-260.0 + i * (560.0 / nx) for i in range(nx + 1)]
    yg = [-220.0 + j * (460.0 / ny) for j in range(ny + 1)]
    vm = [[bm.verts.new((xg[i], yg[j], terrain_z(xg[i], yg[j]))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((vm[i][j], vm[i + 1][j], vm[i + 1][j + 1], vm[i][j + 1]))
            f.material_index = 20
    objs["09"] = finish_and_export("SM_09_Terreno_Barranca", bm, mats, col_all, "09_entorno_terreno_barranca.glb")

    # 10. COSTANERA (calzadas dobles + cantero + rotondas)
    bm = bmesh.new()
    for feat in osm_doc["features"]:
        capa = feat["properties"].get("capa", "")
        if not capa.startswith("costanera_") or "river" in capa:
            continue
        pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
        w_r = 4.6 if "carriageways" in capa else (3.0 if "roundabouts" in capa else 2.0)
        mi = 21 if ("carriageways" in capa or "roundabouts" in capa) else 22
        for k in range(len(pts) - 1):
            p0, p1 = pts[k], pts[k + 1]
            if abs(p0[0]) > 380 or abs(p0[1]) > 320:
                continue
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 0.4:
                continue
            nxr, nyr = -dy / L * w_r, dx / L * w_r
            zm = terrain_z((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
            add_poly(bm, [(p0[0]-nxr, p0[1]-nyr), (p1[0]-nxr, p1[1]-nyr), (p1[0]+nxr, p1[1]+nyr), (p0[0]+nxr, p0[1]+nyr)], zm + 0.05, zm + 0.28, mi)
    objs["10"] = finish_and_export("SM_10_Costanera", bm, mats, col_all, "10_entorno_costanera.glb")

    # 11. ANFITEATRO MANUEL ANTONIO RAMIREZ (escenario + gradas escalonadas + senderos radiales)
    bm = bmesh.new()
    for feat in osm_doc["features"]:
        capa = feat["properties"].get("capa", "")
        kn = str(feat["properties"].get("nombre", "")).lower()
        gtype = feat["geometry"]["type"]
        if gtype == "Polygon" and ("anfiteatro_escenario" in kn or "anfiteatro_sanitarios" in kn):
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            zb = terrain_z(cx, cy) - 1.0
            add_poly(bm, pts, zb, zb + (4.2 if "escenario" in kn else 3.5), 23)
        elif gtype == "Polygon" and "anfiteatro_perimetro" in kn:
            # Create stepped amphitheater bowl rings from outer perimeter towards stage!
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            for tier in range(6):
                sc = 1.0 - tier * 0.11
                tpts = [(cx + (p[0] - cx) * sc, cy + (p[1] - cy) * sc) for p in pts]
                z_tier = -13.5 + (5 - tier) * 1.6
                add_poly(bm, tpts, z_tier - 1.5, z_tier, 23)
        elif capa == "street_anfiteatro_internal_paths":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
            for k in range(len(pts) - 1):
                p0, p1 = pts[k], pts[k + 1]
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dx, dy)
                if L < 0.3:
                    continue
                nxr, nyr = -dy / L * 1.1, dx / L * 1.1
                zm = terrain_z((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
                add_poly(bm, [(p0[0]-nxr, p0[1]-nyr), (p1[0]-nxr, p1[1]-nyr), (p1[0]+nxr, p1[1]+nyr), (p0[0]+nxr, p0[1]+nyr)], zm + 0.10, zm + 0.35, 1)
    objs["11"] = finish_and_export("SM_11_Anfiteatro", bm, mats, col_all, "11_entorno_anfiteatro.glb")

    # 12. PARQUE REPUBLICA DEL PARAGUAY (senderos + Pasaje Rocha + Museo Cambas + Legislatura)
    bm = bmesh.new()
    for feat in osm_doc["features"]:
        capa = feat["properties"].get("capa", "")
        kn = str(feat["properties"].get("nombre", "")).lower()
        gtype = feat["geometry"]["type"]
        if gtype == "Polygon" and any(k in kn for k in ("museo_regional", "legislatura_")):
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            zb = terrain_z(cx, cy) - 1.0
            h = 30.0 if "anexo" in kn else (15.0 if "palacio" in kn else 9.0)
            add_poly(bm, pts, zb, zb + 1.0 + h, 24)
        elif capa == "street_park_paths_stairs_and_rocha":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
            for k in range(len(pts) - 1):
                p0, p1 = pts[k], pts[k + 1]
                if abs(p0[0]) > 300 or abs(p0[1]) > 260:
                    continue
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dx, dy)
                if L < 0.3:
                    continue
                nxr, nyr = -dy / L * 1.2, dx / L * 1.2
                zm = terrain_z((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
                add_poly(bm, [(p0[0]-nxr, p0[1]-nyr), (p1[0]-nxr, p1[1]-nyr), (p1[0]+nxr, p1[1]+nyr), (p0[0]+nxr, p0[1]+nyr)], zm + 0.08, zm + 0.25, 12)
    objs["12"] = finish_and_export("SM_12_Parque_Paraguayo", bm, mats, col_all, "12_entorno_parque_paraguayo.glb")

    # 13. EDIFICACIONES VECINAS (Lindero Sur anclado exacto en Y=0.00 + vecinos OSM + calles locales)
    bm = bmesh.new()
    for feat in osm_doc["features"]:
        capa = feat["properties"].get("capa", "")
        kn = str(feat["properties"].get("nombre", "")).lower()
        gtype = feat["geometry"]["type"]
        if gtype == "Polygon" and (capa == "neighbor_building_520m" or "lindero" in kn):
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            if len(pts) < 3:
                continue
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if abs(cx - 14.455) > 250 or abs(cy - 8.65) > 220:
                continue
            is_lind = "lindero" in kn or (feat["properties"].get("osm_way_id") in ("966718823", 966718823))
            # Skip any building that overlaps Torre Edmon's L-lot (except Lindero Sur!)
            if not is_lind:
                if (-12.5 < cx < 29.5 and -0.5 < cy < 18.0) or (-12.5 < cx < 3.5 and -9.0 < cy < 1.0):
                    continue
            zb = terrain_z(cx, cy) - 1.5
            h = 10.15 if is_lind else (float(feat["properties"]["height_tag_m"]) if feat["properties"].get("height_tag_m") else (float(feat["properties"]["levels_osm"]) * 3.0 if feat["properties"].get("levels_osm") else 7.5))
            add_poly(bm, pts, zb, zb + 1.5 + h, 26 if is_lind else 25)
        elif capa == "street_roads":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
            for k in range(len(pts) - 1):
                p0, p1 = pts[k], pts[k + 1]
                if abs(p0[0]) > 250 or abs(p0[1]) > 220:
                    continue
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dx, dy)
                if L < 0.4:
                    continue
                nxr, nyr = -dy / L * 3.2, dx / L * 3.2
                zm = terrain_z((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
                add_poly(bm, [(p0[0]-nxr, p0[1]-nyr), (p1[0]-nxr, p1[1]-nyr), (p1[0]+nxr, p1[1]+nyr), (p0[0]+nxr, p0[1]+nyr)], zm + 0.05, zm + 0.22, 21)
    objs["13"] = finish_and_export("SM_13_Edificaciones_Vecinas", bm, mats, col_all, "13_entorno_edificaciones_vecinas.glb")

    # 14. VEGETACION (650 arboles reales OSM + barranca arbolada + Arbol Patrimonial Ybira Pita!)
    bm = bmesh.new()
    rng = random.Random(20261217)
    trees = osm_raw.get("park_vegetation_and_pois", {}).get("trees", [])
    def add_tree(tx, ty, r_crown=3.2, h_tree=9.5):
        tz_g = terrain_z(tx, ty)
        add_cyl(bm, tx, ty, tz_g - 0.5, tz_g + h_tree * 0.45, 0.25, 6, 28)
        m = Matrix.Translation((tx, ty, tz_g + h_tree * 0.68)) @ Matrix.Diagonal((r_crown, r_crown, h_tree * 0.38, 1.0))
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m)
        _set_m(ret["verts"], 27)

    # Arbol Patrimonial Ybira Pita en patio SE (X=31.0, Y=7.5)
    add_tree(31.0, 7.5, r_crown=4.2, h_tree=12.5)
    # Arboles reales OSM del Parque Paraguayo
    for tr in trees[:450]:
        if isinstance(tr, dict) and "lat" in tr and "lon" in tr:
            tx, ty = ll2xy(float(tr["lon"]), float(tr["lat"]))
            if abs(tx - 14.455) < 250 and abs(ty - 8.65) < 220:
                if -12 < tx < 30 and -9 < ty < 18:
                    continue
                add_tree(tx, ty, r_crown=rng.uniform(2.6, 4.4), h_tree=rng.uniform(7.5, 13.5))
    # Barranca frondosa nativa al Norte del edificio (Y=22..76, X=-120..+90)
    for _ in range(120):
        tx = rng.uniform(-120.0, 95.0)
        ty = rng.uniform(22.0, 76.0)
        if 38.0 < tx < 95.0 and 35.0 < ty < 76.0:
            continue  # despejar escenario del Anfiteatro
        add_tree(tx, ty, r_crown=rng.uniform(3.2, 5.2), h_tree=rng.uniform(9.0, 15.0))
    objs["14"] = finish_and_export("SM_14_Vegetacion", bm, mats, col_all, "14_entorno_vegetacion.glb")

    # 15. RIO PARANA + PARAGUAY (COSTA ENCARNACION) + PUENTE SAN ROQUE GONZALEZ (134.71 deg SE)
    bm = bmesh.new()
    add_box(bm, -1200.0, 3200.0, 100.0, 2600.0, -18.10, -17.70, 29)  # Rio Parana
    add_box(bm, -1500.0, 3800.0, 2150.0, 3400.0, -18.0, -6.0, 30)     # Costa Paraguay (relieve suave)
    # Puente Internacional San Roque Gonzalez (traza GPS real!)
    p_pos = Vector((*ll2xy(-55.881, -27.381), -17.7 + 18.0))
    p_ctr = Vector((*ll2xy(-55.872, -27.373), -17.7 + 20.0))
    p_enc = Vector((*ll2xy(-55.863, -27.365), -17.7 + 18.0))
    bvec = p_enc - p_pos
    blen = bvec.length
    brot = math.atan2(bvec.y, bvec.x)
    m_deck = Matrix.Translation(p_ctr) @ Matrix.Rotation(brot, 4, "Z") @ Matrix.Diagonal((blen, 18.9, 3.2, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m_deck)
    _set_m(ret["verts"], 1)
    dir_u = bvec.normalized()
    for s_py in (-165.0, 165.0):
        bc = p_ctr + dir_u * s_py
        add_box(bm, bc.x - 4.0, bc.x + 4.0, bc.y - 12.0, bc.y + 12.0, -17.7, -17.7 + 105.0, 1)
    objs["15"] = finish_and_export("SM_15_Rio_Paraguay_Puente", bm, mats, col_all, "15_entorno_rio_paraguay_puente.glb")

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[M15] Saved {OUT_BLEND}")

    # =========================================================================
    # QA VISUAL EEVEE: 1) Cenital P10 con Plano F-04 real en piso + 2) Aerea 15 capas
    # =========================================================================
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("W_M15")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.76, 0.84, 0.92, 1.0)
        bg.inputs["Strength"].default_value = 1.15
    sun = bpy.data.lights.new("Sun_M15", type="SUN")
    sun.energy = 3.2
    sobj = bpy.data.objects.new("Sun_M15", sun)
    sobj.rotation_euler = (math.radians(42), math.radians(18), math.radians(-30))
    scene.collection.objects.link(sobj)

    # Create textured plane for Plano F-04 at Z = P10 + 0.04 for visual snap audit!
    m_plan = bpy.data.materials.new("M_Plano_F04")
    m_plan.use_nodes = True
    nt = m_plan.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(ASSETS / "plano_f04_calibrado_p10.jpg"))
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(14.455, 8.65, z10 + 0.04))
    plan_obj = bpy.context.active_object
    plan_obj.scale = (28.91, 17.30, 1.0)
    plan_obj.data.materials.append(m_plan)

    def snap(name, loc, target, lens=26.0, show_keys=None, show_plan=False):
        for k, o in objs.items():
            o.hide_render = (show_keys is not None and k not in show_keys)
        plan_obj.hide_render = not show_plan
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_end = 6000.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(co)
        scene.camera = co
        scene.render.resolution_x = 1400
        scene.render.resolution_y = 840
        outp = QA_DIR / f"qa_maestro_{name}.png"
        scene.render.filepath = str(outp)
        bpy.ops.render.render(write_still=True)
        print(f"[M15_QA] Rendered {outp.name}")

    snap("01_p10_snap_sobre_plano_f04", (14.455, 8.65, z10 + 26.5), (14.455, 8.65, z10 + 0.5), 34.0, show_keys={"03", "05"}, show_plan=True)
    snap("02_entorno_15capas_aerea", (-52, 92, 56), (14.455, 8.65, 16), 25.0, show_keys={"01","02","05","06","07","08","09","10","11","12","13","14","15"}, show_plan=False)


if __name__ == "__main__":
    main()
