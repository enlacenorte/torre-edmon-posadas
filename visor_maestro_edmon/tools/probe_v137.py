import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{
 const V=window.__edmon.V, D=V._debug; const out={};
 const rows=[];
 for (const [nom,f] of [['P5',17.96],['PB',0.04],['P10',33.26]]) { const r=[];
  for(let y=9.2;y>=7.4;y-=0.1){ const pos=[20.07,-y]; D.mundo.paredes(pos,f+0.5,f+1.7,0.25); r.push([+y.toFixed(1), +(Math.hypot(pos[0]-20.07,pos[1]+y)).toFixed(2)]); }
  rows.push([nom, r.filter(a=>a[1]>0.02)]); }
 out.empuje=rows;
 out.bloq=D.asc.bloqueos().filter(b=>b.x0<20.5&&b.x1>19.6&&b.z0>-9.5&&b.z1<-7).map(b=>[b.x0,b.x1,-b.z1,-b.z0,b.yMin,b.yMax]);
 return out;}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    print(json.dumps(pg.evaluate(JS)))
    b.close()
