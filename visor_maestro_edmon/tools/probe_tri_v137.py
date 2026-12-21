import json
from playwright.sync_api import sync_playwright
JS = """()=>{ const M=window.__edmon.V._debug.mundo, v=M.v; const out=[];
 for(let t=0;t<M.n;t++){ if(!(M.fl[t]&2)) continue; const o=t*9; const xs=[v[o],v[o+3],v[o+6]], zs=[v[o+2],v[o+5],v[o+8]], ys=[v[o+1],v[o+4],v[o+7]];
   const x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs),y0=Math.min(...ys),y1=Math.max(...ys);
   if(x1>14.5&&x0<15.3&&-z0>4.9&&-z1<6.1&&y1>0.5&&y0<1.7) out.push([+x0.toFixed(2),+x1.toFixed(2),+(-z1).toFixed(2),+(-z0).toFixed(2),+y0.toFixed(2),+y1.toFixed(2)]); }
 return out.slice(0,30); }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    for r in pg.evaluate(JS): print(r)
    b.close()
