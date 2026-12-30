import json, time, sys
from playwright.sync_api import sync_playwright
JS = """()=>{ const D=window.__edmon.V._debug; const o={};
 const fmt=(g)=>(g===-Infinity||g==null)?'.':g.toFixed(1);
 // P1 terraza: z=6.0 cae hasta 5.0
 o.p1=[]; for(let y=22;y>=14;y-=1){ let row=y+': '; for(let x=0;x<=30;x+=2) row+=fmt(D.sueloEn(x,-y,6.2,5.0)).padStart(5); o.p1.push(row); }
 o.p1h='x: '+Array.from({length:16},(_,i)=>String(i*2).padStart(5)).join('');
 // costanera: desde z=-0.5 cae hasta -9
 o.c=[]; for(let y=38;y>=26;y-=1){ let row=y+': '; for(let x=38;x<=56;x+=1.5) row+=fmt(D.sueloEn(x,-y,-0.5,-9)).padStart(6); o.c.push(row); }
 o.ch='x: '+Array.from({length:13},(_,i)=>String(38+i*1.5).padStart(6)).join('');
 return o; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    time.sleep(1)
    o=pg.evaluate(JS)
    print(o['p1h']); print('\n'.join(o['p1'])); print(o['ch']); print('\n'.join(o['c']))
    b.close()
