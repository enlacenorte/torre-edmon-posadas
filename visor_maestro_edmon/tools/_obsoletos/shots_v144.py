import json, time, math, base64, os
from playwright.sync_api import sync_playwright
OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa"
JS_SNAP = """([px,py,pz,tx,ty,tz,casa])=>{
  const E=window.__edmon, V=E.V;
  if(casa!==null) { V.casaMuneca(casa); } else { V.casaMuneca(null); }
  const cam=E.camera; cam.position.set(px,py,pz); cam.lookAt(tx,ty,tz); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  E.renderer.render(E.scene, cam);
  return E.renderer.domElement.toDataURL('image/png'); }"""
VISTAS = [
  ("escalera_a", [53.0, -0.5, -39.0, 47.0, -4.3, -40.5, None]),
  ("escalera_b", [44.0, -1.0, -33.0, 47.5, -4.3, -41.0, None]),
  ("muro_pin2", [44.5, 2.8, -9.5, 39.8, -0.4, -14.7, None]),
  ("porton_calle", [34.0, 1.7, -13.0, 38.5, 1.0, -12.9, None]),
]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1280,"height":720})
    errs=[]
    pg.on("console", lambda m: errs.append(m.text[:300]) if m.type in ("error",) or 'V137' in m.text or 'detalle' in m.text else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR "+str(e)[:400]))
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(2)
    for nom, a in VISTAS:
        d = pg.evaluate(JS_SNAP, a)
        fp=os.path.join(OUT, f"v144_{nom}.png"); open(fp,"wb").write(base64.b64decode(d.split(",",1)[1])); print("OK", fp, flush=True)
    print("MENSAJES:", errs[:12])
    b.close()


