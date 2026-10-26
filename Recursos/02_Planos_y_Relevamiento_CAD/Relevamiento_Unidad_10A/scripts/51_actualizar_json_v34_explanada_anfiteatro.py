import os
import json

JSON_PATH = r"c:\Proyecto Antigravity Edmon\SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json"
BRAIN_JSON = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf\SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json"

with open(JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

data["version"] = "3.4.0-KIMI31-REDTEAM-CANONICAL"
data["last_updated"] = "2026-10-26T15:14:00-03:00"

data["cam_ext_02_explanada_superior_anfiteatro"] = {
    "camera_id": "CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO",
    "source_streetview_short_url": "https://maps.app.goo.gl/tkwMtuNneZoYSkT46",
    "source_photosphere_id": "CIHM0ogKEICAgICEiuWC9wE",
    "gps_coordinates": {
        "lat": -27.3538357,
        "lon": -55.8935637,
        "location_description": "Interior de la Explanada Superior del Anfiteatro Manuel Antonio Ramírez ( ~25 m al Este del portón de salida a Calle Beato Roque González, frente a la entrada de Torre Edmon N° 414)"
    },
    "optical_parameters": {
        "yaw_heading_deg": "292.0 a 312.4 (mirando al Oeste-Noroeste hacia el frente de Torre Edmon)",
        "pitch_deg": "+16.38 a +22.0 (inclinación ascendente para cubrir los 14 niveles)",
        "recommended_archviz_lens": "20mm - 24mm Full-Frame Tilt-Shift (Vertical Shift +10mm a +12mm para verticales paralelas de los 14 niveles)",
        "distance_to_exit_gate_m": 25.0,
        "distance_to_torre_edmon_front_m": 45.0,
        "sun_lighting_in_streetview": "Hora dorada vespertina (Sol al Oeste/Noroeste detrás de Torre Edmon, generando contraluz cálido en la copa del árbol y bordes de losas)"
    },
    "tripartite_composition_invariants": {
        "left_south": "En primer plano izquierdo: césped y muro de contención de piedra mora/basalto con coronamiento de ladrillo de la explanada. Cruzando la calle a la izquierda (Sur, Parcela 17): el pequeño edificio de departamentos de 3 plantas (~8,2 m de ancho, PB ladrillo visto + 3 pisos de balcones corridos verde oliva claro y persianas de madera), cuya altura llega solo hasta el ~2°/3° piso de Torre Edmon.",
        "center_front": "En plano medio central: el portón metálico de rejas de salida a la calle Beato Roque González flanqueado por muros bajos de ladrillo visto. Justo al frente y cruzando el portón sobre la vereda del edificio: el GRAN ÁRBOL existente de copa frondosa emplazado frente a la entrada de Torre Edmon (que filtra orgánicamente el basamento y los primeros 2-3 niveles). Por detrás y muy por encima de la copa del árbol: emerge imponente el fuste de 13 plantas iguales de departamentos (Pisos 1° a 13°) y el remate del Piso 14° (Terraza S.U.M., Piscina Infinita y Gimnasio) en el tope superior.",
        "right_north_east": "En primer plano y plano medio derecho: la rampa/vereda de hormigón de la explanada, su parapeto gris bajo y, pegada a la derecha, la PARTE SUPERIOR DE LAS GRADAS curvas del Anfiteatro Manuel Antonio Ramírez descendiendo hacia el escenario, dejando ver entre los árboles de la barranca el brillo del Río Paraná al fondo a la derecha. Más abajo en la calle Beato Roque González (derecha/Norte): la vivienda baja de 2 plantas queda oculta/muy por debajo del Piso 1° sin obstaculizar jamás los balcones."
    },
    "reference_assets": {
        "streetview_full_jpg": "Recursos/04_Fotografia_Dron_y_Renders/streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg",
        "streetview_balanced_jpg": "Recursos/04_Fotografia_Dron_y_Renders/streetview_anfiteatro_balanced_ya292_pi22_fo90.jpg",
        "technical_plate_06": "06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png"
    }
}

with open(JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
with open(BRAIN_JSON, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("Updated SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json to V3.4")
