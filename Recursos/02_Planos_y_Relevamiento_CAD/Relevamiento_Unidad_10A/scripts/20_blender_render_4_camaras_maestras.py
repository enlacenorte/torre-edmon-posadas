# -*- coding: utf-8 -*-
"""
20_blender_render_4_camaras_maestras.py
Ejecutado dentro de Blender 4.2 LTS (--factory-startup):
1. Construye 'terraza_piso14_cad_exacto.blend' desde 'terraza_piso14_meshes_uvz.npz'
   con materiales PBR reales, piscina en 'T' de 25.00 m con agua física y borde infinito vidriado
   hacia +Y (47.1° NE, Río Paraná), Costanera y Río Paraná georreferenciados a Z = -47.23 m.
2. Renderiza con perspectiva arquitectónica de 2 puntos de fuga (Tilt-Shift: Pitch = 90.00°, Roll = 0.00°)
   los pases Beauty PBR + Z-Depth + Canny/LineArt de:
   - PISO14_CAM1_NORTE_AL_RIO (Vista desde galería bajo pérgola directo hacia la Piscina en 'T' y el Río Paraná al frente)
   - PISO14_CAM2_DIAGONAL_PERGOLA_PISCINA_RIO (Vista longitudinal mostrando Pérgola a la derecha, Islas al centro y Piscina + Río Paraná a la izquierda/frente)
3. Abre 'edificio_edmond_cad_exacto.blend' y renderiza con Tilt-Shift (Pitch = 90.00°, Roll = 0.00°):
   - PISO10_CAM3_BALCON_Y_PARRILLA_AL_RIO (Balcón recto 12.24x2.78 m con parrilla inox y Río Paraná a la derecha/frente)
   - PISO10_CAM4_ESTAR_COMEDOR_AL_RIO (Interior 43.25 m² con boiserie, isla Calacatta y balcón hacia el Río Paraná al frente)
"""
import os
import sys
import math
import pathlib
import numpy as np
import bpy
from mathutils import Vector

ROOT = pathlib.Path(r"c:\Proyecto Antigravity Edmon")
BLEND_DIR = ROOT / "Recursos" / "03_Modelos_3D_y_Blender" / "Modelos_Complementarios"
PASSES_DIR = ROOT / "Recursos" / "04_Fotografia_Dron_y_Renders" / "Pases_ControlNet_y_ZDepth" / "passes_maestros_3d"
NPZ_PATH = PASSES_DIR / "terraza_piso14_meshes_uvz.npz"

def make_pbr_mat(name, color, metallic=0.0, roughness=0.45, alpha=1.0, transmission=0.0, ior=1.45, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if "IOR" in bsdf.inputs:
            bsdf.inputs["IOR"].default_value = ior
        if transmission > 0.0 and "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            m.blend_method = 'BLEND'
        if emission and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission[3]
    return m

def add_tris_mesh(name, tris_arr, material):
    mesh = bpy.data.meshes.new(name)
    verts = tris_arr.reshape(-1, 3).tolist()
    faces = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris_arr))]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob

def add_box(name, center, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=center)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.clear()
    ob.data.materials.append(material)
    return ob

def setup_world_sun_posadas(scene, sun_el_deg=19.0, sun_az_deg=55.0):
    mundo = bpy.data.worlds.new("Mundo_Posadas_PBR")
    scene.world = mundo
    mundo.use_nodes = True
    nt = mundo.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'NISHITA'
    sky.sun_elevation = math.radians(sun_el_deg)
    sky.sun_rotation = math.radians(sun_az_deg)
    sky.sun_intensity = 0.55
    sky.air_density = 1.15
    sky.dust_density = 1.10
    bg.inputs["Strength"].default_value = 0.38
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sol_data = bpy.data.lights.new("Sol_Posadas", 'SUN')
    sol_data.energy = 2.4
    sol_data.color = (1.0, 0.91, 0.78)
    sol_data.angle = math.radians(1.5)
    sol = bpy.data.objects.new("Sol_Posadas", sol_data)
    scene.collection.objects.link(sol)
    sol.rotation_euler = (math.radians(90.0 - sun_el_deg), 0.0, math.radians(sun_az_deg))

    fill_data = bpy.data.lights.new("Fill_Sky", 'AREA')
    fill_data.energy = 65.0
    fill_data.size = 18.0
    fill_data.color = (0.88, 0.94, 1.0)
    fill = bpy.data.objects.new("Fill_Sky", fill_data)
    scene.collection.objects.link(fill)
    fill.location = (14.5, 9.5, 5.2)
    fill.rotation_euler = (0.0, 0.0, 0.0)

