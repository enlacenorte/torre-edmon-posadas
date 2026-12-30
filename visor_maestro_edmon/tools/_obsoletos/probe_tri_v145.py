import json, time, sys
from playwright.sync_api import sync_playwright
# uso: python probe_tri_v145.py x0 x1 y0 y1 z0 z1 [grid]
x0,x1,y0,y1,z0,z1 = [float(a) for a in sys.argv[1:7]]
grid = len(sys.argv)>7
JS = """([x0,x1,y0,y1,z0,z1,grid])=>{ const T=window.__edmon.THREE, sc=window.__edmon.scene; const D=window.__edmon.V._debug; const agr={};
 const v=new T.Vector3();
 sc.traverse(m=>{ if(!m.isMesh||!m.visible||!m.geometry.attributes.position) return; if(m.userData&&m.userData.sinColision&&false) return;
  m.updateWorldMatrix(true,false); const g=m.geometry,p=g.attributes.position,ix=g.index; const n=ix?ix.count:p.count; const mat=(m.material&&m.material.name)||'?';
  for(let t=0;t<n;t+=3){ let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
   for(let j=0;j<3;j++){ v.fromBufferAttribute(p, ix?ix.getX(t+j):t+j).applyMatrix4(m.matrixWorld); mn=[Math.min(mn[0],v.x),Math.min(mn[1],v.y),Math.min(mn[2],v.z)]; mx=[Math.max(mx[0],v.x),Math.max(mx[1],v.y),Math.max(mx[2],v.z)]; }
   const Y0=-mx[2],Y1=-mn[2]; if(mx[0]<x0||mn[0]>x1||Y1<y0||Y0>y1||mx[1]<z0||mn[1]>z1) continue; if(mx[0]-mn[0]>40||Y1-Y0>40) continue;
   const k=(m.parent&&m.parent.name||'')+'|'+mat; const a=agr[k]||(agr[k]={n:0,b:[1e9,-1e9,1e9,-1e9,1e9,-1e9]}); a.n++;
   a.b=[Math.min(a.b[0],mn[0]),Math.max(a.b[1],mx[0]),Math.min(a.b[2],Y0),Math.max(a.b[3],Y1),Math.min(a.b[4],mn[1]),Math.max(a.b[5],mx[1])]; } });
 const out=Object.entries(agr).map(([k,a])=>a.n+'x '+k+' ['+a.b.map(q=>q.toFixed(2)).join(',')+']');
 let gr=[]; if(grid){ const fmt=(g)=>(g===-Infinity||g==null)?'.':g.toFixed(1);
  gr.push('x: '+Array.from({length:Math.floor((x1-x0)/1)+1},(_,i)=>(x0+i).toFixed(0).padStart(5)).join(''));
  for(let y=y1;y>=y0;y-=1){ let row=String(y.toFixed(0)).padStart(3)+': '; for(let x=x0;x<=x1;x+=1) row+=fmt(D.sueloEn(x,-y,z1,z0)).padStart(5); gr.push(row);} }
 return {out, gr}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    r=pg.evaluate(JS,[x0,x1,y0,y1,z0,z1,grid])
    print('\n'.join(r['out'])); print('\n'.join(r['gr']))
    b.close()
