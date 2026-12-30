import json, time, sys
from playwright.sync_api import sync_playwright
JS = """()=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const agg={}; const v=[new T.Vector3(),new T.Vector3(),new T.Vector3()], e1=new T.Vector3(), e2=new T.Vector3(), n=new T.Vector3();
 sc.traverse(m=>{ if(!m.isMesh||!m.visible||!m.geometry.attributes.position||!m.material) return; const mat=m.material.name||'?';
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const N=ix?ix.count:p.count;
  for(let t=0;t<N;t+=3){ for(let j=0;j<3;j++) v[j].fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld);
   const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9]; for(const q of v){ const c=[q.x,-q.z,q.y]; for(let k=0;k<3;k++){ mn[k]=Math.min(mn[k],c[k]); mx[k]=Math.max(mx[k],c[k]); } }
   if(mn[2]<-3.0||mx[2]>-0.2) continue; if(mx[0]<-5||mn[0]>29||mx[1]<-9||mn[1]>21.5) continue;
   e1.subVectors(v[1],v[0]); e2.subVectors(v[2],v[0]); n.crossVectors(e1,e2).normalize(); const nz=n.y; if(Math.abs(nz)>0.5) continue;
   const sp=Math.max(mx[0]-mn[0],mx[1]-mn[1]); if(sp<1.2) continue;
   const k=(m.parent&&m.parent.name||'')+'|'+mat; const a=agg[k]||(agg[k]={n:0,ex:[]}); a.n++; if(a.ex.length<6) a.ex.push([...mn,...mx].map(q=>+q.toFixed(2)).join(',')); } });
 return agg; }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 480, "height": 270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate(JS), indent=1))
    b.close()
