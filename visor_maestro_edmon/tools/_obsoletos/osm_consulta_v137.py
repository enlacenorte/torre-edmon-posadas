import json, urllib.request, urllib.parse, sys
def q(ql):
    data = urllib.parse.urlencode({"data": ql}).encode()
    for url in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data, headers={"User-Agent": "torre-edmon-audit/1.0"}), timeout=60))
        except Exception as e:
            err = e
    raise err
lat, lon = -27.35351, -55.8940528
ql = f"""[out:json][timeout:50];
(
 nwr(around:2500,{lat},{lon})["name"~"nfiteatro|Legislatura|C[aá]mara de Representantes|Puente San Roque|Roque Gonz[aá]lez",i];
 nwr(around:2500,{lat},{lon})["amenity"="theatre"];
 nwr(around:2500,{lat},{lon})["leisure"~"stadium|pitch"]["name"~"nfi",i];
);
out center tags;"""
r = q(ql)
for e in r["elements"]:
    c = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
    t = e.get("tags", {})
    print(e["type"], e["id"], round(c["lat"], 6), round(c["lon"], 6), t.get("name"), "|", t.get("amenity") or t.get("leisure") or t.get("building") or t.get("highway") or "")
