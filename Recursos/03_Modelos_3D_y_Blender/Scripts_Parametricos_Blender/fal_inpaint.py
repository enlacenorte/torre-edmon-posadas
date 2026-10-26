# -*- coding: utf-8 -*-
"""
fal_inpaint.py — rellena una zona de una imagen con fal.ai (flux-pro/v1/fill).

Uso:
    python herramientas/fal_inpaint.py --imagen <png> --mascara x,y,w,h \
        --texto "..." --salida <png>

La máscara se genera automáticamente: blanco = zona a rellenar.
"""

import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import still_living as S          # noqa: E402
import fal_still as F             # noqa: E402

ENDPOINT = "https://queue.fal.run/fal-ai/flux-pro/v1/fill"


def crear_mascara(imagen, caja, salida):
    from PIL import Image, ImageDraw
    im = Image.open(imagen)
    m = Image.new("RGB", im.size, (0, 0, 0))
    d = ImageDraw.Draw(m)
    x, y, w, h = caja
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    m.save(salida)
    return im.size


def main():
    S.consola_utf8()
    ap = argparse.ArgumentParser(description="Inpainting con fal.ai")
    ap.add_argument("--imagen", required=True)
    ap.add_argument("--mascara", required=True, help="x,y,w,h en pixeles")
    ap.add_argument("--texto", required=True, help="qué rellenar en la zona")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--espera", type=int, default=600)
    args = ap.parse_args()

    S.titulo("FAL.AI — flux-pro fill (inpainting)")

    api_key = os.environ.get("FAL_KEY", "").strip()
    if not api_key:
        S.log("  [error] FAL_KEY ausente.")
        return False

    img = Path(args.imagen)
    if not img.is_file():
        S.log("  [error] no existe %s" % img)
        return False

    caja = tuple(int(v) for v in args.mascara.split(","))
    tmp = Path(args.salida).with_name("_mascara_tmp.png")
    tam = crear_mascara(img, caja, tmp)
    S.log("  imagen: %s (%dx%d)" % (img.name, tam[0], tam[1]))
    S.log("  mascara: %s  en %s" % (caja, tmp.name))

    uri_img, _ = F.data_uri(img, lado=max(tam))
    uri_msk, _ = F.data_uri(tmp, lado=max(tam), forzar_png=True)

    cuerpo = {
        "prompt": args.texto,
        "image_url": uri_img,
        "mask_url": uri_msk,
        "output_format": "png",
        "num_images": 1,
        "safety_tolerance": "2",
    }
    if args.seed is not None:
        cuerpo["seed"] = args.seed

    S.log("  enviando… (%.0f KB)" % (len(json.dumps(cuerpo)) / 1024))
    t0 = time.time()
    try:
        q = F.pedir(api_key, cuerpo, ENDPOINT)
    except Exception as e:
        S.log("  [error] %s" % e)
        return False

    S.log("  request_id: %s" % q.get("request_id"))
    try:
        res = F.esperar(q.get("status_url"), q.get("response_url"), api_key, args.espera)
    except Exception as e:
        S.log("  [error] %s" % e)
        S.log("  request_id: %s" % q.get("request_id"))
        return False
    S.log("  respuesta en %.1fs" % (time.time() - t0))

    imagenes = res.get("images") or []
    if not imagenes:
        S.log("  [error] sin imagen: %s" % json.dumps(res)[:300])
        return False

    datos = F.descargar(imagenes[0]["url"])
    Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
    Path(args.salida).write_bytes(datos)
    tmp.unlink(missing_ok=True)

    S.titulo("LISTO")
    S.log("  imagen: %s" % args.salida)
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
