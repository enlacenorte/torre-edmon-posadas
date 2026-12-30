"""Reparacion de ranuras (V137): reusa la auditoria de corte horizontal de V136 y emite RECTANGULOS de relleno por nivel.
Salida: canon/rellenos_v137.json  -> {niveles:{SS:{z0,z1,cajas:[[x0,x1,y0,y1],..]}, ...}, tipo:[P2..P13]}
Las ranuras (<0,30 m entre solidos) son tabiques que no se tocan / cuñas sin cerrar: se cierran con cajas de piso a cielorraso."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).parent))
import auditoria_malla_v136 as A  # noqa: E402

M = A.M
RES = A.RES
NIV = {"SS": -2.8, "PB": 0.0, "EP": 2.8, "P1": 5.72, "P5": 17.96, "P14": 47.01}
ALTO = {"SS": 2.62, "PB": 2.62, "EP": 2.7, "P1": 2.78, "P5": 2.78, "P14": 2.4}


def rects(mask, ox, oy):
    """Descompone una mascara en rectangulos (barrido por filas con fusion vertical)."""
    out, activos = [], {}
    h, w = mask.shape
    for r in range(h + 1):
        runs = []
        if r < h:
            c = 0
            while c < w:
                if mask[r, c]:
                    s = c
                    while c < w and mask[r, c]:
                        c += 1
                    runs.append((s, c))
                else:
                    c += 1
        nuevos = {}
        for (s, e) in runs:
            if (s, e) in activos:
                nuevos[(s, e)] = activos.pop((s, e))
            else:
                nuevos[(s, e)] = r
        for (s, e), r0 in activos.items():
            out.append((ox + s * RES, ox + e * RES, oy + r0 * RES, oy + r * RES))
        activos = nuevos
    return out


def main():
    V, T = A.cargar()
    res = {}
    for nombre, z0 in NIV.items():
        caja = A.NIVELES[nombre][1]
        S, (ox, oy) = A.solido(V, T, z0 + (A.H_CORTE if nombre != "P14" else 0.6), caja)
        C = ndi.binary_closing(S, structure=A.disco(4))
        gaps = C & ~S
        lab, n = ndi.label(gaps, structure=np.ones((3, 3)))
        cajas = []
        for i, sl in enumerate(ndi.find_objects(lab), 1):
            m = lab[sl] == i
            area = m.sum() * RES * RES
            h, w = (sl[0].stop - sl[0].start) * RES, (sl[1].stop - sl[1].start) * RES
            largo = max(h, w)
            if area < 0.012 or largo < 0.30 or area / largo > 0.27:
                continue
            x0 = ox + sl[1].start * RES
            y0 = oy + sl[0].start * RES
            for (a, b, c, d) in rects(m, x0, y0):
                cajas.append([round(a - 0.02, 3), round(b + 0.02, 3), round(c - 0.02, 3), round(d + 0.02, 3)])
        res[nombre] = {"z0": z0, "alto": ALTO[nombre], "cajas": cajas}
        print(nombre, len(cajas))
    (M / "canon/rellenos_v137.json").write_text(json.dumps({"version": "V137", "metodo": "cierre de ranuras < 0,30 m detectadas por corte horizontal (auditoria_malla_v136)", "niveles": res}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
