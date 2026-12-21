#!/usr/bin/env python3
"""make_builder_v135.py - genera 140_construir_maestro_v135.py desde 139_construir_maestro_v134.py aplicando los parches V135."""
import re
from pathlib import Path

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
src = (ROOT / "139_construir_maestro_v134.py").read_text(encoding="utf-8").split("\n")
src = [l.rstrip("\r") for l in src]
L = lambda n: src[n - 1]


def expect(n, frag):
    assert frag in L(n), f"linea {n}: esperaba '{frag}' y hay '{L(n)}'"


def wrap(lines, a, b, indent_header):
    """indenta +4 las lineas a..b (1-indexed, inclusive) y antepone 'if not is_p1:'."""
    out = lines[:a - 1] + [indent_header + "if not is_p1:"] + ["    " + l if l.strip() else l for l in lines[a - 1:b]] + lines[b:]
    return out


# ---------- anclas (numeracion original) ----------
expect(1646, "# 11) DORMITORIO 3 + BANO 3")
expect(1673, "add_box(bm_t, 8.86, 9.95, 5.42, 5.46")
expect(1428, "# 1) COCINA V131")
expect(1574, "add_box_u(is_a, 27.96, 28.04, 0.86, 1.00")
expect(1576, "# 10) BALCON V124")
expect(1589, "Cierre exterior marfil uniforme") if False else None
expect(1588, "Cierre exterior marfil uniforme")
expect(1589, "add_box_u(is_a, 15.52, 16.42, 17.16, 17.26")
expect(1392, "for did, p0, p1, dh in door_specs:")
expect(1409, "add_poly(bm_t, [(p0[0]-lnx")
expect(1263, "# 2 Muros divisorios")
expect(1270, "add_box(bm_t, sx_div - 0.025")
expect(1260, "for pts in interior_wall_polys:")
expect(1261, "add_poly(bm_t, pts, z0 + 0.03")
expect(1387, "add_box(bm_t, x_min, x_bal_b_end, y_be - 0.04")
expect(1390, "add_box(bm_t, x_max - 0.04, x_max - 0.015")
expect(1252, "for i in range(1, 14):")

# ---------- 1) cambios estructurales de abajo hacia arriba ----------
lines = src
# (a) dorm3/bano3
lines = wrap(lines, 1646, 1673, "        ")
# (b) interior unidades items 1..9 -> reemplazar tambien bloque parrilla (1576-1589)
# primero parrilla (esta debajo de 1574): reemplazo de 1576..1589
NEW_PARRILLA = '''            # 10) BALCON V135: la PARRILLA esta junto a la salida de cocina (desde el vidrio Y=14,38 hasta Y=16,14)
            #     y A CONTINUACION queda BALCON LIBRE hasta el borde de losa (Y=17,30). NO va al final del balcon.
            y_pa0, y_pa1 = balcon["parrilla_A"]["y_range"]
            add_box_u(is_a, 15.52, 15.68, y_pa0 + 0.02, y_pa1, z0, z_ceil, 0)                      # muro lateral del modulo
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.04, y_pa0 + 0.96, z0, z0 + 0.85, 0)            # bajomesada marfil
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.04, y_pa0 + 0.96, z0 + 0.85, z0 + 0.91, 8)     # mesada granito
            add_box_u(is_a, 15.80, 16.26, y_pa0 + 0.30, y_pa0 + 0.90, z0 + 0.90, z0 + 0.93, 10)    # bacha
            add_box_u(is_a, 15.72, 15.80, y_pa0 + 0.56, y_pa0 + 0.64, z0 + 0.92, z0 + 1.24, 10)    # griferia
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.96, y_pa1, z0, z0 + 0.90, 0)                   # base parrilla
            add_box_u(is_a, 15.74, 16.42, y_pa0 + 1.02, y_pa1 - 0.06, z0 + 0.90, z0 + 1.56, 11)    # hogar
            add_box_u(is_a, 15.78, 16.36, y_pa0 + 1.06, y_pa1 - 0.10, z0 + 0.96, z0 + 1.00, 10)    # parrilla acero
            add_box_u(is_a, 15.68, 16.40, y_pa0 + 0.96, y_pa1, z0 + 1.56, z_ceil, 0)               # campana / chimenea
            add_box_u(is_a, 15.52, 16.42, y_pa1, y_pa1 + 0.10, z0, z_ceil, 0)                       # cierre Norte del modulo
            # baranda de vidrio lateral que cierra el balcon libre tras la parrilla (perfil de vidrio + zocalo aluminio)
            add_box_u(is_a, 15.50, 15.53, y_pa1 + 0.10, y_be - 0.02, z0, z0 + rail_h, 4)
            add_box_u(is_a, 15.47, 15.56, y_pa1 + 0.10, y_be - 0.02, z0, z0 + 0.07, 3)'''.split("\n")
