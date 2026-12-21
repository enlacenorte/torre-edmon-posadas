import bpy, sys
from pathlib import Path
from mathutils import Vector
ROOT = Path(r"C:\Proyecto Antigravity Edmon")
OUT = ROOT / r"_ground\V135_croquis_preview\qa2"; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT / r"Recursos\03_Modelos_3D_y_Blender\Modelo_Maestro_Blender\torre_edmon_integral_v135.blend"))
sc = bpy.context.scene
for m_ in bpy.data.materials:
    if m_.use_nodes:
        bs_ = m_.node_tree.nodes.get('Principled BSDF')
        if bs_:
            m_.diffuse_color = bs_.inputs['Base Color'].default_value
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "TEXTURE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1500, 960
for ob in bpy.data.objects:
    if ob.name.startswith(("CAB_", "CD_", "LD_")):
        ob.hide_render = False
def shot(name, loc, tgt, lens=22.0):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 3000; cd.clip_start = 0.04
    co = bpy.data.objects.new(name, cd); co.location = Vector(loc)
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(co); sc.camera = co
    sc.render.filepath = str(OUT / (name + ".png")); bpy.ops.render.render(write_still=True); print("OK", name)
z5 = 19.35
shot("asc_B_P5", (8.84, 6.9, z5), (8.84, 8.6, z5 - 0.2), 17)
shot("asc_A_PB", (20.06, 6.9, 1.4), (20.06, 8.6, 1.2), 17)
shot("asc_S_PB", (14.2, 5.48, 1.4), (12.9, 5.48, 1.3), 17)
shot("cab_A_interior", (20.065, 8.40, 1.35), (20.065, 10.0, 1.55), 24)
shot("cab_S_interior", (12.35, 5.48, 1.35), (10.9, 5.48, 1.2), 24)
shot("garaje_PB_oeste", (31.0, 12.0, 1.5), (16.0, 11.0, 1.7), 20)
shot("garaje_SS", (31.0, 12.0, -1.4), (16.0, 11.0, -1.1), 20)
shot("garaje_EP", (31.0, 12.0, 4.2), (16.0, 11.0, 4.4), 20)
shot("porton_PB_reja", (46.5, 16.4, 1.6), (38.5, 16.4, 1.3), 24)
shot("jardin_vertical", (33.5, 14.0, 4.5), (33.5, 0.2, 5.2), 22)
shot("area_tecnica_P5", (15.5, 3.0, 19.0), (11.5, 1.6, 18.6), 22)
shot("balcones_norte", (14.4, 30.0, 30.0), (22.0, 15.5, 26.0), 28)
shot("escalera_barranca", (62.0, 22.0, 6.0), (46.0, 50.0, -8.0), 30)
shot("cocina_horno", (17.4, 12.3, 19.3), (15.3, 10.5, 19.0), 20)
