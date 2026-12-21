#!/usr/bin/env python3
"""patch_v135b.py - parche V135b sobre 140_construir_maestro_v135.py (ascensores funcionales, senaletica, jardin vertical, etc.)."""
from pathlib import Path

ROOT = Path(r"C:\Proyecto Antigravity Edmon")
B = ROOT / r"_ground\V135_croquis_preview\blocks"
P = ROOT / "140_construir_maestro_v135.py"
txt = P.read_text(encoding="utf-8")
blk = lambda n: (B / n).read_text(encoding="utf-8")


def rep(old, new, count=1):
    global txt
    assert old in txt, f"NO ENCONTRADO: {old[:90]!r}"
    txt = txt.replace(old, new, count)


# 0) materiales: aluminio SIN metalness (el visor no tiene envMap: metal 0.35 se ve negro)
rep('make_mat("M_AluarA40Black", "#C3C7CA", 0.35, 0.45)', 'make_mat("M_AluarA40Black", "#C3C7CA", 0.0, 0.55)')
rep('make_mat("M_GymFrame", "#C3C7CA", 0.35, 0.45)', 'make_mat("M_GymFrame", "#C3C7CA", 0.0, 0.55)')
rep('make_mat("M_ChampagneAlum", "#C8BCA8", 0.75, 0.32)', 'make_mat("M_ChampagneAlum", "#C3C7CA", 0.0, 0.55)')
rep('make_mat("M_SteelAppliance", "#AEB4BA", 0.82, 0.28)', 'make_mat("M_SteelAppliance", "#AEB4BA", 0.25, 0.35)')

# 1) helpers (reemplaza core_door) + aviso de carga
a = txt.index("def core_door(")
b = txt.index("def main():")
txt = txt[:a] + blk("B_HELP.py.txt") + txt[b + len("def main():\n"):]

# 2) materiales nuevos tras la lista de mats
rep('    # =========================================================================\n    # GLB 1: TORRE EDMON INTEGRAL V130', blk("B_MATS.py.txt") + '    # =========================================================================\n    # GLB 1: TORRE EDMON INTEGRAL V130')

# 3) paradas por ascensor + puertas de descanso
rep('    core_doors_errata = errata["vertical_cores_plumb_doors"]\n',
    '''    core_doors_errata = errata["vertical_cores_plumb_doors"]

    def _lvl_door(cn_, lv_):
        v_ = core_doors_errata[cn_].get(lv_ if lv_ in ("SS", "PB", "EP", "P14") else "P1_P13", "CLOSED")
        return None if (not v_ or v_ == "CLOSED") else v_
    STOPS = {EL_ID[c_]: [lv_ for lv_ in LV_ORDER if _lvl_door(c_, lv_)] for c_ in ("ascensor_a", "ascensor_b", "ascensor_servicio")}
''')
rep('core_door(bm_t, cx0, cx1, cy0, cy1, df_b, z_lo, dw_b)', 'landing_door(bm_t, EL_ID[cname], lvl_k, STOPS, cx0, cx1, cy0, cy1, df_b, z_lo, dw_b)')
rep('core_door(bm_t, cx0, cx1, cy0, cy1, df, zi, dw)', 'landing_door(bm_t, EL_ID[cname], f"P{i}", STOPS, cx0, cx1, cy0, cy1, df, zi, dw)')
s = txt.index('            if cname == "ascensor_servicio":\n                xd = cx1 - 0.08\n')
e = txt.index('            elif cname == "escalera_presurizada":\n                xd = cx0 + 0.08\n')
txt = txt[:s] + '            if cname == "ascensor_servicio":\n                landing_door(bm_t, "S", "P14", STOPS, cx0, cx1, cy0, cy1, p14f, zt0, 1.20)\n' + txt[e:]

# 4) horno y microondas SIN superponerse a la mesada (mesada X_A<=15.17)
rep('add_box_u(is_a, 15.00, 15.72, 10.66, 10.71, z0 + 0.80, z0 + 1.40, 44)  # horno empotrado',
    'add_box_u(is_a, 15.24, 15.80, 10.66, 10.71, z0 + 0.80, z0 + 1.40, 44)  # horno empotrado (fuera del ancho de la mesada)')
rep('add_box_u(is_a, 15.00, 15.72, 10.66, 10.71, z0 + 1.46, z0 + 1.88, 44)  # microondas empotrado',
    'add_box_u(is_a, 15.24, 15.80, 10.66, 10.71, z0 + 1.46, z0 + 1.88, 44)  # microondas empotrado')

