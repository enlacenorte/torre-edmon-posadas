"""cam_render.py - render perspectiva Workbench del GLB. Coordenadas locales de torre (X,Y,Z=NPT).
blender -b -P cam_render.py -- <glb> <out_png> <cx cy cz> <tx ty tz> [lens_mm] [w h]
"""
import sys, bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
glb, out = a[0], a[1]
cam_p = Vector((float(a[2]), float(a[3]), float(a[4])))
tgt = Vector((float(a[5]), float(a[6]), float(a[7])))
lens = float(a[8]) if len(a) > 8 else 20.0
W = int(a[9]) if len(a) > 9 else 1400
H = int(a[10]) if len(a) > 10 else 900
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
cam = bpy.data.cameras.new('c'); cam.lens = lens; cam.clip_start = 0.05; cam.clip_end = 400
co = bpy.data.objects.new('c', cam)
bpy.context.scene.collection.objects.link(co)
co.location = cam_p
d = tgt - cam_p
co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc = bpy.context.scene
sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.9, 0.93, 0.97)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('OK', out)