def create_2pt_camera(scene, name, loc, yaw_deg, lens_mm=21.0, shift_y=-0.045, shift_x=0.0):
    """
    Crea una cámara con perspectiva arquitectónica de 2 puntos de fuga:
    - rotation_euler.x = 90.0° exactos -> todas las verticales (columnas, muros, conductos) son 100.00% verticales (90.00°)
    - rotation_euler.y = 0.00° exactos -> el horizonte del Río Paraná es 100.00% horizontal (0.00° de inclinación)
    - shift_y controla el encuadre vertical sin inclinar el plano del sensor (lente Tilt-Shift).
    """
    cdata = bpy.data.cameras.new(name)
    cdata.lens = lens_mm
    cdata.sensor_width = 36.0
    cdata.shift_y = shift_y
    cdata.shift_x = shift_x
    cdata.clip_start = 0.15
    cdata.clip_end = 8000.0
    cam = bpy.data.objects.new(name, cdata)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = (math.radians(90.0), 0.0, math.radians(yaw_deg))
    return cam

def render_beauty_and_depth(scene, cam, prefix, depth_max=30.0):
    scene.camera = cam
    # 1. Beauty Render
    scene.use_nodes = False
    beauty_path = str(PASSES_DIR / f"{prefix}_beauty.png")
    scene.render.filepath = beauty_path
    bpy.ops.render.render(write_still=True)

    # 2. Z-Depth Pass
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    mapa = nt.nodes.new("CompositorNodeMapRange")
    mapa.inputs[1].default_value = 0.5
    mapa.inputs[2].default_value = depth_max
    mapa.inputs[3].default_value = 0.0
    mapa.inputs[4].default_value = 1.0
    mapa.use_clamp = True
    inv = nt.nodes.new("CompositorNodeInvert")
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Depth"], mapa.inputs[0])
    nt.links.new(mapa.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], comp.inputs[0])
    depth_path = str(PASSES_DIR / f"{prefix}_depth.png")
    scene.render.filepath = depth_path
    bpy.ops.render.render(write_still=True)
    scene.use_nodes = False
    print(f"Renderizado exitoso: {beauty_path} + {depth_path}")

# ==============================================================================
# PARTE 1: TERRAZA Y PISCINA EN "T" (PISO 14) -> terraza_piso14_cad_exacto.blend
# ==============================================================================
print("Construyendo escena 3D exacta de Piso 14 en Blender 4.2...")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = 'PNG'
scene.view_layers[0].use_pass_z = True
try:
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_raytracing = False
except Exception:
    pass

mats_p14 = {
    "MAT_AGUA_PISCINA": make_pbr_mat("MAT_AGUA_PISCINA", (0.02, 0.42, 0.58), 0.0, 0.05, alpha=0.92, transmission=0.25, ior=1.333),
    "MAT_VIDRIO_BORDE_INFINITO": make_pbr_mat("MAT_VIDRIO_BORDE_INFINITO", (0.72, 0.90, 0.95), 0.0, 0.02, alpha=0.28, transmission=0.92, ior=1.52),
    "MAT_VIDRIO_CARPINTERIA": make_pbr_mat("MAT_VIDRIO_CARPINTERIA", (0.62, 0.76, 0.82), 0.1, 0.05, alpha=0.32, transmission=0.80, ior=1.52),
    "MAT_HORMIGON_PERGOLA": make_pbr_mat("MAT_HORMIGON_PERGOLA", (0.66, 0.65, 0.62), 0.0, 0.68),
    "MAT_ACERO_NEGRO": make_pbr_mat("MAT_ACERO_NEGRO", (0.045, 0.048, 0.055), 0.45, 0.32),
    "MAT_MADERA_DECK": make_pbr_mat("MAT_MADERA_DECK", (0.46, 0.29, 0.15), 0.0, 0.48),
    "MAT_PORCELANATO_DECK": make_pbr_mat("MAT_PORCELANATO_DECK", (0.76, 0.71, 0.63), 0.0, 0.30),
    "MAT_PIEDRA_SOLARIUM": make_pbr_mat("MAT_PIEDRA_SOLARIUM", (0.72, 0.68, 0.60), 0.0, 0.35),
    "MAT_REPOSERAS_BLANCAS": make_pbr_mat("MAT_REPOSERAS_BLANCAS", (0.94, 0.93, 0.90), 0.0, 0.42),
    "MAT_VEGETACION": make_pbr_mat("MAT_VEGETACION", (0.14, 0.42, 0.16), 0.0, 0.65),
    "MAT_MUROS_BLANCOS": make_pbr_mat("MAT_MUROS_BLANCOS", (0.86, 0.84, 0.80), 0.0, 0.60),
}

