"""Extractor de texto para plots de AutoCAD en PDF.
Prueba varios desplazamientos de codificación y elige el que produce más texto legible.
Uso: python pdf_text.py <archivo.pdf> [...]
"""
import re, sys, zlib

CAND_OFFSETS = [0x1D, 0x00, 0x1D - 0x100, 0x20, 0x1F]


def objects(data):
    out = {}
    for m in re.finditer(rb"(\d+)\s+0\s+obj(.*?)endobj", data, re.S):
        out[int(m.group(1))] = m.group(2)
    return out


def streams(data):
    res = []
    for num, body in objects(data).items():
        sm = re.search(rb"stream\r?\n(.*?)\r?\nendstream", body, re.S)
        if not sm:
            continue
        raw = sm.group(1)
        head = body[: sm.start()]
        if b"FlateDecode" in head:
            try:
                raw = zlib.decompress(raw)
            except Exception:
                try:
                    raw = zlib.decompressobj().decompress(raw)
                except Exception:
                    continue
        res.append((num, raw))
    return res


def score(text):
    if not text:
        return -1
    ok = sum(1 for ch in text if ch.isalnum() or ch in " .,:;/-()")
    return ok / len(text) * len(text) ** 0.5


def decode_codes(pairs, offset):
    out = []
    for code in pairs:
        c = code + offset
        out.append(chr(c) if 32 <= c < 127 else (" " if c in (9, 10, 13) else ""))
    return "".join(out)


def extract(path):
    data = open(path, "rb").read()
    items = []  # (x, y, hexpairs)
    for num, dec in streams(data):
        for m in re.finditer(
            rb"([-\d.]+) ([-\d.]+) Tm\s*\n?(?:[^<]*?)<([0-9A-Fa-f]+)>\s*Tj", dec
        ):
            x, y, h = m.groups()
            b = bytes.fromhex(h.decode())
            pairs = [(b[i] << 8) | b[i + 1] for i in range(0, len(b) - 1, 2)]
            items.append((float(x), float(y), pairs))
        # strings literales (alfanuméricos simples)
        for m in re.finditer(rb"\(([^()\\]{2,200})\)\s*Tj", dec):
            s = m.group(1)
            items.append((0.0, 0.0, None))
    if not items:
        return None, []
    # elegir offset global
    best, best_off = None, 0
    for off in CAND_OFFSETS:
        txt = " ".join(decode_codes(p, off) for _, _, p in items if p)
        s = score(txt)
        if best is None or s > best:
            best, best_off = s, off
    rows = [(x, y, decode_codes(p, best_off)) for x, y, p in items if p]
    return best_off, rows


if __name__ == "__main__":
    for path in sys.argv[1:]:
        print("=" * 90)
        print(path)
        off, rows = extract(path)
        print("offset 0x%02X | items %d" % (off or 0, len(rows)))
        rows.sort(key=lambda r: (-r[1], r[0]))
        for x, y, t in rows:
            t = t.strip()
            if t:
                print("   (%8.1f,%8.1f)  %s" % (x, y, t))