lines = lines[:1576 - 1] + NEW_PARRILLA + lines[1589:]
# ahora (b)
lines = wrap(lines, 1428, 1574, "            ")
# (c) door_specs loop
lines = wrap(lines, 1392, 1409, "        ")
# (d) divisores + interior walls
lines = wrap(lines, 1263, 1270, "        ")
P1_BLOCK = '''        if not is_p1:
            for pts in interior_wall_polys:
                add_poly(bm_t, pts, z0 + 0.03, z1 + 0.02, 7)
        else:
            # P1 = "2° PISO" (PLANTA 2DO PISO.pdf): 3 unidades A/B/C. Muros extraidos del croquis.
            for (rx0, rx1, ry0, ry1) in P1_RECTS:
                add_box(bm_t, rx0, rx1, ry0, ry1, z0 + 0.03, z1 + 0.02, 7)'''.split("\n")
lines = lines[:1260 - 1] + P1_BLOCK + lines[1261:]
# (e) zocalos de aluminio en barandas de balcon (tras linea 1390 original -> desplazada; buscar por texto)
txt = "\n".join(lines)

# is_p1 al inicio del loop de pisos
txt = txt.replace("    for i in range(1, 14):\n        z0, z1 = npt[f\"P{i}\"], npt[f\"P{i}\"] + 2.74\n",
                  "    for i in range(1, 14):\n        is_p1 = (i == 1)\n        z0, z1 = npt[f\"P{i}\"], npt[f\"P{i}\"] + 2.74\n", 1)
assert "is_p1 = (i == 1)" in txt

# zocalo de aluminio bajo barandas de vidrio de balcon
old_rails = '''        add_box(bm_t, x_max - 0.04, x_max - 0.015, y_gl, y_be - 0.02, z0, z0 + rail_h, 4)
'''
new_rails = old_rails + '''        for (rx0_, rx1_, ry0_, ry1_) in [(x_min, x_bal_b_end, y_be - 0.09, y_be), (x_min, x_min + 0.09, y_gl, y_be),
                                         (x_bal_a_beg, x_max, y_be - 0.09, y_be), (x_max - 0.09, x_max, y_gl, y_be)]:
            add_box(bm_t, rx0_, rx1_, ry0_, ry1_, z0, z0 + 0.07, 3)   # zocalo/perfil de aluminio de la baranda de vidrio
'''
assert old_rails in txt
txt = txt.replace(old_rails, new_rails, 1)

# ---------- 2) reemplazos de texto ----------
def rep(old, new, count=1):
    global txt
    assert old in txt, f"no encontrado: {old[:80]}"
    txt = txt.replace(old, new, count)

rep('139_construir_maestro_v134.py — Modelo Maestro Integral Torre Edmon V134 (Muro/Arboles Hemiciclo + Lancha Recreativa Parana) (Blender 4.2)',
    '140_construir_maestro_v135.py — Modelo Maestro Integral Torre Edmon V135 (canon unico croquis 21/12/2026) (Blender 4.2)')
