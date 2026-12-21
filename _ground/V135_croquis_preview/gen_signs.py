"""gen_signs.py - genera los carteles de cocheras/portones (PNG) que el constructor V135 incrusta en el GLB."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"C:\Proyecto Antigravity Edmon\visor_maestro_edmon\assets_src\signs")
OUT.mkdir(parents=True, exist_ok=True)
FB = r"C:\Windows\Fonts\arialbd.ttf"
FR = r"C:\Windows\Fonts\arial.ttf"
W, H = 512, 192


def font(sz, bold=True):
    return ImageFont.truetype(FB if bold else FR, sz)


def base(bg, fg, border=True, size=(W, H)):
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle([6, 6, size[0] - 7, size[1] - 7], outline=fg, width=6)
    return im, d


def center(d, text, y, f, fill, w=W):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


def arrow(d, x, y, w, h, direction, fill):
    if direction == "R":
        d.polygon([(x, y + h * 0.3), (x + w * 0.6, y + h * 0.3), (x + w * 0.6, y), (x + w, y + h / 2), (x + w * 0.6, y + h), (x + w * 0.6, y + h * 0.7), (x, y + h * 0.7)], fill=fill)
    else:
        d.polygon([(x + w, y + h * 0.3), (x + w * 0.4, y + h * 0.3), (x + w * 0.4, y), (x, y + h / 2), (x + w * 0.4, y + h), (x + w * 0.4, y + h * 0.7), (x + w, y + h * 0.7)], fill=fill)


def save(im, name):
    im.save(OUT / f"{name}.png")


# SALIDA ->  /  <- SALIDA
for nm, dr in (("salida_der", "R"), ("salida_izq", "L")):
    im, d = base((18, 130, 70), "white")
    center(d, "SALIDA", 22, font(78), "white")
    arrow(d, 150, 118, 210, 56, dr, "white")
    save(im, nm)
# HALL / ASCENSORES
for nm, dr in (("hall_der", "R"), ("hall_izq", "L")):
    im, d = base((20, 78, 160), "white")
    center(d, "HALL · ASCENSORES", 18, font(50), "white")
    d.rectangle([60, 92, 112, 168], outline="white", width=5); d.line([86, 92, 86, 168], fill="white", width=4)
    arrow(d, 150, 100, 280, 60, dr, "white")
    save(im, nm)
# ENTRADA / INGRESO-EGRESO
im, d = base((20, 78, 160), "white"); center(d, "ENTRADA", 50, font(92), "white"); save(im, "entrada")
im, d = base((30, 30, 34), "#F2C230")
center(d, "INGRESO · EGRESO", 20, font(58), "#F2C230")
center(d, "Portón reja · ceda el paso", 112, font(40, False), "white")
save(im, "ingreso_egreso")
# EV
im, d = base((250, 250, 250), (25, 160, 90), size=(W, 256))
d.rectangle([0, 0, W, 92], fill=(25, 160, 90))
center(d, "ESTACIONAMIENTO EV", 14, font(52), "white")
center(d, "CARGA ELÉCTRICA", 150, font(56), (25, 120, 70))
d.polygon([(256, 96), (226, 150), (250, 150), (236, 200), (290, 134), (264, 134), (282, 96)], fill=(240, 190, 20))
d.rectangle([6, 6, W - 7, 249], outline=(25, 160, 90), width=6)
save(im, "ev")
# MATAFUEGO
im, d = base((200, 30, 36), "white")
center(d, "MATAFUEGO", 26, font(70), "white")
center(d, "ABC · 5 kg", 118, font(48, False), "white")
save(im, "matafuego")
# BALDES
im, d = base((200, 30, 36), "white")
center(d, "BALDES DE ARENA", 22, font(60), "white")
center(d, "INCENDIO", 100, font(66), "white")
save(im, "balde")
# NIVELES
for nm, t1, t2 in (("nivel_ss", "SUBSUELO", "-2,80 · 22 cocheras"), ("nivel_pb", "PLANTA BAJA", "±0,00 · 17 cocheras"), ("nivel_ep", "ENTREPISO", "+2,80 · 16 cocheras · GYM")):
    im, d = base((35, 38, 44), "#F2C230")
    center(d, t1, 18, font(70), "#F2C230")
    center(d, t2, 112, font(44, False), "white")
    save(im, nm)
print("signs:", sorted(p.name for p in OUT.glob("*.png")))
