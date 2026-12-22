import json, time, math, base64, os
from playwright.sync_api import sync_playwright
OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa"
JS_SNAP = """([px,py,pz,tx,ty,tz,casa])=>{
  const E=window.__edmon, V=E.V; V.casaMuneca(casa);
  const cam=E.camera; cam.position.set(px,py,pz); cam.lookAt(tx,ty,tz); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  E.renderer.render(E.scene, cam); return E.renderer.domElement.toDataURL('image/png'); }"""
JS_PUERTA = """()=>{ const V=window.__edmon.V, D=V._debug, W=D.W; const out={};
  V.colocarCamina(34.2,-12.9,-0.05,Math.PI/2); for(let i=0;i<20;i++) D.parches.tick(0.05,W);
  const tr=[]; for(let i=0;i<90;i++){ D.mover(0.06,0,0.05); D.parches.tick(0.05,W); if(i%10==0) tr.push([+W.x.toFixed(2), +W.feet.toFixed(2)]); }
  out.tr=tr; out.fin=[+W.x.toFixed(2),+(-W.z).toFixed(2),+W.feet.toFixed(2)];
  return out; }"""
JS_UI = """()=>{ const r={};
  r.pinCards=document.querySelectorAll('#pins-list .pin-card').length;
  const eds=[...document.querySelectorAll('#pins-list .pin-card button')].filter(b=>/Editar/.test(b.textContent)); r.botonesEditar=eds.length;
  if(eds.length){ eds[0].click(); r.editorAbierto=!!document.querySelector('#pins-list textarea'); r.inputsXYZ=document.querySelectorAll('#pins-list input[type=number]').length; }
  r.rcSeccion=!!document.getElementById('rc-sec');
  if(r.rcSeccion){ const E=window.__edmon; const add=document.getElementById('rc-add');
    E.camera.position.set(30,1.7,-12); add.click(); E.camera.position.set(20,1.7,-12); E.camera.fov=50; E.camera.updateProjectionMatrix(); add.click();
    r.puntos=document.querySelectorAll('#rc-lista > div').length; document.getElementById('rc-play').click(); r.estado=document.getElementById('estado')?document.getElementById('estado').textContent:'' ; }
  return r; }"""
VISTAS = [
  ("v145_escalera", [53.0, 2.5, -41.0, 46.5, -4.3, -41.0, None]),
  ("v145_escalera_arriba", [43.0, 3.0, -31.0, 46.5, -3.0, -39.0, None]),
  ("v145_muro", [44.5, 2.8, -9.5, 39.8, -0.4, -14.7, None]),
  ("v145_porton", [34.0, 1.7, -13.0, 38.5, 1.0, -12.9, None]),
  ("v145_casa_SS", [14.5, -2.8+22, -9+7, 14.5, -2.8, -10, -2.8]),
  ("v145_casa_PB", [14.5, 0+22, -9+7, 14.5, 0, -10, 0.0]),
  ("v145_casa_EP", [14.5, 2.8+22, -9+7, 14.5, 2.8, -10, 2.8]),
]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1280,"height":720})
    errs=[]
    pg.on("console", lambda m: errs.append(m.text[:300]) if m.type=="error" or 'V145' in m.text else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERR "+str(e)[:400]))
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(2)
    print("PUERTA", json.dumps(pg.evaluate(JS_PUERTA)), flush=True)
    print("UI", json.dumps(pg.evaluate(JS_UI)), flush=True)
    for nom, a in VISTAS:
        d = pg.evaluate(JS_SNAP, a)
        fp=os.path.join(OUT, f"{nom}.png"); open(fp,"wb").write(base64.b64decode(d.split(",",1)[1])); print("OK", nom, flush=True)
    print("MENSAJES:", errs[:15])
    b.close()
