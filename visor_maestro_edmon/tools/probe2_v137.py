import json
from playwright.sync_api import sync_playwright
JS = """()=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const hits={};
 sc.traverse(m=>{ if(!m.isMesh||!m.geometry.attributes.position) return; m.updateWorldMatrix(true,false);
  const g=m.geometry,p=g.attributes.position,ix=g.index; const n=ix?ix.count:p.count; const v=new T.Vector3();
  for(let t=0;t<n;t+=3){ let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
   for(let j=0;j<3;j++){ v.fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld);
     mn=[Math.min(mn[0],v.x),Math.min(mn[1],v.y),Math.min(mn[2],v.z)]; mx=[Math.max(mx[0],v.x),Math.max(mx[1],v.y),Math.max(mx[2],v.z)]; }
   if(mx[0]>19.9&&mn[0]<20.3&&-mn[2]>8.15&&-mx[2]<8.6&&mx[1]>18.4&&mn[1]<19.6){
     const k=(m.parent?m.parent.name:'')+'|'+m.name+'|'+(m.material.name||''); (hits[k]=hits[k]||[]).push([mn.map(a=>+a.toFixed(2)),mx.map(a=>+a.toFixed(2))]); } } });
 const o={}; for(const k in hits) o[k]=[hits[k].length,hits[k][0]]; return o;}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    print(json.dumps(pg.evaluate(JS),indent=1))
    b.close()
