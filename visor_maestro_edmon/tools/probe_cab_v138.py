import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{
 const V=window.__edmon.V, THREE=window.__edmon.THREE, A=V._debug.asc; const out={};
 for (const eid of ['A','B']){
  const E=A.ASC.el[eid]; const c=E.man.cabCenterGltf; out[eid]={center:c, dw:E.man.dw, dist:E.man.dist, slide:[E.slideL.toArray(),E.slideR.toArray()], cabLeaves:E.cabLeaves.map(n=>n.name), man:Object.keys(E.man)};
  const L=[]; E.cab.updateWorldMatrix(true,true);
  E.cab.traverse(n=>{ if(!n.isMesh) return; const g=n.geometry; g.computeBoundingBox(); const b=g.boundingBox.clone().applyMatrix4(n.matrixWorld);
    // canon: X=x, Y=-z, Z=y ; relativo al centro de cabina en z=0 de nivel
    L.push([n.name, n.material&&n.material.name, +(b.min.x-c[0]).toFixed(2), +(b.max.x-c[0]).toFixed(2), +(-b.max.z+c[2]).toFixed(2), +(-b.min.z+c[2]).toFixed(2), +(b.min.y-E.cab.position.y).toFixed(2), +(b.max.y-E.cab.position.y).toFixed(2), g.index? g.index.count/3 : 0]); });
  out[eid].parts=L;
 }
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":640,"height":360})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    r=pg.evaluate(JS)
    for k,v in r.items():
        print(k, {a:b for a,b in v.items() if a!='parts'})
        for row in v['parts']: print('  ',row)
    b.close()
