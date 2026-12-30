#!/usr/bin/env python3
"""
140_construir_maestro_v135.py — Modelo Maestro Integral Torre Edmon V135 (canon unico croquis 21/12/2026) (Blender 4.2)
--------------------------------------------------------------------------------------
Ejecucion completa del reporte de auditoria _auditoria_v129/REPORTE_FALLOS_V129.md con
precedencia 100% CROQUIS COMO FUENTE UNICA (D1-D9) y errata canonica 01_ERRATA_V130.json:
  - Basamento SS, PB, EP y 55 cocheras (a1..a22, b1..b17, c1..c16) generados directamente
    desde GeoJSONs vectorizados calibrados por nucleos (_ground/V130/plantas_vectorizadas/).
  - Envolvente de lote real: Fondo Oeste X=-4.60, Quiebre L X=9.38, Ala L Y=-8.25..0.00,
    Medianera Sur Y=0.00, Limite Norte Y=20.85, Linea Municipal L.M. X=38.50.
  - Frente limpio segun croquis (D1): sin alero +3m ni 4 columnas de piedra; vidrio Hall PB
    en X=25.43, ancho Hall Y=7.90..14.06, escalera en abanico oblicuo, arbol en (34.78, 4.59).
  - Subsuelo completo: Tanques, Grupo Electrogeno, Bauleras, Palier 20m2 y Cabina Transformador.
  - Entrepiso EP: vacio doble altura exacto (11.95..25.52 x 7.90..14.06), palier Ascensor B
    con puerta E, GYM EP sin colision con rampa Sur (galibo 2.25m verificado en 12-CORTE).
  - Tabla 3F de puertas en nucleos; P14 Ascensores A y B caja ciega (D4), tanque/maquinas solo
    en nucleo central (D5), sin lamas (D6), parrilla en quincho (D7).
  - Planta Tipo P1-P13: Balcon Tecnico Sur restaurado (D2), cocina lineal + nicho HE + barra
    0.74x1.87m con 2 banquetas (D3), vestidor suite y Dorm 3 / Bano 3 corregidos en A y B.
  - Entorno recalibrado con osm_anchor_v130.json contra L.M.=38.50 (vereda, calle, vecinos).
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
MAESTRO = ROOT / "visor_maestro_edmon"
ASSETS = MAESTRO / "assets"
QA_DIR = MAESTRO / "capturas_qa"
GEOM_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V135.json"
ERRATA_JSON = GEOM_JSON   # V135: errata fusionada dentro del canon unico
P1_WALLS_JSON = ROOT / r"visor_maestro_edmon\canon\muros_p1_2do_piso.json"
V130_VEC_DIR = ROOT / r"_ground\V130\plantas_vectorizadas"
SS_GJ = V130_VEC_DIR / "SS.geojson"
PB_GJ = V130_VEC_DIR / "PB.geojson"
EP_GJ = V130_VEC_DIR / "EP.geojson"
COCHERAS_GJ = V130_VEC_DIR / "cocheras_V130.geojson"
MUROS_GJ = MAESTRO / r"canon\muros_v110_espesor_real.geojson"
PUERTAS_GJ = MAESTRO / r"canon\puertas_v111_snapped.geojson"
ANCHOR_JSON = MAESTRO / r"canon\osm_anchor_v130.json"
OSM_WGS84 = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\B_ENTORNO\B5_osm_entorno_wgs84.geojson")
OSM_RAW = ROOT / r"_ground\relevamiento_v100\osm_topografia_450m.json"
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_integral_v135.blend"

ASSETS.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)
GEO_CANON_JSON = ROOT / r"_ground\CANON_DEFINITIVO\05_GEO_CANON.json"
_GEO = json.loads(GEO_CANON_JSON.read_text(encoding="utf-8")) if GEO_CANON_JSON.exists() else {}
LAT0 = float(_GEO.get("origen", {}).get("lat0", -27.35351))
LON0 = float(_GEO.get("origen", {}).get("lon0", -55.8940528))
M_LAT = float(_GEO.get("proyeccion_local", {}).get("m_lat", 110809.1068))
M_LON = float(_GEO.get("proyeccion_local", {}).get("m_lon", 98942.6354))
AZ_RAD = math.radians(float(_GEO.get("orientacion", {}).get("az_plus_y_deg", 6.85)))
ANCHOR = json.loads(ANCHOR_JSON.read_text(encoding="utf-8"))
DX_ANC = float(_GEO.get("proyeccion_local", {}).get("dx_anchor_m", ANCHOR["dx_anchor_m"]))
DY_ANC = float(_GEO.get("proyeccion_local", {}).get("dy_anchor_m", ANCHOR["dy_anchor_m"]))

# V155: sin offsets manuales de anfiteatro; eventuales ajustes deben declararse en 05_GEO_CANON.json -> overrides[]
_OV_ANFI = next((o for o in _GEO.get("overrides", []) if o.get("id") == "anfiteatro"), {})
ANFI_DX = float(_OV_ANFI.get("dx_m", 0.0))
ANFI_DY = float(_OV_ANFI.get("dy_m", 0.0))


def ll2xy(lon: float, lat: float) -> tuple[float, float]:
    dE = (lon - LON0) * M_LON
    dN = (lat - LAT0) * M_LAT
    u = dE * math.cos(AZ_RAD) - dN * math.sin(AZ_RAD)
    v = dE * math.sin(AZ_RAD) + dN * math.cos(AZ_RAD)
    return 14.455 + u + DX_ANC, 8.65 + v + DY_ANC


def ll2xy_macro(lon: float, lat: float) -> tuple[float, float]:
    """V155: origen geodésico único (05_GEO_CANON.json), idéntico a ll2xy."""
    return ll2xy(lon, lat)


def hex_rgba(h: str, a: float = 1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)


def make_mat(name: str, hex_col: str, metallic=0.0, rough=0.65, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(hex_col, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    return m


# --- O(1) DIRECT-VERT BMESH PRIMITIVES ---
def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
        return
    vs = [
        bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
    ]
    for fi in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
        f = bm.faces.new((vs[fi[0]], vs[fi[1]], vs[fi[2]], vs[fi[3]]))
        f.material_index = mat_idx


def add_frustum_rect(bm, cx, cy, w0, d0, w1, d1, z0, z1, mat_idx=0):
    """Tapered rectangular shaft (for Obelisco Parque Paraguayo)."""
    pts = [
        (cx - w0 * 0.5, cy - d0 * 0.5, z0), (cx + w0 * 0.5, cy - d0 * 0.5, z0),
        (cx + w0 * 0.5, cy + d0 * 0.5, z0), (cx - w0 * 0.5, cy + d0 * 0.5, z0),
        (cx - w1 * 0.5, cy - d1 * 0.5, z1), (cx + w1 * 0.5, cy - d1 * 0.5, z1),
        (cx + w1 * 0.5, cy + d1 * 0.5, z1), (cx - w1 * 0.5, cy + d1 * 0.5, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    for fi in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
        f = bm.faces.new((vs[fi[0]], vs[fi[1]], vs[fi[2]], vs[fi[3]]))
        f.material_index = mat_idx


def add_poly(bm, pts_2d, z0, z1, mat_idx=0):
    if len(pts_2d) < 3 or z1 <= z0 + 1e-4:
        return
    area = sum(pts_2d[i][0] * pts_2d[(i + 1) % len(pts_2d)][1] - pts_2d[(i + 1) % len(pts_2d)][0] * pts_2d[i][1] for i in range(len(pts_2d)))
    pts = list(reversed(pts_2d)) if area < 0 else list(pts_2d)
    vb = [bm.verts.new((p[0], p[1], z0)) for p in pts]
    vt = [bm.verts.new((p[0], p[1], z1)) for p in pts]
    n = len(pts)
    try:
        fb = bm.faces.new(list(reversed(vb)))
        fb.material_index = mat_idx
    except ValueError:
        pass
    try:
        ft = bm.faces.new(vt)
        ft.material_index = mat_idx
    except ValueError:
        pass
    for i in range(n):
        j = (i + 1) % n
        try:
            fs = bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
            fs.material_index = mat_idx
        except ValueError:
            pass


def add_cyl_fast(bm, x, y, z0, z1, r, segs=12, mat_idx=0):
    pts = [(x + math.cos(2 * math.pi * k / segs) * r, y + math.sin(2 * math.pi * k / segs) * r) for k in range(segs)]
    add_poly(bm, pts, z0, z1, mat_idx)


def add_oval_fast(bm, cx, cy, rx, ry, ang, z0, z1, segs=14, mat_idx=0):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for k in range(segs):
        t = 2 * math.pi * k / segs
        lx, ly = math.cos(t) * rx, math.sin(t) * ry
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    add_poly(bm, pts, z0, z1, mat_idx)


def add_sloped_quad(bm, x0, x1, y0, y1, z_y0, z_y1, thick=0.22, mat_idx=1):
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


def add_urban_tower(bm, cx, cy, w, d, z_base, floors, mat_wall=28, mat_slab=0, mat_glass=5):
    """Architectural urban high-rise tower with balcony bands & glazing (PIN #4, #10, #11, #12)."""
    fh = 3.05
    h_tot = floors * fh
    x0, x1 = cx - w * 0.5, cx + w * 0.5
    y0, y1 = cy - d * 0.5, cy + d * 0.5
    # Core shaft & recessed glazing
    add_box(bm, x0 + 0.55, x1 - 0.55, y0 + 0.55, y1 - 0.55, z_base - 1.5, z_base + h_tot, mat_wall)
    # Ground floor podium
    add_box(bm, x0, x1, y0, y1, z_base - 1.5, z_base + 3.4, mat_wall)
    # Floor slabs + horizontal window bands per story
    for f in range(1, floors + 1):
        zf = z_base + f * fh
        add_box(bm, x0, x1, y0, y1, zf - 0.34, zf, mat_slab)
        # Window bands on all 4 facades
        add_box(bm, x0 + 0.45, x1 - 0.45, y0 + 0.40, y1 - 0.40, zf - fh + 0.35, zf - 0.45, mat_glass)
    # Corner pilasters + crown parapet
    for px in (x0, x1 - 1.2):
        for py in (y0, y1 - 1.2):
            add_box(bm, px, px + 1.2, py, py + 1.2, z_base, z_base + h_tot + 1.1, mat_wall)
    add_box(bm, x0, x1, y0, y1, z_base + h_tot, z_base + h_tot + 1.1, mat_slab)
    add_box(bm, cx - w * 0.22, cx + w * 0.22, cy - d * 0.22, cy + d * 0.22, z_base + h_tot + 1.0, z_base + h_tot + 4.0, mat_slab)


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


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def shift_pts(pts, dx, dy):
    return [(p[0] + dx, p[1] + dy) for p in pts] if pts else None


def subdivide_catmull_rom(ctrl_pts, steps_per_seg=6):
    """Subdivide polyline with smooth Catmull-Rom spline for continuous roads (PIN #7, PIN #9)."""
    if len(ctrl_pts) < 3:
        return list(ctrl_pts)
    ext = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    out = []
    for i in range(len(ctrl_pts) - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(ctrl_pts[-1])
    return out


def add_mitered_road(bm, pts, half_w_l, half_w_r, z_fn, thick=0.26, mat_idx=22):
    """Continuous miter-joined ribbon mesh with zero cracks or gaps along curves (PIN #6, #7, #9)."""
    n = len(pts)
    if n < 2:
        return
    left_t, right_t, left_b, right_b = [], [], [], []
    for i in range(n):
        if i == 0:
            tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            d1x, d1y = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            d2x, d2y = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            l1, l2 = math.hypot(d1x, d1y) + 1e-9, math.hypot(d2x, d2y) + 1e-9
            tx, ty = d1x / l1 + d2x / l2, d1y / l1 + d2y / l2
        L = math.hypot(tx, ty) + 1e-9
        nx, ny = -ty / L, tx / L
        zi = z_fn(pts[i][0], pts[i][1])
        lx, ly = pts[i][0] + nx * half_w_l, pts[i][1] + ny * half_w_l
        rx, ry = pts[i][0] - nx * half_w_r, pts[i][1] - ny * half_w_r
        left_t.append(bm.verts.new((lx, ly, zi)))
        right_t.append(bm.verts.new((rx, ry, zi)))
        left_b.append(bm.verts.new((lx, ly, zi - thick)))
        right_b.append(bm.verts.new((rx, ry, zi - thick)))
    for i in range(n - 1):
        for fv in (
            (left_t[i], right_t[i], right_t[i + 1], left_t[i + 1]),
            (left_b[i], left_b[i + 1], right_b[i + 1], right_b[i]),
            (left_b[i], left_t[i], left_t[i + 1], left_b[i + 1]),
            (right_t[i], right_b[i], right_b[i + 1], right_t[i + 1]),
        ):
            try:
                f = bm.faces.new(fv)
                f.material_index = mat_idx
            except ValueError:
                pass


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
        filepath=str(outp),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_normals=True,
        export_materials="EXPORT",
    )
    print(f"[V129] {fname}: {len(me.polygons)} polys, {outp.stat().st_size / 1024:.1f} KB")
    return obj


def build_shoreline_and_anfi_field(osm_doc):
    shore_segs = []
    anfi_stage_poly = None
    anfi_bowl_poly = None
    anfi_inner = None
    anfi_mid = None
    anfi_outer = None
    anfi_muro_so = None
    anfi_sanit = None

    for feat in osm_doc["features"]:
        props = feat["properties"]
        g = feat["geometry"]
        oid = str(props.get("osm_way_id", ""))
        kn = str(props.get("nombre", "")).lower()
        capa = str(props.get("capa", ""))

        if g["type"] == "LineString":
            pts = [ll2xy(lon, lat) for lon, lat in g["coordinates"]]
            # PIN #5 + PIN #14: Usar UNICAMENTE la linea real de costa del Parana (sin mezclar baranda desplazada -> SDF 100% limpio sin picos!)
            if capa == "costanera_river_parana_shorelines":
                for k in range(len(pts) - 1):
                    a, b = pts[k], pts[k + 1]
                    if max(abs(a[0]), abs(a[1])) < 720:
                        # Calcular normal apuntando siempre hacia el centro urbano terrestre (-20, -120)
                        dx, dy = b[0] - a[0], b[1] - a[1]
                        L = math.hypot(dx, dy)
                        if L < 0.2:
                            continue
                        n1 = (-dy / L, dx / L)
                        mx, my = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
                        if n1[0] * (-20.0 - mx) + n1[1] * (-120.0 - my) < 0:
                            n1 = (-n1[0], -n1[1])
                        shore_segs.append((a, b, n1))
            if oid == "262982296":
                anfi_inner = shift_pts(pts, ANFI_DX, ANFI_DY)
            elif oid == "262986401":
                anfi_mid = shift_pts(pts, ANFI_DX, ANFI_DY)
            elif oid == "262982301":
                anfi_outer = shift_pts(pts, ANFI_DX, ANFI_DY)
        elif g["type"] == "Polygon":
            pts = [ll2xy(lon, lat) for lon, lat in g["coordinates"][0][:-1]]
            if "anfiteatro_escenario" in kn and anfi_stage_poly is None:
                anfi_stage_poly = shift_pts(pts, ANFI_DX, ANFI_DY)
            elif "anfiteatro_perimetro" in kn:
                anfi_bowl_poly = shift_pts(pts, ANFI_DX, ANFI_DY)
            elif "anfiteatro_muro_perimetral" in kn:
                anfi_muro_so = shift_pts(pts, ANFI_DX, ANFI_DY)
            elif "anfiteatro_sanitarios" in kn:
                anfi_sanit = shift_pts(pts, ANFI_DX, ANFI_DY)

    def ensure_east_to_west(arr):
        if arr and arr[0][0] < arr[-1][0]:
            return list(reversed(arr))
        return arr

    anfi_inner = ensure_east_to_west(anfi_inner)
    anfi_mid = ensure_east_to_west(anfi_mid)
    anfi_outer = ensure_east_to_west(anfi_outer)
    anfi_stage_c = (sum(p[0] for p in anfi_stage_poly) / len(anfi_stage_poly), sum(p[1] for p in anfi_stage_poly) / len(anfi_stage_poly)) if anfi_stage_poly else None
    fan_excav_poly = (anfi_inner + list(reversed(anfi_outer))) if (anfi_inner and anfi_outer) else anfi_bowl_poly

    def signed_dist_land(px: float, py: float) -> float:
        best_d2, best_q, best_n = 1e18, (px, py), (-0.45, -0.89)
        for (ax, ay), (bx, by), n_in in shore_segs:
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy
            t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2)) if l2 > 1e-6 else 0.0
            qx, qy = ax + t * vx, ay + t * vy
            d2 = (px - qx) ** 2 + (py - qy) ** 2
            if d2 < best_d2:
                best_d2, best_q, best_n = d2, (qx, qy), n_in
        d = math.sqrt(best_d2)
        dot_land = (px - best_q[0]) * best_n[0] + (py - best_q[1]) * best_n[1]
        return d if dot_land >= 0 else -d

    def street_z_roque(py: float) -> float:
        if py <= 0.0:
            return -1.20 * min(1.0, abs(py) / 45.0)
        if py <= 16.5:
            return -1.35 * (py / 16.5)
        if py <= 33.5:
            return -1.35 - 0.90 * ((py - 16.5) / 17.0)
        return -2.25

    def dist_to_poly_edges(px: float, py: float, poly) -> float:
        best = 1e18
        n = len(poly)
        for i in range(n):
            ax, ay = poly[i]
            bx, by = poly[(i + 1) % n]
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy
            t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2)) if l2 > 1e-6 else 0.0
            d2 = (px - (ax + t * vx)) ** 2 + (py - (ay + t * vy)) ** 2
            if d2 < best:
                best = d2
        return math.sqrt(best)

    def terrain_z(px: float, py: float) -> float:
        # PIN #1 V126: Excavacion exacta SOLO bajo gradas (fan_excav_poly) y escenario (r<27m) para que NO exista
        # ningun agujero en el borde NO del hemiciclo (62.41, 28.98), acompaniando la barranca suavemente!
        if anfi_stage_c:
            in_fan = bool(fan_excav_poly and point_in_poly(px, py, fan_excav_poly))
            in_stage = bool(anfi_stage_poly and point_in_poly(px, py, anfi_stage_poly))
            r = math.hypot(px - anfi_stage_c[0], py - anfi_stage_c[1])
            if in_stage or r < 24.5:
                return -15.6
            if in_fan:
                # Pendiente exacta siguiendo las gradas (-10.8 -> -6.2 -> -0.8) con 2.4 m de holgura bajo hormigon (cero pokethrough en los 5 sectores!)
                t = max(0.0, min(1.0, (r - 22.0) / 34.0))
                return -14.8 * (1.0 - t) + (-3.45) * t
        if 28.0 <= px <= 46.0 and -98.0 <= py <= 34.0:
            return street_z_roque(py)
        if -18.0 <= px < 28.0 and -16.0 <= py <= 31.5:
            return -1.35 if py <= 20.0 else -1.35 - 0.90 * ((py - 20.0) / 11.5)
        if 46.0 < px < 60.0 and -12.0 <= py <= 26.0:
            return -1.45 - 0.55 * max(0.0, (py - 12.0) / 14.0)
        d = signed_dist_land(px, py)
        if d <= 0.0:
            z_base = -19.20
        elif d <= 10.0:
            t = d / 10.0
            z_base = -17.70 * (1.0 - t) + (-16.00) * t
        elif d <= 40.0:
            z_base = -16.00
        elif d <= 90.0:
            t = (d - 40.0) / 50.0
            s = t * t * (3.0 - 2.0 * t)
            z_base = -16.00 * (1.0 - s) + (-1.35) * s
        else:
            z_base = -1.35
        if 116.0 <= px <= 143.0 and -185.0 <= py <= -76.0:
            z_base = max(z_base, -1.38)
        if -48.0 <= px <= 36.0 and 30.6 <= py <= 33.4:
            z_base = max(z_base, -2.35)
        if 33.5 <= px <= 46.0 and 34.2 <= py <= 65.0:
            t_st = max(0.0, min(1.0, (py - 34.2) / (63.5 - 34.2)))
            z_stair_line = -2.25 * (1.0 - t_st) + (-15.70) * t_st
            return min(z_base, z_stair_line - 0.30)
        return z_base

    anfi_data = {
        "stage_poly": anfi_stage_poly,
        "stage_c": anfi_stage_c,
        "bowl_poly": anfi_bowl_poly,
        "inner": anfi_inner,
        "mid": anfi_mid,
        "outer": anfi_outer,
        "muro_so": anfi_muro_so,
        "sanit": anfi_sanit,
    }
    return signed_dist_land, terrain_z, street_z_roque, anfi_data


def build_anfiteatro_real(bm_e, anfi, terrain_z):
    inner, mid, outer = anfi["inner"], anfi["mid"], anfi["outer"]
    stage_poly = anfi["stage_poly"]
    if not (inner and mid and outer and stage_poly) or len(inner) != 6 or len(mid) != 6 or len(outer) != 6:
        return

    n_low, n_high = 9, 14
    z_pit = -13.2
    z_low0, z_mid, z_top = -10.8, -6.2, -0.8

    for s in range(5):
        a0, b0 = inner[s], inner[s + 1]
        dx, dy = b0[0] - a0[0], b0[1] - a0[1]
        L = math.hypot(dx, dy)
        if L > 0.1:
            nx, ny = -dy / L * 0.45, dx / L * 0.45
            add_poly(bm_e, [a0, b0, (b0[0] + nx, b0[1] + ny), (a0[0] + nx, a0[1] + ny)], z_pit, z_low0 + 0.35, 38)

    foso_pts = list(inner) + [(stage_poly[0][0], stage_poly[0][1]), (stage_poly[8][0], stage_poly[8][1])]
    add_poly(bm_e, foso_pts, z_pit - 0.6, z_pit, 26)

    for s in range(5):
        inset_l = 0.055 if s > 0 else 0.0
        inset_r = 0.055 if s < 4 else 0.0

        def sector_band(pA0, pA1, pB0, pB1, n_rows, z_start, z_end, lower_band=False):
            for r in range(n_rows):
                t0, t1 = r / n_rows, (r + 1) / n_rows
                L0, L1 = lerp2(pA0, pA1, t0), lerp2(pA0, pA1, t1)
                R0, R1 = lerp2(pB0, pB1, t0), lerp2(pB0, pB1, t1)
                q0, q1 = lerp2(L0, R0, inset_l), lerp2(L0, R0, 1.0 - inset_r)
                q2, q3 = lerp2(L1, R1, 1.0 - inset_r), lerp2(L1, R1, inset_l)
                zr = z_start + (z_end - z_start) * ((r + 1) / n_rows)
                mat_i = 41 if (lower_band and r < 5 and s in (1, 2, 3)) else 25
                add_poly(bm_e, [q0, q1, q2, q3], zr - 0.85, zr, mat_i)

        sector_band(inner[s], mid[s], inner[s + 1], mid[s + 1], n_low, z_low0, z_mid, lower_band=True)
        mL0, mR0 = mid[s], mid[s + 1]
        mL1, mR1 = lerp2(mid[s], outer[s], 0.07), lerp2(mid[s + 1], outer[s + 1], 0.07)
        add_poly(bm_e, [mL0, mR0, mR1, mL1], z_mid - 0.65, z_mid + 0.02, 24)
        sector_band(mL1, outer[s], mR1, outer[s + 1], n_high, z_mid, z_top, lower_band=False)

    for ray_i in (1, 2, 3, 4):
        for p0, p1, zs, ze, nst in [
            (inner[ray_i], mid[ray_i], z_low0, z_mid, 14),
            (mid[ray_i], outer[ray_i], z_mid, z_top, 20),
        ]:
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 0.2:
                continue
            nx, ny = -dy / L * 0.72, dx / L * 0.72
            for st in range(nst):
                t0, t1 = st / nst, (st + 1) / nst
                a, b = lerp2(p0, p1, t0), lerp2(p0, p1, t1)
                zr = zs + (ze - zs) * ((st + 1) / nst)
                add_poly(bm_e, [(a[0]-nx, a[1]-ny), (b[0]-nx, b[1]-ny), (b[0]+nx, b[1]+ny), (a[0]+nx, a[1]+ny)], zr - 0.65, zr + 0.04, 24)

    for s in range(5):
        o0, o1 = outer[s], outer[s + 1]
        d0 = (o0[0] - mid[s][0], o0[1] - mid[s][1])
        d1 = (o1[0] - mid[s + 1][0], o1[1] - mid[s + 1][1])
        l0, l1 = math.hypot(*d0) + 1e-6, math.hypot(*d1) + 1e-6
        e0 = (o0[0] + d0[0] / l0 * 5.0, o0[1] + d0[1] / l0 * 5.0)
        e1 = (o1[0] + d1[0] / l1 * 5.0, o1[1] + d1[1] / l1 * 5.0)
        add_poly(bm_e, [o0, o1, e1, e0], z_top - 4.80, z_top + 0.05, 42)
        c0 = (o0[0] + d0[0] / l0 * 0.45, o0[1] + d0[1] / l0 * 0.45)
        c1 = (o1[0] + d1[0] / l1 * 0.45, o1[1] + d1[1] / l1 * 0.45)
        add_poly(bm_e, [o0, o1, c1, c0], z_top, z_top + 0.35, 41)
    # PIN #1 V126: Faldon lateral inclinado + BERMA VERDE DE BARRANCA acompanando suavemente ambos bordes del hemiciclo (cero agujero en 62.4, 29.0)!
    for s_end, side_sgn in [(0, -1.0), (5, 1.0)]:
        p_in, p_md, p_ot = inner[s_end], mid[s_end], outer[s_end]
        for a, b, za, zb in [(p_in, p_md, z_low0, z_mid), (p_md, p_ot, z_mid, z_top)]:
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) + 1e-6
            nx, ny = -dy / L * 0.35, dx / L * 0.35
            # Vector saliente hacia la barranca exterior
            ox_b, oy_b = -dy / L * (6.5 * side_sgn), dx / L * (6.5 * side_sgn)
            for k_f in range(7):
                t0, t1 = k_f / 7.0, (k_f + 1) / 7.0
                q0, q1 = lerp2(a, b, t0), lerp2(a, b, t1)
                zf = za + (zb - za) * ((t0 + t1) * 0.5)
                add_poly(bm_e, [(q0[0]-nx, q0[1]-ny), (q1[0]-nx, q1[1]-ny), (q1[0]+nx, q1[1]+ny), (q0[0]+nx, q0[1]+ny)], z_pit - 2.5, zf + 0.08, 25)
                # Berma verde de barranca adosada al borde exterior del hemiciclo sellando cualquier cavidad de terreno!
                e0 = (q0[0] + ox_b, q0[1] + oy_b)
                e1 = (q1[0] + ox_b, q1[1] + oy_b)
                z_out = min(zf - 0.15, (terrain_z(e0[0], e0[1]) + terrain_z(e1[0], e1[1])) * 0.5)
                v0 = bm_e.verts.new((q0[0], q0[1], zf - 0.08))
                v1 = bm_e.verts.new((q1[0], q1[1], zf - 0.08))
                v2 = bm_e.verts.new((e1[0], e1[1], z_out - 0.10))
                v3 = bm_e.verts.new((e0[0], e0[1], z_out - 0.10))
                f_b = bm_e.faces.new((v0, v1, v2, v3) if side_sgn > 0 else (v1, v0, v3, v2))
                f_b.material_index = 20

    # PIN #2 V134: MURO PERIMETRAL OESTE DEL ANFITEATRO ADOSADO AL BORDE DIAGONAL DEL HEMICICLO (e0->e1->e2),
    # eliminando el vacio intermedio y dejando la calle Roque Gonzalez (X=41.40..49.10) y el parque 100% despejados!
    z_st_w = -1.25
    # Calculo exacto del borde exterior OESTE del hemiciclo (outer esta ordenado Este->Oeste: [5]=NO, [4]=O-SO, [3]=SO!)
    def _hemi_edge(idx):
        o = outer[idx]
        m = mid[idx]
        dx, dy = o[0] - m[0], o[1] - m[1]
        ll = math.hypot(dx, dy) + 1e-6
        return (o[0] + dx / ll * 5.25, o[1] + dy / ll * 5.25)

    p_h0 = _hemi_edge(5)  # borde NO (~50.75, 19.98)
    p_h1 = _hemi_edge(4)  # borde O-SO (~58.87, -2.90)
    p_h2 = _hemi_edge(3)  # borde SO (~69.67, -15.25)

    def _add_wall_seg(pa, pb, w_half, z0, z1, mat_i):
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        ll = math.hypot(dx, dy)
        if ll < 0.05:
            return
        nx, ny = -dy / ll * w_half, dx / ll * w_half
        add_poly(bm_e, [(pa[0]-nx, pa[1]-ny), (pb[0]-nx, pb[1]-ny), (pb[0]+nx, pb[1]+ny), (pa[0]+nx, pa[1]+ny)], z0, z1, mat_i)

    # Explanada superior compacta acoplada entre el muro diagonal y el borde outer[5..4]
    add_poly(bm_e, [p_h0, outer[5], outer[4], p_h1], z_st_w - 0.65, z_st_w + 0.05, 25)
    # Tramo Norte del murito ocre + coronamiento ladrillo (t=0.00..0.38 de p_h0->p_h1)
    q_n0, q_n1 = lerp2(p_h0, p_h1, 0.00), lerp2(p_h0, p_h1, 0.36)
    _add_wall_seg(q_n0, q_n1, 0.22, z_st_w - 0.35, z_st_w + 1.45, 40)
    _add_wall_seg(q_n0, q_n1, 0.26, z_st_w + 1.45, z_st_w + 1.60, 29)
    # Porton metalico de acceso Oeste integrado al muro diagonal (t=0.36..0.68)
    q_g0, q_g1 = lerp2(p_h0, p_h1, 0.36), lerp2(p_h0, p_h1, 0.68)
    for qp in (q_g0, q_g1):
        add_box(bm_e, qp[0] - 0.32, qp[0] + 0.32, qp[1] - 0.32, qp[1] + 0.32, z_st_w, z_st_w + 2.05, 40)
    # Hojas reja metalica siguiendo la direccion exacta del muro
    for t_a, t_b in ((0.38, 0.50), (0.54, 0.66)):
        ga, gb = lerp2(p_h0, p_h1, t_a), lerp2(p_h0, p_h1, t_b)
        _add_wall_seg(ga, gb, 0.05, z_st_w + 1.68, z_st_w + 1.76, 34)
        for kb_g in range(7):
            pb_bar = lerp2(ga, gb, kb_g / 6.0)
            add_box(bm_e, pb_bar[0] - 0.035, pb_bar[0] + 0.035, pb_bar[1] - 0.035, pb_bar[1] + 0.035, z_st_w + 0.08, z_st_w + 1.74, 34)
    # Tramo Sur del murito ocre + coronamiento ladrillo (t=0.68..1.00 de p_h0->p_h1)
    q_s0, q_s1 = lerp2(p_h0, p_h1, 0.68), lerp2(p_h0, p_h1, 1.00)
    _add_wall_seg(q_s0, q_s1, 0.22, z_st_w, z_st_w + 1.55, 40)
    _add_wall_seg(q_s0, q_s1, 0.26, z_st_w + 1.55, z_st_w + 1.70, 29)
    # Muro de piedra mora/basalto adosado al tramo SO del hemiciclo (p_h1 -> p_h2)
    _add_wall_seg(p_h1, p_h2, 0.35, z_st_w - 0.50, z_st_w + 2.05, 60)
    _add_wall_seg(p_h1, p_h2, 0.40, z_st_w + 2.05, z_st_w + 2.38, 29)
    # Farola perimetral pegada al muro del hemiciclo
    p_lamp = lerp2(p_h0, p_h1, 0.30)
    add_cyl_fast(bm_e, p_lamp[0] + 0.85, p_lamp[1] + 0.25, z_st_w, z_st_w + 6.4, 0.09, 8, 34)
    add_box(bm_e, p_lamp[0] + 0.85, p_lamp[0] + 2.15, p_lamp[1] + 0.15, p_lamp[1] + 0.35, z_st_w + 6.25, z_st_w + 6.40, 68)

    # PIN #5: INGRESO Y EXPLANADA DEL ANFITEATRO REALISTA (centrado en (81.42, -38.77), escenario 100% descubierto!)
    px_p, py_p = 81.42, -38.77
    zp = max(terrain_z(px_p, py_p), z_top)
    # Explanada adoquinada en abanico uniendo el ingreso con el parque y la escalinata
    add_box(bm_e, px_p - 14.5, px_p + 14.5, py_p - 7.5, py_p + 7.5, zp - 0.8, zp + 0.16, 24)
    add_box(bm_e, px_p - 11.5, px_p + 11.5, py_p - 4.5, py_p + 6.5, zp + 0.16, zp + 0.22, 42)
    # Escalinata frontal amplia de 4 peldanos desde parque Sur hacia la explanada
    for st_a in range(4):
        add_box(bm_e, px_p - 8.5, px_p + 8.5, py_p - 9.2 + st_a * 0.45, py_p - 7.4 + st_a * 0.45, zp - 0.45 + st_a * 0.15, zp - 0.28 + st_a * 0.15, 25)
    # Portico monumental de hormigon oscuro + doble columnata + viga-cartel iluminada "ANFITEATRO"
    for cx_p in (px_p - 7.6, px_p - 5.2, px_p + 5.2, px_p + 7.6):
        add_box(bm_e, cx_p - 0.55, cx_p + 0.55, py_p - 1.2, py_p + 1.2, zp + 0.18, zp + 4.95, 38)
    add_box(bm_e, px_p - 8.8, px_p + 8.8, py_p - 1.8, py_p + 1.8, zp + 4.85, zp + 6.15, 38)
    add_box(bm_e, px_p - 5.6, px_p + 5.6, py_p - 1.88, py_p - 1.72, zp + 5.10, zp + 5.90, 48)   # friso cartel
    add_box(bm_e, px_p - 8.9, px_p + 8.9, py_p - 1.9, py_p + 1.9, zp + 6.15, zp + 6.32, 41)    # detalle acento teal
    # Dos boleterias simetricas de ladrillo/vidrio flanqueando el ingreso peatonal
    for bx_k in (px_p - 6.4, px_p + 6.4):
        add_box(bm_e, bx_k - 1.9, bx_k + 1.9, py_p - 3.6, py_p - 1.2, zp + 0.18, zp + 3.05, 42)
        add_box(bm_e, bx_k - 1.2, bx_k + 1.2, py_p - 3.68, py_p - 3.55, zp + 1.15, zp + 2.25, 5)
        add_box(bm_e, bx_k - 2.1, bx_k + 2.1, py_p - 3.9, py_p - 1.0, zp + 3.05, zp + 3.30, 38)
    # Bolardos luminicos y barandas bajas guiando la explanada
    for bx_l in range(-12, 13, 4):
        add_cyl_fast(bm_e, px_p + bx_l, py_p - 6.8, zp + 0.16, zp + 1.05, 0.11, 8, 34)
        add_cyl_fast(bm_e, px_p + bx_l, py_p + 6.8, zp + 0.16, zp + 1.05, 0.11, 8, 34)
    # Paseo peatonal conectando portico con las gradas
    add_box(bm_e, px_p - 4.2, px_p + 4.2, py_p + 6.5, py_p + 16.5, zp - 0.5, zp + 0.18, 24)

    if anfi["sanit"]:
        scx = sum(p[0] for p in anfi["sanit"]) / len(anfi["sanit"])
        scy = sum(p[1] for p in anfi["sanit"]) / len(anfi["sanit"])
        zs = terrain_z(scx, scy)
        add_poly(bm_e, anfi["sanit"], zs - 0.8, zs + 3.1, 25)

    if anfi["muro_so"]:
        mpts = anfi["muro_so"]
        for k in range(len(mpts) - 1):
            a, b = mpts[k], mpts[k + 1]
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 48.0:
                continue
            if min(a[0], b[0]) < 50.3 and max(a[1], b[1]) > -45.0 and min(a[1], b[1]) < 36.0:
                continue
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            if L < 0.5:
                continue
            nx, ny = -dy / L * 0.28, dx / L * 0.28
            zm = (terrain_z(a[0], a[1]) + terrain_z(b[0], b[1])) * 0.5
            add_poly(bm_e, [(a[0]-nx, a[1]-ny), (b[0]-nx, b[1]-ny), (b[0]+nx, b[1]+ny), (a[0]+nx, a[1]+ny)], zm - 0.6, zm + 1.65, 29)

    z_deck = -9.60
    scx, scy = anfi["stage_c"]
    add_poly(bm_e, stage_poly, z_deck - 0.65, z_deck, 25)
    stage_inner_floor = [(scx + (p[0] - scx) * 0.72, scy + (p[1] - scy) * 0.72) for p in stage_poly if p[1] > 14.5 + ANFI_DY]
    if len(stage_inner_floor) >= 4:
        add_poly(bm_e, stage_inner_floor, z_deck, z_deck + 0.06, 26)
    stage_recess = [(scx + (p[0] - scx) * 0.80, scy + (p[1] - scy) * 0.80) for p in stage_poly if p[1] > 13.0 + ANFI_DY]
    if len(stage_recess) >= 4:
        add_poly(bm_e, stage_recess, -13.60, z_deck - 0.65, 38)

    rim_pts = sorted([p for p in stage_poly if p[1] > 18.0 + ANFI_DY], key=lambda p: p[0])
    for k, rp in enumerate(rim_pts):
        add_cyl_fast(bm_e, rp[0], rp[1], -14.8, z_deck - 0.55, 0.24, 8, 39)
        add_cyl_fast(bm_e, rp[0], rp[1], z_deck, z_deck + 1.85, 0.06, 6, 39)
        if k < len(rim_pts) - 1:
            rp2 = rim_pts[k + 1]
            if math.hypot(rp2[0] - rp[0], rp2[1] - rp[1]) < 15.0:
                add_strut_fast(bm_e, Vector((rp[0], rp[1], z_deck + 1.80)), Vector((rp2[0], rp2[1], z_deck + 1.80)), 0.05, 39)
                add_strut_fast(bm_e, Vector((rp[0], rp[1], z_deck + 0.95)), Vector((rp2[0], rp2[1], z_deck + 0.95)), 0.04, 39)
    if len(rim_pts) >= 5:
        for idx in (1, 3, 5, min(7, len(rim_pts) - 1)):
            mp = rim_pts[idx % len(rim_pts)]
            add_cyl_fast(bm_e, mp[0], mp[1], z_deck, z_deck + 5.6, 0.14, 8, 39)

    add_oval_fast(bm_e, 78.8 + ANFI_DX, 22.8 + ANFI_DY, 1.45, 2.85, math.radians(-26), -14.8, z_deck + 0.85, 14, 38)
    add_oval_fast(bm_e, 114.2 + ANFI_DX, 18.2 + ANFI_DY, 1.45, 2.85, math.radians(32), -14.8, z_deck + 0.85, 14, 38)

    mural_arc = shift_pts([(71.5, 42.5), (82.0, 44.2), (94.0, 42.0), (106.5, 34.5), (118.0, 24.5), (125.0, 17.5)], ANFI_DX, ANFI_DY)
    for k in range(len(mural_arc) - 1):
        a, b = mural_arc[k], mural_arc[k + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L * 0.25, dx / L * 0.25
        add_poly(bm_e, [(a[0]-nx, a[1]-ny), (b[0]-nx, b[1]-ny), (b[0]+nx, b[1]+ny), (a[0]+nx, a[1]+ny)], -16.1, -13.9, 43)
        add_poly(bm_e, [(a[0]-nx*1.3, a[1]-ny*1.3), (b[0]-nx*1.3, b[1]-ny*1.3), (b[0]+nx*1.3, b[1]+ny*1.3), (a[0]+nx*1.3, a[1]+ny*1.3)], -13.9, -13.68, 42)

    ex, ey = 120.2 + ANFI_DX, 16.5 + ANFI_DY
    add_box(bm_e, ex - 1.65, ex + 1.65, ey - 1.65, ey + 1.65, -15.8, -13.4, 25)
    add_box(bm_e, ex - 1.45, ex + 1.45, ey - 1.45, ey + 1.45, -13.4, z_deck + 3.2, 39)
    add_box(bm_e, ex - 0.55, ex + 0.55, ey + 1.40, ey + 1.54, -13.0, z_deck + 2.8, 5)
    add_box(bm_e, ex + 1.45, ex + 5.20, ey - 1.50, ey + 1.50, -15.8, -12.4, 5)
    add_box(bm_e, ex + 1.45, ex + 5.35, ey - 1.65, ey + 1.65, -12.4, -12.05, 39)
    add_box(bm_e, ex - 5.8, ex - 1.45, ey - 0.90, ey + 0.90, z_deck, z_deck + 2.4, 5)
    add_box(bm_e, ex - 5.8, ex + 1.65, ey - 1.05, ey + 1.05, z_deck + 2.4, z_deck + 2.85, 39)


SIGN_DIR = MAESTRO / "assets_src" / "signs"
LEAVES = []          # hojas de puertas de ascensor: se exportan aparte (ascensores.glb) y se animan en el visor
FACE_N = {"S": (0, -1), "N": (0, 1), "E": (1, 0), "W": (-1, 0)}
FACE_R = {"S": (1, 0), "N": (-1, 0), "E": (0, 1), "W": (0, -1)}
EL_ID = {"ascensor_a": "A", "ascensor_b": "B", "ascensor_servicio": "S"}
DISP_MAT = {}        # id ascensor -> indice de material de pantalla (lo completa main)
LV_ORDER = ["SS", "PB", "EP"] + [f"P{i}" for i in range(1, 14)] + ["P14"]


def add_uv_quad(bm, p0, p1, p2, p3, mat_idx):
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    f = bm.faces.new(vs)
    f.material_index = mat_idx
    uvl = bm.loops.layers.uv.verify()
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uvl].uv = uv
    return f


