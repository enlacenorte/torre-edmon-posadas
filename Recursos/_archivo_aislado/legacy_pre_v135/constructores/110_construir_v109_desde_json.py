#!/usr/bin/env python3
"""
110_construir_v109_desde_json.py — Generador 3D Paramétrico Torre Edmon V109 (Blender 4.2)
------------------------------------------------------------------------------------------
Construye Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/torre_edmon_v109.blend
100% desde _ground/CANON_DEFINITIVO/01_GEOMETRIA_MAESTRA_V109.json (Croquis 14/12/2026).

Cumple los 9 candados P0 V109:
  - 21 columnas H°A° (C01..C21) + 4 núcleos a plomo en todos los niveles
  - Niveles NPT exactos: SS -2.80, PB 0.00, EP +2.80, P1 +5.72 .. P13 +42.44 (paso 3.06),
    Techo P13 +45.50, Terraza +47.01, Remate +50.13, Tanque +55.67
  - Barandas 100% cristal laminado puro (h=1.11m, sin metal/barrotes) en P1-P13 y Terraza P14
  - Cocina lineal contra espina + barra desayunadora 0.74m (2 banquetas) + nicho HE + lavadero
  - 26 parrillas (0.68m + mesada 1.17m) + 26 barras exteriores (0.88m, 2 banquetas)
  - Terraza P14: pileta rectangular 3.50x9.00m (prof. 1.47m) centrada entre soláriums,
    semicubierto 3.21m con columnas cilíndricas, Salón/Gym 7x6.40 (Este), Quincho 9x6.40 (Oeste),
    baños, cabina filtro, cubierta limpia borde curvo (+50.13) y tanque (+55.67).
  - Renderiza vistas ortográficas EEVEE (Planta P10, Terraza P14, Vista Norte, Vista Este)
    para verificación geométrica contra los croquis (compuerta F3).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
GEOM_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V109.json"
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_v109.blend"
VERIF_DIR = ROOT / r"_ground\V109\verificacion_3d"
VERIF_DIR.mkdir(parents=True, exist_ok=True)


def s2l(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (s2l(r), s2l(g), s2l(b), alpha)


def make_mat(name: str, hex_c: str, metallic: float = 0.0, roughness: float = 0.55,
             alpha: float = 1.0, transmission: float = 0.0, emission: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(hex_c, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = hex_rgba(hex_c, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    if alpha < 0.99:
        mat.blend_method = "BLEND" if hasattr(mat, "blend_method") else "HASHED"
    return mat


def _set_mat_idx(verts, idx: int) -> None:
    seen = set()
    for v in verts:
        for f in v.link_faces:
            if f not in seen:
                seen.add(f)
                f.material_index = idx


def add_box(bm: bmesh.types.BMesh, x0: float, x1: float, y0: float, y1: float,
            z0: float, z1: float, mat_idx: int = 0) -> None:
    sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
    if sx < 1e-4 or sy < 1e-4 or sz < 1e-4:
        return
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    _set_mat_idx(ret["verts"], mat_idx)


def add_cyl(bm: bmesh.types.BMesh, x: float, y: float, z0: float, z1: float,
            radius: float, segs: int = 18, mat_idx: int = 0) -> None:
    h = abs(z1 - z0)
    if h < 1e-4:
        return
    m = Matrix.Translation((x, y, (z0 + z1) * 0.5))
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius, radius2=radius, depth=h, matrix=m
    )
    _set_mat_idx(ret["verts"], mat_idx)


def finish_obj(name: str, bm: bmesh.types.BMesh, mats: list, col: bpy.types.Collection,
               pass_index: int = 1) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    obj.pass_index = pass_index
    col.objects.link(obj)
    return obj


def build_tower_v109():
    data = json.loads(GEOM_JSON.read_text(encoding="utf-8"))
    npt = data["niveles_npt"]
    env = data["tower_envelope"]
    cols_ha = data["columns_ha_planta_tipo"]
    cores = data["vertical_cores_plumb"]
    cocina = data["cocina_v109"]
    balcon = data["balcon_v109"]
    btec = data["balcon_tecnico_sur"]
    tz = data["terraza_p14_v109"]
    lat_ops = data["lateral_openings_harmonized"]

    # Clean empty scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    # Collections
    col_struct = bpy.data.collections.new("V109_Estructura_Columnas_y_Losas")
    col_env = bpy.data.collections.new("V109_Cerramientos_y_Carpinterias")
    col_balc = bpy.data.collections.new("V109_Balcones_Cristal_y_Parrillas")
    col_int = bpy.data.collections.new("V109_Interiores_Cocina_HE")
    col_tz = bpy.data.collections.new("V109_Terraza_P14")
    col_cam = bpy.data.collections.new("V109_Camaras_Verificacion")
    for c in (col_struct, col_env, col_balc, col_int, col_tz, col_cam):
        scene.collection.children.link(c)

    # Material palette (indices shared across bmeshes)
    mats = [
        make_mat("M_V109_Ivory_Plaster", "#EDE6DB", 0.0, 0.72),                    # 0: ivory plaster
        make_mat("M_V109_Concrete_HA", "#9A968E", 0.0, 0.80),                      # 1: concrete / columns
        make_mat("M_V109_Oak_Soffit", "#A98F71", 0.0, 0.45),                       # 2: balcony wood soffit
        make_mat("M_V109_Aluar_A40_Black", "#16181C", 0.85, 0.28),                 # 3: black frames
        make_mat("M_V109_Glass_Balustrade", "#B8DDE0", 0.0, 0.05, alpha=0.35),     # 4: pure glass railing
        make_mat("M_V109_Glass_Window", "#8EB5C4", 0.0, 0.08, alpha=0.45),         # 5: glazing
        make_mat("M_V109_Interior_Floor", "#C8AB87", 0.0, 0.42),                   # 6: oak floor
        make_mat("M_V109_Interior_Wall", "#E9E3D8", 0.0, 0.78),                    # 7: interior walls
        make_mat("M_V109_Calacatta", "#F2EFE9", 0.0, 0.25),                        # 8: Calacatta counters
        make_mat("M_V109_Walnut_Kitchen", "#5A3B26", 0.0, 0.46),                   # 9: walnut cabinetry
        make_mat("M_V109_Inox_HE", "#C4CACF", 0.92, 0.22),                         # 10: stainless HE / sink
        make_mat("M_V109_Refractory", "#3A281E", 0.0, 0.90),                       # 11: parrilla interior
        make_mat("M_V109_Travertine", "#D8C9B4", 0.0, 0.58),                       # 12: rooftop travertine
        make_mat("M_V109_Pool_Water", "#19A8C6", 0.0, 0.05, alpha=0.80),           # 13: pool water
        make_mat("M_V109_Pool_Tile", "#1A7692", 0.0, 0.35),                        # 14: pool basin
        make_mat("M_V109_Furniture_Cream", "#DDD4C6", 0.0, 0.82),                  # 15: loose furniture
    ]

    x_min, x_mid, x_max = env["x_min"], env["x_mid"], env["x_max"]
    y_s, y_gl, y_be = env["y_south"], env["y_north_glazing"], env["y_balcony_edge"]
    rail_h = env["balcony_railing_pure_glass_h"]  # 1.11 m
    step_z = npt["paso_piso_tipo_m"]              # 3.06 m

    # ------------------------------------------------------------------
    # 1. ESTRUCTURA: BASAMENTO (SS/PB/EP) + LOSAS P1..P13 + 21 COLUMNAS + 4 NUCLEOS
    # ------------------------------------------------------------------
    bm_st = bmesh.new()

    # Basamento sólido SS (-2.80) -> PB (0.00) -> EP (+2.80) -> Losa P1 (+5.72)
    # Ocupa huella real de lote + cocheras traseras Oeste (X=-11.50..28.91, Y=0.0..17.30)
    add_box(bm_st, -11.50, 28.91, 0.00, 17.30, npt["SS"] - 0.35, npt["SS"], 1)  # losa SS
    add_box(bm_st, -11.50, 28.91, 0.00, 17.30, npt["PB"] - 0.30, npt["PB"], 1)  # losa PB
    add_box(bm_st, -11.50, 19.50, 0.00, 17.30, npt["EP"] - 0.25, npt["EP"], 1)  # losa EP (deja doble altura hall al Este)
    # Muros perimetrales de basamento Oeste/Sur/Norte
    add_box(bm_st, -11.50, -11.20, 0.00, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_st, -11.50, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)
    add_box(bm_st, -11.50, 20.00, 17.00, 17.30, npt["SS"], npt["P1"], 0)
    # Pórtico 414 y recova doble altura Este (X=28.35..33.80, Y=11.2..16.4)
    add_box(bm_st, 28.35, 33.80, 11.20, 16.40, 5.23, 5.72, 1)
    add_box(bm_st, 33.20, 33.80, 11.20, 11.75, 0.00, 5.23, 1)
    add_box(bm_st, 33.20, 33.80, 15.85, 16.40, 0.00, 5.23, 1)

    # 4 Núcleos verticales a plomo (continuos desde SS hasta remate correspondiente)
    for cname, cinfo in cores.items():
        cx0, cx1 = cinfo["x_range"]
        cy0, cy1 = cinfo["y_range"]
        z_top = npt["TANQUE_TECHO"] if cname in ("escalera_presurizada", "ascensor_servicio") else npt["REMATE_CUBIERTA"]
        # Muros perimetrales del núcleo (0.22 m)
        t = 0.22
        add_box(bm_st, cx0, cx1, cy0, cy0 + t, npt["SS"], z_top, 1)
        add_box(bm_st, cx0, cx1, cy1 - t, cy1, npt["SS"], z_top, 1)
        add_box(bm_st, cx0, cx0 + t, cy0, cy1, npt["SS"], z_top, 1)
        add_box(bm_st, cx1 - t, cx1, cy0, cy1, npt["SS"], z_top, 1)

    # 21 Columnas H°A° exactas desde croquis (continuas desde SS hasta Techo P13)
    for col in cols_ha:
        cx0, cx1 = col["x_range"]
        cy0, cy1 = col["y_range"]
        add_box(bm_st, cx0, cx1, cy0, cy1, npt["SS"], npt["TECHO_P13"], 1)

    # Losas de los 13 Pisos Tipo (P1..P13) + Losa Techo P13 (+45.50)
    z_levels = [npt[f"P{i}"] for i in range(1, 14)] + [npt["TECHO_P13"]]
    for z_fl in z_levels:
        z_bot = z_fl - 0.32
        # Cuerpo principal cerrado (sin balcón técnico trasero)
        add_box(bm_st, x_min, x_max, btec["y_range"][1], y_gl, z_bot, z_fl, 0)
        # Alas traseras Sur a los lados del balcón técnico
        add_box(bm_st, x_min, btec["x_range"][0], y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm_st, btec["x_range"][1], x_max, y_s, btec["y_range"][1], z_bot, z_fl, 0)
        # Losa balcón técnico Sur (un poco más delgada)
        add_box(bm_st, btec["x_range"][0], btec["x_range"][1], y_s, btec["y_range"][1], z_bot + 0.08, z_fl, 1)
        # Losas de balcón Norte 100% PLANAS y NIVELADAS (frente 0.40 m #EDE6DB, esquinas rectas 90°)
        if z_fl <= npt["TECHO_P13"]:
            # Ala Oeste (Unidad B) + Ala Este (Unidad A) en voladizo a 90°
            add_box(bm_st, x_min, x_mid - 0.85, y_gl, y_be, z_fl - 0.40, z_fl, 0)
            add_box(bm_st, x_mid + 0.85, x_max, y_gl, y_be, z_fl - 0.40, z_fl, 0)
            # Espina central entre alas (retranqueada a y=14.38)
            add_box(bm_st, x_mid - 0.85, x_mid + 0.85, y_gl - 0.40, y_gl + 0.15, z_fl - 0.40, z_fl, 0)

    finish_obj("SM_V109_Estructura_Losas_Columnas", bm_st, mats, col_struct, pass_index=1)

    # ------------------------------------------------------------------
    # 2. CERRAMIENTOS, ESPINA, ABERTURAS LATERALES Y CARPINTERIAS (P1..P13)
    # ------------------------------------------------------------------
    bm_en = bmesh.new()
    for i in range(1, 14):
        z0 = npt[f"P{i}"]
        z1 = z0 + 2.74
        # Muro medianero central (espina) entre Unidad A y Unidad B
        add_box(bm_en, x_mid - 0.10, x_mid + 0.10, btec["y_range"][1], y_gl, z0, z1, 7)
        # Fachada Norte de espina central con 2 ventanitas de lavadero/cocina
        add_box(bm_en, x_mid - 1.05, x_mid + 1.05, y_gl - 0.20, y_gl, z0, z0 + 1.10, 0)
        add_box(bm_en, x_mid - 1.05, x_mid + 1.05, y_gl - 0.20, y_gl, z0 + 2.25, z1, 0)
        add_box(bm_en, x_mid - 0.18, x_mid + 0.18, y_gl - 0.20, y_gl, z0 + 1.10, z0 + 2.25, 0)
        # Ventanitas espina
        for sx0, sx1 in [(x_mid - 0.98, x_mid - 0.22), (x_mid + 0.22, x_mid + 0.98)]:
            add_box(bm_en, sx0, sx1, y_gl - 0.12, y_gl - 0.06, z0 + 1.10, z0 + 2.25, 5)
            add_box(bm_en, sx0, sx1, y_gl - 0.14, y_gl - 0.04, z0 + 1.10, z0 + 1.16, 3)
            add_box(bm_en, sx0, sx1, y_gl - 0.14, y_gl - 0.04, z0 + 2.19, z0 + 2.25, 3)

        # Muro trasero Sur (con aberturas al balcón técnico)
        add_box(bm_en, x_min, btec["x_range"][0], y_s, y_s + 0.22, z0, z1, 0)
        add_box(bm_en, btec["x_range"][1], x_max, y_s, y_s + 0.22, z0, z1, 0)

        # Fachadas laterales Este (X=x_max) y Oeste (X=x_min) con 5 columnas de aberturas armonizadas
        for x_lat, x_in in [(x_min, x_min + 0.22), (x_max - 0.22, x_max)]:
            cur_y = y_s
            for op in lat_ops:
                oy0, oy1 = op["y_range"]
                if oy0 > cur_y:
                    add_box(bm_en, x_lat, x_in, cur_y, oy0, z0, z1, 0)
                # Antepecho y dintel
                add_box(bm_en, x_lat, x_in, oy0, oy1, z0, z0 + op["sill_z"], 0)
                add_box(bm_en, x_lat, x_in, oy0, oy1, z0 + op["head_z"], z1, 0)
                # Vidrio y marco negro Aluar A40
                xm = (x_lat + x_in) * 0.5
                add_box(bm_en, xm - 0.02, xm + 0.02, oy0, oy1, z0 + op["sill_z"], z0 + op["head_z"], 5)
                add_box(bm_en, xm - 0.04, xm + 0.04, oy0, oy0 + 0.06, z0 + op["sill_z"], z0 + op["head_z"], 3)
                add_box(bm_en, xm - 0.04, xm + 0.04, oy1 - 0.06, oy1, z0 + op["sill_z"], z0 + op["head_z"], 3)
                cur_y = oy1
            if cur_y < y_gl:
                add_box(bm_en, x_lat, x_in, cur_y, y_gl, z0, z1, 0)

        # Gran frente vidriado Norte (Social + Cocina salida a parrilla) en ambas alas
        for wx0, wx1 in [(x_min + 0.36, x_mid - 1.05), (x_mid + 1.05, x_max - 0.36)]:
            add_box(bm_en, wx0, wx1, y_gl - 0.05, y_gl, z0 + 0.04, z0 + 2.42, 5)
            # Dintel superior y rieles Aluar A40
            add_box(bm_en, wx0, wx1, y_gl - 0.14, y_gl + 0.02, z0 + 2.42, z1, 0)
            add_box(bm_en, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0, z0 + 0.06, 3)
            add_box(bm_en, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0 + 2.36, z0 + 2.42, 3)
            # Montantes verticales carpintería cada ~1.6 m
            n_bays = 7
            for k in range(n_bays + 1):
                mx = wx0 + (wx1 - wx0) * (k / n_bays)
                add_box(bm_en, mx - 0.03, mx + 0.03, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)

    finish_obj("SM_V109_Cerramientos_Carpinterias", bm_en, mats, col_env, pass_index=2)

    # ------------------------------------------------------------------
    # 3. BALCONES: PLAFONES MADERA + BARANDAS 100% CRISTAL (h=1.11m) + 26 PARRILLAS + BARRAS EXT
    # ------------------------------------------------------------------
    bm_bc = bmesh.new()
    bm_gl = bmesh.new()

    for i in range(1, 14):
        z0 = npt[f"P{i}"]
        z_ceil = z0 + step_z - 0.40  # bajo losa superior

        # Plafones de madera roble #A98F71 bajo cada balcón
        add_box(bm_bc, x_min + 0.08, x_mid - 0.90, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_bc, x_mid + 0.90, x_max - 0.08, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)

        # Barandas 100% CRISTAL LAMINADO PURO h=1.11m a 90° (CERO perfiles metálicos verticales!)
        # Ala Oeste (B)
        add_box(bm_gl, x_min, x_mid - 0.85, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_gl, x_min + 0.015, x_min + 0.04, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        # Ala Este (A)
        add_box(bm_gl, x_mid + 0.85, x_max, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_gl, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)

        # 26 Parrillas (0.68m + mesada con bacha) + 26 Barras exteriores (0.88m, 2 banquetas)
        for pkey, bkey in [("parrilla_A", "barra_exterior_A"), ("parrilla_B", "barra_exterior_B")]:
            p = balcon[pkey]
            px0, px1 = p["x_range"]
            py0, py1 = p["y_range"]
            # Cuerpo parrilla + campana hasta cielorraso + hogar refractario
            add_box(bm_bc, px0, px1, py0, py1, z0, z0 + 0.90, 0)
            add_box(bm_bc, px0 + 0.08, px1 - 0.08, py0 + 0.15, py1 - 0.12, z0 + 0.90, z0 + 1.55, 11)
            add_box(bm_bc, px0, px1, py0, py1, z0 + 1.55, z_ceil, 0)
            # Mesada lateral con bacha hacia el Norte/exterior
            add_box(bm_bc, px0, px1, py1, min(py1 + 0.65, y_be - 0.35), z0 + 0.84, z0 + 0.90, 8)
            # Barra exterior 0.88m + 2 banquetas
            be = balcon[bkey]
            bx0, bx1 = be["x_range"]
            by0, by1 = be["y_range"]
            add_box(bm_bc, bx0, bx1, by0, by1, z0 + 0.86, z0 + 0.94, 8)
            add_box(bm_bc, bx0 + 0.10, bx1 - 0.10, by0 + 0.10, by1 - 0.10, z0, z0 + 0.86, 9)

    finish_obj("SM_V109_Balcones_Parrillas_Plafones", bm_bc, mats, col_balc, pass_index=3)
    finish_obj("SM_V109_Barandas_Cristal_Puro_111", bm_gl, mats, col_balc, pass_index=4)

    # ------------------------------------------------------------------
    # 4. INTERIORES V109: COCINA LINEAL + BARRA 0.74m (2 BANQUETAS) + NICHO HE + LAVADERO
    #    Detallado en P10 (hero interior) + pisos base en P1..P13
    # ------------------------------------------------------------------
    bm_in = bmesh.new()
    for i in range(1, 14):
        z0 = npt[f"P{i}"]
        z1 = z0 + 2.42  # altura cielorraso interior
        # Piso roble interior continuo
        add_box(bm_in, x_min + 0.22, x_max - 0.22, btec["y_range"][1], y_gl - 0.05, z0, z0 + 0.03, 6)

        # Construir cocina lineal + barra + nicho HE + lavadero en todos los pisos (visible tras vidrio!)
        for ukey in ("unidad_A", "unidad_B"):
            c = cocina[ukey]
            m = c["mesada_lineal"]
            b = c["barra_desayunadora"]
            h = c["nicho_heladera_HE"]
            lav = c["lavadero"]

            # Mesada lineal contra espina central (bajo-mesada nogal + tapa Calacatta + alacena superior)
            add_box(bm_in, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_in, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z0 + 0.86, z0 + 0.91, 8)
            add_box(bm_in, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z0 + 1.50, z1, 9)
            # Bacha doble inox (norte) + anafe negro (centro)
            mx0, mx1 = m["x_range"]
            add_box(bm_in, mx0 + 0.08, mx1 - 0.08, 12.20, 13.05, z0 + 0.90, z0 + 0.92, 10)
            add_box(bm_in, mx0 + 0.08, mx1 - 0.08, 11.10, 11.75, z0 + 0.91, z0 + 0.93, 3)

            # Barra desayunadora 0.74m (tapa Calacatta + base nogal)
            bx0, bx1 = b["x_range"]
            by0, by1 = b["y_range"]
            add_box(bm_in, bx0, bx1, by0, by1, z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_in, bx0 - 0.04, bx1 + 0.04, by0, by1, z0 + 0.86, z0 + 0.92, 8)
            # 2 Banquetas exactas del lado del comedor (NO 4!)
            stool_x = (bx1 + 0.28) if ukey == "unidad_A" else (bx0 - 0.28)
            for sy in (by0 + 0.52, by1 - 0.52):
                add_cyl(bm_in, stool_x, sy, z0 + 0.03, z0 + 0.68, 0.19, 14, 15)

            # Nicho Heladera (HE) + Heladera doble puerta Inox
            hx0, hx1 = h["x_range"]
            hy0, hy1 = h["y_range"]
            # Paredes del nicho HE (muro lateral hacia comedor y trasero hacia lavadero)
            add_box(bm_in, hx0 - 0.06, hx1 + 0.06, hy0 - 0.10, hy0, z0, z1, 7)
            if ukey == "unidad_A":
                add_box(bm_in, hx1, hx1 + 0.12, hy0 - 0.10, hy1 + 0.05, z0, z1, 7)
            else:
                add_box(bm_in, hx0 - 0.12, hx0, hy0 - 0.10, hy1 + 0.05, z0, z1, 7)
            # Cuerpo Heladera doble puerta Inox
            add_box(bm_in, hx0 + 0.04, hx1 - 0.04, hy0 + 0.04, hy1 - 0.04, z0 + 0.03, z0 + 1.98, 10)
            # Mueble sobre heladera hasta cielorraso
            add_box(bm_in, hx0 + 0.02, hx1 - 0.02, hy0 + 0.02, hy1 - 0.02, z0 + 2.02, z1, 9)

            # Tabique divisorio Cocina / Lavadero (con vano de puerta 0.90m junto a HE)
            lx0, lx1 = lav["x_range"]
            ly1 = lav["y_range"][1]
            if ukey == "unidad_A":
                add_box(bm_in, lx0, lx1 - 0.90, ly1 - 0.12, ly1, z0, z1, 7)
            else:
                add_box(bm_in, lx0 + 0.90, lx1, ly1 - 0.12, ly1, z0, z1, 7)

        # En P10 agregamos mesa de comedor + sofá living en ambas unidades para encuadres interiores hero
        if i == 10:
            # Comedor Unidad A (X=20.0..22.2, Y=11.0..13.0) y Living A (X=24.0..27.4, Y=10.8..13.5)
            add_box(bm_in, 19.9, 22.1, 11.1, 12.6, z0 + 0.72, z0 + 0.78, 8)
            add_box(bm_in, 24.4, 27.2, 11.4, 12.4, z0 + 0.03, z0 + 0.78, 15)
            # Espejo Unidad B
            add_box(bm_in, 6.8, 9.0, 11.1, 12.6, z0 + 0.72, z0 + 0.78, 8)
            add_box(bm_in, 1.7, 4.5, 11.4, 12.4, z0 + 0.03, z0 + 0.78, 15)

    finish_obj("SM_V109_Interiores_Cocina_HE", bm_in, mats, col_int, pass_index=5)

    # ------------------------------------------------------------------
    # 5. TERRAZA P14 V109 (NPT +47.01, PILETA 3.50x9.00, SOLARIUMS, SEMICUB, GYM, QUINCHO)
    # ------------------------------------------------------------------
    bm_tz = bmesh.new()
    bm_tz_gl = bmesh.new()
    z_p13_top = npt["TECHO_P13"]        # 45.50
    z_tz = npt["TERRAZA_P14"]           # 47.01
    z_rem = npt["REMATE_CUBIERTA"]      # 50.13
    z_tanq = npt["TANQUE_TECHO"]        # 55.67

    p = tz["pileta_rectangular"]
    px0, px1 = p["x_range"]
    py0, py1 = p["y_range"]

    # Plataforma elevada de Terraza (+45.50 -> +47.01) dejando el hueco exacto del vaso de la pileta!
    # Solárium Este
    se = tz["solarium_este"]
    add_box(bm_tz, se["x_range"][0], se["x_range"][1], se["y_range"][0], se["y_range"][1], z_p13_top, z_tz, 12)
    # Solárium Oeste
    so = tz["solarium_oeste"]
    add_box(bm_tz, so["x_range"][0], so["x_range"][1], so["y_range"][0], so["y_range"][1], z_p13_top, z_tz, 12)
    # Vereda Sur detrás de la pileta (Y=10.08..11.11) + borde Norte de la pileta (Y=14.62..14.79)
    add_box(bm_tz, px0, px1, 10.08, py0, z_p13_top, z_tz, 12)
    add_box(bm_tz, px0 - 0.15, px1 + 0.15, py1, p["borde_norte_exterior_y"], z_p13_top, z_tz, 0)
    # Vaso de la pileta rectangular 3.50 x 9.00 m (prof. 1.47 m) + agua + escalera Oeste
    z_pool_bot = z_tz - p["profundidad_agua_m"]
    add_box(bm_tz, px0, px1, py0, py1, z_pool_bot - 0.15, z_pool_bot, 14)
    add_box(bm_tz, px0, px0 + 0.12, py0, py1, z_pool_bot, z_tz, 14)
    add_box(bm_tz, px1 - 0.12, px1, py0, py1, z_pool_bot, z_tz, 14)
    add_box(bm_tz, px0, px1, py0, py0 + 0.12, z_pool_bot, z_tz, 14)
    add_box(bm_tz, px0, px1, py1 - 0.12, py1, z_pool_bot, z_tz, 14)
    # Agua pileta (nivel -0.10 m bajo solárium)
    add_box(bm_tz, px0 + 0.12, px1 - 0.12, py0 + 0.12, py1 - 0.12, z_tz - 0.15, z_tz - 0.08, 13)
    # Escalera de ingreso en extremo Oeste de la pileta
    for s in range(4):
        add_box(bm_tz, px0 + 0.12 + s * 0.26, px0 + 0.38 + s * 0.26, py0 + 0.12, py0 + 1.35,
                z_pool_bot, z_tz - 0.25 - s * 0.28, 14)

    # Solado sector semicubierto + salón/gym + quincho + circulaciones (Y=0.46..10.08)
    add_box(bm_tz, x_min, x_max, 0.46, 10.08, z_p13_top, z_tz, 12)

    # Reposeras en ambos soláriums
    for rx in (21.5, 24.5, 26.8, 2.2, 4.8, 7.5):
        add_box(bm_tz, rx - 0.38, rx + 0.38, 11.4, 13.4, z_tz, z_tz + 0.32, 15)

    # Baranda perimetral de Terraza P14: 100% VIDRIO LAMINADO PURO (h=1.11m, decisión F0.2)
    y_tz_n = p["borde_norte_exterior_y"]
    add_box(bm_tz_gl, x_min, x_max, y_tz_n - 0.03, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_tz_gl, x_min, x_min + 0.03, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_tz_gl, x_max - 0.03, x_max, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)

    # Columnas cilíndricas del Semicubierto bilateral (3.21 m prof.)
    for skey in ("semicubierto_este", "semicubierto_oeste"):
        for cx, cy in tz[skey]["columnas_circulares"]:
            add_cyl(bm_tz, cx, cy, z_tz, z_rem - 0.35, 0.16, 16, 0)

    # Salón o Gym (Este: 7.00 x 6.40 m) y Quincho (Oeste: 9.00 x 6.40 m) + Baños + Cabina Filtro
    for zkey in ("salon_o_gym_este", "quincho_oeste"):
        zbox = tz[zkey]
        zx0, zx1 = zbox["x_range"]
        zy0, zy1 = zbox["y_range"]
        # Muro trasero Sur y muros laterales ciegos
        add_box(bm_tz, zx0, zx1, zy0, zy0 + 0.22, z_tz, z_rem - 0.35, 0)
        add_box(bm_tz, zx0, zx0 + 0.20, zy0, zy1, z_tz, z_rem - 0.35, 0)
        add_box(bm_tz, zx1 - 0.20, zx1, zy0, zy1, z_tz, z_rem - 0.35, 0)
        # Frente vidriado Norte con carpintería Aluar A40
        add_box(bm_tz_gl, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.40, 5)
        for k in range(5):
            mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
            add_box(bm_tz, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.35, 3)

    # Parrilla interior del Quincho Oeste
    qp = tz["quincho_oeste"]["parrilla_interior"]
    add_box(bm_tz, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][1], z_tz, z_tz + 0.92, 8)
    add_box(bm_tz, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][0] + 1.15, z_tz + 1.55, z_rem - 0.35, 0)

    # Baños + Cabina filtro pileta
    for kbox in (tz["banos_centrales_sur"], tz["cabina_filtro_pileta"]):
        add_box(bm_tz, kbox["x_range"][0], kbox["x_range"][1], kbox["y_range"][0], kbox["y_range"][1], z_tz, z_rem - 0.35, 0)

    # Cubierta de remate limpia a +50.13 m cubriendo Salón/Gym + Quincho + Semicubierto (SIN pérgola de lamas!)
    add_box(bm_tz, x_min, x_max, 0.30, 10.15, z_rem - 0.35, z_rem, 0)
    # Volumen limpio de Tanque de Agua y Sala de Máquinas (+50.13 -> +55.67 m) sobre núcleos centrales
    add_box(bm_tz, 10.65, 19.85, 4.10, 7.20, z_rem, z_tanq, 0)

    finish_obj("SM_V109_Terraza_P14_Pileta_Gym_Quincho", bm_tz, mats, col_tz, pass_index=6)
    finish_obj("SM_V109_Terraza_P14_Vidrios", bm_tz_gl, mats, col_tz, pass_index=7)

    # ------------------------------------------------------------------
    # 6. ILUMINACION + RENDER ORTOGRAFICO DE VERIFICACION (EEVEE NEXT)
    # ------------------------------------------------------------------
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    world = bpy.data.worlds.new("W_V109_Verif")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.92, 0.94, 0.97, 1.0)
        bg.inputs["Strength"].default_value = 1.2

    sun_data = bpy.data.lights.new("Sun_Verif", type="SUN")
    sun_data.energy = 2.6
    sun_obj = bpy.data.objects.new("Sun_Verif", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(-35))
    col_cam.objects.link(sun_obj)

    # Save master V109 tower .blend BEFORE toggling temporary ortho section masks
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[F3] Saved {OUT_BLEND}")

    def render_ortho(name: str, loc: tuple, rot_deg: tuple, ortho_scale: float,
                     res_x: int, res_y: int, clip_start: float = 0.1, clip_end: float = 200.0):
        cdata = bpy.data.cameras.new(name)
        cdata.type = "ORTHO"
        cdata.ortho_scale = ortho_scale
        cdata.clip_start = clip_start
        cdata.clip_end = clip_end
        cobj = bpy.data.objects.new(name, cdata)
        cobj.location = loc
        cobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        col_cam.objects.link(cobj)
        scene.camera = cobj
        scene.render.resolution_x = res_x
        scene.render.resolution_y = res_y
        out_p = VERIF_DIR / f"ortho_{name}.png"
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"[F3] Rendered {out_p}")

    # 1) Alzado Norte (mirando desde +Y hacia -Y, frente al río)
    render_ortho("vista_norte", (14.455, 65.0, 27.0), (90.0, 0.0, 180.0), 66.0, 1200, 1600)
    # 2) Alzado Este (mirando desde +X hacia -X, Calle Roque González)
    render_ortho("vista_este", (65.0, 8.65, 27.0), (90.0, 0.0, 90.0), 66.0, 1200, 1600)
    # 3) Planta Terraza P14 (mirando hacia abajo desde Z=68; rotada 90° igual que el croquis para overlay)
    render_ortho("terraza_p14", (14.455, 8.65, 70.0), (0.0, 0.0, 0.0), 31.0, 1600, 1100, clip_start=12.0)
    # 4) Planta Tipo P10 en sección (clip_start corta justo a Z = P10 + 1.30 m = 34.56 m!)
    z_p10_cut = npt["P10"] + 1.35
    render_ortho("planta_p10_corte", (14.455, 8.65, z_p10_cut + 2.0), (0.0, 0.0, 0.0), 31.0, 1600, 1100, clip_start=1.95, clip_end=3.5)


if __name__ == "__main__":
    build_tower_v109()
