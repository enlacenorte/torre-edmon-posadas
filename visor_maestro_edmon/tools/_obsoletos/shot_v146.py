import json, time, base64, os, sys
from playwright.sync_api import sync_playwright
# uso: python shot_v146.py vistas.json [prefijo] [filtro]
# vistas.json: [{"n":"nombre","pos":[x,y,z]canon,"tgt":[x,y,z]canon,"casa":null|z,"abrir":[X,Y,feet,yaw]|null,"fov":60}]
OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa"
vistas = json.load(open(sys.argv[1], encoding="utf-8-sig"))
pref = sys.argv[2] if len(sys.argv) > 2 else "v146_"
filt = sys.argv[3] if len(sys.argv) > 3 else ""
JS = """(a)=>{ const E=window.__edmon, V=E.V, D=V._debug;
  if(a.abrir){ V.colocarCamina(a.abrir[0], -a.abrir[1], a.abrir[2], a.abrir[3]||0); for(let i=0;i<60;i++){ D.parches.tick(0.05,D.W); if(D.asc) D.asc.tick(0.05,D.W);} }
  V.casaMuneca(a.casa===undefined?null:a.casa);
  if(a.sinEntorno){ E.scene.traverse(o=>{ if(o.name&&o.name.startsWith('SM_Entorno_Superior')) o.visible=false; }); }
  if(a.marks){ for(const m of a.marks){ const s=new E.THREE.Mesh(new E.THREE.SphereGeometry(a.mr||0.18,12,8), new E.THREE.MeshBasicMaterial({color:0xff00ff, depthTest:false})); s.renderOrder=999; s.position.set(m[0],m[2],-m[1]); s.name='__marca'; E.scene.add(s);} }
  const cam=E.camera; cam.fov=a.fov||60; cam.position.set(a.pos[0],a.pos[2],-a.pos[1]); cam.lookAt(a.tgt[0],a.tgt[2],-a.tgt[1]); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  E.renderer.shadowMap.needsUpdate=true; E.renderer.render(E.scene, cam);
  return E.renderer.domElement.toDataURL('image/png'); }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 1100, "height": 620})
    errs = []
    pg.on("console", lambda m: errs.append(m.text[:300]) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR " + str(e)[:400]))
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(2)
    for v in vistas:
        if filt and filt not in v["n"]: continue
        d = pg.evaluate(JS, v)
        fp = os.path.join(OUT, pref + v["n"] + ".png"); open(fp, "wb").write(base64.b64decode(d.split(",", 1)[1])); print("OK", fp, flush=True)
    print("ERRORES:", errs[:10])
    b.close()




