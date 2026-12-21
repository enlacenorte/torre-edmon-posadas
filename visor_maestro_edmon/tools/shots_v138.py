import json, time, math
from playwright.sync_api import sync_playwright
JS = """([x,y,yaw,eid,open])=>{
 const V=window.__edmon.V, D=V._debug, A=D.asc, W=D.W; const E=A.ASC.el[eid];
 V.colocarCamina(x,-y,0.04,yaw);
 for(let i=0;i<60;i++) A.tick(0.1,W);
 if(open){ E.state.openKey=E.curKey; E.state.phase='opening'; for(let i=0;i<30;i++) A.tick(0.1,W); }
 return [E.state.door,E.state.openKey]; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":1280,"height":720})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(2)
    for name,args in [('hallA',[15.5,9.0,-math.pi/2,'A',True]),('hallB',[14.0,9.0,math.pi/2,'B',True]),('hallC',[16.5,9.0,-math.pi/2,'A',False])]:
        print(name, pg.evaluate(JS,args)); time.sleep(4)
        pg.screenshot(path=f"capturas_qa/v138_{name}.png", timeout=240000)
    b.close()

