#!/usr/bin/env python3
"""
118_construir_maestro_v113.py — Modelo Maestro Integral Torre Edmon V113 (Blender 4.2)
--------------------------------------------------------------------------------------
Correcciones especificas sobre V112 (auditadas contra F-04, F-08 vista este, F-09 vista norte):
  1. ANFITEATRO 100% DESCUBIERTO Y PROPORCION REAL:
     - Cuenco excavado en el terreno (cero pasto atravesando gradas).
     - Escenario abierto BAJO (Z=-13.8 m, h=1.1 m, CERO volumen alto / CERO techo!).
     - 12 gradas escalonadas de hormigon subiendo altas desde -12.6 m hasta -1.8 m (explanada superior).
  2. PASAJE ROCHA SIN PUENTE INEXISTENTE SOBRE COSTANERA:
     - Escalinatas de Pasaje Rocha terminan estrictamente en la vereda barranca (d >= 34 m).
     - CERO paso o puente cruzando las calzadas ni el cantero central de la Costanera!
  3. ACCESO FRONTAL ESTE (CALLE BEATO ROQUE GONZALEZ — F08_acceso_zoom.png):
     - Calle inclinada real bajando de Z=0.00 m (Sur, Porton #1) a Z=-1.35 m (Norte, Hall y Portones #2/#3).
     - 3 portones vehiculares bien marcados con marcos oscuros y lamas horizontales (#1 Sur +2.80, #2 y #3 Norte a -1.35).
     - Escalinata en degrade de 7 escalones siguiendo la pendiente de la calle hasta el Hall PB (0.00).
     - Frente vidriado doble altura del Hall PB + cerco de vidrio translucido + Arbol Patrimonial.
  4. VENTANAS Y PUERTAS SIN GAPS Y A ESCALA REAL (F08 + F09):
     - Muros exteriores perimetrales recortados exactamente a cada vano (cero gaps ni solapamientos!).
     - V1 Bano (0.80x1.30, alfeizar 1.10), V2 Dormitorio (2.18x2.37 con travesano horizontal solido a 1.06 m y montante central),
       PV1 Estar (3.07x2.44 con hoja principal + lateral), ventanitas V3 en espina Norte (F09).
  5. FACHADA SUR SIN PUERTA-VENTANA NI BARANDA VIDRIADA:
     - Ventana simple alta (1.20x1.10 m, alfeizar 1.10..2.20 m) en Y=4.19; muro/antepecho solido #EDE6DB,
       SIN balcon saliente ni baranda de vidrio en fachada Sur.
  6. TERRAZA P14 (F08_terraza_zoom.png):
     - Perfil curvo vertical Sur-cubierta en +50.13 m + seccion tipo pergola liviana sobre semicubierto Norte,
       pileta rectangular 3.50x9.00 m, solariums, Quincho y Gym P14 equipado.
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
COCHERAS_GJ = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\A_INTERIORES\SS_PB_EP_BASAMENTO\cocheras_y_recintos_SS_PB_EP.geojson")
OSM_WGS84 = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\B_ENTORNO\B5_osm_entorno_wgs84.geojson")
OSM_RAW = ROOT / r"_ground\relevamiento_v100\osm_topografia_450m.json"
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_integral_v113.blend"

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


def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if abs(x1 - x0) < 1e-4 or abs(y1 - y0) < 1e-4 or abs(z1 - z0) < 1e-4:
        return
    xa, xb = (x0, x1) if x0 < x1 else (x1, x0)
    ya, yb = (y0, y1) if y0 < y1 else (y1, y0)
    za, zb = (z0, z1) if z0 < z1 else (z1, z0)
    vs = [
        bm.verts.new((xa, ya, za)), bm.verts.new((xb, ya, za)),
        bm.verts.new((xb, yb, za)), bm.verts.new((xa, yb, za)),
        bm.verts.new((xa, ya, zb)), bm.verts.new((xb, ya, zb)),
        bm.verts.new((xb, yb, zb)), bm.verts.new((xa, yb, zb)),
    ]
    for fi in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
        f = bm.faces.new((vs[fi[0]], vs[fi[1]], vs[fi[2]], vs[fi[3]]))
        f.material_index = mat_idx


def add_poly(bm, pts_xy: list[tuple[float, float]], z0: float, z1: float, mat_idx: int = 0):
    if len(pts_xy) < 3:
        return
    n = len(pts_xy)
    vbot = [bm.verts.new((float(x), float(y), z0)) for x, y in pts_xy]
    vtop = [bm.verts.new((float(x), float(y), z1)) for x, y in pts_xy]
    for fverts in (vbot[::-1], vtop):
        try:
            f = bm.faces.new(fverts)
            f.material_index = mat_idx
        except ValueError:
            pass
    for i in range(n):
        j = (i + 1) % n
        try:
            f = bm.faces.new((vbot[i], vbot[j], vtop[j], vtop[i]))
            f.material_index = mat_idx
        except ValueError:
            pass


def add_cyl_fast(bm, x, y, z0, z1, r, segs=12, mat_idx=0):
    pts = [(x + math.cos(2 * math.pi * k / segs) * r, y + math.sin(2 * math.pi * k / segs) * r) for k in range(segs)]
    add_poly(bm, pts, z0, z1, mat_idx)


def add_sloped_quad(bm, x0, x1, y0, y1, z_y0, z_y1, thick=0.22, mat_idx=1):
    """Sloped slab along Y (e.g. Calle Beato Roque Gonzalez sloping North)."""
    pts = [
        (x0, y0, z_y0 - thick), (x1, y0, z_y0 - thick), (x1, y1, z_y1 - thick), (x0, y1, z_y1 - thick),
        (x0, y0, z_y0),         (x1, y0, z_y0),         (x1, y1, z_y1),         (x0, y1, z_y1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
        f = bm.faces.new((vs[fi[0]], vs[fi[1]], vs[fi[2]], vs[fi[3]]))
        f.material_index = mat_idx


def add_ramp_x(bm, x0, x1, y0, y1, z_x0, z_x1, thick=0.22, mat_idx=1):
    pts = [
        (x0, y0, z_x0 - thick), (x1, y0, z_x1 - thick), (x1, y1, z_x1 - thick), (x0, y1, z_x0 - thick),
        (x0, y0, z_x0),         (x1, y0, z_x1),         (x1, y1, z_x1),         (x0, y1, z_x0),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
        f = bm.faces.new((vs[fi[0]], vs[fi[1]], vs[fi[2]], vs[fi[3]]))
        f.material_index = mat_idx


def add_strut_fast(bm, p0: Vector, p1: Vector, r: float, mat_idx: int = 1):
    vec = p1 - p0
    L = vec.length
    if L < 0.05:
        return
    u = vec.normalized()
    ref = Vector((0, 0, 1)) if abs(u.z) < 0.9 else Vector((1, 0, 0))
    a = u.cross(ref).normalized() * r
    b = u.cross(a).normalized() * r
    ring0 = [bm.verts.new(p0 + a * math.cos(k * math.pi / 3) + b * math.sin(k * math.pi / 3)) for k in range(6)]
    ring1 = [bm.verts.new(p1 + a * math.cos(k * math.pi / 3) + b * math.sin(k * math.pi / 3)) for k in range(6)]
    for k in range(6):
        kn = (k + 1) % 6
        f = bm.faces.new((ring0[k], ring0[kn], ring1[kn], ring1[k]))
        f.material_index = mat_idx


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
    print(f"[V113] {fname}: {len(me.polygons)} polys, {outp.stat().st_size / 1024:.1f} KB")
    return obj


def build_shoreline_and_anfi_field(osm_doc: dict):
    shore_segs = []
    anfi_stage_c = None
    anfi_bowl_poly = None
    for feat in osm_doc["features"]:
        capa = feat["properties"].get("capa", "")
        kn = str(feat["properties"].get("nombre", "")).lower()
        if capa == "costanera_river_parana_shorelines":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
            for i in range(len(pts) - 1):
                shore_segs.append((pts[i], pts[i + 1]))
        elif feat["geometry"]["type"] == "Polygon" and "anfiteatro_escenario" in kn:
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            anfi_stage_c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        elif feat["geometry"]["type"] == "Polygon" and "anfiteatro_perimetro" in kn:
            anfi_bowl_poly = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]

    def point_in_poly(px, py, poly):
        inside = False
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) + 1e-9) + xi):
                inside = not inside
            j = i
        return inside

    def signed_dist_land(px: float, py: float) -> float:
        best_d2, best_q = 1e18, (px, py)
        for (ax, ay), (bx, by) in shore_segs:
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy
            t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2)) if l2 > 1e-6 else 0.0
            qx, qy = ax + t * vx, ay + t * vy
            d2 = (px - qx) ** 2 + (py - qy) ** 2
            if d2 < best_d2:
                best_d2, best_q = d2, (qx, qy)
        d = math.sqrt(best_d2)
        dot_land = (px - best_q[0]) * (-0.45) + (py - best_q[1]) * (-0.89)
        return d if dot_land >= 0 else -d

    def street_z_roque(py: float) -> float:
        """Calle Beato Roque Gonzalez slopes continuously North from 0.00 (Y<=0) to -1.35 (Y>=16) and drops past Y=24."""
        if py <= 0.0:
            return 0.00
        if py <= 16.5:
            return -1.35 * (py / 16.5)
        if py <= 26.0:
            return -1.35 - 0.55 * ((py - 16.5) / 9.5)
        return -1.90

    def terrain_z(px: float, py: float) -> float:
        # Sloped Calle Beato Roque Gonzalez & tower lot plateau
        if 28.0 <= px <= 48.0 and -12.0 <= py <= 26.0:
            return street_z_roque(py)
        if -18.0 <= px < 28.0 and -16.0 <= py <= 20.0:
            return -1.35
        # Excavate amphitheater bowl cleanly so grass NEVER pokes through the concrete tiers!
        if anfi_bowl_poly and anfi_stage_c and point_in_poly(px, py, anfi_bowl_poly):
            r = math.hypot(px - anfi_stage_c[0], py - anfi_stage_c[1])
            # Depress terrain 2.0 m below concrete bowl tiers so concrete tiers sit cleanly proud!
            t = max(0.0, min(1.0, (r - 18.0) / 42.0))
            return -15.2 * (1.0 - t) + (-3.8) * t
        d = signed_dist_land(px, py)
        if d <= 0.0:
            return -19.20
        if d <= 8.0:
            t = d / 8.0
            return -17.70 * (1.0 - t) + (-16.00) * t
        if d <= 36.0:
            return -16.00
        if d <= 86.0:
            t = (d - 36.0) / 50.0
            s = t * t * (3.0 - 2.0 * t)
            return -16.00 * (1.0 - s) + (-1.35) * s
        return -1.35

    return signed_dist_land, terrain_z, street_z_roque, anfi_stage_c, anfi_bowl_poly


def main():
    data = json.loads(GEOM_JSON.read_text(encoding="utf-8"))
    npt, env, cols_ha, cores = data["niveles_npt"], data["tower_envelope"], data["columns_ha_planta_tipo"], data["vertical_cores_plumb"]
    cocina, balcon, btec, tz = data["cocina_v109"], data["balcon_v109"], data["balcon_tecnico_sur"], data["terraza_p14_v109"]
    x_min, x_mid, x_max = env["x_min"], env["x_mid"], env["x_max"]
    y_s, y_gl, y_be = env["y_south"], env["y_north_glazing"], env["y_balcony_edge"]
    rail_h, step_z = env["balcony_railing_pure_glass_h"], npt["paso_piso_tipo_m"]

    # Exact lateral openings verified from F08_acceso_zoom.png + 02 CARPINTERIAS KURI (02/12/2026)
    # V1 Bano: 0.80 x 1.30 (sill 1.10..2.40) | V2 Dormitorio: 2.18 x 2.37 (sill 0.08..2.44 WITH solid horizontal transom at 1.06!)
    # PV1 Estar: 3.07 x 2.44 (sill 0.04..2.44 with side vertical mullion)
    exact_lat_ops = [
        {"id": "V1_bano_master", "y0": 0.51, "y1": 1.31, "sill": 1.10, "head": 2.40, "type": "V1"},
        {"id": "V2_master_suite", "y0": 2.95, "y1": 5.13, "sill": 0.08, "head": 2.44, "type": "V2"},
        {"id": "V1_bano_sec", "y0": 5.85, "y1": 6.65, "sill": 1.10, "head": 2.40, "type": "V1"},
        {"id": "V2_dorm2", "y0": 7.20, "y1": 9.38, "sill": 0.08, "head": 2.44, "type": "V2"},
        {"id": "PV1_living", "y0": 10.77, "y1": 13.84, "sill": 0.04, "head": 2.44, "type": "PV1"},
    ]

    muros_doc = json.loads(MUROS_GJ.read_text(encoding="utf-8"))
    puertas_doc = json.loads(PUERTAS_GJ.read_text(encoding="utf-8"))
    coch_doc = json.loads(COCHERAS_GJ.read_text(encoding="utf-8"))
    osm_doc = json.loads(OSM_WGS84.read_text(encoding="utf-8"))
    osm_raw = json.loads(OSM_RAW.read_text(encoding="utf-8"))

    signed_dist_land, terrain_z, street_z_roque, anfi_stage_c, anfi_bowl_poly = build_shoreline_and_anfi_field(osm_doc)

    # Interior-only HSV walls (strictly inside perimeter x_min+0.24..x_max-0.24, y_s+0.24..y_gl-0.18)
    # so perimeter exterior walls are built gap-free directly to exact window frames! ZERO GAPS + ZERO DOUBLE WALLS!
    interior_wall_polys = []
    for f in muros_doc["features"]:
        if f["properties"].get("tipo") == "muro_mamposteria":
            ring = f["geometry"]["coordinates"][0]
            pts = [(p[0], p[1]) for p in (ring[:-1] if ring[0] == ring[-1] else ring)]
            if len(pts) < 3:
                continue
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            # Exclude outer East/West/South envelope strips (rebuilt flush to exact window frames below!)
            if max(xs) < x_min + 0.30 or min(xs) > x_max - 0.30 or max(ys) < y_s + 0.30:
                continue
            interior_wall_polys.append(pts)

    door_specs = [(f["id"], f["geometry"]["coordinates"][0], f["geometry"]["coordinates"][1], float(f["properties"].get("alto_vano_m", 2.20))) for f in puertas_doc["features"]]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    col_all = bpy.data.collections.new("Torre_Edmon_Integral_V113")
    scene.collection.children.link(col_all)

    mats = [
        make_mat("M_IvoryPlaster", "#EDE6DB", 0.0, 0.72),          # 0
        make_mat("M_ConcreteHA", "#96928A", 0.0, 0.80),            # 1
        make_mat("M_OakSoffit", "#A98F71", 0.0, 0.45),             # 2
        make_mat("M_AluarA40Black", "#16181C", 0.85, 0.28),        # 3
        make_mat("M_GlassRail", "#B8DDE0", 0.0, 0.04, alpha=0.32), # 4
        make_mat("M_GlassWin", "#7EAEC2", 0.0, 0.06, alpha=0.42),  # 5
        make_mat("M_OakFloor", "#C8AB87", 0.0, 0.42),              # 6
        make_mat("M_WallInterior", "#EBE5DC", 0.0, 0.78),          # 7
        make_mat("M_Calacatta", "#F3F0EA", 0.0, 0.22),             # 8
        make_mat("M_WalnutWood", "#5B3C26", 0.0, 0.46),            # 9
        make_mat("M_Inox", "#C8CFD5", 0.92, 0.20),                 # 10
        make_mat("M_Refractory", "#3A281E", 0.0, 0.90),            # 11
        make_mat("M_Travertine", "#D8C9B4", 0.0, 0.58),            # 12
        make_mat("M_PoolWater", "#15A5C6", 0.0, 0.04, alpha=0.82), # 13
        make_mat("M_PoolTile", "#1A7692", 0.0, 0.35),              # 14
        make_mat("M_GymRubber", "#23262B", 0.0, 0.86),             # 15
        make_mat("M_GymSteel", "#1C2026", 0.82, 0.30),             # 16
        make_mat("M_GymAccent", "#C85A32", 0.15, 0.45),            # 17
        make_mat("M_GymMirror", "#C6D5DC", 0.96, 0.05),            # 18
        make_mat("M_ParkYellow", "#E6B83A", 0.0, 0.70),            # 19
        make_mat("M_BarrancaGreen", "#49653E", 0.0, 0.90),         # 20
        make_mat("M_BasaltTalud", "#4E4A45", 0.0, 0.88),           # 21
        make_mat("M_RoadAsphalt", "#34383E", 0.0, 0.84),           # 22
        make_mat("M_CostaneraMedian", "#5A8048", 0.0, 0.86),       # 23
        make_mat("M_PromenadeStone", "#C6C0B4", 0.0, 0.76),        # 24
        make_mat("M_AnfiConcrete", "#B4AFA4", 0.0, 0.82),          # 25
        make_mat("M_AnfiStageFloor", "#868279", 0.0, 0.78),        # 26
        make_mat("M_CivicBldg", "#DDD4C5", 0.0, 0.74),             # 27
        make_mat("M_Neighbor", "#CAC6BE", 0.0, 0.78),              # 28
        make_mat("M_LinderoBrick", "#9D5B45", 0.0, 0.82),          # 29
        make_mat("M_TreeFoliage", "#365B2F", 0.0, 0.84),           # 30
        make_mat("M_TreeTrunk", "#5B432C", 0.0, 0.90),             # 31
        make_mat("M_RiverParana", "#1E516B", 0.08, 0.10),          # 32
        make_mat("M_ParaguayShore", "#526E47", 0.0, 0.88),         # 33
        make_mat("M_SteelRail", "#2B3038", 0.80, 0.35),            # 34
        make_mat("M_FurnitureCream", "#DFD6C7", 0.0, 0.82),        # 35
        make_mat("M_GateLouverDark", "#2A2E35", 0.75, 0.38),       # 36: portones vehiculares lamas oscuras
        make_mat("M_GlassFrosted", "#CFE0E6", 0.0, 0.25, alpha=0.55), # 37: cerco vidrio translucido acceso
    ]

    # =========================================================================
    # GLB 1: TORRE EDMON INTEGRAL V113 (SIN GAPS, ACCESO 414 REAL, SUR SIMPLE, TERRAZA CURVA + PERGOLA)
    # =========================================================================
    bm_t = bmesh.new()

    # 1A. BASAMENTO EN "L" + ACCESO FRONTAL ESTE COMPLETO (F08_acceso_zoom.png)
    for z_fl, th in [(npt["SS"], 0.35), (npt["PB"], 0.30)]:
        add_box(bm_t, -11.50, 28.91, 0.00, 17.30, z_fl - th, z_fl, 1)
        add_box(bm_t, -11.50, 2.46, -8.22, 0.00, z_fl - th, z_fl, 1)
    add_box(bm_t, -11.50, 19.50, 0.00, 17.30, npt["EP"] - 0.25, npt["EP"], 1)
    add_box(bm_t, -11.50, 2.46, -8.22, 0.00, npt["EP"] - 0.25, npt["EP"], 1)
    add_box(bm_t, -11.50, -11.20, -8.22, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, -11.50, 2.46, -8.22, -7.92, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 2.16, 2.46, -8.22, 0.00, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 2.46, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, -11.50, 20.00, 17.00, 17.30, npt["SS"], npt["P1"], 0)
    add_ramp_x(bm_t, 12.00, 33.80, 0.30, 3.30, npt["EP"], 0.00, 0.22, 1)
    add_ramp_x(bm_t, 24.00, 33.80, 17.00, 23.60, npt["SS"], -1.35, 0.22, 1)

    # --- FACHADA ACCESO ESTE (X = 28.35..34.4, Y = 0.0..24.2) FIEL A F08_acceso_zoom.png ---
    # 1) Porton #1 Sur (Y = 0.20..3.45, Z = 0.00..2.55) -> Ingreso vehicular rampa +2.80 EP
    add_box(bm_t, 28.35, 33.80, 0.00, 0.30, 0.00, 5.72, 0)
    add_box(bm_t, 28.35, 33.80, 3.45, 3.80, 0.00, 5.72, 0)
    add_box(bm_t, 33.30, 33.85, 0.30, 3.45, 2.55, 2.85, 0)  # dintel porton #1
    add_box(bm_t, 33.45, 33.65, 0.32, 3.43, 0.00, 2.55, 36) # hoja porton #1
    for sl in range(10):
        add_box(bm_t, 33.64, 33.72, 0.34, 3.41, 0.15 + sl * 0.23, 0.21 + sl * 0.23, 3)  # lamas horizontales
    # Ventanal EP sobre Porton #1 (Z = 2.85..5.40)
    add_box(bm_t, 33.50, 33.58, 0.35, 3.40, 2.85, 5.35, 5)
    add_box(bm_t, 33.46, 33.62, 0.30, 0.38, 2.85, 5.40, 3)
    add_box(bm_t, 33.46, 33.62, 1.84, 1.92, 2.85, 5.40, 3)
    add_box(bm_t, 33.46, 33.62, 3.37, 3.45, 2.85, 5.40, 3)
    add_box(bm_t, 33.30, 33.85, 0.30, 3.45, 5.35, 5.72, 0)

    # 2) Cerco vidriado translucido + patio Arbol Patrimonial (Y = 3.80..11.20)
    for k in range(5):
        cy0 = 3.90 + k * 1.44
        add_box(bm_t, 33.55, 33.62, cy0, cy0 + 1.38, 0.00, 2.15, 37)
        add_box(bm_t, 33.52, 33.66, cy0, cy0 + 0.06, 0.00, 2.20, 3)
    add_box(bm_t, 33.52, 33.66, 3.90, 11.10, 2.14, 2.20, 3)

    # 3) Frente Vidriado Doble Altura del Hall PB (X = 28.35..33.80, Y = 11.20..16.50, Z = 0.00..5.72)
    add_box(bm_t, 28.35, 33.80, 11.20, 16.50, 5.28, 5.72, 0)  # losa portico superior
    add_box(bm_t, 28.35, 33.80, 11.20, 16.50, -0.30, 0.00, 24) # plataforma hall PB 0.00
    add_box(bm_t, 30.80, 30.92, 11.25, 16.45, 0.00, 5.28, 5)   # gran frente vidriado doble altura
    for k in range(6):
        my = 11.25 + k * (5.20 / 5.0)
        add_box(bm_t, 30.76, 30.98, my - 0.04, my + 0.04, 0.00, 5.28, 3)
    add_box(bm_t, 30.76, 30.98, 11.25, 16.45, 2.45, 2.53, 3)   # travesano horizontal puertas hall
    add_box(bm_t, 30.76, 30.98, 11.25, 16.45, 5.20, 5.28, 3)

    # 4) ESCALINATA EN DEGRADE DE 7 ESCALONES (siguiendo la pendiente de la calle 0.00 -> -1.35 m!)
    for st in range(7):
        z_st = -0.19 * (st + 1)
        x_st0 = 33.80 + st * 0.34
        x_st1 = x_st0 + 0.36
        # Cada escalon inferior arranca mas hacia el Norte (en degrade siguiendo street_z_roque!)
        y_st0 = 4.20 + st * 1.15
        y_st1 = 16.55
        add_box(bm_t, x_st0, x_st1, y_st0, y_st1, z_st - 0.20, z_st, 24)

    # 5) PORTONES #2 (PB) Y #3 (SS) NORTE APAREADOS A NIVEL -1.35 m (Y = 16.65..24.10) + terraza verde arriba!
    add_box(bm_t, 28.35, 33.80, 16.55, 24.20, 1.30, 1.65, 0)    # techo cocheras frontales (terraza verde)
    add_box(bm_t, 28.60, 33.60, 16.75, 24.00, 1.65, 1.85, 23)   # jardinera verde sobre portones #2/#3
    add_box(bm_t, 33.30, 33.80, 16.55, 16.85, -1.45, 1.65, 0)   # pilar izquierdo porton #2
    add_box(bm_t, 33.30, 33.80, 20.15, 20.55, -1.45, 1.65, 0)   # pilar central entre #2 y #3
    add_box(bm_t, 33.30, 33.80, 23.85, 24.20, -1.45, 1.65, 0)   # pilar derecho porton #3
    for gy0, gy1 in [(16.85, 20.15), (20.55, 23.85)]:
        add_box(bm_t, 33.48, 33.66, gy0, gy1, -1.40, 1.28, 36)  # cuerpo porton oscuro
        for sl in range(11):
            add_box(bm_t, 33.65, 33.73, gy0 + 0.04, gy1 - 0.04, -1.25 + sl * 0.23, -1.19 + sl * 0.23, 3)

    # 55 Cocheras demarcadas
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
        add_box(bm_t, x0, x1, y0, y0 + 0.08, zc + 0.01, zc + 0.03, 19)
        add_box(bm_t, x0, x1, y1 - 0.08, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_t, x0, x0 + 0.08, y0, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_t, x1 - 0.08, x1, y0, y1, zc + 0.01, zc + 0.03, 19)

    # 1B. 21 COLUMNAS + 4 NUCLEOS HUECOS + ESCALERA REAL 13 PISOS
    for col in cols_ha:
        add_box(bm_t, col["x_range"][0], col["x_range"][1], col["y_range"][0], col["y_range"][1], npt["SS"], npt["TECHO_P13"], 1)
    for cname, cinfo in cores.items():
        cx0, cx1, cy0, cy1 = cinfo["x_range"][0], cinfo["x_range"][1], cinfo["y_range"][0], cinfo["y_range"][1]
        z_top = npt["TANQUE_TECHO"] if cname in ("escalera_presurizada", "ascensor_servicio") else npt["REMATE_CUBIERTA"]
        add_hollow_core(bm_t, cx0, cx1, cy0, cy1, npt["SS"], npt["P1"], None, 1.0, 2.2, 1)
        for i in range(1, 14):
            zi = npt[f"P{i}"]
            df = "E" if cname in ("ascensor_a", "ascensor_servicio") else "W"
            dw = 1.20 if cname == "ascensor_servicio" else (1.00 if cname == "escalera_presurizada" else 0.90)
            add_hollow_core(bm_t, cx0, cx1, cy0, cy1, zi, zi + step_z, df, dw, 2.20, 1)
            if cname != "escalera_presurizada":
                ym = (cy0 + cy1) * 0.5
                xd = (cx1 - 0.12) if df == "E" else (cx0 + 0.12)
                add_box(bm_t, xd - 0.03, xd + 0.03, ym - dw * 0.48, ym + dw * 0.48, zi + 0.03, zi + 2.18, 10)
        p14f = "E" if cname == "ascensor_servicio" else ("W" if cname == "escalera_presurizada" else None)
        add_hollow_core(bm_t, cx0, cx1, cy0, cy1, npt["TECHO_P13"], z_top, p14f, 1.20 if cname == "ascensor_servicio" else 1.00, 2.20, 1)
        add_box(bm_t, cx0, cx1, cy0, cy1, z_top - 0.24, z_top, 0)  # tapa superior sellada del nucleo

    esc = cores["escalera_presurizada"]
    ex0, ex1, ey0, ey1 = esc["x_range"][0] + 0.24, esc["x_range"][1] - 0.24, esc["y_range"][0] + 0.24, esc["y_range"][1] - 0.24
    ymid = (ey0 + ey1) * 0.5
    for i in range(1, 14):
        zi = npt[f"P{i}"]
        for s in range(9):
            sx0 = ex0 + 0.95 + s * 0.26
            add_box(bm_t, sx0, sx0 + 0.26, ey0, ymid - 0.04, zi + s * 0.17, zi + (s + 1) * 0.17, 1)
        add_box(bm_t, ex1 - 1.15, ex1, ey0, ey1, zi + 1.38, zi + 1.53, 1)
        for s in range(9):
            sx1 = ex1 - 1.15 - s * 0.26
            add_box(bm_t, sx1 - 0.26, sx1, ymid + 0.04, ey1, zi + 1.53 + s * 0.17, zi + 1.53 + (s + 1) * 0.17, 1)

    # 1C. LOSAS + 13 PISOS COMPLETOS SIN GAPS (PERIMETRO EXACTO + TABIQUES INTERIORES + CARA SUR VENTANA SIMPLE)
    for z_fl in [npt[f"P{i}"] for i in range(1, 14)] + [npt["TECHO_P13"]]:
        z_bot = z_fl - 0.32
        add_box(bm_t, x_min, x_max, btec["y_range"][1], y_gl, z_bot, z_fl, 0)
        add_box(bm_t, x_min, btec["x_range"][0], y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm_t, btec["x_range"][1], x_max, y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm_t, btec["x_range"][0], btec["x_range"][1], y_s, btec["y_range"][1], z_bot + 0.08, z_fl, 1)
        add_box(bm_t, x_min, x_mid - 0.85, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_t, x_mid + 0.85, x_max, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_t, x_mid - 0.85, x_mid + 0.85, y_gl - 0.40, y_gl + 0.15, z_fl - 0.40, z_fl, 0)

    for i in range(1, 14):
        z0, z1 = npt[f"P{i}"], npt[f"P{i}"] + 2.74
        z_ceil = z0 + step_z - 0.40

        # Piso interior roble
        add_box(bm_t, x_min + 0.18, x_max - 0.18, btec["y_range"][1], y_gl - 0.04, z0, z0 + 0.03, 6)
        add_box(bm_t, x_min + 0.18, btec["x_range"][0] - 0.05, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)
        add_box(bm_t, btec["x_range"][1] + 0.05, x_max - 0.18, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)

        # Tabiques interiores HSV reales (sin perimetros duplicados!)
        for pts in interior_wall_polys:
            add_poly(bm_t, pts, z0 + 0.03, z1, 7)

        # FACHADA SUR MEDIANERA CIEGA (100% sellada sin gaps!)
        add_box(bm_t, x_min, btec["x_range"][0], y_s, y_s + 0.22, z0, z1, 0)
        add_box(bm_t, btec["x_range"][1], x_max, y_s, y_s + 0.22, z0, z1, 0)

        # FACHADA SUR DE SERVICIO (Y = 4.19): MURO SOLIDO + VENTANA SIMPLE (1.20x1.10, alfeizar 1.10..2.20)
        # SIN puerta-ventana, SIN balcon saliente ni baranda vidriada (antepecho tecnico macizo #EDE6DB!)
        add_box(bm_t, 12.94, 13.30, 4.12, 4.32, z0, z1, 0)
        add_box(bm_t, 14.50, 14.85, 4.12, 4.32, z0, z1, 0)
        add_box(bm_t, 13.30, 14.50, 4.12, 4.32, z0, z0 + 1.10, 0)      # antepecho macizo
        add_box(bm_t, 13.30, 14.50, 4.12, 4.32, z0 + 2.20, z1, 0)      # dintel macizo
        add_box(bm_t, 13.30, 14.50, 4.20, 4.24, z0 + 1.10, z0 + 2.20, 5)  # ventana simple
        add_box(bm_t, 13.30, 13.36, 4.17, 4.27, z0 + 1.10, z0 + 2.20, 3)
        add_box(bm_t, 14.44, 14.50, 4.17, 4.27, z0 + 1.10, z0 + 2.20, 3)
        add_box(bm_t, 13.30, 14.50, 4.17, 4.27, z0 + 1.10, z0 + 1.16, 3)
        add_box(bm_t, 13.30, 14.50, 4.17, 4.27, z0 + 2.14, z0 + 2.20, 3)
        # Antepecho macizo bajo (#EDE6DB, 0.90m, CERO vidrio!) en borde Sur del receso tecnico
        add_box(bm_t, btec["x_range"][0], btec["x_range"][1], 0.02, 0.18, z0, z0 + 0.90, 0)

        # Paredes laterales del receso tecnico Sur con ventanas V4 (1.60m) perfectamente adjuntadas sin gaps
        for xb0, xb1 in [(btec["x_range"][0] - 0.20, btec["x_range"][0]), (btec["x_range"][1], btec["x_range"][1] + 0.20)]:
            add_box(bm_t, xb0, xb1, y_s, 0.70, z0, z1, 0)
            add_box(bm_t, xb0, xb1, 0.70, 2.30, z0, z0 + 1.10, 0)
            add_box(bm_t, xb0, xb1, 0.70, 2.30, z0 + 2.40, z1, 0)
            xm = (xb0 + xb1) * 0.5
            add_box(bm_t, xm - 0.02, xm + 0.02, 0.70, 2.30, z0 + 1.10, z0 + 2.40, 5)
            add_box(bm_t, xm - 0.04, xm + 0.04, 0.70, 0.76, z0 + 1.10, z0 + 2.40, 3)
            add_box(bm_t, xm - 0.04, xm + 0.04, 2.24, 2.30, z0 + 1.10, z0 + 2.40, 3)
            add_box(bm_t, xm - 0.04, xm + 0.04, 0.70, 2.30, z0 + 1.10, z0 + 1.16, 3)
            add_box(bm_t, xm - 0.04, xm + 0.04, 0.70, 2.30, z0 + 2.34, z0 + 2.40, 3)
            add_box(bm_t, xb0, xb1, 2.30, btec["y_range"][1], z0, z1, 0)

        # FACHADAS LATERALES ESTE Y OESTE SIN GAPS (muros exactos entre vanos + marcos V1/V2/PV1 de F08!)
        for x_lat, x_in in [(x_min, x_min + 0.22), (x_max - 0.22, x_max)]:
            cur_y = y_s
            xm = (x_lat + x_in) * 0.5
            for op in exact_lat_ops:
                oy0, oy1, s_z, h_z, tp = op["y0"], op["y1"], op["sill"], op["head"], op["type"]
                if oy0 > cur_y:
                    add_box(bm_t, x_lat, x_in, cur_y, oy0, z0, z1, 0)
                add_box(bm_t, x_lat, x_in, oy0, oy1, z0, z0 + s_z, 0)
                add_box(bm_t, x_lat, x_in, oy0, oy1, z0 + h_z, z1, 0)
                # Vidrio + marco perimetral ajustado al milimetro sin gaps
                add_box(bm_t, xm - 0.02, xm + 0.02, oy0, oy1, z0 + s_z, z0 + h_z, 5)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy0 + 0.07, z0 + s_z, z0 + h_z, 3)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy1 - 0.07, oy1, z0 + s_z, z0 + h_z, 3)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy1, z0 + s_z, z0 + s_z + 0.07, 3)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy1, z0 + h_z - 0.07, z0 + h_z, 3)
                if tp == "V2":
                    # Travesano horizontal solido a +1.06 m (pano fijo inferior) + montante central vertical (F08!)
                    add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy1, z0 + 1.03, z0 + 1.11, 3)
                    ymid_w = (oy0 + oy1) * 0.5
                    add_box(bm_t, xm - 0.04, xm + 0.04, ymid_w - 0.035, ymid_w + 0.035, z0 + 1.06, z0 + h_z, 3)
                elif tp == "PV1":
                    # Division hoja corrediza principal + lateral angosta (F08!)
                    ysp = oy1 - 0.72
                    add_box(bm_t, xm - 0.04, xm + 0.04, ysp - 0.035, ysp + 0.035, z0 + s_z, z0 + h_z, 3)
                    add_box(bm_t, xm - 0.04, xm + 0.04, ysp, oy1, z0 + 1.04, z0 + 1.10, 3)
                cur_y = oy1
            if cur_y < y_gl:
                add_box(bm_t, x_lat, x_in, cur_y, y_gl, z0, z1, 0)

        # Espina central Norte con 2 ventanitas cuadradas V3 (observadas en F09_vista_norte.png)
        add_box(bm_t, x_mid - 1.05, x_mid + 1.05, y_gl - 0.20, y_gl, z0, z0 + 1.15, 0)
        add_box(bm_t, x_mid - 1.05, x_mid + 1.05, y_gl - 0.20, y_gl, z0 + 2.15, z1, 0)
        add_box(bm_t, x_mid - 0.16, x_mid + 0.16, y_gl - 0.20, y_gl, z0 + 1.15, z0 + 2.15, 0)
        for vx0, vx1 in [(x_mid - 0.96, x_mid - 0.20), (x_mid + 0.20, x_mid + 0.96)]:
            add_box(bm_t, vx0, vx1, y_gl - 0.12, y_gl - 0.08, z0 + 1.15, z0 + 2.15, 5)
            add_box(bm_t, vx0, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 1.15, z0 + 1.21, 3)
            add_box(bm_t, vx0, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 2.09, z0 + 2.15, 3)

        # Frente vidriado Norte + plafones roble + barandas 100% cristal 1.11m
        for wx0, wx1 in [(x_min + 0.22, x_mid - 1.05), (x_mid + 1.05, x_max - 0.22)]:
            add_box(bm_t, wx0, wx1, y_gl - 0.05, y_gl, z0 + 0.04, z0 + 2.42, 5)
            add_box(bm_t, wx0, wx1, y_gl - 0.14, y_gl + 0.02, z0 + 2.42, z1, 0)
            add_box(bm_t, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0, z0 + 0.06, 3)
            add_box(bm_t, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0 + 2.36, z0 + 2.42, 3)
            for k in range(8):
                mx = wx0 + (wx1 - wx0) * (k / 7.0)
                add_box(bm_t, mx - 0.03, mx + 0.03, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)
        add_box(bm_t, x_min + 0.08, x_mid - 0.90, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_t, x_mid + 0.90, x_max - 0.08, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_t, x_min, x_mid - 0.85, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_t, x_min + 0.015, x_min + 0.04, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        add_box(bm_t, x_mid + 0.85, x_max, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_t, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)

        # Puertas interiores con dinteles + marcos completos sin gaps
        for did, p0, p1, dh in door_specs:
            if "BALCON_TEC" in did or "ASC_" in did:
                continue
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 0.2:
                continue
            ux, uy = dx / L, dy / L
            nx, ny = -uy * 0.065, ux * 0.065
            # Extender dintel 8 cm a cada lado para empotramiento limpio sin grietas
            q0 = (p0[0] - ux * 0.08, p0[1] - uy * 0.08)
            q1 = (p1[0] + ux * 0.08, p1[1] + uy * 0.08)
            add_poly(bm_t, [(q0[0]-nx, q0[1]-ny), (q1[0]-nx, q1[1]-ny), (q1[0]+nx, q1[1]+ny), (q0[0]+nx, q0[1]+ny)], z0 + dh, z1, 7)
            for px, py in (p0, p1):
                add_box(bm_t, px - 0.045, px + 0.045, py - 0.045, py + 0.045, z0 + 0.03, z0 + dh, 9)
            ang = math.atan2(dy, dx) + math.radians(22.0)
            lx1, ly1 = p0[0] + math.cos(ang) * (L - 0.06), p0[1] + math.sin(ang) * (L - 0.06)
            lnx, lny = -math.sin(ang) * 0.022, math.cos(ang) * 0.022
            add_poly(bm_t, [(p0[0]-lnx, p0[1]-lny), (lx1-lnx, ly1-lny), (lx1+lnx, ly1+lny), (p0[0]+lnx, p0[1]+lny)], z0 + 0.04, z0 + dh - 0.02, 9)

        # Cocina lineal + barra/isla 0.74m + HE + parrillas + barra/isla balcon 0.88m
        for ukey in ("unidad_A", "unidad_B"):
            c = cocina[ukey]
            m, b, h = c["mesada_lineal"], c["barra_desayunadora"], c["nicho_heladera_HE"]
            mx0, mx1, my0, my1 = m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1]
            add_box(bm_t, mx0, mx1, my0, my1, z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_t, mx0, mx1, my0, my1, z0 + 0.86, z0 + 0.91, 8)
            add_box(bm_t, mx0, mx1, my0, my1, z0 + 1.55, z0 + 2.42, 9)
            add_box(bm_t, mx0 + 0.08, mx1 - 0.08, 12.20, 13.05, z0 + 0.90, z0 + 0.925, 10)
            add_box(bm_t, mx0 + 0.08, mx1 - 0.08, 11.10, 11.75, z0 + 0.91, z0 + 0.935, 3)
            bx0, bx1, by0, by1 = b["x_range"][0], b["x_range"][1], b["y_range"][0], b["y_range"][1]
            add_box(bm_t, bx0, bx1, by0, by1, z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_t, bx0 - 0.04, bx1 + 0.04, by0, by1, z0 + 0.86, z0 + 0.92, 8)
            stx = (bx1 + 0.28) if ukey == "unidad_A" else (bx0 - 0.28)
            for sy in (by0 + 0.55, by1 - 0.55):
                add_cyl_fast(bm_t, stx, sy, z0 + 0.03, z0 + 0.66, 0.18, 10, 35)
            hx0, hx1, hy0, hy1 = h["x_range"][0], h["x_range"][1], h["y_range"][0], h["y_range"][1]
            add_box(bm_t, hx0 + 0.04, hx1 - 0.04, hy0 + 0.04, hy1 - 0.04, z0 + 0.03, z0 + 1.98, 10)
            add_box(bm_t, hx0 + 0.02, hx1 - 0.02, hy0 + 0.02, hy1 - 0.02, z0 + 2.02, z0 + 2.42, 9)

        for pkey, bkey in [("parrilla_A", "barra_exterior_A"), ("parrilla_B", "barra_exterior_B")]:
            p = balcon[pkey]
            px0, px1, py0, py1 = p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1]
            add_box(bm_t, px0, px1, py0, py1, z0, z0 + 0.90, 0)
            add_box(bm_t, px0 + 0.08, px1 - 0.08, py0 + 0.15, py1 - 0.12, z0 + 0.90, z0 + 1.55, 11)
            add_box(bm_t, px0, px1, py0, py1, z0 + 1.55, z_ceil, 0)
            add_box(bm_t, px0, px1, py1, min(py1 + 0.65, y_be - 0.35), z0 + 0.84, z0 + 0.90, 8)
            be = balcon[bkey]
            bx0, bx1, by0, by1 = be["x_range"][0], be["x_range"][1], be["y_range"][0], be["y_range"][1]
            add_box(bm_t, bx0, bx1, by0, by1, z0 + 0.86, z0 + 0.94, 8)
            add_box(bm_t, bx0 + 0.08, bx1 - 0.08, by0 + 0.08, by1 - 0.08, z0, z0 + 0.86, 9)
            stx = (bx1 + 0.28) if pkey == "parrilla_A" else (bx0 - 0.28)
            for sy in (by0 + 0.60, by1 - 0.60):
                add_cyl_fast(bm_t, stx, sy, z0, z0 + 0.66, 0.18, 10, 35)

    # 1D. TERRAZA P14 (F08_terraza_zoom.png: curva vertical Sur->techo + seccion pergola ligera sobre semicubierto)
    z_p13_top, z_tz, z_rem, z_tanq = npt["TECHO_P13"], npt["TERRAZA_P14"], npt["REMATE_CUBIERTA"], npt["TANQUE_TECHO"]
    p = tz["pileta_rectangular"]
    px0, px1, py0, py1 = p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1]
    se, so = tz["solarium_este"], tz["solarium_oeste"]
    add_box(bm_t, se["x_range"][0], se["x_range"][1], se["y_range"][0], se["y_range"][1], z_p13_top, z_tz, 12)
    add_box(bm_t, so["x_range"][0], so["x_range"][1], so["y_range"][0], so["y_range"][1], z_p13_top, z_tz, 12)
    add_box(bm_t, px0, px1, 10.08, py0, z_p13_top, z_tz, 12)
    add_box(bm_t, px0 - 0.15, px1 + 0.15, py1, p["borde_norte_exterior_y"], z_p13_top, z_tz, 0)
    add_box(bm_t, x_min, x_max, 0.46, 10.08, z_p13_top, z_tz, 12)
    z_pb = z_tz - p["profundidad_agua_m"]
    add_box(bm_t, px0, px1, py0, py1, z_pb - 0.15, z_pb, 14)
    add_box(bm_t, px0, px0 + 0.12, py0, py1, z_pb, z_tz, 14)
    add_box(bm_t, px1 - 0.12, px1, py0, py1, z_pb, z_tz, 14)
    add_box(bm_t, px0, px1, py0, py0 + 0.12, z_pb, z_tz, 14)
    add_box(bm_t, px0, px1, py1 - 0.12, py1, z_pb, z_tz, 14)
    add_box(bm_t, px0 + 0.12, px1 - 0.12, py0 + 0.12, py1 - 0.12, z_tz - 0.15, z_tz - 0.08, 13)
    for s in range(5):
        add_box(bm_t, px0 + 0.12 + s * 0.24, px0 + 0.36 + s * 0.24, py0 + 0.12, py0 + 1.40, z_pb, z_tz - 0.22 - s * 0.24, 14)
    for rx in (21.5, 24.5, 26.8, 2.2, 4.8, 7.5):
        add_box(bm_t, rx - 0.38, rx + 0.38, 11.4, 13.4, z_tz, z_tz + 0.32, 35)
    y_tz_n = p["borde_norte_exterior_y"]
    add_box(bm_t, x_min, x_max, y_tz_n - 0.03, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_min, x_min + 0.03, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_max - 0.03, x_max, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    for skey in ("semicubierto_este", "semicubierto_oeste"):
        for cx, cy in tz[skey]["columnas_circulares"]:
            add_cyl_fast(bm_t, cx, cy, z_tz, z_rem - 0.28, 0.15, 12, 0)
    for zkey in ("salon_o_gym_este", "quincho_oeste"):
        zb = tz[zkey]
        zx0, zx1, zy0, zy1 = zb["x_range"][0], zb["x_range"][1], zb["y_range"][0], zb["y_range"][1]
        add_box(bm_t, zx0, zx1, zy0, zy0 + 0.22, z_tz, z_rem - 0.28, 0)
        add_box(bm_t, zx0, zx0 + 0.20, zy0, zy1, z_tz, z_rem - 0.28, 0)
        add_box(bm_t, zx1 - 0.20, zx1, zy0, zy1, z_tz, z_rem - 0.28, 0)
        add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.32, 5)
        for k in range(5):
            mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
            add_box(bm_t, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.28, 3)
    qp = tz["quincho_oeste"]["parrilla_interior"]
    add_box(bm_t, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][1], z_tz, z_tz + 0.92, 8)
    add_box(bm_t, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][0] + 1.15, z_tz + 1.55, z_rem - 0.28, 0)
    add_box(bm_t, 16.90, 20.15, 0.46, 0.66, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 16.90, 17.08, 0.46, 2.70, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 18.45, 18.60, 0.46, 2.70, z_tz, z_rem - 0.28, 7)
    add_box(bm_t, 19.97, 20.15, 0.46, 2.70, z_tz, z_rem - 0.28, 0)
    cf = tz["cabina_filtro_pileta"]
    add_box(bm_t, cf["x_range"][0], cf["x_range"][1], cf["y_range"][0], cf["y_range"][1], z_tz, z_rem - 0.28, 0)

    # CUBIERTA TERRAZA P14 (F08_terraza_zoom.png):
    # - Losa solida cubriendo recintos cerrados (Y=0.46..6.87) con esquina curva vertical Sur
    add_box(bm_t, x_min, x_max, 0.46, 6.95, z_rem - 0.28, z_rem, 0)
    for k in range(5):
        ang = k * (math.pi * 0.5 / 5.0)
        cy = 0.46 - math.cos(ang) * 0.35 + 0.35
        cz = z_rem - 0.55 + math.sin(ang) * 0.55
        add_box(bm_t, x_min, x_max, cy - 0.14, cy + 0.14, cz - 0.14, cz + 0.14, 0)
    # - Seccion PERGOLA CALADA sobre el semicubierto bilateral (Y=6.95..10.15, marco perimetral + vigas esbeltas de sombra)
    add_box(bm_t, x_min, x_max, 9.95, 10.18, z_rem - 0.26, z_rem, 0)  # viga borde Norte semicubierto
    add_box(bm_t, x_min, x_min + 0.24, 6.95, 10.18, z_rem - 0.26, z_rem, 0)
    add_box(bm_t, x_max - 0.24, x_max, 6.95, 10.18, z_rem - 0.26, z_rem, 0)
    for bx_s in range(0, 14):
        vx = x_min + 0.65 + bx_s * 0.68
        if vx < 9.20:
            add_box(bm_t, vx, vx + 0.10, 6.95, 9.95, z_rem - 0.20, z_rem - 0.04, 2)  # listones pergola Oeste (sin cruce con nucleo)
    for bx_s in range(0, 14):
        vx = 19.70 + bx_s * 0.68
        if vx < x_max - 0.35:
            add_box(bm_t, vx, vx + 0.10, 6.95, 9.95, z_rem - 0.20, z_rem - 0.04, 2)  # listones pergola Este (sin cruce con nucleo)
    # Sala de maquinas + tanque estrictamente sobre el nucleo central (sin invadir la pergola!)
    add_box(bm_t, 11.40, 17.50, 3.60, 6.85, z_rem, z_tanq, 0)

    # Gym P14 equipamiento completo
    zg = z_tz
    add_box(bm_t, 20.38, 27.16, 0.70, 6.72, zg, zg + 0.03, 15)
    add_box(bm_t, 20.80, 26.80, 0.70, 0.74, zg + 0.15, zg + 2.35, 18)
    for tx in (21.35, 22.75, 24.15):
        add_box(bm_t, tx - 0.42, tx + 0.42, 4.45, 6.15, zg + 0.03, zg + 0.22, 16)
        add_box(bm_t, tx - 0.32, tx + 0.32, 4.55, 6.00, zg + 0.22, zg + 0.24, 15)
        add_box(bm_t, tx - 0.40, tx - 0.32, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm_t, tx + 0.32, tx + 0.40, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm_t, tx - 0.42, tx + 0.42, 5.75, 6.05, zg + 1.25, zg + 1.42, 16)
        add_box(bm_t, tx - 0.26, tx + 0.26, 5.74, 5.78, zg + 1.28, zg + 1.39, 17)
    for bx in (25.45, 26.45):
        add_box(bm_t, bx - 0.26, bx + 0.26, 4.85, 5.95, zg + 0.03, zg + 0.12, 16)
        add_cyl_fast(bm_t, bx, 5.70, zg + 0.15, zg + 0.65, 0.24, 10, 17)
        add_box(bm_t, bx - 0.05, bx + 0.05, 5.05, 5.15, zg + 0.12, zg + 0.95, 16)
        add_box(bm_t, bx - 0.12, bx + 0.12, 4.95, 5.22, zg + 0.95, zg + 1.02, 15)
        add_box(bm_t, bx - 0.05, bx + 0.05, 5.65, 5.75, zg + 0.12, zg + 1.08, 16)
        add_box(bm_t, bx - 0.28, bx + 0.28, 5.62, 5.78, zg + 1.08, zg + 1.14, 16)
    for px in (21.10, 22.50):
        for py in (1.05, 2.05):
            add_box(bm_t, px - 0.04, px + 0.04, py - 0.04, py + 0.04, zg + 0.03, zg + 2.25, 16)
    add_box(bm_t, 21.06, 22.54, 1.01, 1.09, zg + 2.18, zg + 2.26, 16)
    add_box(bm_t, 21.06, 22.54, 2.01, 2.09, zg + 2.18, zg + 2.26, 17)
    add_box(bm_t, 20.75, 22.85, 1.50, 1.55, zg + 1.15, zg + 1.20, 10)
    for dx in (20.85, 22.75):
        add_cyl_fast(bm_t, dx, 1.525, zg + 0.95, zg + 1.40, 0.20, 10, 15)
    for bnx in (23.75, 25.15):
        add_box(bm_t, bnx - 0.22, bnx + 0.22, 1.85, 3.05, zg + 0.03, zg + 0.42, 16)
        add_box(bm_t, bnx - 0.18, bnx + 0.18, 1.80, 3.10, zg + 0.42, zg + 0.50, 15)
    add_box(bm_t, 26.45, 26.95, 1.45, 3.75, zg + 0.03, zg + 0.82, 16)
    for k in range(8):
        add_cyl_fast(bm_t, 26.68, 1.60 + k * 0.28, zg + 0.82, zg + 0.95, 0.08, 8, 10)
    add_box(bm_t, 20.90, 22.70, 2.85, 3.55, zg + 0.03, zg + 0.06, 17)
    add_box(bm_t, 20.90, 22.70, 3.75, 4.25, zg + 0.03, zg + 0.06, 17)

    finish_and_export("SM_Torre_Edmon_Integral_V113", bm_t, mats, col_all, "v112_torre_integral.glb")

    # =========================================================================
    # GLB 2: ENTORNO SUPERIOR V113 (ANFI 100% DESCUBIERTO + GRADAS ALTAS + SIN PUENTE COSTANERA + CALLE INCLINADA)
    # =========================================================================
    bm_e = bmesh.new()

    # 2A. Terreno curvo real + cuenco excavado de Anfiteatro + talud mineral basalto
    nx, ny = 64, 64
    xg = [-280.0 + i * (620.0 / nx) for i in range(nx + 1)]
    yg = [-220.0 + j * (480.0 / ny) for j in range(ny + 1)]
    vm = [[bm_e.verts.new((xg[i], yg[j], terrain_z(xg[i], yg[j]))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            mx, my = (xg[i] + xg[i + 1]) * 0.5, (yg[j] + yg[j + 1]) * 0.5
            d = signed_dist_land(mx, my)
            mi = 21 if (0.0 <= d <= 10.0) else (24 if (10.0 < d <= 16.0) else 20)
            f = bm_e.faces.new((vm[i][j], vm[i + 1][j], vm[i + 1][j + 1], vm[i][j + 1]))
            f.material_index = mi

    # Calle Beato Roque Gonzalez inclinada real frente a la torre (X = 36.2..45.5, Y = -20..25)
    add_sloped_quad(bm_e, 36.2, 45.5, -20.0, 0.0, 0.00, 0.00, 0.20, 22)
    add_sloped_quad(bm_e, 36.2, 45.5, 0.0, 16.5, 0.00, -1.35, 0.20, 22)
    add_sloped_quad(bm_e, 36.2, 45.5, 16.5, 25.0, -1.35, -1.85, 0.20, 22)
    # Vereda Este inclinada frente a la torre (X = 33.8..36.2)
    add_sloped_quad(bm_e, 33.8, 36.2, 0.0, 16.5, 0.10, -1.25, 0.18, 24)
    add_sloped_quad(bm_e, 33.8, 36.2, 16.5, 25.0, -1.25, -1.75, 0.18, 24)

    # 2B. Rio Parana + Costa Paraguay + Puente San Roque Gonzalez (134.71 deg SE)
    add_box(bm_e, -1400.0, 3400.0, -400.0, 2800.0, -18.10, -17.70, 32)
    add_box(bm_e, -1600.0, 4000.0, 2200.0, 3600.0, -18.0, -5.0, 33)
    p_pos = Vector((*ll2xy(-55.881, -27.381), -17.7 + 18.0))
    p_ctr = Vector((*ll2xy(-55.872, -27.373), -17.7 + 20.0))
    p_enc = Vector((*ll2xy(-55.863, -27.365), -17.7 + 18.0))
    bvec = p_enc - p_pos
    blen = bvec.length
    dir_u = bvec.normalized()
    perp_u = Vector((-dir_u.y, dir_u.x, 0.0)).normalized()
    # Tablero puente
    p_corners = [p_pos - perp_u * 9.5, p_enc - perp_u * 9.5, p_enc + perp_u * 9.5, p_pos + perp_u * 9.5]
    add_poly(bm_e, [(v.x, v.y) for v in p_corners], -17.7 + 17.5, -17.7 + 20.5, 1)
    for s_py in (-165.0, 165.0):
        bc = p_ctr + dir_u * s_py
        add_strut_fast(bm_e, Vector((bc.x, bc.y, -17.7)) + perp_u * 13.0, Vector((bc.x, bc.y, -17.7 + 105.0)) + perp_u * 2.0, 2.6, 1)
        add_strut_fast(bm_e, Vector((bc.x, bc.y, -17.7)) - perp_u * 13.0, Vector((bc.x, bc.y, -17.7 + 105.0)) - perp_u * 2.0, 2.6, 1)
        for k in range(1, 9):
            p_top = Vector((bc.x, bc.y, -17.7 + 68.0 + k * 4.0))
            for sgn in (-1.0, 1.0):
                add_strut_fast(bm_e, p_top, p_ctr + dir_u * (s_py + sgn * (22.0 + k * 17.0)), 0.35, 10)

    # 2C. Costanera 7 franjas + Pasaje Rocha (DETENIDO ANTES DE LA COSTANERA!) + Anfiteatro abierto + Vecinos
    def ribbon_strip(pts, half_w, z_off, thick, mat_i, step_stairs=False, stop_before_costanera=False):
        for k in range(len(pts) - 1):
            p0, p1 = pts[k], pts[k + 1]
            if abs(p0[0]) > 380 or abs(p0[1]) > 320:
                continue
            if stop_before_costanera:
                # NUNCA cruzar las calzadas ni el cantero de la Costanera!
                if signed_dist_land((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5) < 35.0:
                    continue
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 0.3:
                continue
            nxr, nyr = -dy / L * half_w, dx / L * half_w
            if step_stairs and L > 0.6:
                n_st = max(2, int(L / 0.50))
                for s in range(n_st):
                    t0, t1 = s / n_st, (s + 1) / n_st
                    sx0, sy0 = p0[0] + dx * t0, p0[1] + dy * t0
                    sx1, sy1 = p0[0] + dx * t1, p0[1] + dy * t1
                    zs = terrain_z((sx0 + sx1) * 0.5, (sy0 + sy1) * 0.5)
                    add_poly(bm_e, [(sx0-nxr, sy0-nyr), (sx1-nxr, sy1-nyr), (sx1+nxr, sy1+nyr), (sx0+nxr, sy0+nyr)], zs + z_off, zs + z_off + thick, mat_i)
            else:
                zm = (terrain_z(p0[0], p0[1]) + terrain_z(p1[0], p1[1])) * 0.5
                add_poly(bm_e, [(p0[0]-nxr, p0[1]-nyr), (p1[0]-nxr, p1[1]-nyr), (p1[0]+nxr, p1[1]+nyr), (p0[0]+nxr, p0[1]+nyr)], zm + z_off, zm + z_off + thick, mat_i)

    for feat in osm_doc["features"]:
        props = feat["properties"]
        capa = props.get("capa", "")
        gtype = feat["geometry"]["type"]
        oid = str(props.get("osm_way_id", ""))
        kn = str(props.get("nombre", "")).lower()

        if gtype == "LineString":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
            if capa == "costanera_carriageways":
                ribbon_strip(pts, 4.4, 0.08, 0.24, 22)
            elif capa == "costanera_roundabouts":
                ribbon_strip(pts, 3.6, 0.08, 0.24, 22)
            elif capa == "costanera_sidewalks_medians_railings":
                nm = str(props.get("name", "")).lower()
                if "306027244" in oid or "rail" in nm:
                    ribbon_strip(pts, 0.12, 0.25, 1.00, 34)
                elif "306027243" in oid or "median" in nm:
                    ribbon_strip(pts, 2.2, 0.12, 0.30, 23)
                else:
                    ribbon_strip(pts, 2.4, 0.10, 0.24, 24)
            elif oid in ("304457985", "304457986"):
                # PASAJE ROCHA: escalinatas bajando la barranca, DETENIDAS en vereda barranca (CERO paso sobre Costanera!)
                ribbon_strip(pts, 1.6, 0.12, 0.32, 24, step_stairs=(oid == "304457986"), stop_before_costanera=True)
            elif oid == "262982293":
                # OMITIDO: era el cruce peatonal a nivel sobre la Costanera que parecia un puente inexistente!
                continue
            elif capa == "street_park_paths_stairs_and_rocha":
                # Omitir segmentos peatonales OSM que pisen la vereda/frente Este de la torre (ya modelada con pendiente real!)
                pts_clean = [p for p in pts if not (28.0 <= p[0] <= 44.0 and -5.0 <= p[1] <= 25.0)]
                if len(pts_clean) >= 2:
                    ribbon_strip(pts_clean, 1.2, 0.08, 0.20, 24, stop_before_costanera=True)
            elif capa == "street_roads":
                if oid == "43573581":
                    continue  # ya construida con pendiente real exacta arriba!
                ribbon_strip(pts, 3.2, 0.06, 0.20, 22)

        elif gtype == "Polygon":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            if len(pts) < 3:
                continue
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if "anfiteatro_escenario" in kn:
                # ANFITEATRO ESCENARIO 100% DESCUBIERTO Y BAJO (solo losa abierta rasante a +0.85m sobre explanada, CERO volumen alto!)
                add_poly(bm_e, pts, -15.85, -14.95, 26)
                # Plataforma superior levemente retranqueada (+0.30m tarima abierta al cielo)
                sc_in = [(cx + (p[0] - cx) * 0.86, cy + (p[1] - cy) * 0.86) for p in pts]
                add_poly(bm_e, sc_in, -14.95, -14.65, 25)
            elif "anfiteatro_perimetro" in kn and anfi_stage_c:
                # 14 GRADAS ALTAS DE HORMIGON ESCALONADAS subiendo desde -14.1 m (frente al escenario) hasta -1.5 m (borde superior barranca)!
                scx, scy = anfi_stage_c
                n_tiers = 14
                for tier in range(n_tiers):
                    t_out = 1.0 - (tier / n_tiers) * 0.72
                    t_in = 1.0 - ((tier + 1) / n_tiers) * 0.72
                    z_top = -1.5 - tier * (12.6 / n_tiers)
                    for k in range(len(pts)):
                        pA, pB = pts[k], pts[(k + 1) % len(pts)]
                        mA = (scx + (pA[0] - scx) * t_out, scy + (pA[1] - scy) * t_out)
                        mB = (scx + (pB[0] - scx) * t_out, scy + (pB[1] - scy) * t_out)
                        iB = (scx + (pB[0] - scx) * t_in, scy + (pB[1] - scy) * t_in)
                        iA = (scx + (pA[0] - scx) * t_in, scy + (pA[1] - scy) * t_in)
                        mid_y = (mA[1] + mB[1]) * 0.5
                        if mid_y < scy + 6.0:
                            add_poly(bm_e, [mA, mB, iB, iA], z_top - 1.10, z_top, 25)
            elif any(k in kn for k in ("museo_regional", "legislatura_")):
                zb = terrain_z(cx, cy) - 1.2
                h = 30.0 if "anexo" in kn else (15.0 if "palacio" in kn else 9.0)
                add_poly(bm_e, pts, zb, zb + 1.2 + h, 27)
            elif capa == "neighbor_building_520m" or "lindero" in kn:
                if abs(cx - 14.455) > 260 or abs(cy - 8.65) > 220:
                    continue
                # NUNCA extruir el poligono OSM duplicado del escenario del Anfiteatro como edificio alto!
                if anfi_stage_c and math.hypot(cx - anfi_stage_c[0], cy - anfi_stage_c[1]) < 52.0:
                    continue
                is_lind = "lindero" in kn or (oid == "966718823")
                if not is_lind:
                    if (-12.5 < cx < 38.0 and -0.5 < cy < 26.0) or (-12.5 < cx < 3.5 and -9.0 < cy < 1.0):
                        continue
                zb = terrain_z(cx, cy) - 1.5
                h = 10.15 if is_lind else (float(props["height_tag_m"]) if props.get("height_tag_m") else (float(props["levels_osm"]) * 3.0 if props.get("levels_osm") else 7.5))
                add_poly(bm_e, pts, zb, zb + 1.5 + h, 29 if is_lind else 28)

    # 2D. Vegetacion real con copas redondeadas 2-tier
    rng = random.Random(20261217)
    def add_tree(tx, ty, rc=3.2, ht=9.5):
        tz_g = terrain_z(tx, ty)
        if tz_g < -16.6:
            return
        add_box(bm_e, tx - 0.22, tx + 0.22, ty - 0.22, ty + 0.22, tz_g - 0.5, tz_g + ht * 0.48, 31)
        z0c, z1c, z2c, z3c = tz_g + ht * 0.42, tz_g + ht * 0.60, tz_g + ht * 0.80, tz_g + ht * 0.98
        r1, r2 = rc, rc * 0.72
        vb = bm_e.verts.new((tx, ty, z0c))
        vt = bm_e.verts.new((tx, ty, z3c))
        ring1 = [bm_e.verts.new((tx + math.cos(k * math.pi / 4.0) * r1, ty + math.sin(k * math.pi / 4.0) * r1, z1c)) for k in range(8)]
        ring2 = [bm_e.verts.new((tx + math.cos((k + 0.5) * math.pi / 4.0) * r2, ty + math.sin((k + 0.5) * math.pi / 4.0) * r2, z2c)) for k in range(8)]
        for k in range(8):
            kn = (k + 1) % 8
            for fv in ((vb, ring1[kn], ring1[k]), (ring1[k], ring1[kn], ring2[k]), (ring1[kn], ring2[kn], ring2[k]), (vt, ring2[k], ring2[kn])):
                f = bm_e.faces.new(fv)
                f.material_index = 30

    add_tree(31.2, 7.6, rc=4.0, ht=12.0)  # Arbol Patrimonial Ybira Pita
    for tr in osm_raw.get("park_vegetation_and_pois", {}).get("trees", [])[:420]:
        if isinstance(tr, dict) and "lat" in tr and "lon" in tr:
            tx, ty = ll2xy(float(tr["lon"]), float(tr["lat"]))
            if abs(tx - 14.455) < 250 and abs(ty - 8.65) < 220:
                if (-13 < tx < 36.5 and -9 < ty < 25.5) or (anfi_stage_c and math.hypot(tx - anfi_stage_c[0], ty - anfi_stage_c[1]) < 46):
                    continue
                add_tree(tx, ty, rc=rng.uniform(2.5, 4.2), ht=rng.uniform(7.5, 13.0))
    placed = 0
    for _ in range(900):
        if placed >= 150:
            break
        tx, ty = rng.uniform(-190.0, 140.0), rng.uniform(-40.0, 140.0)
        d = signed_dist_land(tx, ty)
        if 38.0 < d < 84.0:
            if (-14 < tx < 46 and -10 < ty < 27):
                continue
            if anfi_stage_c and math.hypot(tx - anfi_stage_c[0], ty - anfi_stage_c[1]) < 52.0:
                continue
            add_tree(tx, ty, rc=rng.uniform(3.0, 5.2), ht=rng.uniform(9.0, 15.0))
            placed += 1

    finish_and_export("SM_Entorno_Superior_V113", bm_e, mats, col_all, "v112_entorno_superior.glb")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # 3 Fast Workbench QA renders (Anfi+Rocha sin puente, Acceso Este 3 portones+escalera degrade, Terraza+Fachada Sur simple)
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    def snap(name, loc, target, lens=26.0):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_end = 6000.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(co)
        scene.camera = co
        outp = QA_DIR / f"qa_v113_{name}.png"
        scene.render.filepath = str(outp)
        bpy.ops.render.render(write_still=True)
        print(f"[V113_QA] Rendered {outp.name}")

    snap("01_anfi_gradas_altas_y_costanera_limpia", (105.0, 105.0, 26.0), (50.0, 42.0, -9.0), 26.0)
    snap("02_acceso_este_3portones_degrade", (56.0, 12.0, 4.5), (31.0, 12.0, 3.0), 26.0)
    snap("03_fachada_sur_ventana_simple", (14.455, -22.0, 24.0), (14.455, 4.2, 22.0), 34.0)
    snap("04_terraza_p14_curva_pergola", (35.0, 22.0, 58.0), (16.0, 7.0, 48.5), 25.0)


if __name__ == "__main__":
    main()
