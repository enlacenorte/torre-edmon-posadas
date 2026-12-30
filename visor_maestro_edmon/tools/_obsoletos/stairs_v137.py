import json, sys
from playwright.sync_api import sync_playwright
BFS = """([x0,y0,z0,paso,X0,X1,Y0,Y1,ESC,CAI])=>{
 const D=window.__edmon.V._debug, M=D.mundo, S=D.sueloEn; const R=0.25;
 const nx=Math.round((X1-X0)/paso), ny=Math.round((Y1-Y0)/paso); const seen=new Map();
 const key=(x,y,f)=>Math.round((x-X0)/paso)+','+Math.round((y-Y0)/paso)+','+Math.round(f/0.4);
 const g0=S(x0,-y0,z0+0.2,z0-0.8); const q=[[x0,y0,g0]]; seen.set(key(x0,y0,g0),1); let h=0; const bands={}; let maxF=g0,minF=g0;
 const dirs=[[1,0],[-1,0],[0,1],[0,-1],[.7071,.7071],[-.7071,.7071],[.7071,-.7071],[-.7071,-.7071]];
 const T0=performance.now();
 while(h<q.length){ if((h&1023)===0&&performance.now()-T0>70000) break; const [x,y,f]=q[h++];
  const b=Math.round(f*2)/2; bands[b]=(bands[b]||0)+1; if(f>maxF)maxF=f; if(f<minF)minF=f;
  for(const [dx,dy] of dirs){ const a=x+dx*paso,c=y+dy*paso; if(a<X0||a>=X1||c<Y0||c>=Y1) continue;
   const pos=[a,-c]; M.paredes(pos,f+ESC+0.05,f+1.7,R); if(Math.hypot(pos[0]-a,pos[1]+c)>0.04) continue;
   const g=M.suelo(a,-c,f+ESC,f-CAI); if(g===-Infinity) continue; const k=key(a,c,g); if(seen.has(k)) continue; seen.set(k,1); q.push([a,c,g]); } }
 return {n:q.length,maxF,minF,bands};
}"""
args=[float(a) for a in sys.argv[1:5]] if len(sys.argv)>4 else [24.2,10.2,0.0,0.2]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":480,"height":270})
    pg.goto("http://127.0.0.1:4177/visor/")
    pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo",timeout=240000)
    print(json.dumps(pg.evaluate(BFS,[args[0],args[1],args[2],args[3],-1,32,-1,24,0.45,0.7])))
    b.close()
