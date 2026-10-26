import bpy, sys, json
out = []
for o in bpy.data.objects:
    d = {"name": o.name, "type": o.type, "loc": [round(v, 3) for v in o.location],
         "dim": [round(v, 3) for v in o.dimensions]}
    if o.type == "CAMERA":
        d["lens"] = round(o.data.lens, 1); d["rot"] = [round(v, 3) for v in o.rotation_euler]
    out.append(d)
s = bpy.context.scene
print("SCENE", s.name, "engine", s.render.engine, "res", s.render.resolution_x, s.render.resolution_y, "unit", s.unit_settings.system, s.unit_settings.scale_length)
for d in sorted(out, key=lambda d: d["name"]):
    print("OBJ", json.dumps(d, ensure_ascii=False))
