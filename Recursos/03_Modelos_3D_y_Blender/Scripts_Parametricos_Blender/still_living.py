# -*- coding: utf-8 -*-
"""
still_living.py — Primer still hiperrealista del living (Torre Edmond · Depto A · Piso 10)

Etapa 1 (gratis):  captura el render del visor en el encuadre 3 = POSES["social"]
                   (living y comedor) y su mapa de profundidad, sin UI.
Etapa 2 (paga):    manda las dos imagenes a gemini-3-pro-image con el prompt del
                   living de web/stills/PROMPTS.md.

Uso:
    python herramientas/still_living.py --captura    # solo captura (no gasta nada)
    python herramientas/still_living.py --generar    # solo API (usa capturas ya hechas)
    python herramientas/still_living.py             # captura + generacion

Requiere GEMINI_API_KEY en el entorno (solo para --generar).
Interprete recomendado (trae Pillow, para validar las capturas):
    C:\\Users\\Administrator\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\python\\python.exe
"""

import argparse
import base64
import ctypes
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WEB = RAIZ / "web"
STILLS = WEB / "stills"
TEMPORAL = RAIZ / "temporal"

MODELO = "gemini-3-pro-image"
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"


def rutas(n):
    """Nombres de archivo por encuadre: still3_geo.png, still4_depth.png, ..."""
    return STILLS / ("still%d_geo.png" % n), STILLS / ("still%d_depth.png" % n)


# Navegadores candidatos para el screenshot headless
NAVEGADORES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


# ---------------------------------------------------------------- utilidades

def consola_utf8():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def log(msg):
    print(msg, flush=True)


def titulo(msg):
    log("")
    log("=" * 68)
    log(msg)
    log("=" * 68)


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def ram_libre_gb():
    """RAM fisica libre en GB (R5)."""
    try:
        m = MEMORYSTATUSEX()
        m.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPhys / (1024.0 ** 3)
    except Exception:
        return -1.0


def puerto_libre(inicial=8123):
    for p in range(inicial, inicial + 40):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", p)) != 0:
                return p
    raise RuntimeError("no encontre puerto libre entre %d y %d" % (inicial, inicial + 40))


