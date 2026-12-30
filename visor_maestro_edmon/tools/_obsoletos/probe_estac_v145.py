import json, time, sys
from playwright.sync_api import sync_playwright
JS = """()=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const v=new T.Vector3(); const out={SS:[],PB:[],EP:[]};
 const lv=[['SS',-2.9,-2.6],['PB',-0.1,0.3],['EP',2.7,3.1]];
 sc.traverse(m=>{ if(!m.isMesh||!m.geometry.attributes.position) return; const mat=(m.material&&m.material.name)||''; if(!/ParkingLine/.test(mat)) return;
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const n=ix?ix.count:p.count; const seen=new Set();
  for(let t=0;t<n;t+=3){ let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
   for(let j=0;j<3;j++){ v.fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld); mn=[Math.min(mn[0],v.x),Math.min(mn[1],v.y),Math.min(mn[2],v.z)]; mx=[Math.max(mx[0],v.x),Math.max(mx[1],v.y),Math.max(mx[2],v.z)]; }
   if(mx[1]-mn[1]>0.02) continue; // solo caras horizontales
   const z=mn[1]; for(const [k,a,b] of lv){ if(z>=a&&z<=b){ const r=[mn[0],mx[0],-mx[2],-mn[2],z].map(q=>+q.toFixed(2)); const key=r.join(','); if(!seen.has(key)){seen.add(key); out[k].push(r);} } } } });
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    o=pg.evaluate(JS)
    json.dump(o, open(r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa\lineas_estac.json","w"))
    for k,v in o.items(): print(k, len(v))
    b.close()
