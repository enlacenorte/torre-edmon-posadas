import json, urllib.request, urllib.parse, time
H = {"User-Agent": "torre-edmon-audit/1.0 (enlacenorte)"}
def nom(q):
    p = {"q": q, "format": "jsonv2", "limit": 5}
    return json.load(urllib.request.urlopen(urllib.request.Request("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(p), headers=H), timeout=30))
for q in ["Anfiteatro Posadas Misiones", "Anfiteatro Costanera Posadas", "Anfiteatro Posadas", "Escalinata Legislatura Posadas", "Legislatura de Misiones"]:
    try:
        for r in nom(q): print(q, "->", r["lat"], r["lon"], r["display_name"][:100], "|", r.get("type"))
    except Exception as e: print(q, "ERR", e)
    time.sleep(1.2)
def op(ql):
    d = urllib.parse.urlencode({"data": ql}).encode()
    for u in ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter"):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, d, headers=H), timeout=40))
        except Exception as e: print("overpass", u, e)
lat, lon = -27.35351, -55.8940528
for nombre, ql in [("theatre/amphi", f'[out:json][timeout:30];(nwr(around:1500,{lat},{lon})["amenity"="theatre"];nwr(around:1500,{lat},{lon})["theatre:type"];nwr(around:1500,{lat},{lon})["tourism"="attraction"];);out center tags 40;'),
                   ("gobierno", f'[out:json][timeout:30];nwr(around:800,{lat},{lon})["office"="government"];out center tags 20;')]:
    r = op(ql)
    print("==", nombre)
    for e in (r or {}).get("elements", []):
        c = e.get("center") or e; t = e.get("tags", {})
        print(e["type"], e["id"], round(c["lat"], 6), round(c["lon"], 6), t.get("name"), t.get("amenity") or t.get("tourism") or t.get("office"))
