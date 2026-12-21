#!/usr/bin/env python3
"""
120_construir_maestro_v115.py — Modelo Maestro Integral Torre Edmon V115 (Blender 4.2)
--------------------------------------------------------------------------------------
Curado georreferenciado exacto de los 5 Pines de Error del propietario (17/12/2026):
  PIN #1 (X=33.80, Y=14.28, Z=-0.04): ACCESO FRONTAL PB COMPLETO (2-NIVEL 0,00 PLANTA BAJA.pdf + 8-vista este.pdf):
     - Vidriado frontal CONTINUO desde Porton #1 izquierdo (Y=3.45) hasta Portones #2/#3 derechos (Y=16.55)
       en la linea frontal X=34.10 (cubre patio del arbol + acceso peatonal Hall PB).
     - Los 3 portones vehiculares se ubican A LA INTEMPERIE (sin techo ni volumen saliente) sobre la MISMA
       linea frontal X=34.10 que el vidriado, con espacio vehicular DESCUBIERTO entre X=28.91 y X=34.10
       hasta la linea de fachada principal del edificio (X=28.91).
  PIN #2 (X=38.41, Y=51.88, Z=-10.61): ESCALERA BARRANCA DE 3 TRAMOS ENTRE VEGETACION ESPESA:
     - Reemplazada la traza recta por 3 tramos quebrados con 2 descansos intermedios desde el final de Calle 414,
       envueltos densamente por arbolado misionero a ambos lados (sin cruzar la Costanera).
  PIN #3 (X=48.54, Y=26.05, Z=-0.82): ANFITEATRO DESPLAZADO CON AREA VERDE ARBOLADA INTERMEDIA:
     - Desplazado +18.0 m al Este y -2.5 m al Sur para generar un parque/area verde frondosa (~20 m) entre
       Calle Beato Roque Gonzalez / Torre Edmon y el borde Oeste del Anfiteatro.
  PIN #4 (X=24.16, Y=5.55, Z=47.25): REMOVIDA CINTA DE CAMINATA EN GYM P14:
     - Eliminada la 3ra cinta en X=24.15, Y=4.45..6.15 (quedan 2 cintas en 21.35 y 22.75).
  PIN #5 (X=16.61, Y=14.02, Z=33.29): COCINA VERIFICADA CONTRA PLANTA TIPO SIN PISO.pdf:
     - Columna de horno empotrado + microondas (h=2.42m) sobre muro Lavadero (Y=10.05..10.68, X=15.20..16.15 A / espejo B)
       junto a gabinete esquinero caldera/termo (14.55..15.20).
     - Heladera (HE) en su nicho de mamposteria de 3 lados (17.18..17.95 A / espejo B) abriendo HACIA LA COCINA.
     - Barra desayunadora 0.74m (Y=10.95..13.05) + conexion social abierta 1.33m hacia Comedor/Living.
     - Salida corrediza 1.30m libre al balcon/parrilla (X=16.36..17.66 A / espejo B) + retorno corto Norte detras de parrilla.
     - Transito libre 0.90m Cocina <-> Lavadero con guia corrediza superior (sin hoja batiente) + equipamiento fijo Lavadero.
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
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_integral_v115.blend"

ASSETS.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

LAT0, LON0 = -27.35351, -55.8940528
M_LAT, M_LON = 110809.1068, 98942.6354
AZ_RAD = math.radians(6.85)
ANCHOR = json.loads(ANCHOR_JSON.read_text(encoding="utf-8"))
DX_ANC, DY_ANC = float(ANCHOR["dx_anchor_m"]), float(ANCHOR["dy_anchor_m"])

# PIN #3: Desplazamiento del Anfiteatro al Este para preservar el area verde arbolada junto a Calle 414 y Torre Edmon
ANFI_DX = 18.0
ANFI_DY = -2.5


def ll2xy(lon: float, lat: float) -> tuple[float, float]:
    dE = (lon - LON0) * M_LON
    dN = (lat - LAT0) * M_LAT
    u = dE * math.cos(AZ_RAD) - dN * math.sin(AZ_RAD)
    v = dE * math.sin(AZ_RAD) + dN * math.cos(AZ_RAD)
    return 14.455 + u + DX_ANC, 8.65 + v + DY_ANC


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
    print(f"[V115] {fname}: {len(me.polygons)} polys, {outp.stat().st_size / 1024:.1f} KB")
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

        if g["type"] == "LineString":
            pts = [ll2xy(lon, lat) for lon, lat in g["coordinates"]]
            if props.get("capa") == "costanera_sidewalks_medians_railings":
                nm = str(props.get("name", "")).lower()
                if "306027244" in oid or "rail" in nm:
                    for k in range(len(pts) - 1):
                        shore_segs.append((pts[k], pts[k + 1]))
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
        if py <= 0.0:
            return 0.00
        if py <= 16.5:
            return -1.35 * (py / 16.5)
        if py <= 33.5:
            return -1.35 - 0.90 * ((py - 16.5) / 17.0)
        return -2.25

    def terrain_z(px: float, py: float) -> float:
        if 28.0 <= px <= 46.0 and -12.0 <= py <= 34.0:
            return street_z_roque(py)
        if -18.0 <= px < 28.0 and -16.0 <= py <= 31.5:
            return -1.35 if py <= 20.0 else -1.35 - 0.90 * ((py - 20.0) / 11.5)
        # Area verde alta entre Calle 414 (X=44.5) y borde Oeste del Anfiteatro desplazado (X~64)
        if 46.0 < px < 64.0 and -12.0 <= py <= 32.0:
            return -1.45 - 0.55 * max(0.0, (py - 12.0) / 20.0)
        if anfi_bowl_poly and anfi_stage_c and point_in_poly(px, py, anfi_bowl_poly):
            if fan_excav_poly and point_in_poly(px, py, fan_excav_poly):
                r = math.hypot(px - anfi_stage_c[0], py - anfi_stage_c[1])
                t = max(0.0, min(1.0, (r - 16.0) / 38.0))
                return -14.8 * (1.0 - t) + (-3.2) * t
            r = math.hypot(px - anfi_stage_c[0], py - anfi_stage_c[1])
            if r < 32.0:
                return -15.6
        d = signed_dist_land(px, py)
        if d <= 0.0:
            z_base = -19.20
        elif d <= 8.0:
            t = d / 8.0
            z_base = -17.70 * (1.0 - t) + (-16.00) * t
        elif d <= 36.0:
            z_base = -16.00
        elif d <= 86.0:
            t = (d - 36.0) / 50.0
            s = t * t * (3.0 - 2.0 * t)
            z_base = -16.00 * (1.0 - s) + (-1.35) * s
        else:
            z_base = -1.35
        # Suave rebaje en la zona de los 3 tramos de la escalera Pasaje Rocha para visibilidad limpia de los peldanos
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
    """Anfiteatro Manuel Antonio Ramirez real desplazado +18m Este / -2.5m Sur (PIN #3)."""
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
        add_poly(bm_e, [o0, o1, e1, e0], z_top - 0.85, z_top + 0.05, 42)
        c0 = (o0[0] + d0[0] / l0 * 0.45, o0[1] + d0[1] / l0 * 0.45)
        c1 = (o1[0] + d1[0] / l1 * 0.45, o1[1] + d1[1] / l1 * 0.45)
        add_poly(bm_e, [o0, o1, c1, c0], z_top, z_top + 0.35, 41)

    px_p, py_p = 82.8 + ANFI_DX, -32.0 + ANFI_DY
    zp = max(terrain_z(px_p, py_p), z_top)
    add_box(bm_e, px_p - 7.5, px_p + 7.5, py_p - 2.2, py_p + 2.2, zp - 0.5, zp + 0.15, 42)
    add_box(bm_e, px_p - 6.8, px_p - 5.6, py_p - 1.2, py_p + 1.2, zp, zp + 4.4, 38)
    add_box(bm_e, px_p + 5.6, px_p + 6.8, py_p - 1.2, py_p + 1.2, zp, zp + 4.4, 38)
    add_box(bm_e, px_p - 7.6, px_p + 7.6, py_p - 1.4, py_p + 1.4, zp + 4.1, zp + 5.5, 38)
    add_box(bm_e, px_p - 4.2, px_p + 4.2, py_p - 1.5, py_p - 1.35, zp + 4.45, zp + 5.15, 0)
    add_box(bm_e, px_p - 4.8, px_p - 1.5, py_p - 1.0, py_p + 1.0, zp, zp + 2.8, 42)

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
    cocina, balcon, btec, tz = data["cocina_v109"], data["balcon_v109"], data["balcon_tecnico_sur"], data["terraza_p14_v109"]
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

    door_specs = []
    for f in puertas_doc["features"]:
        p0, p1 = f["geometry"]["coordinates"]
        door_specs.append((f["properties"]["id"], (p0[0], p0[1]), (p1[0], p1[1]), float(f["properties"].get("altura_m", 2.10))))

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col_all = bpy.data.collections.new("TorreEdmon_V115")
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
        make_mat("M_OvenGlass", "#14161A", 0.30, 0.12),            # 44: puerta vidrio negro horno empotrado
    ]

    # =========================================================================
    # GLB 1: TORRE EDMON INTEGRAL V115 (PIN #1 ACCESO + PIN #4 GYM + PIN #5 COCINA REAL!)
    # =========================================================================
    bm_t = bmesh.new()

    # 1A. BASAMENTO EN "L" 100% CERRADO AL EXTERIOR (hasta linea de fachada edificio X = 28.91)
    for z_fl, th in [(npt["SS"], 0.35), (npt["PB"], 0.30)]:
        add_box(bm_t, -11.50, 28.91, 0.00, 17.30, z_fl - th, z_fl, 1)
        add_box(bm_t, -11.50, 2.46, -8.22, 0.00, z_fl - th, z_fl, 1)
    add_box(bm_t, -11.50, 28.91, 0.00, 17.30, npt["EP"] - 0.25, npt["EP"], 1)
    add_box(bm_t, -11.50, 2.46, -8.22, 0.00, npt["EP"] - 0.25, npt["EP"], 1)

    # Losa cubierta completa ala Oeste/Sur en L en Z = P1 (+5.72) + parapeto
    add_box(bm_t, -11.50, 0.15, -8.22, 17.30, npt["P1"] - 0.34, npt["P1"], 0)
    add_box(bm_t, 0.00, 2.46, -8.22, 0.15, npt["P1"] - 0.34, npt["P1"], 0)
    add_box(bm_t, -11.50, -11.20, -8.22, 17.30, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, -11.50, 2.46, -8.22, -7.92, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, -11.50, 0.15, 17.00, 17.30, npt["P1"], npt["P1"] + 0.90, 0)
    add_box(bm_t, 2.16, 2.46, -8.22, 0.15, npt["P1"], npt["P1"] + 0.90, 0)

    # Muros perimetrales completos del basamento (SS -> P1) sellando las cocheras interiores
    add_box(bm_t, -11.50, -11.18, -8.22, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, -11.50, 2.46, -8.22, -7.90, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 2.14, 2.46, -8.22, 0.00, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 2.46, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, -11.50, 28.91, 16.98, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 28.60, 28.91, 3.45, 11.20, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 28.60, 28.91, 16.50, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_t, 28.60, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)

    # Rampas internas detras de la linea de edificio X <= 28.91
    add_ramp_x(bm_t, 12.00, 28.60, 0.30, 3.35, npt["EP"], 0.00, 0.22, 1)
    add_ramp_x(bm_t, 18.00, 28.60, 17.30, 23.60, npt["SS"], -1.35, 0.22, 1)

    # --- PIN #1: FACHADA ACCESO ESTE COMPLETA (2-NIVEL 0,00 PLANTA BAJA.pdf + 8-vista este.pdf) ---
    # A) LINEA DE FACHADA DEL EDIFICIO (X = 28.91):
    # - Ingreso vehicular #1 Sur en linea edificio (X = 28.91, Y = 0.30..3.45) + ventanal EP a plomo arriba
    add_box(bm_t, 28.60, 28.91, 0.30, 3.45, 2.55, 2.85, 0)
    add_box(bm_t, 28.72, 28.86, 0.32, 3.43, 0.00, 2.55, 11)   # boca oscura rampa interior en edificio
    add_box(bm_t, 28.76, 28.84, 0.35, 3.40, 2.85, 5.40, 5)    # ventanal EP sobre ingreso #1 a plomo
    add_box(bm_t, 28.72, 28.90, 0.30, 0.38, 2.85, 5.40, 3)
    add_box(bm_t, 28.72, 28.90, 1.84, 1.92, 2.85, 5.40, 3)
    add_box(bm_t, 28.72, 28.90, 3.37, 3.45, 2.85, 5.40, 3)
    add_box(bm_t, 28.60, 28.91, 0.30, 3.45, 5.40, 5.72, 0)
    for vy0, vy1 in [(4.30, 5.45), (6.05, 7.15)]:
        add_box(bm_t, 28.84, 28.93, vy0, vy1, 2.85, 5.35, 5)
        add_box(bm_t, 28.82, 28.95, vy0, vy1, 4.05, 4.13, 3)
    # - Frente vidriado doble altura del Hall PB en linea edificio (X = 28.91, Y = 11.20..16.50, Z = 0.00..5.72)
    add_box(bm_t, 28.60, 28.95, 11.20, 16.50, 5.28, 5.72, 0)
    add_box(bm_t, 28.80, 28.92, 11.25, 16.45, 0.00, 5.28, 5)
    for k in range(6):
        my = 11.25 + k * (5.20 / 5.0)
        add_box(bm_t, 28.76, 28.96, my - 0.04, my + 0.04, 0.00, 5.28, 3)
    add_box(bm_t, 28.76, 28.96, 11.25, 16.45, 2.45, 2.53, 3)
    add_box(bm_t, 28.76, 28.96, 11.25, 16.45, 5.20, 5.28, 3)
    # - Cierre de garaje Norte en linea de edificio (X = 28.91, Y = 16.55..24.15, Z = -2.80..+1.75) con jardinera superior
    add_box(bm_t, 24.00, 28.91, 16.55, 24.15, 1.35, 1.70, 0)    # losa remate garaje detras de rampa descubierta
    add_box(bm_t, 24.30, 28.75, 16.75, 23.95, 1.70, 1.95, 23)   # jardinera verde sobre edificio (NO sobre rampa!)
    add_box(bm_t, 28.60, 28.91, 16.55, 24.15, -1.60, 1.70, 0)   # fachada cierre garaje en linea edificio
    add_box(bm_t, 28.85, 28.94, 16.85, 20.15, -1.55, 1.25, 11)  # embocadura rampa #2 en edificio
    add_box(bm_t, 28.85, 28.94, 20.55, 23.85, -1.55, 1.25, 11)  # embocadura rampa #3 en edificio

    # B) ESPACIO DESCUBIERTO DE ACCESO (X = 28.91..34.10, A LA INTEMPERIE!):
    # - Playa vehicular descubierta #1 Sur (Y = 0.00..3.45, Z = 0.00)
    add_box(bm_t, 28.91, 34.20, 0.00, 3.45, -0.25, 0.00, 24)
    # - Patio arbol + explanada peatonal descubierta NP -0.07 (Y = 3.45..16.55, X = 28.91..34.15)
    add_box(bm_t, 28.91, 34.20, 3.45, 11.20, -0.30, -0.05, 20)  # jardin arbol patrimonial
    add_box(bm_t, 28.91, 34.20, 11.20, 16.55, -0.30, -0.04, 24) # explanada baldosas Hall PB (NP -0.07)
    # - Playa / rampas vehiculares DESCUBIERTAS #2 y #3 Norte (Y = 16.55..24.15, X = 28.91..34.20, A LA INTEMPERIE!)
    add_box(bm_t, 28.91, 34.20, 16.55, 24.15, -1.70, -1.40, 24) # solado descubierto acceso #2/#3
    add_box(bm_t, 28.91, 34.20, 16.45, 16.65, -1.55, 0.05, 0)   # murete divisor bajo entre explanada y rampa #2
    add_box(bm_t, 28.91, 34.20, 23.95, 24.20, -2.50, 0.45, 0)   # murete medianero bajo contra Chalet

    # C) LINEA FRONTAL UNIFICADA EN X = 34.10 (VIDRIADO COMPLETO DE PORTON IZQUIERDO A PORTONES DERECHOS + 3 PORTONES A LA INTEMPERIE!):
    x_fr = 34.10
    # 1) Porton #1 Sur A LA INTEMPERIE en X = 34.10 (Y = 0.20..3.45, Z = 0.00..2.35, SIN TECHO!)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 0.00, 0.25, 0.00, 2.42, 0)     # pilar izq porton #1
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 3.40, 3.62, 0.00, 2.42, 0)     # pilar der porton #1
    add_box(bm_t, x_fr - 0.06, x_fr + 0.06, 0.25, 3.40, 0.04, 2.34, 36)    # hoja porton #1 a la intemperie
    for sl in range(9):
        add_box(bm_t, x_fr + 0.05, x_fr + 0.10, 0.28, 3.37, 0.16 + sl * 0.24, 0.22 + sl * 0.24, 3)

    # 2) VIDRIADO FRONTAL COMPLETO Y CONTINUO (Y = 3.62..16.50 en X = 34.10, desde Porton #1 hasta Porton #2!)
    n_pan = 9
    for k in range(n_pan):
        py0 = 3.62 + k * ((16.50 - 3.62) / n_pan)
        py1 = 3.62 + (k + 1) * ((16.50 - 3.62) / n_pan)
        # Puertas peatonales vidriadas mas transparentes frente al Hall (Y >= 11.2), vidrio frontal continuo en todo el tramo!
        mat_g = 5 if py0 >= 11.2 else 37
        add_box(bm_t, x_fr - 0.03, x_fr + 0.03, py0 + 0.03, py1 - 0.03, 0.00, 2.38, mat_g)
        add_box(bm_t, x_fr - 0.05, x_fr + 0.05, py0, py0 + 0.05, 0.00, 2.42, 3)
    add_box(bm_t, x_fr - 0.05, x_fr + 0.05, 16.45, 16.52, 0.00, 2.42, 3)
    add_box(bm_t, x_fr - 0.06, x_fr + 0.06, 3.62, 16.52, 2.36, 2.44, 3)    # cabezal continuo superior vidriado frontal
    add_box(bm_t, x_fr - 0.06, x_fr + 0.06, 3.62, 16.52, -0.02, 0.06, 3)   # zocalo continuo inferior

    # 3) Portones #2 (PB) y #3 (SS) Norte A LA INTEMPERIE en la MISMA linea X = 34.10 (Y = 16.55..24.10, SIN TECHO!)
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 16.52, 16.82, -1.55, 1.25, 0)  # pilar izq #2
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 20.15, 20.50, -1.55, 1.25, 0)  # pilar central #2/#3
    add_box(bm_t, x_fr - 0.16, x_fr + 0.16, 23.85, 24.15, -1.55, 1.25, 0)  # pilar der #3
    for gy0, gy1 in [(16.82, 20.15), (20.50, 23.85)]:
        add_box(bm_t, x_fr - 0.06, x_fr + 0.06, gy0, gy1, -1.42, 1.15, 36)  # hojas portones #2/#3 a la intemperie
        for sl in range(10):
            add_box(bm_t, x_fr + 0.05, x_fr + 0.10, gy0 + 0.04, gy1 - 0.04, -1.26 + sl * 0.24, -1.20 + sl * 0.24, 3)

    # 4) Escalinata en degrade de 7 escalones delante de la linea frontal X = 34.10..36.20 siguiendo la pendiente de la calle
    for st in range(7):
        z_st = -0.19 * (st + 1)
        x_st0 = 34.15 + st * 0.29
        x_st1 = x_st0 + 0.31
        y_st0 = 4.20 + st * 1.15
        y_st1 = 16.52
        add_box(bm_t, x_st0, x_st1, y_st0, y_st1, z_st - 0.20, z_st, 24)

    # 55 Cocheras demarcadas (exclusivamente internas)
    z_map = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"]}
    for f in coch_doc["features"]:
        if f["properties"].get("tipo") != "cochera":
            continue
        zc = z_map[f["properties"]["nivel"]]
        ring = f["geometry"]["coordinates"][0]
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        x0, x1 = max(-11.05, min(xs)), min(28.40, max(xs))
        y0, y1 = max(-7.75, min(ys)), min(16.80, max(ys))
        if y1 - y0 < 0.8 or x1 - x0 < 0.8:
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
        add_box(bm_t, cx0, cx1, cy0, cy1, z_top - 0.24, z_top, 0)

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

    # 1C. LOSAS + 13 PISOS COMPLETOS + COCINA FORENSE PIN #5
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

        add_box(bm_t, x_min + 0.18, x_max - 0.18, btec["y_range"][1], y_gl - 0.04, z0, z0 + 0.03, 6)
        add_box(bm_t, x_min + 0.18, btec["x_range"][0] - 0.05, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)
        add_box(bm_t, btec["x_range"][1] + 0.05, x_max - 0.18, y_s + 0.18, btec["y_range"][1], z0, z0 + 0.03, 6)

        for pts in interior_wall_polys:
            add_poly(bm_t, pts, z0 + 0.03, z1, 7)

        # Fachada Sur medianera ciega + ventana simple alta
        add_box(bm_t, x_min, btec["x_range"][0], y_s, y_s + 0.22, z0, z1, 0)
        add_box(bm_t, btec["x_range"][1], x_max, y_s, y_s + 0.22, z0, z1, 0)
        add_box(bm_t, 12.94, 13.30, 4.12, 4.32, z0, z1, 0)
        add_box(bm_t, 14.50, 14.85, 4.12, 4.32, z0, z1, 0)
        add_box(bm_t, 13.30, 14.50, 4.12, 4.32, z0, z0 + 1.10, 0)
        add_box(bm_t, 13.30, 14.50, 4.12, 4.32, z0 + 2.20, z1, 0)
        add_box(bm_t, 13.30, 14.50, 4.20, 4.24, z0 + 1.10, z0 + 2.20, 5)
        add_box(bm_t, 13.30, 13.36, 4.17, 4.27, z0 + 1.10, z0 + 2.20, 3)
        add_box(bm_t, 14.44, 14.50, 4.17, 4.27, z0 + 1.10, z0 + 2.20, 3)
        add_box(bm_t, 13.30, 14.50, 4.17, 4.27, z0 + 1.10, z0 + 1.16, 3)
        add_box(bm_t, 13.30, 14.50, 4.17, 4.27, z0 + 2.14, z0 + 2.20, 3)
        add_box(bm_t, btec["x_range"][0], btec["x_range"][1], 0.02, 0.18, z0, z0 + 0.90, 0)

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

        for x_lat, x_in in [(x_min, x_min + 0.22), (x_max - 0.22, x_max)]:
            cur_y = y_s
            xm = (x_lat + x_in) * 0.5
            for op in exact_lat_ops:
                oy0, oy1, s_z, h_z, tp = op["y0"], op["y1"], op["sill"], op["head"], op["type"]
                if oy0 > cur_y:
                    add_box(bm_t, x_lat, x_in, cur_y, oy0, z0, z1, 0)
                add_box(bm_t, x_lat, x_in, oy0, oy1, z0, z0 + s_z, 0)
                add_box(bm_t, x_lat, x_in, oy0, oy1, z0 + h_z, z1, 0)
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
                add_box(bm_t, x_lat, x_in, cur_y, y_gl, z0, z1, 0)

        # Espina central Norte con 2 ventanitas V3 (F09 + F04)
        add_box(bm_t, x_mid - 1.05, x_mid + 1.05, y_gl - 0.20, y_gl, z0, z0 + 1.15, 0)
        add_box(bm_t, x_mid - 1.05, x_mid + 1.05, y_gl - 0.20, y_gl, z0 + 2.15, z1, 0)
        add_box(bm_t, x_mid - 0.16, x_mid + 0.16, y_gl - 0.20, y_gl, z0 + 1.15, z0 + 2.15, 0)
        for vx0, vx1 in [(x_mid - 0.96, x_mid - 0.20), (x_mid + 0.20, x_mid + 0.96)]:
            add_box(bm_t, vx0, vx1, y_gl - 0.12, y_gl - 0.08, z0 + 1.15, z0 + 2.15, 5)
            add_box(bm_t, vx0, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 1.15, z0 + 1.21, 3)
            add_box(bm_t, vx0, vx1, y_gl - 0.14, y_gl - 0.06, z0 + 2.09, z0 + 2.15, 3)

        # PIN #5: FRENTE VIDRIADO NORTE CON SALIDA CORREDIZA 1.30m ABIERTA DESDE COCINA AL BALCON!
        # En A: parrilla en 15.53..16.36 -> salida corrediza 1.30m en X=16.36..17.66 (hoja deslizada abierta 0.65m!)
        # En B: parrilla en 12.55..13.38 -> salida corrediza 1.30m en X=11.25..12.55 (espejo!)
        for seg_x0, seg_x1, is_coc_door in [
            (x_min + 0.22, 11.20, False),
            (11.25, 12.55, True),
            (16.36, 17.66, True),
            (17.75, x_max - 0.22, False),
        ]:
            add_box(bm_t, seg_x0, seg_x1, y_gl - 0.14, y_gl + 0.02, z0 + 2.42, z1, 0)
            add_box(bm_t, seg_x0, seg_x1, y_gl - 0.08, y_gl + 0.02, z0, z0 + 0.05, 3)
            add_box(bm_t, seg_x0, seg_x1, y_gl - 0.08, y_gl + 0.02, z0 + 2.36, z0 + 2.42, 3)
            if is_coc_door:
                # Salida corrediza 1.30m Cocina -> Balcon: hoja fija lateral + vano libre 0.72m abierto para paso directo!
                mid_d = (seg_x0 + seg_x1) * 0.5
                add_box(bm_t, seg_x0, seg_x0 + 0.05, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)
                add_box(bm_t, seg_x1 - 0.05, seg_x1, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)
                add_box(bm_t, seg_x0 + 0.05, mid_d, y_gl - 0.05, y_gl - 0.01, z0 + 0.05, z0 + 2.36, 5)
                add_box(bm_t, mid_d - 0.03, mid_d + 0.03, y_gl - 0.07, y_gl + 0.01, z0, z0 + 2.42, 3)
            else:
                add_box(bm_t, seg_x0, seg_x1, y_gl - 0.05, y_gl, z0 + 0.05, z0 + 2.36, 5)
                n_m = 6
                for k in range(n_m + 1):
                    mx = seg_x0 + (seg_x1 - seg_x0) * (k / n_m)
                    add_box(bm_t, mx - 0.03, mx + 0.03, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)

        add_box(bm_t, x_min + 0.08, x_mid - 0.90, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_t, x_mid + 0.90, x_max - 0.08, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_t, x_min, x_mid - 0.85, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_t, x_min + 0.015, x_min + 0.04, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        add_box(bm_t, x_mid + 0.85, x_max, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_t, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)

        # Puertas interiores (PIN #5: PTA_A/B_COCINA_LAV = paso libre 0.90m con guia corrediza, SIN hoja batiente!)
        for did, p0, p1, dh in door_specs:
            if "BALCON_TEC" in did or "ASC_" in did:
                continue
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 0.2:
                continue
            ux, uy = dx / L, dy / L
            nx, ny = -uy * 0.065, ux * 0.065
            q0 = (p0[0] - ux * 0.08, p0[1] - uy * 0.08)
            q1 = (p1[0] + ux * 0.08, p1[1] + uy * 0.08)
            add_poly(bm_t, [(q0[0]-nx, q0[1]-ny), (q1[0]-nx, q1[1]-ny), (q1[0]+nx, q1[1]+ny), (q0[0]+nx, q0[1]+ny)], z0 + dh, z1, 7)
            for px, py in (p0, p1):
                add_box(bm_t, px - 0.045, px + 0.045, py - 0.045, py + 0.045, z0 + 0.03, z0 + dh, 9)
            if "COCINA_LAV" in did:
                # Guia corrediza superior limpia sobre el vano de 0.90m (fiel a linea doble === en F04_cocina_500dpi!)
                add_poly(bm_t, [(q0[0]-nx*0.6, q0[1]-ny*0.6), (q1[0]-nx*0.6, q1[1]-ny*0.6), (q1[0]+nx*0.6, q1[1]+ny*0.6), (q0[0]+nx*0.6, q0[1]+ny*0.6)], z0 + dh - 0.05, z0 + dh + 0.02, 3)
            else:
                ang = math.atan2(dy, dx) + math.radians(22.0)
                lx1, ly1 = p0[0] + math.cos(ang) * (L - 0.06), p0[1] + math.sin(ang) * (L - 0.06)
                lnx, lny = -math.sin(ang) * 0.022, math.cos(ang) * 0.022
                add_poly(bm_t, [(p0[0]-lnx, p0[1]-lny), (lx1-lnx, ly1-lny), (lx1+lnx, ly1+lny), (p0[0]+lnx, p0[1]+lny)], z0 + 0.04, z0 + dh - 0.02, 9)

        # PIN #5: COCINA REAL VERIFICADA CONTRA PLANTA TIPO SIN PISO.pdf (F04_cocina_500dpi_detail.png)
        for ukey in ("unidad_A", "unidad_B"):
            is_a = (ukey == "unidad_A")
            c = cocina[ukey]
            m, b, h = c["mesada_lineal"], c["barra_desayunadora"], c["nicho_heladera_HE"]
            mx0, mx1, my0, my1 = m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1]
            # 1) Mesada lineal principal contra espina (Y = 10.68..14.15) + alacena superior
            add_box(bm_t, mx0, mx1, 10.68, 14.15, z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_t, mx0, mx1, 10.68, 14.15, z0 + 0.86, z0 + 0.91, 8)
            add_box(bm_t, mx0, mx1, 10.68, 13.70, z0 + 1.55, z0 + 2.42, 9)
            # Bacha doble Norte (Y = 12.55..13.45) + Anafe 4 hornallas centro (Y = 11.15..11.88)
            add_box(bm_t, mx0 + 0.08, mx1 - 0.08, 12.55, 13.45, z0 + 0.90, z0 + 0.925, 10)
            add_box(bm_t, mx0 + 0.08, mx1 - 0.08, 11.15, 11.88, z0 + 0.91, z0 + 0.935, 3)

            # 2) Retorno corto Norte detras de mamposteria parrilla (visible en F04_cocina_500dpi_detail.png)
            rx0, rx1 = (15.20, 16.22) if is_a else (12.69, 13.71)
            add_box(bm_t, rx0, rx1, 13.55, 14.15, z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_t, rx0, rx1, 13.55, 14.15, z0 + 0.86, z0 + 0.91, 8)

            # 3) COLUMNA DE HORNO EMPOTRADO + MICROONDAS + CALDERA ESQUINERA contra muro Lavadero (Y = 10.05..10.68)
            # Gabinete esquinero caldera/termo (h = 2.42m)
            add_box(bm_t, mx0, mx1, 10.05, 10.68, z0 + 0.03, z0 + 2.42, 9)
            # Columna de horno empotrado + microondas adyacente (X = 15.20..16.15 en A; 12.76..13.71 en B, abriendo al NORTE!)
            ox0, ox1 = (15.20, 16.15) if is_a else (12.76, 13.71)
            add_box(bm_t, ox0, ox1, 10.05, 10.68, z0 + 0.03, z0 + 2.42, 9)           # mueble columna horno techo
            add_box(bm_t, ox0 + 0.08, ox1 - 0.08, 10.66, 10.71, z0 + 0.82, z0 + 1.42, 44)  # horno empotrado vidrio negro
            add_box(bm_t, ox0 + 0.12, ox1 - 0.12, 10.71, 10.74, z0 + 1.32, z0 + 1.36, 10)  # manija horno acero
            add_box(bm_t, ox0 + 0.08, ox1 - 0.08, 10.66, 10.71, z0 + 1.48, z0 + 1.88, 44)  # microondas superior integrado

            # 4) HELADERA (HE) EN NICHO DE 3 LADOS (X = 17.20..17.92 A / 10.99..11.71 B, Y = 10.05..10.90) ABRIENDO HACIA LA COCINA!
            hx0, hx1, hy0, hy1 = h["x_range"][0], h["x_range"][1], h["y_range"][0], h["y_range"][1]
            add_box(bm_t, hx0 + 0.05, hx1 - 0.05, hy0 + 0.05, hy1 - 0.05, z0 + 0.03, z0 + 1.96, 10)
            # Frente puertas heladera + manija orientadas HACIA EL PASILLO DE COCINA (-X en A, +X en B!)
            fx = (hx0 + 0.02) if is_a else (hx1 - 0.05)
            add_box(bm_t, fx, fx + 0.03, hy0 + 0.07, hy1 - 0.07, z0 + 0.06, z0 + 0.72, 10)  # freezer inferior
            add_box(bm_t, fx, fx + 0.03, hy0 + 0.07, hy1 - 0.07, z0 + 0.75, z0 + 1.93, 10)  # puerta heladera superior
            add_box(bm_t, fx - 0.02 if is_a else fx + 0.03, fx if is_a else fx + 0.05, hy1 - 0.18, hy1 - 0.14, z0 + 0.88, z0 + 1.45, 3)
            add_box(bm_t, hx0 + 0.02, hx1 - 0.02, hy0 + 0.02, hy1 - 0.02, z0 + 2.00, z0 + 2.42, 9)  # sobre-heladera

            # 5) BARRA DESAYUNADORA 0.74m (Y = 10.95..13.05, dejando conexion abierta 1.33m hacia Comedor y salida balcon!)
            bx0, bx1, by0, by1 = b["x_range"][0], b["x_range"][1], b["y_range"][0], b["y_range"][1]
            add_box(bm_t, bx0, bx1, 10.95, 13.05, z0 + 0.03, z0 + 0.86, 9)
            add_box(bm_t, bx0 - 0.04, bx1 + 0.04, 10.95, 13.05, z0 + 0.86, z0 + 0.92, 8)
            stx = (bx1 + 0.28) if is_a else (bx0 - 0.28)
            for sy in (11.50, 12.50):
                add_cyl_fast(bm_t, stx, sy, z0 + 0.03, z0 + 0.66, 0.18, 10, 35)

            # 6) LAVADERO (artefactos fijos de F04_cocina_500dpi: pileta + lavarropas contra espina Y = 8.35..9.70)
            lx0, lx1 = (14.55, 15.20) if is_a else (13.71, 14.36)
            add_box(bm_t, lx0, lx1, 8.35, 9.65, z0 + 0.03, z0 + 0.86, 8)   # mesada + lavarropas lavadero
            add_box(bm_t, lx0 + 0.08, lx1 - 0.08, 8.45, 8.98, z0 + 0.85, z0 + 0.89, 10)  # pileta lavadero

        # 26 Parrillas + mesadas + barras exteriores 0.88m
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

    # 1D. TERRAZA P14 (curva Sur + pergola calada bilateral + pileta 3.5x9 + Gym P14 SIN 3ra cinta PIN #4!)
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

    add_box(bm_t, x_min, x_max, 0.46, 6.95, z_rem - 0.28, z_rem, 0)
    for k in range(5):
        ang = k * (math.pi * 0.5 / 5.0)
        cy = 0.46 - math.cos(ang) * 0.35 + 0.35
        cz = z_rem - 0.55 + math.sin(ang) * 0.55
        add_box(bm_t, x_min, x_max, cy - 0.14, cy + 0.14, cz - 0.14, cz + 0.14, 0)
    add_box(bm_t, x_min, x_max, 9.95, 10.18, z_rem - 0.26, z_rem, 0)
    add_box(bm_t, x_min, x_min + 0.24, 6.95, 10.18, z_rem - 0.26, z_rem, 0)
    add_box(bm_t, x_max - 0.24, x_max, 6.95, 10.18, z_rem - 0.26, z_rem, 0)
    for bx_s in range(0, 14):
        vx = x_min + 0.65 + bx_s * 0.68
        if vx < 9.20:
            add_box(bm_t, vx, vx + 0.10, 6.95, 9.95, z_rem - 0.20, z_rem - 0.04, 2)
    for bx_s in range(0, 14):
        vx = 19.70 + bx_s * 0.68
        if vx < x_max - 0.35:
            add_box(bm_t, vx, vx + 0.10, 6.95, 9.95, z_rem - 0.20, z_rem - 0.04, 2)
    add_box(bm_t, 11.40, 17.50, 3.60, 6.85, z_rem, z_tanq, 0)

    # Gym P14 equipamiento (PIN #4: REMOVIDA la cinta de caminata en X=24.15!)
    zg = z_tz
    add_box(bm_t, 20.38, 27.16, 0.70, 6.72, zg, zg + 0.03, 15)
    add_box(bm_t, 20.80, 26.80, 0.70, 0.74, zg + 0.15, zg + 2.35, 18)
    for tx in (21.35, 22.75):  # 2 cintas solamente (removida la de 24.15 segun PIN #4!)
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

    finish_and_export("SM_Torre_Edmon_Integral_V115", bm_t, mats, col_all, "v112_torre_integral.glb")

    # =========================================================================
    # GLB 2: ENTORNO SUPERIOR V115 (PIN #2 ESCALERA 3 TRAMOS ARBOLADA + PIN #3 ANFI DESPLAZADO CON AREA VERDE!)
    # =========================================================================
    bm_e = bmesh.new()

    nx, ny = 72, 72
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

    # Calle Beato Roque Gonzalez inclinada real (X = 36.2..44.5, Y = -20..33.5) + vereda limpia (X = 34.1..36.2)
    add_sloped_quad(bm_e, 36.2, 44.5, -20.0, 0.0, 0.00, 0.00, 0.22, 22)
    add_sloped_quad(bm_e, 36.2, 44.5, 0.0, 16.5, 0.00, -1.35, 0.22, 22)
    add_sloped_quad(bm_e, 36.2, 44.5, 16.5, 33.5, -1.35, -2.25, 0.22, 22)
    add_sloped_quad(bm_e, 34.1, 36.2, 0.0, 16.5, 0.06, -1.28, 0.20, 24)
    add_sloped_quad(bm_e, 34.1, 36.2, 16.5, 33.5, -1.28, -2.18, 0.20, 24)
    add_box(bm_e, 35.8, 42.5, 32.5, 34.8, -2.55, -2.20, 24)

    # PIN #2: ESCALERA DE BARRANCA (PASAJE ROCHA) EN 3 TRAMOS QUEBRADOS + 2 DESCANSOS ENTRE ESPESA VEGETACION!
    flights = [
        # Tramo 1: sale del remate de Calle 414 hacia el Noreste
        ((39.0, 34.6, -2.20), (43.4, 43.2, -6.40)),
        # Tramo 2: quiebra hacia el Noroeste bordeando la barranca arbolada
        ((43.4, 44.8, -6.40), (35.8, 53.6, -11.10)),
        # Tramo 3: retoma Norte/Noreste hasta la vereda interna de Costanera (sin cruzar la avenida!)
        ((35.8, 55.2, -11.10), (39.6, 63.4, -15.65)),
    ]
    landings = [
        (43.4, 44.0, -6.40),
        (35.8, 54.4, -11.10),
    ]
    for lx, ly, lz in landings:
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

    # Chalet canonico lindante Norte (techo liso a dos aguas bajo Piso 1°)
    ch_x0, ch_x1, ch_y0, ch_y1 = 25.20, 33.60, 24.35, 31.10
    z_ch0, z_ch1, z_ch2, z_ch_pk = -2.60, 0.05, 2.95, 4.30
    add_box(bm_e, ch_x0, ch_x1 - 0.25, ch_y0, ch_y1, z_ch0, z_ch1, 40)
    add_box(bm_e, ch_x1 - 0.25, ch_x1, ch_y0, ch_y0 + 1.10, z_ch0, z_ch1, 40)
    add_box(bm_e, ch_x1 - 0.25, ch_x1, ch_y1 - 1.10, ch_y1, z_ch0, z_ch1, 40)
    add_box(bm_e, ch_x1 - 0.22, ch_x1 - 0.06, ch_y0 + 1.10, ch_y1 - 1.10, z_ch0 + 0.15, z_ch1 - 0.15, 36)
    for k in range(11):
        by = ch_y0 + 1.25 + k * 0.42
        add_box(bm_e, ch_x1 - 0.06, ch_x1 + 0.02, by, by + 0.06, z_ch0 + 0.20, z_ch1 - 0.18, 3)
    add_box(bm_e, ch_x0, ch_x1 - 1.25, ch_y0, ch_y1, z_ch1, z_ch2, 40)
    add_box(bm_e, ch_x1 - 1.25, ch_x1 + 0.10, ch_y0, ch_y1, z_ch1 - 0.15, z_ch1 + 0.05, 40)
    add_box(bm_e, ch_x1 - 0.06, ch_x1 + 0.08, ch_y0, ch_y1, z_ch1 + 0.88, z_ch1 + 1.00, 40)
    add_box(bm_e, ch_x1 - 0.06, ch_x1 + 0.08, ch_y0, ch_y0 + 0.35, z_ch1, z_ch1 + 1.00, 40)
    add_box(bm_e, ch_x1 - 0.06, ch_x1 + 0.08, ch_y1 - 0.35, ch_y1, z_ch1, z_ch1 + 1.00, 40)
    for k in range(12):
        by = ch_y0 + 0.55 + k * 0.48
        add_box(bm_e, ch_x1 - 0.04, ch_x1 + 0.06, by, by + 0.11, z_ch1 + 0.05, z_ch1 + 0.88, 40)
    add_box(bm_e, ch_x1 - 1.27, ch_x1 - 1.18, ch_y0 + 0.80, ch_y0 + 3.90, z_ch1 + 0.95, z_ch2 - 0.35, 5)
    add_box(bm_e, ch_x1 - 1.27, ch_x1 - 1.18, ch_y0 + 4.40, ch_y0 + 5.75, z_ch1 + 0.05, z_ch2 - 0.35, 9)
    ym_ch = (ch_y0 + ch_y1) * 0.5
    add_sloped_quad(bm_e, ch_x0 - 0.35, ch_x1 + 0.30, ch_y0 - 0.35, ym_ch, z_ch2 - 0.08, z_ch_pk, 0.22, 42)
    add_sloped_quad(bm_e, ch_x0 - 0.35, ch_x1 + 0.30, ym_ch, ch_y1 + 0.35, z_ch_pk, z_ch2 - 0.08, 0.22, 42)
    for gx in (ch_x0, ch_x1 - 1.25):
        v0 = bm_e.verts.new((gx, ch_y0, z_ch2))
        v1 = bm_e.verts.new((gx, ch_y1, z_ch2))
        v2 = bm_e.verts.new((gx, ym_ch, z_ch_pk - 0.15))
        f = bm_e.faces.new((v0, v1, v2) if gx > ch_x0 else (v1, v0, v2))
        f.material_index = 40

    # 2B. Anfiteatro desplazado (PIN #3)
    build_anfiteatro_real(bm_e, anfi_data, terrain_z)

    # 2C. Rio Parana + Costa Paraguay + Puente San Roque Gonzalez
    add_box(bm_e, -1400.0, 3400.0, -400.0, 2800.0, -18.10, -17.70, 32)
    add_box(bm_e, -1600.0, 4000.0, 2200.0, 3600.0, -18.0, -5.0, 33)
    p_pos = Vector((*ll2xy(-55.881, -27.381), -17.7 + 18.0))
    p_ctr = Vector((*ll2xy(-55.872, -27.373), -17.7 + 20.0))
    p_enc = Vector((*ll2xy(-55.863, -27.365), -17.7 + 18.0))
    bvec = p_enc - p_pos
    dir_u = bvec.normalized()
    perp_u = Vector((-dir_u.y, dir_u.x, 0.0)).normalized()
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

    # 2D. Costanera 7 franjas + Vecinos
    def ribbon_strip(pts, half_w, z_off, thick, mat_i, stop_before_costanera=False):
        for k in range(len(pts) - 1):
            p0, p1 = pts[k], pts[k + 1]
            if abs(p0[0]) > 380 or abs(p0[1]) > 320:
                continue
            if stop_before_costanera and signed_dist_land((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5) < 35.0:
                continue
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < 0.3:
                continue
            nxr, nyr = -dy / L * half_w, dx / L * half_w
            zm = (terrain_z(p0[0], p0[1]) + terrain_z(p1[0], p1[1])) * 0.5
            add_poly(bm_e, [(p0[0]-nxr, p0[1]-nyr), (p1[0]-nxr, p1[1]-nyr), (p1[0]+nxr, p1[1]+nyr), (p0[0]+nxr, p0[1]+nyr)], zm + z_off, zm + z_off + thick, mat_i)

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
            elif oid in ("304457985", "304457986", "262982293"):
                continue
            elif capa == "street_park_paths_stairs_and_rocha":
                pts_clean = [p for p in pts if not (20.0 <= p[0] <= 66.0 and -5.0 <= p[1] <= 36.0)]
                if len(pts_clean) >= 2:
                    ribbon_strip(pts_clean, 1.2, 0.08, 0.20, 24, stop_before_costanera=True)
            elif capa == "street_roads":
                if oid == "43573581":
                    continue
                ribbon_strip(pts, 3.2, 0.06, 0.20, 22)

        elif gtype == "Polygon":
            pts = [ll2xy(lon, lat) for lon, lat in feat["geometry"]["coordinates"][0][:-1]]
            if len(pts) < 3:
                continue
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            if any(k in kn for k in ("anfiteatro", "escenario")):
                continue
            elif any(k in kn for k in ("museo_regional", "legislatura_")):
                zb = terrain_z(cx, cy) - 1.2
                h = 30.0 if "anexo" in kn else (15.0 if "palacio" in kn else 9.0)
                add_poly(bm_e, pts, zb, zb + 1.2 + h, 27)
            elif capa == "neighbor_building_520m" or "lindero" in kn:
                if abs(cx - 14.455) > 260 or abs(cy - 8.65) > 220:
                    continue
                if anfi_stage_c and math.hypot(cx - anfi_stage_c[0], cy - anfi_stage_c[1]) < 56.0:
                    continue
                # Omitir huella previa del escenario OSM en su posicion original antes del desplazamiento
                if 70.0 < cx < 125.0 and 5.0 < cy < 48.0:
                    continue
                is_lind = "lindero" in kn or (oid == "966718823")
                if not is_lind:
                    if (-12.5 < cx < 38.0 and -0.5 < cy < 33.0) or (-12.5 < cx < 3.5 and -9.0 < cy < 1.0):
                        continue
                zb = terrain_z(cx, cy) - 1.5
                h = 10.15 if is_lind else (float(props["height_tag_m"]) if props.get("height_tag_m") else (float(props["levels_osm"]) * 3.0 if props.get("levels_osm") else 7.5))
                add_poly(bm_e, pts, zb, zb + 1.5 + h, 29 if is_lind else 28)

    # 2E. VEGETACION ESPESA EN BARRANCA, ALREDEDOR DE LOS 3 TRAMOS DE ESCALERA (PIN #2) Y AREA VERDE PARQUE (PIN #3)!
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

    add_tree(31.2, 7.6, rc=3.6, ht=11.5)  # Arbol Patrimonial Ybira Pita

    # Arboleda frondosa envolviendo los 3 tramos de la escalera de barranca (PIN #2)
    stair_trees = [
        (34.5, 38.0, 3.8, 11.5), (45.2, 37.5, 4.2, 12.5), (36.8, 43.5, 3.6, 11.0),
        (48.0, 44.0, 4.4, 13.0), (31.5, 48.0, 4.2, 12.0), (44.5, 50.5, 4.0, 12.0),
        (31.0, 55.5, 4.3, 12.5), (42.0, 56.5, 3.9, 11.5), (33.5, 61.5, 3.7, 10.5),
        (44.5, 62.0, 4.1, 11.5), (48.5, 55.0, 4.5, 13.5), (27.5, 42.0, 4.0, 12.0),
    ]
    for tx, ty, rc, ht in stair_trees:
        add_tree(tx, ty, rc=rc, ht=ht)

    # Area verde arbolada entre Calle Beato Roque Gonzalez (X=44.5) y el Anfiteatro desplazado (X~64) (PIN #3!)
    park_buffer_trees = [
        (48.5, -2.0, 4.2, 12.5), (54.5, -6.0, 4.5, 13.5), (50.0, 8.0, 4.0, 12.0),
        (56.5, 4.5, 4.6, 14.0),  (49.5, 18.5, 4.3, 13.0), (57.0, 16.5, 4.1, 12.0),
        (51.5, 28.5, 4.5, 13.5), (58.5, 27.0, 4.2, 12.5), (54.0, 37.0, 4.6, 13.5),
        (61.0, 36.5, 4.3, 13.0), (48.0, 34.0, 3.8, 11.5), (53.5, 46.5, 4.4, 13.0),
    ]
    for tx, ty, rc, ht in park_buffer_trees:
        add_tree(tx, ty, rc=rc, ht=ht)

    anfi_bowl = anfi_data["bowl_poly"]
    for tr in osm_raw.get("park_vegetation_and_pois", {}).get("trees", [])[:420]:
        if isinstance(tr, dict) and "lat" in tr and "lon" in tr:
            tx, ty = ll2xy(float(tr["lon"]), float(tr["lat"]))
            if abs(tx - 14.455) < 250 and abs(ty - 8.65) < 220:
                if (-14 < tx < 46 and -10 < ty < 35):
                    continue
                if anfi_bowl and point_in_poly(tx, ty, anfi_bowl):
                    continue
                if anfi_stage_c and math.hypot(tx - anfi_stage_c[0], ty - anfi_stage_c[1]) < 48.0:
                    continue
                add_tree(tx, ty, rc=rng.uniform(2.5, 4.2), ht=rng.uniform(7.5, 13.0))
    placed = 0
    for _ in range(900):
        if placed >= 155:
            break
        tx, ty = rng.uniform(-190.0, 140.0), rng.uniform(-40.0, 140.0)
        d = signed_dist_land(tx, ty)
        if 38.0 < d < 84.0:
            if (-14 < tx < 46 and -10 < ty < 35):
                continue
            if anfi_bowl and point_in_poly(tx, ty, anfi_bowl):
                continue
            if anfi_stage_c and math.hypot(tx - anfi_stage_c[0], ty - anfi_stage_c[1]) < 56.0:
                continue
            add_tree(tx, ty, rc=rng.uniform(3.0, 5.2), ht=rng.uniform(9.0, 15.0))
            placed += 1

    finish_and_export("SM_Entorno_Superior_V115", bm_e, mats, col_all, "v112_entorno_superior.glb")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # 5 Fast Workbench QA renders verifying ALL 5 PINS!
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
        outp = QA_DIR / f"qa_v115_{name}.png"
        scene.render.filepath = str(outp)
        bpy.ops.render.render(write_still=True)
        print(f"[V115_QA] Rendered {outp.name}")

    # 1) PIN #1: Vidriado frontal continuo + 3 portones a la intemperie en misma linea + patio/rampas descubiertas!
    snap("01_pin1_vidriado_completo_y_portones_intemperie", (56, 15, 7.5), (32, 12, 1.5), lens=24.0)
    # 2) PIN #2 + PIN #3: Escalera 3 tramos entre arbolado denso + area verde entre Calle 414 y Anfiteatro desplazado!
    snap("02_pin2_pin3_escalera_3tramos_y_parque_anfi", (74, 84, 34), (56, 30, -4), lens=22.0)
    # 3) PIN #4: Gym P14 interior sin la 3ra cinta en X=24.15!
    snap("03_pin4_gym_p14_sin_cinta", (26.6, 1.8, 49.0), (22.5, 5.2, 47.6), lens=24.0)
    # 4) PIN #5: Cocina P10 interior (columna horno + HE abriendo a cocina + barra 0.74 + salida 1.30 balcon + paso 0.90 lavadero!)
    snap("04_pin5_cocina_p10_horno_he_balcon_lavadero", (19.2, 13.6, 35.1), (15.5, 11.2, 34.1), lens=20.0)


if __name__ == "__main__":
    main()