def sign_quad(bm, face, cx, cy, z_c, w, h, off, mat_idx):
    """Cartel/pantalla vertical que MIRA hacia `face` (normal saliente). u crece de izquierda a derecha para quien lo mira."""
    n, r = FACE_N[face], FACE_R[face]
    bx, by = cx + n[0] * off, cy + n[1] * off

    def P(s, z):
        return (bx + r[0] * s * w / 2, by + r[1] * s * w / 2, z)
    return add_uv_quad(bm, P(-1, z_c - h / 2), P(1, z_c - h / 2), P(1, z_c + h / 2), P(-1, z_c + h / 2), mat_idx)


def landing_door(bm, eid, level, stops, cx0, cx1, cy0, cy1, face, z0, dw):
    """Puerta de descanso de ascensor: marco de aluminio + umbral + guia superior + cabezal con PANTALLA (piso y flechas)
    + botonera de llamado (subir/bajar). Las 2 hojas automaticas (apertura central) se exportan aparte para animarlas."""
    if face in ("E", "W"):
        am = (cy0 + cy1) * 0.5
        plane = (cx1 - 0.10) if face == "E" else (cx0 + 0.10)
        outer = cx1 if face == "E" else cx0

        def B(a0, a1, p0, p1, za, zb, mi):
            add_box(bm, p0, p1, a0, a1, za, zb, mi)
    else:
        am = (cx0 + cx1) * 0.5
        plane = (cy1 - 0.10) if face == "N" else (cy0 + 0.10)
        outer = cy1 if face == "N" else cy0

        def B(a0, a1, p0, p1, za, zb, mi):
            add_box(bm, a0, a1, p0, p1, za, zb, mi)
    sg = 1.0 if face in ("E", "N") else -1.0
    # marco / umbral / guia de puerta automatica
    B(am - dw * 0.53, am - dw * 0.48, plane - 0.06, plane + 0.06, z0 + 0.02, z0 + 2.22, 3)
    B(am + dw * 0.48, am + dw * 0.53, plane - 0.06, plane + 0.06, z0 + 0.02, z0 + 2.22, 3)
    B(am - dw * 0.53, am + dw * 0.53, plane - 0.06, plane + 0.06, z0 + 2.16, z0 + 2.22, 3)
    B(am - dw * 0.53, am + dw * 0.53, plane - 0.06, plane + 0.06, z0, z0 + 0.03, 3)
    B(am - dw * 0.60, am + dw * 0.60, plane - 0.04, plane + 0.04, z0 + 2.22, z0 + 2.28, 10)
    # cabezal con pantalla indicadora de piso + flechas
    h0, h1 = sorted((outer, outer + 0.05 * sg))
    B(am - 0.36, am + 0.36, h0, h1, z0 + 2.30, z0 + 2.58, 3)
    if face in ("E", "W"):
        qx, qy = outer, am
    else:
        qx, qy = am, outer
    sign_quad(bm, face, qx, qy, z0 + 2.44, 0.64, 0.22, 0.052 * 1.0, DISP_MAT[eid])
    # botonera de llamado (subir / bajar)
    idx = stops[eid].index(level)
    up, down = idx < len(stops[eid]) - 1, idx > 0
    p0, p1 = sorted((outer, outer + 0.03 * sg))
    b0, b1 = sorted((outer + 0.03 * sg, outer + 0.045 * sg))
    B(am + dw * 0.62, am + dw * 0.80, p0, p1, z0 + 0.95, z0 + 1.38, 10)
    if up:
        B(am + dw * 0.67, am + dw * 0.75, b0, b1, z0 + 1.20, z0 + 1.28, 68)
    if down:
        B(am + dw * 0.67, am + dw * 0.75, b0, b1, z0 + 1.04, z0 + 1.12, 68)
    LEAVES.append({"eid": eid, "level": level, "face": face, "am": am, "plane": plane, "z0": z0, "dw": dw})


