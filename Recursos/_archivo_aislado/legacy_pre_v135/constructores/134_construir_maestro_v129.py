#!/usr/bin/env python3
"""
134_construir_maestro_v129.py — Modelo Maestro Integral Torre Edmon V129 (Blender 4.2)
--------------------------------------------------------------------------------------
Curado integral de los 3 Pines V129 + Armonizacion forense contra los 7 Planos y Cortes Canonicos V109:
  - PIN #1 (28.80, 8.62, PB): Removido 100% el falso panel vidriado duplicado en X=28.80 dejando libre el portico cubierto real de 2.17 m hasta el verdadero frente vidriado en X=26.74 (2-NIVEL + 11-CORTE 2).
  - PIN #2 (25.72, 8.74, PB) y PIN #3 (25.52, 15.49, PB): Removidos ambos macetones sobrantes del vestibulo PB.
  - ARMONIZACION 3-NIVEL ENTREPISO + 10-CORTE 1 + 11-CORTE 2:
    * Recortado el hueco real de la rampa vehicular Sur en la losa EP (X=12.00..28.91, Y=0.30..3.45 -> cero losa atravesando la rampa!).
    * Restaurada la losa real de Entrepiso NP +2.80 en el sector SE (X=19.83..28.91, Y=3.55..7.90, Salon/GYM EP) con ventanal EP limpio y baranda balconeando al vacio doble altura (5.16 m libre) sin solapes.
  - ARMONIZACION 2-NIVEL PLANTA BAJA + 1-NIVEL SUBSUELO:
    * Puerta Hall -> Corredor Servicio movida a posicion exacta de croquis (X=17.70..18.90, Y=7.89 junto a ascensor_a); muros perimetrales recortados sin invadir el portico (X<=26.74) ni solapar ascensor_a ni rampa SS.
    * Filtradas lineas de cocheras PB invasoras dentro del Hall; agregados locales tecnicos reales de Subsuelo -2.80 (Tanques Bombeo, Grupo Electrogeno, Bauleras SS, Palier 20m2).
  - ARMONIZACION 12-CORTE X NUCLEO + PLANTA TIPO SIN PISO:
    * Escalera presurizada prolongada continuamente desde P13 (+42.44) -> descanso (+45.50) -> Terraza (+47.01) -> Sala de Maquinas (+50.13) con puerta cortafuego en P14.
    * Divisores de servicio P1-P13 ajustados a Y=6.74..7.89 (cero solape con nucleos), condensadoras AA Sur centradas en X=13.12..14.68 (cero solape con escalera) y boton LED + indicador superior en ascensores de pisos tipo.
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
GEOM_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V109.json"
MUROS_GJ = MAESTRO / r"canon\muros_v110_espesor_real.geojson"
PUERTAS_GJ = MAESTRO / r"canon\puertas_v111_snapped.geojson"
ANCHOR_JSON = MAESTRO / r"canon\osm_anchor_v111.json"
COCHERAS_GJ = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\A_INTERIORES\SS_PB_EP_BASAMENTO\cocheras_y_recintos_SS_PB_EP.geojson")
OSM_WGS84 = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\B_ENTORNO\B5_osm_entorno_wgs84.geojson")
OSM_RAW = ROOT / r"_ground\relevamiento_v100\osm_topografia_450m.json"
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_integral_v129.blend"

ASSETS.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

LAT0, LON0 = -27.35351, -55.8940528
# Coordenada exacta provista por el usuario (27°21'11.4"S 55°53'38.2"W) para hitos macro georreferenciados (Puente, Encarnacion, Isla del Medio):
U_LAT0 = -(27.0 + 21.0 / 60.0 + 11.4 / 3600.0)   # -27.3531667
U_LON0 = -(55.0 + 53.0 / 60.0 + 38.2 / 3600.0)   # -55.8939444
M_LAT, M_LON = 110809.1068, 98942.6354
AZ_RAD = math.radians(6.85)
ANCHOR = json.loads(ANCHOR_JSON.read_text(encoding="utf-8"))
DX_ANC, DY_ANC = float(ANCHOR["dx_anchor_m"]), float(ANCHOR["dy_anchor_m"])

ANFI_DX = 4.0
ANFI_DY = -6.0


def ll2xy(lon: float, lat: float) -> tuple[float, float]:
    dE = (lon - LON0) * M_LON
    dN = (lat - LAT0) * M_LAT
    u = dE * math.cos(AZ_RAD) - dN * math.sin(AZ_RAD)
    v = dE * math.sin(AZ_RAD) + dN * math.cos(AZ_RAD)
    return 14.455 + u + DX_ANC, 8.65 + v + DY_ANC


def ll2xy_macro(lon: float, lat: float) -> tuple[float, float]:
    """Proyeccion geodesica exacta desde 27°21'11.4"S 55°53'38.2"W para hitos distantes (Puente, Encarnacion, Isla del Medio)."""
    dE = (lon - U_LON0) * M_LON
    dN = (lat - U_LAT0) * M_LAT
    u = dE * math.cos(AZ_RAD) - dN * math.sin(AZ_RAD)
    v = dE * math.sin(AZ_RAD) + dN * math.cos(AZ_RAD)
    return 14.455 + u, 8.65 + v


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

    # FRENTE DEL ANFITEATRO AL NIVEL DE LA CALLE BEATO ROQUE GONZALEZ CON SUS MURITOS Y PORTON (streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg)!
    # Explanada superior Oeste de grava/hormigon (X=44.4..58.0, Y=-12.0..18.0) + muritos bajos ocre + porton metalico abierto + muro piedra mora Sur!
    z_st_w = -1.25
    add_box(bm_e, 44.3, 57.5, -8.5, 16.5, z_st_w - 0.60, z_st_w + 0.05, 25)           # explanada superior acceso Oeste
    # Muritos bajos ocre/revoque al nivel de la calle (X=44.3..44.7) flanqueando porton de rejas (Y=0.5..8.5)
    add_box(bm_e, 44.35, 44.75, -14.0, 0.5, z_st_w, z_st_w + 1.55, 40)                # murito ocre Sur calle
    add_box(bm_e, 44.30, 44.80, -14.0, 0.5, z_st_w + 1.55, z_st_w + 1.70, 29)         # coronamiento ladrillo murito Sur
    add_box(bm_e, 44.35, 44.75, 8.5, 22.0, z_st_w - 0.35, z_st_w + 1.45, 40)          # murito ocre Norte calle
    add_box(bm_e, 44.30, 44.80, 8.5, 22.0, z_st_w + 1.45, z_st_w + 1.60, 29)          # coronamiento ladrillo murito Norte
    # Pilares del porton de acceso Oeste + hojas abiertas de reja metalica + farola callejera
    for py_gp in (0.5, 8.5):
        add_box(bm_e, 44.22, 44.88, py_gp - 0.28, py_gp + 0.28, z_st_w, z_st_w + 2.05, 40)
    for kb_g in range(8):
        add_box(bm_e, 44.50, 44.58, 0.8 + kb_g * 0.34, 0.86 + kb_g * 0.34, z_st_w + 0.08, z_st_w + 1.75, 34)
        add_box(bm_e, 44.50, 44.58, 5.7 + kb_g * 0.34, 5.76 + kb_g * 0.34, z_st_w + 0.08, z_st_w + 1.75, 34)
    add_box(bm_e, 44.48, 44.60, 0.7, 3.4, z_st_w + 1.70, z_st_w + 1.78, 34)
    add_box(bm_e, 44.48, 44.60, 5.6, 8.3, z_st_w + 1.70, z_st_w + 1.78, 34)
    # Muro de contencion de piedra mora/basalto con hiladas de ladrillo (lado Sur-Oeste de la explanada, foto real StreetView!)
    add_box(bm_e, 44.4, 58.0, -14.2, -13.5, z_st_w - 0.5, z_st_w + 2.05, 60)          # muro piedra mora basalto
    add_box(bm_e, 44.4, 58.0, -14.25, -13.45, z_st_w + 2.05, z_st_w + 2.38, 29)       # coronamiento hiladas ladrillo
    add_cyl_fast(bm_e, 45.8, 12.2, z_st_w, z_st_w + 6.4, 0.09, 8, 34)                 # columna luminaria explanada Oeste
    add_box(bm_e, 45.8, 47.2, 12.1, 12.3, z_st_w + 6.25, z_st_w + 6.40, 68)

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


