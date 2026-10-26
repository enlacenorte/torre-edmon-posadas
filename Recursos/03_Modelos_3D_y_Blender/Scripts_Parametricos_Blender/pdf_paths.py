"""Mini-render de los trazos vectoriales de un PDF de AutoCAD (paths m/l/c/re + paint).
No interpreta texto: sirve para ver la composicion grafica de la lamina.
Uso: python pdf_paths.py <in.pdf> <out.png> [ancho]
"""
import re, sys, zlib
import numpy as np
from PIL import Image, ImageDraw

TOKEN = re.compile(rb"([-\d.]+)|([A-Za-z*'\"]+)")


def streams(data):
    res = []
    for m in re.finditer(rb"(\d+)\s+0\s+obj(.*?)endobj", data, re.S):
        body = m.group(2)
        sm = re.search(rb"stream\r?\n(.*?)\r?\nendstream", body, re.S)
        if not sm:
            continue
        raw = sm.group(1)
        if b"FlateDecode" in body[: sm.start()]:
            try:
                raw = zlib.decompress(raw)
            except Exception:
                continue
        if b" m" in raw or b" l" in raw:
            res.append(raw)
    return res


def bezier(p0, p1, p2, p3, n=8):
    pts = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


PAINT = {b"S", b"s", b"f", b"F", b"f*", b"B", b"b", b"B*", b"b*", b"n"}


def paths(content):
    segs = []
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    sub = []
    stack = []
    num = []

    for m in TOKEN.finditer(content):
        n, op = m.groups()
        if n is not None:
            try:
                num.append(float(n))
            except ValueError:
                pass
            continue
        tok = op
        try:
            if tok == b"m" and len(num) >= 2:
                if len(sub) > 1:
                    segs.append(sub)
                cur = (num[-2], num[-1])
                start = cur
                sub = [cur]
            elif tok == b"l" and len(num) >= 2:
                p = (num[-2], num[-1])
                sub.append(p)
                cur = p
            elif tok == b"c" and len(num) >= 6:
                p1 = (num[-6], num[-5]); p2 = (num[-4], num[-3]); p3 = (num[-2], num[-1])
                sub.extend(bezier(cur, p1, p2, p3))
                cur = p3
            elif tok == b"v" and len(num) >= 4:
                p2 = (num[-4], num[-3]); p3 = (num[-2], num[-1])
                sub.extend(bezier(cur, cur, p2, p3, 6)); cur = p3
            elif tok == b"y" and len(num) >= 4:
                p1 = (num[-4], num[-3]); p3 = (num[-2], num[-1])
                sub.extend(bezier(cur, p1, p3, p3, 6)); cur = p3
            elif tok == b"h":
                if sub:
                    sub.append(start)
                    cur = start
            elif tok == b"re" and len(num) >= 4:
                x, y, w, hgt = num[-4:]
                if len(sub) > 1:
                    segs.append(sub)
                sub = [(x, y), (x + w, y), (x + w, y + hgt), (x, y + hgt), (x, y)]
            elif tok in PAINT:
                if len(sub) > 1:
                    segs.append(sub)
                sub = []
            elif tok == b"q":
                stack.append((cur, start))
            elif tok == b"Q":
                if stack:
                    cur, start = stack.pop()
        except Exception:
            pass
        num = []

    if len(sub) > 1:
        segs.append(sub)
    return segs


def main(src, out, width=2600):
    data = open(src, "rb").read()
    allsegs = []
    for c in streams(data):
        allsegs.extend(paths(c))

    pts = [p for s in allsegs for p in s]
    if not pts:
        print("sin trazos")
        return
    xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
    x0, x1 = np.percentile(xs, 0.05), np.percentile(xs, 99.95)
    y0, y1 = np.percentile(ys, 0.05), np.percentile(ys, 99.95)
    sc = width / (x1 - x0)
    W = int(width); H = max(2, int((y1 - y0) * sc))
    H = min(H, 20000)
    img = Image.new("RGB", (W, H), (8, 8, 12))
    dr = ImageDraw.Draw(img)
    print("trazos:", len(allsegs), "| bbox %.0f..%.0f , %.0f..%.0f | img %dx%d" % (x0, x1, y0, y1, W, H))
    for s in allsegs:
        pp = [((p[0] - x0) * sc, (y1 - p[1]) * sc) for p in s]
        dr.line(pp, fill=(205, 205, 215), width=1)
    img.save(out)
    print("guardado", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2600)
