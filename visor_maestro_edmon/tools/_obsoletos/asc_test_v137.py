import json, time
from playwright.sync_api import sync_playwright
JS = """()=>{
 const V=window.__edmon.V, D=V._debug, A=D.asc, W=D.W, E=A.ASC.el.A; const out={};
 V.colocarCamina(20.07,-6.9,0.04,0);
 for(let i=0;i<60;i++) A.tick(0.1,W);          // el ascensor abre en la puerta norte
 const mv=(dx,dz)=>{for(let i=0;i<10;i++){D.mover(dx/10,dz/10,0.05); A.tick(0.05,W);}};
 mv(0,-0.9); mv(0,-0.9); mv(0,-0.6);               // entrar (z crece hacia el sur)
 for(let i=0;i<20;i++) A.tick(0.1,W);
 out.ocupado=E.occupied; out.pos=[W.x,-W.z,W.feet]; out.puertaAbierta=E.state.door;
 const bt=document.querySelector("#asc-popup button[data-key='P5']"); if(!bt){out.err="sin boton"; out.disp=document.querySelector("#asc-popup").style.display; return out;} bt.click();
 out.tras=JSON.stringify({q:E.state.queue,ph:E.state.phase,dw:E.state.dwell,pop:A.ASC.popupEid}); for(let i=0;i<40;i++) A.tick(0.1,W); out.tras2=JSON.stringify({q:E.state.queue,ph:E.state.phase,dw:E.state.dwell,z:E.state.z}); let t=0; while(t<120){ A.tick(0.05,W); t+=0.05; if(Math.abs(E.state.z-17.96)<0.02&&E.state.phase==='dwell') break; }
 out.llegada={t:+t.toFixed(1), z:E.state.z, feet:W.feet, key:E.curKey, door:E.state.door};
 for(let i=0;i<30;i++) A.tick(0.1,W);
 // salir por la puerta sur de P5
 out.tr=[]; for(let i=0;i<60;i++){ D.mover(0,0.06,0.05); A.tick(0.05,W); if(i%6==0) out.tr.push([+(-W.z).toFixed(2), +W.feet.toFixed(2), E.state.phase, +E.state.door.toFixed(2), E.state.openKey, E.occupied]); }
 out.afuera=[+W.x.toFixed(2),+(-W.z).toFixed(2),+W.feet.toFixed(2)];
 out.ocupadoFinal=E.occupied;
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":640,"height":360})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate(JS),indent=1))
    b.close()





