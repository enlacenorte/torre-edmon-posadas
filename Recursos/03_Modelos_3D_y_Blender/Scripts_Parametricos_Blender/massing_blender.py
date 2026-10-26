# -*- coding: utf-8 -*-
"""
Script de Massing 3D para Blender 4.x - Torre Edmon (Unidad A)
Genera volumetría, cámaras por shot (S00a - S14) y vista ortogonal TOP.
"""

import bpy, math

H = 2.6

ROOMS = { 
    "terraza": (0, 0, 12.24, 2.78), 
    "estar_comedor": (0, 2.78, 13.60, 6.18),
    "cocina": (10.21, 8.96, 3.39, 4.09), 
    "hall_ingreso": (8.0, 8.96, 2.2, 2.04),
    "asc_privado": (8.6, 11.0, 1.38, 2.27), 
    "lavadero": (10.21, 13.05, 2.64, 1.80),
    "wc_servicio": (10.21, 14.85, 1.80, 1.10), 
    "pasillo_dorm": (0.9, 8.96, 7.75, 1.10),
    "dorm2": (0, 10.06, 5.99, 3.21), 
    "bano_gral": (0, 13.27, 2.17, 1.50),
    "dorm3": (2.17, 13.27, 3.97, 4.10), 
    "suite": (0, 17.37, 6.24, 5.13),
    "vestidor": (6.24, 18.0, 2.40, 2.20), 
    "bano_suite": (6.24, 15.8, 4.40, 2.20),
    "dorm_servicio": (6.24, 13.05, 3.00, 2.00)
}

WET = {"terraza", "cocina", "lavadero", "wc_servicio", "bano_gral", "bano_suite"}

SHOTS = { 
    "S01": ((9.3, 12.1, 1.5), (9.1, 9.5, 1.4)), 
    "S02": ((9.1, 9.6, 1.5), (4.0, 1.0, 1.2)),
    "S03": ((3.5, 6.5, 1.5), (9.0, 5.0, 1.3)), 
    "S04": ((6.0, 4.5, 1.5), (6.0, -20, 1.0)),
    "S05": ((7.5, 5.5, 1.5), (9.5, 4.0, 1.2)), 
    "S06": ((10.5, 9.5, 1.5), (13.0, 12.0, 1.2)),
    "S07": ((10.5, 13.2, 1.5), (12.5, 15.5, 1.3)), 
    "S08": ((1.2, 9.5, 1.5), (8.5, 9.5, 1.4)),
    "S09": ((1.0, 10.3, 1.5), (5.0, 12.5, 1.2)), 
    "S10": ((0.4, 13.4, 1.5), (2.0, 14.6, 1.2)),
    "S11": ((2.4, 13.5, 1.5), (5.5, 17.0, 1.2)), 
    "S12": ((1.0, 22.0, 1.5), (5.0, 17.6, 1.2)),
    "S13": ((7.4, 19.8, 1.5), (7.4, 16.0, 1.2)), 
    "S14": ((6.0, 1.4, 1.5), (6.0, -40, 4.0)),
    "S00a": ((20, -55, 35), (7, 8, 25)), 
    "S00c": ((7, -45, 28), (7, 8, 28))
}

def mat(n, c):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
    return m

def box(name, x, y, dx, dy, z0=0, z1=H, m=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.scale = (dx, dy, z1 - z0)
    o.location = (x + dx / 2, y + dy / 2, (z0 + z1) / 2)
    if m:
        o.data.materials.append(m)
    return o

def run_massing():
    OAK = mat("OAK", (0.55, 0.38, 0.22))
    TILE = mat("TILE", (0.8, 0.8, 0.78))
    WHITE = mat("WHITE", (0.92, 0.9, 0.86))
    BRONZE = mat("BRONZE", (0.15, 0.12, 0.1))
    GLASS = mat("GLASS", (0.5, 0.6, 0.58))

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

    for n, (x, y, dx, dy) in ROOMS.items():
        box(n, x, y, dx, dy, m=TILE if n in WET else OAK)

    box("losa_terraza", 0, 0, 12.24, 2.78, H, H + 0.15, WHITE)
    box("parapeto", 0, -0.12, 12.24, 0.12, 0, 1.1, WHITE)
    box("vidriada", 0, 2.72, 13.60, 0.06, 0, H, GLASS)
    box("asc_caja", 8.6, 11.0, 1.38, 2.27, 0, H + 0.3, BRONZE)

    for sid, (p, t) in SHOTS.items():
        e = bpy.data.objects.new("T_" + sid, None)
        e.location = t
        bpy.context.collection.objects.link(e)
        c = bpy.data.cameras.new("CAM_" + sid)
        c.lens = 24
        o = bpy.data.objects.new("CAM_" + sid, c)
        o.location = p
        bpy.context.collection.objects.link(o)
        o.constraints.new('TRACK_TO').target = e

    sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", 'SUN'))
    sun.data.energy = 3
    sun.data.color = (1, 0.75, 0.5)
    sun.rotation_euler = (math.radians(75), 0, 0)
    bpy.context.collection.objects.link(sun)

    tc = bpy.data.cameras.new("TOP")
    tc.type = 'ORTHO'
    tc.ortho_scale = 25
    top = bpy.data.objects.new("CAM_TOP", tc)
    top.location = (7, 11, 50)
    bpy.context.collection.objects.link(top)
    print("Massing Torre Edmon listo en Blender.")

if __name__ == "__main__":
    if "bpy" in globals():
        run_massing()