class ServidorSilencioso(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def servir_web():
    """Sirve web/ en 127.0.0.1 y devuelve (servidor, puerto)."""
    puerto = puerto_libre()
    handler = partial(ServidorSilencioso, directory=str(WEB))
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, puerto


def buscar_navegador():
    for exe in NAVEGADORES:
        if exe and Path(exe).is_file():
            return Path(exe)
    for nombre in ("chrome.exe", "msedge.exe"):
        ruta = shutil.which(nombre)
        if ruta:
            return Path(ruta)
    return None


# ---------------------------------------------------------------- etapa 1

def detectar_mime(ruta):
    """El MIME real por magic bytes: en la boveda hay webp/jpeg con extension .png."""
    cab = ruta.read_bytes()[:16]
    if cab.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if cab[:4] == b"RIFF" and cab[8:12] == b"WEBP":
        return "image/webp"
    if cab[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    return "image/png"


def validar_captura(ruta):
    """Devuelve (ok, motivo). Detecta la pantalla de carga / canvas vacio."""
    if not ruta.is_file():
        return False, "no se genero el archivo"
    kb = ruta.stat().st_size / 1024.0
    if kb < 8:
        return False, "archivo casi vacio (%.1f KB)" % kb
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return True, "sin Pillow: no puedo validar contenido, solo tamano (%.0f KB)" % kb
    im = Image.open(ruta).convert("L")
    std = ImageStat.Stat(im).stddev[0]
    media = ImageStat.Stat(im).mean[0]
    # la pantalla "construyendo el sitio real" es un gris oscuro casi uniforme
    if std < 6.0:
        return False, "imagen casi uniforme (std=%.1f, media=%.0f): parece la pantalla de carga" % (std, media)
    return True, "%dx%d, media=%.0f, std=%.1f, %.0f KB" % (im.width, im.height, media, std, kb)


def capturar(exe, url, salida, ancho, alto, presupuesto_ms, perfil):
    cmd = [
        str(exe),
        "--headless=new",
        "--hide-scrollbars",
        "--mute-audio",
        "--disk-cache-size=1",
        "--disable-application-cache",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-background-timer-throttling",
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader",
        "--force-device-scale-factor=1",
        "--user-data-dir=%s" % perfil,
        "--window-size=%d,%d" % (ancho, alto),
        "--virtual-time-budget=%d" % presupuesto_ms,
        "--screenshot=%s" % salida,
        url,
    ]
    log("  $ %s --headless … --screenshot=%s" % (exe.name, salida.name))
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        cola = (r.stderr or "").strip().splitlines()[-4:]
        return False, "el navegador salio con codigo %d: %s" % (r.returncode, " | ".join(cola))
    return True, ""


def etapa_captura(args):
    titulo("ETAPA 1 — CAPTURA DEL VISOR (encuadre %d)" % args.still)

    libre = ram_libre_gb()
    if libre < 0:
        log("  [aviso] no pude leer la memoria libre; sigo con cuidado")
    else:
        log("  RAM libre: %.2f GB" % libre)
        if libre < 1.5:
            log("  [R5] menos de 1,5 GB libres: ABORTO. Cerrá lo que esté corriendo.")
            return False
        if libre < 2.0:
            log("  [R5] menos de 2,0 GB: voy en modo liviano (?ligero, sin skyline).")
            args.ligero = True

    exe = buscar_navegador()
    if not exe:
        log("  [error] no encontre Chrome ni Edge. Instalá uno o pasá la ruta.")
        return False
    log("  navegador: %s" % exe)

    STILLS.mkdir(parents=True, exist_ok=True)
    # perfil limpio en cada corrida: si no, Chrome sirve escena.js desde caché
    # y los cambios de pose no se reflejan
    perfil = TEMPORAL / "perfil-captura"
    shutil.rmtree(perfil, ignore_errors=True)
    perfil.mkdir(parents=True, exist_ok=True)

    srv, puerto = servir_web()
    log("  sirviendo web/ en http://127.0.0.1:%d" % puerto)
    base = "http://127.0.0.1:%d/?still=%d&captura=1" % (puerto, args.still)
    if args.ligero:
        base += "&ligero=1"

    geo_path, prof_path = rutas(args.still)
    resultados = {}
    try:
        for etiqueta, sufijo, destino in (
            ("geometria", "", geo_path),
            ("profundidad", "&depth=1", prof_path),
        ):
            titulo("capturando %s → %s" % (etiqueta, destino.name))
            if destino.exists():
                destino.unlink()
            ok = False
            motivo = ""
            for intento, presupuesto in enumerate(args.presupuestos, 1):
                log("  intento %d (presupuesto %d ms)" % (intento, presupuesto))
                lanzado, err = capturar(exe, base + sufijo, destino,
                                        args.ancho, args.alto, presupuesto, perfil)
                if not lanzado:
                    motivo = err
                    log("    [fallo] %s" % err)
                    continue
                ok, motivo = validar_captura(destino)
                log("    %s → %s" % ("OK" if ok else "RECHAZADA", motivo))
                if ok:
                    break
            resultados[etiqueta] = (ok, motivo)
    finally:
        srv.shutdown()

    titulo("RESULTADO DE LA CAPTURA")
    for k, (ok, motivo) in resultados.items():
        log("  %-12s %s  (%s)" % (k, "OK " if ok else "FALLA", motivo))

    if not all(ok for ok, _ in resultados.values()):
        log("")
        log("  Si sigue apareciendo la pantalla de carga, subí el presupuesto:")
        log("    python herramientas/still_living.py --captura --presupuestos 30000 45000")
        log("  Si el canvas sale negro, el WebGL headless no arranco: probá con Edge,")
        log("  o capturá a mano con el navegador abierto en ?still=%d&captura=1" % args.still)
        return False
    return True


# ---------------------------------------------------------------- etapas 2

def leer_prompt_living(n=3):
    """Extrae de PROMPTS.md el bloque de estilo y el prompt del encuadre n."""
    ruta = STILLS / "PROMPTS.md"
    texto = ruta.read_text(encoding="utf-8")

    def bloque(ancla):
        if ancla not in texto:
            raise SystemExit(
                "PROMPTS.md no contiene el ancla %r — revisá el encabezado." % ancla)
        i = texto.index(ancla)
        ini = texto.index("```", i) + 3
        if texto[ini:ini + 2] == "\r\n":
            ini += 2
        elif texto[ini:ini + 1] == "\n":
            ini += 1
        fin = texto.index("```", ini)
        return " ".join(texto[ini:fin].split())

    estilo = bloque("BLOQUE DE ESTILO")
    living = bloque("## %d —" % n)
    negativos = bloque("**Negativos" if "**Negativos" in texto else "**Negative")
    return living.replace("[STYLE]", estilo), negativos


def construir_instruccion(living, negativos, con_depth=True):
    if con_depth:
        refs = (
            "Reference images: both come from a real 3D model of this exact apartment "
            "(Torre Edmond, Departamento A, floor 10, Posadas, Argentina).\n"
            "IMAGE 1 = the exact camera framing and geometry: wall positions, openings, "
            "glazing extent, ceiling height, floor plane, terrace depth.\n"
            "IMAGE 2 = the depth map of that same frame (white = near, black = far).\n\n"
            "Render this precise scene as a photograph. The camera position, field of view, "
            "wall and opening layout and proportions must match IMAGE 1 exactly. Do not add, "
            "remove, widen or move any opening, wall or ceiling. Use IMAGE 2 only to resolve "
            "depth ordering and occlusion.\n\n"
        )
    else:
        refs = (
            "Reference image: the framing, the architecture and the camera position come from "
            "this project (Torre Edmond, Departamento A, floor 10, Posadas, Argentina) and are "
            "authoritative. Keep its composition, point of view and proportions.\n"
            "Follow the canonical materials and lighting below exactly; do NOT copy any material "
            "that contradicts them.\n\n"
        )
    return (
        refs
        + living + "\n\n"
        "Absolute constraints: no text of any kind, no letters, no numbers, no captions, "
        "no watermarks, no logos, no user interface, no people, no animal. "
        "Vertical lines perfectly vertical, no fisheye.\n\n"
        "Avoid: " + negativos
    )


# Luz canónica: golden hour por defecto (ESTILO_CANONICO.md §4)
LUZ = {
    "golden": (
        "LIGHTING — canonical golden hour. Low warm sun at 6 to 8 degrees elevation from the "
        "west (azimuth 255-262), grazing laterally across the room from the west side. The "
        "glazed facade faces NE, so the sun is NEVER head-on through the balcony: the facade "
        "stays in warm shade and receives raking light from the side. The sky over the river is "
        "warm dusk with NO visible sun disc."
    ),
    "neutral-day": (
        "LIGHTING OVERRIDE — bright diffuse neutral daylight, as in the developer renders. Soft "
        "overcast-bright sky, no hard shadows, no golden cast. Every material, colour and piece "
        "of furniture stays exactly as specified; only the light changes."
    ),
    "blue-hour": (
        "LIGHTING OVERRIDE — blue hour twilight. Deep blue sky, warm interior lights on, city "
        "lights across the river. Materials and palette unchanged."
    ),
    "night": (
        "LIGHTING OVERRIDE — night. Dark sky, warm interior lighting, illuminated city across "
        "the river. Materials and palette unchanged."
    ),
}


def extraer_imagen(resp):
    textos = []
    for cand in resp.get("candidates", []) or []:
        for parte in (cand.get("content", {}) or {}).get("parts", []) or []:
            inl = parte.get("inlineData") or parte.get("inline_data")
            if inl and inl.get("data"):
                mime = inl.get("mimeType") or inl.get("mime_type") or "image/png"
                return inl["data"], mime, textos
            if parte.get("text"):
                textos.append(parte["text"])
    return None, None, textos


def llamar_gemini(api_key, cuerpo, modelo, intentos=3):
    url = ENDPOINT.format(m=modelo)
    datos = json.dumps(cuerpo).encode("utf-8")
    ultimo = None
    for n in range(1, intentos + 1):
        req = urllib.request.Request(
            url,
            data=datos,
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            detalle = e.read().decode("utf-8", "replace")
            try:
                msg = json.loads(detalle).get("error", {}).get("message", detalle)
            except Exception:
                msg = detalle
            ultimo = "HTTP %d — %s" % (e.code, msg[:600])
            if e.code in (429, 500, 503) and n < intentos:
                espera = 4 * n
                log("  [%s] reintento en %ds" % (e.code, espera))
                time.sleep(espera)
                continue
            return None, ultimo
        except urllib.error.URLError as e:
            return None, "sin conexion: %s" % e.reason
    return None, ultimo


def siguiente_nombre(still=3):
    nombre = "still%d_v%%d.png" % still
    n = 1
    while (STILLS / (nombre % n)).exists():
        n += 1
    return STILLS / (nombre % n)


def etapa_generar(args):
    titulo("ETAPA 2 — GEMINI (%s) · llamada paga" % args.modelo)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        log("  [error] GEMINI_API_KEY vacia o ausente en el entorno.")
        return False
    log("  key: %d caracteres, empieza con %s…" % (len(api_key), api_key[:4]))

    geo = Path(args.ref) if args.ref else rutas(args.still)[0]
    con_depth = args.depth != "none"
    prof = Path(args.depth) if (args.depth and con_depth) else rutas(args.still)[1]
    if not con_depth:
        prof = None

    revisar = [geo] if prof is None else [geo, prof]
    for p in revisar:
        if not p.is_file():
            log("  [error] falta %s — corré primero --captura, o pasá --ref/--depth" % p.name)
            return False
        ok, motivo = validar_captura(p)
        log("  %-34s %s (%s)" % (p.name, "OK" if ok else "SOSPECHOSA", motivo))
        if not ok:
            log("  [aborta] no gasto una llamada con una referencia mala.")
            return False

    mime_geo = detectar_mime(geo)
    mime_prof = detectar_mime(prof) if prof is not None else None
    log("  mime real: %s%s" % (mime_geo, "" if prof is None else " / " + mime_prof))

    living, negativos = leer_prompt_living(args.still)
    instruccion = (construir_instruccion(living, negativos, prof is not None)
                   + "\n\n" + LUZ[args.luz])
    if prof is None:
        log("  [aviso] sin mapa de profundidad: la geometria depende solo de la referencia")
    log("  luz: %s" % args.luz)
    log("  prompt: %d caracteres (PROMPTS.md §%d + bloque de estilo + luz)"
        % (len(instruccion), args.still))

    b64_geo = base64.b64encode(geo.read_bytes()).decode("ascii")
    b64_prof = base64.b64encode(prof.read_bytes()).decode("ascii") if prof is not None else None

    partes = [
        {"text": instruccion},
        {"inlineData": {"mimeType": mime_geo, "data": b64_geo}},
    ]
    if b64_prof is not None:
        partes.append({"inlineData": {"mimeType": mime_prof, "data": b64_prof}})

    cuerpo = {
        "contents": [{
            "role": "user",
            "parts": partes,
        }],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
            "imageConfig": {"aspectRatio": args.aspecto, "imageSize": args.tam},
        },
    }

    log("  aspectRatio=%s  imageSize=%s" % (args.aspecto, args.tam))
    log("  enviando…")
    t0 = time.time()
    resp, err = llamar_gemini(api_key, cuerpo, args.modelo)
    log("  respuesta en %.1fs" % (time.time() - t0))
    if err:
        log("  [error] %s" % err)
        return False

    datos, mime, textos = extraer_imagen(resp)
    if textos:
        log("  texto devuelto: %s" % " ".join(textos)[:500])
    if not datos:
        log("  [error] la respuesta no trae imagen.")
        log("  bloqueo: %s" % json.dumps(resp.get("promptFeedback", {}), ensure_ascii=False)[:400])
        return False

    salida = siguiente_nombre(args.still)
    salida.write_bytes(base64.b64decode(datos))

    # proveniencia: prompt exacto + parametros
    refs_txt = "%s (%s)" % (geo.name, mime_geo)
    if prof is not None:
        refs_txt += " + %s (%s)" % (prof.name, mime_prof)
    (STILLS / (salida.stem + "_prompt.txt")).write_text(
        "modelo: %s\naspecto: %s\ntam: %s\nluz: %s\nprofundidad: %s\nreferencia: %s\n\n%s\n"
        % (args.modelo, args.aspecto, args.tam, args.luz,
           "si" if prof is not None else "no", refs_txt, instruccion),
        encoding="utf-8",
    )

    ok, motivo = validar_captura(salida)
    titulo("LISTO")
    log("  imagen: %s" % salida)
    log("  %s" % motivo)
    log("  prompt: %s" % (STILLS / (salida.stem + "_prompt.txt")).name)
    return True


# ---------------------------------------------------------------- main

def main():
    consola_utf8()
    ap = argparse.ArgumentParser(description="Still del living: captura del visor + gemini-3-pro-image")
    ap.add_argument("--captura", action="store_true", help="solo capturar (no gasta API)")
    ap.add_argument("--generar", action="store_true", help="solo generar (usa capturas existentes)")
    ap.add_argument("--ancho", type=int, default=1800)
    ap.add_argument("--alto", type=int, default=1200)
    ap.add_argument("--still", type=int, default=3, choices=[1, 2, 3, 4, 5, 6],
                    help="encuadre del visor y de PROMPTS.md: 1 ingreso, 2 cocina, 3 living, "
                         "4 balcon, 5 suite, 6 bano")
    ap.add_argument("--presupuestos", type=int, nargs="+", default=[15000, 30000],
                    help="ms de tiempo virtual por intento de captura")
    ap.add_argument("--ligero", action="store_true", help="omite Encarnacion (menos RAM, sin skyline)")
    ap.add_argument("--ref", help="imagen de geometria (si se pasa, no captura el visor)")
    ap.add_argument("--depth", help="mapa de profundidad (si se pasa, no captura el visor)")
    ap.add_argument("--modelo", default=MODELO)
    ap.add_argument("--luz", default="golden", choices=["golden", "neutral-day", "blue-hour", "night"],
                    help="luz de la escena; golden hour es el valor por defecto del proyecto")
    ap.add_argument("--aspecto", default="3:2")
    ap.add_argument("--tam", default="2K", choices=["1K", "2K", "4K"])
    args = ap.parse_args()

    if args.tam == "4K":
        ap.error("4K esta prohibido por R6 (maximo 2560 px de ancho).")

    solo_captura = args.captura and not args.generar
    solo_generar = args.generar and not args.captura

    ok = True
    if not solo_generar and not args.ref:
        ok = etapa_captura(args)
        if ok and solo_captura:
            g, p = rutas(args.still)
            log("")
            log("Captura lista: web/stills/%s  y  %s" % (g.name, p.name))
            log("y después:  python herramientas/still_living.py --generar --still %d" % args.still)
    if ok and not solo_captura:
        ok = etapa_generar(args)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