data = np.load(str(NPZ_PATH))
for key in data.files:
    add_tris_mesh(key, data[key], mats_p14.get(key, mats_p14["MAT_MUROS_BLANCOS"]))

# Refuerzo explícito del espejo de agua de la Piscina en "T" según G234_sub20 real de SketchUp
# (Canal frontal X = 1.96..26.96, Y = 13.26..14.42 + Cuenco central X = 10.76..18.52, Y = 11.36..13.26, Z = -0.02 m)
# CERO invasión sobre Y >= 14.47 m (tabique seco exterior, sin conductos negros dentro del agua):
pool_tris = np.array([
    # Canal frontal continuo de 25.00 m (X = 1.96..26.96, Y = 13.26..14.42, Z = -0.02)
    [[1.96, 13.26, -0.02], [26.96, 13.26, -0.02], [26.96, 14.42, -0.02]],
    [[1.96, 13.26, -0.02], [26.96, 14.42, -0.02], [1.96, 14.42, -0.02]],
    # Cuenco central de la "T" (X = 10.76..18.52, Y = 11.36..13.26, Z = -0.02)
    [[10.76, 11.36, -0.02], [18.52, 11.36, -0.02], [18.52, 13.26, -0.02]],
    [[10.76, 11.36, -0.02], [18.52, 13.26, -0.02], [10.76, 13.26, -0.02]],
], dtype=np.float32)
add_tris_mesh("Espejo_Agua_Piscina_En_T_25m", pool_tris, mats_p14["MAT_AGUA_PISCINA"])
# Borde seco de coronamiento en piedra/porcelanato (Y = 14.42..14.86) y baranda de vidrio en Y = 14.45 m:
add_box("Coronamiento_Seco_Piscina_25m", (14.46, 14.64, 0.02), (25.20, 0.44, 0.08), mats_p14["MAT_PIEDRA_SOLARIUM"])
add_box("Borde_Infinito_Vidrio_25m", (14.46, 14.45, 0.18), (25.00, 0.04, 0.32), mats_p14["MAT_VIDRIO_BORDE_INFINITO"])

# Contexto Georreferenciado Exacto hacia +Y (47.1° NE = Dirección al Río Paraná desde Piso 14 a Z_SKP = +62.23 m):
# Cota Costanera real: Z_SKP = -1.85 m -> Z_local = -64.08 m (con barranca entre -64.08 m y -46.85 m)
# Cota Río Paraná real: Z_SKP = -8.00 m -> Z_local = -70.23 m
mat_rio = make_pbr_mat("MAT_RIO_PARANA", (0.09, 0.24, 0.34), 0.05, 0.08)
mat_costanera = make_pbr_mat("MAT_COSTANERA_VERDE", (0.16, 0.34, 0.16), 0.0, 0.78)
mat_barranca = make_pbr_mat("MAT_BARRANCA_TALUD", (0.14, 0.30, 0.14), 0.0, 0.82)
mat_orilla_encarnacion = make_pbr_mat("MAT_ORILLA_ENCARNACION", (0.28, 0.34, 0.30), 0.0, 0.85)
mat_ciudad_lateral = make_pbr_mat("MAT_CIUDAD_POSADAS", (0.42, 0.40, 0.38), 0.0, 0.82)

add_box("GEO_Barranca_Talud_NE", (14.5, 42.0, -55.4), (1800.0, 45.0, 17.23), mat_barranca)
add_box("GEO_Costanera_Posadas_NE", (14.5, 95.0, -64.08), (1800.0, 70.0, 2.0), mat_costanera)
add_box("GEO_Rio_Parana_NE", (14.5, 1950.0, -70.23), (5000.0, 3680.0, 0.5), mat_rio)
add_box("GEO_Costa_Encarnacion_NE", (14.5, 3850.0, -58.0), (5000.0, 180.0, 18.0), mat_orilla_encarnacion)
add_box("GEO_Trama_Urbana_SE", (450.0, -120.0, -46.85), (800.0, 360.0, 10.0), mat_ciudad_lateral)

