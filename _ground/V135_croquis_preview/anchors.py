import re
L = open(r"c:\Proyecto Antigravity Edmon\140_construir_maestro_v135.py", encoding="utf-8").read().split("\n")
def find(pat, start=0):
    for i in range(start, len(L)):
        if re.search(pat, L[i]):
            return i + 1
def show(a, b):
    print("\n".join(f"{i}: {L[i-1]}" for i in range(a, b + 1)))
s = find(r"Columna Horno"); show(s, s + 4)
s2 = find(r"PIN #6: DISTRIBUCION ALEATORIA"); print("BAL start", s2); show(s2 - 1, s2 + 1)
e2 = find(r"add_cyl_u\(is_a, px_pl, py_pl, z0 \+ ph_p, z0 \+ ph_p \+ brng"); print("BAL end", e2); show(e2 - 1, e2 + 2)
s3 = find(r"for i_bt in range"); print("BT", s3); show(s3, s3 + 10)
s5 = find(r"build_level_from_geojson\(ep_doc\)"); print("BLG", s5)
s6 = find(r"finish_and_export\(\"SM_Torre"); print("EXPORT", s6); show(s6 - 2, s6 + 1)
s7 = find(r"ascensor_servicio\"\)\:|if cname == \"ascensor_servicio\":\s*$"); print("P14 serv", s7)
s8 = find(r"M_ParkLampWarm"); print("last mat", s8); show(s8, s8 + 3)
s9 = find(r"def add_tree"); print("add_tree", s9)
s10 = find(r"def tree_allowed"); print("tree_allowed", s10)
s11 = find(r"Pilares en L.M. \+ porton"); print("gate", s11)
s12 = find(r"def build_level_from_geojson"); print("blg def", s12); show(s12, s12 + 18)
