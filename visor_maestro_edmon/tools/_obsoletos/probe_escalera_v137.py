import json
from playwright.sync_api import sync_playwright
JS = """()=>{ const M=window.__edmon.V._debug.mundo; const out={};
 const cores={escalera:[14.85,19.83,4.2,6.74], serv:[10.66,12.94,4.21,6.74]};
 for(const [n,c] of Object.entries(cores)){ const hs=new Map(); let pts=0;
  for(let x=c[0]+0.1;x<c[1];x+=0.2) for(let y=c[2]+0.1;y<c[3];y+=0.2){ let top=48; for(let k=0;k<40;k++){ const g=M.suelo(x,-y,top,-4); if(g===-Infinity) break; const r=Math.round(g*20)/20; hs.set(r,(hs.get(r)||0)+1); top=g-0.06; } pts++; }
  const arr=[...hs.entries()].sort((a,b)=>a[0]-b[0]); out[n]={pts, niveles:arr.length, muestra:arr.filter((_,i)=>i%Math.max(1,Math.floor(arr.length/40))===0).map(a=>a[0]).join(' ')}; }
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    print(json.dumps(pg.evaluate(JS),indent=1))
    b.close()
