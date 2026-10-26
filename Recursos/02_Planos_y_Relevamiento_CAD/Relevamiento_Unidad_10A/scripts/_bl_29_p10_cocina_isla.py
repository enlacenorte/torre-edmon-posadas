# -*- coding: utf-8 -*-
import bpy
import math
import pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_maestros_3d")
sc = bpy.context.scene
sc.use_nodes = False

# Cámara dedicada a la Cocina Integrada (15.52 m²) con Isla Calacatta y banquetas + Comedor + Balcón al Río:
name = "P10_COCINA_ISLA_CALACATTA"
old = bpy.data.objects.get(name)
if old:
    bpy.data.objects.remove(old, do_unlink=True)
cd = bpy.data.cameras.new(name)
cd.lens = 18.0
cd.sensor_width = 36.0
cd.shift_y = -0.015
cd.clip_start = 0.05
cd.clip_end = 6000.0
ob = bpy.data.objects.new(name, cd)
sc.collection.objects.link(ob)
# Desde el ángulo del comedor/estar (X=-6.90, Y=0.75, Z=1.44) mirando hacia la Isla Calacatta (X=-3.7, Y=2.22),
# las banquetas, la mesada de fondo, las alacenas de nogal y la salida vidriada al balcón:
ob.location = Vector((-6.90, 0.75, 1.44))
ob.rotation_mode = 'XYZ'
ob.rotation_euler = (math.radians(90.0), 0.0, math.radians(-64.0))

sc.render.engine = 'BLENDER_EEVEE_NEXT'
try:
    sc.eevee.taa_render_samples = 24
    sc.eevee.use_raytracing = False
except Exception:
    pass
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.image_settings.file_format = 'PNG'
sc.camera = ob
sc.render.filepath = str(OUT / f"{name}_geom.png")
bpy.ops.render.render(write_still=True)
print("OK_P10_COCINA", name)
