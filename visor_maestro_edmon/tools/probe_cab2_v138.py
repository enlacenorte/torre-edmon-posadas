import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{
 const V=window.__edmon.V, A=V._debug.asc; const out={};
 for (const eid of ['A','B']){
  const E=A.ASC.el[eid]; const rows=[];
  for (const nm of [`CAB_${eid}_9`,`CAB_${eid}_4`,`CAB_${eid}_7`]){
   const n=E.cab.getObjectByName(nm); const g=n.geometry,p=g.attributes.position,ix=g.index.array; const seen={};
   for(let t=0;t<ix.length;t+=3){let b=[1e9,-1e9,1e9,-1e9,1e9,-1e9];
    for(let j=0;j<3;j++){const i=ix[t+j];const X=p.getX(i),Y=-p.getZ(i),Z=p.getY(i);b=[Math.min(b[0],X),Math.max(b[1],X),Math.min(b[2],Y),Math.max(b[3],Y),Math.min(b[4],Z),Math.max(b[5],Z)];}
    const k=b.map(v=>v.toFixed(2)).join(','); seen[k]=(seen[k]||0)+1;}
   rows.push([nm,seen]);
  }
  out[eid]=rows; }
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":640,"height":360})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    r=pg.evaluate(JS)
    for k,v in r.items():
        for nm,seen in v:
            print(k,nm,len(seen))
            for kk,c in list(seen.items())[:40]: print('   ',kk,c)
    b.close()
