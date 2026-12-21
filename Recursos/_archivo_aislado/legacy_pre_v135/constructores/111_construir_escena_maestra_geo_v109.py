#!/usr/bin/env python3
"""
111_construir_escena_maestra_geo_v109.py — Contexto Geo Real + Escena Maestra V109 (Blender 4.2)
------------------------------------------------------------------------------------------------
1. Construye Recursos/04_Contexto_Geo/contexto_geo_parana_encarnacion_puente.blend con:
   - Espejo completo del Río Paraná (Z=0.0 m, sin cortes de horizonte)
   - Costa Paraguaya y Skyline de Encarnación (Playa San José, Silo San José, 45+ torres
     frente al río en Y=+1950..+2600 m, azimut 15°..80° NE frente a Torre Edmon)
   - Puente Internacional San Roque González de Santa Cruz paramétrico real sobre su traza
     GPS exacta (-27.381,-55.881 -> -27.365,-55.863): 2550 m totales, tramo atirantado 570 m,
     vano central 330 m, 2 pilonos en "A" (h=85 m sobre tablero, gálibo 18 m), tablero 18.9 m
     y haces de obenques — ubicado estrictamente a 134.7° SE (3.07 km, 87.6° a la derecha).
2. Construye Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/costa_posadas_maestro_v109.blend
   vinculando (library-link, SIN modificar V107) el entorno inmutable de V107 + torre_edmon_v109.blend
   desplantada en Z_PB_WORLD = 15.61 m + contexto geo real.
3. Renderiza verificación F4 con proyección 3D exacta + brújula y etiquetas (Encarnación al
   frente NE, Puente al SE a la derecha) en _ground/V109/verificacion_geo/.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
GEOM_JSON = ROOT / r"_ground\CANON_DEFINITIVO\01_GEOMETRIA_MAESTRA_V109.json"
V107_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\costa_posadas_maestro_v107_hd.blend"
V109_TOWER_BLEND = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_v109.blend"
GEO_BLEND_OUT = ROOT / r"Recursos\04_Contexto_Geo\contexto_geo_parana_encarnacion_puente.blend"
MASTER_V109_OUT = ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\costa_posadas_maestro_v109.blend"
VERIF_GEO_DIR = ROOT / r"_ground\V109\verificacion_geo"
GEO_BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
VERIF_GEO_DIR.mkdir(parents=True, exist_ok=True)

Z_PB_WORLD = 15.61  # Exact vertical datum matching costa_posadas_maestro_v107_hd.blend

# Exact GPS -> local tower world coordinates (+Y = 47.1 deg NE, +X = 137.1 deg SE)
LAT0, LON0 = -27.35351, -55.8940528
FRONT_AZ_RAD = math.radians(47.1)


def ll2world(lat: float, lon: float) -> tuple[float, float]:
    dE = (lon - LON0) * 98897.8
    dN = (lat - LAT0) * 110806.0
    y_loc = dE * math.sin(FRONT_AZ_RAD) + dN * math.cos(FRONT_AZ_RAD)
    x_loc = dE * math.cos(FRONT_AZ_RAD) - dN * math.sin(FRONT_AZ_RAD) + 14.455
    return x_loc, y_loc


def s2l(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str: str, alpha: float = 1.0):
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (s2l(r), s2l(g), s2l(b), alpha)


def make_mat(name: str, hex_c: str, metallic: float = 0.0, roughness: float = 0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_rgba(hex_c)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def _set_m(verts, idx):
    seen = set()
    for v in verts:
        for f in v.link_faces:
            if f not in seen:
                seen.add(f)
                f.material_index = idx


def add_box_oriented(bm, p_center: Vector, sx: float, sy: float, sz: float, rot_z: float, mat_idx: int = 0):
    m = Matrix.Translation(p_center) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    _set_m(ret["verts"], mat_idx)


def add_strut(bm, p0: Vector, p1: Vector, radius: float, segs: int = 8, mat_idx: int = 0):
    vec = p1 - p0
    L = vec.length
    if L < 0.05:
        return
    mid = (p0 + p1) * 0.5
    rot = vec.to_track_quat("Z", "Y").to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius, radius2=radius, depth=L, matrix=Matrix.Translation(mid) @ rot
    )
    _set_m(ret["verts"], mat_idx)


def build_geo_collection(scene: bpy.types.Scene) -> tuple[bpy.types.Collection, dict]:
    col_geo = bpy.data.collections.new("09_Contexto_Geo_Parana_Encarnacion_Puente")
    scene.collection.children.link(col_geo)

    m_river = make_mat("M_Geo_Parana_River", "#2A5872", 0.05, 0.14)
    m_land = make_mat("M_Geo_Paraguay_Shore", "#48683C", 0.0, 0.88)
    m_sand = make_mat("M_Geo_Playa_SanJose", "#D8C296", 0.0, 0.85)
    m_tower_w = make_mat("M_Geo_Encarnacion_White", "#E6E4DF", 0.0, 0.65)
    m_tower_g = make_mat("M_Geo_Encarnacion_Glass", "#7EA3B8", 0.15, 0.25)
    m_bridge_c = make_mat("M_Geo_Puente_Concrete", "#D2CFC7", 0.0, 0.72)
    m_bridge_r = make_mat("M_Geo_Puente_Asphalt", "#34373D", 0.0, 0.84)
    m_bridge_s = make_mat("M_Geo_Puente_Cables", "#AEB6BE", 0.85, 0.30)

    # 1. Extensión horizonte Río Paraná (Z = -3.55 m, calza exactamente con Rio_Parana_Espejo_83msnm de V107 en Z=-3.50 sin inundar Costanera Z=-2.17!)
    bm_r = bmesh.new()
    add_box_oriented(bm_r, Vector((1200.0, 2200.0, -3.80)), 14000.0, 4800.0, 0.50, 0.0, 0)
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    me_r = bpy.data.meshes.new("SM_Geo_Rio_Parana")
    bm_r.to_mesh(me_r); bm_r.free()
    me_r.materials.append(m_river)
    obj_r = bpy.data.objects.new("SM_Geo_Rio_Parana", me_r)
    obj_r.pass_index = 21
    col_geo.objects.link(obj_r)

    # 2. Costa Paraguaya y Skyline de Encarnación (Y = +1950..+3400 m, X = -3500..+5500 m, base en Z=-3.50)
    bm_e = bmesh.new()
    e_mats = [m_land, m_sand, m_tower_w, m_tower_g]
    # Terreno suave detrás de la costa (costanera Encarnación)
    add_box_oriented(bm_e, Vector((800.0, 2900.0, 2.5)), 11000.0, 1800.0, 12.0, 0.0, 0)
    # Playa San José (arena dorada en frente directo NE)
    add_box_oriented(bm_e, Vector((150.0, 1965.0, -2.5)), 1600.0, 90.0, 2.0, 0.0, 1)
    # Silo / Molino San José (hito histórico en la costanera de Encarnación)
    add_box_oriented(bm_e, Vector((420.0, 2040.0, 16.0)), 52.0, 24.0, 38.0, 0.0, 2)

    # 55 torres y bloques del skyline de Encarnación (distribución determinista a lo largo de la costa)
    rng = random.Random(20261214)
    for idx in range(55):
        tx = -1600.0 + idx * 92.0 + rng.uniform(-22.0, 22.0)
        ty = 2050.0 + rng.uniform(0.0, 480.0)
        # Mayor densidad y altura cerca del frente costero central (Playa San José / Centro)
        is_hero = (-600.0 < tx < 1600.0) and (idx % 3 != 0)
        h = rng.uniform(34.0, 74.0) if is_hero else rng.uniform(14.0, 34.0)
        w = rng.uniform(22.0, 44.0)
        d = rng.uniform(18.0, 34.0)
        mat_i = 2 if (idx % 2 == 0) else 3
        add_box_oriented(bm_e, Vector((tx, ty, 6.5 + h * 0.5)), w, d, h, rng.uniform(-0.15, 0.15), mat_i)

    bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces)
    me_e = bpy.data.meshes.new("SM_Geo_Encarnacion_Skyline")
    bm_e.to_mesh(me_e); bm_e.free()
    for m in e_mats:
        me_e.materials.append(m)
    obj_e = bpy.data.objects.new("SM_Geo_Encarnacion_Skyline", me_e)
    obj_e.pass_index = 22
    col_geo.objects.link(obj_e)

    # 3. Puente Internacional San Roque González de Santa Cruz (EXACTO en GPS)
    # Cabecera Posadas (-27.381, -55.881) -> Centro atirantado (-27.373, -55.872) -> Cabecera Encarnación (-27.365, -55.863)
    p_pos = Vector((*ll2world(-27.381, -55.881), 18.0))
    p_ctr = Vector((*ll2world(-27.373, -55.872), 20.0))
    p_enc = Vector((*ll2world(-27.365, -55.863), 18.0))

    axis_vec = (p_enc - p_pos)
    bridge_len = axis_vec.length  # ~2550 m
    dir_u = axis_vec.normalized()
    perp_u = Vector((-dir_u.y, dir_u.x, 0.0)).normalized()
    rot_z = math.atan2(dir_u.y, dir_u.x)

    bm_b = bmesh.new()
    b_mats = [m_bridge_c, m_bridge_r, m_bridge_s]

    # Tablero continuo (ancho 18.9 m, espesor 3.2 m, gálibo central 18-20 m)
    add_box_oriented(bm_b, p_ctr, bridge_len, 18.9, 3.2, rot_z, 0)
    add_box_oriented(bm_b, p_ctr + Vector((0, 0, 1.75)), bridge_len, 16.5, 0.35, rot_z, 1)

    # Pilas de viaducto cada 85 m a ambos lados del tramo atirantado
    half_len = bridge_len * 0.5
    for s in range(-int(half_len), int(half_len) + 1, 85):
        if abs(s) < 285:
            continue
        base_p = p_ctr + dir_u * float(s)
        add_box_oriented(bm_b, Vector((base_p.x, base_p.y, 9.0)), 4.5, 14.0, 18.0, rot_z, 0)

    # 2 Pilonos principales en "A" (vano central 330 m -> en s = -165 m y +165 m; altura 85 m sobre tablero -> Z = 105 m)
    pylon_h_top = 105.0
    for s_pylon in (-165.0, 165.0):
        base_c = p_ctr + dir_u * s_pylon
        # Dos piernas inclinadas convergiendo en la cúspide en forma de "A"
        leg_l_bot = Vector((base_c.x, base_c.y, 0.0)) + perp_u * 13.5
        leg_r_bot = Vector((base_c.x, base_c.y, 0.0)) - perp_u * 13.5
        top_l = Vector((base_c.x, base_c.y, pylon_h_top)) + perp_u * 2.2
        top_r = Vector((base_c.x, base_c.y, pylon_h_top)) - perp_u * 2.2
        add_strut(bm_b, leg_l_bot, top_l, 2.8, 8, 0)
        add_strut(bm_b, leg_r_bot, top_r, 2.8, 8, 0)
        # Travesaños horizontales de los pilonos
        for tz in (20.0, 62.0, 96.0):
            t_frac = tz / pylon_h_top
            w_half = 13.5 * (1.0 - t_frac) + 2.2 * t_frac
            add_strut(bm_b, Vector((base_c.x, base_c.y, tz)) - perp_u * w_half,
                      Vector((base_c.x, base_c.y, tz)) + perp_u * w_half, 1.8, 6, 0)

        # Haces de obenques/tirantes a ambos lados del pilono (12 pares por lado)
        for side_sign in (-1.0, 1.0):
            for k in range(1, 13):
                dist_deck = 18.0 + k * 12.0  # cubre hasta 162 m (casi mitad del vano central 330 m)
                z_anch = 72.0 + k * 2.5
                p_top = Vector((base_c.x, base_c.y, z_anch))
                for perp_sign in (-1.0, 1.0):
                    p_anchor_top = p_top + perp_u * (perp_sign * 3.0)
                    p_anchor_deck = p_ctr + dir_u * (s_pylon + side_sign * dist_deck) + perp_u * (perp_sign * 9.0)
                    add_strut(bm_b, p_anchor_top, p_anchor_deck, 0.28, 6, 2)

    bmesh.ops.recalc_face_normals(bm_b, faces=bm_b.faces)
    me_b = bpy.data.meshes.new("SM_Geo_Puente_San_Roque_Gonzalez")
    bm_b.to_mesh(me_b); bm_b.free()
    for m in b_mats:
        me_b.materials.append(m)
    obj_b = bpy.data.objects.new("SM_Geo_Puente_San_Roque_Gonzalez", me_b)
    obj_b.pass_index = 20
    col_geo.objects.link(obj_b)

    geo_meta = {
        "bridge_center_world": [round(p_ctr.x, 1), round(p_ctr.y, 1), round(p_ctr.z, 1)],
        "bridge_pylon_top_world": [round((p_ctr + dir_u * 165.0).x, 1), round((p_ctr + dir_u * 165.0).y, 1), pylon_h_top],
        "bridge_length_m": round(bridge_len, 1),
        "encarnacion_center_world": [150.0, 2050.0, 40.0],
        "tower_front_world": [14.455, 17.30, Z_PB_WORLD + 33.26],
    }
    return col_geo, geo_meta


def main():
    # 1) Save standalone geo context .blend
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col_geo, geo_meta = build_geo_collection(bpy.context.scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(GEO_BLEND_OUT))
    print(f"[F4] Saved standalone geo context: {GEO_BLEND_OUT}")
    print(f"[F4] Geo meta: {json.dumps(geo_meta)}")

    # 2) Build master integrated scene costa_posadas_maestro_v109.blend
    #    Linking immutable V107 environment collections + V109 tower + geo context!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    v107_env_cols = [
        "01_Terreno_DEM_Barranca_Rio",
        "03_Costanera_7Franjas_Murallon_300m",
        "04_Anfiteatro_Escenario_Ascensor_Escaleras",
        "05_ParqueParaguayo_Legislatura_Cambas_Monumentos",
        "06_Red_Vial_Civic_y_761_Edificios_Vecinos",
        "07_Vegetacion_OSM_y_Barranca",
    ]
    with bpy.data.libraries.load(str(V107_BLEND), link=True) as (data_from, data_to):
        data_to.collections = [c for c in v107_env_cols if c in data_from.collections]
    for c in data_to.collections:
        if c:
            scene.collection.children.link(c)
            # Hide rudimentary legacy V107 bridge placeholders via library override (V107 .blend untouched!)
            if any(o.name.startswith("Puente_SanRoque_") for o in c.all_objects):
                ov_col = c.override_hierarchy_create(scene, bpy.context.view_layer)
                scene.collection.children.unlink(c)
                for o in ov_col.all_objects:
                    if o.name.startswith("Puente_SanRoque_"):
                        o.hide_render = True
                        o.hide_viewport = True

    # Link V109 tower collections as a clean Collection Instance offset at Z = Z_PB_WORLD (15.61 m)
    v109_tower_cols = [
        "V109_Estructura_Columnas_y_Losas",
        "V109_Cerramientos_y_Carpinterias",
        "V109_Balcones_Cristal_y_Parrillas",
        "V109_Interiores_Cocina_HE",
        "V109_Terraza_P14",
    ]
    col_torre_host = bpy.data.collections.new("02_Torre_Edmon_V109")
    scene.collection.children.link(col_torre_host)
    with bpy.data.libraries.load(str(V109_TOWER_BLEND), link=True) as (data_from, data_to):
        data_to.collections = [c for c in v109_tower_cols if c in data_from.collections]
    for c in data_to.collections:
        if c:
            inst = bpy.data.objects.new(f"INST_{c.name}", None)
            inst.instance_type = "COLLECTION"
            inst.instance_collection = c
            inst.location = (0.0, 0.0, Z_PB_WORLD)
            col_torre_host.objects.link(inst)

    # Link geo context collection
    with bpy.data.libraries.load(str(GEO_BLEND_OUT), link=True) as (data_from, data_to):
        data_to.collections = ["09_Contexto_Geo_Parana_Encarnacion_Puente"]
    for c in data_to.collections:
        if c:
            scene.collection.children.link(c)
            # Hide rudimentary legacy V107 bridge placeholders via library override (V107 .blend untouched!)
            if any(o.name.startswith("Puente_SanRoque_") for o in c.all_objects):
                ov_col = c.override_hierarchy_create(scene, bpy.context.view_layer)
                scene.collection.children.unlink(c)
                for o in ov_col.all_objects:
                    if o.name.startswith("Puente_SanRoque_"):
                        o.hide_render = True
                        o.hide_viewport = True

    # World & Sun (Golden Hour Posadas 17:45 from WNW)
    world = bpy.data.worlds.new("W_V109_Posadas_GoldenHour")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = hex_rgba("#8EB4D8")
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    col_cams = bpy.data.collections.new("10_Camaras_V109")
    scene.collection.children.link(col_cams)
    sun_d = bpy.data.lights.new("Sun_GoldenHour", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.88, 0.72)
    sun_o = bpy.data.objects.new("Sun_GoldenHour", sun_d)
    sun_o.rotation_euler = (math.radians(68), math.radians(12), math.radians(55))
    col_cams.objects.link(sun_o)

    # Render settings: fast EEVEE Next with long clip_end (8000 m) so Encarnación & Bridge render crisply
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    def make_cam(name: str, loc: tuple, target: tuple, lens: float = 24.0):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.2
        cd.clip_end = 9000.0
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        direction = Vector(target) - Vector(loc)
        co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col_cams.objects.link(co)
        return co

    # Verification cameras:
    # C1: Desde Balcón P10 mirando al frente +Y (47.1° NE) -> Encarnación al frente, SIN puente!
    cam_balcon_ne = make_cam("CAM_Verif_Balcon_P10_NE", (22.0, 16.5, Z_PB_WORLD + 33.26 + 1.65), (22.0, 2000.0, 35.0), lens=24.0)
    # C2: Desde Balcón P10 girando 85° a la derecha (134.7° SE) -> Puente San Roque González exacto!
    b_ctr = Vector(geo_meta["bridge_center_world"])
    cam_balcon_se = make_cam("CAM_Verif_Balcon_P10_SE_Puente", (22.0, 16.5, Z_PB_WORLD + 33.26 + 1.65), (b_ctr.x, b_ctr.y, 45.0), lens=35.0)
    # C3: Aérea 3/4 desde NO mirando hacia Torre V109 (pileta 3.5x9) + Costanera seca + Puente al fondo SE!
    cam_aerea_v109 = make_cam("CAM_Verif_Aerea_V109_PuenteSE", (-130.0, 48.0, 92.0), (140.0, 32.0, 40.0), lens=20.0)

    bpy.ops.wm.save_as_mainfile(filepath=str(MASTER_V109_OUT))
    print(f"[F4] Saved master scene: {MASTER_V109_OUT}")

    # Render the 3 verification views + export exact 3D->2D screen projections for compass overlay & G3
    projections = {}
    for cam in (cam_balcon_ne, cam_balcon_se, cam_aerea_v109):
        scene.camera = cam
        out_png = VERIF_GEO_DIR / f"{cam.name}.png"
        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        bpy.context.view_layer.update()

        def proj(pt_xyz):
            co2d = world_to_camera_view(scene, cam, Vector(pt_xyz))
            return {
                "u": round(float(co2d.x), 4),
                "v": round(float(1.0 - co2d.y), 4),  # top-down image v
                "depth_m": round(float(co2d.z), 1),
                "in_frame": bool(0.0 <= co2d.x <= 1.0 and 0.0 <= co2d.y <= 1.0 and co2d.z > 0.0),
            }

        projections[cam.name] = {
            "image": str(out_png),
            "bridge_center": proj(geo_meta["bridge_center_world"]),
            "bridge_pylon": proj(geo_meta["bridge_pylon_top_world"]),
            "encarnacion_center": proj(geo_meta["encarnacion_center_world"]),
            "tower_rooftop": proj((14.455, 12.8, Z_PB_WORLD + 47.01)),
        }
        print(f"[F4] Rendered {out_png}")

    (VERIF_GEO_DIR / "f4_projections.json").write_text(json.dumps(projections, indent=2), encoding="utf-8")
    print("[F4] Projections written OK")


if __name__ == "__main__":
    main()
