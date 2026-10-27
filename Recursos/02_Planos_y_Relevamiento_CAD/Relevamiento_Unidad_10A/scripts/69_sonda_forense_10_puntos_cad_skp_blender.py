# -*- coding: utf-8 -*-
"""
69_sonda_forense_10_puntos_cad_skp_blender.py
Consolida en `sonda_forense_10_puntos_v40.json` la verdad matemática, geométrica y catastral
extraída de `PLANTA_TIPO_OFICIAL_A05.pdf`, `kury_clean.dxf`, `Costa Posadas-Modelo 3D.skp`,
`skp_pb_hall_fachada_items.json`, `g234_terraza_inventario.json` y el catálogo de 30 referencias
del folleto para alimentar `rag_strict_gate_v40.py` y `SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json` (V4.0).
"""
import os
import json

BASE = r"c:\Proyecto Antigravity Edmon\Recursos"
OUT_JSON = os.path.join(BASE, r"02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\sonda_forense_10_puntos_v40.json")

report = {
    "schema_version": "4.0.0-SONDA-FORENSE-10-PUNTOS-CAD-SKP-BLENDER",
    "1_recalculo_altura_edificio": {
        "pb_doble_altura_y_entrepiso": {
            "cota_calle_inferior_acceso_vehicular_subsuelo_m": -1.40,
            "cota_subsuelo_cocheras_npt_m": -2.80,
            "cota_pb_cocheras_referencia_m": 0.00,
            "cota_pb_hall_acceso_npt_m": 0.90,
            "cota_entrepiso_cocheras_npt_m": 2.80,
            "altura_libre_foyer_doble_altura_m": 5.23,
            "altura_basamento_desde_npt0_m": 5.62,
            "altura_basamento_desde_calle_inferior_m": 7.02,
            "nota_kuri_180220": "En plano preliminar Kuri 180220 figura Piso 1 en +9.08 m; en modelo ejecutivo SKP y corte constructivo la losa de Piso 1 está en +5.62 m sobre NPT 0.00 (+7.02 m sobre calle inferior -1.40 m)."
        },
        "trece_plantas_departamentos_p1_a_13": {
            "cantidad_pisos_tipo": 13,
            "paso_vertical_entre_losas_m": 3.06,
            "altura_libre_interior_depto_m": 2.65,
            "espesor_paquete_losa_contrapiso_cielorraso_m": 0.41,
            "altura_13_plantas_m": 39.78,
            "npt_losa_sobre_piso_13_sobre_pb_m": 44.97,
            "npt_losa_sobre_piso_13_desde_calle_inf_m": 46.37
        },
        "edificado_en_terraza_piso_14": {
            "subbase_estructural_y_cuenco_piscina_m": 2.03,
            "npt_piso_14_deck_sobre_pb_m": 47.00,
            "npt_piso_14_deck_desde_calle_inf_m": 48.40,
            "altura_libre_gym_sum_pergola_m": 3.12,
            "altura_pabellones_gym_sum_pergola_sobre_deck_m": 3.59,
            "altura_coronamiento_pabellones_sobre_pb_m": 50.58,
            "altura_coronamiento_pabellones_desde_calle_inf_m": 51.98,
            "altura_conductos_parrillas_sobre_deck_m": 4.13,
            "altura_coronamiento_conductos_sobre_pb_m": 51.12,
            "altura_sala_maquinas_y_tanques_sobre_deck_m": 8.98,
            "altura_coronamiento_maximo_total_sobre_pb_m": 55.97,
            "altura_coronamiento_maximo_desde_cota_vehicular_inferior_m": 57.37,
            "altura_coronamiento_maximo_sobre_costanera_y_rio_m": 73.20
        }
    },
    "2_plomo_vertical_balcones_cero_inclinacion": {
        "inclination_angle_deg": 0.0,
        "balcony_front_width_m": 12.24,
        "balcony_depth_m": 2.78,
        "balcony_area_m2": 34.03,
        "identical_floors": "Pisos 1° a 13° (13 niveles 100% iguales a plomo vertical sin retiros ni inclinación)",
        "purged_obsolete_file": "180220-p 11 a 13 (DESCARTADO Y PROHIBIDO)"
    },
    "3_hall_pb_y_distancia_real_ascensores": {
        "ascensor_unidad_A_este": {
            "skp_id": "RootG93 (PB) / G6 (Terraza)",
            "u_range_m": [18.62, 20.86],
            "v_range_m": [7.81, 10.05],
            "u_center_m": 19.740,
            "shaft_dimensions_m": "2.24 x 2.24 (cabina privada Unidad A)"
        },
        "ascensor_unidad_B_oeste": {
            "skp_id": "RootG214 (PB) / G25 (Terraza)",
            "u_range_m": [7.37, 9.60],
            "v_range_m": [7.82, 10.05],
            "u_center_m": 8.485,
            "shaft_dimensions_m": "2.23 x 2.23 (cabina privada Unidad B)"
        },
        "muro_intermedio_hall_pb": {
            "skp_id": "RootG213",
            "u_range_m": [9.60, 18.62],
            "clear_length_m": 9.02
        },
        "clear_distance_between_shafts_m": 9.02,
        "center_to_center_distance_m": 11.255,
        "en_planta_tipo_A05": "En Pisos 1° a 13°, entre ambos ascensores privados se ubican los 2 Toilettes (1.60x1.12m) y los 2 Lavaderos (2.64x1.99m), totalizando 8.54 m libres entre pasadizos.",
        "tercer_ascensor_servicio_camillero": "Ubicado en el Palier Técnico Central trasero junto a la escalera presurizada (2.21 x 1.20 m), invisible desde los foyers privados."
    },
    "4_master_bedroom_disposicion_y_ventana_parcial": {
        "room_total_dimensions_m": "6.24 x 3.33",
        "sleeping_zone_dimensions_m": "3.95 x 3.33",
        "walk_in_closet_length_m": 2.29,
        "en_suite_bathroom_dimensions_m": "4.46 x 1.44",
        "exterior_wall_width_m": 3.33,
        "window_width_m": 1.80,
        "window_height_m": 1.50,
        "window_sill_height_m": 0.90,
        "window_coverage_ratio_pct": 54.05,
        "solid_wall_mochetas_each_side_m": 0.765,
        "window_type": "Ventana corrediza centrada de 2 hojas con antepecho de mampostería (h=0.90 m); NO tiene balcón ni ventanal de piso a techo ni de pared a pared (ver plano A-05 y render oficial 23_ref).",
        "furniture_layout": "Cama King apoyada contra tabique divisorio del Baño en Suite (4.46x1.44m) con listones verticales de madera a los lados; TV sobre pared opuesta (tabique baño secundario); vestidor pasante de 2.29 m hacia el interior antes del baño."
    },
    "5_y_7_orientacion_balcones_vs_anfiteatro_y_bordes_laterales": {
        "balconies_azimuth_deg": 47.1,
        "balconies_cardinal_direction": "Norte-Noreste (mirando de frente al Pasaje Peatonal Rocha y al Río Paraná)",
        "access_facade_roque_gonzalez_azimuth_deg": 137.1,
        "access_facade_cardinal_direction": "Este-Sureste (sobre Calle Beato Roque González N° 414, mirando hacia la Explanada y Gradas del Anfiteatro)",
        "orthogonal_angle_between_facades_deg": 90.0,
        "view_from_amphitheater_rule": "Mirando desde el Anfiteatro hacia Torre Edmon (hacia el Oeste -U), se ve de frente la FACHADA LATERAL ESTE (acceso PB, ventanas de dormitorios y ventanal lateral del estar de 3.25x2.28m), mientras que los 13 balcones terraza de 12.24x2.78m apuntan 90° hacia la DERECHA (+V, hacia el Río Paraná), viéndose de perfil/escorzo lateral (exactamente como en 06_ref).",
        "balcony_lateral_edges_rule": "Los balcones de 12.24 x 2.78 m NO tienen paredes laterales ciegas en sus extremos exteriores: tienen baranda continua de vidrio laminado con esquina curva y retorno lateral de 2.78 m hacia los dormitorios. El único muro sólido en el balcón es el tabique divisorio central entre Unidad A y Unidad B donde apoya la parrilla."
    },
    "6_cocina_orientacion_horno_y_vinculo_balcon": {
        "dimensions_m": "3.39 x 4.09",
        "main_counter_and_upper_cabinet": "Sobre el tabique divisorio central (entre Unidad A y B, al fondo mirando desde el comedor): mesada con bacha doble y alacena superior de Nogal DE PUNTA A PUNTA sin huecos libres.",
        "island_and_stools": "Isla/barra de mármol Calacatta en cascada de 2.55 x 1.05 m paralela a la mesada de fondo, con 4 banquetas desayunador cómodas mirando hacia la cocina.",
        "oven_and_cooktop_wall": "Sobre el muro lateral derecho (que da la espalda a la Parrilla del balcón), la columna de horno y microondas empotrados (y anafe) está orientada mirando hacia el INTERIOR de la cocina (-X, hacia la izquierda / hacia el lavadero, perpendicular al comedor), NUNCA mirando de frente al comedor (ver 19_ref, 20_ref y A-05).",
        "balcony_separation_rule": "Entre la isla de cocina y el balcón existe el grueso MACHÓN ESTRUCTURAL EN 'T' y el muro de respaldo de la parrilla. La cocina NO se abre francamente al balcón: solo tiene una puerta-ventana corrediza controlada en el pasillo de trabajo detrás del machón en 'T' hacia el sector del asador."
    },
    "8_costanera_oclusion_escalera_paredon_anfiteatro_y_vista_rio": {
        "costanera_view_tower_base_occlusion": "Desde la Av. Costanera abajo (NPT -1.85 m), el frente inferior / Planta Baja y primeros niveles de Torre Edmon NUNCA se ven, porque están tapados por los 17.23 m de barranca vegetada y por las edificaciones bajas emplazadas sobre el Pasaje Peatonal Rocha (ver 02_ref y 04_ref).",
        "costanera_view_zigzag_stair": "La escalera peatonal pública en zig-zag nace como CONTINUACIÓN peatonal del eje de la Calle Beato Roque González (donde muere el cul-de-sac superior) y desciende por la barranca casi totalmente oculta (~85%) entre las plantas y árboles subtropicales.",
        "costanera_view_amphitheater_wall": "Desde la Av. Costanera abajo TAMPOCO se ven jamás las gradas del Anfiteatro Manuel Antonio Ramírez, ya que posee el GRAN PAREDÓN ESTRUCTURAL de hormigón (con el mural artístico basal) que soporta al escenario y cubre totalmente la olla de gradas desde abajo.",
        "river_boat_view_no_street_ramp": "PROHIBIDO inventar una bajada vehicular de la Calle Beato Roque González a la Costanera. Roque González termina arriba en la barranca (+17.23 m) en cul-de-sac; entre la Costanera y el lote superior hay una barranca continua vegetada y hacia el agua un talud de piedra basáltica de 1.50 a 2.50 m."
    },
    "9_terraza_piso_14_completa_y_piscina_en_T_sin_catarata": {
        "slab_footprint_m": "28.91 x 17.29",
        "deck_elevation_m": "+47.00 m sobre PB (+48.40 m desde calle inferior)",
        "pool_t_shape": {
            "front_channel_width_m": 25.00,
            "front_channel_depth_m": 1.16,
            "central_basin_width_m": 7.76,
            "central_basin_depth_m": 1.90,
            "overflow_rule": "Borde infinito al ras con canaleta perimetral silenciosa; PROHIBIDO representar agua cayendo como catarata por la fachada de los pisos inferiores."
        },
        "rooftop_sectors": {
            "gym_west_m2": 56.07,
            "central_core_m2": 63.88,
            "sum_east_m2": 44.17,
            "coffered_pergola": "Pérgola casetonada blanca de 57 viguetas y 5 columnas cilíndricas en sector Este/SUM",
            "twin_bbq_flues": "2 conductos metálicos negros (RootG229 y RootG230) en seco detrás de los soláriums (+51.12 m)",
            "machine_room_crown": "Sala de máquinas y tanques sobre el núcleo central llegando a +55.97 m sobre PB (+57.37 m s/calle inf.)"
        }
    },
    "10_traza_urbana_drone_y_depuracion_archivos_mal_nombrados": {
        "immutable_urban_topology": {
            "calle_beato_roque_gonzalez": "Corre Sur -> Norte por el flanco Este del edificio (N° 414) en pendiente descendente y muere en cul-de-sac contra el Pasaje Rocha (sin bajada vehicular a la Costanera).",
            "pasaje_peatonal_rocha": "Corre Este <-> Oeste por el frente Norte del edificio sobre el borde superior de la barranca, con casas bajas y densa arboleda que ocultan la PB desde abajo.",
            "escalera_zigzag": "Continuación peatonal del eje de Calle Beato Roque González bajando por la barranca entre vegetación tupida hasta la senda 'PARE' de la Costanera.",
            "lindero_sur_3_plantas": "Ocupa ~1/3 del ancho del lote sobre Roque González al Sur (PB ladrillo visto + 2 pisos altos crema con balcones verde oliva).",
            "arbol_patrimonial": "En la vereda de Roque González desplazado a la izquierda, cercano a la medianera Sur con el edificio pequeño de 3 plantas.",
            "lindero_norte_bajo": "Separado de los balcones por el fuelle de 5-6 m de la entrada vehicular y con techo muy por debajo del Piso 1°.",
            "anfiteatro_y_parque_paraguayo": "Al Este de Roque González: explanada superior, olla de 5 sectores de gradas mirando al NE, gran paredón estructural del escenario con mural hacia la Costanera, y Parque República del Paraguay al Sur/Sureste."
        },
        "brochure_misnamed_files_audit": [
            {"file": "01_ref_folleto_p01_img01.png", "wrong_label": "Portada", "true_content": "Planta Tipo 2D coloreada (Pisos 1° a 13°)"},
            {"file": "02_ref_ext_frente_costanera_1.png", "wrong_label": "Frente completo", "true_content": "Vista desde Costanera abajo: PB oculta por barranca/Rocha y balcones al río"},
            {"file": "04_ref_ext_esquina_anfiteatro.png", "wrong_label": "Esquina anfiteatro", "true_content": "Vista diurna desde Costanera abajo: PB oculta por vegetación de barranca"},
            {"file": "06_ref_ext_desde_costanera_2.png", "wrong_label": "Desde costanera 2", "true_content": "Vista real desde las GRADAS DEL ANFITEATRO: fachada lateral Este de frente y balcones a 90° hacia la derecha (río)"},
            {"file": "11_ref_hall_acceso_doble_altura_1.png", "wrong_label": "Interior Hall 1", "true_content": "Vista EXTERIOR peatonal del pórtico de entrada en Calle Beato Roque González"},
            {"file": "12_ref_hall_acceso_doble_altura_2.png", "wrong_label": "Interior Hall 2", "true_content": "Placa gráfica de texto ('Amplio Hall de Acceso') — NO es render 3D"},
            {"file": "13_ref_hall_recepcion_3.png", "wrong_label": "Interior Hall 3", "true_content": "Portada gráfica con logo 'Edmon' — NO es render 3D"},
            {"file": "17_ref_living_comedor_integrado_3.png", "wrong_label": "Living comedor 3", "true_content": "Vista EXTERIOR de acceso en Calle Beato Roque González (duplicado de 11_ref)"},
            {"file": "28_ref_sum_interior_parrilla_1.png", "wrong_label": "SUM interior 1", "true_content": "Interior del GIMNASIO (duplicado de 25_ref_gym_panoramico_1.png)"}
        ]
    }
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print("Saved complete V4.0 forensic probe:", OUT_JSON)
