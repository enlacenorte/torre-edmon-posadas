import json, time, sys
from playwright.sync_api import sync_playwright
JS = """(args)=>{
 const [eid,x0,dir,dest]=args;
 const V=window.__edmon.V, D=V._debug, A=D.asc, W=D.W; const E=A.ASC.el[eid]; const out={};
 const tick=(n,dt=0.1)=>{for(let i=0;i<n;i++) A.tick(dt,W);};
 const mv=(dx,dz,n=10)=>{for(let i=0;i<n;i++){D.mover(dx/n,dz/n,0.05); A.tick(0.05,W);}};
 V.colocarCamina(x0,-8.979,0.04,0); tick(30);
 for(let k=0;k<6;k++) mv(dir*0.8,0); tick(25);
 const f0=E.stopByKey[dest].face; out.dentro=E.occupied; out.pos=[+W.x.toFixed(2),+(-W.z).toFixed(2),+W.feet.toFixed(2)];
 const bt=document.querySelector("#asc-popup button[data-key='"+dest+"']"); if(!bt){out.err='sin boton '+dest; return out;} bt.click();
 let t=0; const zt=E.stopByKey[dest].z; while(t<120){ A.tick(0.05,W); t+=0.05; if(Math.abs(E.state.z-zt)<0.02&&E.state.phase==='dwell') break; }
 out.llegada={t:+t.toFixed(1), z:E.state.z, feet:W.feet, key:E.curKey, door:+E.state.door.toFixed(2), face:E.stopByKey[dest].face};
 tick(30); if(f0==='S'){ for(let i=0;i<20;i++){ D.mover(E.cx-W.x>0?0.06:-0.06,0,0.05); A.tick(0.05,W);} }
 const f=E.stopByKey[dest].face;  const dx=f==='W'?-0.06:f==='E'?0.06:0, dz=f==='S'?0.06:0;
 for(let i=0;i<90;i++){ D.mover(dx,dz,0.05); A.tick(0.05,W); }
 out.afuera=[+W.x.toFixed(2),+(-W.z).toFixed(2),+W.feet.toFixed(2)]; out.ocupadoFinal=E.occupied;
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":640,"height":360})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    for a in [['A',23.0,-1,'P10'],['A',23.0,-1,'P2'],['A',23.0,-1,'SS'],['B',11.0,1,'P7']]:
        try: print(a, json.dumps(pg.evaluate(JS,a)))
        except Exception as e: print(a,'ERR',str(e)[:300])
        pg.reload(); pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000); time.sleep(1)
    b.close()




