import os, sys, shutil, zipfile

addons_dir = r"C:\Users\enlac.DESKTOP-21V7ONG\AppData\Roaming\Blender Foundation\Blender\4.2\scripts\addons"
os.makedirs(addons_dir, exist_ok=True)
zips_dir = r"C:\Proyecto Antigravity Edmon\Recursos\09_Herramientas_y_Addons\Zips_Addons"
repos_dir = r"C:\Proyecto Antigravity Edmon\Recursos\09_Herramientas_y_Addons\Repos_GitHub"

print("--- INSTALACION DE ADDONS PARA BLENDER 4.2 ---")
print("Destino:", addons_dir)

# 1. Instalar BlenderKit desde zip
bk_zip = os.path.join(zips_dir, "blenderkit-v3.21.3.261002.zip")
if os.path.exists(bk_zip):
    print("Descomprimiendo BlenderKit...")
    with zipfile.ZipFile(bk_zip, 'r') as zf:
        zf.extractall(addons_dir)
    print(" -> BlenderKit instalado.")

# 2. Instalar SketchUp Importer desde zip
skp_zip = os.path.join(zips_dir, "sketchup_importer-0.27.zip")
if os.path.exists(skp_zip):
    print("Descomprimiendo SketchUp Importer...")
    with zipfile.ZipFile(skp_zip, 'r') as zf:
        zf.extractall(addons_dir)
    print(" -> SketchUp Importer instalado.")

# 3. Instalar Simple Camera Manager desde repo
scm_repo = os.path.join(repos_dir, "simple_camera_manager")
scm_dest = os.path.join(addons_dir, "simple_camera_manager")
if os.path.exists(scm_repo):
    print("Instalando Simple Camera Manager...")
    if os.path.exists(scm_dest):
        shutil.rmtree(scm_dest)
    shutil.copytree(scm_repo, scm_dest, ignore=shutil.ignore_patterns('.git*', '__pycache__'))
    print(" -> Simple Camera Manager instalado.")

# 4. Instalar Poly Haven Assets desde repo
ph_repo = os.path.join(repos_dir, "polyhavenassets")
ph_dest = os.path.join(addons_dir, "polyhavenassets")
if os.path.exists(ph_repo):
    print("Instalando Poly Haven Assets...")
    if os.path.exists(ph_dest):
        shutil.rmtree(ph_dest)
    shutil.copytree(ph_repo, ph_dest, ignore=shutil.ignore_patterns('.git*', '__pycache__'))
    print(" -> Poly Haven Assets instalado.")

# 5. Instalar AmbientCG Importer desde repo
acg_repo = os.path.join(repos_dir, "ambientcg_importer")
acg_dest = os.path.join(addons_dir, "ambientcg_importer")
if os.path.exists(acg_repo):
    print("Instalando AmbientCG Importer...")
    if os.path.exists(acg_dest):
        shutil.rmtree(acg_dest)
    shutil.copytree(acg_repo, acg_dest, ignore=shutil.ignore_patterns('.git*', '__pycache__'))
    print(" -> AmbientCG Importer instalado.")

# 6. Instalar BlenderGIS desde repo
gis_repo = os.path.join(repos_dir, "blendergis")
gis_dest = os.path.join(addons_dir, "blendergis")
if os.path.exists(gis_repo):
    print("Instalando BlenderGIS...")
    if os.path.exists(gis_dest):
        shutil.rmtree(gis_dest)
    shutil.copytree(gis_repo, gis_dest, ignore=shutil.ignore_patterns('.git*', '__pycache__'))
    print(" -> BlenderGIS instalado.")

print("\n--- RESUMEN DE ADDONS EN DIRECTORIO DE BLENDER ---")
installed = [d for d in os.listdir(addons_dir)]
for item in sorted(installed):
    print(" [✓]", item)
