import json, sys
from playwright.sync_api import sync_playwright
Z0=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
JS = """(z0)=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const hits=[];
 const X=[11.6,13.0], Y=[8.0,10.0];
 sc.traverse(m=>{ if(!m.isMesh||!m.geometry.attributes.position||!m.visible) return; if(m.userData.sinColision && !/Hall|Rell/.test(m.parent&&m.parent.name||'')) {}
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const n=ix?ix.count:p.count; const v=new T.Vector3();
  for(let t=0;t<n;t+=3){ let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
   for(let j=0;j<3;j++){ v.fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld); mn=[Math.min(mn[0],v.x),Math.min(mn[1],v.y),Math.min(mn[2],v.z)]; mx=[Math.max(mx[0],v.x),Math.max(mx[1],v.y),Math.max(mx[2],v.z)]; }
   const Y0=-mx[2],Y1=-mn[2];
   if(mx[0]>X[0]&&mn[0]<X[1]&&Y1>Y[0]&&Y0<Y[1]&&mx[1]>z0+0.3&&mn[1]<z0+2.5){ const dx=mx[0]-mn[0],dy=Y1-Y0,dz=mx[1]-mn[1]; if(dz<0.02&&0) continue; hits.push([m.material.name||'?', +mn[0].toFixed(2),+mx[0].toFixed(2),+Y0.toFixed(2),+Y1.toFixed(2),+mn[1].toFixed(2),+mx[1].toFixed(2)]); } } });
 const agr={}; for(const h of hits){ const k=h.join(','); agr[k]=(agr[k]||0)+1; } return Object.entries(agr).map(([k,n])=>n+'x '+k).slice(0,90); }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    for l in pg.evaluate(JS, Z0): print(l)
    b.close()


