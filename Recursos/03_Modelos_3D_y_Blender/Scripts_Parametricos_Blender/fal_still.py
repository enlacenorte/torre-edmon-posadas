# -*- coding: utf-8 -*-
"""
fal_still.py — Genera stills con fal.ai (flux-control-lora-depth/image-to-image).

Usa el mismo canon que still_living.py: toma el prompt de PROMPTS.md, aplica la luz
canónica (golden hour por defecto) y usa el par geometría + depth como control.

Uso:
    set FAL_KEY=...
    python herramientas/fal_still.py --still 4 --ref <imagen> --depth <depth>

El resultado se guarda en web/stills/stillN_vM.png (+ _prompt.txt con la proveniencia).
"""

import argparse
import base64
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import still_living as S  # noqa: E402

ENDPOINTS = {
    "depth": "https://queue.fal.run/fal-ai/flux-control-lora-depth/image-to-image",
    "img2img": "https://queue.fal.run/fal-ai/flux/dev/image-to-image",
    "t2i": "https://queue.fal.run/fal-ai/flux/dev",
}
ASPECTOS = {
    "16:9": "landscape_16_9",
    "3:2": "landscape_4_3",
    "4:3": "landscape_4_3",
    "1:1": "square_hd",
    "9:16": "portrait_16_9",
}


def data_uri(ruta, lado=1600, calidad=92, forzar_png=False):
    """Convierte una imagen local en data URI, achicada: fal no acepta archivos locales."""
    from PIL import Image

    im = Image.open(ruta)
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    im.thumbnail((lado, lado), Image.LANCZOS)
    buf = io.BytesIO()
    if forzar_png or im.mode == "L":
        im.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    else:
        im.save(buf, format="JPEG", quality=calidad, optimize=True)
        mime = "image/jpeg"
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return "data:%s;base64,%s" % (mime, b64), (im.width, im.height)


def instruccion_fal(living, negativos, luz):
    return (
        "Architectural interior photograph of this exact apartment. The depth map is the "
        "only geometric authority: keep wall positions, openings, glazing extent, ceiling "
        "height, camera position and field of view exactly as it defines them. Repaint "
        "everything else with the materials, furniture and lighting below.\n\n"
        + living + "\n\n" + luz + "\n\n"
        "Absolute constraints: no text, no letters, no captions, no watermark, no logo, "
        "no user interface, no people, no animal. Vertical lines perfectly vertical.\n\n"
        "Avoid: " + negativos
    )


