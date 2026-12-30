"""Deriva los módulos de estacionamiento (bays) de cada nivel a partir de las líneas pintadas M_ParkingLine del modelo."""
import json, collections
o = json.load(open(r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa\lineas_estac.json"))
res = {}
for lv, rects in o.items():
    cajas = {}
    for x0, x1, y0, y1, z in rects:
        k = (x0, x1, y0, y1)
        # agrupar por caja (fusiona caras): usar bbox
        cajas.setdefault(k, 0); cajas[k] += 1
    # fusionar tapas/cantos: nos quedamos con rectángulos con ambos lados > 0 (tapa) y dimensión mínima ~0.08
    stripes = []
    for (x0, x1, y0, y1) in cajas:
        w, h = x1 - x0, y1 - y0
        if w > 0.02 and h > 0.02 and min(w, h) < 0.15 and max(w, h) > 1.0: stripes.append((x0, x1, y0, y1))
    V = [s for s in stripes if (s[3] - s[2]) > (s[1] - s[0])]   # largas en Y
    H = [s for s in stripes if (s[1] - s[0]) >= (s[3] - s[2])]  # largas en X
    bays = []
    def agrupar(lst, clave_rango, pos_idx):
        g = collections.defaultdict(list)
        for s in lst:
            g[tuple(round(v, 1) for v in clave_rango(s))].append(s)
        return g
    # V: mismas extensiones en Y -> bays entre stripes consecutivas en X
    for rango, ss in agrupar(V, lambda s: (s[2], s[3]), 0).items():
        ss = sorted(ss, key=lambda s: s[0])
        for a, b in zip(ss, ss[1:]):
            ancho = b[0] - a[1]
            if 2.0 <= ancho <= 3.3:
                bays.append({"cx": round((a[1] + b[0]) / 2, 3), "cy": round((a[2] + a[3]) / 2, 3), "w": round(ancho, 2), "l": round(a[3] - a[2], 2), "eje": "Y"})
    for rango, ss in agrupar(H, lambda s: (s[0], s[1]), 0).items():
        ss = sorted(ss, key=lambda s: s[2])
        for a, b in zip(ss, ss[1:]):
            ancho = b[2] - a[3]
            if 2.0 <= ancho <= 3.3:
                bays.append({"cx": round((a[0] + a[1]) / 2, 3), "cy": round((a[3] + b[2]) / 2, 3), "w": round(ancho, 2), "l": round(a[1] - a[0], 2), "eje": "X"})
    res[lv] = bays
    print(lv, "rayas", len(stripes), "bays", len(bays))
json.dump(res, open(r"c:\Proyecto Antigravity Edmon\visor_maestro_edmon\capturas_qa\bays_v145.json", "w"), indent=1)
for lv, b in res.items():
    print(lv, [(x["eje"], x["cx"], x["cy"], x["w"], x["l"]) for x in b][:12])