rep('GEOM_JSON = ROOT / r"_ground\\CANON_DEFINITIVO\\01_GEOMETRIA_MAESTRA_V109.json"', 'GEOM_JSON = ROOT / r"_ground\\CANON_DEFINITIVO\\01_GEOMETRIA_MAESTRA_V135.json"')
rep('ERRATA_JSON = ROOT / r"_ground\\CANON_DEFINITIVO\\01_ERRATA_V130.json"', 'ERRATA_JSON = GEOM_JSON   # V135: errata fusionada dentro del canon unico\nP1_WALLS_JSON = ROOT / r"visor_maestro_edmon\\canon\\muros_p1_2do_piso.json"')
rep('["errata_overrides"]', '["overrides_croquis"]')
rep('torre_edmon_integral_v134.blend', 'torre_edmon_integral_v135.blend')
rep('data["balcon_v109"]', 'data["balcon_v135"]')
rep('make_mat("M_AluarA40Black", "#1D2024", 0.65, 0.34),        # 3', 'make_mat("M_AluarA40Black", "#C3C7CA", 0.35, 0.45),        # 3 CARPINTERIA = ALUMINIO ANODIZADO NATURAL (nombre legacy)')
rep('make_mat("M_GymFrame", "#1F2227", 0.78, 0.32),             # 16', 'make_mat("M_GymFrame", "#C3C7CA", 0.35, 0.45),             # 16 aluminio')

# P1 rects: cargar filtrados (el builder ya construye fachada, cores y columnas)
rep('    DOOR_OVERRIDES = {',
    '''    _p1 = json.loads(P1_WALLS_JSON.read_text(encoding="utf-8"))["rects"]
    P1_RECTS = []
    for (rx0, rx1, ry0, ry1) in _p1:
        cx_, cy_ = (rx0 + rx1) / 2, (ry0 + ry1) / 2
        if cx_ < 0.85 or cx_ > 28.05 or cy_ < 0.40 or cy_ > 14.10:
            continue   # envolvente (fachadas, vidrios, muro Sur) ya la construye el builder con sus aberturas
        P1_RECTS.append((rx0, rx1, ry0, ry1))

    DOOR_OVERRIDES = {''')

# helper de puerta de ascensor (4 caras)
HELPER = '''def core_door(bm, cx0, cx1, cy0, cy1, face, z0, dw):
    """Puerta de ascensor de UNA sola cara (N/S/E/W): 2 hojas de acero + marco aluminio + botonera con LED."""
    if face in ("E", "W"):
        am = (cy0 + cy1) * 0.5
        plane = (cx1 - 0.10) if face == "E" else (cx0 + 0.10)
        outer, sgn = (cx1, 1.0) if face == "E" else (cx0, -1.0)
        def B(a0, a1, p0, p1, za, zb, mi):
            add_box(bm, p0, p1, a0, a1, za, zb, mi)
    else:
        am = (cx0 + cx1) * 0.5
        plane = (cy1 - 0.10) if face == "N" else (cy0 + 0.10)
        outer, sgn = (cy1, 1.0) if face == "N" else (cy0, -1.0)
        def B(a0, a1, p0, p1, za, zb, mi):
            add_box(bm, a0, a1, p0, p1, za, zb, mi)
    B(am - dw * 0.48, am - 0.01, plane - 0.035, plane + 0.035, z0 + 0.03, z0 + 2.16, 10)
    B(am + 0.01, am + dw * 0.48, plane - 0.035, plane + 0.035, z0 + 0.03, z0 + 2.16, 10)
    B(am - dw * 0.53, am - dw * 0.48, plane - 0.06, plane + 0.06, z0 + 0.02, z0 + 2.22, 3)
    B(am + dw * 0.48, am + dw * 0.53, plane - 0.06, plane + 0.06, z0 + 0.02, z0 + 2.22, 3)
    B(am - dw * 0.53, am + dw * 0.53, plane - 0.06, plane + 0.06, z0 + 2.16, z0 + 2.22, 3)
    p0, p1 = sorted((outer, outer + 0.03 * sgn))
    l0, l1 = sorted((outer + 0.025 * sgn, outer + 0.045 * sgn))
    B(am + dw * 0.58, am + dw * 0.72, p0, p1, z0 + 1.00, z0 + 1.26, 10)
    B(am + dw * 0.62, am + dw * 0.68, l0, l1, z0 + 1.10, z0 + 1.16, 68)


def main():'''
rep('def main():', HELPER)

