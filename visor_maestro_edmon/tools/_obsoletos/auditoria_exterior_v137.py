"""Auditoria de posicion del entorno exterior (V137): OSM real vs modelo del visor, con 3 puntos de control.
 P1 = lote/torre · P2 = centro del escenario del anfiteatro · P3 = escalinata/acceso de la Legislatura (Camara de Representantes).
Salida: canon/auditoria_exterior_v137.json + resumen por consola."""
import json, math, struct, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / "visor_maestro_edmon"
OSM = json.loads((ROOT / "_ground/relevamiento_v100/osm_topografia_450m.json").read_text(encoding="utf-8"))
LAT0, LON0 = -27.35351, -55.8940528
M_LAT, M_LON = 110809.1068, 98942.6354
AZ = math.radians(6.85)
ANC = json.loads((M / "canon/osm_anchor_v130.json").read_text())
DX, DY = ANC["dx_anchor_m"], ANC["dy_anchor_m"]

def ll2xy(lat, lon):               # misma transformacion que 140_construir_maestro_v135.py
    dE, dN = (lon - LON0) * M_LON, (lat - LAT0) * M_LAT
    return 14.455 + dE * math.cos(AZ) - dN * math.sin(AZ) + DX, 8.65 + dE * math.sin(AZ) + dN * math.cos(AZ) + DY
def xy2ll(x, y):
    u, v = x - 14.455 - DX, y - 8.65 - DY
    dE = u * math.cos(AZ) + v * math.sin(AZ); dN = -u * math.sin(AZ) + v * math.cos(AZ)
    return LAT0 + dN / M_LAT, LON0 + dE / M_LON
def en(lat, lon): return (lon - LON0) * M_LON, (lat - LAT0) * M_LAT
def brg(a, b): return (math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) + 360) % 360

# ---------------- puntos de control reales (OSM) ----------------
ks = OSM["key_structures"]
def centro(k):
    p = ks[k]["points"]; return sum(q["lat"] for q in p) / len(p), sum(q["lon"] for q in p) / len(p)
anc = {a["id"]: (a["lat"], a["lon"]) for a in OSM["verified_anchors"]}
P = {"P1_lote_torre": anc["torre_edmon_solar_canon"], "P2_escenario_anfiteatro": centro("anfiteatro_escenario_alarcon"), "P3_legislatura_palacio": centro("legislatura_palacio_1948")}
# escalinata de acceso de la Legislatura: borde del poligono mas cercano a la calle (Roque Gonzalez, lado Este) -> punto medio del lado que mira a la torre/calle
pl = ks["legislatura_palacio_1948"]["points"]
print("poligono legislatura:", len(pl), "puntos")
cx, cy = zip(*[en(q["lat"], q["lon"]) for q in pl])
ctr = (sum(cx) / len(cx), sum(cy) / len(cy))
# lado cuyo punto medio queda mas al Norte (hacia la torre y la costanera, frente civico)
lados = []
for i in range(len(pl) - 1):
    a, b = (cx[i], cy[i]), (cx[i + 1], cy[i + 1]); mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    lados.append((math.hypot(b[0] - a[0], b[1] - a[1]), mid, i))
lados = [l for l in lados if l[0] > 12]
frente = max(lados, key=lambda l: l[1][1])      # lado largo mas septentrional
mid_ll = (LAT0 + frente[1][1] / M_LAT, LON0 + frente[1][0] / M_LON)
P["P3b_escalinata_legislatura_(frente_norte_estimado)"] = mid_ll

# ---------------- posiciones en el modelo (GLB del entorno) ----------------
def cargar(glb):
    b = Path(glb).read_bytes(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); binb = b[20 + n + 8:]
    mats = [m["name"] for m in j["materials"]]; out = {}
    for p in j["meshes"][0]["primitives"]:
        a = j["accessors"][p["attributes"]["POSITION"]]; bv = j["bufferViews"][a["bufferView"]]
        pos = np.frombuffer(binb, np.float32, a["count"] * 3, bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3)
        out.setdefault(mats[p["material"]], []).append(np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1))
    return {k: np.concatenate(v) for k, v in out.items()}
G = cargar(M / "assets/v112_entorno_superior.glb")
print("materiales exterior:", len(G))
def centro_mat(nombre, cerca=None, radio=70):
    v = G[nombre]
    if cerca is not None:
        d = np.hypot(v[:, 0] - cerca[0], v[:, 1] - cerca[1]); v = v[d < radio]
    if len(v) == 0: return (float('nan'), float('nan'), 0, None)
    return (float(v[:, 0].mean()), float(v[:, 1].mean()), len(v), (float(v[:, 0].min()), float(v[:, 0].max()), float(v[:, 1].min()), float(v[:, 1].max()), float(v[:, 2].max())))
