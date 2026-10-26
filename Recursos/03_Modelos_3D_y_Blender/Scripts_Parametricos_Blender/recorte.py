# -*- coding: utf-8 -*-
"""
recorte.py — recorta y amplía una zona de una imagen (para leer planos).

Uso:
    python herramientas/recorte.py <imagen> <salida> <x,y,w,h> [--escala 2]
"""

import argparse
from pathlib import Path

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("imagen")
    ap.add_argument("salida")
    ap.add_argument("caja", help="x,y,w,h en pixeles de la imagen original")
    ap.add_argument("--escala", type=float, default=2.0)
    args = ap.parse_args()

    x, y, w, h = (int(v) for v in args.caja.split(","))
    im = Image.open(args.imagen).convert("RGB")
    x = max(0, x)
    y = max(0, y)
    w = min(w, im.width - x)
    h = min(h, im.height - y)
    recorte = im.crop((x, y, x + w, y + h))
    if args.escala != 1.0:
        recorte = recorte.resize(
            (int(recorte.width * args.escala), int(recorte.height * args.escala)),
            Image.LANCZOS)
    Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
    recorte.save(args.salida)
    print("%s  %dx%d -> %dx%d" % (Path(args.salida).name, w, h,
                                  recorte.width, recorte.height))


if __name__ == "__main__":
    main()
