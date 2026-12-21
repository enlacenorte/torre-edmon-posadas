import json, urllib.request, urllib.parse, time
def nom(q, **kw):
    p = {"q": q, "format": "jsonv2", "limit": 6, "addressdetails": 0, **kw}
    r = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(p), headers={"User-Agent": "torre-edmon-audit/1.0 (enlacenorte)"})
    return json.load(urllib.request.urlopen(r, timeout=30))
vb = "-56.0,-27.30,-55.85,-27.42"  # viewbox Posadas costanera (lon1,lat1,lon2,lat2)
for q in ["Legislatura Posadas Misiones", "Cámara de Representantes de Misiones Posadas", "Anfiteatro Posadas costanera", "Anfiteatro Mateo Booz Posadas", "Puente San Roque González de Santa Cruz"]:
    try:
        for r in nom(q, viewbox=vb, bounded=0):
            print(q, "->", r["lat"], r["lon"], r["display_name"][:90], "|", r.get("category"), r.get("type"))
    except Exception as e:
        print(q, "ERR", e)
    time.sleep(1.2)
