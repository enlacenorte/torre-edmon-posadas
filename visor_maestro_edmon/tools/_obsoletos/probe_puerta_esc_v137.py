import json
from playwright.sync_api import sync_playwright
JS = """()=>{ const D=window.__edmon.V._debug, M=D.mundo; const r=[];
 for(let x=13.4;x<=16.2;x+=0.1){ const pos=[x,-5.47]; M.paredes(pos,0.5,1.7,0.25); const g=M.suelo(x,-5.47,0.45,-0.7); const t=M.techo(x,-5.47,0.04,3.4);
   r.push([+x.toFixed(1), +(Math.hypot(pos[0]-x,pos[1]+5.47)).toFixed(2), g===-Infinity?null:+g.toFixed(2), t===Infinity?null:+t.toFixed(2)]); }
 return r; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    for r in pg.evaluate(JS): print(r)
    b.close()
