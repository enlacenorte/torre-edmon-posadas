import bpy
import mathutils

CLAVES = [
    "Parrilla_Cuerpo", "Boca_Parrilla_Inox", "Mesada_Granito_Parrilla",
    "Barra_Exterior_Balcon", "Piso_Balcon", "Cielorraso_Balcon",
    "Baranda_Vidrio_Frontal", "Columna_1_Frente", "Columna_2_Frente",
    "Muro_Cierre_Balcon_Oeste", "Isla_Marmol_Cocina", "Mesada_Fondo_Cocina",
]

print("=== UBICACION DE PIEZAS CLAVE ===")
for nombre in CLAVES:
    o = bpy.data.objects.get(nombre)
    if not o:
        print("  FALTA %s" % nombre)
        continue
    centro = o.matrix_world.translation
    mins = [1e9] * 3
    maxs = [-1e9] * 3
    for c in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i])
            maxs[i] = max(maxs[i], w[i])
    print("  %-26s centro=(%6.2f,%6.2f,%6.2f)  x[%6.2f..%6.2f] y[%6.2f..%6.2f] z[%5.2f..%5.2f]"
          % (nombre, centro.x, centro.y, centro.z,
             mins[0], maxs[0], mins[1], maxs[1], mins[2], maxs[2]))

print("\n=== EJE DEL BALCON ===")
piso = bpy.data.objects.get("Piso_Balcon")
if piso:
    print("  Piso_Balcon rot_z=%.1f deg" % (piso.rotation_euler.z * 57.2958))
    for i, e in enumerate(piso.matrix_world):
        print("   fila %d: %s" % (i, ["%.2f" % v for v in e]))

print("\n=== RENDER ACTUAL ===")
s = bpy.context.scene
print("  engine:", s.render.engine)
print("  resolucion:", s.render.resolution_x, "x", s.render.resolution_y)
print("  camera:", s.camera.name if s.camera else None)
print("  world:", s.world.name if s.world else None)
