"""Captura frames canónicos exactos (1280x720) desde el visor 3D local
vía canvas.toDataURL (sin UI y sin bloqueo de compositor SwiftShader)."""
import os, time, math, base64
from playwright.sync_api import sync_playwright

OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\bases_canon"
os.makedirs(OUT, exist_ok=True)

# (nombre, x_canon, y_canon, z_npt, yaw_rad)
TOMAS = [
    ("E1_exterior_portico", 43.0, 11.8, 1.4,   math.pi / 2),
    ("E2_hall_pb",          25.2, 11.2, 0.04,  math.pi / 2),
    ("E4_social_cocina",    23.8, 12.6, 17.96, math.pi * 0.65),
    ("E5_balcon_parrilla",  21.5, 15.6, 17.96, math.pi),
]

JS_SNAP = """([x,y,z,yaw])=>{
  const E=window.__edmon;
  E.V.colocarCamina(x,-y,z,yaw);
  E.renderer.render(E.scene, E.camera);
  return E.renderer.domElement.toDataURL('image/png');
}"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1.5)
    for nom, x, y, z, yaw in TOMAS:
        data_url = pg.evaluate(JS_SNAP, [x, y, z, yaw])
        raw = base64.b64decode(data_url.split(",", 1)[1])
        fp = os.path.join(OUT, f"{nom}.png")
        with open(fp, "wb") as f:
            f.write(raw)
        print("OK", fp, len(raw), flush=True)
    b.close()
