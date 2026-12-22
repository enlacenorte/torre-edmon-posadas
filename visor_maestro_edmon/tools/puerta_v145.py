import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{ const V=window.__edmon.V, D=V._debug, W=D.W; const out={};
  V.colocarCamina(34.2,-12.9,-0.05,Math.PI/2); W.X=W.x; W.Y=-W.z;
  for(let i=0;i<20;i++) D.parches.tick(0.05,W);
  const tr=[]; for(let i=0;i<110;i++){ D.mover(0.05,0,0.05); W.X=W.x; W.Y=-W.z; D.parches.tick(0.05,W); if(i%10==0) tr.push([+W.x.toFixed(2), +W.feet.toFixed(2)]); }
  out.tr=tr; out.fin=[+W.x.toFixed(2),+(-W.z).toFixed(2),+W.feet.toFixed(2)];
  out.informe=D.parches.informe.sinCoincidencia; out.puertas=D.parches.puertas.length;
  return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate(JS)))
    b.close()
