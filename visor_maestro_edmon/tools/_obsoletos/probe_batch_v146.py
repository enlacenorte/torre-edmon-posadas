import json, time, sys
from playwright.sync_api import sync_playwright
# uso: python probe_batch_v146.py consultas.json   ; consultas = [["MAT|*", [x0,x1,y0,y1,z0,z1], maxspan], ...]
Q = json.load(open(sys.argv[1], encoding="utf-8-sig"))
JS = """([mat,b,span])=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const out=[]; const v=[new T.Vector3(),new T.Vector3(),new T.Vector3()], e1=new T.Vector3(), e2=new T.Vector3(), n=new T.Vector3();
 sc.traverse(m=>{ if(!m.isMesh||!m.visible||!m.geometry.attributes.position||!m.material) return; const mn0=m.material.name||'?'; if(mat!=='*'&&mn0!==mat) return;
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const N=ix?ix.count:p.count;
  for(let t=0;t<N;t+=3){ for(let j=0;j<3;j++) v[j].fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld);
   const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9]; for(const q of v){ const c=[q.x,-q.z,q.y]; for(let k=0;k<3;k++){ mn[k]=Math.min(mn[k],c[k]); mx[k]=Math.max(mx[k],c[k]); } }
   if(mx[0]<b[0]||mn[0]>b[1]||mx[1]<b[2]||mn[1]>b[3]||mx[2]<b[4]||mn[2]>b[5]) continue; if(mx[0]-mn[0]>span||mx[1]-mn[1]>span) continue;
   e1.subVectors(v[1],v[0]); e2.subVectors(v[2],v[0]); n.crossVectors(e1,e2).normalize();
   out.push((mat==='*'?mn0+' ':'')+[...mn,...mx].map(q=>+q.toFixed(2)).join(',')+' n='+[n.x,-n.z,n.y].map(q=>+q.toFixed(1)).join(',')); } });
 const u=[...new Set(out)]; return u.slice(0,150); }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 480, "height": 270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1)
    for q in Q:
        r = pg.evaluate(JS, q)
        print("### ", q[0], q[1], len(r)); print("\n".join(r))
    b.close()
