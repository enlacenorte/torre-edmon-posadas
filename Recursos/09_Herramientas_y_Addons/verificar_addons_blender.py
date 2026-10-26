import addon_utils

modules = [m.__name__ for m in addon_utils.modules()]
test_addons = ['blenderkit', 'sketchup_importer', 'simple_camera_manager', 'polyhavenassets', 'ambientcg_importer', 'blendergis']

print("--- VERIFICACION DE ADDONS EN BLENDER ---")
for a in test_addons:
    found = any(a in m for m in modules)
    status = "RECONOCIDO" if found else "NO ENCONTRADO"
    print(f"[{status}] {a}")