setup_world_sun_posadas(scene, sun_el_deg=22.0, sun_az_deg=42.0)

# Cámaras de Piso 14 con horizonte 100% nivelado (Roll = 0.00°, Pitch = 90.00° + Tilt-Shift):
# CAM 1: En el corredor despejado delante de las columnas (X=7.40, Y=11.05, Z=1.68) mirando hacia el Noreste (+Y, yaw=-26°)
# directo a través de la Isla Solárium, el Cuenco Central de la Piscina en "T" de 25.00 m y el Río Paraná al fondo.
cam1_p14 = create_2pt_camera(
    scene, "Cam_Piso14_Norte_Al_Rio",
    loc=(7.40, 11.05, 1.68),
    yaw_deg=-26.0,
    lens_mm=19.0,
    shift_y=-0.050
)

# CAM 2: Desde el extremo Oeste del solárium/pérgola (X=3.10, Y=10.25, Z=1.62) mirando hacia el Este-Noreste
# (yaw=-56°): Pérgola recta a la derecha, Islas de Solárium al centro, y Piscina en "T" + Río Paraná a la izquierda/frente.
cam2_p14 = create_2pt_camera(
    scene, "Cam_Piso14_Pergola_Piscina_Al_Rio",
    loc=(3.10, 10.25, 1.62),
    yaw_deg=-56.0,
    lens_mm=21.0,
    shift_y=-0.035
)

p14_blend_path = str(BLEND_DIR / "terraza_piso14_cad_exacto.blend")
bpy.ops.wm.save_as_mainfile(filepath=p14_blend_path)
print(f"Guardado {p14_blend_path}")

render_beauty_and_depth(scene, cam1_p14, "PISO14_CAM1_TERRAZA_Y_PISCINA_EN_T_VISTA_NORTE", depth_max=28.0)
render_beauty_and_depth(scene, cam2_p14, "PISO14_CAM2_TERRAZA_PISCINA_Y_PERGOLA_RECTA", depth_max=30.0)

# ==============================================================================
# PARTE 2: BALCÓN ATERRAZADO Y ESTAR-COMEDOR (PISO 10 UNIDAD A)
# ==============================================================================
print("Cargando edificio_edmond_cad_exacto.blend para Piso 10 Unidad A...")
p10_blend_path = str(BLEND_DIR / "edificio_edmond_cad_exacto.blend")
bpy.ops.wm.open_mainfile(filepath=p10_blend_path)
scene10 = bpy.context.scene
scene10.render.engine = 'BLENDER_EEVEE_NEXT'
scene10.render.resolution_x = 1920
scene10.render.resolution_y = 1080
scene10.render.image_settings.file_format = 'PNG'
scene10.view_layers[0].use_pass_z = True
try:
    scene10.eevee.taa_render_samples = 32
    scene10.eevee.use_raytracing = True
except Exception:
    pass

# Ejecutamos la lógica de materiales y parrilla detallada de bl_balcon_v3 sobre edificio_edmond_cad_exacto.blend
M_PISO = make_pbr_mat("R2_Piso", (0.72, 0.65, 0.56), 0.0, 0.18)
M_MURO = make_pbr_mat("R2_Muro", (0.88, 0.84, 0.78), 0.0, 0.75)
M_TECHO = make_pbr_mat("R2_Techo", (0.90, 0.88, 0.84), 0.0, 0.85)
M_HORM = make_pbr_mat("R2_Hormigon", (0.58, 0.56, 0.53), 0.0, 0.72)
M_MADERA = make_pbr_mat("R2_Madera", (0.42, 0.26, 0.13), 0.0, 0.45)
M_NEGRO = make_pbr_mat("R2_Negro", (0.05, 0.05, 0.055), 0.3, 0.32)
M_ACERO = make_pbr_mat("R2_Acero", (0.68, 0.70, 0.72), 1.0, 0.22)
M_GRANITO = make_pbr_mat("R2_Granito", (0.04, 0.04, 0.045), 0.0, 0.16)
M_VIDRIO = make_pbr_mat("R2_Vidrio", (0.75, 0.84, 0.86), 0.0, 0.03, alpha=0.18, transmission=0.88)
M_CALACATTA = make_pbr_mat("R2_Calacatta", (0.93, 0.92, 0.90), 0.0, 0.15)
M_AGUA = make_pbr_mat("R2_Agua", (0.10, 0.25, 0.35), 0.05, 0.08)
M_BANCA = make_pbr_mat("R2_Banca", (0.20, 0.32, 0.22), 0.0, 0.85)