# 5) balcones: amoblamiento aleatorio
s = txt.index('            # PIN #6: DISTRIBUCION ALEATORIA DETERMINISTA EN CADA BALCON')
e_marker = 'add_cyl_u(is_a, px_pl, py_pl, z0 + ph_p, z0 + ph_p + brng.uniform(0.55, 1.05), pr_p * 1.45, 7, 30 if brng.random() < 0.5 else 47)\n'
e = txt.index(e_marker) + len(e_marker)
txt = txt[:s] + blk("B_BALCONY.py.txt") + txt[e:]

# 6) area tecnica sur: VACIO + plataformas de A/A
s = txt.index('    for i_bt in range(2, 14):')
e = txt.index('    for i in range(1, 14):\n        is_p1 = (i == 1)')
txt = txt[:s] + blk("B_AC.py.txt") + "\n" + txt[e:]

# 7) salas de maquinas terraza (antes de la escalera real)
rep('    esc = cores["escalera_presurizada"]\n    ex0, ex1, ey0, ey1', blk("B_MR.py.txt") + '    esc = cores["escalera_presurizada"]\n    ex0, ex1, ey0, ey1')

# 8) portones tipo reja
old_g = '                add_box(bm_t, x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, zp0 + 0.04, zp1, mat_i)\n'
new_g = '''                # V135: PORTON TIPO REJA (transparente): se ve el trafico de frente; sirve para ingreso y egreso por aproximacion
                xm_g = (x0 + x1) * 0.5
                for zr_ in (zp0 + 0.05, zp1 - 0.10, (zp0 + zp1) * 0.5 - 0.03):
                    add_box(bm_t, xm_g - 0.03, xm_g + 0.03, y0 + 0.04, y1 - 0.04, zr_, zr_ + 0.07, 34)
                n_b = max(6, int(round((y1 - y0 - 0.08) / 0.13)))
                for kb in range(n_b + 1):
                    yb = y0 + 0.04 + (y1 - y0 - 0.08) * kb / n_b
                    add_box(bm_t, xm_g - 0.018, xm_g + 0.018, yb - 0.014, yb + 0.014, zp0 + 0.05, zp1 - 0.03, 34)
                sw_g = min(1.7, (y1 - y0))
                sign_quad(bm_t, "E", x1 + 0.08, (y0 + y1) * 0.5, zp1 + 0.12, sw_g, sw_g * 0.375, 0.005, SIGNS["ingreso_egreso"])
                sign_quad(bm_t, "W", x0 - 0.08, (y0 + y1) * 0.5, zp1 + 0.12, sw_g, sw_g * 0.375, 0.005, SIGNS["ingreso_egreso"])
'''
rep(old_g, new_g)

# 9) senaletica de cocheras: tras construir SS/PB/EP
rep('    build_level_from_geojson(ep_doc)\n', '    build_level_from_geojson(ep_doc)\n' + blk("B_GARAGE.py.txt"))

# 10) jardin vertical + export ascensores
rep('    finish_and_export("SM_Torre_Edmon_Integral_V134", bm_t, mats, col_all, "v112_torre_integral.glb")\n',
    blk("B_VG.py.txt") + '    finish_and_export("SM_Torre_Edmon_Integral_V134", bm_t, mats, col_all, "v112_torre_integral.glb")\n'
    '    export_elevators(mats, col_all, npt, cores, STOPS, MI)\n')

# 11) escalera de barranca: relleno de bases, pasamanos de madera de UN lado, mas vegetacion
rep('add_poly(bm_e, [(a[0]-nxr, a[1]-nyr), (b[0]-nxr, b[1]-nyr), (b[0]+nxr, b[1]+nyr), (a[0]+nxr, a[1]+nyr)], zs - 1.10, zs + 0.12, 24)',
    'zb_s = min(zs - 1.10, terrain_z(mx_s - nxr, my_s - nyr), terrain_z(mx_s + nxr, my_s + nyr), terrain_z(mx_s, my_s)) - 0.45\n'
    '            add_poly(bm_e, [(a[0]-nxr, a[1]-nyr), (b[0]-nxr, b[1]-nyr), (b[0]+nxr, b[1]+nyr), (a[0]+nxr, a[1]+nyr)], zb_s, zs + 0.12, 24)')
