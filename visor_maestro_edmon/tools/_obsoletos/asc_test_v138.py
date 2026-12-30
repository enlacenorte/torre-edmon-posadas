import json, time, sys
from playwright.sync_api import sync_playwright
JS = """()=>{
 const V=window.__edmon.V, D=V._debug, A=D.asc, W=D.W; const out={};
 const inf=D.parches.informe; out.informe={sinCoinc:inf.sinCoincidencia, corte:Object.fromEntries(Object.entries(inf.retirados).filter(([k])=>k.startsWith('corte'))), cs:Object.keys(inf).filter(k=>k.startsWith('corteSin'))};
 out.stopsA=A.ASC.el.A.stops.map(s=>s.key+':'+s.face).join(' '); out.stopsB=A.ASC.el.B.stops.map(s=>s.key+':'+s.face).join(' ');
 const tick=(n,dt=0.1)=>{for(let i=0;i<n;i++) A.tick(dt,W);};
 const mv=(dx,dz,n=10)=>{for(let i=0;i<n;i++){D.mover(dx/n,dz/n,0.05); A.tick(0.05,W);}};
 const run=(eid,x0,y0,dir,lvl,zlvl)=>{
   const E=A.ASC.el[eid]; const r={};
   V.colocarCamina(x0,-y0,zlvl+0.04,0); // z = -Y
   tick(30); // el ascensor viene
   for(let k=0;k<6;k++){ mv(dir*0.8,0); } tick(25);
   r.ocupado=E.occupied; r.pos=[+W.x.toFixed(2),+(-W.z).toFixed(2),+W.feet.toFixed(2)]; r.puerta=+E.state.door.toFixed(2); r.open=E.state.openKey; r.cur=E.curKey;
   return r; };
 out.A_PB=run('A',16.5,8.979,1,'PB',0);
 out.B_PB=run('B',12.5,8.979,-1,'PB',0);
 return out; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":640,"height":360})
    msgs=[]
    pg.on("console", lambda m: msgs.append(m.text) if ('parches' in m.text.lower() or 'error' in m.text.lower()) else None)
    pg.on("pageerror", lambda e: msgs.append('PAGEERR '+str(e)))
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    print(json.dumps(pg.evaluate(JS),indent=1))
    for m in msgs[:20]: print('LOG',m[:400])
    b.close()