esp = {k: ll2xy(*v) for k, v in P.items()}
modelo = {}
sx, sy, n, bb = centro_mat("M_AnfiStageFloor"); modelo["P2_escenario_anfiteatro"] = (sx, sy, bb)
for mat in ("M_CivicBldg", "M_CivicCream"):
    if mat in G:
        vv = G[mat]; dmin = float(np.hypot(vv[:, 0] - esp['P3_legislatura_palacio'][0], vv[:, 1] - esp['P3_legislatura_palacio'][1]).min()); print(mat, 'vertice mas cercano a la Legislatura OSM:', round(dmin, 1), 'm; bbox', vv[:, 0].min().round(0), vv[:, 0].max().round(0), vv[:, 1].min().round(0), vv[:, 1].max().round(0))
        cx_, cy_, n_, bb_ = centro_mat(mat, esp['P3_legislatura_palacio'], 90)
        if n_: modelo["P3_legislatura_palacio"] = (cx_, cy_, bb_); modelo["_civico_mat"] = mat; break
modelo["P1_lote_torre"] = (14.455, 8.65, None)   # centro de la huella de la torre (X,Y canon) = origen del sistema

rep = {"transformacion_declarada": {"az_mas_Y_deg": 6.85, "dx_anchor": DX, "dy_anchor": DY, "lote_en_modelo_xy": ll2xy(LAT0, LON0)}, "puntos": {}}
print("\n=== Posicion esperada (transformacion declarada) vs posicion real en el modelo ===")
for k, (lat, lon) in P.items():
    ex = esp[k]; md = modelo.get(k)
    fila = {"lat": lat, "lon": lon, "modelo_esperado_xy": [round(ex[0], 2), round(ex[1], 2)]}
    if md:
        err = math.hypot(md[0] - ex[0], md[1] - ex[1]); fila["modelo_real_xy"] = [round(md[0], 2), round(md[1], 2)]; fila["error_m"] = round(err, 2)
        fila["error_dx_dy"] = [round(md[0] - ex[0], 2), round(md[1] - ex[1], 2)]
        ll_real = xy2ll(md[0], md[1]); fila["modelo_implica_latlon"] = [round(ll_real[0], 7), round(ll_real[1], 7)]
    rep["puntos"][k] = fila
    print(f"{k}: OSM({lat:.6f},{lon:.6f}) esperado XY=({ex[0]:.1f},{ex[1]:.1f})" + (f" · real modelo=({md[0]:.1f},{md[1]:.1f}) · error {fila['error_m']} m" if md else " · (sin objeto equivalente medido)"))

# ---------------- geometria entre puntos: realidad vs modelo ----------------
print("\n=== Distancias y rumbos reales (OSM) entre puntos de control ===")
pares = [("P1_lote_torre", "P2_escenario_anfiteatro"), ("P1_lote_torre", "P3_legislatura_palacio"), ("P2_escenario_anfiteatro", "P3_legislatura_palacio")]
rep["pares"] = []
for a, b in pares:
    ea, eb = en(*P[a]), en(*P[b]); dist = math.hypot(eb[0] - ea[0], eb[1] - ea[1]); r = brg(ea, eb)
    fila = {"a": a, "b": b, "dist_real_m": round(dist, 1), "rumbo_real_deg": round(r, 1)}
    if a in modelo and b in modelo:
        ma, mb = modelo[a], modelo[b]; dm = math.hypot(mb[0] - ma[0], mb[1] - ma[1])
        # rumbo en el modelo: convertir ejes (X,Y) a E/N con la rotacion declarada
        dxm, dym = mb[0] - ma[0], mb[1] - ma[1]; dE = dxm * math.cos(AZ) + dym * math.sin(AZ); dN = -dxm * math.sin(AZ) + dym * math.cos(AZ)
        fila.update({"dist_modelo_m": round(dm, 1), "rumbo_modelo_deg": round((math.degrees(math.atan2(dE, dN)) + 360) % 360, 1), "dif_dist_m": round(dm - dist, 1)})
        fila["dif_rumbo_deg"] = round(((fila["rumbo_modelo_deg"] - r + 180) % 360) - 180, 1)
    rep["pares"].append(fila); print(fila)

# ---------------- ajuste por 3 puntos (similaridad: escala + rotacion + traslacion) ----------------
usar = [k for k in ("P1_lote_torre", "P2_escenario_anfiteatro", "P3_legislatura_palacio") if k in modelo]
if len(usar) == 3:
    A = np.array([en(*P[k]) for k in usar]); B = np.array([[modelo[k][0], modelo[k][1]] for k in usar])
    ca, cb = A.mean(0), B.mean(0); H = (A - ca).T @ (B - cb); U, S, Vt = np.linalg.svd(H); Rm = Vt.T @ U.T
    if np.linalg.det(Rm) < 0: Vt[1] *= -1; Rm = Vt.T @ U.T
    esc = S.sum() / ((A - ca) ** 2).sum(); t = cb - esc * Rm @ ca
    res = (esc * (A @ Rm.T) + t) - B; ang = math.degrees(math.atan2(Rm[1, 0], Rm[0, 0]))
    rep["ajuste_3_puntos"] = {"escala": round(esc, 4), "rotacion_E_N_a_XY_deg": round(ang, 2), "traslacion": [round(t[0], 2), round(t[1], 2)], "residuos_m": {k: round(float(np.hypot(*r_)), 2) for k, r_ in zip(usar, res)}}
    print("\n=== Ajuste de similaridad con los 3 puntos ===\n", rep["ajuste_3_puntos"])
    print("(el modelo usa rotacion declarada: E/N -> X/Y de", -6.85, "grados)")
(M / "canon/auditoria_exterior_v137.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nescalinata (frente norte estimado) lat/lon:", mid_ll)