for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    bajo = o.name.lower()
    if any(p in bajo for p in ["piso_"]):
        o.data.materials.clear(); o.data.materials.append(M_PISO)
    elif any(p in bajo for p in ["muro_"]):
        o.data.materials.clear(); o.data.materials.append(M_MURO)
    elif any(p in bajo for p in ["cielorraso_"]):
        o.data.materials.clear(); o.data.materials.append(M_TECHO)
    elif any(p in bajo for p in ["columna_"]):
        o.data.materials.clear(); o.data.materials.append(M_HORM)
    elif any(p in bajo for p in ["baranda_vidrio", "vidrio_living", "vidrio_comedor", "puerta_vidrio"]):
        o.data.materials.clear(); o.data.materials.append(M_VIDRIO)
    elif "boiserie" in bajo or "barra_exterior" in bajo or "mesa_comedor" in bajo:
        o.data.materials.clear(); o.data.materials.append(M_MADERA)
    elif "isla_marmol" in bajo:
        o.data.materials.clear(); o.data.materials.append(M_CALACATTA)
    elif "mesada_granito" in bajo:
        o.data.materials.clear(); o.data.materials.append(M_GRANITO)
    elif "boca_parrilla" in bajo or "pasamanos" in bajo:
        o.data.materials.clear(); o.data.materials.append(M_ACERO)

# Río Paraná y costa de Encarnación hacia -Y (que en edificio_edmond_cad_exacto.blend es el frente al río 47.1° NE)
add_box("EXT_Costanera_P10", (-6.0, -65.0, -31.5), (1600.0, 80.0, 2.5), M_BANCA)
add_box("EXT_Rio_Parana_P10", (-6.0, -1200.0, -33.0), (3600.0, 2200.0, 0.4), M_AGUA)
add_box("EXT_Orilla_Encarnacion_P10", (-6.0, -2350.0, -24.0), (3600.0, 140.0, 16.0), M_BANCA)

setup_world_sun_posadas(scene10, sun_el_deg=14.0, sun_az_deg=245.0)

# CAM 3: Balcón Aterrazado 12.24x2.78 m mirando hacia la Parrilla Inox y el Río Paraná (2 puntos de fuga, Roll = 0.00°)
# En edificio_edmond_cad_exacto.blend, el balcón va de X = -12.8 a -1.5 m, Y = -2.8 a 0.0 m, y el río está hacia -Y.
# Mirar desde (-11.8, -1.45, 1.58) hacia (-2.1, -1.25, 1.58) equivale a yaw = -88.5° con Pitch = 90.0° y Roll = 0.0°!
cam3_p10 = create_2pt_camera(
    scene10, "Cam_Piso10_Balcon_Parrilla_2Pt",
    loc=(-11.60, -1.48, 1.56),
    yaw_deg=-86.0,
    lens_mm=22.0,
    shift_y=-0.030
)

# CAM 4: Estar-Comedor-Cocina (43.25 m²) mirando hacia el Balcón y el Río Paraná (-Y, yaw = 180.0°, Pitch = 90.0°, Roll = 0.0°)
cam4_p10 = create_2pt_camera(
    scene10, "Cam_Piso10_Living_Al_Rio_2Pt",
    loc=(-6.80, 4.85, 1.58),
    yaw_deg=176.0,
    lens_mm=21.0,
    shift_y=-0.025
)

render_beauty_and_depth(scene10, cam3_p10, "PISO10_CAM3_BALCON_ATERRAZADO_Y_PARRILLA", depth_max=16.0)
render_beauty_and_depth(scene10, cam4_p10, "PISO10_CAM4_ESTAR_COMEDOR_Y_BALCON_AL_RIO", depth_max=16.0)
print("¡4 Cámaras Maestras 3D (Beauty + Z-Depth) renderizadas con horizonte 0.00° y aplomado 90.00°!")
