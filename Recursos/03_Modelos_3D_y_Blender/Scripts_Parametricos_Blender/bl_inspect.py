import bpy
import sys

print("=== ARCHIVO ===")
print(bpy.data.filepath)
print("unidades:", bpy.context.scene.unit_settings.system,
      bpy.context.scene.unit_settings.scale_length)
print("objetos:", len(bpy.data.objects))

print("\n=== COLECCIONES ===")
for c in bpy.data.collections:
    print("  %-30s %d objetos" % (c.name, len(c.objects)))

print("\n=== OBJETOS QUE PARECEN DEL BALCON / PARRILLA ===")
claves = ("balcon", "balcón", "parrilla", "grill", "barra", "terraz", "deck")
hallados = [o for o in bpy.data.objects
            if any(k in o.name.lower() for k in claves)]
if not hallados:
    print("  (ninguno por nombre)")
for o in hallados:
    print("  %-40s tipo=%s  dims=(%.2f, %.2f, %.2f)  loc=(%.2f, %.2f, %.2f)"
          % (o.name, o.type, o.dimensions.x, o.dimensions.y, o.dimensions.z,
             o.location.x, o.location.y, o.location.z))

print("\n=== TODOS LOS OBJETOS (hasta 80) ===")
for o in list(bpy.data.objects)[:80]:
    print("  %-42s %-8s dims=(%.2f,%.2f,%.2f)"
          % (o.name, o.type, o.dimensions.x, o.dimensions.y, o.dimensions.z))

print("\n=== CAMARAS ===")
for o in bpy.data.objects:
    if o.type == 'CAMERA':
        print("  %s  loc=(%.2f,%.2f,%.2f) rot=(%.1f,%.1f,%.1f) lens=%.1f"
              % (o.name, o.location.x, o.location.y, o.location.z,
                 o.rotation_euler.x, o.rotation_euler.y, o.rotation_euler.z,
                 o.data.lens))

print("\n=== BOUNDING BOX GLOBAL ===")
import mathutils
mins = [1e9, 1e9, 1e9]
maxs = [-1e9, -1e9, -1e9]
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for corner in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(corner)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])
print("  min: %.2f %.2f %.2f" % tuple(mins))
print("  max: %.2f %.2f %.2f" % tuple(maxs))
print("  dim: %.2f %.2f %.2f" % (maxs[0]-mins[0], maxs[1]-mins[1], maxs[2]-mins[2]))