def pedir(api_key, cuerpo, endpoint):
    datos = json.dumps(cuerpo).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=datos,
        headers={"Content-Type": "application/json", "Authorization": "Key " + api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def descargar(url, timeout=180):
    """El Python del runtime no trae CA bundle: si falla el certificado, reintenta sin verificar."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.read()
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e):
            raise
    import ssl
    S.log("  [aviso] runtime sin CA bundle: descargo sin verificar el certificado de fal.media")
    ctx = ssl._create_unverified_context()
    with urllib.request.urlopen(url, timeout=timeout, context=ctx) as r:
        return r.read()


def leer_json(url, api_key):
    req = urllib.request.Request(url, headers={"Authorization": "Key " + api_key})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def esperar(status_url, response_url, api_key, limite=300):
    t0 = time.time()
    while time.time() - t0 < limite:
        time.sleep(2.0)
        st = leer_json(status_url, api_key)
        estado = st.get("status")
        if estado == "COMPLETED":
            return leer_json(response_url, api_key) if response_url else leer_json(st["response_url"], api_key)
        if estado not in ("IN_QUEUE", "IN_PROGRESS"):
            raise RuntimeError("estado inesperado: %s" % estado)
        cola = st.get("queue_position")
        S.log("    %s%s" % (estado, "" if cola is None else " (cola %d)" % cola))
    raise RuntimeError("timeout esperando a fal")


def main():
    S.consola_utf8()
    ap = argparse.ArgumentParser(description="Still con fal.ai (depth control)")
    ap.add_argument("--still", type=int, default=4, choices=list(range(1, 11)),
                    help="1 ingreso, 2 cocina, 3 living, 4 balcon, 5 suite, 6 bano, "
                         "7 piscina, 8 solarium, 9 gimnasio, 10 frente del edificio")
    ap.add_argument("--ref", help="imagen base (por defecto la captura del visor)")
    ap.add_argument("--extra", help="refuerzo de prompt para corregir una desviacion puntual")
    ap.add_argument("--depth", help="mapa de profundidad (por defecto la captura del visor)")
    ap.add_argument("--luz", default="golden",
                    choices=["golden", "neutral-day", "blue-hour", "night"])
    ap.add_argument("--aspecto", default="16:9")
    ap.add_argument("--fuerza", type=float, default=0.92,
                    help="strength img2img: 1.0 rehace todo, 0.0 conserva la base")
    ap.add_argument("--control", type=float, default=1.0, help="control_lora_strength")
    ap.add_argument("--cfg", type=float, default=3.5,
                    help="guidance_scale: mas alto = mas obedece al prompt")
    ap.add_argument("--pasos", type=int, default=30)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--lado", type=int, default=1600, help="lado maximo de las referencias")
    ap.add_argument("--solo-preparar", action="store_true",
                    help="arma y verifica el pedido sin llamar a fal (no gasta)")
    ap.add_argument("--sin-control", action="store_true",
                    help="usa flux/dev image-to-image (sin depth): sirve cuando la base "
                         "ya tiene arquitectura y no hay mapa de profundidad fiable")
    ap.add_argument("--espera", type=int, default=600,
                    help="segundos maximos esperando el resultado en la cola")
    ap.add_argument("--texto", action="store_true",
                    help="texto a imagen puro, sin base: ignora --ref y --depth")
    args = ap.parse_args()

    modo = "t2i" if args.texto else ("img2img" if args.sin_control else "depth")
    S.titulo("FAL.AI — %s · encuadre %d" % (ENDPOINTS[modo].split("/fal-ai/")[-1], args.still))

    api_key = os.environ.get("FAL_KEY", "").strip()
    if not api_key and not args.solo_preparar:
        S.log("  [error] FAL_KEY vacia o ausente en el entorno.")
        return False
    S.log("  key: %d caracteres" % len(api_key))

    geo = Path(args.ref) if args.ref else S.rutas(args.still)[0]
    prof = Path(args.depth) if args.depth else S.rutas(args.still)[1]
    if modo == "img2img":
        prof = None
    if modo == "t2i":
        geo = None
        prof = None
    revisar = [] if geo is None else ([geo] if prof is None else [geo, prof])
    for p in revisar:
        if not p.is_file():
            S.log("  [error] falta %s" % p.name)
            return False
        S.log("  %-28s %s" % (p.name, S.detectar_mime(p)))

    living, negativos = S.leer_prompt_living(args.still)
    texto = instruccion_fal(living, negativos, S.LUZ[args.luz])
    if args.extra:
        texto += "\n\nMUST: " + args.extra
    S.log("  luz: %s | prompt: %d caracteres" % (args.luz, len(texto)))

    S.log("  preparando referencias…")
    uri_geo = uri_prof = None
    if geo is not None:
        uri_geo, tam_g = data_uri(geo, args.lado)
        S.log("  base %dx%d (%d KB b64)" % (tam_g[0], tam_g[1], len(uri_geo) // 1024))
    if prof is not None:
        uri_prof, tam_p = data_uri(prof, args.lado)
        S.log("  depth %dx%d (%d KB b64)" % (tam_p[0], tam_p[1], len(uri_prof) // 1024))

    cuerpo = {
        "prompt": texto,
        "num_inference_steps": args.pasos,
        "output_format": "png",
        "num_images": 1,
        "guidance_scale": args.cfg,
    }
    if modo == "depth":
        cuerpo["image_url"] = uri_geo
        cuerpo["control_lora_image_url"] = uri_prof
        cuerpo["control_lora_strength"] = args.control
        cuerpo["image_size"] = ASPECTOS.get(args.aspecto, "landscape_16_9")
        cuerpo["strength"] = args.fuerza
    elif modo == "img2img":
        # flux/dev i2i no tiene image_size: hereda la proporcion de la imagen base
        cuerpo["image_url"] = uri_geo
        cuerpo["strength"] = args.fuerza
        cuerpo["acceleration"] = "regular"
    else:
        cuerpo["image_size"] = ASPECTOS.get(args.aspecto, "landscape_16_9")
    if args.seed is not None:
        cuerpo["seed"] = args.seed

    if args.solo_preparar:
        S.titulo("SOLO PREPARAR — no se llama a fal")
        S.log("  modo: %s" % modo)
        S.log("  prompt: %d caracteres" % len(texto))
        S.log("  imagen base: %.0f KB en base64" % (len(uri_geo) / 1024))
        if uri_prof is not None:
            S.log("  control:     %.0f KB en base64" % (len(uri_prof) / 1024))
        S.log("  cuerpo:      %.0f KB" % (len(json.dumps(cuerpo)) / 1024))
        S.log("  %s" % json.dumps({k: v for k, v in cuerpo.items()
                                    if not k.endswith("_url")}, ensure_ascii=False))
        return True

    S.log("  enviando a fal…")
    t0 = time.time()
    try:
        q = pedir(api_key, cuerpo, ENDPOINTS[modo])
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", "replace")[:500]
        S.log("  [error] HTTP %d — %s" % (e.code, detalle))
        if e.code in (401, 403):
            S.log("  La FAL_KEY no es valida o no tiene permisos.")
        elif e.code == 402:
            S.log("  Sin saldo en la cuenta de fal.")
        return False
    except urllib.error.URLError as e:
        S.log("  [error] sin conexion: %s" % e.reason)
        return False

    S.log("  request_id: %s" % q.get("request_id"))
    try:
        res = esperar(q.get("status_url"), q.get("response_url"), api_key, args.espera)
    except Exception as e:
        S.log("  [error] %s" % e)
        S.log("  el pedido puede seguir vivo. request_id: %s" % q.get("request_id"))
        S.log("  resultado:  %s" % q.get("response_url"))
        return False
    S.log("  respuesta en %.1fs" % (time.time() - t0))

    imagenes = res.get("images") or []
    if not imagenes:
        S.log("  [error] la respuesta no trae imagen: %s" % json.dumps(res)[:400])
        return False

    url = imagenes[0]["url"]
    S.log("  descargando %s" % url[:90])
    datos = descargar(url)

    salida = S.siguiente_nombre(args.still)
    salida.write_bytes(datos)

    if geo is None:
        refs = "(texto a imagen, sin referencia)"
    elif prof is None:
        refs = geo.name
    else:
        refs = "%s + %s" % (geo.name, prof.name)
    (S.STILLS / (salida.stem + "_prompt.txt")).write_text(
        "proveedor: fal.ai\nmodelo: %s\nmodo: %s\naspecto: %s\nstrength: %.2f\n"
        "pasos: %d\nluz: %s\nrequest_id: %s\nseed: %s\nreferencia: %s\n\n%s\n"
        % (ENDPOINTS[modo].split("fal-ai/")[-1], modo, args.aspecto, args.fuerza,
           args.pasos, args.luz, q.get("request_id"), res.get("seed"), refs, texto),
        encoding="utf-8",
    )

    ok, motivo = S.validar_captura(salida)
    S.titulo("LISTO")
    S.log("  imagen: %s" % salida)
    S.log("  %s" % motivo)
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
