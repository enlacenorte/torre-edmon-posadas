import addon_utils
import bpy

addons = ['sketchup_importer', 'simple_camera_manager', 'ambientcg_importer', 'polyhavenassets', 'blendergis', 'blenderkit']

print("--- HABILITANDO ADDONS EN BLENDER ---")
for a in addons:
    try:
        default_state, loaded_state = addon_utils.check(a)
        if not loaded_state:
            addon_utils.enable(a, default_set=True)
            print(f"[HABILITADO EXITOSAMENTE] {a}")
        else:
            print(f"[YA ACTIVO] {a}")
    except Exception as e:
        print(f"[ERROR EN {a}]: {e}")

# Guardar preferencias de usuario
try:
    bpy.ops.wm.save_userpref()
    print("[PREFERENCIAS GUARDADAS PERMANENTEMENTE]")
except Exception as e:
    print(f"[ERROR AL GUARDAR PREFS]: {e}")
