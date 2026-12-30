import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const o={}; const sceneKids=sc.children.map(c=>c.name||c.type);
 const B=[7.6,25.4,7.85,14.05,0.02,3.4]; const v=new T.Vector3(), a=new T.Vector3(), b=new T.Vector3(), c=new T.Vector3();
 const stats={};
 sc.traverse(m=>{ if(!m.isMesh) return; const par=m.parent&&m.parent.name||''; if(!/Torre|Parches|V134|Rell/i.test(par+m.name)) return;
   m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; if(!ix) return; const mat=m.material&&m.material.name||'?';
   for(let t=0;t<ix.count;t+=3){ const vs=[0,1,2].map(j=>{v.fromBufferAttribute(p,ix.getX(t+j)).applyMatrix4(m.matrixWorld); return [v.x,-v.z,v.y];});
     let ok=true; for(const q of vs){ if(q[0]<B[0]||q[0]>B[1]||q[1]<B[2]||q[1]>B[3]||q[2]<B[4]||q[2]>B[5]) {ok=false;break;} } if(!ok) continue;
     a.set(...vs[0]); b.set(...vs[1]); c.set(...vs[2]); const n=b.clone().sub(a).cross(c.clone().sub(a)).normalize(); // z canon es up -> n.z
     const kind=Math.abs(n.z)<0.25?'pared':(n.z>0?'piso/up':'techo/down'); const k=(par.slice(0,10))+'|'+mat+'|'+kind; stats[k]=(stats[k]||0)+1; } });
 return {kids:sceneKids, stats}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    o=pg.evaluate(JS)
    print(o['kids'])
    for k,v in sorted(o['stats'].items(), key=lambda kv:-kv[1]): print(v,k)
    b.close()