# bloque SS/PB/EP: reemplazar rama ascensor
old_ss = txt[txt.index('                if cname != "escalera_presurizada":\n                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c - dw_b * 0.48, ym_c - 0.01'):txt.index('                else:\n                    add_box(bm_t, xd_c - 0.035, xd_c + 0.035, ym_c - dw_b * 0.48, ym_c - 0.01, z_lo + 0.03, z_lo + 2.16, 3)')]
txt = txt.replace(old_ss, '                if cname != "escalera_presurizada":\n                    core_door(bm_t, cx0, cx1, cy0, cy1, df_b, z_lo, dw_b)\n', 1)
# bloque P1..P13
a = txt.index('            if cname != "escalera_presurizada":\n                add_box(bm_t, xd - 0.035, xd + 0.035, ym - dw * 0.48, ym - 0.01')
b = txt.index('            else:\n                add_box(bm_t, xd - 0.035, xd + 0.035, ym - 0.48, ym + 0.48, zi + 0.03')
txt = txt[:a] + '            if cname != "escalera_presurizada":\n                core_door(bm_t, cx0, cx1, cy0, cy1, df, zi, dw)\n' + txt[b:]

# balcon tecnico en P2..P13 (PLANTA TIPO); P1 queda vacio (cruz de vacio en PLANTA 2DO PISO)
old = '    for i in range(1, 14):\n        is_p1 = (i == 1)'
new = '''    for i_bt in range(2, 14):
        zbt = npt[f"P{i_bt}"]
        add_box(bm_t, btx0, btx1, y_s, bty1, zbt - 0.32, zbt, 0)                 # losa balcon tecnico
        add_box(bm_t, btx0, btx1, y_s + 0.02, bty1, zbt, zbt + 0.03, 12)         # solado
        add_box(bm_t, btx0, btx1, y_s + 0.01, y_s + 0.04, zbt, zbt + rail_h, 4)  # baranda de vidrio Sur
        add_box(bm_t, btx0, btx1, y_s, y_s + 0.09, zbt, zbt + 0.07, 3)           # zocalo aluminio
        for acx in (btx0 + 0.55, btx1 - 1.55):                                    # 2 condensadoras A/A
            add_box(bm_t, acx, acx + 0.95, 0.55, 0.95, zbt + 0.03, zbt + 0.78, 56)
            add_box(bm_t, acx + 0.05, acx + 0.90, 0.40, 0.56, zbt + 0.10, zbt + 0.70, 55)

    for i in range(1, 14):
        is_p1 = (i == 1)'''
rep(old, new)
# terraza: zocalo aluminio de baranda
rep('    add_box(bm_t, x_min, x_max, 0.46, 0.49, z_tz, z_tz + rail_h, 4)\n',
    '    add_box(bm_t, x_min, x_max, 0.46, 0.49, z_tz, z_tz + rail_h, 4)\n    for (sx0, sx1, sy0, sy1) in [(x_min, x_max, y_tz_n - 0.09, y_tz_n), (x_min, x_min + 0.09, 0.46, y_tz_n), (x_max - 0.09, x_max, 0.46, y_tz_n), (x_min, x_max, 0.46, 0.55)]:\n        add_box(bm_t, sx0, sx1, sy0, sy1, z_tz, z_tz + 0.07, 3)   # zocalo aluminio baranda terraza\n') if '    add_box(bm_t, x_min, x_max, 0.46, 0.49, z_tz, z_tz + rail_h, 4)\n' in txt else print("AVISO: baranda sur terraza no encontrada")

(ROOT / "140_construir_maestro_v135.py").write_text(txt, encoding="utf-8")
print("OK 140_construir_maestro_v135.py", len(txt.split("\n")), "lineas")
