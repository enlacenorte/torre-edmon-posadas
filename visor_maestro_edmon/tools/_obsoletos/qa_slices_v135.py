"""qa_slices_v135.py - abre torre_edmon_integral_v135.blend y renderiza planta-corte de P1, P5, SS/PB/EP y detalles. Salida: _ground/V135_croquis_preview/qa/"""
import bpy, bmesh, sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
OUT = ROOT / r"_ground\V135_croquis_preview\qa"; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_integral_v135.blend"))
torre = bpy.data.objects["SM_Torre_Edmon_Integral_V134"]
col = bpy.context.scene.collection.children[0]
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
for m_ in bpy.data.materials:
    if m_.use_nodes:
        bs_ = m_.node_tree.nodes.get('Principled BSDF')
        if bs_: m_.diffuse_color = bs_.inputs['Base Color'].default_value
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000

def slice_obj(name, z_lo, z_hi):
    bm = bmesh.new(); bm.from_mesh(torre.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z_hi), plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z_lo), plane_no=(0, 0, -1), clear_outer=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in torre.data.materials: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.hide_render = True
    return ob

npt = {"SS": -2.8, "PB": 0.0, "EP": 2.8, "P1": 5.72, "P2": 8.78, "P5": 17.96, "P13": 42.44}
slices = {
    "P1": slice_obj("S_P1", npt["P1"] - 0.42, npt["P1"] + 2.0),
    "P5": slice_obj("S_P5", npt["P5"] - 0.42, npt["P5"] + 2.0),
}
def shot(name, loc, tgt, lens, show=None):
    torre.hide_render = show is not None
    for k, o in slices.items():
        o.hide_render = (o is not show)
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 2000; cd.clip_start = 0.05
    co = bpy.data.objects.new(name, cd); co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(co); sc.camera = co
    sc.render.filepath = str(OUT / (name + ".png")); bpy.ops.render.render(write_still=True)
    print("OK", name)

shot("plan_P1", (14.5, 8.6, 62.0), (14.5, 8.6, npt["P1"] + 0.5), 28.0, slices["P1"])
shot("plan_P5", (14.5, 8.6, 62.0), (14.5, 8.6, npt["P5"] + 0.5), 28.0, slices["P5"])
# puertas de ascensores A y B (cara SUR) desde el palier, nivel P5
z = npt["P5"] + 1.3
shot("asc_B_P5_desde_sur", (8.84, 7.0, z), (8.84, 8.6, z), 18.0)
shot("asc_A_P5_desde_sur", (20.06, 7.0, z), (20.06, 8.6, z), 18.0)
# nivel PB desde el palier
zp = 1.3
shot("asc_B_PB_desde_sur", (8.84, 7.0, zp), (8.84, 8.6, zp), 18.0)
shot("asc_A_PB_desde_sur", (20.06, 7.0, zp), (20.06, 8.6, zp), 18.0)
# balcon con parrilla desde el exterior-norte (P5) y desde dentro
shot("balcon_parrilla_A_P5", (22.0, 21.0, npt["P5"] + 2.2), (16.0, 15.4, npt["P5"] + 1.0), 24.0)
shot("fachada_norte_aluminio", (14.5, 40.0, 24.0), (14.5, 14.0, 24.0), 28.0)

shot('plan_P5_balcon', (14.5, 15.8, 40.0), (14.5, 15.8, npt['P5'] + 0.5), 50.0, slices['P5'])
shot('plan_P1_balcon_tec', (14.5, 4.0, 40.0), (14.5, 4.0, npt['P1'] + 0.5), 50.0, slices['P1'])

