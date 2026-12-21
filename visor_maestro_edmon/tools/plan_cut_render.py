"""plan_cut_render.py - corta el GLB de la torre a una cota y renderiza planta ortografica N-arriba (Workbench).
Uso: blender -b -P plan_cut_render.py -- <glb> <z_corte> <out_png> [x0 x1 y0 y1] [res_px_por_m]
Coordenadas del GLB (y-up): X=X, Y=Z, Z=-Y_local.
"""
import sys, bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
glb, zcut, out = argv[0], float(argv[1]), argv[2]
x0, x1, y0, y1 = (float(v) for v in argv[3:7]) if len(argv) >= 7 else (-6.0, 30.0, -2.0, 22.0)
ppm = float(argv[7]) if len(argv) >= 8 else 60.0

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for ob in list(bpy.context.scene.objects):
    if ob.type != 'MESH':
        continue
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.transform(ob.matrix_world)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    # glTF import -> Blender Z-up: Z = nivel
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, zcut), plane_no=(0, 0, 1), clear_outer=True, clear_inner=False)
    cap_edges = [e for e in bm.edges if all(abs(v.co.z - zcut) < 1e-4 for v in e.verts) and len(e.link_faces) <= 1]
    if cap_edges:
        try:
            r = bmesh.ops.holes_fill(bm, edges=cap_edges, sides=64)
            if not me.materials or 'CUT' not in [m.name for m in me.materials if m]:
                cm = bpy.data.materials.new('CUT'); cm.diffuse_color = (0.05, 0.05, 0.05, 1)
                me.materials.append(cm)
            ci = len(me.materials) - 1
            for f in r['faces']:
                f.material_index = ci
        except Exception as ex:
            print('holes_fill fail', ex)
    bm.to_mesh(me); bm.free()
    ob.matrix_world = ob.matrix_world.Identity(4)
    me.update()
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'
w, h = (x1 - x0), (y1 - y0)
cam.ortho_scale = max(w, h)
co = bpy.data.objects.new('c', cam)
bpy.context.scene.collection.objects.link(co)
co.location = ((x0 + x1) / 2, (y0 + y1) / 2, zcut + 20)
co.rotation_euler = (0, 0, 0)
sc = bpy.context.scene
sc.camera = co
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x = int(max(w, h) * ppm)
sc.render.resolution_y = int(max(w, h) * ppm)
sc.display.shading.light = 'FLAT'
sc.display.shading.color_type = 'MATERIAL'
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.display.shading.show_object_outline = False
sc.world = bpy.data.worlds.new('w'); sc.world.color = (1, 1, 1)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('OK', out)
