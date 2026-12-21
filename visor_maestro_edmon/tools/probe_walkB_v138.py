import json, time, sys
from playwright.sync_api import sync_playwright
JS = """()=>{
 const V=window.__edmon.V, D=V._debug, A=D.asc, W=D.W; const out={};
 const mv=(dx,dz,n=4)=>{for(let i=0;i<n;i++){D.mover(dx/n,dz/n,0.05); A.tick(0.05,W);}};
 V.colocarCamina(14.0,-8.979,0.04,0); out.p=[];
 for(let i=0;i<30;i++){ mv(-0.1,0,1); out.p.push(+W.x.toFixed(2)); }
 out.colls=D.mundo && D.mundo.constructor && D.mundo.constructor.name;
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1280,"height":720})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate(JS)))
    b.close()
