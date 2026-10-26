# -*- coding: utf-8 -*-
import bpy
import json
import os
import math
from mathutils import Vector

def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def load_truth(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def create_box(name, center, size, height_z=0.0):
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(center[0], center[1], height_z + size[2] / 2.0)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(scale=True)
    return obj

def build_scene(truth_path, output_dir):
    data = load_truth(truth_path)
    clean_scene()
    
    # 1. Camera Setup (Deterministic Rig)
    cam_cfg = data['camera_rig']
    bpy.ops.object.camera_add(location=cam_cfg['position'])
    cam = bpy.context.active_object
    cam.name = "Camera_Deterministic"
    cam.data.lens = cam_cfg['focal_length_mm']
    cam.data.sensor_width = cam_cfg['sensor_width_mm']
    cam.data.clip_start = cam_cfg['clip_start']
    cam.data.clip_end = cam_cfg['clip_end']
    
    # Orient camera towards target
    pos = Vector(cam_cfg['position'])
    target = Vector(cam_cfg['target'])
    direction = target - pos
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot_quat.to_euler()
    bpy.context.scene.camera = cam
    
    # 2. Materials Setup
    mat_wall = bpy.data.materials.new("Mat_Wall")
    mat_floor = bpy.data.materials.new("Mat_Floor")
    mat_ceiling = bpy.data.materials.new("Mat_Ceiling")
    mat_island = bpy.data.materials.new("Mat_Island")
    mat_glass = bpy.data.materials.new("Mat_Glass")
    
    # 3. Geometry Construction
    # Floor slab
    create_box("Floor_Slab", (5.10, 5.25), (10.20, 10.50, 0.20), height_z=-0.20)
    # Terrace slab
    create_box("Terrace_Slab", (5.10, 1.39), (11.20, 2.78, 0.20), height_z=-0.20)
    # Ceiling
    create_box("Ceiling_Slab", (5.10, 5.25), (10.20, 10.50, 0.20), height_z=2.60)
    
    # Walls
    create_box("Wall_West", (0.0, 6.64), (0.20, 7.72, 2.60), height_z=0.0)
    create_box("Wall_East", (10.20, 6.64), (0.20, 7.72, 2.60), height_z=0.0)
    create_box("Wall_North", (5.10, 10.50), (10.20, 0.20, 2.60), height_z=0.0)
    
    # Kitchen Island
    island = data['spatial_zones']['kitchen']['island']
    create_box("Kitchen_Island", (island['center'][0], island['center'][1]), 
               (island['dx'], island['dy'], island['height']), height_z=0.0)
    
    # Dining Table
    table = data['spatial_zones']['dining_room']['table']
    create_box("Dining_Table", (table['center'][0], table['center'][1]),
               (table['dx'], table['dy'], table['height']), height_z=0.0)
    
    # Living Sofa
    sofa = data['spatial_zones']['living_room']['sofa']
    create_box("Living_Sofa", (sofa['center'][0], sofa['center'][1]),
               (sofa['dx'], sofa['dy'], sofa['height']), height_z=0.0)
    
    # Terrace Glass Railing
    create_box("Terrace_Glass_Railing", (5.10, 0.0), (11.20, 0.05, 1.10), height_z=0.0)
    
    # 4. Render Passes & Compositor Setup
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    
    # Enable passes
    view_layer = scene.view_layers["ViewLayer"]
    view_layer.use_pass_z = True
    view_layer.use_pass_normal = True
    view_layer.use_freestyle = True
    
    # Compositing nodes
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    
    render_layers = tree.nodes.new('CompositorNodeRLayers')
    composite = tree.nodes.new('CompositorNodeComposite')
    
    # Normalize Z pass (Depth map 0..1)
    norm_depth = tree.nodes.new('CompositorNodeNormalize')
    tree.links.new(render_layers.outputs['Depth'], norm_depth.inputs['Value'])
    
    # Output file nodes
    file_output = tree.nodes.new('CompositorNodeOutputFile')
    file_output.base_path = output_dir
    file_output.file_slots.clear()
    file_output.file_slots.new("02_depth")
    file_output.file_slots.new("03_normal")
    
    tree.links.new(norm_depth.outputs['Value'], file_output.inputs['02_depth'])
    tree.links.new(render_layers.outputs['Normal'], file_output.inputs['03_normal'])
    tree.links.new(render_layers.outputs['Image'], composite.inputs['Image'])
    
    # Save blend file
    blend_path = os.path.join(output_dir, "..", "blender", "apartment_truth.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[Blender Truth] Escena compilada con éxito en: {blend_path}")

if __name__ == "__main__":
    truth_file = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\truth\architectural_truth.json"
    out_passes = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\passes"
    build_scene(truth_file, out_passes)
