import os
import json
import shutil
import subprocess

ROOT_EDMON = r"c:\Proyecto Antigravity Edmon"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
OBS_VAULT = r"C:\Boveda Obsidian\Boveda Obsidian"
OBS_EDMON = os.path.join(OBS_VAULT, "01 - Proyectos", "Torre Edmon Posadas")
OBS_V34 = os.path.join(OBS_EDMON, "Sistema_Conocimiento_V34")

# 1. Update SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json to V3.5
json_path = os.path.join(ROOT_EDMON, "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json")
data = json.load(open(json_path, "r", encoding="utf-8"))
data["version"] = "3.5.0-KIMI31-REDTEAM-CANONICAL"
data["last_updated"] = "2026-10-26T16:06:00-03:00"

data["drone_anfiteatro_costanera_v35"] = {
    "section": "Sección 11 (V3.5)",
    "source_folder": "Recursos/04_Fotografia_Dron_y_Renders/Drone_Anfiteatro_Costanera/",
    "ingested_files": [
        "videoframe_10875.png (960x540 - Vista cenital-oblicua amplia desde el Río Paraná mirando al Sur)",
        "videoframe_314.png (960x540 - Vista cenital-oblicua cercana de la olla del Anfiteatro, escenario y lote Oeste)",
        "watermarked_preview.mp4 (13.02s - Video aéreo de dron cenital-oblicuo en ascenso sobre el río y el Anfiteatro)",
        "stock-footage-posadas-argentina-the-iconic-anfiteatro-manuel-antonio-ramirez-amphitheater-stage.webm (14.53s - Travelling oblicuo bajo de dron frente al mural y escenario en la Costanera)",
        "images.jpg (Vista oblicua desde Av. Costanera hacia el mural basal, torre de ascensor y trasera curva del escenario)",
        "images (1).jpg (Vista interna desde las gradas superiores rojas/grises hacia el escenario trapezoidal y el Río Paraná)"
    ],
    "ten_morphological_invariants_anfiteatro_costanera": [
        "1. Río Paraná (aguas color bronce/azul) + Talud costero de piedra y tierra rojiza (~1,50 m de desnivel hasta el agua).",
        "2. Vereda paseo costero amplia con bicisenda, bancos y barandas + doble calzada de Av. Costanera con boulevard central de palmeras e iluminación en altura.",
        "3. Sendas peatonales blancas con inscripciones 'PARE' en ambos extremos del frente del Anfiteatro (la senda derecha/Oeste coincide con la bajada de la escalera zig-zag).",
        "4. Muro basal continuo sobre la vereda interna de la Costanera pintado de punta a punta con el MURAL ARTÍSTICO MULTICOLOR MISIONERO (fondo turquesa/verde selva, gran guitarra criolla roja a la izquierda, mate, flora, músicos y bailarines).",
        "5. Escalera peatonal Este (a la izquierda del mural) y TORRE VERTICAL PRISMÁTICA NEGRA CON FRANJA BLANCA del Ascensor Panorámico en el flanco izquierdo (Este) del escenario.",
        "6. Volumen posterior curvo del Escenario 'Alcibíades Alarcón' en dos niveles de galerías/camarines color gris pizarra azulado con columnas metálicas negras y segundo mural horizontal ocre-terracota debajo.",
        "7. Cubierta/terraza trapezoidal de borde curvo en gris pizarra del escenario con dos volúmenes técnicos simétricos en los extremos y puente central hacia las gradas.",
        "8. Olla de 5 sectores radiales de gradas en abanico de hormigón gris claro divididas por 4 escaleras radiales, con tramos y pasillos pintados en turquesa/verde agua y celeste.",
        "9. Coronamiento superior con letras blancas corpóreas 'ANFITEATRO' mirando hacia el Parque Paraguayo (vistas de espaldas como 'ORTAETIFNA' desde el río).",
        "10. Explanada Superior de tierra compactada/grava marrón al Suroeste de las gradas, con su muro de piedra mora/basalto al Sur y su portón de salida al Oeste hacia la calle Beato Roque González."
    ],
    "torre_edmon_normalized_coordinates_in_drone_frames": {
        "videoframe_10875_png": {
            "calle_beato_roque_gonzalez_axis": "X: 0.53 -> 0.63, Y: 0.00 -> 0.38 (pendiente descendente de Sur/arriba a Norte/abajo hacia la barranca, a la DERECHA del Anfiteatro)",
            "lindero_sur_3_plantas_parcela_17": "X: 0.57..0.66, Y: 0.01..0.15 (techo blanco rectangular y patio con pequeña piscina celeste)",
            "arbol_junto_a_medianera_izquierda": "X: 0.58..0.63, Y: 0.12..0.19 (en la vereda frente a la rampa peatonal izquierda y frente al portón del Anfiteatro)",
            "solar_torre_edmon_n414_21m": "X: 0.60..0.75, Y: 0.10..0.33 (frente de 21,00 m sobre Beato Roque González; los 13 balcones terraza de 12,24x2,78 m y la Piscina Infinita del Piso 14° miran de frente hacia el Río Paraná abajo-izquierda)",
            "lindero_norte_bajo_y_pasaje_rocha": "X: 0.68..0.78, Y: 0.25..0.38 (vivienda baja muy por debajo del Piso 1° + remate en Pasaje Rocha + bajada de escalera zig-zag hasta X: 0.76, Y: 0.56 en la Costanera)"
        }
    },
    "canonical_drone_cameras": {
        "CAM_DRONE_01_OBLICUA_BAJA_FRENTE_ANFITEATRO": "Dron a ~25-35 m de altura sobre el Río Paraná/Costanera mirando al Sur (basada en stock-footage...webm). El Anfiteatro ocupa el centro-izquierda (Este) con su mural multicolor, torre negra/blanca de ascensor, cuerpo curvo gris del escenario y 5 sectores de gradas; Torre Edmon se alza a la DERECHA (Oeste) por encima del barranco arbolado mostrando sus 13 balcones + Piso 14° S.U.M./Piscina Infinita hacia el río y su fachada Este hacia el Anfiteatro.",
        "CAM_DRONE_02_CENITAL_OBLICUA_ANFITEATRO_Y_LOTE_EDMON": "Dron a ~90-140 m de altura sobre el Río Paraná en picado oblicuo (-45° a -65°) mirando al Sur (basada en videoframe_10875.png / watermarked_preview.mp4). Muestra el Río Paraná abajo, la Costanera, el Anfiteatro en el centro, la Explanada Superior, la calle Beato Roque González a la derecha y Torre Edmon implantada en su solar exacto del cuadrante superior-derecho."
    },
    "technical_plate_07": "07_LAMINA_RELEVAMIENTO_DRONE_ANFITEATRO_COSTANERA_Y_LOTE_EDMON.png"
}

for jp in [json_path, os.path.join(BRAIN_DIR, "SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json")]:
    json.dump(data, open(jp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

print("Updated JSON to V3.5")
