"""Calcula areas de los subpoligonos cerrados de un PDF CAD y las ordena.
Sirve para identificar a que region corresponde cada superficie rotulada.
Uso: python pdf_areas.py <in.pdf>
"""
import re, sys, zlib

NUM = r"[-+]?\d*\.?\d+"


def streams(data):
    out = []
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
        if b" m" in raw:
            out.append(raw)
    return out


def bez(p0, p1, p2, p3, n=6):
    pts = []
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        pts.append((
            mt**3*p0[0] + 3*mt**2*t*p1[0] + 3*mt*t**2*p2[0] + t**3*p3[0],
            mt**3*p0[1] + 3*mt**2*t*p1[1] + 3*mt*t**2*p2[1] + t**3*p3[1],
        ))
    return pts


def polygons(content):
    polys = []
    cur = (0.0, 0.0); start = (0.0, 0.0); sub = []
    num = []
    for m in re.finditer(rb"<[0-9A-Fa-f]+>|" + NUM.encode() + rb"|m|l|c|v|y|h|re|S|s|f|F|f\*|B|b|B\*|b\*|n", content):
        s = m.group(0)
        if re.fullmatch(NUM.encode(), s):
            num.append(float(s))
            continue
        if s == b"m" and len(num) >= 2:
            if len(sub) >= 3:
                polys.append(sub)
            cur = (num[-2], num[-1]); start = cur; sub = [cur]
        elif s == b"l" and len(num) >= 2:
            cur = (num[-2], num[-1]); sub.append(cur)
        elif s == b"c" and len(num) >= 6:
            p1 = (num[-6], num[-5]); p2 = (num[-4], num[-3]); p3 = (num[-2], num[-1])
            sub.extend(bez(cur, p1, p2, p3)); cur = p3
        elif s == b"h":
            if len(sub) >= 3:
                sub.append(start)
        elif s == b"re" and len(num) >= 4:
            x, y, w, h = num[-4:]
            if len(sub) >= 3:
                polys.append(sub)
            sub = [(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]
        elif s in (b"S", b"s", b"f", b"F", b"f*", b"B", b"b", b"B*", b"b*", b"n"):
            if len(sub) >= 3:
                polys.append(sub)
            sub = []
        num = []
    if len(sub) >= 3:
        polys.append(sub)
    return polys


def area(p):
    a = 0.0
    for i in range(len(p) - 1):
        a += p[i][0] * p[i+1][1] - p[i+1][0] * p[i][1]
    return abs(a) / 2.0


def main(path):
    data = open(path, "rb").read()
    allp = []
    for c in streams(data):
        allp.extend(polygons(c))
    areas = sorted(((area(p), p) for p in allp), reverse=True)
    print(path)
    print("poligonos:", len(areas))
    for i, (a, p) in enumerate(areas[:25]):
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        print("  #%-2d area=%12.1f  pts=%-4d bbox x %7.0f..%7.0f y %7.0f..%7.0f" % (
            i, a, len(p), min(xs), max(xs), min(ys), max(ys)))
    if len(areas) > 1:
        print("  ratios vs #0:", ["%.4f" % (a/areas[0][0]) for a, _ in areas[1:8]])


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
