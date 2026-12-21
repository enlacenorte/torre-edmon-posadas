#!/usr/bin/env python3
"""build_canon_v135.py - fusiona V109 + errata V130 + decisiones del usuario (21/12/2026) en UN solo JSON canonico V135.
Despues de correrlo, V109/errata quedan archivados (no se vuelven a leer)."""
import json, copy
from pathlib import Path

ARC = Path(r"C:\Proyecto Antigravity Edmon\Recursos\_archivo_aislado\legacy_pre_v135\canon_definitivo")
CAN = Path(r"C:\Proyecto Antigravity Edmon\_ground\CANON_DEFINITIVO")
base = json.loads((ARC / "01_GEOMETRIA_MAESTRA_V109.json").read_text(encoding="utf-8"))
err = json.loads((ARC / "01_ERRATA_V130.json").read_text(encoding="utf-8"))["errata_overrides"]
d = copy.deepcopy(base)

d["schema"] = "torre_edmon_canon_integral/3.0"
d["version"] = "V135_CROQUIS_2026_12_21"
d["supersedes"] = "V109 + ERRATA_V130 + V131..V134 pins (todo archivado en Recursos/_archivo_aislado/legacy_pre_v135)"
d["fuentes_croquis_unicas"] = {
    "carpeta": r"C:\Torre_Edmon_Studio\Croquis nuevo",
    "cad_a_escala": ["1-NIVEL -'2,80 COCHERAS.pdf", "2-NIVEL 0,00 PLANTA BAJA.pdf", "3-NIVEL + 2,80 ENTREPISO COCHERAS Y GIM.pdf",
                     "PLANTA 2DO PISO.pdf (primer piso de deptos = P1, 3 unidades)", "PLANTA TIPO SIN PISO.pdf (P2..P13)",
                     "5-PRIMER PISO.pdf (implantacion + jardin)", "7-terraza.pdf", "8-vista este.pdf", "9-vista norte.pdf",
                     "10-CORTE 1.pdf", "11-CORTE 2.pdf", "12-CORTE X NUCLEO.pdf"],
    "folleto_comercial": ["PLANTA 2Â° PISO.pdf", "PLANTA TIPO.pdf", "PLANTA BAJA.pdf", "FOLLETO-2 (1).pdf"],
    "fotos_frente_hall": r"C:\Torre_Edmon_Studio\Croquis nuevo\frente y hall de entrada",
}
d["decisions_F0"] = {
    "gym": "EN_EP_Y_EN_TERRAZA_P14 (GYM en EP +2,80 segun lamina 3; 'salon o gym' 7,00x6,40 en terraza)",
    "terraza_railing": "PURE_LAMINATED_GLASS",
    "balcony_railing_h_m": 1.11,
    "carpinteria_aluminio": "ALUMINIO_ANODIZADO_NATURAL_#C3C7CA (PROHIBIDO negro/antracita/bronce)",
    "numeracion_pisos": "El primer piso de departamentos (NPT +5,72) se rotula '2Â° PISO' en el folleto porque PB y Entrepiso cuentan como 1Â°; su distribucion (3 unidades A/B/C) difiere de la Planta Tipo",
    "quarantine_v111": True,
}

# --- niveles: etiquetas comerciales
d["niveles_npt"]["rotulo_comercial_P1"] = "2Â° PISO (3 unidades: A 68,82 m2 / B 98,90 m2 / C 217,00 m2)"
d["niveles_npt"]["tipo_P2_P13"] = "PLANTA TIPO: A 218,00 m2 + B 217,00 m2"

# --- terraza + accesos: valores del croquis (errata incorporada, ya no hay archivo aparte)
tz = d["terraza_p14_v109"]
te = err["terraza_p14_v109_errata"]
tz["salon_o_gym_este"]["x_range"] = te["salon_o_gym_este_x_range"]
tz["quincho_oeste"]["x_range"] = te["quincho_oeste_x_range"]
tz["quincho_oeste"]["parrilla_interior"] = {"x_range": te["quincho_oeste_parrilla_interior"]["x_range"], "y_range": te["quincho_oeste_parrilla_interior"]["y_range"]}
tz["franja_sur_central"] = te["franja_sur_central"]
tz["semicubierto_este"]["columnas_circulares"] = te["semicubierto_este_columnas_circulares"]
tz["pergola_lamas"] = False
tz["salas_ascensores_terraza"] = {
    "ascensor_a": "sala/caja ciega sin puertas hasta remate +50,13 (7-terraza.pdf)",
    "ascensor_b": "sala/caja ciega sin puertas hasta remate +50,13 (7-terraza.pdf)",
    "nucleo_central": "escalera presurizada (puerta W) + ascensor servicio (puerta E) suben hasta tanque +55,67",
}
sa = d["street_access_roque_gonzalez"]
s_e = err["street_access_roque_gonzalez"]
for k in ("facade_line_x", "hall_glass_line_x", "lm_line_x", "sidewalk_x", "street_x", "hall_y_range", "patrimonial_tree_trunk_xy", "pedestrian_stairs_fan"):
    sa[k] = s_e[k]
