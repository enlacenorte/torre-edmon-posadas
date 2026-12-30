import json, sys
from playwright.sync_api import sync_playwright
JS = """()=>{ const D=window.__edmon.V._debug, M=D.mundo; const out={};
 // perfil de suelo caminable (el mas alto <= feet+1.5) a lo largo de lineas desde el hall hacia la calle
 for (const y of [11.5, 8.0, 14.5]) { const r=[]; let prev=null;
   for(let x=22;x<=46;x+=0.25){ const g=M.suelo(x,-y,3.0,-3.0); const v=g===-Infinity?null:+g.toFixed(2); if(v!==prev){ r.push([x,v]); prev=v; } }
   out['y'+y]=r; }
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    print(json.dumps(pg.evaluate(JS)))
    b.close()
