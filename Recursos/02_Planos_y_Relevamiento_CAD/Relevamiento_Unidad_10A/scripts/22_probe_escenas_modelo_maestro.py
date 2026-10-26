# -*- coding: utf-8 -*-
"""22_probe_escenas_modelo_maestro.py — sondeo rápido de costa_posadas_base.blend:
cámaras del arquitecto (Escena0..5), bbox global y previews Workbench 960x540."""
import bpy, math, json, pathlib
from mathutils import Vector

OUT = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\Pases_ControlNet_y_ZDepth\passes_maestros_3d\probe")
OUT.mkdir(parents=True, exist_ok=True)
sc = bpy.context.scene
info = {"cams": {}, "collections": [c.name for c in bpy.data.collections][:80]}

mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
info["bbox_min"] = list(mn); info["bbox_max"] = list(mx)

# bbox de objetos altos (torre): z > 40 m
tmn = Vector((1e9, 1e9, 1e9)); tmx = Vector((-1e9, -1e9, -1e9))
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
    if max(w.z for w in ws) > 40.0:
        for w in ws:
            tmn = Vector(map(min, tmn, w)); tmx = Vector(map(max, tmx, w))
info["tower_bbox_min"] = list(tmn); info["tower_bbox_max"] = list(tmx)

sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'MATERIAL'
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = 'PNG'
for o in bpy.data.objects:
    if o.type == 'CAMERA':
        d = o.data
        info["cams"][o.name] = {"loc": list(o.location), "rot_deg": [math.degrees(a) for a in o.rotation_euler],
                                "lens": d.lens, "type": d.type, "shift": [d.shift_x, d.shift_y]}
        d.clip_end = max(d.clip_end, 20000.0)
        sc.camera = o
        sc.render.filepath = str(OUT / (o.name.replace(":", "").replace(" ", "_") + ".png"))
        bpy.ops.render.render(write_still=True)

(OUT / "probe.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print("PROBE_JSON", json.dumps(info))