sa["gates"] = s_e["gates"]
sa.pop("viewer_standing_on_street_facing_west", None)

# --- estacionamiento: GYM en EP
d["parking_counts_executed"]["EP_entrepiso"]["decision_F0"] = "GYM en EP (lamina 3) + 16 cocheras + bauleras/motos"
d["parking_counts_executed"]["EP_entrepiso"]["extras"].append("gym_ep")

# --- cocina (decision usuario): heladera 2 puertas de espalda al muro exterior + mesada en L
for u, mirror in (("unidad_A", False), ("unidad_B", True)):
    c = d["cocina_v109"][u]
    c.pop("nicho_heladera_HE", None)
    xa0, xa1 = 15.54, 16.36
    x_x = [round(2 * d["tower_envelope"]["x_mid"] - xa1, 3), round(2 * d["tower_envelope"]["x_mid"] - xa0, 3)] if mirror else [xa0, xa1]
    c["heladera_doble_puerta"] = {
        "tipo": "side-by-side 2 puertas",
        "x_range": x_x, "y_range": [13.42, 14.16],
        "espalda": "muro exterior (vidrio norte, Y=14.38 lado balcon)",
        "frente_abre_hacia": "cocina (Sur)",
        "mesada_contigua": "mesada y bajomesada se extienden junto a la heladera, en L (esquina Norte) y lineal contra la espina",
    }
c = d["cocina_v109"]
d["cocina_v135"] = d.pop("cocina_v109")

# --- balcon: parrilla NO esta al final; hay balcon libre a continuacion
bal = d["balcon_v109"]
bal["parrilla_posicion"] = "junto a la salida de cocina, desde el vidrio (Y=14.38) hasta Y=16.14; a continuacion queda balcon libre hasta el borde (Y=17.30)"
bal["balcon_libre_tras_parrilla_m"] = round(17.30 - 16.14, 2)
d["balcon_v135"] = d.pop("balcon_v109")

# --- balcon tecnico sur: existe en P2..P13 (PLANTA TIPO); vacio en P1 (PLANTA 2DO PISO, cruz de vacio)
bt = d["balcon_tecnico_sur"]
bt["niveles_con_balcon"] = ["P2..P13"]
bt["niveles_vacio"] = {"P1": "vacio sobre rampa (cruz en PLANTA 2DO PISO)"}
bt["baranda"] = "vidrio laminado h=1,11 con perfil de aluminio"

# --- nucleos: puertas por nivel (A y B simetricos: una puerta por nivel)
d["overrides_croquis"] = {
    "vertical_cores_plumb_doors": {
        "ascensor_a": {"SS": "S", "PB": "S", "EP": "CLOSED", "P1_P13": "S", "P14": "CLOSED"},
        "ascensor_b": {"SS": "S", "PB": "S", "EP": "S", "P1_P13": "S", "P14": "CLOSED"},
        "ascensor_servicio": {"SS": "E", "PB": "E", "EP": "E", "P1_P13": "E", "P14": "E"},
        "escalera_presurizada": {"SS": "W", "PB": "W", "EP": "W", "P1_P13": "W", "P14": "W"},
    },
    "vertical_cores_plumb_doors_nota": "Ascensores A y B: UNA sola puerta por nivel, cara SUR (riel de puerta dibujado al Sur en PLANTA TIPO, PLANTA 2DO PISO, SS/PB/EP) hacia el paso/palier. Se elimina la doble puerta E/W de V130.",
    "street_access_roque_gonzalez": err["street_access_roque_gonzalez"],
    "terraza_p14_v109_errata": err["terraza_p14_v109_errata"],
    "decisions_F0_errata": err["decisions_F0_errata"],
}

d["carpinteria"] = {"material": "aluminio anodizado natural satinado", "color_hex": "#C3C7CA", "prohibido": ["negro", "antracita", "bronce oscuro"], "material_3d": "M_AluarA40Black (nombre legacy, color aluminio)"}
d["p1_planta_2do_piso"] = {
    "nivel_npt": 5.72,
    "unidades": {"A": {"m2": 68.82, "ubicacion": "Este-Sur"}, "B": {"m2": 98.90, "ubicacion": "Este-Norte"}, "C": {"m2": 217.00, "ubicacion": "Oeste completo"}},
    "balcones": {"C": "32,00 m2 (Oeste-Norte)", "extra_A": "9,3 m2 terraza Este-Sur"},
    "muros_geojson": "visor_maestro_edmon/canon/muros_p1_2do_piso.geojson",
    "registro": "_ground/V135_croquis_preview/p2do_registration.json (escala 0,974 respecto a PLANTA TIPO)",
}
out = CAN / "01_GEOMETRIA_MAESTRA_V135.json"
out.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
print("OK", out, len(json.dumps(d)))

