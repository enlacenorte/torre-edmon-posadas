import json, time, sys
from playwright.sync_api import sync_playwright
# uso: python probe_cluster_v146.py "x0,x1,y0,y1,z0,z1" [mat1,mat2|*] [tol]
# Agrupa triangulos (por bbox solapadas) y lista cada cluster: material, n, bbox canon.
bx = [float(v) for v in sys.argv[1].split(",")]
mats = sys.argv[2] if len(sys.argv) > 2 else "*"
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
abrir = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
JS = """([bx,mats,tol])=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const v=new T.Vector3(); const L=[]; const ms=mats==='*'?null:new Set(mats.split(','));
 sc.traverse(m=>{ if(!m.isMesh||!m.visible||!m.geometry.attributes.position) return; const mat=(m.material&&m.material.name)||'?'; if(ms&&!ms.has(mat)) return;
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const n=ix?ix.count:p.count; const grp=(m.parent&&m.parent.name)||'';
  for(let t=0;t<n;t+=3){ let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
   for(let j=0;j<3;j++){ v.fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld); mn=[Math.min(mn[0],v.x),Math.min(mn[1],v.y),Math.min(mn[2],v.z)]; mx=[Math.max(mx[0],v.x),Math.max(mx[1],v.y),Math.max(mx[2],v.z)]; }
   const b=[mn[0],mx[0],-mx[2],-mn[2],mn[1],mx[1]]; if(b[1]<bx[0]||b[0]>bx[1]||b[3]<bx[2]||b[2]>bx[3]||b[5]<bx[4]||b[4]>bx[5]) continue; if(b[1]-b[0]>30||b[3]-b[2]>30) continue;
   L.push({b,mat,grp}); } });
 const C=[]; for(const e of L){ let hit=null; for(const c of C){ if(c.mat!==e.mat) continue; if(e.b[0]<=c.b[1]+tol&&e.b[1]>=c.b[0]-tol&&e.b[2]<=c.b[3]+tol&&e.b[3]>=c.b[2]-tol&&e.b[4]<=c.b[5]+tol&&e.b[5]>=c.b[4]-tol){ hit=c; break; } }
  if(hit){ hit.n++; hit.b=[Math.min(hit.b[0],e.b[0]),Math.max(hit.b[1],e.b[1]),Math.min(hit.b[2],e.b[2]),Math.max(hit.b[3],e.b[3]),Math.min(hit.b[4],e.b[4]),Math.max(hit.b[5],e.b[5])]; } else C.push({mat:e.mat,grp:e.grp,n:1,b:e.b}); }
 C.sort((a,b)=>a.b[0]-b.b[0]); return C.map(c=>c.mat+' '+c.grp+' n='+c.n+' ['+c.b.map(q=>q.toFixed(2)).join(',')+']'); }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 480, "height": 270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
    time.sleep(1)
    if abrir: pg.evaluate("(a)=>{const V=window.__edmon.V,D=V._debug; V.colocarCamina(a[0],-a[1],a[2],a[3]); for(let i=0;i<60;i++){D.parches.tick(0.05,D.W); if(D.asc) D.asc.tick(0.05,D.W);} }", abrir)
    print("\n".join(pg.evaluate(JS, [bx, mats, tol])))
    b.close()

