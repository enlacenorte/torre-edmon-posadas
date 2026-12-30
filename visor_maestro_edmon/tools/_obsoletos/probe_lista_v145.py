import json, time, sys
from playwright.sync_api import sync_playwright
# uso: python probe_lista_v145.py x0 x1 y0 y1 z0 z1 [filtro_material]
x0,x1,y0,y1,z0,z1 = [float(a) for a in sys.argv[1:7]]
flt = sys.argv[7] if len(sys.argv)>7 else ''
JS = """([x0,x1,y0,y1,z0,z1,flt])=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const v=new T.Vector3(); const rows={};
 sc.traverse(m=>{ if(!m.isMesh||!m.visible||!m.geometry.attributes.position) return; const mat=(m.material&&m.material.name)||'?'; if(flt && !mat.includes(flt)) return;
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const n=ix?ix.count:p.count;
  for(let t=0;t<n;t+=3){ let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
   for(let j=0;j<3;j++){ v.fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld); mn=[Math.min(mn[0],v.x),Math.min(mn[1],v.y),Math.min(mn[2],v.z)]; mx=[Math.max(mx[0],v.x),Math.max(mx[1],v.y),Math.max(mx[2],v.z)]; }
   const Y0=-mx[2],Y1=-mn[2]; if(mx[0]<x0||mn[0]>x1||Y1<y0||Y0>y1||mx[1]<z0||mn[1]>z1) continue; if(mx[0]-mn[0]>40||Y1-Y0>40) continue;
   const k=mat+' ['+[mn[0],mx[0],Y0,Y1,mn[1],mx[1]].map(q=>q.toFixed(2)).join(',')+']'; rows[k]=(rows[k]||0)+1; } });
 return Object.entries(rows).map(([k,n])=>n+'x '+k).slice(0,140); }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    print('\n'.join(pg.evaluate(JS,[x0,x1,y0,y1,z0,z1,flt])))
    b.close()