rep('add_box(bm_e, lx - hw, lx + hw, ly - hd, ly + hd, lz_c - 1.20, lz_c + 0.12, 24)',
    'add_box(bm_e, lx - hw, lx + hw, ly - hd, ly + hd, min(lz_c - 1.20, min(terrain_z(lx - hw, ly - hd), terrain_z(lx + hw, ly - hd), terrain_z(lx - hw, ly + hd), terrain_z(lx + hw, ly + hd)) - 0.50), lz_c + 0.12, 24)')
rep('                add_cyl_fast(bm_e, mx_s - nxr, my_s - nyr, zs + 0.08, zs + 1.02, 0.035, 6, 34)\n                add_cyl_fast(bm_e, mx_s + nxr, my_s + nyr, zs + 0.08, zs + 1.02, 0.035, 6, 34)\n',
    '                add_cyl_fast(bm_e, mx_s - nxr, my_s - nyr, zs + 0.08, zs + 1.02, 0.045, 6, 9)   # poste de madera (un solo lado)\n')
rep('            add_strut_fast(bm_e, rail_l[k_r], rail_l[k_r + 1], 0.04, 34)\n            add_strut_fast(bm_e, rail_r[k_r], rail_r[k_r + 1], 0.04, 34)\n',
    '            add_strut_fast(bm_e, rail_l[k_r], rail_l[k_r + 1], 0.055, 9)                      # pasamanos de madera, un solo lado\n')
old_t = '''    for tx, ty, rc, ht in [
        (35.5, 39.0, 3.6, 11.0), (54.5, 39.0, 3.8, 11.5), (37.0, 46.0, 3.5, 10.8),
        (55.5, 47.0, 4.0, 12.0), (33.0, 52.5, 3.8, 11.5), (53.5, 54.0, 3.8, 11.5),
        (33.0, 60.0, 3.8, 11.2), (51.5, 62.0, 3.7, 11.0), (28.5, 43.5, 4.0, 12.0),
    ]:
        add_tree(tx, ty, rc=rc, ht=ht)
'''
new_t = '''    for tx, ty, rc, ht in [
        (35.5, 39.0, 3.6, 11.0), (54.5, 39.0, 3.8, 11.5), (37.0, 46.0, 3.5, 10.8),
        (55.5, 47.0, 4.0, 12.0), (33.0, 52.5, 3.8, 11.5), (53.5, 54.0, 3.8, 11.5),
        (33.0, 60.0, 3.8, 11.2), (51.5, 62.0, 3.7, 11.0), (28.5, 43.5, 4.0, 12.0),
    ]:
        add_tree(tx, ty, rc=rc, ht=ht)
    # V135: la escalera queda DISIMULADA entre arboles y vegetacion (copas que la sobrevuelan + cinturon de arbustos y helechos)
    st_rng = random.Random(4242)
    for (p0_, p1_, _z) in [((44.8, 35.2), (48.2, 44.8), 0), ((48.2, 47.0), (41.2, 56.4), 0), ((41.2, 58.6), (43.7, 68.0), 0)]:
        dx_, dy_ = p1_[0] - p0_[0], p1_[1] - p0_[1]
        L_ = math.hypot(dx_, dy_)
        nx_, ny_ = -dy_ / L_, dx_ / L_
        n_t = int(L_ / 3.4) + 1
        for kt in range(n_t):
            t_ = (kt + st_rng.uniform(0.1, 0.9)) / n_t
            for sg_ in (-1, 1):
                off_ = sg_ * st_rng.uniform(2.9, 4.6)
                tx_, ty_ = p0_[0] + dx_ * t_ + nx_ * off_, p0_[1] + dy_ * t_ + ny_ * off_
                add_tree(tx_, ty_, rc=st_rng.uniform(3.0, 3.8), ht=st_rng.uniform(8.5, 11.0))
        n_s = int(L_ / 0.9)
        for ks in range(n_s):
            t_ = ks / n_s
            for sg_ in (-1, 1):
                off_ = sg_ * st_rng.uniform(1.75, 2.9)
                sx_, sy_ = p0_[0] + dx_ * t_ + nx_ * off_, p0_[1] + dy_ * t_ + ny_ * off_
                zt_ = terrain_z(sx_, sy_)
                hh_ = st_rng.uniform(0.9, 2.3)
                add_cyl_fast(bm_e, sx_, sy_, zt_ - 0.30, zt_ + hh_, st_rng.uniform(0.55, 1.1), 7, 47 if st_rng.random() < 0.6 else 30)
'''
rep(old_t, new_t)

P.write_text(txt, encoding="utf-8")
print("OK parche V135b", len(txt.split("\n")), "lineas")
