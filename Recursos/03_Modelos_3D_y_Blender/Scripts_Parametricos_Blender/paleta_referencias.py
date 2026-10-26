# -*- coding: utf-8 -*-
"""
paleta_referencias.py — extrae la paleta dominante de los renders de referencia.

Uso:
    python herramientas/paleta_referencias.py <imagen> [<imagen> ...] [--colores 12]

Salida: los N colores dominantes de cada imagen con su porcentaje de superficie,
en HEX, ordenados de mayor a menor.
"""

import argparse
import sys
from pathlib import Path

from PIL import Image


def paleta(ruta, n):
    im = Image.open(ruta).convert("RGB")
    im.thumbnail((600, 600), Image.LANCZOS)
    q = im.quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()
    cuenta = q.getcolors() or []
    total = sum(c for c, _ in cuenta) or 1
    salida = []
    for cant, idx in sorted(cuenta, reverse=True):
        r, g, b = pal[idx * 3: idx * 3 + 3]
        salida.append((cant / total * 100.0, (r, g, b)))
    return im.size, salida


def media_region(im, caja):
    """Color medio de una región (x, y, w, h) en píxeles de la imagen original."""
    x, y, w, h = caja
    recorte = im.crop((x, y, x + w, y + h))
    px = list(recorte.convert("RGB").getdata())
    n = len(px) or 1
    r = sum(p[0] for p in px) // n
    g = sum(p[1] for p in px) // n
    b = sum(p[2] for p in px) // n
    return (r, g, b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("imagenes", nargs="+")
    ap.add_argument("--colores", type=int, default=12)
    ap.add_argument("--region", action="append", default=[],
                    metavar="x,y,w,h", help="muestrea el color medio de una región")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    regiones = []
    for txt in args.region:
        try:
            regiones.append(tuple(int(v) for v in txt.split(",")))
        except Exception:
            print("region invalida: %s" % txt)

    for path in args.imagenes:
        ruta = Path(path)
        if not ruta.is_file():
            print("FALTA: %s" % ruta)
            continue
        try:
            tam, cols = paleta(ruta, args.colores)
        except Exception as e:
            print("ERROR %s: %s" % (ruta.name, e))
            continue
        print()
        print("%s  (%dx%d)" % (ruta.name, tam[0], tam[1]))
        if regiones:
            original = Image.open(ruta).convert("RGB")
            for caja in regiones:
                r, g, b = media_region(original, caja)
                print("   region %-22s #%02X%02X%02X   rgb(%3d,%3d,%3d)"
                      % (str(caja), r, g, b, r, g, b))
            print("   --- dominantes ---")
        for pct, (r, g, b) in cols:
            print("   #%02X%02X%02X  %5.1f%%   rgb(%3d,%3d,%3d)" % (r, g, b, pct, r, g, b))


if __name__ == "__main__":
    main()
