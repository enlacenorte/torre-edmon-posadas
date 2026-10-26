# -*- coding: utf-8 -*-
import bpy
import json
import os
import math
from mathutils import Vector

def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def load_truth(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

def create_box(name, center, size, height_z=0.0, mat=None):
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(center[0], center[1], height_z + size[2] / 2.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        obj.data.materials.append(mat)
    return obj

def create_clay_material(name, color_rgb=(0.75, 0.75, 0.75), roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color_rgb[0], color_rgb[1], color_rgb[2], 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

def build_and_render_clay(truth_path, output_dir):
    data = load_truth(truth_path)
    clean_scene()
    
    # World background light
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = (0.8, 0.85, 0.9, 1.0)
        bg_node.inputs["Strength"].default_value = 1.5
    
    # Materials for Clay Render (Clean contrast)
    mat_wall = create_clay_material("Clay_Wall", (0.88, 0.88, 0.88), roughness=0.7)
    mat_floor = create_clay_material("Clay_Floor", (0.72, 0.70, 0.68), roughness=0.4)
    mat_ceiling = create_clay_material("Clay_Ceiling", (0.92, 0.90, 0.88), roughness=0.6)
    mat_island = create_clay_material("Clay_Island", (0.60, 0.60, 0.65), roughness=0.3)
    mat_furniture = create_clay_material("Clay_Furniture", (0.50, 0.48, 0.46), roughness=0.6)
    mat_glass = create_clay_material("Clay_Glass", (0.1, 0.15, 0.2), roughness=0.1)
    
    # 1. Camera Setup
    cam_cfg = data["camera_rig"]
    bpy.ops.object.camera_add(location=(5.10, 8.00, 1.50))
    cam = bpy.context.active_object
    cam.name = "Camera_Deterministic"
    cam.data.lens = 24.0
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.1
    cam.data.clip_end = 500.0
    
    pos = Vector((5.10, 8.00, 1.50))
    target = Vector((5.10, 0.00, 1.40))
    direction = target - pos
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam.rotation_euler = rot_quat.to_euler()
    bpy.context.scene.camera = cam
    
    # 2. Lighting Setup
    # Sunlight streaming through the window (from south/terrace)
    bpy.ops.object.light_add(type="SUN", location=(5.10, -5.0, 5.0))
    sun = bpy.context.active_object
    sun.name = "Sun_GoldenHour"
    sun.data.energy = 8.0
    sun.data.color = (1.0, 0.92, 0.82)
    sun_dir = Vector((0.0, 1.0, -0.35))
    sun.rotation_euler = sun_dir.to_track_quat("-Z", "Y").to_euler()
    
    # Bright interior fill light
    bpy.ops.object.light_add(type="AREA", location=(5.10, 4.5, 2.50))
    area = bpy.context.active_object
    area.name = "Area_Interior"
    area.data.energy = 350.0
    area.data.size = 8.0
    area.data.color = (1.0, 0.98, 0.95)
    
    # 3. Geometry Construction
    # Floor slab (13.60m x 10.50m)
    create_box("Floor_Slab", (5.10, 4.50), (13.60, 11.00, 0.20), height_z=-0.20, mat=mat_floor)
    
    # Ceiling slab (13.60m x 10.50m at Z=2.60m)
    create_box("Ceiling_Slab", (5.10, 4.50), (13.60, 11.00, 0.20), height_z=2.60, mat=mat_ceiling)
    
    # Perimeter Walls (West at x=-1.70, East at x=11.90, North at y=10.50)
    create_box("Wall_West", (-1.70, 4.50), (0.20, 11.00, 2.60), height_z=0.0, mat=mat_wall)
    create_box("Wall_East", (11.90, 4.50), (0.20, 11.00, 2.60), height_z=0.0, mat=mat_wall)
    create_box("Wall_North", (5.10, 10.50), (13.60, 0.20, 2.60), height_z=0.0, mat=mat_wall)
    
    # Kitchen Island (Mesada Isla: 3.00m x 0.90m x 0.90m placed in foreground at y=6.80)
    create_box("Kitchen_Island", (5.10, 6.80), (3.00, 0.90, 0.90), height_z=0.0, mat=mat_island)
    
    # Dining Table (Comedor: 2.00m x 1.00m x 0.75m at x=2.00, y=3.80)
    create_box("Dining_Table", (2.00, 3.80), (2.00, 1.00, 0.75), height_z=0.0, mat=mat_furniture)
    
    # Living Room Sofa (Living: 2.80m x 2.20m x 0.80m at x=8.20, y=3.80)
    create_box("Living_Sofa", (8.20, 3.80), (2.80, 2.20, 0.80), height_z=0.0, mat=mat_furniture)
    
    # Window Frame (Luz libre 10.14m x 2.60m at y=0.00)
    create_box("Window_Frame_Top", (5.10, 0.00), (10.14, 0.08, 0.08), height_z=2.52, mat=mat_glass)
    create_box("Window_Frame_Bottom", (5.10, 0.00), (10.14, 0.08, 0.05), height_z=0.0, mat=mat_glass)
    
    # Terrace Balcony (Voladizo 12.24m x 2.78m at y=-1.39)
    create_box("Terrace_Slab", (5.10, -1.39), (12.24, 2.78, 0.20), height_z=-0.15, mat=mat_floor)
    
    # Terrace Glass Railing (H=1.10m at y=-2.78)
    create_box("Terrace_Railing", (5.10, -2.78), (12.24, 0.04, 1.10), height_z=0.0, mat=mat_glass)
    
    # Parrilla en terraza (muro este de la terraza)
    create_box("Parrilla_Module", (10.80, -1.39), (1.60, 1.20, 2.60), height_z=0.0, mat=mat_wall)
    
    # 4. Render Engine Configuration
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    
    # Save .blend file
    blend_path = os.path.join(output_dir, "..", "blender", "edificio_kuri_piso10.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    
    # Render Clay Image
    clay_output = os.path.join(output_dir, "01_beauty_base_clay.png")
    scene.render.filepath = clay_output
    bpy.ops.render.render(write_still=True)
    print(f"[Blender Clay] Render base Clay generado exitosamente en: {clay_output}")

if __name__ == "__main__":
    truth = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\truth\architectural_truth.json"
    passes_dir = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\passes"
    build_and_render_clay(truth, passes_dir)
