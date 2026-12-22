"""Genera animatic Tier 0 ($0.00) de 60 s en 16:9 y 9:16 con música,
línea de tiempo interactiva visual y marcadores de cambio de escena."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont

OUT = r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\animatic_v140"
MUSIC = r"F:\Musica\Diego\80´s\Dire Straits - Walk Of Life.mp3"
os.makedirs(OUT, exist_ok=True)

ESCENAS = [
    (0, 5,   "INTRO",             "POSADAS · COSTANERA",               "Fachada nocturna iluminada · Título limpio (canon V135)"),
    (5, 12,  "E1 · EXTERIOR",     "Ybyrá Pytá + Jardín Vertical",      "Árbol iluminado ascendente · Medianera frontal verde"),
    (12, 19, "E2 · HALL PB",      "Acceso al Hall de Entrada",         "Puerta corrediza · Cuadro moderno con luz · Ascensor A (Este)"),
    (19, 25, "E3 · ASCENSOR",     "Cabina de Madera + Display LED",    "Ascenso cálido · Apertura hacia palier de planta tipo"),
    (25, 36, "E4 · SOCIAL/COCINA","Living, Comedor y Cocina Lineal",   "Mobiliario de lujo · Cortinas al viento · Barra 0,74 m"),
    (36, 46, "E5 · BALCÓN",       "Parrilla Encendida + Mesa Servida", "Puerta corrediza abierta · Leños, vino, copas y cena lista"),
    (46, 53, "E6 · COSTANERA",    "Sillones + Vista a la Costanera",   "Paneo al otro extremo · Tráfico y peatones abajo"),
    (53, 60, "OUTRO",             "Skyline de Encarnación Iluminado",  "Cierre sobre el río Paraná · Fade-out musical"),
]

def fuente(sz, bold=False):
    rutas = [
        r"C:\Windows\Fonts\georgia.ttf" if not bold else r"C:\Windows\Fonts\georgiab.ttf",
        r"C:\Windows\Fonts\arial.ttf" if not bold else r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for r in rutas:
        if os.path.exists(r):
            return ImageFont.truetype(r, sz)
    return ImageFont.load_default()

def dibujar_slate(w, h, idx):
    t0, t1, tag, titulo, desc = ESCENAS[idx]
    img = Image.new("RGB", (w, h), (14, 17, 22))
    d = ImageDraw.Draw(img)
    # Fondo degradado nocturno sutil cálido
    for y in range(h):
        k = y / h
        r = int(12 + 18 * (1 - abs(k - 0.45)))
        g = int(15 + 14 * (1 - abs(k - 0.45)))
        b = int(20 + 10 * k)
        d.line([(0, y), (w, y)], fill=(r, g, b))
    # Marco arquitectónico
    pad = int(min(w, h) * 0.05)
    d.rectangle([pad, pad, w - pad, h - pad], outline=(201, 166, 107), width=2)
    f_tag = fuente(int(min(w, h) * 0.032), True)
    f_tit = fuente(int(min(w, h) * 0.068), True)
    f_dsc = fuente(int(min(w, h) * 0.032), False)
    f_tc  = fuente(int(min(w, h) * 0.028), True)

    d.text((pad + 28, pad + 24), f"TORRE EDMON  ·  ANIMATIC 60s  ·  {tag}", fill=(201, 166, 107), font=f_tag)
    d.text((w - pad - 210, pad + 24), f"00:{t0:02d} – 00:{t1:02d}", fill=(255, 212, 138), font=f_tc)
    # Título centrado
    tw = d.textlength(titulo, font=f_tit)
    d.text(((w - tw) / 2, h * 0.39), titulo, fill=(242, 238, 229), font=f_tit)
    dw = d.textlength(desc, font=f_dsc)
    d.text(((w - dw) / 2, h * 0.51), desc, fill=(182, 192, 204), font=f_dsc)

    # Línea de tiempo visual inferior con los 8 segmentos
    bx0, bx1 = pad + 28, w - pad - 28
    by0, by1 = int(h * 0.80), int(h * 0.84)
    total = 60.0
    for i, (s0, s1, stag, _, _) in enumerate(ESCENAS):
        x0 = bx0 + (bx1 - bx0) * (s0 / total)
        x1 = bx0 + (bx1 - bx0) * (s1 / total)
        col = (232, 179, 82) if i == idx else ((78, 86, 98) if i < idx else (40, 46, 56))
        d.rectangle([x0 + 2, by0, x1 - 2, by1], fill=col)
        d.text((x0 + 6, by1 + 8), f"{s0:02d}s", fill=(160, 170, 182), font=fuente(int(min(w, h) * 0.020)))
    return img

def construir(nombre, w, h):
    lista = os.path.join(OUT, f"list_{nombre}.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for i, (t0, t1, *_rest) in enumerate(ESCENAS):
            p = os.path.join(OUT, f"slate_{nombre}_{i}.png")
            dibujar_slate(w, h, i).save(p)
            dur = t1 - t0
            f.write(f"file '{p.replace(chr(92), '/')}'\nduration {dur}\n")
        f.write(f"file '{os.path.join(OUT, f'slate_{nombre}_{len(ESCENAS)-1}.png').replace(chr(92), '/')}'\n")
    out_mp4 = os.path.join(OUT, f"torre_edmon_animatic_{nombre}.mp4")
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", lista,
        "-i", MUSIC,
        "-t", "60",
        "-vf", f"scale={w}:{h},format=yuv420p",
        "-af", "afade=t=out:st=57:d=3",
        "-c:v", "libx264", "-preset", "veryfast", "-r", "24", "-crf", "24",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print("OK", out_mp4, os.path.getsize(out_mp4))

if __name__ == "__main__":
    construir("16x9", 1280, 720)
    construir("9x16", 720, 1280)
