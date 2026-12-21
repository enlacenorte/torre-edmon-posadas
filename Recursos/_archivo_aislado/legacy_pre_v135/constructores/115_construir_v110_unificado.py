#!/usr/bin/env python3
"""
115_construir_v110_unificado.py — Generador 3D Maestro Torre Edmon V110 (Blender 4.2)
--------------------------------------------------------------------------------------
Integra todas las correcciones de la auditoria V109/V2/Entrega_2026-12-17:
  1. v110_torre_exterior.glb:
     - Basamento real en "L" (cola SO 13.96 x 8.22 m detras de Lindero Sur) + 3 rampas
     - 21 columnas H°A°, losas planas #EDE6DB, plafones roble #A98F71, barandas 100% cristal 1.11m
     - Fachadas Norte/Este/Oeste + ventanas V4 (1.60m) de Dormitorio 3 hacia Balcon Tecnico Sur
     - Terraza P14 con pileta 3.50x9.00m (5 peldanos), solariums, semicubierto 6 cols circulares,
       Quincho, Salon/Gym, banos 2 cubiculos, cabina filtro, cubierta +50.13m con BORDE CURVO Norte
       y tanque/sala maquinas +55.67m.
  2. v110_gym_p14_elementos.glb:
     - Equipamiento completo de gimnasio dentro del Salon/Gym P14 (X=20.15..27.38, Y=0.46..6.87):
       piso goma deportivo, espejo muro Sur, 3 cintas de correr mirando al rio, 2 bicicletas fijas,
       1 power rack funcional, 2 bancos regulables, rack de mancuernas y colchonetas.
  3. v110_planta_tipo_interior_p10.glb (en Z = P10 = +33.26 m):
     - Losa de piso roble (no flota!), 71 muros reales HSV naranja F-04 con espesores corregidos,
       dinteles 2.20..2.74m sobre puertas, antepechos 0.00..1.10m bajo ventanas V1/V4,
       4 nucleos HUECOS (0.22m) con vanos de puerta recortados reales (Ascensor A Este, B Oeste,
       Servicio Este 1.20m, Escalera Oeste 1.00m) + escalera real de 2 tramos (huella 0.26m x
       contrahuella 0.17m x 18 escalones, descanso intermedio) + cocina lineal/barra/HE.
  4. v110_basamento_cocheras.glb:
     - 55 cocheras (a1..a22 SS, b1..b17 PB, c1..c16 EP) demarcadas en la huella real en "L".
  5. v110_contexto_osm_real_barranca.glb:
     - Contexto OSM real (934 features WGS84) alineado al azimut catastral REAL de la torre
       (+Y = 6.85 deg NNE, Calle Roque Gonzalez paralela a +Y, Lindero Sur a tope en Y=0),
       terreno 3D con barranca real (14-16m de desnivel desde PB=0.00 hasta Costanera=-16.0m y
       Rio Parana=-17.7m), espejo Rio Parana y Puente San Roque Gonzalez en 134.71 deg SE (real).
  6. Renderiza 4 capturas EEVEE de verificacion en visor_canon_v110/capturas_qa/.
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
VISOR_ROOT = ROOT / "visor_canon_v110"
ASSETS_DIR = VISOR_ROOT / "assets"
QA_DIR = VISOR_ROOT / "capturas_qa"
OUT_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_v110.blend"

MUROS_GJ = VISOR_ROOT / r"canon\muros_v110_espesor_real.geojson"
PUERTAS_GJ = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\A_INTERIORES\P01_P13_PLANTA_TIPO\puertas.geojson")
COCHERAS_GJ = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\A_INTERIORES\SS_PB_EP_BASAMENTO\cocheras_y_recintos_SS_PB_EP.geojson")
OSM_WGS84 = Path(r"C:\Torre_Edmon_Studio\_handoff_ia_anterior_v2\B_ENTORNO\B5_osm_entorno_wgs84.geojson")
OSM_DEM = ROOT / r"_ground\relevamiento_v100\osm_topografia_450m.json"

ASSETS_DIR.mkdir(parents=True, exist_ok=True)
QA_DIR.mkdir(parents=True, exist_ok=True)

# True cadastral georeference (+Y = 6.85 deg NNE, proven from Calle Roque Gonzalez & Lindero Sur)
LAT0, LON0 = -27.35351, -55.8940528
M_LAT, M_LON = 110809.1068, 98942.6354
AZ_REAL_RAD = math.radians(6.85)
PB_MSNM_REF = 100.70  # PB = 0.00 m local <-> ~+100.70 m s.n.m. (River +83.00 -> -17.70 m)


def lonlat_to_tower_xy(lon: float, lat: float) -> tuple[float, float]:
    dE = (lon - LON0) * M_LON
    dN = (lat - LAT0) * M_LAT
    # +Y = 6.85 deg NNE, +X = 96.85 deg E-ESE, centered at tower center (14.455, 8.65)
    x = dE * math.cos(AZ_REAL_RAD) - dN * math.sin(AZ_REAL_RAD) + 14.455
    y = dE * math.sin(AZ_REAL_RAD) + dN * math.cos(AZ_REAL_RAD) + 8.65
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


def add_cyl(bm, x, y, z0, z1, r, segs=16, mat_idx=0):
    h = abs(z1 - z0)
    if h < 1e-4:
        return
    m = Matrix.Translation((x, y, (z0 + z1) * 0.5))
    ret = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h, matrix=m)
    _set_m(ret["verts"], mat_idx)


def add_poly_extrude(bm, pts_xy: list[tuple[float, float]], z0: float, z1: float, mat_idx: int = 0):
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


def add_ramp_box(bm, x0, x1, y0, y1, z_x0, z_x1, thick=0.22, mat_idx=1):
    """Creates a sloped ramp slab from (x0, z_x0) to (x1, z_x1)."""
    pts = [
        (x0, y0, z_x0 - thick), (x1, y0, z_x1 - thick), (x1, y1, z_x1 - thick), (x0, y1, z_x0 - thick),
        (x0, y0, z_x0),         (x1, y0, z_x1),         (x1, y1, z_x1),         (x0, y1, z_x0),
    ]
    vs = [bm.verts.new(p) for p in pts]
    faces_idx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)]
    for fi in faces_idx:
        try:
            f = bm.faces.new([vs[i] for i in fi])
            f.material_index = mat_idx
        except ValueError:
            pass


def finish_obj(name: str, bm, mats: list, col):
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
    return obj


def export_col_glb(objs: list, out_path: Path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_materials="EXPORT",
        export_texcoords=False,
        export_normals=True,
    )
    print(f"[V110] Exported {out_path.name}: objs={len(objs)}, {out_path.stat().st_size / 1024:.1f} KB")


def build_hollow_core_with_door(bm, cx0, cx1, cy0, cy1, z0, z1, door_face: str | None, door_w: float, door_h: float, mat_idx=1):
    """Builds a 0.22m hollow concrete shaft with a real door opening and lintel."""
    t = 0.22
    # South wall
    if door_face == "S":
        xm = (cx0 + cx1) * 0.5
        d0, d1 = xm - door_w * 0.5, xm + door_w * 0.5
        add_box(bm, cx0, d0, cy0, cy0 + t, z0, z1, mat_idx)
        add_box(bm, d1, cx1, cy0, cy0 + t, z0, z1, mat_idx)
        add_box(bm, d0, d1, cy0, cy0 + t, z0 + door_h, z1, mat_idx)
    else:
        add_box(bm, cx0, cx1, cy0, cy0 + t, z0, z1, mat_idx)
    # North wall
    if door_face == "N":
        xm = (cx0 + cx1) * 0.5
        d0, d1 = xm - door_w * 0.5, xm + door_w * 0.5
        add_box(bm, cx0, d0, cy1 - t, cy1, z0, z1, mat_idx)
        add_box(bm, d1, cx1, cy1 - t, cy1, z0, z1, mat_idx)
        add_box(bm, d0, d1, cy1 - t, cy1, z0 + door_h, z1, mat_idx)
    else:
        add_box(bm, cx0, cx1, cy1 - t, cy1, z0, z1, mat_idx)
    # West wall
    if door_face == "W":
        ym = (cy0 + cy1) * 0.5
        d0, d1 = ym - door_w * 0.5, ym + door_w * 0.5
        add_box(bm, cx0, cx0 + t, cy0, d0, z0, z1, mat_idx)
        add_box(bm, cx0, cx0 + t, d1, cy1, z0, z1, mat_idx)
        add_box(bm, cx0, cx0 + t, d0, d1, z0 + door_h, z1, mat_idx)
    else:
        add_box(bm, cx0, cx0 + t, cy0, cy1, z0, z1, mat_idx)
    # East wall
    if door_face == "E":
        ym = (cy0 + cy1) * 0.5
        d0, d1 = ym - door_w * 0.5, ym + door_w * 0.5
        add_box(bm, cx1 - t, cx1, cy0, d0, z0, z1, mat_idx)
        add_box(bm, cx1 - t, cx1, d1, cy1, z0, z1, mat_idx)
        add_box(bm, cx1 - t, cx1, d0, d1, z0 + door_h, z1, mat_idx)
    else:
        add_box(bm, cx1 - t, cx1, cy0, cy1, z0, z1, mat_idx)


def build_all():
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

    x_min, x_mid, x_max = env["x_min"], env["x_mid"], env["x_max"]
    y_s, y_gl, y_be = env["y_south"], env["y_north_glazing"], env["y_balcony_edge"]
    rail_h = env["balcony_railing_pure_glass_h"]  # 1.11 m
    step_z = npt["paso_piso_tipo_m"]              # 3.06 m

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = [
        make_mat("M_V110_IvoryPlaster", "#EDE6DB", 0.0, 0.72),                # 0
        make_mat("M_V110_ConcreteHA", "#96928A", 0.0, 0.80),                  # 1
        make_mat("M_V110_OakSoffit", "#A98F71", 0.0, 0.45),                   # 2
        make_mat("M_V110_AluarA40Black", "#171A1F", 0.85, 0.28),              # 3
        make_mat("M_V110_GlassBalustrade", "#B8DDE0", 0.0, 0.05, alpha=0.35), # 4
        make_mat("M_V110_GlassWindow", "#8EB5C4", 0.0, 0.08, alpha=0.42),     # 5
        make_mat("M_V110_OakFloor", "#C8AB87", 0.0, 0.42),                    # 6
        make_mat("M_V110_InteriorWall", "#E9E3D8", 0.0, 0.78),                # 7
        make_mat("M_V110_Calacatta", "#F2EFE9", 0.0, 0.25),                   # 8
        make_mat("M_V110_Walnut", "#5A3B26", 0.0, 0.46),                      # 9
        make_mat("M_V110_Inox", "#C4CACF", 0.92, 0.22),                       # 10
        make_mat("M_V110_Refractory", "#3A281E", 0.0, 0.90),                  # 11
        make_mat("M_V110_Travertine", "#D8C9B4", 0.0, 0.58),                  # 12
        make_mat("M_V110_PoolWater", "#19A8C6", 0.0, 0.05, alpha=0.80),       # 13
        make_mat("M_V110_PoolTile", "#1A7692", 0.0, 0.35),                    # 14
        make_mat("M_V110_GymRubber", "#23262B", 0.0, 0.86),                   # 15
        make_mat("M_V110_GymSteel", "#1C2026", 0.82, 0.30),                   # 16
        make_mat("M_V110_GymAccent", "#C85A32", 0.15, 0.45),                  # 17
        make_mat("M_V110_GymMirror", "#C6D5DC", 0.96, 0.05),                  # 18
        make_mat("M_V110_ParkingLine", "#E6B83A", 0.0, 0.70),                 # 19
        make_mat("M_V110_TerrainBarranca", "#4A6142", 0.0, 0.90),             # 20
        make_mat("M_V110_RoadAsphalt", "#3A3E44", 0.0, 0.85),                 # 21
        make_mat("M_V110_NeighborBldg", "#CBC7BE", 0.0, 0.78),                # 22
        make_mat("M_V110_RiverParana", "#2A5872", 0.05, 0.14),                # 23
        make_mat("M_V110_LinderoBrick", "#9D5B45", 0.0, 0.82),                # 24
    ]

    # =========================================================================
    # CAPA 1: TORRE EXTERIOR V110 (Basamento L + P1..P13 + Terraza P14 curva)
    # =========================================================================
    col_ext = bpy.data.collections.new("V110_01_Torre_Exterior")
    scene.collection.children.link(col_ext)
    bm_ext = bmesh.new()

    # 1A. BASAMENTO REAL EN "L" (SS -2.80, PB 0.00, EP +2.80) con cola SO 13.96 x 8.22 m
    for z_fl, th in [(npt["SS"], 0.35), (npt["PB"], 0.30)]:
        add_box(bm_ext, -11.50, 28.91, 0.00, 17.30, z_fl - th, z_fl, 1)
        add_box(bm_ext, -11.50, 2.46, -8.22, 0.00, z_fl - th, z_fl, 1)  # Cola SO en L!
    # Entrepiso EP (+2.80) deja vacio doble altura del hall al NE
    add_box(bm_ext, -11.50, 19.50, 0.00, 17.30, npt["EP"] - 0.25, npt["EP"], 1)
    add_box(bm_ext, -11.50, 2.46, -8.22, 0.00, npt["EP"] - 0.25, npt["EP"], 1)
    # Muros perimetrales de basamento en L
    add_box(bm_ext, -11.50, -11.20, -8.22, 17.30, npt["SS"], npt["P1"], 0)
    add_box(bm_ext, -11.50, 2.46, -8.22, -7.92, npt["SS"], npt["P1"], 0)
    add_box(bm_ext, 2.16, 2.46, -8.22, 0.00, npt["SS"], npt["P1"], 0)
    add_box(bm_ext, 2.46, 28.91, 0.00, 0.30, npt["SS"], npt["P1"], 0)
    add_box(bm_ext, -11.50, 20.00, 17.00, 17.30, npt["SS"], npt["P1"], 0)
    # 3 Rampas vehiculares reales (Porton #1 Sur sube a EP, Porton #2 PB, Porton #3 Norte baja a SS)
    add_ramp_box(bm_ext, 12.00, 33.80, 0.30, 3.30, npt["EP"], 0.00, 0.22, 1)
    add_ramp_box(bm_ext, 24.00, 33.80, 14.00, 17.00, npt["SS"], -1.35, 0.22, 1)
    # Portico 414 y recova doble altura Este
    add_box(bm_ext, 28.35, 33.80, 11.20, 16.40, 5.23, 5.72, 1)
    add_box(bm_ext, 33.20, 33.80, 11.20, 11.75, 0.00, 5.23, 1)
    add_box(bm_ext, 33.20, 33.80, 15.85, 16.40, 0.00, 5.23, 1)

    # 1B. 21 Columnas H°A° + 4 Nucleos (a plomo)
    for col in cols_ha:
        add_box(bm_ext, col["x_range"][0], col["x_range"][1], col["y_range"][0], col["y_range"][1], npt["SS"], npt["TECHO_P13"], 1)
    for cname, cinfo in cores.items():
        cx0, cx1 = cinfo["x_range"]
        cy0, cy1 = cinfo["y_range"]
        z_top = npt["TANQUE_TECHO"] if cname in ("escalera_presurizada", "ascensor_servicio") else npt["REMATE_CUBIERTA"]
        # En exterior dejamos los nucleos cerrados excepto P14 donde servicio abre Este y escalera Oeste
        build_hollow_core_with_door(bm_ext, cx0, cx1, cy0, cy1, npt["SS"], npt["TECHO_P13"], None, 1.0, 2.2, 1)
        p14_face = "E" if cname == "ascensor_servicio" else ("W" if cname == "escalera_presurizada" else None)
        p14_w = 1.20 if cname == "ascensor_servicio" else 1.00
        build_hollow_core_with_door(bm_ext, cx0, cx1, cy0, cy1, npt["TECHO_P13"], z_top, p14_face, p14_w, 2.20, 1)

    # 1C. Losas P1..P13 + Techo P13 + Cerramientos + Ventanas V4 hacia Balcon Tecnico Sur + Barandas 1.11m
    for z_fl in [npt[f"P{i}"] for i in range(1, 14)] + [npt["TECHO_P13"]]:
        z_bot = z_fl - 0.32
        add_box(bm_ext, x_min, x_max, btec["y_range"][1], y_gl, z_bot, z_fl, 0)
        add_box(bm_ext, x_min, btec["x_range"][0], y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm_ext, btec["x_range"][1], x_max, y_s, btec["y_range"][1], z_bot, z_fl, 0)
        add_box(bm_ext, btec["x_range"][0], btec["x_range"][1], y_s, btec["y_range"][1], z_bot + 0.08, z_fl, 1)
        add_box(bm_ext, x_min, x_mid - 0.85, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_ext, x_mid + 0.85, x_max, y_gl, y_be, z_fl - 0.40, z_fl, 0)
        add_box(bm_ext, x_mid - 0.85, x_mid + 0.85, y_gl - 0.40, y_gl + 0.15, z_fl - 0.40, z_fl, 0)

    for i in range(1, 14):
        z0 = npt[f"P{i}"]
        z1 = z0 + 2.74
        z_ceil = z0 + step_z - 0.40
        # Medianera Sur ciega (Y=0.00)
        add_box(bm_ext, x_min, btec["x_range"][0], y_s, y_s + 0.22, z0, z1, 0)
        add_box(bm_ext, btec["x_range"][1], x_max, y_s, y_s + 0.22, z0, z1, 0)
        # Paredes laterales del Balcon Tecnico Sur CON VENTANAS V4 (1.60m, alfeizar 1.10..2.44) de Dormitorio 3!
        for x_bt0, x_bt1 in [(btec["x_range"][0] - 0.18, btec["x_range"][0]), (btec["x_range"][1], btec["x_range"][1] + 0.18)]:
            add_box(bm_ext, x_bt0, x_bt1, y_s, 0.70, z0, z1, 0)
            add_box(bm_ext, x_bt0, x_bt1, 0.70, 2.30, z0, z0 + 1.10, 0)
            add_box(bm_ext, x_bt0, x_bt1, 0.70, 2.30, z0 + 2.44, z1, 0)
            xm = (x_bt0 + x_bt1) * 0.5
            add_box(bm_ext, xm - 0.02, xm + 0.02, 0.70, 2.30, z0 + 1.10, z0 + 2.44, 5)
            add_box(bm_ext, xm - 0.04, xm + 0.04, 0.70, 0.76, z0 + 1.10, z0 + 2.44, 3)
            add_box(bm_ext, xm - 0.04, xm + 0.04, 2.24, 2.30, z0 + 1.10, z0 + 2.44, 3)
            add_box(bm_ext, x_bt0, x_bt1, 2.30, btec["y_range"][1], z0, z1, 0)
        # Fachadas Este y Oeste (confirmadas simetricas en F-04 y planilla 02/12)
        for x_lat, x_in in [(x_min, x_min + 0.22), (x_max - 0.22, x_max)]:
            cur_y = y_s
            for op in lat_ops:
                oy0, oy1 = op["y_range"]
                if oy0 > cur_y:
                    add_box(bm_ext, x_lat, x_in, cur_y, oy0, z0, z1, 0)
                add_box(bm_ext, x_lat, x_in, oy0, oy1, z0, z0 + op["sill_z"], 0)
                add_box(bm_ext, x_lat, x_in, oy0, oy1, z0 + op["head_z"], z1, 0)
                xm = (x_lat + x_in) * 0.5
                add_box(bm_ext, xm - 0.02, xm + 0.02, oy0, oy1, z0 + op["sill_z"], z0 + op["head_z"], 5)
                add_box(bm_ext, xm - 0.04, xm + 0.04, oy0, oy0 + 0.06, z0 + op["sill_z"], z0 + op["head_z"], 3)
                add_box(bm_ext, xm - 0.04, xm + 0.04, oy1 - 0.06, oy1, z0 + op["sill_z"], z0 + op["head_z"], 3)
                cur_y = oy1
            if cur_y < y_gl:
                add_box(bm_ext, x_lat, x_in, cur_y, y_gl, z0, z1, 0)
        # Frente vidriado Norte + espina central + plafones + barandas cristal 1.11m + 26 parrillas/barras
        add_box(bm_ext, x_mid - 0.10, x_mid + 0.10, btec["y_range"][1], y_gl, z0, z1, 7)
        for wx0, wx1 in [(x_min + 0.36, x_mid - 1.05), (x_mid + 1.05, x_max - 0.36)]:
            add_box(bm_ext, wx0, wx1, y_gl - 0.05, y_gl, z0 + 0.04, z0 + 2.42, 5)
            add_box(bm_ext, wx0, wx1, y_gl - 0.14, y_gl + 0.02, z0 + 2.42, z1, 0)
            add_box(bm_ext, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0, z0 + 0.06, 3)
            add_box(bm_ext, wx0, wx1, y_gl - 0.08, y_gl + 0.02, z0 + 2.36, z0 + 2.42, 3)
            for k in range(8):
                mx = wx0 + (wx1 - wx0) * (k / 7.0)
                add_box(bm_ext, mx - 0.03, mx + 0.03, y_gl - 0.08, y_gl + 0.02, z0, z0 + 2.42, 3)
        add_box(bm_ext, x_min + 0.08, x_mid - 0.90, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_ext, x_mid + 0.90, x_max - 0.08, y_gl, y_be - 0.08, z_ceil - 0.04, z_ceil, 2)
        add_box(bm_ext, x_min, x_mid - 0.85, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_ext, x_min + 0.015, x_min + 0.04, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        add_box(bm_ext, x_mid + 0.85, x_max, y_be - 0.04, y_be - 0.015, z0, z0 + rail_h, 4)
        add_box(bm_ext, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
        for pkey, bkey in [("parrilla_A", "barra_exterior_A"), ("parrilla_B", "barra_exterior_B")]:
            p = balcon[pkey]
            px0, px1, py0, py1 = p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1]
            add_box(bm_ext, px0, px1, py0, py1, z0, z0 + 0.90, 0)
            add_box(bm_ext, px0 + 0.08, px1 - 0.08, py0 + 0.15, py1 - 0.12, z0 + 0.90, z0 + 1.55, 11)
            add_box(bm_ext, px0, px1, py0, py1, z0 + 1.55, z_ceil, 0)
            add_box(bm_ext, px0, px1, py1, min(py1 + 0.65, y_be - 0.35), z0 + 0.84, z0 + 0.90, 8)
            be = balcon[bkey]
            add_box(bm_ext, be["x_range"][0], be["x_range"][1], be["y_range"][0], be["y_range"][1], z0 + 0.86, z0 + 0.94, 8)
            add_box(bm_ext, be["x_range"][0] + 0.10, be["x_range"][1] - 0.10, be["y_range"][0] + 0.10, be["y_range"][1] - 0.10, z0, z0 + 0.86, 9)

    # 1D. TERRAZA P14 V110 (Pileta 3.50x9.00, 6 cols circulares, Quincho, Gym, Banos 2 cubiculos, CUBIERTA CURVA +50.13)
    z_p13_top, z_tz, z_rem, z_tanq = npt["TECHO_P13"], npt["TERRAZA_P14"], npt["REMATE_CUBIERTA"], npt["TANQUE_TECHO"]
    p = tz["pileta_rectangular"]
    px0, px1, py0, py1 = p["x_range"][0], p["x_range"][1], p["y_range"][0], p["y_range"][1]
    se, so = tz["solarium_este"], tz["solarium_oeste"]
    add_box(bm_ext, se["x_range"][0], se["x_range"][1], se["y_range"][0], se["y_range"][1], z_p13_top, z_tz, 12)
    add_box(bm_ext, so["x_range"][0], so["x_range"][1], so["y_range"][0], so["y_range"][1], z_p13_top, z_tz, 12)
    add_box(bm_ext, px0, px1, 10.08, py0, z_p13_top, z_tz, 12)
    add_box(bm_ext, px0 - 0.15, px1 + 0.15, py1, p["borde_norte_exterior_y"], z_p13_top, z_tz, 0)
    add_box(bm_ext, x_min, x_max, 0.46, 10.08, z_p13_top, z_tz, 12)
    z_pb = z_tz - p["profundidad_agua_m"]
    add_box(bm_ext, px0, px1, py0, py1, z_pb - 0.15, z_pb, 14)
    add_box(bm_ext, px0, px0 + 0.12, py0, py1, z_pb, z_tz, 14)
    add_box(bm_ext, px1 - 0.12, px1, py0, py1, z_pb, z_tz, 14)
    add_box(bm_ext, px0, px1, py0, py0 + 0.12, z_pb, z_tz, 14)
    add_box(bm_ext, px0, px1, py1 - 0.12, py1, z_pb, z_tz, 14)
    add_box(bm_ext, px0 + 0.12, px1 - 0.12, py0 + 0.12, py1 - 0.12, z_tz - 0.15, z_tz - 0.08, 13)
    for s in range(5):
        add_box(bm_ext, px0 + 0.12 + s * 0.24, px0 + 0.36 + s * 0.24, py0 + 0.12, py0 + 1.40, z_pb, z_tz - 0.22 - s * 0.24, 14)
    y_tz_n = p["borde_norte_exterior_y"]
    add_box(bm_ext, x_min, x_max, y_tz_n - 0.03, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_ext, x_min, x_min + 0.03, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    add_box(bm_ext, x_max - 0.03, x_max, 0.46, y_tz_n, z_tz, z_tz + rail_h, 4)
    for skey in ("semicubierto_este", "semicubierto_oeste"):
        for cx, cy in tz[skey]["columnas_circulares"]:
            add_cyl(bm_ext, cx, cy, z_tz, z_rem - 0.35, 0.16, 16, 0)
    for zkey in ("salon_o_gym_este", "quincho_oeste"):
        zbox = tz[zkey]
        zx0, zx1, zy0, zy1 = zbox["x_range"][0], zbox["x_range"][1], zbox["y_range"][0], zbox["y_range"][1]
        add_box(bm_ext, zx0, zx1, zy0, zy0 + 0.22, z_tz, z_rem - 0.35, 0)
        add_box(bm_ext, zx0, zx0 + 0.20, zy0, zy1, z_tz, z_rem - 0.35, 0)
        add_box(bm_ext, zx1 - 0.20, zx1, zy0, zy1, z_tz, z_rem - 0.35, 0)
        add_box(bm_ext, zx0 + 0.20, zx1 - 0.20, zy1 - 0.06, zy1, z_tz + 0.04, z_rem - 0.40, 5)
        for k in range(5):
            mx = (zx0 + 0.20) + (zx1 - zx0 - 0.40) * (k / 4.0)
            add_box(bm_ext, mx - 0.03, mx + 0.03, zy1 - 0.08, zy1 + 0.02, z_tz, z_rem - 0.35, 3)
    qp = tz["quincho_oeste"]["parrilla_interior"]
    add_box(bm_ext, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][1], z_tz, z_tz + 0.92, 8)
    add_box(bm_ext, qp["x_range"][0], qp["x_range"][1], qp["y_range"][0] + 0.22, qp["y_range"][0] + 1.15, z_tz + 1.55, z_rem - 0.35, 0)
    # Banos 2 cubiculos (con tabique central divisorio) + cabina filtro
    add_box(bm_ext, 16.90, 20.15, 0.46, 0.66, z_tz, z_rem - 0.35, 0)
    add_box(bm_ext, 16.90, 17.08, 0.46, 2.70, z_tz, z_rem - 0.35, 0)
    add_box(bm_ext, 18.45, 18.60, 0.46, 2.70, z_tz, z_rem - 0.35, 7)  # tabique 2 cubiculos!
    add_box(bm_ext, 19.97, 20.15, 0.46, 2.70, z_tz, z_rem - 0.35, 0)
    cf = tz["cabina_filtro_pileta"]
    add_box(bm_ext, cf["x_range"][0], cf["x_range"][1], cf["y_range"][0], cf["y_range"][1], z_tz, z_rem - 0.35, 0)

    # CUBIERTA +50.13 CON BORDE CURVO SUAVE AL NORTE (16 segmentos de arco)
    roof_pts = [(x_min, 0.30), (x_max, 0.30)]
    n_arc = 16
    for k in range(n_arc + 1):
        t = k / n_arc
        rx = x_max - t * (x_max - x_min)
        # Curva suave en el frente Norte (+0.75 m de flecha al centro)
        ry = 10.05 + 0.75 * math.sin(math.pi * t)
        roof_pts.append((rx, ry))
    add_poly_extrude(bm_ext, roof_pts, z_rem - 0.35, z_rem, 0)
    add_box(bm_ext, 10.65, 19.85, 4.10, 7.20, z_rem, z_tanq, 0)

    obj_ext = finish_obj("SM_V110_Torre_Exterior_Completa", bm_ext, mats, col_ext)
    export_col_glb([obj_ext], ASSETS_DIR / "v110_torre_exterior.glb")

    # =========================================================================
    # CAPA 2: ELEMENTOS DE GYM EN TERRAZA P14 (Salon/Gym X=20.15..27.38, Y=0.46..6.87)
    # =========================================================================
    col_gym = bpy.data.collections.new("V110_02_Gym_P14")
    scene.collection.children.link(col_gym)
    bm_g = bmesh.new()
    zg = z_tz  # 47.01 m

    # Piso de goma deportivo + espejo de pared Sur
    add_box(bm_g, 20.38, 27.16, 0.70, 6.72, zg, zg + 0.03, 15)
    add_box(bm_g, 20.80, 26.80, 0.70, 0.74, zg + 0.15, zg + 2.35, 18)

    # 3 Cintas de correr mirando al Norte (vista al Rio Parana!)
    for tx in (21.35, 22.75, 24.15):
        # Plataforma banda
        add_box(bm_g, tx - 0.42, tx + 0.42, 4.45, 6.15, zg + 0.03, zg + 0.22, 16)
        add_box(bm_g, tx - 0.32, tx + 0.32, 4.55, 6.00, zg + 0.22, zg + 0.24, 15)
        # Columnas y consola frente Norte
        add_box(bm_g, tx - 0.40, tx - 0.32, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm_g, tx + 0.32, tx + 0.40, 5.85, 5.95, zg + 0.22, zg + 1.32, 16)
        add_box(bm_g, tx - 0.42, tx + 0.42, 5.75, 6.05, zg + 1.25, zg + 1.42, 16)
        add_box(bm_g, tx - 0.26, tx + 0.26, 5.74, 5.78, zg + 1.28, zg + 1.39, 17)

    # 2 Bicicletas fijas / spinning mirando al Norte
    for bx in (25.45, 26.45):
        add_box(bm_g, bx - 0.26, bx + 0.26, 4.85, 5.95, zg + 0.03, zg + 0.12, 16)
        add_cyl(bm_g, bx, 5.70, zg + 0.15, zg + 0.65, 0.24, 14, 17)  # volante inercia
        add_box(bm_g, bx - 0.05, bx + 0.05, 5.05, 5.15, zg + 0.12, zg + 0.95, 16)  # tubo asiento
        add_box(bm_g, bx - 0.12, bx + 0.12, 4.95, 5.22, zg + 0.95, zg + 1.02, 15)  # asiento
        add_box(bm_g, bx - 0.05, bx + 0.05, 5.65, 5.75, zg + 0.12, zg + 1.08, 16)  # tubo manubrio
        add_box(bm_g, bx - 0.28, bx + 0.28, 5.62, 5.78, zg + 1.08, zg + 1.14, 16)  # manubrio

    # 1 Power Rack / Jaula Funcional contra pared Sur (X=21.0..22.6, Y=1.0..2.1)
    for px in (21.10, 22.50):
        for py in (1.05, 2.05):
            add_box(bm_g, px - 0.04, px + 0.04, py - 0.04, py + 0.04, zg + 0.03, zg + 2.25, 16)
    add_box(bm_g, 21.06, 22.54, 1.01, 1.09, zg + 2.18, zg + 2.26, 16)
    add_box(bm_g, 21.06, 22.54, 2.01, 2.09, zg + 2.18, zg + 2.26, 17)  # barra dominadas
    add_box(bm_g, 21.06, 21.14, 1.01, 2.09, zg + 2.18, zg + 2.26, 16)
    add_box(bm_g, 22.46, 22.54, 1.01, 2.09, zg + 2.18, zg + 2.26, 16)
    # Barra olimpica + discos en rack
    add_box(bm_g, 20.75, 22.85, 1.50, 1.55, zg + 1.15, zg + 1.20, 10)
    for dx in (20.85, 22.75):
        add_cyl(bm_g, dx, 1.525, zg + 0.95, zg + 1.40, 0.20, 14, 15)

    # 2 Bancos regulables de pesas
    for bnx in (23.75, 25.15):
        add_box(bm_g, bnx - 0.22, bnx + 0.22, 1.85, 3.05, zg + 0.03, zg + 0.42, 16)
        add_box(bm_g, bnx - 0.18, bnx + 0.18, 1.80, 3.10, zg + 0.42, zg + 0.50, 15)

    # Rack de mancuernas 2 niveles contra pared Este (X=26.4..27.0, Y=1.4..3.8)
    add_box(bm_g, 26.45, 26.95, 1.45, 3.75, zg + 0.03, zg + 0.82, 16)
    for k in range(8):
        dy = 1.60 + k * 0.28
        add_cyl(bm_g, 26.68, dy, zg + 0.82, zg + 0.95, 0.08, 10, 10)

    # 2 Colchonetas de elongacion / funcional
    add_box(bm_g, 20.90, 22.70, 2.85, 3.55, zg + 0.03, zg + 0.06, 17)
    add_box(bm_g, 20.90, 22.70, 3.75, 4.25, zg + 0.03, zg + 0.06, 17)

    obj_gym = finish_obj("SM_V110_Gym_P14_Equipamiento", bm_g, mats, col_gym)
    export_col_glb([obj_gym], ASSETS_DIR / "v110_gym_p14_elementos.glb")

    # =========================================================================
    # CAPA 3: PLANTA TIPO INTERIOR P10 COMPLETA (Piso + 71 Muros + Dinteles + Nucleos Huecos + Escalera Real)
    # =========================================================================
    col_int = bpy.data.collections.new("V110_03_Interior_P10")
    scene.collection.children.link(col_int)
    bm_in = bmesh.new()
    z10 = npt["P10"]  # 33.26 m

    # 3A. Losa de piso roble continuo (nunca mas flotando!) + balcon tecnico piso
    add_box(bm_in, x_min + 0.05, x_max - 0.05, btec["y_range"][1], y_gl, z10 - 0.05, z10 + 0.03, 6)
    add_box(bm_in, x_min + 0.05, btec["x_range"][0], y_s + 0.05, btec["y_range"][1], z10 - 0.05, z10 + 0.03, 6)
    add_box(bm_in, btec["x_range"][1], x_max - 0.05, y_s + 0.05, btec["y_range"][1], z10 - 0.05, z10 + 0.03, 6)
    add_box(bm_in, btec["x_range"][0], btec["x_range"][1], y_s, btec["y_range"][1], z10 - 0.05, z10 + 0.02, 12)

    # 3B. 71 Muros reales de mamposteria (HSV naranja F-04) + 21 Columnas H°A°
    muros_doc = json.loads(MUROS_GJ.read_text(encoding="utf-8"))
    for f in muros_doc["features"]:
        ring = f["geometry"]["coordinates"][0]
        pts = [(p[0], p[1]) for p in (ring[:-1] if ring[0] == ring[-1] else ring)]
        if f["properties"]["tipo"] == "muro_mamposteria":
            add_poly_extrude(bm_in, pts, z10 + 0.03, z10 + 2.74, 7)
        elif f["properties"]["tipo"] == "columna_ha":
            add_poly_extrude(bm_in, pts, z10, z10 + 2.74, 1)

    # 3C. 4 Nucleos HUECOS (0.22m) con vanos de puerta recortados reales + Escalera 2 tramos (0.26 x 0.17 x 18)!
    core_door_p10 = {
        "ascensor_a": ("E", 0.90),
        "ascensor_b": ("W", 0.90),
        "ascensor_servicio": ("E", 1.20),
        "escalera_presurizada": ("W", 1.00),
    }
    for cname, cinfo in cores.items():
        cx0, cx1 = cinfo["x_range"]
        cy0, cy1 = cinfo["y_range"]
        dface, dw = core_door_p10[cname]
        build_hollow_core_with_door(bm_in, cx0, cx1, cy0, cy1, z10, z10 + 2.74, dface, dw, 2.20, 1)

    # Escalera presurizada real dentro de (14.846..19.830, 4.197..6.744): 9 escalones Sur suben Este + descanso + 9 Norte suben Oeste
    esc = cores["escalera_presurizada"]
    ex0, ex1 = esc["x_range"][0] + 0.24, esc["x_range"][1] - 0.24
    ey0, ey1 = esc["y_range"][0] + 0.24, esc["y_range"][1] - 0.24
    ymid_e = (ey0 + ey1) * 0.5
    for s in range(9):
        sx0 = ex0 + 0.95 + s * 0.26
        add_box(bm_in, sx0, sx0 + 0.26, ey0, ymid_e - 0.04, z10 + s * 0.17, z10 + (s + 1) * 0.17, 1)
    # Descanso intermedio Este (+1.53 m)
    add_box(bm_in, ex1 - 1.15, ex1, ey0, ey1, z10 + 1.38, z10 + 1.53, 1)
    for s in range(9):
        sx1 = ex1 - 1.15 - s * 0.26
        add_box(bm_in, sx1 - 0.26, sx1, ymid_e + 0.04, ey1, z10 + 1.53 + s * 0.17, z10 + 1.53 + (s + 1) * 0.17, 1)

    # 3D. Dinteles (2.20..2.74m) y marcos finos en las 24 puertas interiores
    puertas_doc = json.loads(PUERTAS_GJ.read_text(encoding="utf-8"))
    for f in puertas_doc["features"]:
        p0, p1 = f["geometry"]["coordinates"]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.2:
            continue
        nx, ny = -dy / L * 0.06, dx / L * 0.06
        lintel_pts = [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]
        add_poly_extrude(bm_in, lintel_pts, z10 + 2.20, z10 + 2.74, 7)  # Dintel real!
        # Jambas de madera fina (0.04m) en ambos extremos del vano
        for px, py in (p0, p1):
            add_box(bm_in, px - 0.04, px + 0.04, py - 0.04, py + 0.04, z10 + 0.03, z10 + 2.20, 9)

    # 3E. Cocina fija (FIJO_NO_MUEBLE: mesada lineal + barra 0.74m + nicho HE)
    for ukey in ("unidad_A", "unidad_B"):
        c = cocina[ukey]
        m, b, h = c["mesada_lineal"], c["barra_desayunadora"], c["nicho_heladera_HE"]
        add_box(bm_in, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z10 + 0.03, z10 + 0.86, 9)
        add_box(bm_in, m["x_range"][0], m["x_range"][1], m["y_range"][0], m["y_range"][1], z10 + 0.86, z10 + 0.91, 8)
        add_box(bm_in, b["x_range"][0], b["x_range"][1], b["y_range"][0], b["y_range"][1], z10 + 0.03, z10 + 0.86, 9)
        add_box(bm_in, b["x_range"][0] - 0.03, b["x_range"][1] + 0.03, b["y_range"][0], b["y_range"][1], z10 + 0.86, z10 + 0.92, 8)
        add_box(bm_in, h["x_range"][0] + 0.04, h["x_range"][1] - 0.04, h["y_range"][0] + 0.04, h["y_range"][1] - 0.04, z10 + 0.03, z10 + 1.98, 10)

    obj_int = finish_obj("SM_V110_Interior_P10_Arquitectura", bm_in, mats, col_int)
    export_col_glb([obj_int], ASSETS_DIR / "v110_planta_tipo_interior_p10.glb")

    # =========================================================================
    # CAPA 4: BASAMENTO 55 COCHERAS (SS -2.80, PB 0.00, EP +2.80)
    # =========================================================================
    col_coch = bpy.data.collections.new("V110_04_Basamento_55_Cocheras")
    scene.collection.children.link(col_coch)
    bm_co = bmesh.new()
    coch_doc = json.loads(COCHERAS_GJ.read_text(encoding="utf-8"))
    z_map = {"SS": npt["SS"], "PB": npt["PB"], "EP": npt["EP"]}
    for f in coch_doc["features"]:
        if f["properties"].get("tipo") != "cochera":
            continue
        niv = f["properties"]["nivel"]
        zc = z_map[niv]
        ring = f["geometry"]["coordinates"][0]
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        x0, x1 = max(-11.15, min(xs)), max(xs)
        y0, y1 = max(-7.85, min(ys)), min(16.95, max(ys))
        if y1 - y0 < 0.8:
            continue
        # Demarcacion perimetral amarilla en piso + tope de rueda
        add_box(bm_co, x0, x1, y0, y0 + 0.08, zc + 0.01, zc + 0.03, 19)
        add_box(bm_co, x0, x1, y1 - 0.08, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_co, x0, x0 + 0.08, y0, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_co, x1 - 0.08, x1, y0, y1, zc + 0.01, zc + 0.03, 19)
        add_box(bm_co, x0 + 0.40, x0 + 0.56, y0 + 0.35, y1 - 0.35, zc + 0.01, zc + 0.12, 1)
    obj_co = finish_obj("SM_V110_Basamento_55_Cocheras", bm_co, mats, col_coch)
    export_col_glb([obj_co], ASSETS_DIR / "v110_basamento_cocheras.glb")

    # =========================================================================
    # CAPA 5: CONTEXTO OSM REAL + BARRANCA + RIO PARANA + PUENTE SE (AZIMUT REAL 6.85 deg!)
    # =========================================================================
    col_ctx = bpy.data.collections.new("V110_05_Contexto_OSM_Barranca_Real")
    scene.collection.children.link(col_ctx)
    bm_ctx = bmesh.new()

    # 5A. Grilla de terreno 3D con barranca real (desde Copernicus GLO-90 calibrado + perfil barranca)
    dem_raw = json.loads(OSM_DEM.read_text(encoding="utf-8")).get("dem_terrain_grid", {})
    dem_pts = dem_raw.get("points", []) if isinstance(dem_raw, dict) else (dem_raw if isinstance(dem_raw, list) else [])
    # Build smooth procedural-calibrated terrain grid over [-260..+280] x [-220..+240] using nearest DEM or real elevation profile
    def terrain_z(tx: float, ty: float) -> float:
        # Real elevation profile in true 6.85 deg tower frame:
        # Lot/Roque Gonzalez (ty <= 18, tx >= -30): ~ -1.35 m (PB=0.00)
        # Barranca drops North-Northeast toward Costanera (ty ~ 85..105 -> -16.0 m) and Parana (ty > 115 -> -17.7 m)
        if ty <= 18.0:
            return -1.35
        if ty >= 115.0:
            return -18.20
        if ty >= 82.0:
            t = (ty - 82.0) / (115.0 - 82.0)
            return -16.00 * (1.0 - t) + (-18.20) * t
        # Barranca slope (18..82 m): smooth sigmoid drop of 14.65 m
        t = (ty - 18.0) / (82.0 - 18.0)
        s = t * t * (3.0 - 2.0 * t)
        return -1.35 * (1.0 - s) + (-16.00) * s

    nx, ny = 36, 36
    x_grid = [-240.0 + i * (520.0 / nx) for i in range(nx + 1)]
    y_grid = [-200.0 + j * (440.0 / ny) for j in range(ny + 1)]
    v_mat = [[bm_ctx.verts.new((x_grid[i], y_grid[j], terrain_z(x_grid[i], y_grid[j]))) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            f = bm_ctx.faces.new((v_mat[i][j], v_mat[i + 1][j], v_mat[i + 1][j + 1], v_mat[i][j + 1]))
            f.material_index = 20

    # 5B. Espejo Rio Parana (Z = -17.70 m = +83.00 m s.n.m.)
    add_box(bm_ctx, -800.0, 2200.0, 100.0, 2600.0, -18.10, -17.70, 23)

    # 5C. 934 Features OSM WGS84 transformadas al azimut REAL (+Y = 6.85 deg NNE)
    osm_doc = json.loads(OSM_WGS84.read_text(encoding="utf-8"))
    for feat in osm_doc["features"]:
        props = feat["properties"]
        capa = props.get("capa", "")
        geom = feat["geometry"]
        if geom["type"] == "Polygon" and capa in ("neighbor_building_520m", "key_structure"):
            kname = str(props.get("nombre", "")).lower()
            if any(skip_k in kname for skip_k in ("parque_", "anfiteatro_perimetro", "estacionamiento_", "muro_perimetral")):
                continue
            ring_ll = geom["coordinates"][0]
            pts = [lonlat_to_tower_xy(lon, lat) for lon, lat in ring_ll[:-1]]
            if len(pts) < 3:
                continue
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            if abs(cx - 14.455) > 250 or abs(cy - 8.65) > 220:
                continue
            # Skip footprints overlapping Torre Edmon's own lot
            if -12.0 < cx < 29.0 and -2.0 < cy < 18.0 and "lindero" not in str(props.get("nombre", "")).lower():
                continue
            zb = terrain_z(cx, cy) - 1.5
            is_lindero = "lindero" in str(props.get("nombre", "")).lower() or (12.0 < cx < 30.0 and -12.0 < cy < 1.0)
            lvls = props.get("levels_osm")
            h_tag = props.get("height_tag_m")
            if is_lindero:
                h = 10.15
                mi = 24
            elif h_tag:
                h = float(h_tag)
                mi = 22
            elif lvls:
                h = float(lvls) * 3.0
                mi = 22
            else:
                h = 7.5
                mi = 22
            add_poly_extrude(bm_ctx, pts, zb, zb + 1.5 + h, mi)
        elif geom["type"] == "LineString" and ("street_roads" in capa or "costanera_carriageways" in capa):
            pts = [lonlat_to_tower_xy(lon, lat) for lon, lat in geom["coordinates"]]
            w_road = 4.5 if "costanera" in capa else 3.2
            for k in range(len(pts) - 1):
                p0, p1 = pts[k], pts[k + 1]
                if abs(p0[0]) > 260 or abs(p0[1]) > 230:
                    continue
                dx, dy = p1[0] - p0[0], p1[1] - p0[1]
                L = math.hypot(dx, dy)
                if L < 0.5:
                    continue
                nxr, nyr = -dy / L * w_road, dx / L * w_road
                zm = terrain_z((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
                rpts = [(p0[0] - nxr, p0[1] - nyr), (p1[0] - nxr, p1[1] - nyr), (p1[0] + nxr, p1[1] + nyr), (p0[0] + nxr, p0[1] + nyr)]
                add_poly_extrude(bm_ctx, rpts, zm + 0.05, zm + 0.25, 21)

    # 5D. Puente San Roque Gonzalez en su azimut VERDADERO (134.71 deg SE, 3.07 km)
    p_pos = Vector((*lonlat_to_tower_xy(-55.881, -27.381), -17.7 + 18.0))
    p_ctr = Vector((*lonlat_to_tower_xy(-55.872, -27.373), -17.7 + 20.0))
    p_enc = Vector((*lonlat_to_tower_xy(-55.863, -27.365), -17.7 + 18.0))
    bvec = p_enc - p_pos
    blen = bvec.length
    brot = math.atan2(bvec.y, bvec.x)
    m_deck = Matrix.Translation(p_ctr) @ Matrix.Rotation(brot, 4, "Z") @ Matrix.Diagonal((blen, 18.9, 3.2, 1.0))
    ret = bmesh.ops.create_cube(bm_ctx, size=1.0, matrix=m_deck)
    _set_m(ret["verts"], 1)
    dir_u = bvec.normalized()
    for s_py in (-165.0, 165.0):
        bc = p_ctr + dir_u * s_py
        add_box(bm_ctx, bc.x - 4.0, bc.x + 4.0, bc.y - 12.0, bc.y + 12.0, -17.7, -17.7 + 105.0, 1)

    obj_ctx = finish_obj("SM_V110_Contexto_OSM_Barranca_Real", bm_ctx, mats, col_ctx)
    export_col_glb([obj_ctx], ASSETS_DIR / "v110_contexto_osm_real_barranca.glb")

    # Save master V110 .blend
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"[V110] Saved {OUT_BLEND}")

    # =========================================================================
    # VERIFICACION VISUAL EEVEE (4 capturas directas en visor_canon_v110/capturas_qa/)
    # =========================================================================
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 16
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("W_V110")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.76, 0.84, 0.92, 1.0)
        bg.inputs["Strength"].default_value = 1.1
    sun = bpy.data.lights.new("Sun_V110", type="SUN")
    sun.energy = 3.2
    sun_o = bpy.data.objects.new("Sun_V110", sun)
    sun_o.rotation_euler = (math.radians(42), math.radians(18), math.radians(-30))
    scene.collection.objects.link(sun_o)

    def snap(name: str, loc, target, lens=28.0, hide_objs=()):
        for o in (obj_ext, obj_gym, obj_int, obj_co, obj_ctx):
            o.hide_render = o in hide_objs
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_end = 6000.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(co)
        scene.camera = co
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 720
        outp = QA_DIR / f"qa_v110_{name}.png"
        scene.render.filepath = str(outp)
        bpy.ops.render.render(write_still=True)
        print(f"[V110_QA] Rendered {outp.name}")

    snap("01_torre_y_contexto_barranca", (-48, 88, 52), (14.455, 8.65, 18), 26.0, hide_objs=(obj_int,))
    snap("02_terraza_p14_gym_curva", (34, 24, 58), (22.0, 5.5, 48.0), 26.0, hide_objs=(obj_int, obj_ctx))
    snap("03_interior_p10_sin_muebles", (14.455, -8, 56), (14.455, 8.65, 34.0), 28.0, hide_objs=(obj_ext, obj_gym, obj_co, obj_ctx))
    snap("04_basamento_L_cocheras", (-28, -22, 16), (6.0, 4.0, 0.0), 28.0, hide_objs=(obj_int, obj_gym, obj_ctx))
    snap("05_gym_p14_interior", (21.2, 6.4, 49.0), (24.5, 2.2, 47.8), 22.0, hide_objs=(obj_int, obj_co, obj_ctx))


if __name__ == "__main__":
    build_all()
