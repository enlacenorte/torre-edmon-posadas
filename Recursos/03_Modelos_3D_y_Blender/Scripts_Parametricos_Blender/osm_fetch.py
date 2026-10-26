"""Descarga datos de OpenStreetMap via Overpass usando el TLS de Python.

Uso: python osm_fetch.py <archivo_query.txt> <salida.json>
"""
import json
import sys
import urllib.parse
import urllib.request

ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]


def fetch(query, timeout=240):
    data = urllib.parse.urlencode({"data": query}).encode()
    last = None
    for url in ENDPOINTS:
        req = urllib.request.Request(
            url, data=data, headers={"User-Agent": "TorreEdmon/1.0 (estudio de sitio)"}
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except Exception as e:  # intenta el siguiente espejo
            last = e
            print("   fallo", url, "->", type(e).__name__, e)
    raise last


def main(qpath, outpath):
    q = open(qpath, encoding="utf-8-sig").read().lstrip("\ufeff").strip()
    print("consultando:", qpath)
    j = fetch(q)
    els = j.get("elements", [])
    print("   elementos:", len(els))
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(j, f, ensure_ascii=False)
    import os

    print("   guardado: %s (%.0f KB)" % (outpath, os.path.getsize(outpath) / 1024))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