def main():
    data = json.loads(GEOM_JSON.read_text(encoding="utf-8"))
    npt, env, cols_ha, cores = data["niveles_npt"], data["tower_envelope"], data["columns_ha_planta_tipo"], data["vertical_cores_plumb"]
    balcon, btec, tz = data["balcon_v109"], data["balcon_tecnico_sur"], data["terraza_p14_v109"]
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
    col_all = bpy.data.collections.new("TorreEdmon_V117")
    scene.collection.children.link(col_all)

    mats = [
        make_mat("M_IvoryPlaster", "#EDE6DB", 0.0, 0.72),          # 0
        make_mat("M_ConcreteHA", "#B8B5AE", 0.0, 0.78),            # 1
        make_mat("M_OakCeiling", "#A98F71", 0.0, 0.56),            # 2
        make_mat("M_AluarA40Black", "#1D2024", 0.65, 0.34),        # 3
        make_mat("M_GlassRail", "#CCE6F0", 0.0, 0.06, alpha=0.22), # 4
        make_mat("M_WindowGlass", "#8BA9BA", 0.1, 0.08, alpha=0.40), # 5
        make_mat("M_InteriorFloor", "#C8B397", 0.0, 0.52),         # 6
        make_mat("M_InteriorWall", "#F5F2EC", 0.0, 0.80),          # 7
        make_mat("M_CounterStone", "#D6D1C7", 0.0, 0.36),          # 8
        make_mat("M_WoodDoor", "#8B6A4C", 0.0, 0.48),              # 9
        make_mat("M_SteelAppliance", "#AEB4BA", 0.82, 0.28),       # 10
        make_mat("M_GrillHearth", "#2E2B29", 0.0, 0.88),           # 11
        make_mat("M_PoolDeck", "#DFD7C8", 0.0, 0.66),              # 12
        make_mat("M_PoolWater", "#278CA6", 0.0, 0.06, alpha=0.78), # 13
        make_mat("M_PoolTile", "#1A5F78", 0.0, 0.30),              # 14
        make_mat("M_GymRubber", "#2A2D31", 0.0, 0.88),             # 15
        make_mat("M_GymFrame", "#1F2227", 0.78, 0.32),             # 16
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
        make_mat("M_ChampagneAlum", "#C8BCA8", 0.75, 0.32),        # 65: carpinteria champagne hall doble altura
        make_mat("M_SanRoqueGreenRoof", "#2B6A45", 0.15, 0.56),    # 66: techo verde canonico Parroquia San Roque (Candado #7)
        make_mat("M_CivicCream", "#EAE2D3", 0.0, 0.68),            # 67: mamposteria clara Palacio Legislativo / Museo Cambas / San Roque
        make_mat("M_ParkLampWarm", "#FFE9B8", 0.0, 0.18),          # 68: cabezal luminico calido farolas Parque Paraguayo
    ]

    # =========================================================================
    # GLB 1: TORRE EDMON INTEGRAL V126 (PIN #2 ALERO PORTICO, PIN #3-5 HALL PB, PIN #6 PLOMADA Y PUERTAS EXACTAS ASCENSORES!)
    # =========================================================================
    bm_t = bmesh.new()

    # 1A. BASAMENTO EN "L" + RECORTE REAL COMPLETO DE DOBLE ALTURA EN LOSA EP (13.57 x 5.98 m segun 3-NIVEL + 2,80 ENTREPISO.pdf)!
    for z_fl, th in [(npt["SS"], 0.35), (npt["PB"], 0.30)]:
        add_box(bm_t, -11.50, 28.91, 0.00, 17.30, z_fl - th, z_fl, 1)
        add_box(bm_t, -11.50, 2.46, -8.22, 0.00, z_fl - th, z_fl, 1)
    # Losa EP (+2.80 m) ARMONIZADA 100% A 3-NIVEL + 2,80 ENTREPISO Y 10-CORTE 1:
    # - Sector Oeste cocheras EP (X=-11.50..9.92, Y=0.00..17.30) + ala Sur-Oeste (-11.50..2.46, -8.22..0.00)
    # - Recortado el hueco real de la rampa vehicular Sur (X=12.00..28.91, Y=0.30..3.45 -> CERO LOSA ATRAVESANDO LA RAMPA!)
    # - Restaurada la losa real EP en franja Sur/SE (Y=3.45..7.90, X=9.92..28.91 -> Corredor Servicio + Salon/GYM EP 6.74x5.60 m!)
    # - Vacio REAL de doble altura sobre el Gran Hall (X=9.92..26.74, Y=7.90..16.45, altura libre 5.16 m segun 10-CORTE 1!)
    add_box(bm_t, -11.50,  9.92,  0.00, 17.30, npt["EP"] - 0.25, npt["EP"], 1)   # sector Oeste cocheras EP
    add_box(bm_t, -11.50,  2.46, -8.22,  0.00, npt["EP"] - 0.25, npt["EP"], 1)   # ala Sur-Oeste EP
    add_box(bm_t,   9.92, 12.05,  0.00,  3.45, npt["EP"] - 0.25, npt["EP"], 1)   # desembarco Oeste rampa Sur en EP
    add_box(bm_t,   9.92, 28.91,  3.45,  7.90, npt["EP"] - 0.25, npt["EP"], 1)   # losa real EP (servicio + Salon/GYM SE, sin tapar rampa!)
    add_box(bm_t,  19.83, 28.86,  3.60,  7.86, npt["EP"], npt["EP"] + 0.04, 12)  # piso porcelanato Salon/GYM EP (3-NIVEL!)
    add_box(bm_t,   9.92, 16.80, 16.45, 17.30, npt["EP"] - 0.25, npt["EP"], 1)   # borde Norte perimetral EP (sin solapar muro Hall!)
    # Baranda vidriada interior de seguridad en EP balconeando al vacio doble altura del Gran Hall (Y=7.89, saltando ascensor_a!)
    add_box(bm_t,  9.95, 18.95, 7.86, 7.92, npt["EP"], npt["EP"] + 1.08, 4)
    add_box(bm_t,  9.95, 18.95, 7.84, 7.94, npt["EP"] + 1.05, npt["EP"] + 1.10, 65)
    add_box(bm_t, 21.18, 26.70, 7.86, 7.92, npt["EP"], npt["EP"] + 1.08, 4)
    add_box(bm_t, 21.18, 26.70, 7.84, 7.94, npt["EP"] + 1.05, npt["EP"] + 1.10, 65)
    # Baranda de borde de seguridad sobre el hueco de la rampa Sur en EP (Y=3.45..3.52)
    add_box(bm_t, 12.05, 28.60, 3.44, 3.56, npt["EP"], npt["EP"] + 1.05, 0)

    add_box(bm_t, -11.50, 0.15, -8.22, 17.30, npt["P1"] - 0.34, npt["P1"], 0)
    add_box(bm_t, 0.00, 2.46, -8.22, 0.15, npt["P1"] - 0.34, npt["P1"], 0)
    add_box(bm_t, -11.50, -11.20, -8.22, 17.30, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, -11.50, 2.46, -8.22, -7.92, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, -11.50, 0.15, 17.00, 17.30, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, 2.16, 2.46, -8.22, 0.15, npt["P1"], npt["P1"] + 0.90, 0)

    # PIN #5 V128 (-5.96, 6.57, Z=5.72, P1): AREA VERDE EN CUBIERTA OESTE DEL BASAMENTO + MACETAS EN VERTICES CON ARBOLITOS ORNAMENTALES!
    z_p1g = npt["P1"]
    add_box(bm_t, -11.18, -0.05, -7.90, 16.98, z_p1g, z_p1g + 0.04, 24)    # borde perimetral piedra/gravilla
    add_box(bm_t, -0.05, 2.16, -7.90, -0.05, z_p1g, z_p1g + 0.04, 24)
    add_box(bm_t, -10.55, -0.55, -7.25, 16.35, z_p1g + 0.03, z_p1g + 0.09, 20)  # gran manto verde cesped P1 Oeste
    add_box(bm_t, -0.55, 1.65, -7.25, -0.45, z_p1g + 0.03, z_p1g + 0.09, 20)    # continuidad verde ala Sur-Oeste
    # Macetas arquitectonicas cuadradas en los vertices + intermedios de borde con arbolitos ornamentales (sin tapar ventanas P1!)
    p1_planter_trees = [
        (-10.15, 15.95, 2.95, 1.15, 30),  # vertice NO
        (-10.15, -6.85, 3.05, 1.20, 47),  # vertice SO
        ( -1.05, 15.95, 2.75, 1.05, 30),  # vertice NE (junto esquina torre)
        (  1.25, -6.85, 2.80, 1.10, 47),  # vertice SE (ala Sur-Oeste)
        (-10.15,  4.55, 2.85, 1.12, 47),  # intermedio Oeste
        ( -4.60, -6.85, 2.70, 1.05, 30),  # intermedio Sur
    ]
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

    for ptx, pty, h_tr, r_cr, f_mat in p1_planter_trees:
        add_box(bm_t, ptx - 0.58, ptx + 0.58, pty - 0.58, pty + 0.58, z_p1g + 0.04, z_p1g + 0.68, 58)  # maceton piedra arena
        add_box(bm_t, ptx - 0.48, ptx + 0.48, pty - 0.48, pty + 0.48, z_p1g + 0.62, z_p1g + 0.70, 31)  # tierra vegetal
        add_cyl_fast(bm_t, ptx, pty, z_p1g + 0.68, z_p1g + 0.68 + h_tr * 0.50, 0.10, 8, 31)            # tronco fino arbolito
        # Copa organica redondeada de arbolito ornamental
        add_organic_crown(bm_t, ptx, pty, z_p1g + 0.68 + h_tr * 0.34, z_p1g + 0.68 + h_tr, r_cr, f_mat)

    add_box(bm_t, -11.50, -11.18, -8.22, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, -11.50, 2.46, -8.22, -7.90, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 2.14, 2.46, -8.22, 0.00, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 2.46, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, -11.50, 28.91, 16.98, 17.30, npt["SS"], npt["P1"], 0)
    # Muro frente Este en SS (bajo tierra); sobre PB/EP queda 100% VIDRIADO de Y=3.55 a Y=16.50 (PIN #4)!
    add_box(bm_t, 28.60, 28.91, 3.45, 16.50, npt["SS"], npt["PB"], 0)
    add_box(bm_t, 28.60, 28.91, 16.50, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 28.60, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)

    add_ramp_x(bm_t, 12.00, 28.60, 0.30, 3.35, npt["EP"], 0.00, 0.22, 1)
    add_ramp_x(bm_t, 18.00, 28.60, 17.30, 23.60, npt["SS"], -1.35, 0.22, 1)

    # PIN #1..#9: FACHADA PB/EP, FRENTE "414" Y HALL DE RECEPCION ARMONIZADOS 100% A C:\Torre_Edmon_Studio\frente y hall de entrada!
    # 1) Muro cortina de doble altura en carpinteria champagne/aluminio claro anodizado (X=28.91, Y=3.60..16.50)
    add_box(bm_t, 28.60, 28.91, 0.30, 3.45, 2.55, 2.85, 58)
    add_box(bm_t, 28.72, 28.86, 0.32, 3.43, 0.00, 2.55, 36)     # porton interior lamas negras (PIN #6 armonizado)
    add_box(bm_t, 28.76, 28.84, 0.35, 3.40, 2.85, 5.40, 5)
    add_box(bm_t, 28.72, 28.90, 0.30, 0.38, 2.85, 5.40, 65)
    add_box(bm_t, 28.72, 28.90, 1.84, 1.92, 2.85, 5.40, 65)
    add_box(bm_t, 28.72, 28.90, 3.37, 3.45, 2.85, 5.40, 65)
    # PIN #2 V126: GRAN ALERO SUPERIOR VOLADIZO DEL PORTICO DE ENTRADA CON EXTENSION HACIA LA CALLE (FRENTE 1, 3, 4, 5.JPG)!
    # Losa blanca superior P1 extendida +2.55 m desde X=28.91 hasta X=31.46 cubriendo las 4 columnas arena (Y=3.45..16.75), con esquina NE achaflanada/redondeada y spots LED empotrados!
    alero_pts = [
        (28.60, 0.30), (29.85, 0.30), (29.85, 3.35), (31.46, 3.35),
        (31.46, 15.85), (31.32, 16.32), (31.02, 16.64), (30.58, 16.78),
        (28.60, 16.78),
    ]
    add_poly(bm_t, alero_pts, 5.28, 5.72, 0)                     # alero blanco voladizo con esquina NE curva (FRENTE 4/5.JPG!)
    # Baranda de cristal laminado puro P1 siguiendo el borde del alero voladizo frontal (h=1.11m, Candado #1!)
    add_box(bm_t, 31.41, 31.45, 3.38, 15.85, 5.72, 5.72 + rail_h, 4)
    add_box(bm_t, 28.95, 30.58, 16.73, 16.77, 5.72, 5.72 + rail_h, 4)
    # Luminarias LED empotradas (spots circulares calidos) en el cielorraso blanco del alero (FRENTE 4/5.JPG!)
    for sy_sp in (5.4, 9.2, 12.8, 15.2):
        add_cyl_fast(bm_t, 30.55, sy_sp, 5.25, 5.29, 0.11, 10, 68)
        add_cyl_fast(bm_t, 29.45, sy_sp, 5.25, 5.29, 0.11, 10, 68)
    # PIN #12 V127: Removido el tabique lateral Norte de EP (X=28.88..33.40, Y=16.54..16.76, Z=1.70..3.35)!
    # Columnas cuadradas de piedra arena calida con apliques bidireccionales negros a lo largo de X=28.91 (FRENTE 4/5.JPG)
    for cy_col in (3.58, 7.38, 11.20, 16.30):
        add_box(bm_t, 28.85, 29.82, cy_col - 0.36, cy_col + 0.36, 0.00, 5.28, 58)
        add_box(bm_t, 29.80, 29.96, cy_col - 0.08, cy_col + 0.08, 2.15, 2.35, 3)
        add_box(bm_t, 29.82, 29.94, cy_col - 0.06, cy_col + 0.06, 2.11, 2.15, 68)
        add_box(bm_t, 29.82, 29.94, cy_col - 0.06, cy_col + 0.06, 2.35, 2.39, 68)
    # PIN #1 V129 (28.80, 8.62, PB): REMOVIDO 100% el falso panel vidriado duplicado en X=28.80 (Y=3.95..15.96) en PB y doble altura!
    # El portico frontal de 2.17 m (X=26.74..28.91) queda 100% ABIERTO detras de las 4 columnas arena hasta el verdadero cerramiento vidriado en X=26.74 (2-NIVEL + 11-CORTE 2)!
    # Unicamente en nivel EP (Z=2.80..5.28) sobre el Salon/GYM SE (Y=3.95..7.04) va el ventanal real de Entrepiso (3-NIVEL + 2,80 ENTREPISO)!
    add_box(bm_t, 28.80, 28.90, 3.95, 7.04, npt["EP"] + 0.04, 5.28, 5)
    for km in range(4):
        my = 3.95 + (7.04 - 3.95) * (km / 3.0)
        add_box(bm_t, 28.76, 28.94, my - 0.045, my + 0.045, npt["EP"], 5.28, 65)
    add_box(bm_t, 28.76, 28.94, 3.95, 7.04, npt["EP"], npt["EP"] + 0.08, 65)
    add_box(bm_t, 28.76, 28.94, 3.95, 7.04, 5.19, 5.28, 65)

    # PIN #3, #7, #8: Acceso vehicular Norte armonizado con FRENTE 1/3.JPG (porton doble de lamas negras enmarcado en arena calida!)
    add_box(bm_t, -11.50, 28.91, 16.55, 24.15, 1.35, 1.70, 58)    # losa arena corrida hasta el fondo
    add_box(bm_t, -11.20, 28.75, 16.75, 23.95, 1.70, 1.92, 23)    # cubierta verde sobre acceso vehicular
    # PIN #4 V128 (16.67, 17.30, Z=3.38, EP): GRAN CANTERO CONTINUO A LO LARGO DE TODA LA BASE DEL MURO NORTE EP (Y=17.30) CON PLANTAS ORNAMENTALES HASTA LA ALTURA SUPERIOR DE LA PARED (Z=5.65 m)!
    add_box(bm_t, -11.05, 28.60, 17.30, 18.52, 1.92, 2.58, 58)    # cantero continuo piedra arena (39.65 m x 1.22 m!)
    add_box(bm_t, -10.90, 28.45, 17.40, 18.40, 2.50, 2.60, 31)    # tierra vegetal / sustrato
    # Cortina botanica densa de plantas ornamentales (bambu/dracaenas/arbustos misioneros) subiendo hasta la altura superior de la pared (Z=5.65 m)!
    ep_pl_rng = random.Random(20261228)
    n_pl_ep = 46
    for kp in range(n_pl_ep):
        px_e = -10.65 + kp * ((28.15 - (-10.65)) / max(1, n_pl_ep - 1))
        py_e = 17.85 + ep_pl_rng.uniform(-0.22, 0.22)
        h_top = ep_pl_rng.uniform(5.25, 5.66)
        r_pl = ep_pl_rng.uniform(0.46, 0.66)
        m_pl = 30 if (kp % 2 == 0) else 47
        # Follaje organico escalonado (mata baja + copa alta) cubriendo desde el cantero hasta el remate de la pared EP
        add_organic_crown(bm_t, px_e, py_e, 2.48, 4.15, r_pl * 1.10, m_pl)
        add_organic_crown(bm_t, px_e + ep_pl_rng.uniform(-0.14, 0.14), py_e - 0.08, 3.35, h_top, r_pl * 0.96, 47 if m_pl == 30 else 30)
    add_box(bm_t, -11.50, 28.91, 23.88, 24.15, -2.80, 1.95, 58)   # muro medianero Norte arena
    add_box(bm_t, -11.50, -11.20, 16.55, 24.15, -2.80, 1.95, 58)  # muro de cierre fondo Oeste
    add_box(bm_t, 28.60, 28.95, 16.55, 24.15, -1.60, 1.70, 58)
    for gy_i0, gy_i1 in [(16.82, 20.15), (20.52, 23.85)]:
        add_box(bm_t, 28.86, 28.96, gy_i0, gy_i1, -1.55, 1.25, 36)
        for sl in range(10):
            add_box(bm_t, 28.95, 29.01, gy_i0 + 0.04, gy_i1 - 0.04, -1.35 + sl * 0.24, -1.29 + sl * 0.24, 3)

    add_box(bm_t, 28.91, 34.20, 0.00, 3.45, -0.25, 0.00, 24)
    add_box(bm_t, 28.91, 34.20, 3.45, 11.20, -0.30, -0.05, 20)
    add_box(bm_t, 28.91, 34.20, 11.20, 16.55, -0.30, -0.04, 24)
    add_box(bm_t, 28.91, 34.20, 16.55, 24.15, -1.70, -1.40, 24)
    # PIN #11 V127: Removido el tabique PB en Y=16.45..16.65!
    # PIN #3 V127: Medianera Norte levantada al nivel superior del porton (Z=1.68 m)!
    add_box(bm_t, 28.91, 34.20, 23.95, 24.20, -2.50, 1.68, 58)

    x_fr = 34.10
    # PIN #5: Porton peatonal / vehicular izquierdo de lamas negras enmarcado en arena calida (Y=0.00..3.62)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 0.00, 0.25, 0.00, 2.55, 58)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 3.40, 3.62, 0.00, 2.55, 58)
    add_box(bm_t, x_fr - 0.06, x_fr + 0.06, 0.25, 3.40, 0.04, 2.38, 36)
    for sl in range(9):
        add_box(bm_t, x_fr + 0.05, x_fr + 0.10, 0.28, 3.37, 0.16 + sl * 0.24, 0.22 + sl * 0.24, 3)

    # PIN #2: Cerramiento frontal vidriado transparente azulado con parantes negros esbeltos (Y=3.62..11.00) — FRENTE 1/3.JPG!
    n_pan = 6
    for k in range(n_pan):
        py0 = 3.62 + k * ((11.00 - 3.62) / n_pan)
        py1 = 3.62 + (k + 1) * ((11.00 - 3.62) / n_pan)
        add_box(bm_t, x_fr - 0.025, x_fr + 0.025, py0 + 0.03, py1 - 0.03, 0.00, 2.48, 4)
        add_box(bm_t, x_fr - 0.055, x_fr + 0.055, py0, py0 + 0.065, 0.00, 2.52, 3)
    # Rampa accesible interior detras del vidrio hacia el arbol patrimonial Ybira Pita
    add_ramp_x(bm_t, 29.70, 33.85, 4.10, 5.45, 0.02, -0.25, 0.14, 24)
    # Portico acceso peatonal "414" vidriado con parantes negros (Y=11.00..16.54)
    for k_pt in range(4):
        py0 = 11.42 + k_pt * ((16.12 - 11.42) / 4.0)
        py1 = 11.42 + (k_pt + 1) * ((16.12 - 11.42) / 4.0)
        add_box(bm_t, x_fr - 0.025, x_fr + 0.025, py0 + 0.03, py1 - 0.03, 0.00, 2.66, 5)
        add_box(bm_t, x_fr - 0.055, x_fr + 0.055, py0, py0 + 0.065, 0.00, 2.70, 3)
    add_box(bm_t, x_fr - 0.055, x_fr + 0.055, 16.06, 16.13, 0.00, 2.70, 3)
    add_box(bm_t, x_fr - 0.06, x_fr + 0.06, 11.42, 16.12, 2.62, 2.70, 3)
    add_box(bm_t, x_fr - 0.06, x_fr + 0.06, 11.42, 16.12, -0.02, 0.06, 3)

    # PIN #7: Dintel y pilares arena calida + porton doble lamas negras del acceso vehicular Norte (Y=16.52..24.15)
    add_box(bm_t, x_fr - 0.22, x_fr + 0.25, 16.52, 24.15, 1.25, 1.68, 58)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 16.52, 16.82, -1.55, 1.25, 58)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 20.15, 20.50, -1.55, 1.25, 58)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 23.85, 24.15, -1.55, 1.25, 58)
    for gy0, gy1 in [(16.82, 20.15), (20.50, 23.85)]:
        add_box(bm_t, x_fr - 0.06, x_fr + 0.06, gy0, gy1, -1.42, 1.20, 36)
        for sl in range(10):
            add_box(bm_t, x_fr + 0.05, x_fr + 0.10, gy0 + 0.04, gy1 - 0.04, -1.26 + sl * 0.24, -1.20 + sl * 0.24, 3)

    # Portico peatonal canonico "414" con tiras LED verticales calidas (FRENTE 1, 3.JPG)
    add_box(bm_t, x_fr - 0.35, x_fr + 0.55, 11.00, 11.42, 0.00, 3.05, 58)
    add_box(bm_t, x_fr - 0.35, x_fr + 0.55, 16.12, 16.54, 0.00, 3.05, 58)
    add_box(bm_t, x_fr - 0.35, x_fr + 0.55, 11.00, 16.54, 2.68, 3.10, 58)
    add_box(bm_t, x_fr + 0.53, x_fr + 0.60, 16.16, 16.46, 2.12, 2.48, 48)    # chapa numeracion "414" lado Norte portico (FRENTE 3.JPG!)
    add_box(bm_t, x_fr + 0.22, x_fr + 0.28, 16.08, 16.14, 0.08, 2.68, 68)    # tira LED vertical calida interior portico
    add_box(bm_t, x_fr + 0.22, x_fr + 0.28, 11.40, 11.46, 0.08, 2.68, 68)    # tira LED vertical calida sur portico
    add_box(bm_t, x_fr + 0.08, x_fr + 0.14, 13.64, 13.70, 0.90, 1.88, 3)
    add_box(bm_t, x_fr + 0.08, x_fr + 0.14, 13.84, 13.90, 0.90, 1.88, 3)
    # PIN #13 V127: Tabique frontal rebajado exactamente a la mitad de su altura (Z=-1.35..-0.02 m)!
    add_box(bm_t, x_fr + 0.25, x_fr + 1.85, 16.46, 16.72, -1.35, -0.02, 58)

    # =========================================================================
    # HALL DE ACCESO PB (+-0.00 m) V126 — PIN #3 ESCRITORIO GENEROSO, PIN #4 CARTEL RELIEVE + PANTALLA LED,
    # PIN #5 MUEBLE BAJO MESADA CONTINUO, PIN #6 PLOMADA + PUERTAS EXACTAS ASCENSORES Y SERVICIO!
    # =========================================================================
    # 1) Pisos de porcelanato beige NP +0.00 cubriendo TODO el Hall Principal + Esclusa + Corredor/Palier de Servicio
    add_box(bm_t, 26.74, 28.86, 3.58, 16.46, 0.00, 0.04, 12)
    add_box(bm_t, 16.80, 26.74, 10.06, 16.46, 0.00, 0.04, 12)
    add_box(bm_t, 21.15, 26.74, 7.89, 10.06, 0.00, 0.04, 12)
    add_box(bm_t, 10.45, 16.80, 10.06, 15.80, 0.00, 0.04, 12)
    add_box(bm_t,  9.92, 18.98, 7.89, 10.06, 0.00, 0.04, 12)
    add_box(bm_t,  7.75, 10.45, 10.06, 12.15, 0.00, 0.04, 12)
    add_box(bm_t, 19.83, 26.74, 3.58, 7.89, 0.00, 0.04, 12)
    add_box(bm_t, 10.66, 19.83, 6.74, 7.89, 0.00, 0.04, 12)
    add_box(bm_t, 12.94, 14.85, 4.20, 6.74, 0.00, 0.04, 12)

    # 2) VERDADERO CERRAMIENTO VIDRIADO DEL HALL EN X=26.74 (retirado 2.17 m detras de las columnas X=28.91 segun 2-NIVEL + 3-NIVEL + 11-CORTE 2!)
    # - Tramo Sur (Y=3.60..7.86, Corredor Servicio + puerta SALIDA bajo losa EP): altura PB 0.00..2.55 m (CERO solape con losa EP Z=2.80!)
    # - Tramo Norte (Y=7.90..16.44, Gran Hall Principal): DOBLE ALTURA LIMPIA 0.00..5.28 m con doble puerta principal (Y=11.40..14.80)!
    for py0_e, py1_e, is_dr, z_hi_g in [
        (3.60, 5.45, False, 2.55),
        (5.45, 7.86, True,  2.55),
        (7.90, 11.40, False, 5.28),
        (11.40, 14.80, True, 5.28),
        (14.80, 16.44, False, 5.28),
    ]:
        add_box(bm_t, 26.70, 26.78, py0_e, py1_e, 0.04, min(2.55, z_hi_g), 5)
        add_box(bm_t, 26.68, 26.80, py0_e, py0_e + 0.06, 0.00, z_hi_g, 65)
        add_box(bm_t, 26.68, 26.80, py0_e, py1_e, 2.50, 2.56, 65)
        if z_hi_g > 3.0:
            add_box(bm_t, 26.70, 26.78, py0_e, py1_e, 2.56, z_hi_g, 5)
            add_box(bm_t, 26.68, 26.80, py0_e, py1_e, z_hi_g - 0.08, z_hi_g, 65)
        if is_dr:
            pm = (py0_e + py1_e) * 0.5
            add_box(bm_t, 26.66, 26.82, pm - 0.04, pm + 0.04, 0.90, 1.75, 10)
    add_box(bm_t, 26.68, 26.80, 16.38, 16.44, 0.00, 5.28, 65)
    add_box(bm_t, 26.64, 26.80, 6.10, 6.68, 2.28, 2.48, 57)      # cartel verde SALIDA sobre puerta de servicio (bajo losa EP!)

    # 3) Muros divisorios perimetrales ARMONIZADOS A 2-NIVEL + 3-NIVEL (sin sobresalir en el portico ni solapar ascensor_a ni rampa SS!)
    add_box(bm_t, 16.75, 26.74, 16.40, 16.62, 0.00, 5.28, 58)    # muro Norte doble altura recortado exacto al frente vidriado X=26.74!
    add_box(bm_t, 16.65, 16.85, 15.72, 16.62, 0.00, 5.28, 58)
    add_box(bm_t, 10.35, 16.85, 15.72, 15.92, 0.00, 5.28, 58)
    add_box(bm_t, 10.35, 10.55, 12.10, 15.92, 0.00, 5.28, 58)
    add_box(bm_t,  7.65, 10.55, 12.10, 12.30, 0.00, 5.28, 58)
    add_box(bm_t,  7.60,  7.80, 10.00, 12.30, 0.00, 5.28, 58)
    # Tabique divisorio longitudinal (Y=7.76..7.94) separando Gran Hall Principal del Corredor de Servicio Sur:
    # - Exacto a 2-NIVEL: puerta Hall -> Servicio ubicada junto a ascensor_a (X=17.70..18.90), saltando ascensor_a (18.98..21.15) sin solape!
    add_box(bm_t, 21.15, 26.74, 7.76, 7.94, 0.00, 2.55, 58)      # tramo Este en PB bajo losa EP (en EP lleva baranda vidriada!)
    add_box(bm_t,  9.92, 17.70, 7.76, 7.94, 0.00, 2.55, 58)      # tramo Oeste macizo en PB
    add_box(bm_t, 17.70, 18.96, 7.76, 7.94, 2.22, 2.55, 58)      # dintel puerta servicio junto a ascensor_a
    add_box(bm_t, 17.72, 18.92, 7.81, 7.89, 0.04, 2.22, 9)       # puerta exacta Hall -> Corredor Servicio (2-NIVEL!)
    add_box(bm_t, 18.02, 18.62, 7.92, 7.98, 2.28, 2.48, 57)      # cartel verde SALIDA / SERVICIO lado Hall
    # Muro Sur del Hall de Servicio separando rampa EP (Y=3.40..3.60) en PB (en EP es baranda sobre hueco rampa!)
    add_box(bm_t, 12.00, 28.91, 3.40, 3.60, 0.00, 2.65, 0)
    # Muro divisor acceso Norte elevado desde Z=-0.20 (sin obstruir circulacion de cocheras Subsuelo -2.80!)
    add_box(bm_t, 17.80, 28.91, 17.18, 17.36, -0.20, 1.35, 0)

    # 3B) LOCALES TECNICOS REALES DE SUBSUELO NP -2.80 (ARMONIZADO A 1-NIVEL -'2,80 COCHERAS.pdf!):
    z_ss = npt["SS"]
    # - Sala Tanques de Bombeo (X=21.50..28.55, Y=0.35..7.80) con 2 grandes tanques cilindricos de reserva/bombeo
    add_box(bm_t, 21.42, 21.58, 0.30, 7.85, z_ss, npt["PB"] - 0.30, 7)
    add_box(bm_t, 21.42, 28.60, 7.75, 7.92, z_ss, npt["PB"] - 0.30, 7)
    add_cyl_fast(bm_t, 24.90, 2.45, z_ss + 0.05, npt["PB"] - 0.55, 1.75, 16, 10)
    add_cyl_fast(bm_t, 24.90, 5.75, z_ss + 0.05, npt["PB"] - 0.55, 1.75, 16, 10)
    # - Sala Grupo Electrogeno (X=21.50..28.55, Y=7.92..13.60)
    add_box(bm_t, 21.42, 21.58, 7.92, 13.65, z_ss, npt["PB"] - 0.30, 7)
    add_box(bm_t, 21.42, 28.60, 13.50, 13.68, z_ss, npt["PB"] - 0.30, 7)
    add_box(bm_t, 23.40, 26.80, 9.60, 11.40, z_ss + 0.08, z_ss + 1.72, 3)   # equipo grupo electrogeno
    # - Sector Bauleras SS Sur (X=14.85..21.42, Y=0.30..3.50)
    add_box(bm_t, 14.85, 21.42, 3.40, 3.55, z_ss, npt["PB"] - 0.30, 7)
    for bx_b in (16.50, 18.15, 19.80):
        add_box(bm_t, bx_b - 0.06, bx_b + 0.06, 0.30, 3.45, z_ss, npt["PB"] - 0.30, 7)
    # - Palier 20m2 Subsuelo conectando Ascensor A, Ascensor B y Nucleo Servicio (X=9.92..18.98, Y=7.89..10.20)
    add_box(bm_t, 9.92, 18.98, 7.89, 10.20, z_ss, z_ss + 0.04, 12)
    add_box(bm_t, 9.92, 18.98, 10.12, 10.26, z_ss, npt["PB"] - 0.30, 7)
    # Puerta amplia de servicio en extremo Oeste del corredor (X=10.60, Y=6.74..7.89) hacia cocheras PB + senaletica!
    add_box(bm_t, 10.56, 10.68, 6.74, 7.89, 2.22, 2.60, 7)
    add_box(bm_t, 10.58, 10.66, 6.78, 7.84, 0.04, 2.22, 10)      # puerta metalica amplia servicio -> cocheras (1.06 m!)
    add_box(bm_t, 10.64, 10.70, 7.05, 7.58, 2.26, 2.44, 57)      # senaletica verde SALIDA COCHERAS

    # Equipamiento completo de seguridad y senaletica en Palier de Servicio PB y EP (Ascensor Servicio + Escalera Presurizada):
    for z_sv in (npt["PB"], npt["EP"]):
        # Puerta amplia (1.35 m) separando corredor 1.14m del palier de Ascensor Servicio (X=13.15..14.55, Y=6.72)
        add_box(bm_t, 12.94, 13.15, 6.66, 6.80, z_sv, z_sv + 2.60, 7)
        add_box(bm_t, 14.55, 14.85, 6.66, 6.80, z_sv, z_sv + 2.60, 7)
        add_box(bm_t, 13.15, 14.55, 6.66, 6.80, z_sv + 2.24, z_sv + 2.60, 7)
        add_box(bm_t, 13.17, 14.53, 6.70, 6.76, z_sv + 0.04, z_sv + 2.22, 5)   # doble puerta vidriada/metalica amplia 1.36 m
        add_box(bm_t, 13.15, 13.21, 6.68, 6.78, z_sv + 0.04, z_sv + 2.24, 3)
        add_box(bm_t, 14.49, 14.55, 6.68, 6.78, z_sv + 0.04, z_sv + 2.24, 3)
        add_box(bm_t, 13.52, 14.18, 6.78, 6.84, z_sv + 2.28, z_sv + 2.48, 57)  # cartel verde SALIDA / ASC. SERVICIO
        # Nicho hidrante vidriado rojo + Matafuego ABC rojo con chapa baliza sobre muro Sur del palier (Y=4.22..4.48, X=13.05..14.65)!
        add_box(bm_t, 13.80, 14.54, 4.20, 4.46, z_sv + 0.95, z_sv + 1.72, 54)  # gabinete hidrante rojo
        add_box(bm_t, 13.86, 14.48, 4.45, 4.48, z_sv + 1.02, z_sv + 1.65, 5)   # frente vidriado hidrante
        add_box(bm_t, 13.94, 14.32, 4.30, 4.42, z_sv + 1.12, z_sv + 1.52, 50)  # manguera lona blanca
        add_box(bm_t, 13.18, 13.50, 4.22, 4.28, z_sv + 0.90, z_sv + 1.78, 54)  # chapa baliza roja matafuego
        add_box(bm_t, 13.23, 13.45, 4.26, 4.30, z_sv + 1.48, z_sv + 1.72, 48)  # banda blanca ABC
        add_cyl_fast(bm_t, 13.34, 4.38, z_sv + 0.96, z_sv + 1.48, 0.085, 8, 54)# cilindro matafuego rojo
        add_box(bm_t, 13.30, 13.38, 4.34, 4.42, z_sv + 1.48, z_sv + 1.58, 3)   # valvula matafuego
        # Placa metalica de senaletica "ASCENSOR DE SERVICIO" sobre puerta Este (X=12.96)
        add_box(bm_t, 12.92, 12.98, 5.10, 5.86, z_sv + 2.26, z_sv + 2.46, 3)
        add_box(bm_t, 12.97, 13.00, 5.16, 5.80, z_sv + 2.30, z_sv + 2.42, 48)

    # 4) Toilette de Porteria en Hall de Servicio Sur (exacto 2-NIVEL 0,00 PLANTA BAJA.pdf: X=20.4..22.5, Y=3.60..5.55)
    add_box(bm_t, 20.38, 22.52, 5.45, 5.60, 0.04, 2.60, 7)
    add_box(bm_t, 22.40, 22.55, 3.60, 5.60, 0.04, 2.60, 7)
    add_box(bm_t, 20.38, 20.52, 3.60, 4.35, 0.04, 2.60, 7)
    add_box(bm_t, 20.38, 20.52, 5.15, 5.60, 0.04, 2.60, 7)
    add_box(bm_t, 20.42, 20.48, 4.35, 5.15, 0.04, 2.12, 9)
    add_box(bm_t, 21.85, 22.35, 4.70, 5.12, 0.04, 0.44, 48)
    add_box(bm_t, 21.65, 22.35, 3.68, 4.18, 0.45, 0.86, 52)

    # 5) PIN #1 V127: GRAN ESCRITORIO DE RECEPCION GIRADO 90 DEG DE COLUMNA C03 (X=17.95) A COLUMNA C02 (X=22.82), CON UN SOLO PUESTO DE RECEPCIONISTA!
    # Columnas H°A° reales del canon V109: C03=[17.716..17.951, Y=13.957..14.681], C02=[22.815..23.145, Y=13.957..14.681] -> vano libre exacto X=17.95..22.82 (4.87 m)!
    add_box(bm_t, 17.95, 22.82, 13.96, 14.70, 0.08, 0.92, 52)    # cuerpo continuo de columna C03 a columna C02 (roble calido)
    add_box(bm_t, 18.02, 22.75, 14.00, 14.66, 0.04, 0.08, 68)    # zocalo retroiluminado LED calido continuo
    for k_sl in range(28):
        sx_sl = 18.04 + k_sl * 0.172
        add_box(bm_t, sx_sl, sx_sl + 0.072, 13.89, 13.97, 0.08, 0.92, 9)  # listones verticales madera frente Sur (mirando ingreso!)
    add_box(bm_t, 17.95, 22.82, 13.84, 14.80, 0.92, 1.08, 58)    # tapa voladiza gruesa piedra travertino/arena de columna a columna
    add_box(bm_t, 18.08, 22.68, 13.88, 14.26, 1.08, 1.18, 58)    # sobremostrador atencion visitantes frente Sur
    # UN UNICO puesto moderno de recepcionista centrado en X=20.38 (monitor ultrafino + silla ergonomica lado Norte mirando al Sur!)
    xm_rec = 20.38
    add_box(bm_t, xm_rec - 0.34, xm_rec + 0.34, 14.32, 14.38, 1.16, 1.50, 44)  # pantalla monitor unico
    add_box(bm_t, xm_rec - 0.06, xm_rec + 0.06, 14.30, 14.40, 1.08, 1.16, 3)   # pie monitor
    add_box(bm_t, xm_rec - 0.24, xm_rec + 0.24, 14.46, 14.62, 1.08, 1.10, 3)   # teclado/pad
    add_box(bm_t, xm_rec - 0.28, xm_rec + 0.28, 14.96, 15.42, 0.04, 0.46, 3)   # asiento silla ergonomica unica
    add_box(bm_t, xm_rec - 0.28, xm_rec + 0.28, 15.34, 15.44, 0.46, 0.98, 3)   # respaldo silla ergonomica unica (despejado de mueble Norte Y=15.76!)

    # PIN #5 (20.09, 16.40): MUEBLE BAJO MESADA CONTINUO DE COLUMNA A COLUMNA (X=16.85..24.45, Y=15.80..16.40) A MISMA ALTURA QUE RECEPCION!
    add_box(bm_t, 16.85, 24.45, 15.84, 16.38, 0.08, 0.92, 52)    # cuerpo continuo de columna a columna (7.60 m!)
    add_box(bm_t, 16.88, 24.42, 15.88, 16.38, 0.04, 0.08, 68)    # zocalo LED calido continuo
    for k_cm in range(28):
        cx_cm = 16.94 + k_cm * 0.268
        add_box(bm_t, cx_cm, cx_cm + 0.06, 15.80, 15.85, 0.08, 0.92, 9)   # frente alistonado haciendo juego con recepcion
    add_box(bm_t, 16.82, 24.48, 15.76, 16.40, 0.92, 1.08, 58)    # mesada continua travertino a exacta altura recepcion (1.08 m!)

    # PIN #4 (20.03, 16.40, Z=1.94): GRAN CARTEL EN RELIEVE CON MARCO ARQUITECTONICO ("TORRE EDMON") + PANTALLA LED GRANDE AL COSTADO!
    # 1) Gran marco en relieve abarcando el tramo principal de pared Norte (X=16.95..21.55, Z=1.22..2.65)
    add_box(bm_t, 16.95, 21.55, 16.30, 16.40, 1.22, 2.65, 58)    # panel fondo piedra travertino/arena en relieve
    add_box(bm_t, 16.92, 21.58, 16.22, 16.32, 1.20, 1.32, 59)    # marco inferior bronce/dorado en relieve
    add_box(bm_t, 16.92, 21.58, 16.22, 16.32, 2.55, 2.67, 59)    # marco superior bronce/dorado en relieve
    add_box(bm_t, 16.92, 17.04, 16.22, 16.32, 1.20, 2.67, 59)    # marco izquierdo bronce/dorado en relieve
    add_box(bm_t, 21.46, 21.58, 16.22, 16.32, 1.20, 2.67, 59)    # marco derecho bronce/dorado en relieve
    # Isotipo arquitectonico + letras volumetricas en relieve "TORRE EDMON" dentro del gran marco
    add_box(bm_t, 17.28, 17.88, 16.24, 16.31, 1.56, 2.30, 59)    # emblema vertical edificio en relieve
    add_box(bm_t, 17.42, 17.74, 16.22, 16.25, 1.68, 2.18, 58)
    for lx_t in (18.18, 18.48, 18.78, 19.08, 19.38, 19.86, 20.16, 20.46, 20.76, 21.06):
        add_box(bm_t, lx_t, lx_t + 0.20, 16.24, 16.31, 1.98, 2.30, 59)   # fila superior letras relieve "TORRE EDMON"
    for lx_s in range(9):
        sx_l = 18.25 + lx_s * 0.30
        add_box(bm_t, sx_l, sx_l + 0.16, 16.25, 16.31, 1.58, 1.76, 3)    # subtitulo arquitectonico relieve
    # 2) Gran PANTALLA LED INSTITUCIONAL al costado del cartel (X=21.82..24.32, Z=1.24..2.54 -> 2.50 x 1.30 m!)
    add_box(bm_t, 21.80, 24.34, 16.28, 16.40, 1.22, 2.56, 3)     # chasis ultrafino negro pantalla LED
    add_box(bm_t, 21.86, 24.28, 16.25, 16.29, 1.28, 2.50, 44)    # panel LED brillante negro/vidriado
    add_box(bm_t, 22.02, 24.12, 16.24, 16.26, 2.18, 2.36, 68)    # franja grafica luminosa LED

    # Pilastras estructurales + anillos dorados!
    # PIN #2 (25.72, 8.74) y PIN #3 (25.52, 15.49) V129: Removidos los ultimos 2 macetones del vestibulo PB!
    for px_pil in (24.55, 16.78, 14.50, 11.40):
        py_wall = 16.35 if px_pil > 16.7 else 15.68
        add_box(bm_t, px_pil - 0.18, px_pil + 0.18, py_wall - 0.18, py_wall + 0.04, 0.04, 5.20, 58)
    for az_r, rr in [(3.55, 0.55), (4.05, 0.72), (4.55, 0.44)]:
        add_cyl_fast(bm_t, 24.80, 12.60, az_r, az_r + 0.06, rr, 14, 59)

    for st in range(7):
        z_st = -0.19 * (st + 1)
        x_st0 = 34.15 + st * 0.29
        x_st1 = x_st0 + 0.31
        y_st0 = 4.20 + st * 1.15
        y_st1 = 16.52
        add_box(bm_t, x_st0, x_st1, y_st0, y_st1, z_st - 0.20, z_st, 24)

    z_map = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"]}
    for f in coch_doc["features"]:
        if f["properties"].get("tipo") != "cochera":
            continue
        lvl_c = f["properties"]["nivel"]
        zc = z_map[lvl_c]
        ring = f["geometry"]["coordinates"][0]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        x0, x1 = max(-11.05, min(xs)), min(28.40, max(xs))
        y0, y1 = max(-7.75, min(ys)), min(16.80, max(ys))
        if y1 - y0 < 0.8 or x1 - x0 < 0.8:
            continue
        # Filtrar cualquier linea de cochera que solape el Hall PB, el vacio doble altura EP o la rampa Sur (1-NIVEL/2-NIVEL/3-NIVEL!)
        cx_c, cy_c = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        if lvl_c in ("PB", "EP") and cx_c >= 9.6 and cy_c >= 6.5:
            continue
        if lvl_c == "EP" and cx_c >= 11.5 and cy_c <= 7.9:
            continue
        if lvl_c == "SS" and cx_c >= 21.0 and cy_c <= 13.7:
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
        # PIN #6 V126: PLOMADA VERTICAL EXACTA (SS..P14) + ORIENTACION DE PUERTAS VERIFICADA 100% EN CROQUIS OFICIALES!
        # - ascensor_a (X=18.98..21.15): abre "E" en SS, PB, P1..P13, P14 (cerrado en EP por vacio doble altura Hall!)
        # - ascensor_b (X=7.75..9.92): DOBLE EMBARQUE -> abre "E" en SS y PB hacia Gran Hall, cerrado en EP, abre "W" en P1..P13 y P14!
        # - ascensor_servicio (X=10.66..12.94): abre "E" (puerta amplia 1.20 m!) en TODOS los niveles SS, PB, EP, P1..P13 y P14!
        # - escalera_presurizada (X=14.85..19.83): abre "W" (doble hoja 1.50 m en PB, 1.00 m en demas niveles) en TODOS los niveles!
        for lvl_k, z_lo, z_hi in [("SS", npt["SS"], npt["PB"]), ("PB", npt["PB"], npt["EP"]), ("EP", npt["EP"], npt["P1"])]:
            if cname == "escalera_presurizada":
                df_b = "W"
                dw_b = 1.50 if lvl_k == "PB" else 1.00
            elif cname == "ascensor_servicio":
                df_b = "E"
                dw_b = 1.20
            else:
                df_b = None if lvl_k == "EP" else "E"
                dw_b = 1.00
            add_hollow_core(bm_t, cx0, cx1, cy0, cy1, z_lo, z_hi, df_b, dw_b, 2.22, 1)
            if df_b is not None:
                ym_c = (cy0 + cy1) * 0.5
                xd_c = (cx1 - 0.10) if df_b == "E" else (cx0 + 0.10)
                xd_out = (cx1 + 0.03) if df_b == "E" else (cx0 - 0.03)
                if cname != "escalera_presurizada":
                    # Puerta automatica metalica doble hoja acero cepillado + marco oscuro + botonera LED + indicador superior de piso!
                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c - dw_b * 0.48, ym_c - 0.01, z_lo + 0.03, z_lo + 2.16, 10)
                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c + 0.01, ym_c + dw_b * 0.48, z_lo + 0.03, z_lo + 2.16, 10)
                    add_box(bm_t, xd_c - 0.06, xd_c + 0.06, ym_c - dw_b * 0.53, ym_c - dw_b * 0.48, z_lo + 0.02, z_lo + 2.22, 3)
                    add_box(bm_t, xd_c - 0.06, xd_c + 0.06, ym_c + dw_b * 0.48, ym_c + dw_b * 0.53, z_lo + 0.02, z_lo + 2.22, 3)
                    add_box(bm_t, xd_c - 0.06, xd_c + 0.06, ym_c - dw_b * 0.53, ym_c + dw_b * 0.53, z_lo + 2.16, z_lo + 2.22, 3)
                    # Placa botonera exterior inox + boton luminoso de llamado
                    bx0, bx1 = (cx1, cx1 + 0.03) if df_b == "E" else (cx0 - 0.03, cx0)
                    bx_led0, bx_led1 = (cx1 + 0.025, cx1 + 0.045) if df_b == "E" else (cx0 - 0.045, cx0 - 0.025)
                    add_box(bm_t, bx0, bx1, ym_c + dw_b * 0.58, ym_c + dw_b * 0.72, z_lo + 1.00, z_lo + 1.26, 10)
                    add_box(bm_t, bx_led0, bx_led1, ym_c + dw_b * 0.62, ym_c + dw_b * 0.68, z_lo + 1.10, z_lo + 1.16, 68)
                    # Cartel indicador digital superior de piso / posicion de cabina
                    add_box(bm_t, bx0, bx1 + (0.02 if df_b == "E" else -0.02), ym_c - 0.34, ym_c + 0.34, z_lo + 2.27, z_lo + 2.50, 3)
                    add_box(bm_t, bx_led0, bx_led1 + (0.015 if df_b == "E" else -0.015), ym_c - 0.28, ym_c + 0.28, z_lo + 2.31, z_lo + 2.46, 44)
                    add_box(bm_t, bx_led0, bx_led1 + (0.022 if df_b == "E" else -0.022), ym_c - 0.16, ym_c + 0.16, z_lo + 2.35, z_lo + 2.42, 68)
                else:
                    # Doble puerta cortafuego amplia en PB (1.50 m) / simple en SS y EP con barra antipanico + cartel verde SALIDA!
                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c - dw_b * 0.48, ym_c - 0.01, z_lo + 0.03, z_lo + 2.16, 3)
                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c + 0.01, ym_c + dw_b * 0.48, z_lo + 0.03, z_lo + 2.16, 3)
                    add_box(bm_t, xd_c - 0.08, xd_c - 0.03, ym_c - dw_b * 0.36, ym_c + dw_b * 0.36, z_lo + 0.96, z_lo + 1.04, 10)
                    add_box(bm_t, xd_c - 0.08, xd_c - 0.02, ym_c - 0.28, ym_c + 0.28, z_lo + 2.26, z_lo + 2.44, 57)
        for i in range(1, 14):
            zi = npt[f"P{i}"]
            df = "E" if cname in ("ascensor_a", "ascensor_servicio") else "W"
            dw = 1.20 if cname == "ascensor_servicio" else (1.00 if cname == "escalera_presurizada" else 0.96)
            add_hollow_core(bm_t, cx0, cx1, cy0, cy1, zi, zi + step_z, df, dw, 2.22, 1)
            ym = (cy0 + cy1) * 0.5
            xd = (cx1 - 0.10) if df == "E" else (cx0 + 0.10)
            xd_out = (cx1 + 0.02) if df == "E" else (cx0 - 0.02)
            if cname != "escalera_presurizada":
                # Entrada de ascensor completa en pisos tipo P1-P13: marco oscuro + doble hoja inox + boton LED + cartel indicador superior!
                add_box(bm_t, xd - 0.035, xd + 0.035, ym - dw * 0.48, ym - 0.01, zi + 0.03, zi + 2.16, 10)
                add_box(bm_t, xd - 0.035, xd + 0.035, ym + 0.01, ym + dw * 0.48, zi + 0.03, zi + 2.16, 10)
                add_box(bm_t, xd - 0.06, xd + 0.06, ym - dw * 0.52, ym - dw * 0.47, zi + 0.02, zi + 2.22, 3)
                add_box(bm_t, xd - 0.06, xd + 0.06, ym + dw * 0.47, ym + dw * 0.52, zi + 0.02, zi + 2.22, 3)
                add_box(bm_t, xd - 0.06, xd + 0.06, ym - dw * 0.52, ym + dw * 0.52, zi + 2.16, zi + 2.22, 3)
                ex_p0, ex_p1 = (cx1, cx1 + 0.03) if df == "E" else (cx0 - 0.03, cx0)
                el_p0, el_p1 = (cx1 + 0.025, cx1 + 0.045) if df == "E" else (cx0 - 0.045, cx0 - 0.025)
                add_box(bm_t, ex_p0, ex_p1, ym + dw * 0.58, ym + dw * 0.72, zi + 1.00, zi + 1.26, 10)
                add_box(bm_t, el_p0, el_p1, ym + dw * 0.62, ym + dw * 0.68, zi + 1.10, zi + 1.16, 68)
                if cname in ("ascensor_a", "ascensor_b"):
                    add_box(bm_t, ex_p0, ex_p1 + (0.02 if df == "E" else -0.02), ym - 0.34, ym + 0.34, zi + 2.26, zi + 2.48, 3)
                    add_box(bm_t, el_p0, el_p1 + (0.015 if df == "E" else -0.015), ym - 0.28, ym + 0.28, zi + 2.30, zi + 2.44, 44)
                    add_box(bm_t, el_p0, el_p1 + (0.022 if df == "E" else -0.022), ym - 0.14, ym + 0.14, zi + 2.34, zi + 2.40, 68)
            else:
                # Puerta cortafuego escalera presurizada con barra antipanico + cartel verde SALIDA
                add_box(bm_t, xd - 0.035, xd + 0.035, ym - 0.48, ym + 0.48, zi + 0.03, zi + 2.16, 3)
                add_box(bm_t, xd - 0.08, xd - 0.03, ym - 0.36, ym + 0.36, zi + 0.96, zi + 1.04, 10)  # barra antipanico
                add_box(bm_t, xd - 0.08, xd - 0.02, ym - 0.22, ym + 0.22, zi + 2.26, zi + 2.42, 57)  # cartel verde SALIDA
        # PIN #1 & PIN #2 V128: En Terraza P14 dividir el tramo en plenum ciego (45.50..47.01) + nivel Terraza (47.01..z_top)
        # para que el vano de puerta abra LIMPIO desde NPT 47.01 hasta 49.23 (sin muro tapando la puerta!)
        p14f = "E" if cname in ("ascensor_servicio", "ascensor_a") else ("W" if cname in ("escalera_presurizada", "ascensor_b") else None)
        p14w = 1.20 if cname == "ascensor_servicio" else (1.00 if cname == "escalera_presurizada" else 1.00)
        add_hollow_core(bm_t, cx0, cx1, cy0, cy1, npt["TECHO_P13"], npt["TERRAZA_P14"], None, 0.0, 0.0, 1)
        add_hollow_core(bm_t, cx0, cx1, cy0, cy1, npt["TERRAZA_P14"], z_top, p14f, p14w, 2.22, 1)
        if cname in ("ascensor_a", "ascensor_b"):
            # Puerta automatica doble hoja acero cepillado + umbral + boton de llamado iluminado + cartel indicativo superior de piso!
            ym = (cy0 + cy1) * 0.5
            is_east = (cname == "ascensor_a")
            xd = (cx1 - 0.08) if is_east else (cx0 + 0.08)
            zt0 = npt["TERRAZA_P14"]
            # Doble hoja automatica acero cepillado (hendidura central limpia de 2 cm)
            add_box(bm_t, xd - 0.035, xd + 0.035, ym - 0.49, ym - 0.01, zt0 + 0.03, zt0 + 2.16, 10)
            add_box(bm_t, xd - 0.035, xd + 0.035, ym + 0.01, ym + 0.49, zt0 + 0.03, zt0 + 2.16, 10)
            # Umbral metalico inferior + marco perimetral oscuro saliente en la cara exterior
            add_box(bm_t, xd - 0.09, xd + 0.09, ym - 0.56, ym + 0.56, zt0, zt0 + 0.035, 10)
            add_box(bm_t, xd - 0.09, xd + 0.09, ym - 0.56, ym - 0.49, zt0, zt0 + 2.24, 3)
            add_box(bm_t, xd - 0.09, xd + 0.09, ym + 0.49, ym + 0.56, zt0, zt0 + 2.24, 3)
            add_box(bm_t, xd - 0.09, xd + 0.09, ym - 0.56, ym + 0.56, zt0 + 2.16, zt0 + 2.24, 3)
            # Boton de llamado en placa inox exterior (Z=zt0+1.00..1.28) con boton LED calido
            ex0, ex1 = (cx1, cx1 + 0.035) if is_east else (cx0 - 0.035, cx0)
            el0, el1 = (cx1 + 0.03, cx1 + 0.055) if is_east else (cx0 - 0.055, cx0 - 0.03)
            add_box(bm_t, ex0, ex1, ym + 0.62, ym + 0.78, zt0 + 1.00, zt0 + 1.28, 10)
            add_box(bm_t, el0, el1, ym + 0.67, ym + 0.73, zt0 + 1.11, zt0 + 1.17, 68)
            # Cartel indicativo superior de piso/posicion de cabina ("P14 / TERRAZA") con visor LED iluminado!
            ix0, ix1 = (cx1, cx1 + 0.06) if is_east else (cx0 - 0.06, cx0)
            ig0, ig1 = (cx1 + 0.05, cx1 + 0.075) if is_east else (cx0 - 0.075, cx0 - 0.05)
            id0, id1 = (cx1 + 0.068, cx1 + 0.088) if is_east else (cx0 - 0.088, cx0 - 0.068)
            add_box(bm_t, ix0, ix1, ym - 0.42, ym + 0.42, zt0 + 2.30, zt0 + 2.58, 3)       # carcasa display superior
            add_box(bm_t, ig0, ig1, ym - 0.36, ym + 0.36, zt0 + 2.34, zt0 + 2.54, 44)      # pantalla cristal oscuro
            add_box(bm_t, id0, id1, ym - 0.24, ym - 0.06, zt0 + 2.39, zt0 + 2.49, 68)      # flecha / indicador cabina LED
            add_box(bm_t, id0, id1, ym + 0.02, ym + 0.14, zt0 + 2.38, zt0 + 2.50, 68)      # digito piso 1
            add_box(bm_t, id0, id1, ym + 0.18, ym + 0.30, zt0 + 2.38, zt0 + 2.50, 68)      # digito piso 2
        if cname == "escalera_presurizada":
            # Puerta cortafuego de salida de escalera en Terraza P14 (12-CORTE X NUCLEO!)
            ym = (cy0 + cy1) * 0.5
            xd = cx0 + 0.08
            zt0 = npt["TERRAZA_P14"]
            add_box(bm_t, xd - 0.035, xd + 0.035, ym - 0.48, ym + 0.48, zt0 + 0.03, zt0 + 2.16, 3)
            add_box(bm_t, xd - 0.08, xd - 0.03, ym - 0.36, ym + 0.36, zt0 + 0.96, zt0 + 1.04, 10)
            add_box(bm_t, xd - 0.08, xd - 0.02, ym - 0.24, ym + 0.24, zt0 + 2.26, zt0 + 2.44, 57)
        add_box(bm_t, cx0, cx1, cy0, cy1, z_top - 0.24, z_top, 0)

    esc = cores["escalera_presurizada"]
    ex0, ex1, ey0, ey1 = esc["x_range"][0] + 0.24, esc["x_range"][1] - 0.24, esc["y_range"][0] + 0.24, esc["y_range"][1] - 0.24
    ymid = (ey0 + ey1) * 0.5
    # ARMONIZACION 12-CORTE X NUCLEO: Escalera continua desde SS (-2.80) hasta P13 (+42.44) + tramo P13 -> Terraza (+47.01) + acceso Sala Maquinas (+50.13)!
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
        # PIN #5: SIN BALCONES SUR! Recortamos la losa alrededor de la abertura vertical central Sur (btx0..btx1, y_s..bty1)!
        add_box(bm_t, x_min, x_max, bty1, y_gl, z_bot, z_fl, 0)
        add_box(bm_t, x_min, btx0, y_s, bty1, z_bot, z_fl, 0)
        add_box(bm_t, btx1, x_max, y_s, bty1, z_bot, z_fl, 0)
        add_box(bm_t, x_min, x_bal_b_end, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_t, x_bal_a_beg, x_max, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_t, x_bal_b_end, x_bal_a_beg, y_gl - 0.40, y_gl + 0.04, z_fl - 0.40, z_fl, 0)

    for i in range(1, 14):
        z0, z1 = npt[f"P{i}"], npt[f"P{i}"] + 2.74
        z_ceil = z0 + step_z - 0.40

        add_box(bm_t, x_min + 0.18, x_max - 0.18, btec["y_range"][1], y_gl - 0.04, z0, z0 + 0.03, 6)
        add_box(bm_t, x_min + 0.18, btec["x_range"][0] - 0.05, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)
        add_box(bm_t, btec["x_range"][1] + 0.05, x_max - 0.18, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)

        for pts in interior_wall_polys:
            add_poly(bm_t, pts, z0 + 0.03, z1 + 0.02, 7)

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
        # PIN #5: Abertura vertical limpia en fachada Sur (sin losa ni antepecho de balcon en X=btx0..btx1, Y=0..4.19)!
        # Solo condensadoras exteriores de AA compactas centradas limpias en X=13.12..14.68 (cero solape con escalera X=14.85!)
        for ax_s in (13.12, 13.94):
            add_box(bm_t, ax_s, ax_s + 0.74, 3.74, 4.10, z0 + 0.18, z0 + 0.78, 56)
            add_box(bm_t, ax_s + 0.10, ax_s + 0.50, 3.71, 3.74, z0 + 0.25, z0 + 0.68, 3)
            add_box(bm_t, ax_s + 0.06, ax_s + 0.68, 3.74, 4.12, z0 + 0.14, z0 + 0.18, 3)
        for x_ac0, x_ac1, x_fan in [(btx0 + 0.02, btx0 + 0.38, btx0 + 0.38), (btx1 - 0.38, btx1 - 0.02, btx1 - 0.40)]:
            add_box(bm_t, x_ac0, x_ac1, 1.05, 1.95, z0 + 0.18, z0 + 0.80, 56)
            add_box(bm_t, x_fan, x_fan + 0.02, 1.22, 1.72, z0 + 0.26, z0 + 0.70, 3)
            add_box(bm_t, x_ac0, x_ac1, 1.05, 1.95, z0 + 0.14, z0 + 0.18, 3)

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

            # 1) COCINA V120 (PIN #4): Mesada continua con VUELTA PERFECTA DE 90 GRADOS por el muro Norte hasta la HELADERA DE GRAN PORTE!
            # Tramo espina central (X_A=14.55..15.17, Y=10.68..13.50) + esquina monolitica 90 grados Norte (X_A=14.55..15.54, Y=13.50..14.16)!
            add_box_u(is_a, 14.55, 15.17, 10.68, 13.50, z0 + 0.03, z0 + 0.86, 9)   # bajomesada espina
            add_box_u(is_a, 14.55, 15.17, 10.68, 13.50, z0 + 0.86, z0 + 0.91, 8)   # mesada granito espina
            # Vuelta de 90 grados continua e ininterrumpida pegada al muro Norte (Y=13.50..14.16) hasta empalmar con heladera (X_A=15.54)!
            add_box_u(is_a, 14.55, 15.54, 13.50, 14.16, z0 + 0.03, z0 + 0.86, 9)   # bajomesada vuelta 90 grados Norte
            add_box_u(is_a, 14.55, 15.54, 13.50, 14.16, z0 + 0.86, z0 + 0.91, 8)   # mesada granito continua 90 grados hasta heladera!
            add_box_u(is_a, 14.55, 15.54, 14.12, 14.16, z0 + 0.91, z0 + 1.01, 8)   # zocalo / respaldo piedra 90 grados
            # Alacena superior en L acompañando la vuelta 90 grados (despejando ventana V3)
            add_box_u(is_a, 14.55, 14.92, 10.68, 13.78, z0 + 1.56, z0 + 2.42, 9)   # alacena espina
            add_box_u(is_a, 14.55, 15.54, 13.78, 14.16, z0 + 2.12, z0 + 2.42, 9)   # cenefa/alacena alta sobre V3 hasta heladera
            # Bacha doble (desplazada ligeramente al Sur para dejar libre toda la esquina 90 grados!) + anafe + campana
            add_box_u(is_a, 14.62, 15.08, 12.15, 13.00, z0 + 0.90, z0 + 0.925, 10) # bacha doble acero
            add_box_u(is_a, 14.60, 14.70, 12.54, 12.60, z0 + 0.92, z0 + 1.24, 10)  # griferia monocomando
            add_box_u(is_a, 14.62, 15.08, 10.95, 11.75, z0 + 0.91, z0 + 0.935, 3)  # anafe 4 hornallas
            add_box_u(is_a, 14.56, 15.06, 10.93, 11.77, z0 + 1.54, z0 + 1.70, 10)  # campana extractora acero

            # HELADERA DE GRAN PORTE (Side-by-Side 0.82 x 0.74 x 2.04m) a plomo con fin de vuelta 90 grados (X_A=15.54..16.36, Y=13.42..14.16)!
            add_box_u(is_a, 15.54, 16.36, 13.42, 14.16, z0 + 0.03, z0 + 2.04, 10)  # cuerpo inox Side-by-Side
            add_box_u(is_a, 15.56, 15.94, 13.39, 13.42, z0 + 0.06, z0 + 2.01, 10)  # hoja freezer izquierda
            add_box_u(is_a, 15.96, 16.34, 13.39, 13.42, z0 + 0.06, z0 + 2.01, 10)  # hoja heladera derecha
            add_box_u(is_a, 15.66, 15.84, 13.37, 13.40, z0 + 1.05, z0 + 1.48, 44)  # dispenser hielo/agua negro
            add_box_u(is_a, 15.90, 15.93, 13.35, 13.39, z0 + 0.85, z0 + 1.55, 3)   # manija izq
            add_box_u(is_a, 15.97, 16.00, 13.35, 13.39, z0 + 0.85, z0 + 1.55, 3)   # manija der
            add_box_u(is_a, 15.54, 16.36, 13.42, 14.16, z0 + 2.06, z0 + 2.42, 9)   # mueble sobre-heladera

            # Mesada envolvente Sur + Columna Horno & Microondas empotrados (X_A=14.55..16.16, Y=10.05..10.68)
            add_box_u(is_a, 14.55, 15.17, 10.05, 10.68, z0 + 0.03, z0 + 2.42, 9)
            add_box_u(is_a, 15.17, 16.16, 10.05, 10.68, z0 + 0.03, z0 + 2.42, 9)
            add_box_u(is_a, 15.26, 16.06, 10.66, 10.71, z0 + 0.80, z0 + 1.40, 44)  # horno empotrado
            add_box_u(is_a, 15.32, 16.00, 10.71, 10.74, z0 + 1.30, z0 + 1.34, 10)  # tirador horno
            add_box_u(is_a, 15.26, 16.06, 10.66, 10.71, z0 + 1.46, z0 + 1.88, 44)  # microondas empotrado

            # Despensero / columna de guardado de cocina en nicho SE (X_A=17.21..17.93, Y=10.05..10.90)
            add_box_u(is_a, 17.21, 17.93, 10.06, 10.90, z0 + 0.03, z0 + 2.42, 52)
            add_box_u(is_a, 17.19, 17.22, 10.12, 10.84, z0 + 0.90, z0 + 1.50, 3)

            # ISLA / BARRA DESAYUNADORA AMPLIADA (2.50 m) CON 3 BANQUETAS MUY COMODAS (Y=10.92..13.42)!
            add_box_u(is_a, 17.21, 17.88, 10.92, 13.42, z0 + 0.03, z0 + 0.86, 9)   # base mueble isla con guardado
            add_box_u(is_a, 17.18, 18.14, 10.90, 13.44, z0 + 0.86, z0 + 0.93, 8)   # tapa piedra voladizo rodillas
            for sy_b in (11.38, 12.17, 12.96):                                      # 3 BANQUETAS COMODAS (paso 0.79m!)
                add_cyl_u(is_a, 18.28, sy_b, z0 + 0.03, z0 + 0.65, 0.035, 8, 3)    # pata central metal
                add_cyl_u(is_a, 18.28, sy_b, z0 + 0.03, z0 + 0.06, 0.19, 8, 3)     # base circular
                add_cyl_u(is_a, 18.28, sy_b, z0 + 0.65, z0 + 0.72, 0.21, 8, 49)    # asiento tapizado
                add_box_u(is_a, 18.42, 18.48, sy_b - 0.18, sy_b + 0.18, z0 + 0.72, z0 + 0.96, 49)  # respaldo banqueta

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

            # 8) DORMITORIO MASTER EN SUITE (X_A=23.35..28.13, Y=1.75..5.15) + VESTIDOR DOBLE (21.25..23.25)!
            # Cama King-Size (2.00 x 2.05m) contra muro Sur + 2 mesas de luz + mueble TV
            add_box_u(is_a, 24.75, 26.85, 1.85, 3.92, z0 + 0.03, z0 + 0.34, 52)   # base cama King
            add_box_u(is_a, 24.80, 26.80, 1.90, 3.88, z0 + 0.34, z0 + 0.60, 50)   # colchon King
            add_box_u(is_a, 24.80, 26.80, 3.10, 3.88, z0 + 0.60, z0 + 0.64, 51)   # pie de cama textil
            add_box_u(is_a, 24.95, 25.72, 1.96, 2.40, z0 + 0.60, z0 + 0.74, 50)   # almohada izq
            add_box_u(is_a, 25.88, 26.65, 1.96, 2.40, z0 + 0.60, z0 + 0.74, 50)   # almohada der
            add_box_u(is_a, 24.15, 27.45, 1.80, 1.90, z0 + 0.03, z0 + 1.25, 52)   # respaldo ancho cabecera
            add_box_u(is_a, 24.15, 24.68, 1.90, 2.42, z0 + 0.03, z0 + 0.56, 52)   # mesa luz izq
            add_box_u(is_a, 26.92, 27.45, 1.90, 2.42, z0 + 0.03, z0 + 0.56, 52)   # mesa luz der
            add_box_u(is_a, 24.80, 26.80, 4.66, 5.08, z0 + 0.03, z0 + 0.68, 52)   # comoda / mueble TV Master
            add_box_u(is_a, 25.10, 26.50, 5.04, 5.10, z0 + 1.05, z0 + 1.88, 44)   # TV Master
            # GRANDES PLACARDS DOBLES EN VESTIDOR MASTER (X_A=21.25..23.25, Y=1.80..5.05, altura 2.56m!)
            add_box_u(is_a, 21.30, 21.92, 1.85, 4.95, z0 + 0.03, z0 + 2.56, 52)   # placard gigante Oeste vestidor
            add_box_u(is_a, 22.62, 23.22, 1.85, 4.95, z0 + 0.03, z0 + 2.56, 52)   # placard gigante Este vestidor
            for py_v in (2.62, 3.40, 4.18):
                add_box_u(is_a, 21.91, 21.94, py_v - 0.015, py_v + 0.015, z0 + 0.10, z0 + 2.50, 3)
                add_box_u(is_a, 22.60, 22.63, py_v - 0.015, py_v + 0.015, z0 + 0.10, z0 + 2.50, 3)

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

            # 10) BALCON V124 (PIN #1): Parrilla exterior y lateral 100% en MISMO MATERIAL Y COLOR MARFIL (#EDE6DB, mat 0) que el edificio!
            add_box_u(is_a, 15.52, 15.68, 14.40, 17.26, z0, z_ceil, 0)
            # Lavamanos / bacha exterior pegado a pared de cocina (lado Sur del modulo parrilla, Y=14.42..15.76)
            add_box_u(is_a, 15.68, 16.38, 14.42, 15.76, z0, z0 + 0.85, 0)         # mueble bajomesada revestido marfil edificio
            add_box_u(is_a, 15.68, 16.40, 14.42, 15.76, z0 + 0.85, z0 + 0.91, 8)  # mesada granito exterior
            add_box_u(is_a, 15.80, 16.26, 14.78, 15.40, z0 + 0.90, z0 + 0.93, 10) # bacha lavamanos acero
            add_box_u(is_a, 15.72, 15.80, 15.05, 15.13, z0 + 0.92, z0 + 1.24, 10) # griferia lavamanos balcon
            # PARRILLA HACIA AFUERA DEL BALCON (lado Norte exterior, Y=15.76..17.18) en revoque marfil uniforme!
            add_box_u(is_a, 15.68, 16.40, 15.76, 17.18, z0, z0 + 0.90, 0)
            add_box_u(is_a, 15.74, 16.42, 15.86, 17.08, z0 + 0.90, z0 + 1.56, 11)
            add_box_u(is_a, 15.78, 16.36, 15.92, 17.02, z0 + 0.96, z0 + 1.00, 10)
            add_box_u(is_a, 15.68, 16.40, 15.76, 17.18, z0 + 1.56, z_ceil, 0)
            # Cierre exterior marfil uniforme en cara Norte visible de la parrilla (PIN #1)
            add_box_u(is_a, 15.52, 16.42, 17.16, 17.26, z0, z_ceil, 0)
            # Barra exterior balcon + 2 banquetas
            add_box_u(is_a, 17.50, 18.38, 14.60, 16.70, z0 + 0.86, z0 + 0.94, 8)
            add_box_u(is_a, 17.58, 18.30, 14.68, 16.62, z0, z0 + 0.86, 9)
            for sy_eb in (15.20, 16.10):
                add_cyl_u(is_a, 18.66, sy_eb, z0, z0 + 0.66, 0.18, 8, 35)
            # PIN #6: DISTRIBUCION ALEATORIA DETERMINISTA EN CADA BALCON (P1-P13, A y B):
            # muebles de relax, sillones, mesas circulares y rectangulares de distintos tamanos y macetas con plantas!
            brng = random.Random(12200 + i * 31 + (0 if is_a else 1))
            # Comedor exterior de balcon (varia mesa rectangular / circular segun piso y unidad)
            if brng.random() < 0.55:
                mw = brng.uniform(1.85, 2.30)
                md = brng.uniform(0.92, 1.08)
                mcx = brng.uniform(20.65, 21.15)
                add_box_u(is_a, mcx - mw * 0.5, mcx + mw * 0.5, 15.82 - md * 0.5, 15.82 + md * 0.5, z0 + 0.72, z0 + 0.78, 52)
                add_box_u(is_a, mcx - mw * 0.42, mcx + mw * 0.42, 15.82 - md * 0.40, 15.82 + md * 0.40, z0, z0 + 0.72, 3)
                for sx_ec in (mcx - mw * 0.26, mcx + mw * 0.26):
                    for sy_ec in (15.82 - md * 0.5 - 0.34, 15.82 + md * 0.5 + 0.34):
                        add_box_u(is_a, sx_ec - 0.20, sx_ec + 0.20, sy_ec - 0.18, sy_ec + 0.18, z0, z0 + 0.46, 35)
            else:
                mr = brng.uniform(0.62, 0.78)
                mcx = brng.uniform(20.55, 21.20)
                add_cyl_u(is_a, mcx, 15.82, z0 + 0.72, z0 + 0.78, mr, 12, 52)
                add_cyl_u(is_a, mcx, 15.82, z0, z0 + 0.72, 0.08, 8, 3)
                for ang_s in (0.4, 1.97, 3.54, 5.11):
                    scx = mcx + math.cos(ang_s) * (mr + 0.34)
                    scy = 15.82 + math.sin(ang_s) * (mr + 0.34)
                    add_box_u(is_a, scx - 0.20, scx + 0.20, scy - 0.18, scy + 0.18, z0, z0 + 0.46, 49)

            # Living exterior de relax + 2 poltronas modernas + mesa circular o rectangular aleatoria
            add_box_u(is_a, 24.55, 26.95, 14.66, 15.44, z0, z0 + 0.42, 35)
            add_box_u(is_a, 24.55, 26.95, 14.66, 14.86, z0 + 0.42, z0 + 0.78, 35)
            if brng.random() < 0.5:
                tr_m = brng.uniform(0.36, 0.50)
                add_cyl_u(is_a, 25.75, 15.92, z0 + 0.32, z0 + 0.37, tr_m, 12, 52)
                add_cyl_u(is_a, 25.75, 15.92, z0, z0 + 0.32, 0.06, 8, 3)
            else:
                mw_l = brng.uniform(0.95, 1.28)
                add_box_u(is_a, 25.75 - mw_l * 0.5, 25.75 + mw_l * 0.5, 15.64, 16.22, z0 + 0.30, z0 + 0.36, 52)
                add_box_u(is_a, 25.75 - mw_l * 0.42, 25.75 + mw_l * 0.42, 15.72, 16.14, z0, z0 + 0.30, 3)
            for cx0, cx1 in [(24.80, 25.58), (26.02, 26.80)]:
                for lx_c in (cx0 + 0.03, cx1 - 0.07):
                    for ly_c in (16.44, 17.04):
                        add_box_u(is_a, lx_c, lx_c + 0.04, ly_c, ly_c + 0.04, z0, z0 + 0.34, 3)
                add_box_u(is_a, cx0 + 0.02, cx1 - 0.02, 16.42, 17.10, z0 + 0.28, z0 + 0.34, 3)
                add_box_u(is_a, cx0, cx0 + 0.07, 16.42, 17.10, z0 + 0.34, z0 + 0.62, 52)
                add_box_u(is_a, cx1 - 0.07, cx1, 16.42, 17.10, z0 + 0.34, z0 + 0.62, 52)
                add_box_u(is_a, cx0 + 0.07, cx1 - 0.07, 16.44, 17.04, z0 + 0.34, z0 + 0.48, 49)
                add_box_u(is_a, cx0 + 0.07, cx1 - 0.07, 16.92, 17.10, z0 + 0.46, z0 + 0.84, 49)
            # Macetas aleatorias con plantas tropicales en cada balcon (3-4 por unidad)
            plant_slots = [(27.65, 16.82), (27.65, 14.82), (23.75, 16.85), (19.05, 16.82), (22.95, 14.80)]
            for px_pl, py_pl in brng.sample(plant_slots, k=brng.randint(3, 4)):
                pr_p = brng.uniform(0.18, 0.26)
                ph_p = brng.uniform(0.36, 0.56)
                add_cyl_u(is_a, px_pl, py_pl, z0, z0 + ph_p, pr_p, 8, 48 if brng.random() < 0.6 else 42)
                add_cyl_u(is_a, px_pl, py_pl, z0 + ph_p, z0 + ph_p + brng.uniform(0.55, 1.05), pr_p * 1.45, 7, 30 if brng.random() < 0.5 else 47)

        # 11) DORMITORIO 3 + BANO 3 (coordenadas exactas asimetricas por nucleo escalera/ascensor servicio!)
        # --- UNIDAD A: Dorm 3 (17.48..21.15, Y=0.22..2.86) + Bano 3 (17.48..19.85, Y=2.98..4.15) ---
        add_box(bm_t, 17.65, 19.55, 0.34, 1.54, z0 + 0.03, z0 + 0.30, 52)         # cama Dorm 3 A
        add_box(bm_t, 17.70, 19.50, 0.38, 1.50, z0 + 0.30, z0 + 0.54, 50)         # colchon
        add_box(bm_t, 17.70, 18.18, 0.46, 1.42, z0 + 0.54, z0 + 0.66, 50)         # almohadas
        add_box(bm_t, 17.58, 17.68, 0.30, 1.58, z0 + 0.03, z0 + 1.12, 52)         # respaldo
        add_box(bm_t, 20.42, 21.08, 0.32, 2.74, z0 + 0.03, z0 + 2.56, 52)         # GRAN PLACARD Dorm 3 A!
        # Bano 3 A (Vanitory + Inodoro + BIDET + Ducha)
        add_box(bm_t, 19.22, 19.80, 3.04, 3.92, z0 + 0.45, z0 + 0.86, 52)         # vanitory Bano 3 A
        add_box(bm_t, 18.48, 18.88, 3.04, 3.54, z0 + 0.03, z0 + 0.42, 48)         # inodoro Bano 3 A
        add_box(bm_t, 18.02, 18.38, 3.04, 3.52, z0 + 0.03, z0 + 0.41, 48)         # BIDET Bano 3 A!
        add_box(bm_t, 17.52, 17.98, 3.04, 4.10, z0 + 0.03, z0 + 0.09, 48)         # ducha Bano 3 A

        # --- UNIDAD B: Dorm 3 (7.80..11.35, Y=0.22..3.41) + Bano 3 (8.80..10.60, Y=3.55..6.70) ---
        add_box(bm_t, 9.25, 11.15, 0.34, 1.54, z0 + 0.03, z0 + 0.30, 52)          # cama Dorm 3 B
        add_box(bm_t, 9.30, 11.10, 0.38, 1.50, z0 + 0.30, z0 + 0.54, 50)          # colchon
        add_box(bm_t, 10.62, 11.10, 0.46, 1.42, z0 + 0.54, z0 + 0.66, 50)         # almohadas
        add_box(bm_t, 11.12, 11.22, 0.30, 1.58, z0 + 0.03, z0 + 1.12, 52)         # respaldo
        add_box(bm_t, 7.86, 8.52, 0.32, 3.15, z0 + 0.03, z0 + 2.56, 52)           # GRAN PLACARD Dorm 3 B!
        # Bano 3 B (Vanitory + Inodoro + BIDET + Ducha)
        add_box(bm_t, 8.86, 9.42, 3.65, 4.55, z0 + 0.45, z0 + 0.86, 52)           # vanitory Bano 3 B
        add_box(bm_t, 9.85, 10.45, 3.85, 4.25, z0 + 0.03, z0 + 0.42, 48)          # inodoro Bano 3 B
        add_box(bm_t, 9.85, 10.45, 4.48, 4.86, z0 + 0.03, z0 + 0.41, 48)          # BIDET Bano 3 B!
        add_box(bm_t, 8.86, 10.52, 5.45, 6.55, z0 + 0.03, z0 + 0.09, 48)          # ducha Bano 3 B
        add_box(bm_t, 8.86, 9.95, 5.42, 5.46, z0 + 0.09, z0 + 2.08, 4)            # mampara ducha Bano 3 B

    # 1D. TERRAZA P14 (PIN #1: TECHO SOBRE HALL DE ASCENSORES + PUERTA DE VIDRIO CON SALIDA A AZOTEA Y PISCINA!)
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
    y_tz_n = p["borde_norte_exterior_y"]
    add_box(bm_t, x_min, x_max, y_tz_n - 0.03, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_min, x_min + 0.03, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_t, x_max - 0.03, x_max, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    # PIN #2: Baranda de cristal laminado puro DE PUNTA A PUNTA en borde Sur de Terraza P14 (h=1.11m, cero barrotes!)
    add_box(bm_t, x_min, x_max, 0.46, 0.49, z_tz, z_tz + rail_h, 4)
    for skey in ("semicubierto_este", "semicubierto_oeste"):
        for cx, cy in tz[skey]["columnas_circulares"]:
            add_cyl_fast(bm_t, cx, cy, z_tz, z_rem - 0.28, 0.15, 12, 0)
    for zkey in ("salon_o_gym_este", "quincho_oeste"):
        zb = tz[zkey]
        zx0, zx1, zy0, zy1 = zb["x_range"][0], zb["x_range"][1], zb["y_range"][0], zb["y_range"][1]
        add_box(bm_t, zx0, zx1, zy0, zy0 + 0.22, z_tz, z_rem - 0.28, 0)
        if zkey == "quincho_oeste":
            # PIN #4 V127: Gran abertura Oeste del Quincho con TABIQUE DE PARED INFERIOR (h=1.05 m) + vidrio panoramico arriba!
            add_box(bm_t, zx0, zx0 + 0.20, zy0, 2.80, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0, zx0 + 0.20, 6.00, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0, zx0 + 0.20, 2.80, 6.00, z_tz, z_tz + 1.05, 0)         # tabique pared inferior Oeste (PIN #4)
            add_box(bm_t, zx0 - 0.02, zx0 + 0.22, 2.80, 6.00, z_tz + 1.03, z_tz + 1.08, 8)  # alfeizar piedra
            add_box(bm_t, zx0, zx0 + 0.20, 2.80, 6.00, z_tz + 2.48, z_rem - 0.28, 0)
            add_box(bm_t, zx0 + 0.06, zx0 + 0.14, 2.80, 6.00, z_tz + 1.08, z_tz + 2.48, 5)
            add_box(bm_t, zx0 + 0.02, zx0 + 0.18, 2.80, 6.00, z_tz + 1.08, z_tz + 1.13, 3)
            add_box(bm_t, zx0 + 0.02, zx0 + 0.18, 2.80, 6.00, z_tz + 2.45, z_tz + 2.50, 3)
            for my_q in (2.82, 3.88, 4.94, 5.98):
                add_box(bm_t, zx0 + 0.02, zx0 + 0.18, my_q - 0.03, my_q + 0.03, z_tz + 1.08, z_tz + 2.50, 3)
            # Puerta de acceso real en muro Este del quincho_oeste (X=10.25..10.45, Y=2.35..3.35)
            add_box(bm_t, zx1 - 0.20, zx1, zy0, 2.35, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.20, zx1, 3.35, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.20, zx1, 2.35, 3.35, z_tz + 2.24, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.16, zx1 - 0.04, 2.35, 2.41, z_tz, z_tz + 2.24, 3)
            add_box(bm_t, zx1 - 0.16, zx1 - 0.04, 3.29, 3.35, z_tz, z_tz + 2.24, 3)
            add_box(bm_t, zx1 - 0.16, zx1 - 0.04, 2.35, 3.35, z_tz + 2.18, z_tz + 2.24, 3)
            add_box(bm_t, zx1 - 0.12, zx1 - 0.08, 2.41, 3.29, z_tz + 0.04, z_tz + 2.18, 5)
            add_box(bm_t, zx1 - 0.06, zx1 - 0.02, 2.48, 2.52, z_tz + 0.88, z_tz + 1.38, 10)
            # PIN #5 V127: Gran abertura Norte del Quincho con TABIQUE DE PARED INFERIOR (h=1.05 m) + vidrio superior panoramico!
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.20, zy1, z_tz, z_tz + 1.05, 0)    # tabique pared inferior Norte (PIN #5)
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.22, zy1 + 0.02, z_tz + 1.03, z_tz + 1.08, 8)  # alfeizar piedra
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 1.08, z_rem - 0.32, 5)
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.08, zy1 + 0.02, z_tz + 1.08, z_tz + 1.13, 3)
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.08, zy1 + 0.02, z_rem - 0.34, z_rem - 0.28, 3)
            for k in range(5):
                mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
                add_box(bm_t, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz + 1.08, z_rem - 0.28, 3)
        else:
            # PIN #2: Puerta real de acceso al Gym en muro Oeste (X=20.15, Y=2.85..3.85)!
            add_box(bm_t, zx0, zx0 + 0.20, zy0, 2.85, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0, zx0 + 0.20, 3.85, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx0, zx0 + 0.20, 2.85, 3.85, z_tz + 2.24, z_rem - 0.28, 0)
            add_box(bm_t, zx0 + 0.04, zx0 + 0.16, 2.85, 2.91, z_tz, z_tz + 2.24, 3)
            add_box(bm_t, zx0 + 0.04, zx0 + 0.16, 3.79, 3.85, z_tz, z_tz + 2.24, 3)
            add_box(bm_t, zx0 + 0.04, zx0 + 0.16, 2.85, 3.85, z_tz + 2.18, z_tz + 2.24, 3)
            add_box(bm_t, zx0 + 0.08, zx0 + 0.12, 2.91, 3.79, z_tz + 0.04, z_tz + 2.18, 5)
            add_box(bm_t, zx0 + 0.00, zx0 + 0.04, 2.98, 3.02, z_tz + 0.88, z_tz + 1.38, 10)
            # PIN #11: Gran abertura vidriada panoramica en fachada Este del Gym (X=27.38, Y=2.60..5.90)!
            add_box(bm_t, zx1 - 0.20, zx1, zy0, 2.60, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.20, zx1, 5.90, zy1, z_tz, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.20, zx1, 2.60, 5.90, z_tz + 2.48, z_rem - 0.28, 0)
            add_box(bm_t, zx1 - 0.14, zx1 - 0.06, 2.60, 5.90, z_tz + 0.04, z_tz + 2.48, 5)
            for my_g in (2.62, 3.71, 4.80, 5.88):
                add_box(bm_t, zx1 - 0.18, zx1 - 0.02, my_g - 0.03, my_g + 0.03, z_tz, z_tz + 2.50, 3)
            add_box(bm_t, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.32, 5)
            for k in range(5):
                mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
                add_box(bm_t, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.28, 3)
    # PIN #6 y PIN #7 V127: Removidas la parrilla y mesada anteriores en quincho_oeste; sustituidas por UNA MESADA LARGA CONTINUA contra la pared Sur (7.45 m)!
    add_box(bm_t, 2.40, 9.85, 0.68, 1.32, z_tz, z_tz + 0.86, 52)             # mueble bajomesada largo continuo roble (puerta Este Y=2.35 libre!)
    add_box(bm_t, 2.38, 9.87, 0.68, 1.36, z_tz + 0.86, z_tz + 0.92, 8)       # mesada piedra larga continua (7.49 m!)
    for k_mq in range(12):
        qx_d = 2.52 + k_mq * 0.61
        add_box(bm_t, qx_d, qx_d + 0.02, 1.31, 1.34, z_tz + 0.08, z_tz + 0.82, 3)  # juntas puertas bajomesada

    # PIN #8 V127 (X=16.90, Y=1.83): GRAN PARRILLA CONTRA COLUMNA/MURO OESTE DE BANOS (X=16.90) + MESADA LATERAL CON PILETA DE LAVADO!
    add_box(bm_t, 15.80, 16.90, 0.66, 2.52, z_tz, z_tz + 0.90, 0)            # base gran parrilla (revoque marfil edificio)
    add_box(bm_t, 15.84, 16.86, 0.80, 2.38, z_tz + 0.90, z_tz + 1.66, 11)    # hogar refractario profundo (1.58 m boca!)
    add_box(bm_t, 15.90, 16.80, 0.88, 2.30, z_tz + 0.97, z_tz + 1.01, 10)    # gran emparrillado acero inoxidable
    add_cyl_fast(bm_t, 15.77, 2.36, z_tz + 1.18, z_tz + 1.30, 0.11, 10, 3)   # volante elevador parrilla
    add_box(bm_t, 15.80, 16.90, 0.66, 2.52, z_tz + 1.66, z_rem - 0.28, 0)    # campana y conducto gran parrilla hasta losa
    # Mesada lateral con pileta de lavado adosada al lado Oeste de la gran parrilla (X=13.55..15.80, Y=0.66..1.34)!
    add_box(bm_t, 13.55, 15.80, 0.66, 1.32, z_tz, z_tz + 0.86, 52)           # mueble bajomesada lateral madera
    add_box(bm_t, 13.53, 15.80, 0.66, 1.36, z_tz + 0.86, z_tz + 0.92, 8)     # mesada piedra lateral
    add_box(bm_t, 14.15, 14.90, 0.78, 1.24, z_tz + 0.89, z_tz + 0.93, 10)    # pileta de lavado acero inoxidable
    add_box(bm_t, 14.50, 14.55, 0.70, 0.82, z_tz + 0.92, z_tz + 1.24, 10)    # griferia pico alto inox
    add_box(bm_t, 14.50, 14.55, 0.80, 0.96, z_tz + 1.20, z_tz + 1.24, 10)
    add_box(bm_t, 16.90, 20.15, 0.46, 0.66, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 16.90, 17.08, 0.46, 2.70, z_tz, z_rem - 0.28, 0)
    add_box(bm_t, 18.45, 18.60, 0.46, 2.70, z_tz, z_rem - 0.28, 7)
    add_box(bm_t, 19.97, 20.15, 0.46, 2.70, z_tz, z_rem - 0.28, 0)
    cf = tz["cabina_filtro_pileta"]
    add_box(bm_t, cf["x_range"][0], cf["x_range"][1], cf["y_range"][0], cf["y_range"][1], z_tz, z_rem - 0.28, 0)

    # Cubierta solida Sur (Y=0.46..6.95) — PIN #1 y PIN #2: REMOVIDOS el techo cobertor central y la abertura de vidrio entre ascensores!
    # El espacio central entre ascensor B (X=9.92) y ascensor A (X=18.98) queda 100% ABIERTO hacia la azotea y piscina.
    add_box(bm_t, x_min, x_max, 0.46, 6.95, z_rem - 0.28, z_rem, 0)
    # PIN #5: Pequenas mamparas de vidrio en el borde Norte de ambos ascensores de azotea (cuerpo B y cuerpo A) para proteccion contra intemperie!
    # Cuerpo B: X=6.15..7.78, Y=9.90..9.96 (pasa exacto por PIN #5 X=7.314, Y=9.915); Cuerpo A espejo: X=21.13..22.76, Y=9.90..9.96!
    for mx0, mx1, wx_ret in [(6.15, 7.78, 6.15), (21.13, 22.76, 22.70)]:
        add_box(bm_t, mx0 + 0.04, mx1 - 0.04, 9.91, 9.95, z_tz + 0.05, z_rem - 0.33, 5)  # cristal laminado mampara
        add_box(bm_t, mx0, mx1, 9.89, 9.97, z_tz, z_tz + 0.05, 3)                        # zocalo aluminio inferior
        add_box(bm_t, mx0, mx1, 9.89, 9.97, z_rem - 0.33, z_rem - 0.28, 3)               # cabezal aluminio superior
        add_box(bm_t, mx0, mx0 + 0.05, 9.89, 9.97, z_tz, z_rem - 0.28, 3)                # parante izquierdo
        add_box(bm_t, mx1 - 0.05, mx1, 9.89, 9.97, z_tz, z_rem - 0.28, 3)                # parante derecho
        # Aleta lateral corta (0.30 m) contra viento lateral en el extremo libre de la mampara
        add_box(bm_t, wx_ret, wx_ret + 0.06, 9.65, 9.97, z_tz, z_rem - 0.28, 3)
        add_box(bm_t, wx_ret + 0.01, wx_ret + 0.05, 9.66, 9.91, z_tz + 0.05, z_rem - 0.33, 5)

    for k in range(5):
        ang = k * (math.pi * 0.5 / 5.0)
        cy = 0.46 - math.cos(ang) * 0.35 + 0.35
        cz = z_rem - 0.55 + math.sin(ang) * 0.55
        add_box(bm_t, x_min, x_max, cy - 0.14, cy + 0.14, cz - 0.14, cz + 0.14, 0)
    # Semicubiertos laterales Oeste (x_min..7.76) y Este (21.15..x_max) cubriendo accesos de ascensores A y B, dejando centro 100% abierto!
    add_box(bm_t, x_min, 7.78, 9.95, 10.18, z_rem - 0.26, z_rem, 0)
    add_box(bm_t, 21.13, x_max, 9.95, 10.18, z_rem - 0.26, z_rem, 0)
    add_box(bm_t, x_min, x_min + 0.24, 6.95, 10.18, z_rem - 0.26, z_rem, 0)
    add_box(bm_t, x_max - 0.24, x_max, 6.95, 10.18, z_rem - 0.26, z_rem, 0)
    for bx_s in range(0, 12):
        vx = x_min + 0.65 + bx_s * 0.68
        if vx < 7.65:
            add_box(bm_t, vx, vx + 0.10, 6.95, 9.95, z_rem - 0.20, z_rem - 0.04, 2)
    for bx_s in range(0, 12):
        vx = 21.25 + bx_s * 0.68
        if vx < x_max - 0.35:
            add_box(bm_t, vx, vx + 0.10, 6.95, 9.95, z_rem - 0.20, z_rem - 0.04, 2)
    # PIN #3 V128 (X=15.42, Y=6.95, Z=50.12): SALA DE MAQUINAS DE ASCENSORES + TANQUE AMPLIADA CUBRIENDO AMBOS ASCENSORES (X=7.75..21.15, Y=3.60..10.06)!
    # Cuerpo unificado de Sala de Maquinas cubriendo ascensor_b (7.75..9.92), nucleo central y ascensor_a (18.98..21.15)
    add_box(bm_t, 7.75, 21.15, 6.80, 10.06, z_rem, z_rem + 3.45, 0)         # sala de maquinas ambos ascensores principales
    add_box(bm_t, 7.65, 21.25, 6.72, 10.14, z_rem + 3.35, z_rem + 3.60, 0)  # cornisa/remate sala de maquinas
    # Rejillas de ventilacion tecnica y puerta de acceso mantenimiento en fachada Norte/Sur de sala de maquinas
    for vx_m in (8.85, 14.45, 20.05):
        add_box(bm_t, vx_m - 0.65, vx_m + 0.65, 10.03, 10.10, z_rem + 1.95, z_rem + 2.75, 3)
    add_box(bm_t, 13.85, 15.05, 6.76, 6.84, z_rem + 0.05, z_rem + 2.18, 3)  # puerta metalica tecnica sala de maquinas
    # Bloque superior de Tanque de Reserva + sobre-recorrido escalera/servicio (X=10.66..19.83, Y=3.60..6.85, hasta z_tanq=+55.67!)
    add_box(bm_t, 10.66, 19.83, 3.60, 6.85, z_rem, z_tanq, 0)
    add_box(bm_t, 10.56, 19.93, 3.52, 6.93, z_tanq - 0.22, z_tanq + 0.08, 0)

    # Gym P14 (2 cintas)
    zg = z_tz
    add_box(bm_t, 20.38, 27.16, 0.70, 6.72, zg, zg + 0.03, 15)
    add_box(bm_t, 20.80, 26.80, 0.70, 0.74, zg + 0.15, zg + 2.35, 18)
    for tx in (21.35, 22.75):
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
    # PIN #2: Banco de pesas y rack desplazados al centro del Gym (despejando 100% la nueva puerta de acceso Oeste X=20.15, Y=2.85..3.85!)
    for px in (23.30, 24.70):
        for py in (1.05, 2.05):
            add_box(bm_t, px - 0.04, px + 0.04, py - 0.04, py + 0.04, zg + 0.03, zg + 2.25, 16)
    add_box(bm_t, 23.26, 24.74, 1.01, 1.09, zg + 2.18, zg + 2.26, 16)
    add_box(bm_t, 23.26, 24.74, 2.01, 2.09, zg + 2.18, zg + 2.26, 17)
    add_box(bm_t, 22.95, 25.05, 1.50, 1.55, zg + 1.15, zg + 1.20, 10)
    for dx in (23.05, 24.95):
        add_cyl_fast(bm_t, dx, 1.525, zg + 0.95, zg + 1.40, 0.20, 10, 15)
    for bnx in (23.75, 25.15):
        add_box(bm_t, bnx - 0.22, bnx + 0.22, 1.85, 3.05, zg + 0.03, zg + 0.42, 16)
        add_box(bm_t, bnx - 0.18, bnx + 0.18, 1.80, 3.10, zg + 0.42, zg + 0.50, 15)
    add_box(bm_t, 26.45, 26.95, 1.45, 3.75, zg + 0.03, zg + 0.82, 16)
    for k in range(8):
        add_cyl_fast(bm_t, 26.68, 1.60 + k * 0.28, zg + 0.82, zg + 0.95, 0.08, 8, 10)
    add_box(bm_t, 20.90, 22.70, 2.85, 3.55, zg + 0.03, zg + 0.06, 17)
    add_box(bm_t, 20.90, 22.70, 3.75, 4.25, zg + 0.03, zg + 0.06, 17)

    finish_and_export("SM_Torre_Edmon_Integral_V129", bm_t, mats, col_all, "v112_torre_integral.glb")

    # =========================================================================
    # GLB 2: ENTORNO SUPERIOR V129 (ARMONIZADO CON BASAMENTO Y TORRE V129!)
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

    # PIN #7: CALLE BEATO ROQUE GONZALEZ 100% CONTINUA Y ARMONIZADA EN TODO SU RECORRIDO (CERO DESCONEXION EN Y=-46.5!)
    roque_ctrl = [
        (36.8, -270.0), (36.8, -160.0), (36.8, -76.8), (37.2, -58.0),
        (37.9, -45.0), (38.9, -22.0), (39.8, 0.0), (40.2, 16.5), (40.2, 33.5),
    ]
    roque_pts = subdivide_catmull_rom(roque_ctrl, steps_per_seg=6)
    def z_roque_road(x, y):
        return (street_z_roque(y) if y >= -76.8 else -1.14) + 0.04
    add_mitered_road(bm_e, roque_pts, 3.85, 3.85, z_roque_road, thick=0.28, mat_idx=22)
    # Vereda Oeste continua armonizada a lo largo de todo el frente (sin saltos!)
    vereda_ctrl = [(33.0, -70.0), (33.4, -55.0), (34.1, -45.0), (35.1, -22.0), (35.9, 0.0), (36.3, 16.5), (36.3, 33.5)]
    vereda_pts = subdivide_catmull_rom(vereda_ctrl, steps_per_seg=6)
    add_mitered_road(bm_e, vereda_pts, 1.05, 1.05, lambda x, y: z_roque_road(x, y) + 0.07, thick=0.24, mat_idx=24)
    add_box(bm_e, 35.8, 43.2, 32.5, 34.6, -2.55, -2.18, 24)

    # Interseccion redondeada coherente en Roque Gonzalez & Sargento Cabral (36.8, -76.8)
    add_cyl_fast(bm_e, 36.8, -76.8, -1.42, -1.08, 8.2, 24, 22)
    add_cyl_fast(bm_e, 36.8, -76.8, -1.08, -1.00, 2.2, 16, 23)
    # Sargento Cabral Oeste + Boulevard Parque Paraguayo conectando perfecto con la curva Alberdi (PIN #9)
    add_box(bm_e, -70.0, 36.8, -80.4, -73.2, -1.42, -1.10, 22)
    add_box(bm_e, 36.8, 114.5, -83.8, -78.2, -1.42, -1.10, 22)
    add_box(bm_e, 36.8, 111.5, -75.4, -70.0, -1.42, -1.10, 22)
    add_box(bm_e, 45.0, 108.0, -78.2, -75.4, -1.35, -1.02, 23)

    # PIN #9: VIA CURVA ALBERDI - SARGENTO CABRAL REPARADA EN TODA SU TRAZA CON CURVA SPLINE PERFECTA (pasa por X=134, Y=-130.36!)
    alberdi_ctrl = [
        (106.0, -76.8), (114.5, -79.5), (121.5, -85.0), (127.0, -93.0),
        (131.0, -102.5), (132.9, -113.0), (134.0, -130.4), (135.4, -155.0),
        (136.5, -179.7), (136.5, -245.0), (136.5, -340.0),
    ]
    alberdi_pts = subdivide_catmull_rom(alberdi_ctrl, steps_per_seg=7)
    add_mitered_road(bm_e, alberdi_pts, 3.65, 3.65, lambda x, y: -1.10, thick=0.34, mat_idx=22)
    # Empalme suave de la calzada Norte del boulevard hacia la curva Alberdi
    ramal_n = subdivide_catmull_rom([(106.0, -72.7), (114.0, -74.5), (120.5, -82.0), (125.0, -89.5)], steps_per_seg=5)
    add_mitered_road(bm_e, ramal_n, 2.8, 2.8, lambda x, y: -1.10, thick=0.32, mat_idx=22)
    # Empalme Hernandez limpio hacia el Este desde Alberdi (136.5, -179.7)
    add_box(bm_e, 136.5, 192.0, -183.0, -176.4, -1.42, -1.10, 22)

    # PIN #13: CALLE ROCHA PROLONGADA SIN OBSTACULOS HASTA CALLE ANGEL ACUNA (-69.2, 12.0)!
    paseo_ctrl = [
        (36.2, 32.0), (20.2, 31.8), (0.0, 31.9), (-20.4, 32.0),
        (-42.0, 32.0), (-58.5, 31.6), (-66.5, 26.5), (-69.2, 12.0), (-69.2, 5.7),
    ]
    paseo_pts = subdivide_catmull_rom(paseo_ctrl, steps_per_seg=4)
    add_mitered_road(bm_e, paseo_pts, 2.15, 2.15, lambda x, y: max(terrain_z(x, y), -2.25) + 0.14, thick=0.50, mat_idx=22)
    for k in range(len(paseo_pts) - 1):
        a, b = paseo_pts[k], paseo_pts[k + 1]
        if a[1] >= 31.0 and b[1] >= 31.0:
            za = max(terrain_z(a[0], a[1]), -2.30)
            zb = max(terrain_z(b[0], b[1]), -2.30)
            add_strut_fast(bm_e, Vector((a[0], a[1] + 0.96, za + 0.95)), Vector((b[0], b[1] + 0.96, zb + 0.95)), 0.04, 34)

    # Escalera de barranca en 3 tramos quebrados + 2 descansos entre vegetacion espesa
    flights = [
        ((39.0, 34.6, -2.20), (43.4, 43.2, -6.40)),
        ((43.4, 44.8, -6.40), (35.8, 53.6, -11.10)),
        ((35.8, 55.2, -11.10), (39.6, 63.4, -15.65)),
    ]
    for lx, ly, lz in [(43.4, 44.0, -6.40), (35.8, 54.4, -11.10)]:
        add_box(bm_e, lx - 1.65, lx + 1.65, ly - 1.05, ly + 1.05, lz - 0.65, lz + 0.12, 24)
    for p0, p1 in flights:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        nxr, nyr = -dy / L * 1.35, dx / L * 1.35
        n_st = max(8, int(L / 0.40))
        for s in range(n_st):
            t0, t1 = s / n_st, (s + 1) / n_st
            a = (p0[0] + dx * t0, p0[1] + dy * t0)
            b = (p0[0] + dx * t1, p0[1] + dy * t1)
            zs = p0[2] + (p1[2] - p0[2]) * ((t0 + t1) * 0.5)
            add_poly(bm_e, [(a[0]-nxr, a[1]-nyr), (b[0]-nxr, b[1]-nyr), (b[0]+nxr, b[1]+nyr), (a[0]+nxr, a[1]+nyr)], zs - 0.55, zs + 0.12, 24)
        add_strut_fast(bm_e, Vector((p0[0]-nxr, p0[1]-nyr, p0[2] + 1.00)), Vector((p1[0]-nxr, p1[1]-nyr, p1[2] + 1.00)), 0.04, 34)
        add_strut_fast(bm_e, Vector((p0[0]+nxr, p0[1]+nyr, p0[2] + 1.00)), Vector((p1[0]+nxr, p1[1]+nyr, p1[2] + 1.00)), 0.04, 34)

    # PIN #2 V127: Chalet Norte rebajado para que su cumbrera (Z=1.65 m) NO pase la linea del techo de entrada de cocheras (Z=1.70 m)!
    z_g = -2.10
    add_box(bm_e, 29.60, 33.70, 24.35, 31.10, z_g - 0.50, z_g, 20)
    add_box(bm_e, 33.55, 33.75, 24.35, 31.10, z_g, z_g + 0.65, 40)
    for k in range(14):
        ry = 24.55 + k * 0.46
        add_box(bm_e, 33.62, 33.68, ry, ry + 0.05, z_g + 0.65, z_g + 1.45, 3)
    add_box(bm_e, 33.62, 33.68, 24.35, 31.10, z_g + 1.40, z_g + 1.46, 3)
    z_pb_top, z_pa_top, z_pa_pk = -0.15, 1.15, 1.65
    add_box(bm_e, 23.00, 29.60, 24.35, 31.10, z_g - 0.40, z_pb_top, 40)
    add_box(bm_e, 29.55, 29.65, 25.00, 27.60, z_g + 0.10, z_pb_top - 0.18, 36)
    add_box(bm_e, 23.20, 27.40, 25.00, 29.60, z_pb_top, z_pa_top, 40)
    add_box(bm_e, 27.36, 27.44, 25.50, 27.60, z_pb_top + 0.35, z_pa_top - 0.18, 5)
    add_box(bm_e, 27.36, 27.44, 28.05, 29.05, z_pb_top + 0.04, z_pa_top - 0.18, 9)
    add_box(bm_e, 29.48, 29.60, 24.35, 28.60, z_pb_top, z_pb_top + 0.78, 40)
    add_box(bm_e, 27.40, 29.60, 24.35, 24.47, z_pb_top, z_pb_top + 0.78, 40)
    add_box(bm_e, 27.40, 29.60, 30.98, 31.10, z_pb_top, z_pb_top + 0.78, 40)
    ym_pa = 27.30
    add_sloped_quad(bm_e, 22.90, 27.75, 24.70, ym_pa, z_pa_top - 0.04, z_pa_pk, 0.16, 42)
    add_sloped_quad(bm_e, 22.90, 27.75, ym_pa, 29.90, z_pa_pk, z_pa_top - 0.04, 0.16, 42)
    for gx in (23.20, 27.40):
        v0 = bm_e.verts.new((gx, 25.00, z_pa_top))
        v1 = bm_e.verts.new((gx, 29.60, z_pa_top))
        v2 = bm_e.verts.new((gx, ym_pa, z_pa_pk - 0.10))
        f = bm_e.faces.new((v0, v1, v2) if gx > 23.20 else (v1, v0, v2))
        f.material_index = 40
    n_chs = 11
    for s in range(n_chs):
        sx1 = 32.85 - s * (3.30 / n_chs)
        sx0 = sx1 - (3.30 / n_chs) - 0.04
        sz = z_g + (s + 1) * ((z_pb_top - z_g) / n_chs)
        add_box(bm_e, sx0, sx1, 28.70, 30.10, sz - 0.24, sz, 24)
    add_strut_fast(bm_e, Vector((32.85, 28.72, z_g + 0.85)), Vector((29.55, 28.72, z_pb_top + 0.85)), 0.04, 34)
    add_strut_fast(bm_e, Vector((32.85, 30.08, z_g + 0.85)), Vector((29.55, 30.08, z_pb_top + 0.85)), 0.04, 34)

    # PIN #8: FILA DE 6 VIVIENDAS MUY PEQUENAS DETRAS DEL CHALET NORTE (X=-11.5..22.8, Y=24.35..30.60, h=2.9-3.3m)!
    small_specs = [
        (17.2, 22.6, 2.95, 40, 45), (11.5, 16.9, 3.10, 28, 42), (5.8, 11.2, 2.85, 40, 45),
        ( 0.1,  5.5, 3.20, 29, 45), (-5.6, -0.2, 2.90, 40, 42), (-11.3, -5.9, 3.05, 28, 45),
    ]
    for hx0, hx1, hh, wm, rm in small_specs:
        zb = -2.25
        add_box(bm_e, hx0, hx1, 24.45, 30.40, zb - 0.45, zb + hh, wm)
        add_sloped_quad(bm_e, hx0 - 0.15, hx1 + 0.15, 24.35, 30.65, zb + hh + 0.55, zb + hh - 0.05, 0.14, rm)
        # Puerta y ventanita hacia Paseo Rocha (Y=30.40)
        xm = (hx0 + hx1) * 0.5
        add_box(bm_e, xm - 1.5, xm - 0.55, 30.36, 30.46, zb + 0.05, zb + 2.05, 9)
        add_box(bm_e, xm + 0.25, xm + 1.55, 30.36, 30.46, zb + 0.95, zb + 2.05, 5)

    # PIN #13: CHALET SUR EDIFICADO AL FONDO CON AMPLIO RETIRO DE FRENTE AJARDINADO (X=11.5..33.8, Y=-20.5..-9.8)!
    z_cs = terrain_z(18.0, -14.2)
    add_box(bm_e, 22.5, 33.8, -20.5, -9.8, z_cs - 0.4, z_cs + 0.04, 20)        # jardin retiro frontal
    add_box(bm_e, 33.6, 33.9, -20.5, -9.8, z_cs, z_cs + 1.15, 0)               # muro blanco bajo en linea municipal
    for k in range(20):
        ry = -20.2 + k * 0.52
        add_box(bm_e, 33.72, 33.78, ry, ry + 0.05, z_cs + 1.15, z_cs + 2.10, 3)  # reja negra frente chalet Sur
    add_box(bm_e, 33.72, 33.78, -20.5, -9.8, z_cs + 2.04, z_cs + 2.10, 3)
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
    # Todas las posiciones macro proyectadas geodesicamente desde 27°21'11.4"S 55°53'38.2"W (ll2xy_macro)!
    # =========================================================================
    z_water = -17.70
    # Espejo de agua del Rio Parana extendido (-7400..+6400, -4600..+4600) cubriendo Isla del Medio (5.77km WNW) y Puente (3.11km SE)!
    add_box(bm_e, -7400.0, 6400.0, -4600.0, 4600.0, z_water - 0.50, z_water, 32)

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

    # Coordenadas reales verificadas del Puente Internacional San Roque Gonzalez de Santa Cruz (proyectado desde 27°21'11.4"S 55°53'38.2"W):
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
                if (-15.0 < cx < 38.0 and -0.5 < cy < 44.0) or (-12.5 < cx < 3.5 and -9.0 < cy < 1.0):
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
    # PIN #6: PARROQUIA / CAPILLA SAN ROQUE (X=-54.0..-11.50, Y=-5.8..19.5) — APOYADA EN MEDIANERA OESTE DE TORRE EDMON!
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
    # PIN #6 V128 (-14.02, 14.26): Removida la estructura trasera Norte (X=-19.5..-11.50, Y=-1.8..18.2) dejando un PATIO PARROQUIAL ABIERTO!
    # El ala Sur parroquial (Y=-11.2..-1.8) continua limpia hasta la medianera Oeste (X=-11.50) cerrando el patio por el Sur.
    add_box(bm_e, -40.5, -11.50, -11.2, -1.8, z_sr - 0.6, z_sr + 5.2, 67)
    add_sloped_quad(bm_e, -40.8, -11.50, -11.6, -1.8, z_sr + 5.05, z_sr + 6.85, 0.22, 66)
    # Tapa triangular de cierre Oeste del ala Sur parroquial (sin hueco bajo cubierta!)
    va_w = bm_e.verts.new((-40.5, -11.2, z_sr + 5.15))
    vb_w = bm_e.verts.new((-40.5,  -1.8, z_sr + 5.15))
    vc_w = bm_e.verts.new((-40.5,  -1.8, z_sr + 6.80))
    bm_e.faces.new((vb_w, va_w, vc_w)).material_index = 67
    # Patio parroquial abierto entre nave iglesia (X=-19.5) y medianera Torre Edmon (X=-11.50), Y=-1.8..17.6!
    add_box(bm_e, -19.50, -11.50, -1.80, 17.60, z_sr - 0.45, z_sr + 0.10, 24)    # solado patio parroquial
    add_box(bm_e, -18.80, -12.30,  9.50, 16.80, z_sr + 0.08, z_sr + 0.15, 20)    # cantero verde del patio
    add_box(bm_e, -19.50, -11.50, 17.40, 17.65, z_sr, z_sr + 2.15, 67)           # muro bajo cierre Norte patio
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

    # PIN #4: EDIFICIO LINDERO SUR (Yamaguchi Hnos., 3 plantas = 10.15 m) adelantado a linea municipal X=33.90 m,
    # medianera ciega a tope en Y=0.00 (candado V109 #7) y fisonomia arquitectonica fiel!
    z_ls = -1.35
    # Volumen principal en ladrillo/revoque calido desde X=12.00 hasta linea municipal X=33.90, Y=-9.60..0.00
    add_box(bm_e, 12.00, 33.90, -9.60, 0.00, z_ls - 0.8, 10.15, 29)
    # Medianera Norte ciega contra Torre Edmon (Y=-0.05..0.00) + remate parapeto
    add_box(bm_e, 12.00, 33.90, -9.65, 0.02, 10.15, 10.55, 0)
    # Losas/aleros marcados y carpinterias/balcones frontales hacia calle Beato Roque Gonzalez (X=33.90)
    for z_f_ls in (0.00, 3.25, 6.65):
        if z_f_ls > 0.5:
            add_box(bm_e, 33.88, 34.95, -9.45, -0.35, z_f_ls - 0.14, z_f_ls + 0.08, 0)     # losa balcon frontal
            add_box(bm_e, 34.88, 34.95, -9.45, -0.35, z_f_ls + 0.08, z_f_ls + 1.05, 3)    # baranda balcon
            for wy0, wy1 in [(-8.6, -5.8), (-4.4, -1.4)]:
                add_box(bm_e, 33.86, 33.96, wy0, wy1, z_f_ls + 0.10, z_f_ls + 2.35, 5)    # ventanales frontales
                add_box(bm_e, 33.88, 33.98, wy0, wy1, z_f_ls + 2.30, z_f_ls + 2.38, 3)
        else:
            # Planta baja comercial / porton cochera en linea municipal X=33.90
            add_box(bm_e, 33.86, 33.98, -8.40, -5.10, z_ls + 0.10, 2.55, 36)
            add_box(bm_e, 33.86, 33.98, -4.10, -1.10, z_ls + 0.10, 2.55, 5)

    # PIN #10 V127 (X=31.59, Y=0.00, Z=4.19): AMPLIO JARDIN VERTICAL EN MEDIANERA NORTE LINDERO SUR + ESPACIO RECTANGULAR CENTRAL CON CARTEL "TORRE EDMON" EN MARCO RELIEVE + LUCES LED!
    # Bastidor perimetral negro metalico adosado a la medianera Norte (X=29.05..33.85, Z=1.65..6.85 -> 4.80 m ancho x 5.20 m alto!)
    add_box(bm_e, 29.02, 33.88, 0.00, 0.10, 1.62, 6.88, 3)
    # Modulos botanicos de relieve denso del jardin vertical (alternando verde selva mat 30 y verde misionero mat 47) dejando libre el vano central (X=29.95..32.95, Z=3.35..5.15)!
    vg_rng = random.Random(20261227)
    nx_vg, nz_vg = 16, 17
    for ix_v in range(nx_vg):
        vx0 = 29.08 + ix_v * ((33.82 - 29.08) / nx_vg)
        vx1 = 29.08 + (ix_v + 1) * ((33.82 - 29.08) / nx_vg)
        vxc = (vx0 + vx1) * 0.5
        for iz_v in range(nz_vg):
            vz0 = 1.68 + iz_v * ((6.82 - 1.68) / nz_vg)
            vz1 = 1.68 + (iz_v + 1) * ((6.82 - 1.68) / nz_vg)
            vzc = (vz0 + vz1) * 0.5
            # Dejar libre el espacio rectangular central del cartel (X=29.92..32.98, Z=3.32..5.18)
            if 29.92 < vxc < 32.98 and 3.32 < vzc < 5.18:
                continue
            dep_v = vg_rng.uniform(0.18, 0.30)
            mat_v = 30 if ((ix_v + iz_v) % 2 == 0 or vg_rng.random() < 0.35) else 47
            add_box(bm_e, vx0 - 0.02, vx1 + 0.02, 0.08, dep_v, vz0 - 0.02, vz1 + 0.02, mat_v)
    # Espacio rectangular central amplio para el cartel "TORRE EDMON" (3.06 x 1.86 m, centrado en PIN #10 X=31.45, Z=4.25!)
    add_box(bm_e, 29.92, 32.98, 0.08, 0.18, 3.32, 5.18, 38)    # placa fondo pizarra oscura arquitectonica
    # Marco en relieve 3D saliente (bronce/dorado mat 59) + tiras perimetrales continuas de LUCES LED calidas (mat 68)!
    add_box(bm_e, 29.88, 33.02, 0.16, 0.36, 3.28, 3.42, 59)    # marco relieve inferior
    add_box(bm_e, 29.88, 33.02, 0.16, 0.36, 5.08, 5.22, 59)    # marco relieve superior
    add_box(bm_e, 29.88, 30.02, 0.16, 0.36, 3.28, 5.22, 59)    # marco relieve izquierdo
    add_box(bm_e, 32.88, 33.02, 0.16, 0.36, 3.28, 5.22, 59)    # marco relieve derecho
    add_box(bm_e, 30.02, 32.88, 0.18, 0.30, 3.42, 3.48, 68)    # tira LED calida inferior
    add_box(bm_e, 30.02, 32.88, 0.18, 0.30, 5.02, 5.08, 68)    # tira LED calida superior
    add_box(bm_e, 30.02, 30.08, 0.18, 0.30, 3.42, 5.08, 68)    # tira LED calida izquierda
    add_box(bm_e, 32.82, 32.88, 0.18, 0.30, 3.42, 5.08, 68)    # tira LED calida derecha
    # Emblema + letras volumetricas iluminadas "TORRE EDMON" dentro del marco
    add_box(bm_e, 30.26, 30.68, 0.18, 0.28, 3.74, 4.76, 59)    # emblema torre en relieve
    add_box(bm_e, 30.36, 30.58, 0.26, 0.30, 3.88, 4.62, 68)    # acento LED interior emblema
    for lx_m in (30.86, 31.06, 31.26, 31.46, 31.66, 31.94, 32.14, 32.34, 32.54):
        add_box(bm_e, lx_m, lx_m + 0.13, 0.18, 0.28, 4.30, 4.66, 68)  # fila superior iluminada "TORRE EDMON"
    for lx_s in range(8):
        sxm = 30.92 + lx_s * 0.22
        add_box(bm_e, sxm, sxm + 0.12, 0.18, 0.26, 3.84, 4.04, 59)    # subtitulo relieve "POSADAS"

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
        if (-14.0 < tx < 64.0 and -12.0 < ty < 35.5) or (31.5 < tx < 46.0 and -110.0 < ty < 35.5):
            return False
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

    add_tree(31.2, 7.6, rc=3.6, ht=11.5, foliage_mat=30)
    add_tree(28.5, -12.5, rc=2.8, ht=8.5, foliage_mat=30)
    add_tree(27.0, -18.0, rc=2.6, ht=7.8, foliage_mat=47)

    # Estrictamente 3 arboles en area verde Este (ubicados en X=47..49, bien despejados del acceso y del hemiciclo PIN #2!)
    for tx, ty, rc, ht in [(49.0, -10.0, 3.4, 10.5), (48.0, 12.0, 3.4, 10.5), (48.5, 29.0, 3.4, 10.5)]:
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

    # Arboleda envolviendo los 3 tramos de la escalera de barranca
    for tx, ty, rc, ht in [
        (34.5, 38.0, 3.8, 11.5), (45.2, 37.5, 4.2, 12.5), (36.8, 43.5, 3.6, 11.0),
        (48.0, 44.0, 4.4, 13.0), (31.5, 48.0, 4.2, 12.0), (44.5, 50.5, 4.0, 12.0),
        (31.0, 55.5, 4.3, 12.5), (42.0, 56.5, 3.9, 11.5), (33.5, 61.5, 3.7, 10.5),
        (44.5, 62.0, 4.1, 11.5), (48.5, 55.0, 4.5, 13.5), (27.5, 42.0, 4.0, 12.0),
    ]:
        add_tree(tx, ty, rc=rc, ht=ht)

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

    finish_and_export("SM_Entorno_Superior_V129", bm_e, mats, col_all, "v112_entorno_superior.glb")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # 6 Fast Workbench QA renders verifying ALL V129 PINS + 7-PDF Architectural Harmonization!
    torre_obj = bpy.data.objects.get("SM_Torre_Edmon_Integral_V129")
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
        outp = QA_DIR / f"qa_v129_{name}.png"
        scene.render.filepath = str(outp)
        bpy.ops.render.render(write_still=True)
        print(f"[V129_QA] Rendered {outp.name}")

    # 1) PIN #1 (Exterior portico frontal PB): SIN vidrio duplicado en X=28.80, galeria abierta de 2.17 m hasta verdadero vidrio X=26.74 + ventanal EP SE!
    snap("01_pin1_portico_abierto_sin_vidrio_duplicado", (36.5, 11.5, 2.3), (27.2, 11.5, 2.2), lens=20.0)
    # 2) PIN #1 + #2 + #3 (Planta corte PB): Hall 100% armonizado a 2-NIVEL, sin macetones #2/#3, puerta servicio junto a ascensor_a, cero cocheras invasoras!
    snap("02_pin1_2_3_pb_hall_armonizado_2nivel", (18.5, 10.5, 20.5), (18.5, 10.8, 0.5), lens=24.0, slice_obj=obj_qa_pb)
    # 3) Armonizacion 3-NIVEL Entrepiso (Planta corte EP): Losa real SE Salon/GYM, hueco rampa Sur 100% libre sin losa encima, doble altura limpia!
    snap("03_ep_armonizado_3nivel_rampa_libre", (17.5, 9.5, 23.0), (17.5, 9.5, 3.0), lens=24.0, slice_obj=obj_qa_ep)
    # 4) Armonizacion 1-NIVEL Subsuelo (Planta corte SS): Tanques bombeo, Grupo Electrogeno, Bauleras SS, Palier 20m2 y rampa Norte libre!
    snap("04_ss_armonizado_1nivel_locales_tecnicos", (15.5, 8.5, 22.0), (15.5, 8.5, -2.2), lens=22.0, slice_obj=obj_qa_ss)
    # 5) Armonizacion Planta Tipo P10 (Planta corte P10): Divisores servicio sin solape con nucleos, condensadoras Sur centradas, baños y cocinas limpios!
    snap("05_p10_armonizado_planta_tipo", (14.5, 8.6, 56.0), (14.5, 8.6, z_p10 + 0.5), lens=24.0, slice_obj=obj_qa_p10)
    # 6) Vista interior portico + acceso Hall PB (verificando profundidad 2.17 m real sin solape de vidrio y doble altura limpia)!
    snap("06_portico_y_hall_doble_altura_interior", (31.8, 12.6, 1.9), (22.0, 12.6, 2.4), lens=18.0)


if __name__ == "__main__":
    main()
