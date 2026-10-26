"""Renderiza los trazos de un PDF CAD y superpone sus textos en rojo.
Uso: python pdf_annotate.py <in.pdf> <out.png> [ancho] [escala_texto]
"""
import re, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

sys.path.insert(0, r"D:\Proyecto Deepseek Torre Edmon\herramientas")
from pdf_paths import paths as extract_paths, streams as pdf_streams

NUM = rb"[-+]?\d*\.?\d+"


def text_items(streams):
    items = []
    for c in streams:
        if b"Tj" not in c and b"TJ" not in c:
            continue
        x = y = lx = ly = 0.0
        buf = []
        for t in re.finditer(rb"<[0-9A-Fa-f]+>|" + NUM + rb"|Tm|Td|TD|Tj|TJ", c):
            s = t.group(0)
            if s.startswith(b"<"):
                b = bytes.fromhex(s[1:-1].decode())
                txt = ""
                for i in range(0, len(b) - 1, 2):
                    code = (b[i] << 8) | b[i + 1]
                    v = code + 0x1D
                    if 32 <= v < 127:
                        txt += chr(v)
                    elif v in (9, 10, 13):
                        txt += " "
                if txt.strip():
                    items.append((x, y, txt.strip()))
                buf = []
            elif s == b"Tm":
                nums = buf[-6:]
                if len(nums) >= 6:
                    x, y = float(nums[4]), float(nums[5])
                    lx, ly = x, y
                buf = []
            elif s in (b"Td", b"TD"):
                nums = buf[-2:]
                if len(nums) >= 2:
                    x, y = lx + float(nums[0]), ly + float(nums[1])
                    lx, ly = x, y
                buf = []
            elif re.fullmatch(NUM, s):
                buf.append(s)
    return items


def load_font(size):
    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def main(src, out, width=3000, fscale=1.0):
    data = open(src, "rb").read()
    st = pdf_streams(data)
    allsegs = []
    for c in st:
        allsegs.extend(extract_paths(c))
    its = text_items(st)

    pts = [p for s in allsegs for p in s] + [(x, y) for x, y, _ in its]
    xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
    x0, x1 = np.percentile(xs, 0.02), np.percentile(xs, 99.98)
    y0, y1 = np.percentile(ys, 0.02), np.percentile(ys, 99.98)
    sc = width / (x1 - x0)
    W = int(width); H = min(20000, max(2, int((y1 - y0) * sc)))
    img = Image.new("RGB", (W, H), (8, 8, 12))
    dr = ImageDraw.Draw(img)
    for s in allsegs:
        dr.line([((p[0] - x0) * sc, (y1 - p[1]) * sc) for p in s], fill=(150, 150, 165), width=1)
    font = load_font(max(10, int(20 * fscale)))
    for x, y, t in its:
        px, py = (x - x0) * sc, (y1 - y) * sc
        dr.text((px, py), t, fill=(255, 190, 60), font=font)
    img.save(out)
    print("trazos:", len(allsegs), "| textos:", len(its), "| img %dx%d" % (W, H))
    print("guardado", out)
    for x, y, t in sorted(its, key=lambda r: (-r[1], r[0])):
        print("   (%8.1f,%8.1f) -> px(%6.0f,%6.0f)  %s" % (x, y, (x - x0) * sc, (y1 - y) * sc, t))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2],
         int(sys.argv[3]) if len(sys.argv) > 3 else 3000,
         float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
