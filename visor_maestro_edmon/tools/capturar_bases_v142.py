"""Captura frames canónicos exactos (1280x720) desde el visor 3D local
para usarlos como referencia fija (CAD-fiel) en restyling / V2V."""
import os, time, math
from playwright.sync_api import sync_playwright

OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140\bases_canon"
os.makedirs(OUT, exist_ok=True)

# (nombre, x_canon, y_canon, z_npt, yaw_rad)
TOMAS = [
    ("E1_exterior_portico", 43.0, 11.8, 1.4,  math.pi / 2),   # mirando al Oeste (-X) hacia el portico
    ("E2_hall_pb",          25.2, 11.2, 0.04, math.pi / 2),   # entrando al hall PB mirando al Oeste (-X)
    ("E4_social_cocina",    23.8, 12.6, 17.96, math.pi * 0.65),
    ("E5_balcon_parrilla",  21.5, 15.6, 17.96, math.pi),      # mirando al Sur (-Y) hacia la parrilla
]

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(2)
    # Ocultar panel lateral para capturas limpias
    pg.evaluate("""()=>{
      const btn=[...document.querySelectorAll('button')].find(b=>/Ocultar panel/i.test(b.textContent));
      if(btn) btn.click();
      const ap=document.getElementById('asc-panel'); if(ap) ap.style.display='none';
    }""")
    for nom, x, y, z, yaw in TOMAS:
        pg.evaluate("([x,y,z,yaw])=>{ window.__edmon.V.colocarCamina(x,-y,z,yaw); }", [x, y, z, yaw])
        time.sleep(3)
        fp = os.path.join(OUT, f"{nom}.png")
        pg.screenshot(path=fp, timeout=180000)
        print("OK", fp, os.path.getsize(fp))
    b.close()