def export_elevators(mats, col, npt, cores, stops, MI):
    """Exporta ascensores.glb (cabinas con interior, hojas de puertas de descanso y de cabina) + ascensores.json (manifiesto)."""
    levz = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"], "P14": npt["TERRAZA_P14"]}
    for i in range(1, 14):
        levz[f"P{i}"] = npt[f"P{i}"]
    objs = []
    cname_of = {"A": "ascensor_a", "B": "ascensor_b", "S": "ascensor_servicio"}
    man = {"version": "V135", "levels_z": levz, "elevators": {}}

    def finish(name, bm, loc):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        used = sorted({p.material_index for p in me.polygons})
        remap = {}
        for ni, oi in enumerate(used):
            me.materials.append(mats[oi])
            remap[oi] = ni
        for p in me.polygons:
            p.material_index = remap.get(p.material_index, 0)
        ob = bpy.data.objects.new(name, me)
        ob.location = loc
        col.objects.link(ob)
        objs.append(ob)
        return ob

    def g(x, y, z):                      # local (X,Y,Z) -> glTF (x, z, -y)
        return [round(x, 4), round(z, 4), round(-y, 4)]

    for eid in ("A", "B", "S"):
        core = cores[cname_of[eid]]
        cx0, cx1 = core["x_range"]
        cy0, cy1 = core["y_range"]
        cxc, cyc = (cx0 + cx1) * 0.5, (cy0 + cy1) * 0.5
        recs = [r for r in LEAVES if r["eid"] == eid]
        face = recs[0]["face"]
        dwl = recs[0]["dw"]
        if eid == "S":
            Wc, Dc = 1.70, 1.72
        else:
            Wc, Dc = 1.40, 1.50
        dcab = {"S": cyc - Dc / 2, "N": cyc + Dc / 2, "E": cxc + Dc / 2, "W": cxc - Dc / 2}[face]

        def mapb(u0, u1, v0, v1):
            if face == "S":
                return (cxc + u0, cxc + u1, dcab + v0, dcab + v1)
            if face == "N":
                return (cxc + u0, cxc + u1, dcab - v1, dcab - v0)
            if face == "E":
                return (dcab - v1, dcab - v0, cyc + u0, cyc + u1)
            return (dcab + v0, dcab + v1, cyc + u0, cyc + u1)

        wall_m = MI["bsteel"] if eid == "S" else MI["walnut"]
        floor_m = 15 if eid == "S" else 8
        # ---------------- CABINA ----------------
        bm = bmesh.new()

        def cb(u0, u1, v0, v1, z0, z1, mi):
            x0, x1, y0, y1 = mapb(u0, u1, v0, v1)
            add_box(bm, x0 - cxc, x1 - cxc, y0 - cyc, y1 - cyc, z0, z1, mi)
        Hh = 2.20
        cb(-Wc / 2, Wc / 2, 0, Dc, -0.05, 0.0, floor_m)                       # piso
        cb(-Wc / 2, Wc / 2, Dc - 0.03, Dc, 0, Hh, wall_m)                     # fondo
        cb(-Wc / 2, -Wc / 2 + 0.03, 0, Dc, 0, Hh, wall_m)                     # lateral izq
        cb(Wc / 2 - 0.03, Wc / 2, 0, Dc, 0, Hh, wall_m)                       # lateral der
        cb(-Wc / 2, -dwl / 2, 0, 0.04, 0, Hh, wall_m)                         # frente izq
        cb(dwl / 2, Wc / 2, 0, 0.04, 0, Hh, wall_m)                           # frente der
        cb(-Wc / 2, Wc / 2, 0, 0.04, 2.05, Hh, wall_m)                        # dintel
        cb(-dwl / 2 - 0.03, -dwl / 2, 0, 0.05, 0, 2.05, 3)                    # marco aluminio
        cb(dwl / 2, dwl / 2 + 0.03, 0, 0.05, 0, 2.05, 3)
        cb(-Wc / 2, Wc / 2, 0, Dc, Hh, Hh + 0.05, 7)                          # cielorraso
        cb(-Wc / 2 + 0.06, Wc / 2 - 0.06, 0.06, Dc - 0.06, Hh - 0.02, Hh, 68)  # luminaria LED
        # pasamanos (3 lados en servicio, fondo en A/B)
        cb(-0.55, 0.55, Dc - 0.075, Dc - 0.03, 0.88, 0.92, 10)
        cb(-0.55, -0.50, Dc - 0.075, Dc - 0.03, 0.80, 0.88, 10)
        cb(0.50, 0.55, Dc - 0.075, Dc - 0.03, 0.80, 0.88, 10)
        if eid == "S":
            for sgn in (-1, 1):
                cb(sgn * (Wc / 2 - 0.075), sgn * (Wc / 2 - 0.03), 0.35, Dc - 0.20, 0.88, 0.92, 10)
        # columna de pulsadores (COP) en lateral derecho junto a la puerta
        n_st = len(stops[eid])
        rows = (n_st + 1) // 2
        cb(Wc / 2 - 0.04, Wc / 2 - 0.03, 0.14, 0.50, 0.80, 0.90 + rows * 0.062 + 0.06, 10)
        for k in range(n_st):
            colk, rowk = k % 2, k // 2
            vv = 0.22 + colk * 0.18
            zz = 0.90 + rowk * 0.062
            cb(Wc / 2 - 0.048, Wc / 2 - 0.04, vv, vv + 0.04, zz, zz + 0.04, 68)
        # alarma / apertura
        cb(Wc / 2 - 0.048, Wc / 2 - 0.04, 0.22, 0.30, 0.82, 0.86, 54)
        if eid != "S":
            # espejo + PANTALLA LED (clima, hora, pronostico, piso y direccion) en el fondo
            cb(-0.55, 0.55, Dc - 0.032, Dc - 0.03, 0.30, 1.05, 18)
            if face == "S":
                bx_, by_ = cxc, dcab + Dc - 0.031
            elif face == "N":
                bx_, by_ = cxc, dcab - Dc + 0.031
            elif face == "E":
                bx_, by_ = dcab - Dc + 0.031, cyc
            else:
                bx_, by_ = dcab + Dc - 0.031, cyc
            cb(-0.40, 0.40, Dc - 0.032, Dc - 0.028, 1.34, 2.06, 69)            # marco de la pantalla (negro)
            sign_quad(bm, face, bx_ - cxc, by_ - cyc, 1.70, 0.74, 0.66, 0.0, MI["cabd"][eid])
        cab = finish(f"CAB_{eid}", bm, (cxc, cyc, 0.0))
        # ---------------- HOJAS ----------------
        hw = dwl * 0.24
        def leaf(name, along, plane_c, z0, mi, thick=0.05, hgt=2.12):
            bml = bmesh.new()
            if face in ("S", "N"):
                add_box(bml, -hw, hw, -thick / 2, thick / 2, 0, hgt, mi)
                loc = (along, plane_c, z0)
            else:
                add_box(bml, -thick / 2, thick / 2, -hw, hw, 0, hgt, mi)
                loc = (plane_c, along, z0)
            return finish(name, bml, loc)
        lm = MI["bsteel"] if eid == "S" else 10
        am0 = cxc if face in ("S", "N") else cyc
        cab_leaf_plane = dcab + (0.05 if face in ("S", "W") else -0.05)
        for sdl, sn in ((-1, "L"), (1, "R")):
            leaf(f"CD_{eid}_{sn}", am0 + sdl * dwl * 0.245, cab_leaf_plane, 0.0, lm)
        for r in recs:
            for sdl, sn in ((-1, "L"), (1, "R")):
                leaf(f"LD_{eid}_{r['level']}_{sn}", r["am"] + sdl * dwl * 0.245, r["plane"], r["z0"], lm, 0.06, 2.14)
        # manifiesto
        out_dir = {"S": (0, -1), "N": (0, 1), "E": (1, 0), "W": (-1, 0)}[face]
        if face in ("S", "N"):
            slideL, slideR = [-1, 0, 0], [1, 0, 0]
        else:
            slideL, slideR = [0, 0, 1], [0, 0, -1]          # y local -> -z glTF
        man["elevators"][eid] = {
            "face": face, "dw": dwl, "dist": round(dwl * 0.5 - 0.02, 3),
            "stops": [{"level": lv, "z": levz[lv]} for lv in stops[eid]],
            "cab": f"CAB_{eid}", "cabLeaves": [f"CD_{eid}_L", f"CD_{eid}_R"],
            "slide": {"L": slideL, "R": slideR},
            "outDirGltf": [out_dir[0], 0, -out_dir[1]],
            "cabCenterGltf": g(cxc, cyc, 0.0),
            "dispMat": f"M_Display{eid}", "cabDispMat": f"M_CabDisplay{eid}" if eid != "S" else None,
            "hasCabDisplay": eid != "S", "metal": eid == "S",
        }
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    outp = ASSETS / "ascensores.glb"
    bpy.ops.export_scene.gltf(filepath=str(outp), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_normals=True, export_materials="EXPORT")
    (ASSETS / "ascensores.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    for ob in objs:
        ob.hide_render = True
    print(f"[V135] ascensores.glb: {len(objs)} objetos, {outp.stat().st_size / 1024:.1f} KB")


def main():
    data = json.loads(GEOM_JSON.read_text(encoding="utf-8"))
    npt, env, cols_ha, cores = data["niveles_npt"], data["tower_envelope"], data["columns_ha_planta_tipo"], data["vertical_cores_plumb"]
    balcon, btec, tz = data["balcon_v135"], data["balcon_tecnico_sur"], data["terraza_p14_v109"]
    x_min, x_mid, x_max = env["x_min"], env["x_mid"], env["x_max"]
    y_s, y_gl, y_be = env["y_south"], env["y_north_glazing"], env["y_balcony_edge"]
    rail_h, step_z = env["balcony_railing_pure_glass_h"], npt["paso_piso_tipo_m"]

    exact_lat_ops = [
        {"id": "V1_bano_master", "y0": 0.51, "y1": 1.31, "sill": 1.10, "head": 2.40, "type": "V1"},
        {"id": "V2_master_suite", "y0": 2.95, "y1": 5.13, "sill": 0.08, "head": 2.44, "type": "V2"},
        {"id": "V1_bano_sec", "y0": 5.85, "y1": 6.65, "sill": 1.10, "head": 2.40, "type": "V1"},
        {"id": "V2_dorm2", "y0": 7.20, "y1": 9.38, "sill": 0.08, "head": 2.44, "type": "V2"},
        {"id": "PV1_living", "y0": 10.77, "y1": 13.84, "sill": 0.04, "head": 2.44, "type": "PV1"},
    ]

    muros_doc = json.loads(MUROS_GJ.read_text(encoding="utf-8"))
    puertas_doc = json.loads(PUERTAS_GJ.read_text(encoding="utf-8"))
    errata = json.loads(ERRATA_JSON.read_text(encoding="utf-8"))["overrides_croquis"]
    ss_doc = json.loads(SS_GJ.read_text(encoding="utf-8"))
    pb_doc = json.loads(PB_GJ.read_text(encoding="utf-8"))
    ep_doc = json.loads(EP_GJ.read_text(encoding="utf-8"))
    coch_doc = json.loads(COCHERAS_GJ.read_text(encoding="utf-8"))
    osm_doc = json.loads(OSM_WGS84.read_text(encoding="utf-8"))
    osm_raw = json.loads(OSM_RAW.read_text(encoding="utf-8"))

    signed_dist_land, terrain_z, street_z_roque, anfi_data = build_shoreline_and_anfi_field(osm_doc)

    interior_wall_polys = []
    for f in muros_doc["features"]:
        if f["properties"].get("tipo") == "muro_mamposteria":
            ring = f["geometry"]["coordinates"][0]
            pts = [(p[0], p[1]) for p in (ring[:-1] if ring[0] == ring[-1] else ring)]
            if len(pts) < 3:
                continue
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if max(xs) < x_min + 0.30 or min(xs) > x_max - 0.30 or max(ys) < y_s + 0.30:
                continue
            if min(ys) > y_gl - 0.25:
                continue
            if 10.5 <= min(xs) and max(xs) <= 18.5 and 3.8 <= min(ys) and max(ys) <= 4.7:
                continue
            interior_wall_polys.append(pts)

    _p1 = json.loads(P1_WALLS_JSON.read_text(encoding="utf-8"))["rects"]
    P1_RECTS = []
    for (rx0, rx1, ry0, ry1) in _p1:
        cx_, cy_ = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        if cx_ < 0.85 or cx_ > 28.05 or cy_ < 0.40 or cy_ > 14.10:
            continue   # envolvente (fachadas, vidrios, muro Sur) ya la construye el builder con sus aberturas
        P1_RECTS.append((rx0, rx1, ry0, ry1))

    DOOR_OVERRIDES = {
        "PTA_A_ASC_PALIER":   ((21.12, 8.41), (21.12, 9.53)),
        "PTA_B_ASC_PALIER":   (( 7.79, 8.41), ( 7.79, 9.53)),
        "PTA_A_INGRESO_CIRC": ((21.86, 7.95), (22.85, 7.95)),
        "PTA_A_DORM2":        ((23.13, 6.82), (23.13, 7.80)),
        "PTA_B_DORM2":        (( 5.78, 6.82), ( 5.78, 7.80)),
        "PTA_A_SUITE_MASTER": ((21.95, 5.35), (22.93, 5.35)),
        "PTA_B_SUITE_MASTER": (( 5.86, 5.35), ( 6.95, 5.35)),
        "PTA_A_BANO_MASTER":  ((23.60, 1.72), (24.40, 1.72)),
        "PTA_B_BANO_MASTER":  (( 4.51, 1.72), ( 5.31, 1.72)),
        "PTA_A_BANO3":        ((19.83, 2.95), (19.83, 3.85)),
        "PTA_B_DORM3":        (( 7.55, 3.45), ( 8.85, 3.45)),
        "PTA_B_BANO3":        (( 8.75, 5.47), ( 8.75, 6.65)),
    }
    door_specs = []
    for f in puertas_doc["features"]:
        did = f["properties"]["id"]
        # PIN #9: Excluir puertas batientes sobre ascensores -> quedan UNICAMENTE puertas automaticas metalicas de acero!
        if did in ("PTA_COMUN_BALCON_TEC", "PTA_COMUN_ESCALERA", "PTA_COMUN_ASC_SERV", "PTA_A_ASC_PALIER", "PTA_B_ASC_PALIER"):
            continue
        p0, p1 = DOOR_OVERRIDES.get(did, (tuple(f["geometry"]["coordinates"][0]), tuple(f["geometry"]["coordinates"][1])))
        door_specs.append((did, p0, p1, float(f["properties"].get("altura_m", 2.10))))
    door_specs.append(("PTA_B_INGRESO_CIRC", (6.06, 7.95), (7.05, 7.95), 2.10))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col_all = bpy.data.collections.new("TorreEdmon_V133")
    scene.collection.children.link(col_all)

    mats = [
        make_mat("M_IvoryPlaster", "#EDE6DB", 0.0, 0.72),          # 0
        make_mat("M_ConcreteHA", "#B8B5AE", 0.0, 0.78),            # 1
        make_mat("M_OakCeiling", "#A98F71", 0.0, 0.56),            # 2
        make_mat("M_AluarA40Black", "#C3C7CA", 0.0, 0.55),        # 3 CARPINTERIA = ALUMINIO ANODIZADO NATURAL (nombre legacy)
        make_mat("M_GlassRail", "#CCE6F0", 0.0, 0.06, alpha=0.22), # 4
        make_mat("M_WindowGlass", "#8BA9BA", 0.1, 0.08, alpha=0.40), # 5
        make_mat("M_InteriorFloor", "#C8B397", 0.0, 0.52),         # 6
        make_mat("M_InteriorWall", "#F5F2EC", 0.0, 0.80),          # 7
        make_mat("M_CounterStone", "#D6D1C7", 0.0, 0.36),          # 8
        make_mat("M_WoodDoor", "#8B6A4C", 0.0, 0.48),              # 9
        make_mat("M_SteelAppliance", "#AEB4BA", 0.25, 0.35),       # 10
        make_mat("M_GrillHearth", "#2E2B29", 0.0, 0.88),           # 11
        make_mat("M_PoolDeck", "#DFD7C8", 0.0, 0.66),              # 12
        make_mat("M_PoolWater", "#278CA6", 0.0, 0.06, alpha=0.78), # 13
        make_mat("M_PoolTile", "#1A5F78", 0.0, 0.30),              # 14
        make_mat("M_GymRubber", "#2A2D31", 0.0, 0.88),             # 15
        make_mat("M_GymFrame", "#C3C7CA", 0.0, 0.55),             # 16 aluminio
        make_mat("M_GymAccent", "#A98F71", 0.25, 0.45),            # 17
        make_mat("M_GymMirror", "#C8D8E4", 0.92, 0.04),            # 18
        make_mat("M_ParkingLine", "#E2C36B", 0.0, 0.75),           # 19
        make_mat("M_BarrancaGrass", "#4A6E3A", 0.0, 0.90),         # 20
        make_mat("M_BasaltTalud", "#3A3C40", 0.0, 0.92),           # 21
        make_mat("M_RoadAsphalt", "#34383E", 0.0, 0.84),           # 22
        make_mat("M_CostaneraMedian", "#5A8048", 0.0, 0.86),       # 23
        make_mat("M_PromenadeStone", "#C6C0B4", 0.0, 0.76),        # 24
        make_mat("M_AnfiConcrete", "#A5ABB2", 0.0, 0.80),          # 25
        make_mat("M_AnfiStageFloor", "#4E4A47", 0.0, 0.78),        # 26
        make_mat("M_CivicBldg", "#DDD4C5", 0.0, 0.74),             # 27
        make_mat("M_Neighbor", "#CAC6BE", 0.0, 0.78),              # 28
        make_mat("M_LinderoBrick", "#9D5B45", 0.0, 0.82),          # 29
        make_mat("M_TreeFoliage", "#365B2F", 0.0, 0.84),           # 30
        make_mat("M_TreeTrunk", "#5B432C", 0.0, 0.90),             # 31
        make_mat("M_RiverParana", "#1E516B", 0.08, 0.10),          # 32
        make_mat("M_ParaguayShore", "#526E47", 0.0, 0.88),         # 33
        make_mat("M_SteelRail", "#2B3038", 0.80, 0.35),            # 34
        make_mat("M_FurnitureCream", "#DFD6C7", 0.0, 0.82),        # 35
        make_mat("M_GateLouverDark", "#2A2E35", 0.75, 0.38),       # 36
        make_mat("M_GlassFrosted", "#CFE0E6", 0.0, 0.25, alpha=0.50), # 37
        make_mat("M_AnfiSlate", "#3D4A59", 0.0, 0.70),             # 38
        make_mat("M_AnfiBlackSteel", "#1A1C20", 0.75, 0.32),       # 39
        make_mat("M_ChaletStucco", "#E6DAC8", 0.0, 0.76),          # 40
        make_mat("M_AnfiTealAccent", "#22A68C", 0.0, 0.72),        # 41
        make_mat("M_TerracottaTile", "#A8483B", 0.0, 0.78),        # 42
        make_mat("M_AnfiMural", "#3E7C78", 0.0, 0.80),             # 43
        make_mat("M_OvenGlass", "#14161A", 0.30, 0.12),            # 44
        make_mat("M_TinRoof", "#6D767F", 0.45, 0.55),              # 45: techos viviendas pequenas
        make_mat("M_ObeliskStone", "#E2DDD2", 0.0, 0.62),          # 46: basamento piedra monolito
        make_mat("M_TreeFoliageLight", "#4C7A38", 0.0, 0.82),      # 47: vegetacion subtropical clara barranca
        make_mat("M_CeramicWhite", "#F4F5F7", 0.0, 0.16),          # 48: sanitarios blancos (inodoro, bidet, bacha, lavadora)
        make_mat("M_FabricSofa", "#CFC7BA", 0.0, 0.88),            # 49: tapizado lino calido sofas y sillas
        make_mat("M_BedLinen", "#ECEAE4", 0.0, 0.86),              # 50: ropa de cama y almohadas
        make_mat("M_BedThrow", "#6E7D8B", 0.0, 0.84),              # 51: pie de cama / detalles textiles
        make_mat("M_PlacardWood", "#B89F82", 0.0, 0.56),           # 52: placards, vestidores y muebles madera roble
        make_mat("M_RugWarm", "#ABA193", 0.0, 0.92),               # 53: alfombra estar
        make_mat("M_FireRed", "#C81D25", 0.32, 0.30),              # 54: matafuego y nicho hidrante incendio
        make_mat("M_MetalMesh", "#394049", 0.82, 0.36),            # 55: estructura metalica de mallas balcon tecnico AA
        make_mat("M_ACUnitWhite", "#E3E6EA", 0.08, 0.42),          # 56: condensadoras exteriores aire acondicionado
        make_mat("M_ExitGreen", "#1A9E52", 0.0, 0.30),             # 57: senaletica SALIDA escalera presurizada
        make_mat("M_PorticoSand", "#CEC3B2", 0.0, 0.72),           # 58: hormigon arena calido portico 414 (FRENTE 1..5.JPG)
        make_mat("M_GoldBrass", "#C8A45D", 0.85, 0.28),            # 59: luminaria anillos dorados hall (HALL DE ACCESO 2.JPG)
        make_mat("M_BasaltStone", "#3D3A37", 0.0, 0.86),           # 60: talud mineral de basalto Costanera 7 franjas
        make_mat("M_BikePathRed", "#8E4B3F", 0.0, 0.78),           # 61: bicisenda terracota Costanera
        make_mat("M_BeachSand", "#E4D3B3", 0.0, 0.90),             # 62: Playa San Jose Encarnacion
        make_mat("M_SkylineLight", "#D7DFE6", 0.05, 0.65),         # 63: torres skyline Encarnacion
        make_mat("M_SkylineGlass", "#6C88A1", 0.30, 0.25),         # 64: fachadas vidriadas Encarnacion
        make_mat("M_ChampagneAlum", "#C3C7CA", 0.0, 0.55),        # 65: carpinteria champagne hall doble altura
        make_mat("M_SanRoqueGreenRoof", "#2B6A45", 0.15, 0.56),    # 66: techo verde canonico Parroquia San Roque (Candado #7)
        make_mat("M_CivicCream", "#EAE2D3", 0.0, 0.68),            # 67: mamposteria clara Palacio Legislativo / Museo Cambas / San Roque
        make_mat("M_ParkLampWarm", "#FFE9B8", 0.0, 0.18),          # 68: cabezal luminico calido farolas Parque Paraguayo
    ]

    # ---- V135: materiales nuevos (indices 69+) ----
    def add_mat(m):
        mats.append(m)
        return len(mats) - 1

    def tex_mat(name, png):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(str(SIGN_DIR / png))
        nt.links.new(tn.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.55
        return m

    M_LED = add_mat(make_mat("M_LedPanel", "#0B0F14", 0.0, 0.3))                 # 69
    M_WALNUT = add_mat(make_mat("M_WalnutWood", "#6E4A2E", 0.0, 0.5))            # 70 revestimiento madera cabinas A/B
    M_BSTEEL = add_mat(make_mat("M_BrushedSteel", "#B9BEC4", 0.0, 0.38))         # 71 revestimiento metalico servicio
    M_DISPL = {k: add_mat(make_mat(f"M_Display{k}", "#04070B", 0.0, 0.4)) for k in "ABS"}
    M_CABD = {k: add_mat(make_mat(f"M_CabDisplay{k}", "#04070B", 0.0, 0.4)) for k in "AB"}
    DISP_MAT.update(M_DISPL)
    M_LEAFB = add_mat(make_mat("M_LeafBig", "#2F6B3A", 0.0, 0.8))
    M_LEAFB2 = add_mat(make_mat("M_LeafBig2", "#3F8247", 0.0, 0.8))
    M_FERN = add_mat(make_mat("M_Fern", "#4C8A3A", 0.0, 0.8))
    M_FLR = [add_mat(make_mat("M_FlowerRed", "#C8383A", 0.0, 0.7)), add_mat(make_mat("M_FlowerYellow", "#E8C23A", 0.0, 0.7)),
             add_mat(make_mat("M_FlowerViolet", "#8A5BC4", 0.0, 0.7)), add_mat(make_mat("M_FlowerWhite", "#F2F0E8", 0.0, 0.7))]
    M_VGBASE = add_mat(make_mat("M_VerticalGardenBase", "#26352A", 0.0, 0.9))
    M_SOIL = add_mat(make_mat("M_Soil", "#4A3B2C", 0.0, 0.95))
    M_EVGREEN = add_mat(make_mat("M_EVGreen", "#19A05A", 0.0, 0.7))
    M_FIRE = 54
    SIGNS = {n: add_mat(tex_mat("M_Sign_" + n, n + ".png")) for n in
             ("salida_der", "salida_izq", "hall_der", "hall_izq", "entrada", "ingreso_egreso", "ev", "matafuego", "balde",
              "nivel_ss", "nivel_pb", "nivel_ep")}
    MI = {"walnut": M_WALNUT, "bsteel": M_BSTEEL, "cabd": M_CABD}

    # =========================================================================
    # GLB 1: TORRE EDMON INTEGRAL V130 (100% CROQUIS + BASAMENTO GEOJSON VECTORIZADO)
    # =========================================================================
    bm_t = bmesh.new()

    # =========================================================================
    # 1A. BASAMENTO SS, PB, EP, FRENTE Y COCHERAS GENERADOS DESDE GEOJSON V130
    # =========================================================================
    def add_organic_crown(bm, cx: float, cy: float, z0: float, z1: float, rad: float, mi: int):
        h = z1 - z0
        vb = bm.verts.new((cx, cy, z0))
        vt = bm.verts.new((cx, cy, z1))
        r1 = [bm.verts.new((cx + math.cos(k * math.pi / 4.0) * rad, cy + math.sin(k * math.pi / 4.0) * rad, z0 + h * 0.38)) for k in range(8)]
        r2 = [bm.verts.new((cx + math.cos((k + 0.5) * math.pi / 4.0) * rad * 0.72, cy + math.sin((k + 0.5) * math.pi / 4.0) * rad * 0.72, z0 + h * 0.74)) for k in range(8)]
        for k in range(8):
            kn = (k + 1) % 8
            for fv in ((vb, r1[kn], r1[k]), (r1[k], r1[kn], r2[k]), (r1[kn], r2[kn], r2[k]), (vt, r2[k], r2[kn])):
                bm.faces.new(fv).material_index = mi

    def poly_bbox(ring):
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        return min(xs), max(xs), min(ys), max(ys)

    def build_level_from_geojson(doc):
        for f in doc["features"]:
            pr = f["properties"]
            tp = pr.get("tipo", "")
            g = f["geometry"]
            if g["type"] != "Polygon":
                continue
            ring = g["coordinates"][0]
            pts = [(p[0], p[1]) for p in (ring[:-1] if ring[0] == ring[-1] else ring)]
            if len(pts) < 3:
                continue
            x0, x1, y0, y1 = poly_bbox(pts)
            mat_i = int(pr.get("mat", 0))

            if tp in ("losa", "muro_perimetral", "muro_interior", "hall_piso", "palier", "patio", "recinto_gym", "cubierta_basamento"):
                add_poly(bm_t, pts, float(pr["z0"]), float(pr["z1"]), mat_i)
            elif tp == "rampa":
                add_ramp_x(bm_t, x0, x1, y0, y1, float(pr["z_x0"]), float(pr["z_x1"]), 0.22, mat_i)
            elif tp == "vidrio_frente":
                zv0, zv1 = float(pr["z0"]), float(pr["z1"])
                if pr.get("id") == "PB_VIDRIO_HALL_PRINCIPAL":
                    # PIN #3 V131: Marco en relieve de material del portico (M_PorticoSand mat 58) cubriendo 4 panos de vidrio + puerta doble central!
                    # Marco saliente en relieve (X=25.35..25.88, Y=7.90..14.06, Z=0.00..3.05)
                    add_box(bm_t, 25.35, 25.88, y0, y0 + 0.32, 0.00, 3.05, 58)          # jamba relieve Sur
                    add_box(bm_t, 25.35, 25.88, y1 - 0.32, y1, 0.00, 3.05, 58)          # jamba relieve Norte
                    add_box(bm_t, 25.35, 25.88, y0, y1, 2.72, 3.05, 58)                 # dintel relieve superior
                    add_box(bm_t, 25.66, 25.72, y0 + 0.32, y1 - 0.32, 2.69, 2.72, 68)   # tira LED calida bajo dintel
                    # 4 panos de vidrio exactos (Y=8.22..13.74 -> 4 x 1.38 m) con puerta doble central (panos 2 y 3)
                    yi0, yi1 = y0 + 0.32, y1 - 0.32
                    pw = (yi1 - yi0) / 4.0
                    add_box(bm_t, x0, x1, yi0, yi1, zv0, 2.72, mat_i)                   # 4 panos de vidrio PB
                    add_box(bm_t, x0 - 0.02, x1 + 0.02, yi0, yi1, 0.00, 0.06, 3)        # zocalo/umbral
                    add_box(bm_t, x0 - 0.02, x1 + 0.02, yi0, yi1, 2.66, 2.72, 3)        # cabezal 4 panos
                    for km in range(5):
                        my = yi0 + km * pw
                        add_box(bm_t, x0 - 0.03, x1 + 0.03, my - 0.035, my + 0.035, 0.00, 2.72, 3)
                    # Hojas de puerta doble central (panos 2 y 3: yi0+pw .. yi0+3*pw) con bastidores y barrales inox
                    yd_l, yd_m, yd_r = yi0 + pw, yi0 + 2.0 * pw, yi0 + 3.0 * pw
                    add_box(bm_t, x0 - 0.04, x1 + 0.04, yd_l + 0.04, yd_r - 0.04, 0.05, 0.13, 3)
                    add_box(bm_t, x0 - 0.04, x1 + 0.04, yd_l + 0.04, yd_r - 0.04, 2.58, 2.66, 3)
                    add_box(bm_t, x0 - 0.04, x1 + 0.04, yd_m - 0.05, yd_m - 0.015, 0.05, 2.66, 3)
                    add_box(bm_t, x0 - 0.04, x1 + 0.04, yd_m + 0.015, yd_m + 0.05, 0.05, 2.66, 3)
                    # Doble barral vertical acero inoxidable (puerta doble de entrada)
                    add_box(bm_t, x0 - 0.09, x1 + 0.09, yd_m - 0.14, yd_m - 0.10, 0.86, 1.86, 10)
                    add_box(bm_t, x0 - 0.09, x1 + 0.09, yd_m + 0.10, yd_m + 0.14, 0.86, 1.86, 10)
                    # Vidrio superior doble altura sobre el marco en relieve (Z=3.05..zv1), alineado a los 4 panos
                    add_box(bm_t, x0, x1, y0, y1, 3.05, zv1, mat_i)
                    add_box(bm_t, x0 - 0.02, x1 + 0.02, y0, y1, zv1 - 0.06, zv1, 65)
                    for km in range(5):
                        my = yi0 + km * pw
                        add_box(bm_t, x0 - 0.02, x1 + 0.02, my - 0.035, my + 0.035, 3.05, zv1, 65)
                else:
                    add_box(bm_t, x0, x1, y0, y1, zv0, zv1, mat_i)
                    n_mull = max(2, int(round((y1 - y0) / 1.45)))
                    for km in range(n_mull + 1):
                        my = y0 + (y1 - y0) * (km / n_mull)
                        add_box(bm_t, x0 - 0.02, x1 + 0.02, my - 0.035, my + 0.035, zv0 - 0.04, zv1, 65)
                    add_box(bm_t, x0 - 0.02, x1 + 0.02, y0, y1, zv0 - 0.04, zv0 + 0.04, 65)
                    add_box(bm_t, x0 - 0.02, x1 + 0.02, y0, y1, zv1 - 0.06, zv1, 65)
                    if zv1 > 3.2:
                        add_box(bm_t, x0 - 0.02, x1 + 0.02, y0, y1, 2.50, 2.58, 65)
                    if "doors_y" in pr:
                        dy0, dy1 = pr["doors_y"]
                        dym = (dy0 + dy1) * 0.5
                        add_box(bm_t, x0 - 0.04, x1 + 0.04, dym - 0.04, dym + 0.04, 0.90, 1.75, 10)
            elif tp == "vidrio_interior":
                zv0, zv1 = float(pr["z0"]), float(pr["z1"])
                add_box(bm_t, x0, x1, y0, y1, zv0, zv1, mat_i)
                add_box(bm_t, x0, x1, y0 - 0.02, y1 + 0.02, zv1 - 0.04, zv1 + 0.01, 65)
            elif tp == "porton_lm":
                zp0, zp1 = float(pr["z0"]), float(pr["z1"])
                # Pilares en L.M. + porton de lamas oscuras
                add_box(bm_t, x0 - 0.08, x1 + 0.08, y0 - 0.14, y0 + 0.06, zp0, zp1 + 0.18, 58)
                add_box(bm_t, x0 - 0.08, x1 + 0.08, y1 - 0.06, y1 + 0.14, zp0, zp1 + 0.18, 58)
                add_box(bm_t, x0 - 0.08, x1 + 0.08, y0 - 0.14, y1 + 0.14, zp1, zp1 + 0.24, 58)
                # V135: PORTON TIPO REJA (transparente): se ve el trafico de frente; sirve para ingreso y egreso por aproximacion
                xm_g = (x0 + x1) * 0.5
                for zr_ in (zp0 + 0.05, zp1 - 0.10, (zp0 + zp1) * 0.5 - 0.03):
                    add_box(bm_t, xm_g - 0.03, xm_g + 0.03, y0 + 0.04, y1 - 0.04, zr_, zr_ + 0.07, 34)
                n_b = max(6, int(round((y1 - y0 - 0.08) / 0.13)))
                for kb in range(n_b + 1):
                    yb = y0 + 0.04 + (y1 - y0 - 0.08) * kb / n_b
                    add_box(bm_t, xm_g - 0.018, xm_g + 0.018, yb - 0.014, yb + 0.014, zp0 + 0.05, zp1 - 0.03, 34)
                sw_g = min(1.7, (y1 - y0))
                sign_quad(bm_t, "E", x1 + 0.08, (y0 + y1) * 0.5, zp1 + 0.12, sw_g, sw_g * 0.375, 0.005, SIGNS["ingreso_egreso"])
                sign_quad(bm_t, "W", x0 - 0.08, (y0 + y1) * 0.5, zp1 + 0.12, sw_g, sw_g * 0.375, 0.005, SIGNS["ingreso_egreso"])
            elif tp == "escalera_frente":
                # PIN #1, #2 & #3 V132 (EXACTO FRENTE 1.JPG y FRENTE 3.JPG!):
                # Escaleras en DEGRADE en la VEREDA (X=38.50..40.55) emergiendo progresivamente de la pendiente de la vereda hacia el Norte!
                z_top, z_bot = -0.05, -1.35
                # Meseta superior continua en vereda pegada al frente vidriado y portico (X=38.50..38.94, Y=0.30..14.72)
                add_box(bm_t, 38.50, 38.94, 0.30, 14.72, z_bot - 0.25, z_top, mat_i)
                # 6 peldanos en degrade saliendo hacia la calle (X=38.94..40.56) con arranque escalonado desde la vereda inclinada
                n_st = 6
                dx_t = 0.27
                dz_r = (z_top - z_bot) / (n_st + 1)
                for st in range(n_st):
                    xs0 = 38.94 + st * dx_t - 0.02
                    xs1 = 38.94 + (st + 1) * dx_t
                    z_hi = z_top - (st + 1) * dz_r
                    # Cada peldano arranca en Sur justo donde la vereda inclinada alcanza su cota (efecto degrade continuo FRENTE 1/3.JPG!)
                    ys0 = 1.60 + st * 2.05
                    ys1 = 14.72
                    add_box(bm_t, xs0, xs1, ys0, ys1, z_bot - 0.30, z_hi, mat_i)
                # Murete lateral Norte en hormigon arena (Y=14.70..14.92, exacto FRENTE 1.JPG y FRENTE 3.JPG!) separando escalera de rampa PB
                add_box(bm_t, 38.50, 40.60, 14.70, 14.92, z_bot - 0.30, 0.85, 58)

    build_level_from_geojson(ss_doc)
    build_level_from_geojson(pb_doc)
    build_level_from_geojson(ep_doc)

    # ======================= V135: SENALETICA DE COCHERAS (SS / PB / EP) =======================
    LV_Z = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"]}
    NIV_SIGN = {"SS": "nivel_ss", "PB": "nivel_pb", "EP": "nivel_ep"}
    cols_sorted = sorted(cols_ha, key=lambda c: (c["center"][0], c["center"][1]))
    for lv_k, z_l in LV_Z.items():
        zf = z_l + 0.02
        for ic, col_c in enumerate(cols_sorted):
            cx0_, cx1_ = col_c["x_range"]
            cy0_, cy1_ = col_c["y_range"]
            xc_, yc_ = (cx0_ + cx1_) * 0.5, (cy0_ + cy1_) * 0.5
            wy_ = min(0.62, (cy1_ - cy0_) - 0.06)
            if xc_ > 25.0:                       # columnas de fachada exterior (fuera del garaje / hall): sin senaletica
                continue
            # flechas de circulacion en caras Este/Oeste de las columnas
            if xc_ > 6.0 and ic % 2 == 0:
                sign_quad(bm_t, "W", cx0_, yc_, zf + 2.02, wy_, wy_ * 0.375, 0.006, SIGNS["salida_der"])
            if xc_ > 16.0 and ic % 2 == 1:
                sign_quad(bm_t, "E", cx1_, yc_, zf + 2.02, wy_, wy_ * 0.375, 0.006, SIGNS["hall_izq"])
            if xc_ < 12.0 and ic % 3 == 0:
                sign_quad(bm_t, "W", cx0_, yc_, zf + 2.02, wy_, wy_ * 0.375, 0.006, SIGNS["hall_der"])
            # matafuegos con cartel en algunas columnas (cara Sur o Norte segun posicion)
            if (ic + {"SS": 0, "PB": 1, "EP": 2}[lv_k]) % 3 == 0:
                fc = "S" if yc_ > 9.0 else "N"
                yface = cy0_ if fc == "S" else cy1_
                sgf = -1.0 if fc == "S" else 1.0
                add_cyl_fast(bm_t, xc_, yface + sgf * 0.09, zf + 0.82, zf + 1.30, 0.075, 8, 54)           # cuerpo
                add_box(bm_t, xc_ - 0.03, xc_ + 0.03, yface + sgf * 0.05 - 0.03, yface + sgf * 0.05 + 0.03, zf + 1.30, zf + 1.40, 3)   # valvula
                add_box(bm_t, xc_ - 0.08, xc_ + 0.08, yface - (0.0 if fc == "N" else 0.02), yface + (0.02 if fc == "N" else 0.0), zf + 1.12, zf + 1.16, 3)  # fleje
                sign_quad(bm_t, fc, xc_, yface, zf + 1.82, 0.34, 0.127, 0.006, SIGNS["matafuego"])
        # estacion de baldes de arena (incendio) junto al nucleo de servicio
        bx_, by_ = 13.18, 5.20
        for k_b in range(3):
            add_frustum_rect(bm_t, bx_ + 0.12, by_ + 0.36 * k_b + 0.18, 0.30, 0.30, 0.24, 0.24, zf + 0.30, zf + 0.62, 54)
        add_box(bm_t, 13.05, 13.45, 5.00, 6.20, zf + 0.20, zf + 0.30, 3)                                  # estante
        sign_quad(bm_t, "E", 12.941, 5.60, zf + 1.45, 0.60, 0.225, 0.006, SIGNS["balde"])
        # cartel de nivel en el nucleo escalera/ascensor
        sign_quad(bm_t, "E", 12.941, 4.70, zf + 2.05, 0.80, 0.30, 0.006, SIGNS[NIV_SIGN[lv_k]])
        # plazas con CARGA ELECTRICA PARA VEHICULOS (EV): 3 por nivel, las mas cercanas al hall/ascensores
        stalls = []
        for f_c in coch_doc["features"]:
            if f_c["properties"].get("nivel") != lv_k:
                continue
            rg = f_c["geometry"]["coordinates"][0]
            sx0, sx1, sy0, sy1 = poly_bbox([(p[0], p[1]) for p in rg[:-1]])
            stalls.append(((sx0 + sx1) * 0.5, (sy0 + sy1) * 0.5, sx0, sx1, sy0, sy1))
        stalls.sort(key=lambda s_: math.hypot(s_[0] - 19.0, s_[1] - 9.0))
        for (scx, scy, sx0, sx1, sy0, sy1) in stalls[:3]:
            add_poly(bm_t, [(sx0 + 0.12, sy0 + 0.12), (sx1 - 0.12, sy0 + 0.12), (sx1 - 0.12, sy1 - 0.12), (sx0 + 0.12, sy1 - 0.12)], zf, zf + 0.012, M_EVGREEN)
            if (sx1 - sx0) >= (sy1 - sy0):                                  # plaza larga en X: cargador en el extremo Oeste
                px_, py_ = sx0 + 0.20, scy
                add_box(bm_t, px_ - 0.09, px_ + 0.09, py_ - 0.13, py_ + 0.13, zf, zf + 1.30, 48)
                add_box(bm_t, px_ - 0.07, px_ + 0.07, py_ - 0.11, py_ + 0.11, zf + 1.05, zf + 1.22, 68)
                sign_quad(bm_t, "E", px_ + 0.09, py_, zf + 1.80, 0.50, 0.25, 0.01, SIGNS["ev"])
            else:                                                           # plaza larga en Y: cargador en el extremo Sur
                px_, py_ = scx, sy0 + 0.20
                add_box(bm_t, px_ - 0.13, px_ + 0.13, py_ - 0.09, py_ + 0.09, zf, zf + 1.30, 48)
                add_box(bm_t, px_ - 0.11, px_ + 0.11, py_ - 0.07, py_ + 0.07, zf + 1.05, zf + 1.22, 68)
                sign_quad(bm_t, "N", px_, py_ + 0.09, zf + 1.80, 0.50, 0.25, 0.01, SIGNS["ev"])

    # PIN #3 V132: FRENTE CONTINUO ALINEADO EN L.M. X=38.50 (FRENTE 1.JPG & FRENTE 3.JPG):
    # 1) Cerramiento frontal vidriado transparente azulado con 6 parantes negros (Y=3.65..10.95, Z=-0.05..2.52)
    x_lm = 38.50
    z_acc = -0.05
    n_gf = 6
    for k_f in range(n_gf):
        py0 = 3.65 + k_f * ((10.95 - 3.65) / n_gf)
        py1 = 3.65 + (k_f + 1) * ((10.95 - 3.65) / n_gf)
        add_box(bm_t, x_lm - 0.025, x_lm + 0.025, py0 + 0.03, py1 - 0.03, z_acc, z_acc + 2.55, 4)
        add_box(bm_t, x_lm - 0.055, x_lm + 0.055, py0, py0 + 0.065, z_acc, z_acc + 2.60, 3)
    add_box(bm_t, x_lm - 0.055, x_lm + 0.055, 10.89, 10.95, z_acc, z_acc + 2.60, 3)

    # 2) PORTICO DE ACCESO PEATONAL "414" ADELANTADO Y ALINEADO AL FRENTE VIDRIADO EN X=38.50 (Y=10.95..14.80, Z=-0.05..2.98)!
    x_pt0, x_pt1 = 38.12, 38.82
    add_box(bm_t, x_pt0, x_pt1, 10.95, 11.32, z_acc, z_acc + 3.02, 58)        # pilar Sur portico alineado a frente vidriado
    add_box(bm_t, x_pt0, x_pt1, 14.42, 14.80, z_acc, z_acc + 3.02, 58)        # pilar Norte portico "414"
    add_box(bm_t, x_pt0, x_pt1, 10.95, 14.80, z_acc + 2.66, z_acc + 3.04, 58) # dintel continuo portico
    add_box(bm_t, x_pt1 - 0.02, x_pt1 + 0.04, 14.48, 14.74, z_acc + 2.08, z_acc + 2.42, 48) # chapa "414" lado Norte (FRENTE 3.JPG!)
    add_box(bm_t, x_pt1 - 0.14, x_pt1 - 0.08, 11.30, 11.36, z_acc + 0.08, z_acc + 2.66, 68) # tira LED calida Sur
    add_box(bm_t, x_pt1 - 0.14, x_pt1 - 0.08, 14.38, 14.44, z_acc + 0.08, z_acc + 2.66, 68) # tira LED calida Norte
    # 4 panos de vidrio negro/transparente con puerta doble central y barrales dentro del portico (FRENTE 1/3.JPG!)
    yi_p0, yi_p1 = 11.32, 14.42
    pw_p = (yi_p1 - yi_p0) / 4.0
    for k_pt in range(4):
        py0 = yi_p0 + k_pt * pw_p
        py1 = yi_p0 + (k_pt + 1) * pw_p
        add_box(bm_t, x_lm - 0.025, x_lm + 0.025, py0 + 0.03, py1 - 0.03, z_acc + 0.03, z_acc + 2.62, 5)
        add_box(bm_t, x_lm - 0.055, x_lm + 0.055, py0, py0 + 0.06, z_acc, z_acc + 2.66, 3)
    add_box(bm_t, x_lm - 0.055, x_lm + 0.055, yi_p1 - 0.06, yi_p1, z_acc, z_acc + 2.66, 3)
    add_box(bm_t, x_lm - 0.055, x_lm + 0.055, yi_p0, yi_p1, z_acc + 2.60, z_acc + 2.66, 3)
    add_box(bm_t, x_lm - 0.055, x_lm + 0.055, yi_p0, yi_p1, z_acc, z_acc + 0.06, 3)
    ym_p = (yi_p0 + yi_p1) * 0.5
    add_box(bm_t, x_lm - 0.08, x_lm + 0.08, ym_p - 0.12, ym_p - 0.08, z_acc + 0.88, z_acc + 1.84, 3) # barral izq puerta doble
    add_box(bm_t, x_lm - 0.08, x_lm + 0.08, ym_p + 0.08, ym_p + 0.12, z_acc + 0.88, z_acc + 1.84, 3) # barral der puerta doble
    # Solado de patio frontal vehiculos Norte (X=28.35..38.50, Y=14.82..20.61) a cota calle NP -1.40
    add_box(bm_t, 36.00, 38.50, 14.82, 20.61, -1.70, -1.40, 24)
    # Muro bajo perimetral techo basamento Oeste P1 (dentro del lote real X=-4.60..9.38)
    add_box(bm_t, -4.60, -4.36, -8.25, 20.85, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, -4.60, 9.38, -8.25, -8.01, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, -4.60, 17.85, 20.61, 20.85, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, 9.14, 9.38, -8.25, 0.00, npt["P1"], npt["P1"] + 0.90, 0)
    # Cubierta verde en azotea basamento Oeste P1 (reubicada exacta dentro de X=-4.36..0.56)
    z_p1g = npt["P1"]
    add_box(bm_t, -4.15, 0.25, -7.80, 20.30, z_p1g, z_p1g + 0.05, 20)
    add_box(bm_t, 0.25, 8.85, -7.80, -0.35, z_p1g, z_p1g + 0.05, 20)

    # Equipamiento interior de Locales Tecnicos SS (coordenadas verificadas en SS.geojson)
    z_ss = npt["SS"]
    # 2 tanques cilindricos de bombeo en Sala Tanques (X=20.25..28.11, Y=0.24..4.95)
    add_cyl_fast(bm_t, 25.55, 2.55, z_ss + 0.05, npt["PB"] - 0.50, 1.85, 16, 10)
    add_cyl_fast(bm_t, 21.85, 2.55, z_ss + 0.05, npt["PB"] - 0.50, 1.45, 16, 10)
    # Grupo Electrogeno (X=23.00..28.11, Y=5.30..9.85)
    add_box(bm_t, 24.30, 27.30, 6.60, 8.50, z_ss + 0.08, z_ss + 1.72, 3)
    # Transformador electrico en Cabina Trafo (X=31.20..38.30, Y=10.95..14.60)
    add_box(bm_t, 33.40, 35.80, 11.95, 13.60, z_ss + 0.08, z_ss + 1.85, 3)
    add_box(bm_t, 33.60, 35.60, 12.15, 13.40, z_ss + 1.85, z_ss + 2.15, 10)

    # Equipamiento Hall PB (100% DENTRO del ancho real Y=7.90..14.06!)
    # Puerta Hall -> Corredor Servicio junto a ascensor_a (X=17.70..18.90, Y=7.80)
    add_box(bm_t, 17.70, 18.96, 7.72, 7.90, 2.22, 2.55, 58)
    add_box(bm_t, 17.72, 18.92, 7.77, 7.85, 0.04, 2.22, 9)
    add_box(bm_t, 18.02, 18.62, 7.88, 7.94, 2.28, 2.48, 57)
    # Puerta servicio -> cocheras PB en extremo Oeste corredor (X=10.60, Y=6.74..7.89)
    add_box(bm_t, 10.56, 10.68, 6.74, 7.89, 2.22, 2.55, 7)
    add_box(bm_t, 10.58, 10.66, 6.78, 7.84, 0.04, 2.22, 10)
    # Toilette PB sanitarios (X=20.55..22.50, Y=3.59..5.65)
    add_box(bm_t, 20.59, 20.65, 4.35, 5.15, 0.04, 2.12, 9)
    add_box(bm_t, 21.85, 22.32, 4.70, 5.12, 0.04, 0.44, 48)
    add_box(bm_t, 21.65, 22.32, 3.68, 4.18, 0.45, 0.86, 52)
    # Escritorio de Recepcion + Cartel institucional DENTRO del Hall real (muro Norte Y=14.06, X=18.20..22.60)
    add_box(bm_t, 18.20, 22.40, 12.10, 12.82, 0.08, 0.92, 52)
    add_box(bm_t, 18.20, 22.40, 12.00, 12.92, 0.92, 1.08, 58)
    add_box(bm_t, 18.60, 22.00, 13.94, 14.06, 1.28, 2.52, 58)
    add_box(bm_t, 18.60, 22.00, 13.90, 13.96, 1.26, 1.34, 59)
    add_box(bm_t, 18.60, 22.00, 13.90, 13.96, 2.46, 2.54, 59)
    # Luminaria anillos dorados doble altura centrada en Hall real (X=23.2, Y=11.0)
    for az_r, rr in [(3.55, 0.55), (4.05, 0.72), (4.55, 0.44)]:
        add_cyl_fast(bm_t, 23.20, 11.00, az_r, az_r + 0.06, rr, 14, 59)

    # Palier Servicio PB y EP (puerta + hidrante + matafuego)
    for z_sv in (npt["PB"], npt["EP"]):
        add_box(bm_t, 12.94, 13.15, 6.66, 6.80, z_sv, z_sv + 2.55, 7)
        add_box(bm_t, 14.55, 14.85, 6.66, 6.80, z_sv, z_sv + 2.55, 7)
        add_box(bm_t, 13.15, 14.55, 6.66, 6.80, z_sv + 2.22, z_sv + 2.55, 7)
        add_box(bm_t, 13.17, 14.53, 6.70, 6.76, z_sv + 0.04, z_sv + 2.20, 5)
        add_box(bm_t, 13.80, 14.54, 4.20, 4.46, z_sv + 0.95, z_sv + 1.72, 54)
        add_cyl_fast(bm_t, 13.34, 4.38, z_sv + 0.96, z_sv + 1.48, 0.085, 8, 54)

    # 55 Cocheras vectorizadas EXACTAS desde cocheras_V130.geojson (a1..a22, b1..b17, c1..c16)
    z_map = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"]}
    for f in coch_doc["features"]:
        if f["properties"].get("tipo") != "cochera":
            continue
        lvl_c = f["properties"]["nivel"]
        zc = z_map[lvl_c]
        ring = f["geometry"]["coordinates"][0]
        x0, x1, y0, y1 = poly_bbox(ring)
        add_box(bm_t, x0, x1, y0, y0 + 0.08, zc + 0.01, zc + 0.03, 19)
        add_box(bm_t, x0, x1, y1 - 0.08, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_t, x0, x0 + 0.08, y0, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_t, x1 - 0.08, x1, y0, y1, zc + 0.01, zc + 0.03, 19)

    # 1B. 21 COLUMNAS + 4 NUCLEOS HUECOS (TABLA 3F EXACTA!) + ESCALERA REAL 13 PISOS
    for col in cols_ha:
        add_box(bm_t, col["x_range"][0], col["x_range"][1], col["y_range"][0], col["y_range"][1], npt["SS"], npt["TECHO_P13"], 1)

    core_doors_errata = errata["vertical_cores_plumb_doors"]

    def _lvl_door(cn_, lv_):
        v_ = core_doors_errata[cn_].get(lv_ if lv_ in ("SS", "PB", "EP", "P14") else "P1_P13", "CLOSED")
        return None if (not v_ or v_ == "CLOSED") else v_
    STOPS = {EL_ID[c_]: [lv_ for lv_ in LV_ORDER if _lvl_door(c_, lv_)] for c_ in ("ascensor_a", "ascensor_b", "ascensor_servicio")}
    for cname, cinfo in cores.items():
        cx0, cx1, cy0, cy1 = cinfo["x_range"][0], cinfo["x_range"][1], cinfo["y_range"][0], cinfo["y_range"][1]
        z_top = npt["TANQUE_TECHO"] if cname in ("escalera_presurizada", "ascensor_servicio") else npt["REMATE_CUBIERTA"]
        cd_map = core_doors_errata[cname]

        def resolve_door(lvl_key: str):
            val = cd_map.get(lvl_key, "CLOSED")
            return None if (not val or val == "CLOSED") else val

        for lvl_k, z_lo, z_hi in [("SS", npt["SS"], npt["PB"]), ("PB", npt["PB"], npt["EP"]), ("EP", npt["EP"], npt["P1"])]:
            df_b = resolve_door(lvl_k)
            if cname == "escalera_presurizada":
                dw_b = 1.50 if lvl_k == "PB" else 1.00
            elif cname == "ascensor_servicio":
                dw_b = 1.20
            else:
                dw_b = 1.00
            add_hollow_core(bm_t, cx0, cx1, cy0, cy1, z_lo, z_hi, df_b, dw_b, 2.22, 1)
            if df_b is not None:
                ym_c = (cy0 + cy1) * 0.5
                xd_c = (cx1 - 0.10) if df_b == "E" else (cx0 + 0.10)
                if cname != "escalera_presurizada":
                    landing_door(bm_t, EL_ID[cname], lvl_k, STOPS, cx0, cx1, cy0, cy1, df_b, z_lo, dw_b)
                else:
                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c - dw_b * 0.48, ym_c - 0.01, z_lo + 0.03, z_lo + 2.16, 3)
                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c + 0.01, ym_c + dw_b * 0.48, z_lo + 0.03, z_lo + 2.16, 3)
                    add_box(bm_t, xd_c - 0.08, xd_c - 0.03, ym_c - dw_b * 0.36, ym_c + dw_b * 0.36, z_lo + 0.96, z_lo + 1.04, 10)
                    add_box(bm_t, xd_c - 0.08, xd_c - 0.02, ym_c - 0.28, ym_c + 0.28, z_lo + 2.26, z_lo + 2.44, 57)

        for i in range(1, 14):
            zi = npt[f"P{i}"]
            df = resolve_door("P1_P13")
            dw = 1.20 if cname == "ascensor_servicio" else (1.00 if cname == "escalera_presurizada" else 0.96)
            add_hollow_core(bm_t, cx0, cx1, cy0, cy1, zi, zi + step_z, df, dw, 2.22, 1)
            ym = (cy0 + cy1) * 0.5
            xd = (cx1 - 0.10) if df == "E" else (cx0 + 0.10)
            if cname != "escalera_presurizada":
                landing_door(bm_t, EL_ID[cname], f"P{i}", STOPS, cx0, cx1, cy0, cy1, df, zi, dw)
            else:
                add_box(bm_t, xd - 0.035, xd + 0.035, ym - 0.48, ym + 0.48, zi + 0.03, zi + 2.16, 3)
                add_box(bm_t, xd - 0.08, xd - 0.03, ym - 0.36, ym + 0.36, zi + 0.96, zi + 1.04, 10)
                add_box(bm_t, xd - 0.08, xd - 0.02, ym - 0.22, ym + 0.22, zi + 2.26, zi + 2.42, 57)

        # Terraza P14 (D4 = CROQUIS: Ascensores A y B CAJA CIEGA; solo Escalera W y Ascensor Servicio E abren en P14!)
        p14f = resolve_door("P14")
        p14w = 1.20 if cname == "ascensor_servicio" else (1.00 if cname == "escalera_presurizada" else 0.0)
        add_hollow_core(bm_t, cx0, cx1, cy0, cy1, npt["TECHO_P13"], npt["TERRAZA_P14"], None, 0.0, 0.0, 1)
        add_hollow_core(bm_t, cx0, cx1, cy0, cy1, npt["TERRAZA_P14"], z_top, p14f, p14w, 2.22, 1)
        if p14f is not None:
            ym = (cy0 + cy1) * 0.5
            zt0 = npt["TERRAZA_P14"]
            if cname == "ascensor_servicio":
                landing_door(bm_t, "S", "P14", STOPS, cx0, cx1, cy0, cy1, p14f, zt0, 1.20)
            elif cname == "escalera_presurizada":
                xd = cx0 + 0.08
                add_box(bm_t, xd - 0.035, xd + 0.035, ym - 0.48, ym + 0.48, zt0 + 0.03, zt0 + 2.16, 3)
                add_box(bm_t, xd - 0.08, xd - 0.03, ym - 0.36, ym + 0.36, zt0 + 0.96, zt0 + 1.04, 10)
                add_box(bm_t, xd - 0.08, xd - 0.02, ym - 0.24, ym + 0.24, zt0 + 2.26, zt0 + 2.44, 57)
        add_box(bm_t, cx0, cx1, cy0, cy1, z_top - 0.24, z_top, 0)

    # V135: SALAS DE MAQUINAS de la terraza (7-terraza.pdf): A y B = salas ciegas hasta el remate +50,13; nucleo central hasta el tanque +55,67
    z_tz0 = npt["TERRAZA_P14"]
    for cn_mr in ("ascensor_a", "ascensor_b"):
        mx0, mx1 = cores[cn_mr]["x_range"]
        my0, my1 = cores[cn_mr]["y_range"]
        for k_l in range(9):                                       # rejilla de ventilacion (cara Sur)
            zl_ = z_tz0 + 1.55 + k_l * 0.15
            add_box(bm_t, mx0 + 0.30, mx1 - 0.30, my0 - 0.05, my0, zl_, zl_ + 0.07, 3)
        add_box(bm_t, mx0 + 0.26, mx0 + 0.30, my0 - 0.06, my0 + 0.01, z_tz0 + 1.50, z_tz0 + 2.90, 3)
        add_box(bm_t, mx1 - 0.30, mx1 - 0.26, my0 - 0.06, my0 + 0.01, z_tz0 + 1.50, z_tz0 + 2.90, 3)
        xm_ = (mx0 + mx1) * 0.5                                    # puerta de servicio de la sala (cara Norte)
        add_box(bm_t, xm_ - 0.50, xm_ + 0.50, my1, my1 + 0.03, z_tz0, z_tz0 + 2.10, 3)
        add_box(bm_t, xm_ - 0.44, xm_ + 0.44, my1 + 0.03, my1 + 0.06, z_tz0 + 0.04, z_tz0 + 2.04, 10)
        add_box(bm_t, xm_ + 0.30, xm_ + 0.36, my1 + 0.06, my1 + 0.10, z_tz0 + 0.95, z_tz0 + 1.05, 3)
    cs_x0, cs_x1 = cores["ascensor_servicio"]["x_range"][0], cores["escalera_presurizada"]["x_range"][1]
    cs_y1 = cores["escalera_presurizada"]["y_range"][1]
    for k_l in range(12):                                          # ventilacion sala de maquinas / tanque (cara Norte, sobre el remate)
        zl_ = npt["REMATE_CUBIERTA"] + 1.25 + k_l * 0.16
        add_box(bm_t, cs_x0 + 0.40, cs_x1 - 0.40, cs_y1, cs_y1 + 0.05, zl_, zl_ + 0.08, 3)
    for k_x in (cs_x0 + 0.36, cs_x1 - 0.40):
        add_box(bm_t, k_x, k_x + 0.04, cs_y1 - 0.01, cs_y1 + 0.06, npt["REMATE_CUBIERTA"] + 1.20, npt["REMATE_CUBIERTA"] + 3.20, 3)

    esc = cores["escalera_presurizada"]
    ex0, ex1, ey0, ey1 = esc["x_range"][0] + 0.24, esc["x_range"][1] - 0.24, esc["y_range"][0] + 0.24, esc["y_range"][1] - 0.24
    ymid = (ey0 + ey1) * 0.5
    for zi in [npt["SS"], npt["PB"], npt["EP"]] + [npt[f"P{i}"] for i in range(1, 14)] + [npt["TECHO_P13"], npt["TERRAZA_P14"]]:
        h_tr = (npt["TERRAZA_P14"] - npt["TECHO_P13"]) if zi == npt["TECHO_P13"] else step_z
        n_stp = 6 if zi == npt["TECHO_P13"] else 9
        dz_s = (h_tr * 0.5) / n_stp
        for s in range(n_stp):
            sx0 = ex0 + 0.95 + s * 0.26
            add_box(bm_t, sx0, sx0 + 0.26, ey0, ymid - 0.04, zi + s * dz_s, zi + (s + 1) * dz_s, 1)
        add_box(bm_t, ex1 - 1.15, ex1, ey0, ey1, zi + h_tr * 0.5 - 0.14, zi + h_tr * 0.5, 1)
        for s in range(n_stp):
            sx1 = ex1 - 1.15 - s * 0.26
            add_box(bm_t, sx1 - 0.26, sx1, ymid + 0.04, ey1, zi + h_tr * 0.5 + s * dz_s, zi + h_tr * 0.5 + (s + 1) * dz_s, 1)
    # 1C. LOSAS + 13 PISOS COMPLETOS (PIN #5: RECORTADA LA LOSA EN FACHADA SUR X=11.40..17.48, Y=0.00..4.19 -> ABERTURA VERTICAL LIMPIA!)
    x_bal_b_end = balcon["parrilla_B"]["x_range"][1]  # 13.39
    x_bal_a_beg = balcon["parrilla_A"]["x_range"][0]  # 15.52
    btx0, btx1 = btec["x_range"][0], btec["x_range"][1]
    bty1 = btec["y_range"][1]
    for z_fl in [npt[f"P{i}"] for i in range(1, 14)] + [npt["TECHO_P13"]]:
        z_bot = z_fl - 0.32
        # PIN #4 V131: Recortar losa en fachada Sur (X=11.40..17.48, Y=0.00..4.19) -> HUECO VACIO VERTICAL en todos los pisos!
        add_box(bm_t, x_min, x_max, bty1, y_gl, z_bot, z_fl, 0)
        add_box(bm_t, x_min, btx0, y_s, bty1, z_bot, z_fl, 0)
        add_box(bm_t, btx1, x_max, y_s, bty1, z_bot, z_fl, 0)
        add_box(bm_t, x_min, x_bal_b_end, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_t, x_bal_a_beg, x_max, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_t, x_bal_b_end, x_bal_a_beg, y_gl - 0.40, y_gl + 0.04, z_fl - 0.40, z_fl, 0)

    # V135: AREA TECNICA SUR = VACIO (sin piso, sin balcon). Solo plataformas perimetrales del ANCHO de cada equipo A/A,
    # en voladizo sobre ménsulas, bajo las ventanas de los muros laterales (P1..P13).
    for i_ac in range(1, 14):
        zac = npt[f"P{i_ac}"]
        for side_ac in (0, 1):
            xw = btx0 if side_ac == 0 else btx1
            sg_ac = 1.0 if side_ac == 0 else -1.0
            xa_, xb_ = sorted((xw, xw + sg_ac * 0.52))
            for (ya_, yb_) in ((0.72, 1.50), (1.52, 2.30)):
                add_box(bm_t, xa_, xb_, ya_, yb_, zac - 0.07, zac, 55)                               # plataforma metalica
                add_box(bm_t, xa_, xb_, ya_, ya_ + 0.04, zac, zac + 0.03, 55)
                add_box(bm_t, xa_, xb_, ya_ + 0.02, yb_ - 0.02, zac, zac + 0.76, 56)                     # equipo A/A
                xf_ = xb_ if sg_ac > 0 else xa_
                add_box(bm_t, min(xf_, xf_ + sg_ac * 0.01), max(xf_, xf_ + sg_ac * 0.01), ya_ + 0.10, yb_ - 0.10, zac + 0.10, zac + 0.68, 55)   # rejilla
                for yy_ in (ya_ + 0.06, yb_ - 0.06):
                    add_strut_fast(bm_t, Vector((xw, yy_, zac - 0.62)), Vector((xw + sg_ac * 0.50, yy_, zac - 0.07)), 0.022, 55)  # ménsula
                    add_box(bm_t, min(xw, xw + sg_ac * 0.50), max(xw, xw + sg_ac * 0.50), yy_ - 0.015, yy_ + 0.015, zac - 0.10, zac - 0.07, 55)

    for i in range(1, 14):
        is_p1 = (i == 1)
        z0, z1 = npt[f"P{i}"], npt[f"P{i}"] + 2.74
        z_ceil = z0 + step_z - 0.40

        add_box(bm_t, x_min + 0.18, x_max - 0.18, btec["y_range"][1], y_gl - 0.04, z0, z0 + 0.03, 6)
        add_box(bm_t, x_min + 0.18, btec["x_range"][0] - 0.05, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)
        add_box(bm_t, btec["x_range"][1] + 0.05, x_max - 0.18, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)

        if not is_p1:
            for pts in interior_wall_polys:
                add_poly(bm_t, pts, z0 + 0.03, z1 + 0.02, 7)
        else:
            # P1 = "2° PISO" (PLANTA 2DO PISO.pdf): 3 unidades A/B/C. Muros extraidos del croquis.
            for (rx0, rx1, ry0, ry1) in P1_RECTS:
                add_box(bm_t, rx0, rx1, ry0, ry1, z0 + 0.03, z1 + 0.02, 7)

        if not is_p1:
            # 2 Muros divisorios + puertas de servicio aislando Depto A (16.20) y Depto B (12.71) ajustados exactos a Y=6.74..7.89 (cero solape con nucleos!)
            for sx_div in (16.20, 12.71):
                add_box(bm_t, sx_div - 0.08, sx_div + 0.08, 7.65, 7.89, z0 + 0.03, z1 + 0.02, 7)
                add_box(bm_t, sx_div - 0.08, sx_div + 0.08, 6.74, 7.70, z0 + 2.10, z1 + 0.02, 7)
                add_box(bm_t, sx_div - 0.06, sx_div + 0.06, 6.74, 6.80, z0 + 0.03, z0 + 2.12, 9)
                add_box(bm_t, sx_div - 0.06, sx_div + 0.06, 7.62, 7.68, z0 + 0.03, z0 + 2.12, 9)
                add_box(bm_t, sx_div - 0.06, sx_div + 0.06, 6.74, 7.68, z0 + 2.06, z0 + 2.12, 9)
                add_box(bm_t, sx_div - 0.025, sx_div + 0.025, 6.79, 7.63, z0 + 0.04, z0 + 2.08, 9)

        add_box(bm_t, x_min, btec["x_range"][0], y_s, y_s + 0.25, z0, z1 + 0.02, 0)
        add_box(bm_t, btec["x_range"][1], x_max, y_s, y_s + 0.25, z0, z1 + 0.02, 0)
        add_box(bm_t, 12.94, 13.30, 4.12, 4.32, z0, z1 + 0.02, 0)
        add_box(bm_t, 14.50, 14.85, 4.12, 4.32, z0, z1 + 0.02, 0)
        add_box(bm_t, 13.30, 14.50, 4.12, 4.32, z0, z0 + 1.10, 0)
        add_box(bm_t, 13.30, 14.50, 4.12, 4.32, z0 + 2.20, z1 + 0.02, 0)
        add_box(bm_t, 13.30, 14.50, 4.20, 4.24, z0 + 1.10, z0 + 2.20, 5)
        add_box(bm_t, 13.30, 13.36, 4.17, 4.27, z0 + 1.10, z0 + 2.20, 3)
        add_box(bm_t, 14.44, 14.50, 4.17, 4.27, z0 + 1.10, z0 + 2.20, 3)
        add_box(bm_t, 13.30, 14.50, 4.17, 4.27, z0 + 1.10, z0 + 1.16, 3)
        add_box(bm_t, 13.30, 14.50, 4.17, 4.27, z0 + 2.14, z0 + 2.20, 3)
        # PIN #4 V131: Espacio Sur (X=11.40..17.48, Y=0.00..4.19) 100% HUECO VACIO (sin losas, sin barandas, sin equipos en voladizo)

        # ZONA COMUN DE SERVICIO (PALIER X=12.94..14.85, Y=4.20..7.90): NICHO HIDRANTE VIDRIADO INCRUSTADO + MATAFUEGO EN MURO NORTE MACIZO!
        # 1) Nicho de manguera de incendio incrustado en el muro Norte macizo del palier (X=13.76..14.52, Y=7.64..7.92, Z=0.95..1.72)
        add_box(bm_t, 13.76, 14.52, 7.64, 7.90, z0 + 0.95, z0 + 1.02, 54)   # base gabinete rojo
        add_box(bm_t, 13.76, 14.52, 7.64, 7.90, z0 + 1.65, z0 + 1.72, 54)   # techo gabinete rojo
        add_box(bm_t, 13.76, 13.83, 7.64, 7.90, z0 + 0.95, z0 + 1.72, 54)   # lateral Oeste gabinete rojo
        add_box(bm_t, 14.45, 14.52, 7.64, 7.90, z0 + 0.95, z0 + 1.72, 54)   # lateral Este gabinete rojo
        add_box(bm_t, 13.83, 14.45, 7.83, 7.90, z0 + 1.02, z0 + 1.65, 54)   # fondo incrustado en muro
        # Rollo de manguera blanca + centro rojo + valvula y lanza de bronce dentro del nicho
        add_box(bm_t, 13.92, 14.28, 7.69, 7.81, z0 + 1.12, z0 + 1.50, 50)   # carrete manguera lona blanca
        add_box(bm_t, 14.04, 14.16, 7.68, 7.81, z0 + 1.24, z0 + 1.38, 54)   # centro carrete rojo
        add_box(bm_t, 14.32, 14.40, 7.70, 7.81, z0 + 1.10, z0 + 1.54, 10)   # lanza metalica / valvula hidrante
        # Puerta frente vidriado del nicho hidrante + tirador + cartel superior
        add_box(bm_t, 13.82, 14.46, 7.62, 7.65, z0 + 1.01, z0 + 1.66, 5)    # vidrio transparente nicho incendio
        add_box(bm_t, 13.86, 13.90, 7.59, 7.62, z0 + 1.26, z0 + 1.42, 10)   # cerradura / manija
        add_box(bm_t, 13.92, 14.36, 7.76, 7.84, z0 + 1.78, z0 + 1.98, 54)   # cartel senaletica HIDRANTE
        # 2) Matafuego (extintor ABC rojo) sobre el mismo muro macizo Norte del palier (X=13.18..13.52, Y=7.62..7.86)
        add_box(bm_t, 13.18, 13.48, 7.78, 7.84, z0 + 0.90, z0 + 1.78, 54)   # chapa baliza roja en pared
        add_box(bm_t, 13.23, 13.43, 7.76, 7.80, z0 + 1.48, z0 + 1.72, 48)   # banda blanca senaletica ABC
        add_cyl_fast(bm_t, 13.33, 7.68, z0 + 0.96, z0 + 1.46, 0.085, 8, 54) # cilindro matafuego rojo
        add_box(bm_t, 13.29, 13.37, 7.63, 7.73, z0 + 1.46, z0 + 1.56, 3)    # valvula y gatillo negro
        add_box(bm_t, 13.39, 13.43, 7.64, 7.68, z0 + 1.06, z0 + 1.50, 3)    # manguera descarga negra

        for xb0, xb1 in [(btec["x_range"][0] - 0.20, btec["x_range"][0]), (btec["x_range"][1], btec["x_range"][1] + 0.20)]:
            add_box(bm_t, xb0, xb1, y_s, 0.70, z0, z1 + 0.02, 0)
            add_box(bm_t, xb0, xb1, 0.70, 2.30, z0, z0 + 1.10, 0)
            add_box(bm_t, xb0, xb1, 0.70, 2.30, z0 + 2.40, z1 + 0.02, 0)
            xm = (xb0 + xb1) * 0.5
            add_box(bm_t, xm - 0.02, xm + 0.02, 0.70, 2.30, z0 + 1.10, z0 + 2.40, 5)
            add_box(bm_t, xm - 0.04, xm + 0.04, 0.70, 0.76, z0 + 1.10, z0 + 2.40, 3)
            add_box(bm_t, xm - 0.04, xm + 0.04, 2.24, 2.30, z0 + 1.10, z0 + 2.40, 3)
            add_box(bm_t, xm - 0.04, xm + 0.04, 0.70, 2.30, z0 + 1.10, z0 + 1.16, 3)
            add_box(bm_t, xm - 0.04, xm + 0.04, 0.70, 2.30, z0 + 2.34, z0 + 2.40, 3)
            add_box(bm_t, xb0, xb1, 2.30, btec["y_range"][1], z0, z1 + 0.02, 0)

        for x_lat, x_in in [(x_min, x_min + 0.22), (x_max - 0.22, x_max)]:
            cur_y = y_s
            xm = (x_lat + x_in) * 0.5
            for op in exact_lat_ops:
                oy0, oy1, s_z, h_z, tp = op["y0"], op["y1"], op["sill"], op["head"], op["type"]
                if oy0 > cur_y:
                    add_box(bm_t, x_lat, x_in, cur_y, oy0, z0, z1 + 0.02, 0)
                add_box(bm_t, x_lat, x_in, oy0, oy1, z0, z0 + s_z, 0)
                add_box(bm_t, x_lat, x_in, oy0, oy1, z0 + h_z, z1 + 0.02, 0)
                add_box(bm_t, xm - 0.02, xm + 0.02, oy0, oy1, z0 + s_z, z0 + h_z, 5)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy0 + 0.07, z0 + s_z, z0 + h_z, 3)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy1 - 0.07, oy1, z0 + s_z, z0 + h_z, 3)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy1, z0 + s_z, z0 + s_z + 0.07, 3)
                add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy1, z0 + h_z - 0.07, z0 + h_z, 3)
                if tp == "V2":
                    add_box(bm_t, xm - 0.05, xm + 0.05, oy0, oy1, z0 + 1.03, z0 + 1.11, 3)
                    ymid_w = (oy0 + oy1) * 0.5
                    add_box(bm_t, xm - 0.04, xm + 0.04, ymid_w - 0.035, ymid_w + 0.035, z0 + 1.06, z0 + h_z, 3)
                elif tp == "PV1":
                    ysp = oy1 - 0.72
                    add_box(bm_t, xm - 0.04, xm + 0.04, ysp - 0.035, ysp + 0.035, z0 + s_z, z0 + h_z, 3)
                    add_box(bm_t, xm - 0.04, xm + 0.04, ysp, oy1, z0 + 1.04, z0 + 1.10, 3)
                cur_y = oy1
            if cur_y < y_gl:
                add_box(bm_t, x_lat, x_in, cur_y, y_gl, z0, z1 + 0.02, 0)

        # Espina central Norte con V3 selladas 4 lados
        add_box(bm_t, 13.38, 15.53, y_gl - 0.22, y_gl, z0, z0 + 1.15, 0)
        add_box(bm_t, 13.38, 15.53, y_gl - 0.22, y_gl, z0 + 2.15, z1 + 0.02, 0)
        add_box(bm_t, x_mid - 0.16, x_mid + 0.16, y_gl - 0.22, y_gl, z0 + 1.15, z0 + 2.15, 0)
        add_box(bm_t, 13.38, x_mid - 0.96, y_gl - 0.22, y_gl, z0 + 1.15, z0 + 2.15, 0)
        add_box(bm_t, x_mid + 0.96, 15.53, y_gl - 0.22, y_gl, z0 + 1.15, z0 + 2.15, 0)
        for vx0, vx1 in [(x_mid - 0.96, x_mid - 0.16), (x_mid + 0.16, x_mid + 0.96)]:
            add_box(bm_t, vx0, vx1, y_gl - 0.12, y_gl - 0.08, z0 + 1.15, z0 + 2.15, 5)
            add_box(bm_t, vx0, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 1.15, z0 + 1.21, 3)
            add_box(bm_t, vx0, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 2.09, z0 + 2.15, 3)
            add_box(bm_t, vx0, vx0 + 0.06, y_gl - 0.14, y_gl - 0.06, z0 + 1.15, z0 + 2.15, 3)
            add_box(bm_t, vx1 - 0.06, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 1.15, z0 + 2.15, 3)

        add_box(bm_t, 15.50, 16.38, y_gl - 0.24, y_gl + 0.04, z0, z1 + 0.02, 0)
        add_box(bm_t, 12.53, 13.41, y_gl - 0.24, y_gl + 0.04, z0, z1 + 0.02, 0)

        for seg_x0, seg_x1, is_coc_door in [
            (x_min + 0.20, 11.00, False),
            (11.15, 12.56, True),
            (16.35, 17.76, True),
            (17.90, x_max - 0.20, False),
        ]:
            add_box(bm_t, seg_x0, seg_x1, y_gl - 0.16, y_gl + 0.04, z0 + 2.42, z1 + 0.02, 0)
            add_box(bm_t, seg_x0, seg_x1, y_gl - 0.09, y_gl + 0.03, z0, z0 + 0.06, 3)
            add_box(bm_t, seg_x0, seg_x1, y_gl - 0.09, y_gl + 0.03, z0 + 2.36, z0 + 2.42, 3)
            if is_coc_door:
                mid_d = (seg_x0 + seg_x1) * 0.5
                add_box(bm_t, seg_x0, seg_x0 + 0.06, y_gl - 0.09, y_gl + 0.03, z0, z0 + 2.42, 3)
                add_box(bm_t, seg_x1 - 0.06, seg_x1, y_gl - 0.09, y_gl + 0.03, z0, z0 + 2.42, 3)
                add_box(bm_t, seg_x0 + 0.04, mid_d + 0.04, y_gl - 0.06, y_gl - 0.02, z0 + 0.05, z0 + 2.37, 5)
                add_box(bm_t, mid_d - 0.04, seg_x1 - 0.04, y_gl - 0.01, y_gl + 0.02, z0 + 0.05, z0 + 2.37, 5)
                add_box(bm_t, mid_d - 0.035, mid_d + 0.035, y_gl - 0.08, y_gl + 0.03, z0, z0 + 2.42, 3)
            else:
                add_box(bm_t, seg_x0, seg_x1, y_gl - 0.05, y_gl, z0 + 0.05, z0 + 2.37, 5)
                n_m = 6
                for k in range(n_m + 1):
                    mx = seg_x0 + (seg_x1 - seg_x0) * (k / n_m)
                    add_box(bm_t, mx - 0.035, mx + 0.035, y_gl - 0.08, y_gl + 0.03, z0, z0 + 2.42, 3)

        # PIN #2: Plafones roble y barandas 100% cristal 1.11m alineados exactos a x_bal_b_end / x_bal_a_beg (SIN REBORDE!)
        add_box(bm_t, x_min + 0.08, x_bal_b_end - 0.05, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_t, x_bal_a_beg + 0.05, x_max - 0.08, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_t, x_min, x_bal_b_end, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_t, x_min + 0.015, x_min + 0.04, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        add_box(bm_t, x_bal_a_beg, x_max, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_t, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        for (rx0_, rx1_, ry0_, ry1_) in [(x_min, x_bal_b_end, y_be - 0.09, y_be), (x_min, x_min + 0.09, y_gl, y_be),
                                         (x_bal_a_beg, x_max, y_be - 0.09, y_be), (x_max - 0.09, x_max, y_gl, y_be)]:
            add_box(bm_t, rx0_, rx1_, ry0_, ry1_, z0, z0 + 0.07, 3)   # zocalo/perfil de aluminio de la baranda de vidrio

        if not is_p1:
            for did, p0, p1, dh in door_specs:
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dx, dy)
                if L < 0.2:
                    continue
                ux, uy = dx / L, dy / L
                nx, ny = -uy * 0.08, ux * 0.08
                q0 = (p0[0] - ux * 0.05, p0[1] - uy * 0.05)
                q1 = (p1[0] + ux * 0.05, p1[1] + uy * 0.05)
                add_poly(bm_t, [(q0[0]-nx, q0[1]-ny), (q1[0]-nx, q1[1]-ny), (q1[0]+nx, q1[1]+ny), (q0[0]+nx, q0[1]+ny)], z0 + dh - 0.02, z1 + 0.02, 7)
                for px, py in (p0, p1):
                    add_box(bm_t, px - 0.045, px + 0.045, py - 0.045, py + 0.045, z0 + 0.03, z0 + dh + 0.01, 9)
                add_poly(bm_t, [(p0[0]-nx*0.65, p0[1]-ny*0.65), (p1[0]-nx*0.65, p1[1]-ny*0.65), (p1[0]+nx*0.65, p1[1]+ny*0.65), (p0[0]+nx*0.65, p0[1]+ny*0.65)], z0 + dh - 0.06, z0 + dh + 0.01, 3 if "COCINA_LAV" in did else 9)
                if "COCINA_LAV" not in did:
                    ang = math.atan2(dy, dx) + math.radians(18.0)
                    lx1, ly1 = p0[0] + math.cos(ang) * (L - 0.05), p0[1] + math.sin(ang) * (L - 0.05)
                    lnx, lny = -math.sin(ang) * 0.022, math.cos(ang) * 0.022
                    add_poly(bm_t, [(p0[0]-lnx, p0[1]-lny), (lx1-lnx, ly1-lny), (lx1+lnx, ly1+lny), (p0[0]+lnx, p0[1]+lny)], z0 + 0.04, z0 + dh - 0.04, 9)

        # =====================================================================
        # INTERIOR COMPLETO V119 ARMONIZADO A PLANTA TIPO SIN PISO.pdf (P1..P13)
        # =====================================================================
        def mx_u(is_a, xa0, xa1):
            return (xa0, xa1) if is_a else (2.0 * x_mid - xa1, 2.0 * x_mid - xa0)

        def add_box_u(is_a, xa0, xa1, y0, y1, zb0, zb1, mi):
            ux0, ux1 = mx_u(is_a, xa0, xa1)
            add_box(bm_t, ux0, ux1, y0, y1, zb0, zb1, mi)

        def add_cyl_u(is_a, xa, ya, zb0, zb1, r, segs, mi):
            ux = xa if is_a else (2.0 * x_mid - xa)
            add_cyl_fast(bm_t, ux, ya, zb0, zb1, r, segs, mi)

        for ukey in ("unidad_A", "unidad_B"):
            is_a = (ukey == "unidad_A")

            if not is_p1:
                # 1) COCINA V131 (PIN #5): Mesada y bajomesada contra espina + tramo de extension en esquina Norte conectado a HELADERA DOBLE PUERTA!
                add_box_u(is_a, 14.55, 15.17, 10.68, 13.50, z0 + 0.03, z0 + 0.86, 9)   # bajomesada espina
                add_box_u(is_a, 14.55, 15.17, 10.68, 13.50, z0 + 0.86, z0 + 0.91, 8)   # mesada granito espina
                # Pequeno tramo de extension de la cocina en la esquina Norte conectando con mesada y bajomesada (X_A=14.55..15.54, Y=13.50..14.16)
                add_box_u(is_a, 14.55, 15.54, 13.50, 14.16, z0 + 0.03, z0 + 0.86, 9)   # bajomesada esquina L Norte
                add_box_u(is_a, 14.55, 15.54, 13.50, 14.16, z0 + 0.86, z0 + 0.91, 8)   # mesada granito continua esquina L
                add_box_u(is_a, 14.55, 15.54, 14.12, 14.16, z0 + 0.91, z0 + 1.01, 8)   # zocalo piedra esquina L
                add_box_u(is_a, 14.55, 14.92, 10.68, 13.78, z0 + 1.56, z0 + 2.42, 9)   # alacena espina
                add_box_u(is_a, 14.55, 15.54, 13.78, 14.16, z0 + 2.12, z0 + 2.42, 9)   # alacena alta sobre V3 hasta heladera
                add_box_u(is_a, 14.62, 15.08, 12.15, 13.00, z0 + 0.90, z0 + 0.925, 10) # bacha doble
                add_box_u(is_a, 14.60, 14.70, 12.54, 12.60, z0 + 0.92, z0 + 1.24, 10)  # griferia
                add_box_u(is_a, 14.62, 15.08, 10.95, 11.75, z0 + 0.91, z0 + 0.935, 3)  # anafe 4 hornallas
                add_box_u(is_a, 14.56, 15.06, 10.93, 11.77, z0 + 1.54, z0 + 1.70, 10)  # campana extractora

                # HELADERA DE DOBLE PUERTA (Side-by-Side 0.82 x 0.74 x 2.04 m) en PIN #5 (X_A=15.54..16.36, Y=13.42..14.16, despejando puerta balcon 16.35..17.76!)
                add_box_u(is_a, 15.54, 16.36, 13.42, 14.16, z0 + 0.03, z0 + 2.04, 10)  # cuerpo inox Side-by-Side
                add_box_u(is_a, 15.56, 15.94, 13.39, 13.42, z0 + 0.06, z0 + 2.01, 10)  # hoja izquierda (freezer)
                add_box_u(is_a, 15.96, 16.34, 13.39, 13.42, z0 + 0.06, z0 + 2.01, 10)  # hoja derecha (heladera)
                add_box_u(is_a, 15.66, 15.84, 13.37, 13.40, z0 + 1.05, z0 + 1.48, 44)  # dispenser negro
                add_box_u(is_a, 15.90, 15.93, 13.35, 13.39, z0 + 0.85, z0 + 1.55, 3)   # manija izq
                add_box_u(is_a, 15.97, 16.00, 13.35, 13.39, z0 + 0.85, z0 + 1.55, 3)   # manija der
                add_box_u(is_a, 15.54, 16.36, 13.42, 14.16, z0 + 2.06, z0 + 2.42, 9)   # mueble sobre-heladera

                # Columna Horno & Microondas contra tabique lavadero (X_A=14.55..15.85, Y=10.05..10.68)
                add_box_u(is_a, 14.55, 15.85, 10.05, 10.68, z0 + 0.03, z0 + 2.42, 9)
                add_box_u(is_a, 15.24, 15.80, 10.66, 10.71, z0 + 0.80, z0 + 1.40, 44)  # horno empotrado (fuera del ancho de la mesada)
                add_box_u(is_a, 15.24, 15.80, 10.66, 10.71, z0 + 1.46, z0 + 1.88, 44)  # microondas empotrado

                # Columna despensero en nicho SE (X_A=17.24..17.94, Y=10.13..10.92, junto a barra desayunadora)
                add_box_u(is_a, 17.24, 17.94, 10.13, 10.92, z0 + 0.03, z0 + 2.42, 52)
                add_box_u(is_a, 17.21, 17.24, 10.22, 10.82, z0 + 0.90, z0 + 1.50, 3)

                # BARRA DESAYUNADORA CANONICA (0.74 x 1.87 m, Y=10.97..12.84) CON 2 BANQUETAS (D3 CROQUIS!)
                add_box_u(is_a, 17.20, 17.88, 10.97, 12.84, z0 + 0.03, z0 + 0.86, 9)   # base barra desayunadora
                add_box_u(is_a, 17.18, 17.96, 10.95, 12.86, z0 + 0.86, z0 + 0.93, 8)   # tapa piedra 0.74m
                for sy_b in (11.46, 12.36):                                             # 2 BANQUETAS lado comedor
                    add_cyl_u(is_a, 18.22, sy_b, z0 + 0.03, z0 + 0.65, 0.035, 8, 3)
                    add_cyl_u(is_a, 18.22, sy_b, z0 + 0.03, z0 + 0.06, 0.18, 8, 3)
                    add_cyl_u(is_a, 18.22, sy_b, z0 + 0.65, z0 + 0.72, 0.20, 8, 49)
                    add_box_u(is_a, 18.36, 18.42, sy_b - 0.17, sy_b + 0.17, z0 + 0.72, z0 + 0.95, 49)
                # 2) LAVADERO (X_A=14.55..17.16, Y=7.90..9.95): Lavarropas + Secarropas + Pileta lavar + Alacenas
                add_box_u(is_a, 14.56, 15.20, 8.00, 9.85, z0 + 0.86, z0 + 0.91, 8)     # mesada lavadero
                add_box_u(is_a, 14.56, 15.20, 8.00, 8.62, z0 + 0.03, z0 + 0.86, 48)    # lavarropas carga frontal
                add_cyl_u(is_a, 15.20, 8.31, z0 + 0.30, z0 + 0.64, 0.16, 8, 44)        # tambor lavarropas
                add_box_u(is_a, 14.56, 15.20, 8.66, 9.28, z0 + 0.03, z0 + 0.86, 48)    # secarropas
                add_box_u(is_a, 14.56, 15.20, 9.30, 9.85, z0 + 0.03, z0 + 0.86, 9)     # bajomesada pileta
                add_box_u(is_a, 14.64, 15.12, 9.36, 9.78, z0 + 0.88, z0 + 0.92, 10)    # pileta de lavar acero
                add_box_u(is_a, 14.56, 14.94, 8.00, 9.85, z0 + 1.58, z0 + 2.40, 52)    # alacenas de guardado lavadero

                # 3) TOILETTE (X_A=17.28..18.90, Y=7.90..9.95): Inodoro + Vanitory con espejo
                add_box_u(is_a, 17.34, 17.56, 8.15, 8.55, z0 + 0.03, z0 + 0.80, 48)    # mochila inodoro toilet
                add_box_u(is_a, 17.54, 17.94, 8.18, 8.52, z0 + 0.03, z0 + 0.42, 48)    # taza inodoro toilet
                add_box_u(is_a, 18.30, 18.84, 8.05, 8.95, z0 + 0.45, z0 + 0.84, 52)    # vanitory suspendido
                add_box_u(is_a, 18.30, 18.84, 8.05, 8.95, z0 + 0.84, z0 + 0.88, 48)    # bacha vanitory
                add_box_u(is_a, 18.82, 18.86, 8.15, 8.85, z0 + 1.05, z0 + 2.00, 18)    # espejo toilet

                # 4) COMEDOR (X_A=19.4..23.0, Y=10.6..13.8): Mesa 2.25 x 1.05m + 6 Sillas (amplio paso detras de las 3 banquetas!)
                add_box_u(is_a, 20.00, 22.25, 11.45, 12.55, z0 + 0.72, z0 + 0.78, 52)  # tapa mesa comedor roble
                for lx_t in (20.16, 22.02):
                    for ly_t in (11.55, 12.40):
                        add_box_u(is_a, lx_t, lx_t + 0.07, ly_t, ly_t + 0.07, z0 + 0.03, z0 + 0.72, 3)
                # 4 sillas laterales (2 Norte + 2 Sur) + 2 sillas cabeceras
                for sx_c in (20.55, 21.70):
                    for sy_c, sback in [(11.02, 10.95), (12.98, 13.05)]:
                        add_box_u(is_a, sx_c - 0.22, sx_c + 0.22, sy_c - 0.20, sy_c + 0.20, z0 + 0.03, z0 + 0.46, 49)
                        add_box_u(is_a, sx_c - 0.22, sx_c + 0.22, sback - 0.04, sback + 0.04, z0 + 0.46, z0 + 0.88, 49)
                for sx_h, sbx in [(19.58, 19.50), (22.66, 22.74)]:
                    add_box_u(is_a, sx_h - 0.20, sx_h + 0.20, 11.78, 12.22, z0 + 0.03, z0 + 0.46, 49)
                    add_box_u(is_a, sbx - 0.04, sbx + 0.04, 11.78, 12.22, z0 + 0.46, z0 + 0.88, 49)

                # 5) ESTAR / LIVING (X_A=23.2..27.9, Y=10.1..14.1): 2 Sofas enfrentados + Mesa ratona + Alfombra + Rack y TV 65"
                add_box_u(is_a, 23.50, 27.65, 10.85, 13.75, z0 + 0.03, z0 + 0.05, 53)  # alfombra tejida estar
                # Sofa Oeste (espalda hacia Comedor) y Sofa Este (espalda hacia ventana PV1)
                add_box_u(is_a, 23.60, 24.48, 11.20, 13.55, z0 + 0.05, z0 + 0.44, 49)
                add_box_u(is_a, 23.60, 23.82, 11.20, 13.55, z0 + 0.44, z0 + 0.84, 49)
                add_box_u(is_a, 23.60, 24.48, 11.20, 11.38, z0 + 0.44, z0 + 0.66, 49)
                add_box_u(is_a, 23.60, 24.48, 13.37, 13.55, z0 + 0.44, z0 + 0.66, 49)
                add_box_u(is_a, 26.68, 27.56, 11.20, 13.55, z0 + 0.05, z0 + 0.44, 49)
                add_box_u(is_a, 27.34, 27.56, 11.20, 13.55, z0 + 0.44, z0 + 0.84, 49)
                add_box_u(is_a, 26.68, 27.56, 11.20, 11.38, z0 + 0.44, z0 + 0.66, 49)
                add_box_u(is_a, 26.68, 27.56, 13.37, 13.55, z0 + 0.44, z0 + 0.66, 49)
                # Mesa ratona central
                add_box_u(is_a, 25.02, 26.14, 11.82, 12.92, z0 + 0.34, z0 + 0.40, 52)
                add_box_u(is_a, 25.12, 26.04, 11.92, 12.82, z0 + 0.05, z0 + 0.34, 3)
                # Rack TV + TV pantalla plana 65" en muro Sur del Estar (Y=10.10..10.52)
                add_box_u(is_a, 24.25, 26.95, 10.12, 10.54, z0 + 0.03, z0 + 0.52, 52)
                add_box_u(is_a, 24.75, 26.45, 10.10, 10.17, z0 + 0.92, z0 + 1.86, 44)  # pantalla TV 65"

                # 6) DORMITORIO 2 (X_A=23.00..28.13, Y=6.85..9.95): 2 Camas + Mesas de luz + GRAN PLACARD de piso a techo!
                # Gran placard completo sobre muro Oeste (X_A=23.08..23.72, Y=7.78..9.88, altura 2.55m)
                add_box_u(is_a, 23.08, 23.72, 7.78, 9.88, z0 + 0.03, z0 + 2.56, 52)
                for py_p in (8.46, 9.16):
                    add_box_u(is_a, 23.71, 23.74, py_p - 0.015, py_p + 0.015, z0 + 0.10, z0 + 2.50, 3)
                # 2 camas individuales (exacto PLANTA TIPO SIN PISO.pdf!) con respaldo, almohadas y mesa de luz central
                for bx_c in (24.60, 26.60):
                    add_box_u(is_a, bx_c, bx_c + 1.00, 7.90, 9.82, z0 + 0.03, z0 + 0.30, 52)   # base sommier
                    add_box_u(is_a, bx_c + 0.03, bx_c + 0.97, 7.94, 9.78, z0 + 0.30, z0 + 0.54, 50) # colchon
                    add_box_u(is_a, bx_c + 0.03, bx_c + 0.97, 7.94, 8.62, z0 + 0.54, z0 + 0.57, 51) # pie de cama
                    add_box_u(is_a, bx_c + 0.12, bx_c + 0.88, 9.35, 9.74, z0 + 0.54, z0 + 0.66, 50) # almohada
                    add_box_u(is_a, bx_c - 0.04, bx_c + 1.04, 9.80, 9.90, z0 + 0.03, z0 + 1.15, 52) # respaldo
                add_box_u(is_a, 25.82, 26.38, 9.35, 9.86, z0 + 0.03, z0 + 0.56, 52)   # mesa de luz central

                # 7) BANO 2 (Bano Comun, X_A=24.00..28.10, Y=5.25..6.72) — PIN #1: INODORO + BIDET CONJUNTOS SIN SUPERPOSICION CON MURO_F04_052/051 NI COL_C13/C14!
                add_box_u(is_a, 24.06, 25.14, 5.26, 5.78, z0 + 0.45, z0 + 0.84, 52)
                add_box_u(is_a, 24.06, 25.14, 5.26, 5.78, z0 + 0.84, z0 + 0.88, 48)
                add_box_u(is_a, 24.14, 25.06, 5.24, 5.27, z0 + 1.04, z0 + 2.02, 18)
                # INODORO + BIDET CONJUNTOS lado a lado (despejados de MURO_F04_052/051 X_A=[25.29..25.61] / X_B=[3.29..3.62]!)
                add_box_u(is_a, 25.70, 26.08, 5.26, 5.46, z0 + 0.03, z0 + 0.80, 48)
                add_box_u(is_a, 25.72, 26.06, 5.44, 5.88, z0 + 0.03, z0 + 0.42, 48)
                add_box_u(is_a, 26.24, 26.62, 5.28, 5.84, z0 + 0.03, z0 + 0.41, 48)
                add_box_u(is_a, 26.39, 26.47, 5.30, 5.40, z0 + 0.41, z0 + 0.54, 10)
                # Ducha con receptaculo + mampara vidrio templado + columna ducha (despejada de COL_C13/C14)
                add_box_u(is_a, 27.08, 27.94, 5.26, 6.68, z0 + 0.03, z0 + 0.09, 48)
                add_box_u(is_a, 27.06, 27.10, 5.28, 6.26, z0 + 0.09, z0 + 2.08, 4)
                add_box_u(is_a, 27.84, 27.92, 5.95, 6.10, z0 + 1.00, z0 + 2.15, 10)

                # 8) DORMITORIO MASTER EN SUITE (X_A=23.35..28.13, Y=1.75..5.15) + VESTIDOR (3G #1 CORREGIDO!)
                # Cama King-Size centrada libre del placard interior (X_A=25.00..27.05)
                add_box_u(is_a, 25.00, 27.05, 1.85, 3.92, z0 + 0.03, z0 + 0.34, 52)
                add_box_u(is_a, 25.05, 27.00, 1.90, 3.88, z0 + 0.34, z0 + 0.60, 50)
                add_box_u(is_a, 25.05, 27.00, 3.10, 3.88, z0 + 0.60, z0 + 0.64, 51)
                add_box_u(is_a, 25.20, 25.95, 1.96, 2.40, z0 + 0.60, z0 + 0.74, 50)
                add_box_u(is_a, 26.10, 26.85, 1.96, 2.40, z0 + 0.60, z0 + 0.74, 50)
                add_box_u(is_a, 24.45, 27.55, 1.80, 1.90, z0 + 0.03, z0 + 1.25, 52)
                add_box_u(is_a, 24.45, 24.94, 1.90, 2.40, z0 + 0.03, z0 + 0.56, 52)
                add_box_u(is_a, 27.10, 27.58, 1.90, 2.40, z0 + 0.03, z0 + 0.56, 52)
                add_box_u(is_a, 25.05, 27.00, 4.66, 5.08, z0 + 0.03, z0 + 0.68, 52)
                add_box_u(is_a, 25.35, 26.70, 5.04, 5.10, z0 + 1.05, z0 + 1.88, 44)
                # Banda de placards 0.71m del vestidor (X_A=21.30..21.98, respetando tabique central) + Placard dentro de la suite (X_A=23.57..24.16, Y=1.82..3.99)!
                add_box_u(is_a, 21.30, 21.98, 1.82, 2.82, z0 + 0.03, z0 + 2.56, 52)   # nicho vestidor sur
                add_box_u(is_a, 21.30, 21.98, 3.04, 4.95, z0 + 0.03, z0 + 2.56, 52)   # nicho vestidor norte
                add_box_u(is_a, 23.57, 24.16, 1.82, 3.99, z0 + 0.03, z0 + 2.56, 52)   # placard dentro de la suite (pasillo 1.60m 100% libre!)
                # 9) BANO MASTER EN SUITE (X_A=23.60..28.15, Y=0.20..1.65) — PIN #1 DEFINITIVO (A y B)!
                # MURO_F04_069 (A) tiene mocheta/conducto en X_A=[25.25, 25.62], Y=[0.18, 0.67] (espejo B: MURO_F04_070 X_B=[3.26, 3.69]).
                # Antebano Oeste: Vanitory X_A=[23.76, 25.12] (B: [3.79, 5.15]); Sector humedo Este: INODORO + BIDET CONJUNTOS X_A=[25.74, 26.68] (B: [2.23, 3.17])!
                add_box_u(is_a, 23.76, 25.12, 0.22, 0.74, z0 + 0.45, z0 + 0.84, 52)
                add_box_u(is_a, 23.76, 25.12, 0.22, 0.74, z0 + 0.84, z0 + 0.88, 48)
                add_box_u(is_a, 23.82, 25.06, 0.19, 0.23, z0 + 1.04, z0 + 2.02, 18)
                # INODORO + BIDET CONJUNTOS lado a lado (cero superposicion con mocheta MURO_F04_069/070 ni columnas C16/C17/C18!)
                add_box_u(is_a, 25.74, 26.14, 0.22, 0.42, z0 + 0.03, z0 + 0.80, 48)
                add_box_u(is_a, 25.76, 26.12, 0.40, 0.84, z0 + 0.03, z0 + 0.42, 48)
                add_box_u(is_a, 26.28, 26.68, 0.24, 0.80, z0 + 0.03, z0 + 0.41, 48)
                add_box_u(is_a, 26.44, 26.52, 0.26, 0.36, z0 + 0.41, z0 + 0.54, 10)
                # Ducha grande con mampara vidrio templado (despejada de columnas C16/C17 y MURO_F04_067/068)
                add_box_u(is_a, 27.08, 28.08, 0.22, 1.62, z0 + 0.03, z0 + 0.09, 48)
                add_box_u(is_a, 27.06, 27.10, 0.24, 1.24, z0 + 0.09, z0 + 2.08, 4)
                add_box_u(is_a, 27.96, 28.04, 0.86, 1.00, z0 + 1.00, z0 + 2.15, 10)

            # 10) BALCON V135: la PARRILLA esta junto a la salida de cocina (desde el vidrio Y=14,38 hasta Y=16,14)
            #     y A CONTINUACION queda BALCON LIBRE hasta el borde de losa (Y=17,30). NO va al final del balcon.
            y_pa0, y_pa1 = balcon["parrilla_A"]["y_range"]
            add_box_u(is_a, 15.52, 15.68, y_pa0 + 0.02, y_pa1, z0, z_ceil, 0)                      # muro lateral del modulo
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.04, y_pa0 + 0.96, z0, z0 + 0.85, 0)            # bajomesada marfil
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.04, y_pa0 + 0.96, z0 + 0.85, z0 + 0.91, 8)     # mesada granito
            add_box_u(is_a, 15.80, 16.26, y_pa0 + 0.30, y_pa0 + 0.90, z0 + 0.90, z0 + 0.93, 10)    # bacha
            add_box_u(is_a, 15.72, 15.80, y_pa0 + 0.56, y_pa0 + 0.64, z0 + 0.92, z0 + 1.24, 10)    # griferia
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.96, y_pa1, z0, z0 + 0.90, 0)                   # base parrilla
            add_box_u(is_a, 15.74, 16.42, y_pa0 + 1.02, y_pa1 - 0.06, z0 + 0.90, z0 + 1.56, 11)    # hogar
            add_box_u(is_a, 15.78, 16.36, y_pa0 + 1.06, y_pa1 - 0.10, z0 + 0.96, z0 + 1.00, 10)    # parrilla acero
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.96, y_pa1, z0 + 1.56, z_ceil, 0)               # campana / chimenea
            add_box_u(is_a, 15.52, 16.42, y_pa1, y_pa1 + 0.10, z0, z_ceil, 0)                       # cierre Norte del modulo
            # baranda de vidrio lateral que cierra el balcon libre tras la parrilla (perfil de vidrio + zocalo aluminio)
            add_box_u(is_a, 15.50, 15.53, y_pa1 + 0.10, y_be - 0.02, z0, z0 + rail_h, 4)
            add_box_u(is_a, 15.47, 15.56, y_pa1 + 0.10, y_be - 0.02, z0, z0 + 0.07, 3)
            # Barra exterior balcon + 2 banquetas
            add_box_u(is_a, 17.50, 18.38, 14.60, 16.70, z0 + 0.86, z0 + 0.94, 8)
            add_box_u(is_a, 17.58, 18.30, 14.68, 16.62, z0, z0 + 0.86, 9)
            for sy_eb in (15.20, 16.10):
                add_cyl_u(is_a, 18.66, sy_eb, z0, z0 + 0.66, 0.18, 8, 35)
            # V135: amoblamiento de balcon ALEATORIO y distinto en cada balcon (A/B x P1..P13); varios quedan SIN muebles
            brng = random.Random(7919 * i + (0 if is_a else 104729) + 13)
            r_empty = brng.random()
            zones = [(19.9, 15.9), (22.7, 15.9), (25.6, 15.9)]      # centros (X_A, Y) de 3 zonas del balcon (despues de la barra)

            def chair(cx_, cy_, mi_=35):
                add_box_u(is_a, cx_ - 0.20, cx_ + 0.20, cy_ - 0.19, cy_ + 0.19, z0, z0 + 0.46, mi_)

            def dining(zx, zy, rnd):
                if rnd:
                    rr = brng.uniform(0.50, 0.68)
                    add_cyl_u(is_a, zx, zy, z0 + 0.72, z0 + 0.76, rr, 12, 52)
                    add_cyl_u(is_a, zx, zy, z0, z0 + 0.72, 0.07, 8, 3)
                    for ang in (0.5, 2.1, 3.7, 5.3)[:brng.choice((2, 3, 4))]:
                        chair(zx + math.cos(ang) * (rr + 0.30), zy + math.sin(ang) * (rr + 0.30), 49)
                else:
                    hw_, hd_ = brng.uniform(0.75, 0.95), brng.uniform(0.38, 0.48)
                    add_box_u(is_a, zx - hw_, zx + hw_, zy - hd_, zy + hd_, z0 + 0.72, z0 + 0.76, 52)
                    add_box_u(is_a, zx - hw_ + 0.1, zx + hw_ - 0.1, zy - hd_ + 0.08, zy + hd_ - 0.08, z0, z0 + 0.72, 3)
                    for sx_ in (-0.4, 0.4):
                        if brng.random() < 0.85:
                            chair(zx + sx_, zy - hd_ - 0.28)
                        if brng.random() < 0.85:
                            chair(zx + sx_, zy + hd_ + 0.28)

            def lounge(zx, zy):
                add_box_u(is_a, zx - 0.55, zx - 0.05, zy - 0.50, zy + 0.10, z0, z0 + 0.42, 49)
                add_box_u(is_a, zx - 0.55, zx - 0.05, zy + 0.10, zy + 0.18, z0 + 0.42, z0 + 0.82, 49)
                add_box_u(is_a, zx + 0.05, zx + 0.55, zy - 0.50, zy + 0.10, z0, z0 + 0.42, 49)
                add_box_u(is_a, zx + 0.05, zx + 0.55, zy + 0.10, zy + 0.18, z0 + 0.42, z0 + 0.82, 49)
                add_cyl_u(is_a, zx, zy - 0.2, z0 + 0.34, z0 + 0.38, 0.28, 10, 52)
                add_cyl_u(is_a, zx, zy - 0.2, z0, z0 + 0.34, 0.05, 8, 3)

            def sunbeds(zx, zy):
                for sx_ in (-0.5, 0.5):
                    add_box_u(is_a, zx + sx_ - 0.30, zx + sx_ + 0.30, zy - 0.95, zy + 0.40, z0 + 0.20, z0 + 0.34, 35)
                    add_box_u(is_a, zx + sx_ - 0.30, zx + sx_ + 0.30, zy + 0.30, zy + 0.46, z0 + 0.34, z0 + 0.80, 35)

            def sofa(zx, zy):
                add_box_u(is_a, zx - 1.0, zx + 1.0, 16.35, 17.0, z0, z0 + 0.42, 35)
                add_box_u(is_a, zx - 1.0, zx + 1.0, 16.85, 17.0, z0 + 0.42, z0 + 0.84, 35)
                add_box_u(is_a, zx - 0.45, zx + 0.45, 15.55, 16.05, z0 + 0.30, z0 + 0.36, 52)
                add_box_u(is_a, zx - 0.35, zx + 0.35, 15.65, 15.95, z0, z0 + 0.30, 3)

            def bistro(zx, zy):
                add_cyl_u(is_a, zx, zy, z0 + 0.70, z0 + 0.73, 0.34, 10, 52)
                add_cyl_u(is_a, zx, zy, z0, z0 + 0.70, 0.04, 8, 3)
                chair(zx - 0.52, zy, 35)
                chair(zx + 0.52, zy, 35)

            if r_empty > 0.24:                                      # ~24% de los balcones quedan sin amoblar
                kinds = [dining, lounge, sunbeds, sofa, bistro, None, None]
                for (zx, zy) in zones:
                    k_ = brng.choice(kinds)
                    if k_ is None:
                        continue
                    jx, jy = brng.uniform(-0.25, 0.25), brng.uniform(-0.15, 0.15)
                    if k_ is dining:
                        dining(zx + jx, zy + jy, brng.random() < 0.5)
                    else:
                        k_(zx + jx, zy + jy)
            plant_slots = [(27.65, 16.82), (27.65, 14.82), (23.75, 16.85), (19.05, 16.82), (22.95, 14.80), (18.95, 14.80), (26.3, 16.85)]
            n_pl = 0 if r_empty < 0.10 else brng.randint(0, 4)
            for px_pl, py_pl in brng.sample(plant_slots, k=n_pl):
                pr_p = brng.uniform(0.18, 0.26)
                ph_p = brng.uniform(0.36, 0.56)
                add_cyl_u(is_a, px_pl, py_pl, z0, z0 + ph_p, pr_p, 8, 48 if brng.random() < 0.6 else 42)
                add_cyl_u(is_a, px_pl, py_pl, z0 + ph_p, z0 + ph_p + brng.uniform(0.55, 1.05), pr_p * 1.45, 7, 30 if brng.random() < 0.5 else 47)

        if not is_p1:
            # 11) DORMITORIO 3 + BANO 3 (3G #2 y #3 CORREGIDOS EN UNIDADES A Y B!)
            # --- UNIDAD A: Dorm 3 (17.48..21.15, Y=0.22..2.86): 2 camas a lo largo de Y, cabecera al Sur (Y=0.25) ---
            for bx0, bx1 in [(17.92, 18.69), (19.55, 20.32)]:
                add_box(bm_t, bx0, bx1, 0.30, 2.24, z0 + 0.03, z0 + 0.30, 52)
                add_box(bm_t, bx0 + 0.03, bx1 - 0.03, 0.34, 2.20, z0 + 0.30, z0 + 0.54, 50)
                add_box(bm_t, bx0 + 0.08, bx1 - 0.08, 0.36, 0.78, z0 + 0.54, z0 + 0.66, 50)
                add_box(bm_t, bx0 - 0.03, bx1 + 0.03, 0.24, 0.31, z0 + 0.03, z0 + 1.08, 52)
            add_box(bm_t, 18.85, 19.38, 0.30, 0.76, z0 + 0.03, z0 + 0.54, 52)         # mesa de luz central
            # Bano 3 A (X=17.48..19.85, Y=2.98..4.15): Vanitory + Inodoro + Bidet + Ducha + Mampara DENTRO del bano!
            add_box(bm_t, 19.22, 19.80, 3.04, 3.92, z0 + 0.45, z0 + 0.86, 52)
            add_box(bm_t, 18.48, 18.88, 3.04, 3.54, z0 + 0.03, z0 + 0.42, 48)
            add_box(bm_t, 18.02, 18.38, 3.04, 3.52, z0 + 0.03, z0 + 0.41, 48)
            add_box(bm_t, 17.52, 17.98, 3.04, 4.10, z0 + 0.03, z0 + 0.09, 48)
            add_box(bm_t, 17.96, 18.00, 3.04, 3.92, z0 + 0.09, z0 + 2.06, 4)          # mampara vidrio DENTRO de Bano 3 A!

            # --- UNIDAD B: Dorm 3 (7.80..11.35, Y=0.22..3.41): 2 camas espejo a lo largo de Y, cabecera al Sur ---
            for bx0, bx1 in [(8.59, 9.36), (10.22, 10.99)]:
                add_box(bm_t, bx0, bx1, 0.30, 2.24, z0 + 0.03, z0 + 0.30, 52)
                add_box(bm_t, bx0 + 0.03, bx1 - 0.03, 0.34, 2.20, z0 + 0.30, z0 + 0.54, 50)
                add_box(bm_t, bx0 + 0.08, bx1 - 0.08, 0.36, 0.78, z0 + 0.54, z0 + 0.66, 50)
                add_box(bm_t, bx0 - 0.03, bx1 + 0.03, 0.24, 0.31, z0 + 0.03, z0 + 1.08, 52)
            add_box(bm_t, 9.52, 10.05, 0.30, 0.76, z0 + 0.03, z0 + 0.54, 52)
            # Bano 3 B (X=8.80..10.60, Y=3.55..6.70)
            add_box(bm_t, 8.86, 9.42, 3.65, 4.55, z0 + 0.45, z0 + 0.86, 52)
            add_box(bm_t, 9.85, 10.45, 3.85, 4.25, z0 + 0.03, z0 + 0.42, 48)
            add_box(bm_t, 9.85, 10.45, 4.48, 4.86, z0 + 0.03, z0 + 0.41, 48)
            add_box(bm_t, 8.86, 10.52, 5.45, 6.55, z0 + 0.03, z0 + 0.09, 48)
            add_box(bm_t, 8.86, 9.95, 5.42, 5.46, z0 + 0.09, z0 + 2.08, 4)

    # 1D. TERRAZA P14 V130 (100% CROQUIS 7-terraza.pdf + 12-CORTE X NUCLEO: SIN D4/D5/D6/D7!)
    z_p13_top, z_tz, z_rem, z_tanq = npt["TECHO_P13"], npt["TERRAZA_P14"], npt["REMATE_CUBIERTA"], npt["TANQUE_TECHO"]
    tz_err = errata["terraza_p14_v109_errata"]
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
    y_tz_n = p["borde_norte_exterior_y"]
    # Barandas de vidrio laminado puro h=1.11m (Candado #1)
    add_box(bm_t, x_min, x_max, y_tz_n - 0.03, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_min, x_min + 0.03, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_max - 0.03, x_max, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_min, x_max, 0.46, 0.49, z_tz, z_tz + rail_h, 4)
    for (sx0, sx1, sy0, sy1) in [(x_min, x_max, y_tz_n - 0.09, y_tz_n), (x_min, x_min + 0.09, 0.46, y_tz_n), (x_max - 0.09, x_max, 0.46, y_tz_n), (x_min, x_max, 0.46, 0.55)]:
        add_box(bm_t, sx0, sx1, sy0, sy1, z_tz, z_tz + 0.07, 3)   # zocalo aluminio baranda terraza

    # Columnas cilindricas de semicubiertos (con errata Este [1] = (28.03, 6.61)!)
    for cx, cy in tz_err["semicubierto_este_columnas_circulares"]:
        add_cyl_fast(bm_t, cx, cy, z_tz, z_rem - 0.28, 0.15, 12, 0)
    for cx, cy in tz["semicubierto_oeste"]["columnas_circulares"]:
        add_cyl_fast(bm_t, cx, cy, z_tz, z_rem - 0.28, 0.15, 12, 0)

    # Recintos cerrados P14 con cotas exactas de croquis (3H):
    # Quincho Oeste X=1.61..10.36, Salon/Gym Este X=20.42..27.15
    rec_p14 = [
        ("quincho_oeste", tz_err["quincho_oeste_x_range"][0], tz_err["quincho_oeste_x_range"][1], 0.46, 6.87),
        ("salon_o_gym_este", tz_err["salon_o_gym_este_x_range"][0], tz_err["salon_o_gym_este_x_range"][1], 0.46, 6.87),
    ]
    for zkey, zx0, zx1, zy0, zy1 in rec_p14:
        add_box(bm_t, zx0, zx1, zy0, zy0 + 0.22, z_tz, z_rem - 0.28, 0)
        if zkey == "quincho_oeste":
            add_box(bm_t, zx0, zx0 + 0.20, zy0, zy1, z_tz, z_rem - 0.28, 0)
            # Puerta acceso Este del quincho
            add_box(bm_t, zx1 - 0.20, zx1, zy0, 2.35, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.20, zx1, 3.35, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.20, zx1, 2.35, 3.35, z_tz + 2.24, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.12, zx1 - 0.08, 2.38, 3.32, z_tz + 0.04, z_tz + 2.20, 5)
            # Frente Norte vidriado panoramico del quincho
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.32, 5)
            for k in range(5):
                mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
                add_box(bm_t, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.28, 3)
        else:
            # Salon / Gym Este (puerta Oeste en X=20.42, Y=2.85..3.85 + vidriado Norte)
            add_box(bm_t, zx0, zx0 + 0.20, zy0, 2.85, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0, zx0 + 0.20, 3.85, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0, zx0 + 0.20, 2.85, 3.85, z_tz + 2.24, z_rem - 0.28, 0)
            add_box(bm_t, zx0 + 0.08, zx0 + 0.12, 2.88, 3.82, z_tz + 0.04, z_tz + 2.20, 5)
            add_box(bm_t, zx1 - 0.20, zx1, zy0, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.32, 5)
            for k in range(5):
                mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
                add_box(bm_t, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.28, 3)

    # D7 CROQUIS: Parrilla INTERIOR dentro del Quincho Oeste (X=8.10..9.00, Y=0.46..2.75) + mesada!
    pq = tz_err["quincho_oeste_parrilla_interior"]
    add_box(bm_t, pq["x_range"][0], pq["x_range"][1], pq["y_range"][0] + 0.22, pq["y_range"][1], z_tz, z_tz + 0.90, 0)
    add_box(bm_t, pq["x_range"][0] + 0.06, pq["x_range"][1] - 0.06, pq["y_range"][0] + 0.32, pq["y_range"][1] - 0.12, z_tz + 0.90, z_tz + 1.62, 11)
    add_box(bm_t, pq["x_range"][0], pq["x_range"][1], pq["y_range"][0] + 0.22, pq["y_range"][1], z_tz + 1.62, z_rem - 0.28, 0)
    add_box(bm_t, 5.80, pq["x_range"][0], 0.68, 1.32, z_tz, z_tz + 0.86, 52)
    add_box(bm_t, 5.78, pq["x_range"][0], 0.68, 1.36, z_tz + 0.86, z_tz + 0.92, 8)

    # D7 CROQUIS: Franja Sur central (X=10.36..16.90, Y=0.46..2.90) RECINTO CERRADO sin parrilla exterior!
    add_box(bm_t, 10.36, 16.90, 0.46, 0.66, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 10.36, 16.90, 2.72, 2.90, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 10.36, 10.56, 0.46, 2.90, z_tz, z_rem - 0.28, 0)

    # Banos centrales Sur + Cabina de filtro de pileta
    add_box(bm_t, 16.90, 20.42, 0.46, 0.66, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 16.90, 17.08, 0.46, 2.70, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 18.45, 18.60, 0.46, 2.70, z_tz, z_rem - 0.28, 7)
    add_box(bm_t, 20.22, 20.42, 0.46, 2.70, z_tz, z_rem - 0.28, 0)
    cf = tz["cabina_filtro_pileta"]
    add_box(bm_t, cf["x_range"][0], cf["x_range"][1], cf["y_range"][0], cf["y_range"][1], z_tz, z_rem - 0.28, 0)

    # Cubierta solida + Semicubiertos limpios SIN pergola de lamas (D6 CROQUIS!) + borde curvo Sur (+50.13)
    add_box(bm_t, x_min, x_max, 0.46, 10.08, z_rem - 0.28, z_rem, 0)
    for k in range(5):
        ang = k * (math.pi * 0.5 / 5.0)
        cy = 0.46 - math.cos(ang) * 0.35 + 0.35
        cz = z_rem - 0.55 + math.sin(ang) * 0.55
        add_box(bm_t, x_min, x_max, cy - 0.14, cy + 0.14, cz - 0.14, cz + 0.14, 0)

    # D5 CROQUIS (12-CORTE X NUCLEO): Tanque de Reserva / Sala de Maquinas UNICAMENTE sobre el nucleo central!
    add_box(bm_t, 10.66, 19.83, 3.60, 6.85, z_rem, z_tanq, 0)
    add_box(bm_t, 10.56, 19.93, 3.52, 6.93, z_tanq - 0.22, z_tanq + 0.08, 0)

    # Equipamiento Gym P14 (ajustado a X=20.42..27.15)
    zg = z_tz
    add_box(bm_t, 20.62, 26.95, 0.70, 6.72, zg, zg + 0.03, 15)
    add_box(bm_t, 21.00, 26.60, 0.70, 0.74, zg + 0.15, zg + 2.35, 18)
    for tx in (21.55, 22.95):
        add_box(bm_t, tx - 0.42, tx + 0.42, 4.45, 6.15, zg + 0.03, zg + 0.22, 16)
        add_box(bm_t, tx - 0.32, tx + 0.32, 4.55, 6.00, zg + 0.22, zg + 0.24, 15)
        add_box(bm_t, tx - 0.40, tx - 0.32, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm_t, tx + 0.32, tx + 0.40, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm_t, tx - 0.42, tx + 0.42, 5.75, 6.05, zg + 1.25, zg + 1.42, 16)
    for bx in (25.35, 26.35):
        add_box(bm_t, bx - 0.26, bx + 0.26, 4.85, 5.95, zg + 0.03, zg + 0.12, 16)
        add_cyl_fast(bm_t, bx, 5.70, zg + 0.15, zg + 0.65, 0.24, 10, 17)
        add_box(bm_t, bx - 0.05, bx + 0.05, 5.05, 5.15, zg + 0.12, zg + 0.95, 16)
        add_box(bm_t, bx - 0.05, bx + 0.05, 5.65, 5.75, zg + 0.12, zg + 1.08, 16)


    # ======================= V135: JARDIN VERTICAL en el muro medianero con el edificio lindero (Sur, Y=0) =======================
    vg_rng = random.Random(1357)
    vx0, vx1, vz0, vz1 = 28.70, 38.30, 0.70, 9.90
    add_box(bm_t, vx0 - 0.10, vx1 + 0.10, 0.0, 0.55, vz0 - 0.70, vz0 - 0.02, 24)          # jardinera inferior (piedra)
    add_box(bm_t, vx0 - 0.06, vx1 + 0.06, 0.04, 0.50, vz0 - 0.04, vz0 - 0.02, M_SOIL)     # tierra
    add_box(bm_t, vx0, vx1, 0.0, 0.10, vz0, vz1, M_VGBASE)                                  # panel vegetal (bastidor + riego)
    add_box(bm_t, vx0 - 0.05, vx1 + 0.05, 0.0, 0.14, vz1, vz1 + 0.08, 3)                    # remate aluminio
    cell = 0.40
    n_cx = int((vx1 - vx0) / cell)
    n_cz = int((vz1 - vz0) / cell)
    for icx in range(n_cx):
        for icz in range(n_cz):
            px = vx0 + (icx + 0.5) * cell + vg_rng.uniform(-0.08, 0.08)
            pz = vz0 + (icz + 0.5) * cell + vg_rng.uniform(-0.08, 0.08)
            pr = vg_rng.random()
            if pr < 0.55:                                   # hojas grandes (tipo Monstera / Alocasia) escalonadas en profundidad
                lw, lh = vg_rng.uniform(0.34, 0.56), vg_rng.uniform(0.30, 0.50)
                y_l = 0.12 + vg_rng.uniform(0.0, 0.26)
                add_box(bm_t, px - lw / 2, px + lw / 2, y_l, y_l + 0.025, pz - lh / 2, pz + lh / 2, M_LEAFB if vg_rng.random() < 0.55 else M_LEAFB2)
                add_box(bm_t, px - 0.012, px + 0.012, 0.10, y_l, pz - 0.02, pz + 0.02, M_FERN)              # peciolo
            elif pr < 0.85:                                 # helechos: frondas radiales
                for kf in range(6):
                    ang_f = (kf / 6.0) * math.pi * 2
                    p_end = Vector((px + math.cos(ang_f) * 0.34, 0.12 + 0.30 + vg_rng.uniform(0, 0.12), pz + math.sin(ang_f) * 0.34 - 0.04))
                    add_strut_fast(bm_t, Vector((px, 0.12, pz)), p_end, 0.014, M_FERN)
            else:                                           # flores silvestres
                fm = M_FLR[vg_rng.randrange(len(M_FLR))]
                y_f = 0.18 + vg_rng.uniform(0.0, 0.25)
                add_strut_fast(bm_t, Vector((px, 0.10, pz - 0.10)), Vector((px, y_f, pz)), 0.008, M_FERN)
                add_box(bm_t, px - 0.045, px + 0.045, y_f, y_f + 0.05, pz - 0.045, pz + 0.045, fm)
    # plantas colgantes en la jardinera
    for kp in range(14):
        px = vx0 + 0.3 + kp * ((vx1 - vx0 - 0.6) / 13.0)
        add_box(bm_t, px - 0.22, px + 0.22, 0.12, 0.50, vz0 - 0.02, vz0 + vg_rng.uniform(0.30, 0.60), M_LEAFB)
    finish_and_export("SM_Torre_Edmon_Integral_V134", bm_t, mats, col_all, "v112_torre_integral.glb")
    export_elevators(mats, col_all, npt, cores, STOPS, MI)
    # =========================================================================
    # GLB 2: ENTORNO SUPERIOR V130 (RECALIBRADO A L.M.=38.50 Y LIMITE NORTE Y=20.85!)
    # =========================================================================
    bm_e = bmesh.new()

    # Grilla de terreno extendida hacia el Oeste hasta X=-525 m (PIN #9: cero escalon en Costanera Oeste / Bajada Vieja / Villa Sarita!)
    nx, ny = 160, 128
    xg = [-525.0 + i * (960.0 / nx) for i in range(nx + 1)]
    yg = [-355.0 + j * (595.0 / ny) for j in range(ny + 1)]
    vm = [[bm_e.verts.new((xg[i], yg[j], terrain_z(xg[i], yg[j]))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            mx, my = (xg[i] + xg[i + 1]) * 0.5, (yg[j] + yg[j + 1]) * 0.5
            d = signed_dist_land(mx, my)
            mi = 21 if (0.0 <= d <= 10.0) else (24 if (10.0 < d <= 16.0) else 20)
            f = bm_e.faces.new((vm[i][j], vm[i + 1][j], vm[i + 1][j + 1], vm[i][j + 1]))
            f.material_index = mi

    # CALLE BEATO ROQUE GONZALEZ REUBICADA CONTRA L.M.=38.50 (vereda X=38.50..40.65, calzada eje X=44.50 -> X=40.65..48.35!)
    roque_ctrl = [
        (42.2, -270.0), (42.2, -160.0), (42.2, -76.8), (42.7, -58.0),
        (43.5, -45.0), (44.5, -22.0), (45.25, 0.0), (45.25, 16.5), (45.25, 33.5),
    ]
    roque_pts = subdivide_catmull_rom(roque_ctrl, steps_per_seg=6)
    def z_roque_road(x, y):
        return (street_z_roque(y) if y >= -76.8 else -1.14) + 0.04
    add_mitered_road(bm_e, roque_pts, 3.85, 3.85, z_roque_road, thick=0.28, mat_idx=22)
    # Vereda Oeste continua (X=38.50..41.40) recibiendo limpiamente la escalera en degrade (X=38.50..40.56) + franja peatonal frontal!
    vereda_ctrl = [(37.3, -70.0), (37.8, -55.0), (38.6, -45.0), (39.6, -22.0), (40.00, 0.0), (40.00, 16.5), (40.00, 33.5)]
    vereda_pts = subdivide_catmull_rom(vereda_ctrl, steps_per_seg=6)
    add_mitered_road(bm_e, vereda_pts, 1.45, 1.45, lambda x, y: z_roque_road(x, y) + 0.07, thick=0.24, mat_idx=24)
    # Mirador superior continuo al remate Norte de Calle Roque Gonzalez (X=41.20..49.10, Y=32.50..35.40) + baranda mirador con acceso libre a escalera!
    add_box(bm_e, 41.20, 49.10, 32.50, 35.40, -2.65, -2.14, 24)
    add_strut_fast(bm_e, Vector((41.25, 35.35, -1.18)), Vector((43.30, 35.35, -1.18)), 0.04, 34)
    add_strut_fast(bm_e, Vector((46.30, 35.35, -1.18)), Vector((49.05, 35.35, -1.18)), 0.04, 34)
    for bx_m in (41.30, 42.30, 43.25, 46.35, 47.70, 49.00):
        add_cyl_fast(bm_e, bx_m, 35.35, -2.14, -1.16, 0.035, 6, 34)
    # Interseccion redondeada alineada al eje Roque Gonzalez (42.2, -76.8) & Sargento Cabral
    add_cyl_fast(bm_e, 42.2, -76.8, -1.42, -1.08, 8.2, 24, 22)
    add_cyl_fast(bm_e, 42.2, -76.8, -1.08, -1.00, 2.2, 16, 23)
    add_box(bm_e, -70.0, 42.2, -80.4, -73.2, -1.42, -1.10, 22)
    add_box(bm_e, 42.2, 114.5, -83.8, -78.2, -1.42, -1.10, 22)
    add_box(bm_e, 42.2, 111.5, -75.4, -70.0, -1.42, -1.10, 22)
    add_box(bm_e, 50.0, 108.0, -78.2, -75.4, -1.35, -1.02, 23)

    # PIN #9: VIA CURVA ALBERDI - SARGENTO CABRAL REPARADA EN TODA SU TRAZA CON CURVA SPLINE PERFECTA (pasa por X=134, Y=-130.36!)
    alberdi_ctrl = [
        (106.0, -76.8), (114.5, -79.5), (121.5, -85.0), (127.0, -93.0),
        (131.0, -102.5), (132.9, -113.0), (134.0, -130.4), (135.4, -155.0),
        (136.5, -179.7), (136.5, -245.0), (136.5, -340.0),
    ]
    alberdi_pts = subdivide_catmull_rom(alberdi_ctrl, steps_per_seg=7)
    add_mitered_road(bm_e, alberdi_pts, 3.65, 3.65, lambda x, y: -1.10, thick=0.34, mat_idx=22)
    ramal_n = subdivide_catmull_rom([(106.0, -72.7), (114.0, -74.5), (120.5, -82.0), (125.0, -89.5)], steps_per_seg=5)
    add_mitered_road(bm_e, ramal_n, 2.8, 2.8, lambda x, y: -1.10, thick=0.32, mat_idx=22)
    add_box(bm_e, 136.5, 192.0, -183.0, -176.4, -1.42, -1.10, 22)

    # CALLE ROCHA PROLONGADA Y EMPALMADA LIMPIAMENTE AL EJE DE ROQUE GONZALEZ (45.25, 32.0)!
    paseo_ctrl = [
        (45.25, 32.0), (36.0, 32.0), (20.2, 31.8), (0.0, 31.9), (-20.4, 32.0),
        (-42.0, 32.0), (-58.5, 31.6), (-66.5, 26.5), (-69.2, 12.0), (-69.2, 5.7),
    ]
    paseo_pts = subdivide_catmull_rom(paseo_ctrl, steps_per_seg=4)
    add_mitered_road(bm_e, paseo_pts, 2.15, 2.15, lambda x, y: max(terrain_z(x, y), -2.25) + 0.14, thick=0.50, mat_idx=22)
    for k in range(len(paseo_pts) - 1):
        a, b = paseo_pts[k], paseo_pts[k + 1]
        if a[1] >= 31.0 and b[1] >= 31.0 and a[0] < 41.2 and b[0] < 41.2:
            za = max(terrain_z(a[0], a[1]), -2.30)
            zb = max(terrain_z(b[0], b[1]), -2.30)
            add_strut_fast(bm_e, Vector((a[0], a[1] + 0.96, za + 0.95)), Vector((b[0], b[1] + 0.96, zb + 0.95)), 0.04, 34)

    # PIN #1 V133: ESCALERA DE BARRANCA RECONSTRUIDA Y ALINEADA DESDE MIRADOR ROQUE GONZALEZ (44.8, 35.2) HASTA COSTANERA PARKSIDE WALK (43.7, 68.0)!
    z_arr = max(terrain_z(43.7, 68.0), -15.65)
    z_l1 = -2.14 + (z_arr - (-2.14)) * 0.34
    z_l2 = -2.14 + (z_arr - (-2.14)) * 0.68
    flights = [
        ((44.8, 35.2, -2.14), (48.2, 44.8, z_l1)),
        ((48.2, 47.0, z_l1),  (41.2, 56.4, z_l2)),
        ((41.2, 58.6, z_l2),  (43.7, 68.0, z_arr)),
    ]
    # 2 Descansos intermedios amplios + plaza de llegada en Costanera (despejados por encima del terreno)
    for lx, ly, lz, hw, hd in [
        (48.2, 45.9, z_l1, 1.85, 1.25),
        (41.2, 57.5, z_l2, 1.85, 1.25),
        (43.7, 68.5, z_arr, 2.20, 1.60),
    ]:
        lz_c = max(lz, terrain_z(lx, ly) + 0.18)
        add_box(bm_e, lx - hw, lx + hw, ly - hd, ly + hd, min(lz_c - 1.20, min(terrain_z(lx - hw, ly - hd), terrain_z(lx + hw, ly - hd), terrain_z(lx - hw, ly + hd), terrain_z(lx + hw, ly + hd)) - 0.50), lz_c + 0.12, 24)
    for p0, p1 in flights:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        nxr, nyr = -dy / L * 1.40, dx / L * 1.40
        n_st = max(14, int(L / 0.38))
        rail_l, rail_r = [], []
        for s in range(n_st):
            t0, t1 = s / n_st, (s + 1) / n_st
            a = (p0[0] + dx * t0, p0[1] + dy * t0)
            b = (p0[0] + dx * t1, p0[1] + dy * t1)
            mx_s, my_s = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
            zs_lin = p0[2] + (p1[2] - p0[2]) * ((t0 + t1) * 0.5)
            zs = max(zs_lin, terrain_z(mx_s, my_s) + 0.14)
            zb_s = min(zs - 1.10, terrain_z(mx_s - nxr, my_s - nyr), terrain_z(mx_s + nxr, my_s + nyr), terrain_z(mx_s, my_s)) - 0.45
            add_poly(bm_e, [(a[0]-nxr, a[1]-nyr), (b[0]-nxr, b[1]-nyr), (b[0]+nxr, b[1]+nyr), (a[0]+nxr, a[1]+nyr)], zb_s, zs + 0.12, 24)
            if s % 4 == 0 or s == n_st - 1:
                rail_l.append(Vector((mx_s - nxr, my_s - nyr, zs + 1.02)))
                rail_r.append(Vector((mx_s + nxr, my_s + nyr, zs + 1.02)))
                add_cyl_fast(bm_e, mx_s - nxr, my_s - nyr, zs + 0.08, zs + 1.02, 0.045, 6, 9)   # poste de madera (un solo lado)
        for k_r in range(len(rail_l) - 1):
            add_strut_fast(bm_e, rail_l[k_r], rail_l[k_r + 1], 0.055, 9)                      # pasamanos de madera, un solo lado

    # Vecinos Norte (Chalet Norte + 6 viviendas pequenas) reubicados desde limite Norte real Y=20.95 y L.M.=38.50!
    z_g = -2.10
    add_box(bm_e, 33.20, 38.45, 20.95, 29.10, z_g - 0.50, z_g, 20)
    add_box(bm_e, 38.30, 38.50, 20.95, 29.10, z_g, z_g + 0.65, 40)
    for k in range(16):
        ry = 21.15 + k * 0.48
        add_box(bm_e, 38.37, 38.43, ry, ry + 0.05, z_g + 0.65, z_g + 1.45, 3)
    add_box(bm_e, 38.37, 38.43, 20.95, 29.10, z_g + 1.40, z_g + 1.46, 3)
    z_pb_top, z_pa_top, z_pa_pk = -0.15, 1.15, 1.65
    add_box(bm_e, 26.20, 33.20, 20.95, 29.10, z_g - 0.40, z_pb_top, 40)
    add_box(bm_e, 33.15, 33.25, 22.00, 24.60, z_g + 0.10, z_pb_top - 0.18, 36)
    add_box(bm_e, 26.40, 30.80, 22.00, 27.60, z_pb_top, z_pa_top, 40)
    add_box(bm_e, 30.76, 30.84, 22.50, 24.60, z_pb_top + 0.35, z_pa_top - 0.18, 5)
    add_box(bm_e, 30.76, 30.84, 25.05, 26.05, z_pb_top + 0.04, z_pa_top - 0.18, 9)
    ym_pa = 24.80
    add_sloped_quad(bm_e, 26.10, 31.10, 21.70, ym_pa, z_pa_top - 0.04, z_pa_pk, 0.16, 42)
    add_sloped_quad(bm_e, 26.10, 31.10, ym_pa, 27.90, z_pa_pk, z_pa_top - 0.04, 0.16, 42)
    # 6 viviendas pequenas detras del chalet Norte (X=-4.6..25.8, Y=21.05..28.80)
    small_specs = [
        (20.7, 25.8, 2.95, 40, 45), (15.6, 20.5, 3.10, 28, 42), (10.5, 15.4, 2.85, 40, 45),
        ( 5.4, 10.3, 3.20, 29, 45), ( 0.3,  5.2, 2.90, 40, 42), (-4.6,  0.1, 3.05, 28, 45),
    ]
    for hx0, hx1, hh, wm, rm in small_specs:
        zb = -2.25
        add_box(bm_e, hx0, hx1, 21.05, 28.60, zb - 0.45, zb + hh, wm)
        add_sloped_quad(bm_e, hx0 - 0.15, hx1 + 0.15, 20.95, 28.85, zb + hh + 0.55, zb + hh - 0.05, 0.14, rm)
        xm = (hx0 + hx1) * 0.5
        add_box(bm_e, xm - 1.4, xm - 0.45, 28.56, 28.66, zb + 0.05, zb + 2.05, 9)
        add_box(bm_e, xm + 0.25, xm + 1.45, 28.56, 28.66, zb + 0.95, zb + 2.05, 5)
    # PIN #13: CHALET SUR EDIFICADO AL FONDO CON AMPLIO RETIRO DE FRENTE AJARDINADO (X=11.5..33.8, Y=-20.5..-9.8)!
    z_cs = terrain_z(18.0, -14.2)
    add_box(bm_e, 22.5, 38.5, -20.5, -9.8, z_cs - 0.4, z_cs + 0.04, 20)        # jardin retiro frontal
    add_box(bm_e, 38.3, 38.5, -20.5, -9.8, z_cs, z_cs + 1.15, 0)               # muro blanco bajo en linea municipal
    for k in range(20):
        ry = -20.2 + k * 0.52
        add_box(bm_e, 38.37, 38.43, ry, ry + 0.05, z_cs + 1.15, z_cs + 2.10, 3)  # reja negra frente chalet Sur
    add_box(bm_e, 38.37, 38.43, -20.5, -9.8, z_cs + 2.04, z_cs + 2.10, 3)
    # Volumen chalet 2 plantas al fondo del lote (X=11.5..22.5, Y=-19.5..-10.5) + techo de tejas terracota!
    add_box(bm_e, 11.5, 22.5, -19.5, -10.5, z_cs - 0.4, z_cs + 5.8, 40)
    add_box(bm_e, 22.42, 22.55, -18.0, -15.6, z_cs + 0.1, z_cs + 2.4, 9)       # puerta acceso chalet Sur
    add_box(bm_e, 22.42, 22.55, -14.2, -11.6, z_cs + 1.0, z_cs + 2.4, 5)       # ventanal PB
    add_box(bm_e, 22.42, 22.55, -18.0, -15.4, z_cs + 3.6, z_cs + 5.0, 5)       # ventana PA 1
    add_box(bm_e, 22.42, 22.55, -14.2, -11.6, z_cs + 3.6, z_cs + 5.0, 5)       # ventana PA 2
    add_sloped_quad(bm_e, 11.1, 22.9, -19.9, -15.0, z_cs + 5.75, z_cs + 7.65, 0.22, 42)
    add_sloped_quad(bm_e, 11.1, 22.9, -15.0, -10.1, z_cs + 7.65, z_cs + 5.75, 0.22, 42)

    # PIN #4: EDIFICIO DE LADRILLO VISTO DE 5 PISOS EN (22.2, -54.2)!
    z_b5 = terrain_z(22.2, -54.2)
    add_urban_tower(bm_e, 22.2, -54.2, 16.5, 13.5, z_b5, floors=5, mat_wall=29, mat_slab=0, mat_glass=5)

    # PIN #8: OBELISCO / MONOLITO PARQUE PARAGUAYO MAS BAJO (7.2m), MAS PIRAMIDAL Y DE COLOR LADRILLO VISTO (mat 29)!
    ox_m, oy_m = 79.15, -77.85
    z_ob = terrain_z(ox_m, oy_m)
    add_cyl_fast(bm_e, ox_m, oy_m, z_ob - 0.4, z_ob + 0.10, 5.8, 24, 24)                        # plazoleta circular
    add_box(bm_e, ox_m - 2.35, ox_m + 2.35, oy_m - 2.35, oy_m + 2.35, z_ob + 0.08, z_ob + 0.42, 29)  # basamento 1 ladrillo
    add_box(bm_e, ox_m - 1.90, ox_m + 1.90, oy_m - 1.90, oy_m + 1.90, z_ob + 0.42, z_ob + 0.78, 29)  # basamento 2 ladrillo
    add_frustum_rect(bm_e, ox_m, oy_m, 2.95, 2.95, 1.35, 1.35, z_ob + 0.78, z_ob + 4.40, 29)    # cuerpo piramidal ancho ladrillo
    add_frustum_rect(bm_e, ox_m, oy_m, 1.35, 1.35, 0.55, 0.55, z_ob + 4.40, z_ob + 6.10, 29)    # tramo superior piramidal ladrillo
    add_frustum_rect(bm_e, ox_m, oy_m, 0.55, 0.55, 0.04, 0.04, z_ob + 6.10, z_ob + 7.20, 29)    # remate piramidal ladrillo

    # PIN #8 V126: REMOVIDA LA TORRE INVASORA EN (119.66, -259.49) QUE OCUPABA EL PREDIO DEL PALACIO LEGISLATIVO!
    add_urban_tower(bm_e, 170.84, -264.94, 25.0, 21.0, terrain_z(170.84, -264.94), floors=18, mat_wall=27, mat_slab=0, mat_glass=5)
    add_urban_tower(bm_e,   5.64, -225.82, 21.0, 17.5, terrain_z(  5.64, -225.82), floors=15, mat_wall=27, mat_slab=0, mat_glass=5)
    # PIN #5: Torre moderna con balcones vidriados en las 4 esquinas en (20.41, -264.18)
    z_t5 = terrain_z(20.41, -264.18)
    add_urban_tower(bm_e, 20.41, -264.18, 22.0, 18.0, z_t5, floors=16, mat_wall=63, mat_slab=0, mat_glass=64)
    for f_b in range(1, 16):
        zfb = z_t5 + f_b * 3.05
        for sx_b in (-1.0, 1.0):
            for sy_b in (-1.0, 1.0):
                bx0 = 20.41 + sx_b * 10.6 - (1.8 if sx_b < 0 else 0.0)
                by0 = -264.18 + sy_b * 8.6 - (1.8 if sy_b < 0 else 0.0)
                add_box(bm_e, bx0, bx0 + 1.8, by0, by0 + 1.8, zfb - 0.25, zfb, 0)
                add_box(bm_e, bx0, bx0 + 1.8, by0, by0 + 1.8, zfb, zfb + 1.05, 4)
    # PIN #6: Torre residencial 13 pisos en (42.87, -295.33)
    add_urban_tower(bm_e,  42.87, -295.33, 21.0, 17.5, terrain_z( 42.87, -295.33), floors=13, mat_wall=28, mat_slab=0, mat_glass=5)
    # PIN #7: Torre alta 21 pisos en (145.43, -299.32)
    add_urban_tower(bm_e, 145.43, -299.32, 24.0, 20.0, terrain_z(145.43, -299.32), floors=21, mat_wall=27, mat_slab=0, mat_glass=64)

    # 2B. Anfiteatro real
    build_anfiteatro_real(bm_e, anfi_data, terrain_z)

    # =========================================================================
    # 2C. RIO PARANA EXTENDIDO + ISLA DEL MEDIO (27°20'25"S 55°57'02"W) + COSTANERA Y SKYLINE REAL ENCARNACION + PUENTE SAN ROQUE!
    # V155: posiciones macro proyectadas desde el origen único 05_GEO_CANON.json (ll2xy):
    # =========================================================================
    z_water = -17.70
    # Espejo de agua del Rio Parana extendido (-7400..+6400, -4600..+4600) cubriendo Isla del Medio (5.77km WNW) y Puente (3.11km SE)!
    add_box(bm_e, -7400.0, 6400.0, -4600.0, 4600.0, z_water - 0.50, z_water, 32)

    # PIN #4 V134: LANCHA RECREATIVA CON DECK DE MADERA EN PROA Y MOTOR FUERA DE BORDA EN (27.912, 131.7, -17.70)
    def add_recreational_boat(bm, bx, by, zw, heading_deg=18.0):
        ang = math.radians(heading_deg)
        ca, sa = math.cos(ang), math.sin(ang)

        def pt(u, v, z_rel):
            return (bx + u * ca - v * sa, by + u * sa + v * ca, zw + z_rel)

        def pt2(u, v):
            return (bx + u * ca - v * sa, by + u * sa + v * ca)

        def box_loc(u0, u1, v0, v1, z0, z1, mat_i):
            poly = [pt2(u0, v0), pt2(u1, v0), pt2(u1, v1), pt2(u0, v1)]
            add_poly(bm, poly, zw + z0, zw + z1, mat_i)

        # Estaciones del casco en V (u: popa -3.40 -> proa +3.55; semi-manga b; quilla z_k; pantoque z_c; borda z_g)
        stations = [
            (-3.40, 1.06, -0.34, 0.14, 0.84),
            (-2.30, 1.14, -0.38, 0.14, 0.88),
            (-0.90, 1.18, -0.40, 0.15, 0.92),
            ( 0.55, 1.15, -0.38, 0.16, 0.97),
            ( 1.75, 0.92, -0.32, 0.19, 1.04),
            ( 2.75, 0.50, -0.22, 0.24, 1.11),
            ( 3.55, 0.04, -0.05, 0.34, 1.18),
        ]
        rings = []
        for u, b, zk, zc, zg in stations:
            # 5 puntos por seccion: borda babor, pantoque babor, quilla, pantoque estribor, borda estribor
            ring = [
                bm.verts.new(pt(u,  b,      zg)),
                bm.verts.new(pt(u,  b*0.92, zc)),
                bm.verts.new(pt(u,  0.0,    zk)),
                bm.verts.new(pt(u, -b*0.92, zc)),
                bm.verts.new(pt(u, -b,      zg)),
            ]
            rings.append(ring)

        # Forro exterior del casco (obra viva + obra muerta blanca + franja azul naval deportiva)
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            # 4 paneles por tramo (0-1 obra muerta babor, 1-2 fondo babor, 2-3 fondo estribor, 3-4 obra muerta estribor)
            for j in range(4):
                mat_h = 38 if (j in (0, 3) and i >= 1) else 48
                # Franja azul naval en obra muerta superior, casco inferior blanco gelcoat
                if j in (0, 3):
                    # Subdividir obra muerta en franja baja blanca y banda alta naval
                    pass
                f = bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
                f.material_index = 48
        # Espejo de popa (transom cerrado en estacion 0)
        f_tr = bm.faces.new((rings[0][0], rings[0][1], rings[0][2], rings[0][3], rings[0][4]))
        f_tr.material_index = 48

        # Banda deportiva azul marino lateral en ambos costados (exterior hull stripe)
        for side_s in (-1.0, 1.0):
            for i in range(len(stations) - 1):
                u0, b0, _, zc0, zg0 = stations[i]
                u1, b1, _, zc1, zg1 = stations[i + 1]
                v0a, v0b = side_s * (b0 * 0.995 + 0.015), side_s * (b0 * 0.97 + 0.015)
                v1a, v1b = side_s * (b1 * 0.995 + 0.015), side_s * (b1 * 0.97 + 0.015)
                va = bm.verts.new(pt(u0, v0a, zg0 - 0.08))
                vb = bm.verts.new(pt(u1, v1a, zg1 - 0.08))
                vc = bm.verts.new(pt(u1, v1b, zg1 - 0.34))
                vd = bm.verts.new(pt(u0, v0b, zg0 - 0.34))
                f_st = bm.faces.new((va, vb, vc, vd) if side_s > 0 else (vb, va, vd, vc))
                f_st.material_index = 38

        # DECK FRONTAL DE MADERA TECA EN PROA (u = +0.75 hasta proa +3.50, rasante con la borda!)
        bow_deck_pts = [
            pt2(0.75,  1.10), pt2(1.75,  0.88), pt2(2.75,  0.47), pt2(3.50, 0.03),
            pt2(3.50, -0.03), pt2(2.75, -0.47), pt2(1.75, -0.88), pt2(0.75, -1.10),
        ]
        add_poly(bm, bow_deck_pts, zw + 0.94, zw + 1.08, 52)  # cubierta teca roble calido
        # Bordes perimetrales blancos (regala) flanqueando el deck de proa + listones longitudinales decorativos
        for dv_p in (-0.42, -0.14, 0.14, 0.42):
            u_end = 2.65 if abs(dv_p) > 0.25 else 3.20
            box_loc(0.82, u_end, dv_p - 0.025, dv_p + 0.025, 1.075, 1.095, 31)
        # Colchoneta solarium tapizada crema sobre el deck de proa (u=1.10..2.55)
        sunpad_pts = [
            pt2(1.10, 0.68), pt2(2.48, 0.36), pt2(2.48, -0.36), pt2(1.10, -0.68),
        ]
        add_poly(bm, sunpad_pts, zw + 1.08, zw + 1.18, 35)
        # Baranda baja inox de proa (pulpito recreativo)
        for side_s in (-1.0, 1.0):
            rail_pts = [
                Vector(pt(1.05, side_s * 0.96, 1.24)),
                Vector(pt(2.05, side_s * 0.72, 1.27)),
                Vector(pt(3.15, side_s * 0.24, 1.30)),
            ]
            for kr in range(len(rail_pts)):
                p_top = rail_pts[kr]
                p_bot = Vector((p_top.x, p_top.y, p_top.z - 0.20))
                add_strut_fast(bm, p_bot, p_top, 0.022, 34)
                if kr < len(rail_pts) - 1:
                    add_strut_fast(bm, p_top, rail_pts[kr + 1], 0.024, 34)
        add_strut_fast(bm, Vector(pt(3.15, 0.24, 1.30)), Vector(pt(3.15, -0.24, 1.30)), 0.024, 34)

        # Piso de banera (cockpit) en teca + bordas interiores tapizadas (u = -3.28..+0.78)
        cockpit_floor = [pt2(-3.26, 0.96), pt2(0.76, 1.02), pt2(0.76, -1.02), pt2(-3.26, -0.96)]
        add_poly(bm, cockpit_floor, zw + 0.32, zw + 0.44, 52)
        for side_s in (-1.0, 1.0):
            v_in, v_out = side_s * 0.94, side_s * 1.14
            box_loc(-3.36, 0.80, min(v_in, v_out), max(v_in, v_out), 0.76, 0.92, 48)

        # Parabrisas envolvente deportivo inclinado (vidrio polarizado + marco aluminio negro)
        ws_bot = [
            pt(-0.15,  1.04, 0.92), pt(0.55,  0.98, 0.96), pt(0.88,  0.48, 1.02),
            pt(0.88, -0.48, 1.02), pt(0.55, -0.98, 0.96), pt(-0.15, -1.04, 0.92),
        ]
        ws_top = [
            pt(-0.35,  0.96, 1.38), pt(0.20,  0.88, 1.46), pt(0.42,  0.42, 1.50),
            pt(0.42, -0.42, 1.50), pt(0.20, -0.88, 1.46), pt(-0.35, -0.96, 1.38),
        ]
        for kw in range(len(ws_bot) - 1):
            v0 = bm.verts.new(ws_bot[kw])
            v1 = bm.verts.new(ws_bot[kw + 1])
            v2 = bm.verts.new(ws_top[kw + 1])
            v3 = bm.verts.new(ws_top[kw])
            bm.faces.new((v0, v1, v2, v3)).material_index = 64
            add_strut_fast(bm, Vector(ws_top[kw]), Vector(ws_top[kw + 1]), 0.026, 39)
            add_strut_fast(bm, Vector(ws_bot[kw]), Vector(ws_top[kw]), 0.024, 39)
        add_strut_fast(bm, Vector(ws_bot[-1]), Vector(ws_top[-1]), 0.024, 39)

        # Consola de comando estribor + volante + 2 butacas deportivas + sillon en U de popa
        box_loc(0.05, 0.72, -0.86, -0.18, 0.44, 0.96, 48)     # consola timon estribor
        box_loc(0.18, 0.66, -0.82, -0.24, 0.95, 1.04, 39)     # tablero instrumentos oscuro
        c_wh = pt(0.00, -0.54, 0.92)
        add_cyl_fast(bm, c_wh[0], c_wh[1], c_wh[2] - 0.16, c_wh[2] + 0.16, 0.17, 10, 39)  # volante
        for sv in (-0.54, 0.54):
            box_loc(-1.05, -0.42, sv - 0.28, sv + 0.28, 0.44, 0.74, 35)   # asiento butaca
            box_loc(-1.12, -0.94, sv - 0.28, sv + 0.28, 0.72, 1.24, 35)   # respaldo butaca
        # Sillon trasero de popa tapizado crema + respaldo acolchado
        box_loc(-2.85, -2.18, -0.92, 0.92, 0.44, 0.80, 35)
        box_loc(-3.04, -2.82, -0.92, 0.92, 0.78, 1.12, 35)
        # Plataforma de bano en popa (swim deck)
        box_loc(-3.68, -3.36, -0.96, -0.34, 0.18, 0.30, 52)
        box_loc(-3.68, -3.36,  0.34,  0.96, 0.18, 0.30, 52)

        # MOTOR FUERA DE BORDA EN ESPEJO DE POPA (Outboard Motor 150-200 HP)
        box_loc(-3.60, -3.34, -0.22, 0.22, 0.42, 0.86, 34)    # soporte clamp + pivote hidraulico
        box_loc(-3.84, -3.54, -0.14, 0.14, -0.46, 0.68, 39)   # pata / eje sumergido (lower unit)
        box_loc(-4.02, -3.50, -0.24, 0.24, -0.18, -0.12, 34)  # placa antiventilacion
        box_loc(-4.04, -3.52, -0.05, 0.05, -0.62, -0.18, 39)  # quilla inferior skeg
        # Cubierta superior aerodinamica (cowling negro grafito + detalle rojo/blanco)
        box_loc(-4.18, -3.52, -0.26, 0.26, 0.66, 1.30, 39)
        box_loc(-4.12, -3.58, -0.23, 0.23, 1.30, 1.44, 39)
        box_loc(-4.20, -3.50, -0.27, 0.27, 1.04, 1.12, 54)    # franja roja nautica motor
        box_loc(-4.19, -3.51, -0.27, 0.27, 1.12, 1.17, 48)    # linea blanca grafica motor
        # Helice trasera de 3 palas
        box_loc(-4.16, -3.84, -0.06, 0.06, -0.42, -0.30, 34)

        # Estela de espuma blanca suave en V detras de la lancha sobre el espejo del Rio Parana
        for side_s in (-1.0, 1.0):
            wake_pts = [
                pt2(-3.85, side_s * 0.22),
                pt2(-3.85, side_s * 0.58),
                pt2(-10.8, side_s * 2.45),
                pt2(-10.8, side_s * 1.55),
            ]
            add_poly(bm, wake_pts, zw + 0.005, zw + 0.025, 37)

    add_recreational_boat(bm_e, 27.912, 131.7, z_water, heading_deg=18.0)

    # 2C-1) EXTENSION COSTANERA DE POSADAS OESTE (BAHIA EL BRETE, DESDE X=-510 m DONDE TERMINA LA GRILLA OSM REAL -> CERO ESCALON EN PIN #9!)
    pos_west_ctrl = [(-510.0, 148.0), (-820.0, 165.0), (-1350.0, 145.0), (-2050.0, 185.0), (-2950.0, 110.0), (-4200.0, -180.0)]
    pos_w_pts = subdivide_catmull_rom(pos_west_ctrl, steps_per_seg=4)
    add_mitered_road(bm_e, pos_w_pts, 18.0, 18.0, lambda x, y: -15.6, thick=2.2, mat_idx=24)
    add_mitered_road(bm_e, pos_w_pts, 5.5, 5.5, lambda x, y: -15.3, thick=0.35, mat_idx=22)
    # Plataforma urbana lejana estrictamente al Oeste de X=-525 m, con talud suavemente inclinado (cero escalon vertical!)
    add_poly(bm_e, [(-4200.0, -245.0), (-2950.0, 35.0), (-2050.0, 110.0), (-1350.0, 70.0), (-820.0, 90.0), (-525.0, 62.0), (-525.0, -1800.0), (-4200.0, -1800.0)], z_water - 0.2, -1.35, 20)
    # Talud barranca Oeste inclinado suavemente en 4 tramos desde la meseta (-1.35 m) hasta la Costanera (-15.5 m)!
    w_top_pts = [(-525.0, 62.0), (-820.0, 90.0), (-1350.0, 70.0), (-2050.0, 110.0), (-2950.0, 35.0), (-4200.0, -245.0)]
    w_bot_pts = [(-525.0, 138.0), (-820.0, 155.0), (-1350.0, 135.0), (-2050.0, 175.0), (-2950.0, 100.0), (-4200.0, -185.0)]
    for kw in range(len(w_top_pts) - 1):
        a0, a1 = w_top_pts[kw], w_top_pts[kw + 1]
        b0, b1 = w_bot_pts[kw], w_bot_pts[kw + 1]
        v0 = bm_e.verts.new((a0[0], a0[1], -1.35))
        v1 = bm_e.verts.new((a1[0], a1[1], -1.35))
        v2 = bm_e.verts.new((b1[0], b1[1], -15.50))
        v3 = bm_e.verts.new((b0[0], b0[1], -15.50))
        f_w = bm_e.faces.new((v0, v3, v2, v1))
        f_w.material_index = 20

    # 2C-2) ISLA DEL MEDIO (27°20'25"S 55°57'02"W -> -27.34013, -55.95045, 5.77 km WNW en el Rio Parana!)
    im_x, im_y = ll2xy_macro(-55.95045, -27.34013)
    # Banco de arena sumergido / playa dorada restaurada (100+ m frente de desembarco hacia Posadas + lenguas de arena)
    add_oval_fast(bm_e, im_x, im_y, 260.0, 82.0, math.radians(-14.0), z_water - 0.4, z_water + 1.8, 22, 62)
    add_oval_fast(bm_e, im_x + 150.0, im_y - 32.0, 115.0, 34.0, math.radians(-18.0), z_water - 0.3, z_water + 1.3, 16, 62)
    # Nucleo verde elevado de Isla del Medio con vegetacion ribereña y bosquecillo subtropical
    add_oval_fast(bm_e, im_x - 25.0, im_y + 10.0, 175.0, 48.0, math.radians(-14.0), z_water + 1.6, z_water + 4.8, 18, 33)
    im_rng = random.Random(20261219)
    for _ in range(38):
        ang_i = im_rng.uniform(0.0, 2.0 * math.pi)
        rr_i = math.sqrt(im_rng.random())
        tx_i = im_x - 25.0 + math.cos(ang_i) * rr_i * 150.0
        ty_i = im_y + 10.0 + math.sin(ang_i) * rr_i * 36.0
        add_cyl_fast(bm_e, tx_i, ty_i, z_water + 4.5, z_water + im_rng.uniform(11.0, 18.0), im_rng.uniform(6.5, 11.5), 7, 30 if im_rng.random() < 0.6 else 47)
    # Pequenas lanchas recreativas blancas fondeadas frente a la playa Sur de Isla del Medio
    for bx_i, by_i in [(im_x + 40.0, im_y - 95.0), (im_x - 35.0, im_y - 90.0), (im_x + 105.0, im_y - 82.0)]:
        add_box(bm_e, bx_i - 5.5, bx_i + 5.5, by_i - 2.2, by_i + 2.2, z_water, z_water + 2.2, 48)

    # 2C-3) RIBERA CURVA REAL DE PARAGUAY / ENCARNACION + PLAYA SAN JOSE (2.76 km, 47.9 deg NE) + SILO SAN JOSE + SKYLINE REAL (65 TORRES)!
    enc_shore_ll = [
        (-55.9450, -27.3180), (-55.9200, -27.3245), (-55.8980, -27.3295),
        (-55.8840, -27.3330), (-55.8733, -27.3365), (-55.8680, -27.3410),
        (-55.8625, -27.3505), (-55.8605, -27.3620), (-55.8615, -27.3720),
        (-55.8540, -27.3860),
    ]
    enc_shore_xy = subdivide_catmull_rom([ll2xy_macro(lo, la) for lo, la in enc_shore_ll], steps_per_seg=3)
    # Terreno/ribera paraguaya curva detras de la linea de costa real
    py_land_poly = list(enc_shore_xy) + [(6300.0, -3500.0), (6300.0, 4500.0), (-7200.0, 4500.0), (-7200.0, 3400.0)]
    add_poly(bm_e, py_land_poly, z_water - 0.30, -4.5, 33)
    # Av. Costanera Republica del Paraguay curva a lo largo de toda la bahia de Encarnacion
    add_mitered_road(bm_e, enc_shore_xy, 24.0, 24.0, lambda x, y: -12.6, thick=2.8, mat_idx=24)
    add_mitered_road(bm_e, enc_shore_xy, 9.0, 9.0, lambda x, y: -12.0, thick=0.45, mat_idx=22)

    # Playa San Jose real (700 m de arena dorada centrada en -27.33651, -55.87328 -> 47.9 deg NE de Torre Edmon!)
    psj_pts = [ll2xy_macro(lo, la) for lo, la in [(-55.8778, -27.3346), (-55.8755, -27.3356), (-55.8733, -27.3365), (-55.8708, -27.3379)]]
    add_mitered_road(bm_e, psj_pts, 38.0, 38.0, lambda x, y: -14.8, thick=3.0, mat_idx=62)
    # Playa Mboi Ka'e (costa Este hacia el puente)
    pmk_pts = [ll2xy_macro(lo, la) for lo, la in [(-55.8645, -27.3470), (-55.8625, -27.3505), (-55.8615, -27.3540)]]
    add_mitered_road(bm_e, pmk_pts, 32.0, 32.0, lambda x, y: -14.9, thick=2.9, mat_idx=62)

    # Hito historico: SILO Y MOLINO HARINERO SAN JOSE junto a Playa San Jose (-27.3372, -55.8716)
    silo_x, silo_y = ll2xy_macro(-55.8716, -27.3372)
    add_box(bm_e, silo_x - 16.0, silo_x + 16.0, silo_y - 12.0, silo_y + 12.0, -12.0, 28.0, 29)     # molino ladrillo historico
    for ks in (-12.0, 0.0, 12.0):
        add_cyl_fast(bm_e, silo_x + 22.0 + ks * 0.6, silo_y + ks * 0.5, -12.0, 38.0, 6.2, 12, 48)  # silos blancos cilindricos

    # SKYLINE ARTICULADO DE ENCARNACION (65 torres costeras a lo largo de Costanera Oeste, Playa San Jose y Centro!)
    # Nucleos reales de mayor altura: entorno Playa San Jose, Vivo Costanera, Delta Costanera, Costanera Shopping y Centro Encarnacion
    enc_clusters = [
        (-55.8735, -27.3342, 420.0, 22, 36.0, 88.0),  # Playa San Jose / Costanera Centro (torres altas 12-26 pisos)
        (-55.8815, -27.3312, 460.0, 20, 26.0, 74.0),  # Costanera Oeste / Delta / Shopping
        (-55.8665, -27.3388, 360.0, 13, 22.0, 62.0),  # Costanera Este / Av. Francia
        (-55.8940, -27.3268, 480.0, 10, 16.0, 44.0),  # Sector Oeste Encarnacion
    ]
    erng = random.Random(20261226)
    for cl_lo, cl_la, cl_rad, cl_n, h_min, h_max in enc_clusters:
        cl_cx, cl_cy = ll2xy_macro(cl_lo, cl_la)
        for k_e in range(cl_n):
            ang_e = erng.uniform(0.0, 2.0 * math.pi)
            rr_e = cl_rad * math.sqrt(erng.random())
            ex_t = cl_cx + math.cos(ang_e) * rr_e
            ey_t = cl_cy + math.sin(ang_e) * rr_e * 0.45 + 90.0
            ew_t = erng.uniform(26.0, 52.0)
            ed_t = erng.uniform(22.0, 44.0)
            eh_t = erng.uniform(h_min, h_max)
            m_w = 63 if (k_e % 3 != 0) else 67
            m_g = 64 if (k_e % 2 == 0) else 5
            # Podio + fuste con bandas vidriadas horizontales + coronamiento arquitectonico!
            add_box(bm_e, ex_t - ew_t * 0.56, ex_t + ew_t * 0.56, ey_t - ed_t * 0.56, ey_t + ed_t * 0.56, -6.0, 6.0, m_w)
            add_box(bm_e, ex_t - ew_t * 0.50, ex_t + ew_t * 0.50, ey_t - ed_t * 0.50, ey_t + ed_t * 0.50, 6.0, -5.0 + eh_t, m_w)
            add_box(bm_e, ex_t - ew_t * 0.52, ex_t + ew_t * 0.52, ey_t - ed_t * 0.44, ey_t + ed_t * 0.44, 8.0, -7.0 + eh_t, m_g)
            if eh_t > 38.0:
                add_box(bm_e, ex_t - ew_t * 0.30, ex_t + ew_t * 0.30, ey_t - ed_t * 0.30, ey_t + ed_t * 0.30, -5.0 + eh_t, eh_t + 2.5, 0)

    # Coordenadas reales verificadas del Puente Internacional San Roque Gonzalez de Santa Cruz (origen único 05_GEO_CANON.json):
    ctr_2d = ll2xy_macro(-55.871916, -27.373139)
    ar_ref_2d = ll2xy_macro(-55.8820, -27.3760)
    p_ctr = Vector((ctr_2d[0], ctr_2d[1], 0.0))
    dir_u = Vector((ctr_2d[0] - ar_ref_2d[0], ctr_2d[1] - ar_ref_2d[1], 0.0)).normalized()
    perp_u = Vector((-dir_u.y, dir_u.x, 0.0)).normalized()

    def br_pt(s: float, t_off: float = 0.0, z: float = 0.0) -> Vector:
        v = p_ctr + dir_u * s + perp_u * t_off
        return Vector((v.x, v.y, z))

    def br_deck_z(s: float) -> float:
        # Perfil longitudinal real: galibo navegacion 18 m (tablero ~21.5 m sobre agua en centro, bajando suave en viaductos)
        if abs(s) <= 285.0:
            u = s / 285.0
            return z_water + 22.0 - 3.0 * (u * u)
        elif s < -285.0:
            t = min(1.0, (-285.0 - s) / 1595.0)
            return z_water + 19.0 * (1.0 - t) + 9.5 * t
        else:
            t = min(1.0, (s - 285.0) / 385.0)
            return z_water + 19.0 * (1.0 - t) + 11.5 * t

    # Ribera de desembarco paraguaya (Encarnacion Este, recibiendo el viaducto PY en s=+670 m)
    py_bank_pts = [
        (br_pt(650.0, -2400.0).x, br_pt(650.0, -2400.0).y),
        (br_pt(2400.0, -2400.0).x, br_pt(2400.0, -2400.0).y),
        (br_pt(2400.0, 2900.0).x, br_pt(2400.0, 2900.0).y),
        (br_pt(650.0, 2900.0).x, br_pt(650.0, 2900.0).y),
    ]
    add_poly(bm_e, py_bank_pts, z_water - 0.30, -5.5, 33)
    # Ribera Posadas Sur (cabecera argentina recibiendo el viaducto AR en s=-1880 m)
    ar_bank_pts = [
        (br_pt(-2600.0, -900.0).x, br_pt(-2600.0, -900.0).y),
        (br_pt(-1840.0, -900.0).x, br_pt(-1840.0, -900.0).y),
        (br_pt(-1840.0, 900.0).x, br_pt(-1840.0, 900.0).y),
        (br_pt(-2600.0, 900.0).x, br_pt(-2600.0, 900.0).y),
    ]
    add_poly(bm_e, ar_bank_pts, z_water - 0.30, -8.5, 20)

    # 1) TABLERO CONTINUO COMPLETO 2.550 m (s = -1880 .. +670 m): viga cajon hormigon + calzada asfalto + barandas blancas!
    s_nodes = [-1880.0 + k * 55.0 for k in range(30)] + [-285.0, -225.0, -165.0, -110.0, -55.0, 0.0, 55.0, 110.0, 165.0, 225.0, 285.0] + [285.0 + k * 55.0 for k in range(1, 8)]
    s_nodes = sorted(set(s_nodes))
    for k in range(len(s_nodes) - 1):
        s0, s1 = s_nodes[k], s_nodes[k + 1]
        z0d, z1d = br_deck_z(s0), br_deck_z(s1)
        zm = (z0d + z1d) * 0.5
        # Viga cajon hormigon pretensado (ancho 18.8 m, canto 3.2 m)
        c_box = [br_pt(s0, -9.4), br_pt(s1, -9.4), br_pt(s1, 9.4), br_pt(s0, 9.4)]
        add_poly(bm_e, [(v.x, v.y) for v in c_box], zm - 3.2, zm, 0)
        # Calzada asfaltada (ancho 15.2 m)
        c_rd = [br_pt(s0, -7.6), br_pt(s1, -7.6), br_pt(s1, 7.6), br_pt(s0, 7.6)]
        add_poly(bm_e, [(v.x, v.y) for v in c_rd], zm, zm + 0.25, 22)
        # Barandas laterales blancas de seguridad (alta legibilidad a distancia)
        for t_rail in (-9.1, 9.1):
            c_rl = [br_pt(s0, t_rail - 0.35), br_pt(s1, t_rail - 0.35), br_pt(s1, t_rail + 0.35), br_pt(s0, t_rail + 0.35)]
            add_poly(bm_e, [(v.x, v.y) for v in c_rl], zm, zm + 1.35, 48)

    # 2) PILAS DOBLES DE VIADUCTOS (29 tramos Posadas AR + 7 tramos Encarnacion PY, paso 55 m!)
    pier_s_list = [-1825.0 + k * 55.0 for k in range(29)] + [285.0 + k * 55.0 for k in range(7)]
    for sp in pier_s_list:
        zd = br_deck_z(sp) - 3.1
        # Cabezal de pila transversal bajo viga cajon
        cap_c = [br_pt(sp - 2.0, -8.8), br_pt(sp + 2.0, -8.8), br_pt(sp + 2.0, 8.8), br_pt(sp - 2.0, 8.8)]
        add_poly(bm_e, [(v.x, v.y) for v in cap_c], zd - 2.4, zd, 0)
        # 2 columnas de hormigon por pila + zocalo de fundacion al agua
        for tp in (-5.6, 5.6):
            pc = [br_pt(sp - 1.5, tp - 1.4), br_pt(sp + 1.5, tp - 1.4), br_pt(sp + 1.5, tp + 1.4), br_pt(sp - 1.5, tp + 1.4)]
            add_poly(bm_e, [(v.x, v.y) for v in pc], z_water - 1.2, zd - 2.2, 1)
        pl_c = [br_pt(sp - 3.2, -9.2), br_pt(sp + 3.2, -9.2), br_pt(sp + 3.2, 9.2), br_pt(sp - 3.2, 9.2)]
        add_poly(bm_e, [(v.x, v.y) for v in pl_c], z_water - 1.5, z_water + 1.8, 1)

    # 3) 2 PILONES PRINCIPALES EN FORMA DE "A" (altura ~116 m desde fundacion, separados 330 m en s = -165 y +165 m!)
    for s_py in (-165.0, 165.0):
        z_dk = br_deck_z(s_py)
        z_apex = z_water + 108.0   # +90.3 m (108 m sobre agua / ~116 m desde lecho del rio)
        # Cabezal de pilotes / defensa de navegacion al nivel del agua (32 x 15 m)
        fnd_c = [br_pt(s_py - 7.5, -18.5), br_pt(s_py + 7.5, -18.5), br_pt(s_py + 7.5, 18.5), br_pt(s_py - 7.5, 18.5)]
        add_poly(bm_e, [(v.x, v.y) for v in fnd_c], z_water - 2.0, z_water + 4.5, 1)
        # Dos piernas inclinadas convergiendo en "A" perfecta (de +-16.2 m en agua a +-2.2 m en la cumbre)
        add_strut_fast(bm_e, br_pt(s_py,  16.2, z_water + 3.5), br_pt(s_py,  2.2, z_apex), 3.3, 0)
        add_strut_fast(bm_e, br_pt(s_py, -16.2, z_water + 3.5), br_pt(s_py, -2.2, z_apex), 3.3, 0)
        # Viga transversal inferior bajo tablero + viga superior rigidizadora + cabezal de anclaje en cumbre "A"
        add_strut_fast(bm_e, br_pt(s_py, -14.2, z_dk - 3.5), br_pt(s_py, 14.2, z_dk - 3.5), 2.4, 0)
        add_strut_fast(bm_e, br_pt(s_py, -6.4, z_water + 72.0), br_pt(s_py, 6.4, z_water + 72.0), 2.2, 0)
        hd_c = [br_pt(s_py - 3.8, -5.2), br_pt(s_py + 3.8, -5.2), br_pt(s_py + 3.8, 5.2), br_pt(s_py - 3.8, 5.2)]
        add_poly(bm_e, [(v.x, v.y) for v in hd_c], z_water + 82.0, z_apex + 2.5, 0)

        # 4) 80 TIRANTES DE ACERO EN SEMIARPA (2 planos laterales x 2 lados x 10 cables por pilon = 80 tirantes!)
        for k in range(1, 11):
            z_anch = z_water + 70.0 + k * 3.4
            t_top = 3.2 - k * 0.12
            # Lado hacia luz central (330 m -> 165 m por lado) y lado hacia luz lateral (120 m)
            for sgn, step_c in [(1.0 if s_py < 0 else -1.0, 14.2), (-1.0 if s_py < 0 else 1.0, 10.8)]:
                s_dk = s_py + sgn * (16.0 + k * step_c)
                z_d = br_deck_z(s_dk)
                for side_t in (-1.0, 1.0):
                    add_strut_fast(bm_e, br_pt(s_py, side_t * t_top, z_anch), br_pt(s_dk, side_t * 9.0, z_d), 0.52, 48)

    # 2D. Costanera HD completa (PIN #11 + PIN #9 V127 extendida a X=-515 m!): vias delimitadas en spline continua, lineas de carril, cantero central verde,
    # columnas LED, arboles costeros, baranda continua, talud de basalto, bicisenda terracota y bancas de descanso orientadas!
    def add_oriented_bench(cx: float, cy: float, z: float, ux: float, uy: float, face_sgn: float = 1.0):
        # ux, uy = vector tangente paralelo al sendero/baranda; (nx, ny) = normal apuntando hacia el lado donde mira la persona sentada!
        L = math.hypot(ux, uy) + 1e-6
        tx, ty = ux / L, uy / L
        nx, ny = (-ty) * face_sgn, tx * face_sgn
        def rect_o(u0, u1, v0, v1, z0, z1, mi):
            pts_r = [
                (cx + tx * u0 + nx * v0, cy + ty * u0 + ny * v0),
                (cx + tx * u1 + nx * v0, cy + ty * u1 + ny * v0),
                (cx + tx * u1 + nx * v1, cy + ty * u1 + ny * v1),
                (cx + tx * u0 + nx * v1, cy + ty * u0 + ny * v1),
            ]
            add_poly(bm_e, pts_r, z0, z1, mi)
        # Asiento de madera (1.80 x 0.56 m), respaldo en borde posterior (-v -> mirando hacia +v/sendero!) y 2 patas de hierro negro
        rect_o(-0.90, 0.90, -0.28, 0.28, z + 0.38, z + 0.48, 52)
        rect_o(-0.90, 0.90, -0.28, -0.18, z + 0.48, z + 0.88, 52)
        rect_o(-0.82, -0.68, -0.25, 0.25, z + 0.04, z + 0.38, 3)
        rect_o( 0.68,  0.82, -0.25, 0.25, z + 0.04, z + 0.38, 3)

    def ribbon_strip(pts, half_w, z_off, thick, mat_i, stop_before_costanera=False):
        pts_ok = [p for p in pts if -518 <= p[0] <= 460 and abs(p[1]) <= 380]
        if stop_before_costanera:
            pts_ok = [p for p in pts_ok if signed_dist_land(p[0], p[1]) >= 35.0]
        if len(pts_ok) < 2:
            return
        if len(pts_ok) >= 3:
            pts_ok = subdivide_catmull_rom(pts_ok, steps_per_seg=3)
        add_mitered_road(bm_e, pts_ok, half_w, half_w, lambda x, y: terrain_z(x, y) + z_off + thick, thick=thick, mat_idx=mat_i)

    def add_costanera_details(pts, is_median=False, is_rail=False):
        pts_ok = [p for p in pts if -515 <= p[0] <= 425 and abs(p[1]) <= 350]
        if len(pts_ok) < 2:
            return
        if is_median:
            # Farolas LED dobles + arboles costeros en cantero central verde de la Costanera
            for idx_p in range(0, len(pts_ok), 2):
                lp = pts_ok[idx_p]
                z_lp = terrain_z(lp[0], lp[1])
                add_cyl_fast(bm_e, lp[0], lp[1], z_lp + 0.18, z_lp + 7.4, 0.11, 8, 34)
                add_box(bm_e, lp[0] - 0.85, lp[0] + 0.85, lp[1] - 0.18, lp[1] + 0.18, z_lp + 7.25, z_lp + 7.42, 48)
                if idx_p % 4 == 2 and z_lp > -16.8:
                    add_box(bm_e, lp[0] - 0.18, lp[0] + 0.18, lp[1] - 0.18, lp[1] + 0.18, z_lp + 0.18, z_lp + 3.6, 31)
                    add_cyl_fast(bm_e, lp[0], lp[1], z_lp + 3.5, z_lp + 6.4, 1.9, 8, 30)
        elif is_rail:
            # Bancos de descanso orientados paralelamente a la baranda costera mirando al rio Parana!
            for idx_p in range(0, len(pts_ok) - 1, 2):
                lp = pts_ok[idx_p]
                nx_p, ny_p = pts_ok[idx_p + 1]
                dx, dy = nx_p - lp[0], ny_p - lp[1]
                L = math.hypot(dx, dy) + 1e-6
                # Desplazar banco 2.2m tierra adentro hacia la vereda ribereña; respaldo tierra adentro -> mirando al rio!
                in_x, in_y = dy / L, -dx / L
                if signed_dist_land(lp[0] + in_x * 2.0, lp[1] + in_y * 2.0) < signed_dist_land(lp[0], lp[1]):
                    in_x, in_y = -in_x, -in_y
                bx, by = lp[0] + in_x * 2.2, lp[1] + in_y * 2.2
                z_lp = terrain_z(bx, by)
                # face_sgn tal que la normal (-dy/L, dx/L)*face_sgn apunte HACIA EL RIO (-in_x, -in_y)
                dot_riv = (-dy / L) * (-in_x) + (dx / L) * (-in_y)
                add_oriented_bench(bx, by, z_lp + 0.12, dx, dy, face_sgn=1.0 if dot_riv >= 0 else -1.0)

    anfi_stage_c = anfi_data["stage_c"]
    for feat in osm_doc["features"]:
        props = feat["properties"]
        capa = props.get("capa", "")
        gtype = feat["geometry"]["type"]
        oid = str(props.get("osm_way_id", ""))
        kn = str(props.get("nombre", "")).lower()

        if gtype == "LineString":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"]]
            if capa == "costanera_carriageways":
                ribbon_strip(pts, 4.6, 0.08, 0.24, 22)
                # Lineas blancas divisorias de carriles en el eje de cada calzada
                for k in range(len(pts) - 1):
                    a, b = pts[k], pts[k + 1]
                    if a[0] < -515 or a[0] > 425 or abs(a[1]) > 350:
                        continue
                    L = math.hypot(b[0] - a[0], b[1] - a[1])
                    if L < 2.0:
                        continue
                    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                    nx, ny = -uy * 0.09, ux * 0.09
                    s = 1.0
                    while s + 3.0 < L:
                        p0 = (a[0] + ux * s, a[1] + uy * s)
                        p1 = (a[0] + ux * (s + 2.8), a[1] + uy * (s + 2.8))
                        zm = (terrain_z(p0[0], p0[1]) + terrain_z(p1[0], p1[1])) * 0.5
                        add_poly(bm_e, [(p0[0]-nx, p0[1]-ny), (p1[0]-nx, p1[1]-ny), (p1[0]+nx, p1[1]+ny), (p0[0]+nx, p0[1]+ny)], zm + 0.31, zm + 0.35, 48)
                        s += 6.5
            elif capa == "costanera_roundabouts":
                ribbon_strip(pts, 3.8, 0.08, 0.24, 22)
            elif capa == "costanera_sidewalks_medians_railings":
                nm = str(props.get("name", "")).lower()
                if "306027244" in oid or "rail" in nm:
                    ribbon_strip(pts, 0.14, 0.30, 1.05, 34)       # baranda costera metalica
                    ribbon_strip(pts, 1.85, -1.75, 1.95, 60)      # talud mineral de basalto escalonado
                    ribbon_strip(pts, 1.35, 0.14, 0.24, 61)       # bicisenda terracota
                    add_costanera_details(pts, is_rail=True)
                elif "306027243" in oid or "median" in nm:
                    ribbon_strip(pts, 2.35, 0.12, 0.32, 23)       # cantero central verde
                    add_costanera_details(pts, is_median=True)
                else:
                    ribbon_strip(pts, 2.80, 0.10, 0.26, 24)       # vereda ribereña / parkside amplia
            elif oid in ("304457985", "304457986", "262982293", "43573581", "143890973", "255443036", "282646944", "1021041026", "1021041027", "340590822", "43573479", "340590828"):
                continue  # ya construidas limpias en spline continua (PIN #7 Roque Gonzalez + PIN #9 Alberdi curva perfecta)!
            elif capa == "street_park_paths_stairs_and_rocha":
                pts_clean = [p for p in pts if not (20.0 <= p[0] <= 66.0 and -5.0 <= p[1] <= 36.0)]
                if len(pts_clean) >= 2:
                    ribbon_strip(pts_clean, 1.2, 0.08, 0.20, 24, stop_before_costanera=True)
            elif capa == "street_roads":
                ribbon_strip(pts, 3.2, 0.06, 0.20, 22)

        elif gtype == "Polygon":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            if len(pts) < 3:
                continue
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if any(k in kn for k in ("anfiteatro", "escenario")):
                continue
            elif any(k in kn for k in ("museo_regional", "legislatura_")) or oid in ("255443034", "260607554", "361792506", "327342023"):
                continue  # PIN #3: reemplazados por Museo Regional Anibal Cambas y Camara de Diputados/Legislatura detallados!
            elif capa == "neighbor_building_520m" or "lindero" in kn:
                if oid in ("255443034", "260607554", "361792506", "327342023", "430891530", "493024505"):
                    continue  # PIN #3 y PIN #6: omitir bloques genericos OSM de Museo, Legislatura y Parroquia San Roque!
                if cx < -505 or cx > 300 or cy < -310 or cy > 230:
                    continue
                if signed_dist_land(cx, cy) < 42.0:
                    continue  # PIN #9: ningun edificio OSM sobre la Costanera o el rio!
                if anfi_stage_c and math.hypot(cx - anfi_stage_c[0], cy - anfi_stage_c[1]) < 56.0:
                    continue
                if 70.0 < cx < 125.0 and 5.0 < cy < 48.0:
                    continue
                if oid in ("493024495", "493024496", "953013934", "953013935", "953014086", "953014087", "953014264"):
                    continue
                if math.hypot(cx - 22.2, cy - (-54.2)) < 14.0:
                    continue
                if 8.0 < cx < 35.0 and -22.0 < cy < -8.8:
                    continue
                if any(math.hypot(cx - tx, cy - ty) < 18.0 for tx, ty in [(170.84, -264.94), (119.66, -259.49), (5.64, -225.82)]):
                    continue
                is_lind = ("lindero_sur" in kn) or (oid == "966718823")
                if is_lind:
                    continue
                if (-6.0 < cx < 42.0 and -9.5 < cy < 31.5) or (-12.5 < cx < 9.8 and -9.5 < cy < 1.0):
                    continue
                zb = terrain_z(cx, cy) - 1.5
                h = float(props["height_tag_m"]) if props.get("height_tag_m") else (float(props["levels_osm"]) * 3.0 if props.get("levels_osm") else 7.5)
                add_poly(bm_e, pts, zb, zb + 1.5 + h, 28)

    # =========================================================================
    # PIN #3: PARQUE REPUBLICA DEL PARAGUAY DETALLADO + MUSEO REGIONAL ANIBAL CAMBAS + CAMARA DE DIPUTADOS / LEGISLATURA!
    # =========================================================================
    z_pk = -1.35
    add_cyl_fast(bm_e, 89.8, -124.3, z_pk - 0.30, z_pk + 0.14, 9.2, 24, 24)
    add_cyl_fast(bm_e, 89.8, -124.3, z_pk + 0.14, z_pk + 0.24, 3.6, 16, 46)
    add_cyl_fast(bm_e, 89.8, -124.3, z_pk + 0.24, z_pk + 1.05, 1.5, 12, 42)
    add_cyl_fast(bm_e, 89.8, -124.3, z_pk + 1.05, z_pk + 1.18, 1.25, 12, 13)
    park_walkways = [
        [(81.4, -46.5), (79.2, -72.0)],
        [(79.2, -83.5), (84.0, -104.0), (89.8, -124.3), (76.0, -158.0), (65.0, -187.0)],
        [(41.0, -94.0), (66.0, -108.0), (89.8, -124.3), (112.0, -132.0), (130.0, -132.0)],
        [(41.0, -156.0), (68.0, -142.0), (89.8, -124.3), (108.0, -102.0), (124.0, -86.0)],
        [(41.5, -86.0), (41.5, -135.0), (41.5, -186.0)],
        [(42.0, -184.5), (84.0, -184.5), (131.0, -181.5)],
        [(42.0, -86.0), (79.2, -86.0), (114.0, -86.0)],
        [(118.0, -89.0), (125.0, -108.0), (128.5, -134.0), (130.0, -176.0)],
    ]
    park_walk_polylines = []
    for w_ctrl in park_walkways:
        w_pts = subdivide_catmull_rom(w_ctrl, steps_per_seg=4) if len(w_ctrl) >= 3 else w_ctrl
        park_walk_polylines.append(w_pts)
        add_mitered_road(bm_e, w_pts, 1.55, 1.55, lambda x, y: terrain_z(x, y) + 0.14, thick=0.22, mat_idx=24)

    # PIN #14 V127: TODAS LAS BANQUETAS Y FAROLAS DEL PARQUE PARAGUAYO POSICIONADAS Y ORIENTADAS CON EXACTITUD
    # PARALELAS A CADA SENDERO INTERNO (A 2.35 m DEL EJE -> 0.80 m DESPEJADAS DEL BORDE PAVIMENTADO, MIRANDO AL SENDERO) + 6 EN PLAZOLETA CENTRAL!
    def min_dist_to_park_paths(px_c: float, py_c: float) -> float:
        best_d = 1e9
        for pl in park_walk_polylines:
            for k in range(len(pl) - 1):
                ax, ay = pl[k]
                bx, by = pl[k + 1]
                vx, vy = bx - ax, by - ay
                l2 = vx * vx + vy * vy
                t = max(0.0, min(1.0, ((px_c - ax) * vx + (py_c - ay) * vy) / l2)) if l2 > 1e-6 else 0.0
                d = math.hypot(px_c - (ax + t * vx), py_c - (ay + t * vy))
                if d < best_d:
                    best_d = d
        return best_d

    # Muestrear puntos exactos sobre los senderos internos del parque (incluyendo el diagonal SO donde estaba PIN #14 en 55.35, -148.04!)
    bench_spec_paths = [
        (0, [0.35, 0.70], [1.0, -1.0]),                                  # sendero Norte-Sur acceso Anfiteatro <-> Obelisco
        (1, [0.10, 0.24, 0.66, 0.84], [1.0, -1.0]),                      # eje central Obelisco <-> Fuente <-> Museo Cambas
        (2, [0.18, 0.34, 0.68, 0.84], [1.0, -1.0]),                      # eje diagonal NO-SE <-> Fuente
        (3, [0.16, 0.32, 0.68, 0.84], [1.0, -1.0]),                      # eje diagonal SO-NE <-> Fuente (PIN #14!)
        (4, [0.22, 0.50, 0.78], [1.0]),                                  # paseo perimetral Oeste (lado interior parque +X!)
        (5, [0.22, 0.50, 0.78], [1.0]),                                  # paseo perimetral Sur (lado interior parque +Y!)
        (7, [0.25, 0.55, 0.82], [-1.0]),                                 # paseo perimetral Este (lado interior parque -X!)
    ]
    placed_benches = []
    for p_idx, fracs, sides in bench_spec_paths:
        pl = park_walk_polylines[p_idx]
        # Longitud acumulada sobre la polilinea real
        cum = [0.0]
        for k in range(len(pl) - 1):
            cum.append(cum[-1] + math.hypot(pl[k + 1][0] - pl[k][0], pl[k + 1][1] - pl[k][1]))
        total_L = cum[-1]
        for fr in fracs:
            s_tgt = fr * total_L
            seg_i = 0
            for k in range(len(cum) - 1):
                if cum[k] <= s_tgt <= cum[k + 1]:
                    seg_i = k
                    break
            seg_L = max(1e-6, cum[seg_i + 1] - cum[seg_i])
            u_t = (s_tgt - cum[seg_i]) / seg_L
            a, b = pl[seg_i], pl[seg_i + 1]
            sx, sy = a[0] + (b[0] - a[0]) * u_t, a[1] + (b[1] - a[1]) * u_t
            dx, dy = b[0] - a[0], b[1] - a[1]
            L_s = math.hypot(dx, dy) + 1e-6
            tx_p, ty_p = dx / L_s, dy / L_s
            nx_p, ny_p = -ty_p, tx_p
            for sgn in sides:
                # Centro de banqueta a 2.38 m fuera del eje del sendero (1.55 m asfalto + 0.83 m holgura verde)
                bx = sx + nx_p * (2.38 * sgn)
                by = sy + ny_p * (2.38 * sgn)
                if math.hypot(bx - 89.8, by - (-124.3)) < 11.4:
                    continue
                if min_dist_to_park_paths(bx, by) < 1.98:
                    continue  # evita cualquier cruce con otro sendero!
                if any(math.hypot(bx - ox, by - oy) < 4.5 for ox, oy in placed_benches):
                    continue
                z_l = terrain_z(bx, by)
                # face_sgn = -sgn -> la normal de vista del banco apunta de regreso HACIA el sendero!
                add_oriented_bench(bx, by, z_l, tx_p, ty_p, face_sgn=-sgn)
                placed_benches.append((bx, by))
                # Farola colonial alineada al costado de cada banqueta (a 1.55 m por la tangente, 2.38 m del eje)
                fx_l = bx + tx_p * 1.55
                fy_l = by + ty_p * 1.55
                if min_dist_to_park_paths(fx_l, fy_l) >= 1.85:
                    z_f = terrain_z(fx_l, fy_l)
                    add_cyl_fast(bm_e, fx_l, fy_l, z_f, z_f + 4.35, 0.08, 8, 34)
                    add_cyl_fast(bm_e, fx_l, fy_l, z_f + 4.35, z_f + 4.78, 0.26, 8, 68)
                    add_cyl_fast(bm_e, fx_l, fy_l, z_f + 4.78, z_f + 4.92, 0.32, 8, 34)

    # 6 banquetas radialmente tangentes alrededor de la plazoleta circular central (89.8, -124.3), todas mirando hacia la fuente!
    for ang_deg in (20.0, 82.0, 148.0, 200.0, 265.0, 325.0):
        ang_r = math.radians(ang_deg)
        bx = 89.8 + math.cos(ang_r) * 10.15
        by = -124.3 + math.sin(ang_r) * 10.15
        if min_dist_to_park_paths(bx, by) < 1.92:
            continue
        # Tangente antihoraria (-sin, cos); su normal izquierda (-cos, -sin) apunta EXACTO hacia el centro de la fuente!
        z_l = terrain_z(bx, by)
        add_oriented_bench(bx, by, z_l, -math.sin(ang_r), math.cos(ang_r), face_sgn=1.0)
        fx_l = 89.8 + math.cos(ang_r + 0.17) * 10.25
        fy_l = -124.3 + math.sin(ang_r + 0.17) * 10.25
        if min_dist_to_park_paths(fx_l, fy_l) >= 1.80:
            z_f = terrain_z(fx_l, fy_l)
            add_cyl_fast(bm_e, fx_l, fy_l, z_f, z_f + 4.35, 0.08, 8, 34)
            add_cyl_fast(bm_e, fx_l, fy_l, z_f + 4.35, z_f + 4.78, 0.26, 8, 68)
            add_cyl_fast(bm_e, fx_l, fy_l, z_f + 4.78, z_f + 4.92, 0.32, 8, 34)

    # 3B. MUSEO REGIONAL ANIBAL CAMBAS (oid=255443034, X=44.5..85.0, Y=-219.3..-187.4)
    z_mc = terrain_z(65.0, -203.0)
    add_box(bm_e, 42.5, 87.5, -221.5, -184.5, z_mc - 0.6, z_mc + 0.18, 24)
    add_box(bm_e, 45.2, 65.5, -218.5, -193.5, z_mc + 0.18, z_mc + 8.6, 67)
    add_box(bm_e, 44.6, 66.1, -219.0, -193.0, z_mc + 8.5, z_mc + 9.2, 58)
    for cx_m in range(47, 65, 3):
        add_box(bm_e, cx_m - 0.30, cx_m + 0.30, -193.5, -190.2, z_mc + 0.18, z_mc + 4.6, 67)
        add_box(bm_e, cx_m + 0.7, cx_m + 2.3, -193.6, -193.3, z_mc + 5.2, z_mc + 7.6, 5)
    add_box(bm_e, 45.2, 65.5, -193.5, -189.8, z_mc + 4.5, z_mc + 5.0, 58)
    add_box(bm_e, 65.5, 84.8, -218.8, -188.0, z_mc + 0.18, z_mc + 11.4, 58)
    for zf_m in (z_mc + 0.6, z_mc + 4.2, z_mc + 7.8):
        add_box(bm_e, 66.2, 84.2, -188.1, -187.8, zf_m, zf_m + 2.9, 64)
        add_box(bm_e, 84.6, 85.0, -217.5, -189.0, zf_m, zf_m + 2.9, 64)
        add_box(bm_e, 65.5, 85.4, -188.6, -187.4, zf_m + 2.9, zf_m + 3.25, 0)
    add_box(bm_e, 58.0, 72.0, -190.0, -186.0, z_mc + 3.6, z_mc + 4.0, 3)
    for sx_sc in (49.5, 54.0, 74.5, 79.5):
        add_box(bm_e, sx_sc - 0.55, sx_sc + 0.55, -187.2, -186.1, z_mc + 0.18, z_mc + 1.35, 29)
        add_box(bm_e, sx_sc - 0.35, sx_sc + 0.35, -187.0, -186.3, z_mc + 1.35, z_mc + 2.65, 58)

    # 3C. PIN #7 + PIN #8 V126: CAMARA DE REPRESENTANTES / DIPUTADOS DE MISIONES (PALACIO 1948 ORIENTADO 100% AL SUR HACIA CALLE CONSTITUYENTES PROVINCIALES / IVANOWSKI + JARDIN ESTE SIN TORRE INVASORA!)
    z_lg = terrain_z(77.5, -248.0)
    # Basamento civico + explanada Sur mirando a Calle Constituyentes Provinciales / Ivanowski (Y=-284.8)
    add_box(bm_e, 46.5, 108.8, -267.5, -229.0, z_lg - 0.6, z_lg + 0.95, 24)
    # Escalinata ceremonial MONUMENTAL bajando hacia el SUR (-Y, Y=-265.8..-270.0) hacia el frente institucional!
    for st_l in range(6):
        add_box(bm_e, 65.5, 88.5, -269.6 + st_l * 0.55, -265.5 + st_l * 0.55, z_lg + 0.14 * st_l, z_lg + 0.16 * (st_l + 1), 46)
    # Cuerpo principal racionalista monumental (3 niveles, h=14.2 m) + alas simetricas Este/Oeste
    add_box(bm_e, 47.6, 107.6, -260.4, -231.0, z_lg + 0.95, z_lg + 14.2, 67)
    add_box(bm_e, 47.2, 108.0, -260.8, -230.6, z_lg + 14.0, z_lg + 15.1, 0)
    # PORTICO PRINCIPAL SALIENTE EN FACHADA SUR (exacto vertices OSM v12..v14: X=68.5..84.5, Y=-265.75..-260.2!) con 8 columnas monumentales!
    add_box(bm_e, 66.0, 88.0, -266.0, -260.2, z_lg + 12.6, z_lg + 15.6, 67)
    add_box(bm_e, 65.5, 88.5, -266.4, -260.0, z_lg + 15.5, z_lg + 16.2, 0)
    for k_cl in range(8):
        cx_lg = 67.1 + k_cl * 2.83
        add_cyl_fast(bm_e, cx_lg, -265.2, z_lg + 0.95, z_lg + 12.6, 0.48, 10, 67)
    # Gran portal vidriado ceremonial de ingreso bajo el portico Sur
    add_box(bm_e, 71.0, 83.0, -260.6, -260.2, z_lg + 1.0, z_lg + 6.2, 64)
    # Resalto suave trasero Norte (exacto vertices OSM v02..v06: X=71.7..82.7, Y=-231.0..-229.5) mirando al Parque Paraguayo
    add_box(bm_e, 71.7, 82.7, -231.2, -229.5, z_lg + 0.95, z_lg + 14.2, 67)
    # Cuerpo central elevado del Recinto de Sesiones + lucernario
    add_box(bm_e, 65.5, 89.5, -255.0, -236.5, z_lg + 14.8, z_lg + 18.8, 67)
    add_box(bm_e, 68.5, 86.5, -252.5, -239.0, z_lg + 18.8, z_lg + 20.1, 64)
    for wx_lg in range(50, 106, 4):
        if 66 <= wx_lg <= 89:
            continue
        add_box(bm_e, wx_lg - 0.95, wx_lg + 0.95, -231.1, -230.8, z_lg + 2.4, z_lg + 12.2, 5)
        add_box(bm_e, wx_lg - 0.95, wx_lg + 0.95, -260.6, -260.3, z_lg + 2.4, z_lg + 12.2, 5)
    for wy_lg in range(-257, -233, 5):
        add_box(bm_e, 47.4, 47.7, wy_lg - 1.1, wy_lg + 1.1, z_lg + 2.4, z_lg + 12.2, 5)
        add_box(bm_e, 107.5, 107.8, wy_lg - 1.1, wy_lg + 1.1, z_lg + 2.4, z_lg + 12.2, 5)
    # 3 Mastiles de banderas institucionales en la PLAZA FRONTAL SUR (Y=-271.2, mirando a Calle Constituyentes Provinciales!)
    for mx_fl, h_fl in [(73.0, 11.5), (77.0, 13.0), (81.0, 11.5)]:
        add_cyl_fast(bm_e, mx_fl, -271.2, z_lg, z_lg + h_fl, 0.08, 8, 10)
    # PIN #8: Jardines y explanada civica Este del Palacio Legislativo (X=108.5..133.0, Y=-268..-228, donde antes estaba la torre invasora!)
    add_box(bm_e, 108.8, 132.5, -266.5, -229.0, z_lg - 0.3, z_lg + 0.06, 20)
    add_box(bm_e, 118.5, 121.5, -272.5, -224.0, z_lg - 0.2, z_lg + 0.14, 24)     # sendero peatonal Este del Palacio
    for fy_le in (-236.0, -248.0, -260.0):
        add_cyl_fast(bm_e, 122.2, fy_le, z_lg, z_lg + 4.4, 0.08, 8, 34)
        add_cyl_fast(bm_e, 122.2, fy_le, z_lg + 4.4, z_lg + 4.82, 0.26, 8, 68)
    # Estacionamiento institucional Sur (entre Palacio y Calle Constituyentes Provinciales / Anexo)
    add_box(bm_e, 45.0, 121.2, -283.5, -272.8, z_lg - 0.4, z_lg + 0.08, 22)
    for sx_pk in range(49, 118, 4):
        add_box(bm_e, sx_pk, sx_pk + 0.14, -282.8, -277.6, z_lg + 0.08, z_lg + 0.11, 19)
    z_ax = terrain_z(95.0, -308.5)
    add_box(bm_e, 88.2, 102.0, -326.0, -291.2, z_ax - 1.0, z_ax + 30.0, 67)
    for f_ax in range(1, 10):
        zfa = z_ax + f_ax * 3.25
        add_box(bm_e, 87.7, 102.5, -326.5, -290.7, zfa - 0.36, zfa, 0)
        add_box(bm_e, 88.0, 102.2, -326.2, -291.0, zfa - 3.00, zfa - 0.42, 64)
    add_box(bm_e, 87.7, 102.5, -326.5, -290.7, z_ax + 29.8, z_ax + 31.0, 0)
    add_box(bm_e, 91.5, 98.5, -314.0, -303.0, z_ax + 31.0, z_ax + 34.0, 67)

    # =========================================================================
    # PIN #6: PARROQUIA / CAPILLA SAN ROQUE (X=-54.0..-4.60, Y=-5.8..19.5) — APOYADA EN MEDIANERA OESTE DE TORRE EDMON!
    # =========================================================================
    z_sr = terrain_z(-35.0, 8.0)
    add_box(bm_e, -57.8, -53.4, -3.5, 17.8, z_sr - 0.6, z_sr + 0.16, 24)
    for st_sr in range(4):
        add_box(bm_e, -56.4 + st_sr * 0.42, -53.4, 2.2, 12.2, z_sr + 0.16 + st_sr * 0.15, z_sr + 0.31 + st_sr * 0.15, 46)
    add_box(bm_e, -53.4, -19.5, -1.8, 16.2, z_sr - 0.6, z_sr + 8.4, 67)
    add_sloped_quad(bm_e, -54.0, -19.0, -2.5, 7.2, z_sr + 8.15, z_sr + 13.65, 0.28, 66)
    add_sloped_quad(bm_e, -54.0, -19.0,  7.2, 16.9, z_sr + 13.65, z_sr + 8.15, 0.28, 66)
    for gx_sr in (-53.4, -19.5):
        v0 = bm_e.verts.new((gx_sr, -1.8, z_sr + 8.35))
        v1 = bm_e.verts.new((gx_sr, 16.2, z_sr + 8.35))
        v2 = bm_e.verts.new((gx_sr,  7.2, z_sr + 13.55))
        f = bm_e.faces.new((v1, v0, v2) if gx_sr < -30.0 else (v0, v1, v2))
        f.material_index = 67
    # PIN #6 V128 (-14.02, 14.26): Removida la estructura trasera Norte (X=-19.5..-4.60, Y=-1.8..18.2) dejando un PATIO PARROQUIAL ABIERTO!
    # El ala Sur parroquial (Y=-11.2..-1.8) continua limpia hasta la medianera Oeste (X=-4.60) cerrando el patio por el Sur.
    add_box(bm_e, -40.5, -4.60, -11.2, -1.8, z_sr - 0.6, z_sr + 5.2, 67)
    add_sloped_quad(bm_e, -40.8, -4.60, -11.6, -1.8, z_sr + 5.05, z_sr + 6.85, 0.22, 66)
    # Tapa triangular de cierre Oeste del ala Sur parroquial (sin hueco bajo cubierta!)
    va_w = bm_e.verts.new((-40.5, -11.2, z_sr + 5.15))
    vb_w = bm_e.verts.new((-40.5,  -1.8, z_sr + 5.15))
    vc_w = bm_e.verts.new((-40.5,  -1.8, z_sr + 6.80))
    bm_e.faces.new((vb_w, va_w, vc_w)).material_index = 67
    # Patio parroquial abierto entre nave iglesia (X=-19.5) y medianera Torre Edmon (X=-4.60), Y=-1.8..17.6!
    add_box(bm_e, -19.50, -4.60, -1.80, 17.60, z_sr - 0.45, z_sr + 0.10, 24)    # solado patio parroquial
    add_box(bm_e, -18.80, -5.40,  9.50, 16.80, z_sr + 0.08, z_sr + 0.15, 20)    # cantero verde del patio
    add_box(bm_e, -19.50, -4.60, 17.40, 17.65, z_sr, z_sr + 2.15, 67)           # muro bajo cierre Norte patio
    add_oriented_bench(-15.5, 4.2, z_sr + 0.10, 1.0, 0.0, face_sgn=1.0)
    add_oriented_bench(-15.5, 8.2, z_sr + 0.10, 1.0, 0.0, face_sgn=-1.0)
    add_cyl_fast(bm_e, -14.8, 13.8, z_sr + 0.12, z_sr + 2.6, 0.14, 8, 31)        # arbolito ornamental en el patio
    add_organic_crown(bm_e, -14.8, 13.8, z_sr + 2.1, z_sr + 5.2, 2.05, 30)
    # Frente Oeste detallado (Calle Angel Acuna): pilastras, portico triple, doble porton madera, roseton, cruz y campanario!
    for py_pil in (-1.6, 1.8, 12.6, 16.0):
        add_box(bm_e, -53.85, -53.35, py_pil - 0.35, py_pil + 0.35, z_sr + 0.16, z_sr + 8.55, 0)
    add_box(bm_e, -53.95, -53.30, -2.0, 16.4, z_sr + 8.20, z_sr + 8.65, 0)
    add_box(bm_e, -55.3, -53.3, 2.2, 12.2, z_sr + 4.55, z_sr + 5.15, 0)
    add_sloped_quad(bm_e, -55.5, -53.3, 2.0, 7.2, z_sr + 5.10, z_sr + 6.55, 0.18, 66)
    add_sloped_quad(bm_e, -55.5, -53.3, 7.2, 12.4, z_sr + 6.55, z_sr + 5.10, 0.18, 66)
    for cy_pt in (2.6, 5.2, 9.2, 11.8):
        add_box(bm_e, -55.15, -54.55, cy_pt - 0.30, cy_pt + 0.30, z_sr + 0.72, z_sr + 4.60, 0)
    add_box(bm_e, -53.52, -53.34, 5.6, 8.8, z_sr + 0.72, z_sr + 3.95, 9)
    add_box(bm_e, -53.56, -53.34, 7.15, 7.25, z_sr + 0.72, z_sr + 3.95, 3)
    add_box(bm_e, -53.50, -53.34, 3.1, 4.7, z_sr + 0.72, z_sr + 3.25, 9)
    add_box(bm_e, -53.50, -53.34, 9.7, 11.3, z_sr + 0.72, z_sr + 3.25, 9)
    for kr in range(12):
        ang = kr * (2.0 * math.pi / 12.0)
        ry_p = 7.2 + math.cos(ang) * 1.45
        rz_p = z_sr + 9.9 + math.sin(ang) * 1.45
        add_box(bm_e, -53.68, -53.32, ry_p - 0.22, ry_p + 0.22, rz_p - 0.22, rz_p + 0.22, 0)
    add_box(bm_e, -53.58, -53.36, 5.95, 8.45, z_sr + 8.70, z_sr + 11.10, 64)
    add_box(bm_e, -53.62, -53.38, 7.08, 7.32, z_sr + 13.55, z_sr + 16.30, 0)
    add_box(bm_e, -53.62, -53.38, 6.25, 8.15, z_sr + 15.15, z_sr + 15.38, 0)
    # Torre Campanario lateral (esquina SO) con cuerpo de campanas, aguja verde piramidal y cruz!
    add_box(bm_e, -54.0, -49.8, -5.6, -1.4, z_sr - 0.6, z_sr + 13.5, 67)
    add_box(bm_e, -54.2, -49.6, -5.8, -1.2, z_sr + 13.3, z_sr + 13.8, 0)
    for cx_cp in (-53.9, -50.5):
        for cy_cp in (-5.5, -2.1):
            add_box(bm_e, cx_cp, cx_cp + 0.60, cy_cp, cy_cp + 0.60, z_sr + 13.8, z_sr + 17.2, 67)
    add_box(bm_e, -54.2, -49.6, -5.8, -1.2, z_sr + 17.1, z_sr + 17.6, 0)
    add_cyl_fast(bm_e, -51.9, -3.5, z_sr + 14.8, z_sr + 15.8, 0.52, 10, 59)
    add_frustum_rect(bm_e, -51.9, -3.5, 4.4, 4.4, 0.16, 0.16, z_sr + 17.6, z_sr + 21.2, 66)
    add_box(bm_e, -52.0, -51.8, -3.6, -3.4, z_sr + 21.1, z_sr + 23.0, 59)
    add_box(bm_e, -52.5, -51.3, -3.6, -3.4, z_sr + 22.1, z_sr + 22.3, 59)
    for wx_sr in (-48.5, -43.0, -37.5, -32.0, -26.5):
        add_box(bm_e, wx_sr - 0.85, wx_sr + 0.85, 16.12, 16.32, z_sr + 2.8, z_sr + 6.6, 64)
        add_box(bm_e, wx_sr - 0.95, wx_sr + 0.95, 16.16, 16.36, z_sr + 6.5, z_sr + 6.8, 0)
        add_box(bm_e, wx_sr - 0.85, wx_sr + 0.85, -1.92, -1.72, z_sr + 5.6, z_sr + 7.6, 64)

    # EDIFICIO LINDERO SUR (3 plantas = 10.15 m, X=9.39..38.50 exacto croquis, medianera ciega a tope en Y=0.00!)
    z_ls = -1.35
    add_box(bm_e, 9.39, 38.50, -9.60, 0.00, z_ls - 0.8, 10.15, 29)
    add_box(bm_e, 9.39, 38.50, -9.65, 0.02, 10.15, 10.55, 0)
    for z_f_ls in (0.00, 3.25, 6.65):
        if z_f_ls > 0.5:
            add_box(bm_e, 38.48, 39.45, -9.45, -0.35, z_f_ls - 0.14, z_f_ls + 0.08, 0)
            add_box(bm_e, 39.38, 39.45, -9.45, -0.35, z_f_ls + 0.08, z_f_ls + 1.05, 3)
            for wy0, wy1 in [(-8.6, -5.8), (-4.4, -1.4)]:
                add_box(bm_e, 38.46, 38.56, wy0, wy1, z_f_ls + 0.10, z_f_ls + 2.35, 5)
                add_box(bm_e, 38.48, 38.58, wy0, wy1, z_f_ls + 2.30, z_f_ls + 2.38, 3)
        else:
            add_box(bm_e, 38.46, 38.58, -8.40, -5.10, z_ls + 0.10, 2.55, 36)
            add_box(bm_e, 38.46, 38.58, -4.10, -1.10, z_ls + 0.10, 2.55, 5)
    # 2E. VEGETACION ABUNDANTE EN TODA LA BARRANCA (PINES #10..#24 CUBIERTOS 100%) + SOLO 3 ARBOLES EN AREA VERDE ESTE!
    rng = random.Random(20261218)
    def add_tree(tx, ty, rc=3.2, ht=9.5, foliage_mat=None):
        tz_g = terrain_z(tx, ty)
        if tz_g < -16.6:
            return
        fm = foliage_mat if foliage_mat is not None else (47 if rng.random() < 0.42 else 30)
        add_box(bm_e, tx - 0.22, tx + 0.22, ty - 0.22, ty + 0.22, tz_g - 0.5, tz_g + ht * 0.46, 31)
        z0c, z1c, z2c, z3c = tz_g + ht * 0.40, tz_g + ht * 0.58, tz_g + ht * 0.80, tz_g + ht * 0.98
        r1, r2 = rc, rc * 0.72
        vb = bm_e.verts.new((tx, ty, z0c))
        vt = bm_e.verts.new((tx, ty, z3c))
        ring1 = [bm_e.verts.new((tx + math.cos(k * math.pi / 4.0) * r1, ty + math.sin(k * math.pi / 4.0) * r1, z1c)) for k in range(8)]
        ring2 = [bm_e.verts.new((tx + math.cos((k + 0.5) * math.pi / 4.0) * r2, ty + math.sin((k + 0.5) * math.pi / 4.0) * r2, z2c)) for k in range(8)]
        for k in range(8):
            kn = (k + 1) % 8
            for fv in ((vb, ring1[kn], ring1[k]), (ring1[k], ring1[kn], ring2[k]), (ring1[kn], ring2[kn], ring2[k]), (vt, ring2[k], ring2[kn])):
                f = bm_e.faces.new(fv)
                f.material_index = fm

    def tree_allowed(tx, ty):
        d = signed_dist_land(tx, ty)
        if d <= 41.5:
            return False
        if (-8.0 < tx < 64.0 and -12.0 < ty < 36.5) or (35.5 < tx < 52.5 and -110.0 < ty < 71.0):
            return False  # PIN #1 V133: Calle Roque Gonzalez y corredor escalera de barranca 100% libres de arboles!
        if -58.5 < tx < -10.0 and -14.0 < ty < 22.0:
            return False
        if 42.0 < tx < 128.0 and -186.0 < ty < -46.0:
            return False  # Parque Paraguayo usa arboleda ornamental curada entre senderos y plazoletas (PIN #3)!
        if 42.0 < tx < 110.0 and -330.0 < ty < -184.0:
            return False
        if math.hypot(tx - 89.8, ty - (-124.3)) < 11.5:
            return False
        if 127.5 < tx < 145.5 and -260.0 < ty < -85.0:
            return False
        if 35.0 < tx < 120.0 and -86.0 < ty < -68.0:
            return False
        # PIN #2 CANONICO: Exclusion TOTAL e inviolable de cualquier arbol o vegetacion sobre el hemiciclo y perimetro (+12 m)!
        if anfi_data["bowl_poly"] and point_in_poly(tx, ty, anfi_data["bowl_poly"]):
            return False
        if 45.0 <= tx <= 146.0 and -52.0 <= ty <= 44.0:
            return False
        if math.hypot(tx - 95.0, ty - 0.0) < 56.0:
            return False
        if anfi_stage_c and math.hypot(tx - anfi_stage_c[0], ty - anfi_stage_c[1]) < 56.0:
            return False
        return True

    add_tree(34.78, 4.59, rc=3.8, ht=12.0, foliage_mat=30)
    add_tree(28.5, -12.5, rc=2.8, ht=8.5, foliage_mat=30)
    add_tree(27.0, -18.0, rc=2.6, ht=7.8, foliage_mat=47)

    # PIN #2/#3 V134: 3 arboles desplazados junto al costado exterior del hemiciclo del Anfiteatro (sin invadir gradas ni calle!)
    for tx, ty, rc, ht in [(64.5, -13.5, 3.2, 10.2), (56.8, 7.2, 2.9, 9.6), (54.8, 24.5, 3.0, 9.8)]:
        add_tree(tx, ty, rc=rc, ht=ht, foliage_mat=30)

    # Arboleda ornamental equilibrada en los canteros verdes del Parque Republica del Paraguay (PIN #3, sin tapar veredas ni plazas!)
    for tx, ty, rc, ht in [
        (54.0, -96.0, 3.8, 11.5), (65.0, -96.0, 4.1, 12.5), (104.0, -94.0, 3.9, 11.8),
        (52.0, -122.0, 4.2, 12.5), (66.0, -126.0, 3.7, 11.0), (114.0, -118.0, 4.0, 12.0),
        (52.0, -166.0, 4.0, 12.0), (96.0, -148.0, 4.3, 13.0), (114.0, -150.0, 3.9, 11.5),
        (96.0, -172.0, 4.1, 12.2), (114.0, -172.0, 4.2, 12.5), (68.0, -60.0, 3.9, 11.5),
        (96.0, -60.0, 4.0, 12.0), (54.0, -64.0, 3.8, 11.2), (108.0, -66.0, 3.8, 11.5),
    ]:
        add_tree(tx, ty, rc=rc, ht=ht, foliage_mat=30 if (int(tx) % 2 == 0) else 47)

    # PIN #1 V133: Arboleda flanqueando externamente la escalera de barranca (despejada >=5.5 m del eje de escalones y descansos!)
    for tx, ty, rc, ht in [
        (35.5, 39.0, 3.6, 11.0), (54.5, 39.0, 3.8, 11.5), (37.0, 46.0, 3.5, 10.8),
        (55.5, 47.0, 4.0, 12.0), (33.0, 52.5, 3.8, 11.5), (53.5, 54.0, 3.8, 11.5),
        (33.0, 60.0, 3.8, 11.2), (51.5, 62.0, 3.7, 11.0), (28.5, 43.5, 4.0, 12.0),
    ]:
        add_tree(tx, ty, rc=rc, ht=ht)
    # V135: la escalera queda DISIMULADA entre arboles y vegetacion (copas que la sobrevuelan + cinturon de arbustos y helechos)
    st_rng = random.Random(4242)
    for (p0_, p1_, _z) in [((44.8, 35.2), (48.2, 44.8), 0), ((48.2, 47.0), (41.2, 56.4), 0), ((41.2, 58.6), (43.7, 68.0), 0)]:
        dx_, dy_ = p1_[0] - p0_[0], p1_[1] - p0_[1]
        L_ = math.hypot(dx_, dy_)
        nx_, ny_ = -dy_ / L_, dx_ / L_
        n_t = int(L_ / 3.4) + 1
        for kt in range(n_t):
            t_ = (kt + st_rng.uniform(0.1, 0.9)) / n_t
            for sg_ in (-1, 1):
                off_ = sg_ * st_rng.uniform(2.9, 4.6)
                tx_, ty_ = p0_[0] + dx_ * t_ + nx_ * off_, p0_[1] + dy_ * t_ + ny_ * off_
                add_tree(tx_, ty_, rc=st_rng.uniform(3.0, 3.8), ht=st_rng.uniform(8.5, 11.0))
        n_s = int(L_ / 0.9)
        for ks in range(n_s):
            t_ = ks / n_s
            for sg_ in (-1, 1):
                off_ = sg_ * st_rng.uniform(1.75, 2.9)
                sx_, sy_ = p0_[0] + dx_ * t_ + nx_ * off_, p0_[1] + dy_ * t_ + ny_ * off_
                zt_ = terrain_z(sx_, sy_)
                hh_ = st_rng.uniform(0.9, 2.3)
                add_cyl_fast(bm_e, sx_, sy_, zt_ - 0.30, zt_ + hh_, st_rng.uniform(0.55, 1.1), 7, 47 if st_rng.random() < 0.6 else 30)

    # Barranca Norte directa detras de Paseo Rocha (X=-44..34, Y=36.5..68)
    for _ in range(55):
        tx, ty = rng.uniform(-44.0, 34.0), rng.uniform(36.5, 68.0)
        if tree_allowed(tx, ty):
            add_tree(tx, ty, rc=rng.uniform(3.2, 5.2), ht=rng.uniform(9.0, 15.0))

    # PINES #10..#24: NUCLEOS DE ARBOLEDA Y VEGETACION SUBTROPICAL ABUNDANTE EN LOS 15 SECTORES MARCADOS!
    veg_pin_clusters = [
        ( 79.4,   36.2, 22.0, 20),  # PIN #10 (NE barranca)
        (138.1,  -12.2, 22.0, 22),  # PIN #11 (Este barranca)
        (151.2,  -56.7, 22.0, 24),  # PIN #12 (SE barranca)
        (127.1,  -64.2, 20.0, 20),  # PIN #13 (SE barranca alta)
        (151.2,  -38.7, 20.0, 22),  # PIN #14 (SE barranca)
        (219.6, -172.1, 28.0, 28),  # PIN #15 (SE barranca media)
        (284.9, -229.7, 28.0, 28),  # PIN #16 (SE barranca sur)
        (264.5, -232.8, 26.0, 26),  # PIN #17 (SE barranca sur)
        (190.6, -212.9, 26.0, 26),  # PIN #18 (borde parque SE)
        (223.2, -199.6, 26.0, 26),  # PIN #19 (SE barranca)
        (317.1, -273.3, 30.0, 30),  # PIN #20 (extremo SE barranca)
        (326.5, -306.3, 30.0, 30),  # PIN #21 (extremo SE barranca)
        (282.0, -289.5, 28.0, 28),  # PIN #22 (borde alto extremo SE)
        (-200.9, 110.5, 36.0, 36),  # PIN #23 (extremo NW barranca)
        ( -48.5,  86.8, 32.0, 34),  # PIN #24 (NW barranca)
        (-312.0, 110.0, 38.0, 36),  # PIN #9 V127 (barranca Costanera Oeste / Bajada Vieja / Villa Sarita)
        (-425.0, 108.0, 42.0, 38),  # PIN #9 V127 (barranca Costanera Oeste / Av. Roque Perez)
    ]
    for cx, cy, rad, cnt in veg_pin_clusters:
        placed_c = 0
        for _ in range(cnt * 4):
            if placed_c >= cnt:
                break
            ang = rng.uniform(0.0, 2.0 * math.pi)
            rr = rad * math.sqrt(rng.random())
            tx, ty = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
            if tree_allowed(tx, ty):
                is_bush = (rng.random() < 0.28)
                rc = rng.uniform(2.2, 3.8) if is_bush else rng.uniform(3.4, 5.6)
                ht = rng.uniform(4.2, 6.8) if is_bush else rng.uniform(9.5, 15.5)
                add_tree(tx, ty, rc=rc, ht=ht)
                placed_c += 1

    # Cinturon forestal continuo uniendo TODA la barranca desde extremo Oeste (X=-505, PIN #9) hasta extremo SE (X=+365, Y=-335)!
    belt_placed = 0
    for _ in range(2400):
        if belt_placed >= 285:
            break
        tx, ty = rng.uniform(-505.0, 365.0), rng.uniform(-335.0, 155.0)
        d = signed_dist_land(tx, ty)
        if 42.0 < d < 96.0 and tree_allowed(tx, ty):
            add_tree(tx, ty, rc=rng.uniform(3.2, 5.4), ht=rng.uniform(8.5, 15.0))
            belt_placed += 1

    anfi_bowl = anfi_data["bowl_poly"]
    for tr in osm_raw.get("park_vegetation_and_pois", {}).get("trees", [])[:360]:
        if isinstance(tr, dict) and "lat" in tr and "lon" in tr:
            tx, ty = ll2xy(float(tr["lon"]), float(tr["lat"]))
            if -505 <= tx <= 300 and -310 <= ty <= 220:
                if not tree_allowed(tx, ty):
                    continue
                add_tree(tx, ty, rc=rng.uniform(2.6, 4.4), ht=rng.uniform(7.5, 13.0))

    finish_and_export("SM_Entorno_Superior_V134", bm_e, mats, col_all, "v112_entorno_superior.glb")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # 6 Fast Workbench QA renders verifying ALL V129 PINS + 7-PDF Architectural Harmonization!
    torre_obj = bpy.data.objects.get("SM_Torre_Edmon_Integral_V134")
    z_p10 = npt["P10"]

    def make_slice_obj(name, z_lo, z_hi):
        bm_s = bmesh.new()
        bm_s.from_mesh(torre_obj.data)
        bmesh.ops.bisect_plane(bm_s, geom=bm_s.verts[:] + bm_s.edges[:] + bm_s.faces[:], plane_co=(0, 0, z_hi), plane_no=(0, 0, 1), clear_outer=True)
        bmesh.ops.bisect_plane(bm_s, geom=bm_s.verts[:] + bm_s.edges[:] + bm_s.faces[:], plane_co=(0, 0, z_lo), plane_no=(0, 0, -1), clear_outer=True)
        me_s = bpy.data.meshes.new(name)
        bm_s.to_mesh(me_s)
        bm_s.free()
        for m in torre_obj.data.materials:
            me_s.materials.append(m)
        ob_s = bpy.data.objects.new(name, me_s)
        col_all.objects.link(ob_s)
        ob_s.hide_render = True
        return ob_s

    obj_qa_ss = make_slice_obj("QA_SS_Slice", npt["SS"] - 0.30, npt["PB"] - 0.45)
    obj_qa_pb = make_slice_obj("QA_PB_Slice", -0.35, 2.38)
    obj_qa_ep = make_slice_obj("QA_EP_Slice", npt["EP"] - 0.35, npt["P1"] - 0.45)
    obj_qa_p10 = make_slice_obj("QA_P10_Slice", z_p10 - 0.42, z_p10 + 2.25)

    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    def snap(name, loc, target, lens=24.0, slice_obj=None):
        torre_obj.hide_render = (slice_obj is not None)
        obj_qa_ss.hide_render = (slice_obj is not obj_qa_ss)
        obj_qa_pb.hide_render = (slice_obj is not obj_qa_pb)
        obj_qa_ep.hide_render = (slice_obj is not obj_qa_ep)
        obj_qa_p10.hide_render = (slice_obj is not obj_qa_p10)
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_end = 16000.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(co)
        scene.camera = co
        outp = QA_DIR / f"qa_v134_{name}.png"
        scene.render.filepath = str(outp)
        bpy.ops.render.render(write_still=True)
        print(f"[V134_QA] Rendered {outp.name}")

    # 1) PIN #1/#2/#3 (Frente Este desde X=44): Portico atrasado X=35.25 + escaleras degrade adelante + marco relieve 4 panos Hall!
    snap("01_frente_continuo_portico_414_degrade_vereda", (47.5, 12.0, 2.6), (34.0, 10.8, 1.6), lens=22.0)
    # 2) Planta corte PB: Hall Y=7.90..14.06, vidrio X=25.43, carriles Norte Y=14.8..20.8, 17 cocheras exactas!
    snap("02_pb_corte_hall_y_cocheras_v130", (16.5, 6.5, 42.0), (16.5, 6.6, 0.5), lens=26.0, slice_obj=obj_qa_pb)
    # 3) Planta corte EP: Vacio doble altura 11.95..25.52, palier Asc B, GYM EP sin colision rampa Sur, 16 cocheras!
    snap("03_ep_corte_vacio_palier_ascB_gym_v130", (16.5, 6.5, 42.0), (16.5, 6.6, 3.0), lens=26.0, slice_obj=obj_qa_ep)
    # 4) Planta corte SS: Tanques, GE, Bauleras, Cabina Trafo y 22 cocheras exactas!
    snap("04_ss_corte_locales_y_trafo_v130", (16.5, 6.5, 42.0), (16.5, 6.6, -2.2), lens=26.0, slice_obj=obj_qa_ss)
    # 5) Planta corte P10: Balcon Tecnico Sur restaurado, cocina lineal + HE, vestidor y Dorm 3 corregidos!
    snap("05_p10_corte_planta_tipo_v130", (14.5, 8.6, 62.0), (14.5, 8.6, z_p10 + 0.5), lens=28.0, slice_obj=obj_qa_p10)
    # 6) PIN #1/#2/#3 (Calle Roque Gonzalez + Muro y arboles adosados al hemiciclo + escalera barranca)
    snap("06_pin1_2_3_calle_muro_hemiciclo", (45.2, -26.0, 14.0), (54.0, 8.0, -1.0), lens=24.0)
    # 7) PIN #4 (Lancha recreativa con motor fuera de borda y deck frontal en proa sobre Rio Parana)
    snap("07_pin4_lancha_recreativa_closeup", (35.5, 124.5, -14.2), (27.912, 131.7, -17.1), lens=35.0)
    # 8) PIN #4 Vista contextual: Lancha en el Rio Parana con Costanera y Torre Edmon de fondo!
    snap("08_pin4_lancha_con_torre_edmon", (34.5, 142.0, -12.5), (22.0, 65.0, 2.0), lens=24.0)

if __name__ == "__main__":
    main()
