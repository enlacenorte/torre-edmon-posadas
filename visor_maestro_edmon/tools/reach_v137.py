"""Alcanzabilidad de la caminata (BFS sobre el mundo de colisión real del visor). Uso: python reach_v137.py <tag> [nivel_z] [x0] [y0]
Guarda capturas_qa/v137/<tag>_reach_<z>.png y imprime qué puntos clave son alcanzables desde el punto de partida."""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "capturas_qa/v137"; OUT.mkdir(parents=True, exist_ok=True)
TAG = sys.argv[1] if len(sys.argv) > 1 else "a"
Z = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
X0 = float(sys.argv[3]) if len(sys.argv) > 3 else 24.2
Y0 = float(sys.argv[4]) if len(sys.argv) > 4 else 10.2
BFS = """([z0,x0,y0,paso])=>{
 const D=window.__edmon.V._debug, M=D.mundo, S=D.sueloEn; const R=0.25;
 const X0=-3,X1=46,Y0=-2,Y1=26, nx=Math.round((X1-X0)/paso), ny=Math.round((Y1-Y0)/paso);
 const seen=new Int8Array(nx*ny), feetA=new Float32Array(nx*ny);
 const idx=(x,y)=>Math.round((x-X0)/paso)+Math.round((y-Y0)/paso)*nx;
 const g0=S(x0,-y0,z0+0.2,z0-0.8); if(g0===-Infinity) return {err:'inicio sin suelo'};
 const q=[[x0,y0,g0]]; seen[idx(x0,y0)]=1; feetA[idx(x0,y0)]=g0; let h=0;
 const dirs=[[1,0],[-1,0],[0,1],[0,-1],[.7071,.7071],[-.7071,.7071],[.7071,-.7071],[-.7071,-.7071]];
 const T0=performance.now(); while(h<q.length){ if((h&1023)===0 && performance.now()-T0>60000) break; const [x,y,f]=q[h++];
  for(const [dx,dy] of dirs){ const nx_=x+dx*paso, ny_=y+dy*paso; if(nx_<X0||nx_>=X1||ny_<Y0||ny_>=Y1) continue;
   const k=idx(nx_,ny_); if(seen[k]) continue;
   const pos=[nx_,-ny_]; M.paredes(pos,f+0.5,f+1.7,R); if(Math.hypot(pos[0]-nx_,pos[1]+ny_)>0.04) continue;
   const g=S(nx_,-ny_,f,f-0.7); if(g===-Infinity) continue; seen[k]=1; feetA[k]=g; q.push([nx_,ny_,g]); }
 }
 const pts=[]; for(let i=0;i<q.length;i++){ const f=q[i][2]; if(Math.abs(f-z0)<0.75) pts.push([+q[i][0].toFixed(2),+q[i][1].toFixed(2)]); }
 return {n:q.length, pts, X0,Y0,nx,ny, nivelPts: pts.length};
}"""

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 480, "height": 270})
        pg.goto("http://127.0.0.1:4177/visor/")
        pg.wait_for_function("window.__edmon && window.__edmon.V && window.__edmon.V.listo", timeout=240000)
        paso = 0.2
        r = pg.evaluate(BFS, [Z, X0, Y0, paso])
        b.close()
    if "err" in r: print(r); return
    W, H = int(r["nx"]), int(r["ny"])
    img = np.full((H, W, 3), 255, np.uint8)
    for x, y in r["pts"]:
        iy, ix = int(round((y - r["Y0"]) / paso)), int(round((x - r["X0"]) / paso))
        if 0 <= iy < H and 0 <= ix < W: img[iy, ix] = (40, 160, 70)
    reach = {(round(x, 1), round(y, 1)) for x, y in r["pts"]}
    def ok(x, y): return any(abs(x - a) < 0.35 and abs(y - c) < 0.35 for a, c in reach)
    claves = {"vereda_frente(41.5,8.0)": (41.5, 8.0), "hall(24.2,10.2)": (24.2, 10.2), "palier_serv(13.9,7.4)": (13.9, 7.4), "frente_ascA_sur(20.0,7.0)": (20.0, 7.0),
              "frente_ascA_hall(20.0,11.0)": (20.0, 11.0), "frente_ascB_sur(8.8,7.0)": (8.8, 7.0), "cocheras_PB(3.2,17.5)": (3.2, 17.5), "calle(45,8)": (45.0, 8.0)}
    print("celdas alcanzables (todas las alturas):", r["n"], "· en nivel:", r["nivelPts"])
    for k, (x, y) in claves.items(): print(f"  {k}: {'SI' if ok(x, y) else 'no'}")
    Image.fromarray(img[::-1]).resize((W * 5, H * 5), Image.NEAREST).save(OUT / f"{TAG}_reach_{Z}.png")

main()


