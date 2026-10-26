import os

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
ROOT_DIR = r"c:\Proyecto Antigravity Edmon"
SEC10_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\kimi31_seccion10_vista_explanada_superior_anfiteatro.md"
BRAIN_DOC = os.path.join(BRAIN_DIR, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
ROOT_DOC = os.path.join(ROOT_DIR, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
HANDOVER_DOC = os.path.join(ROOT_DIR, "MASTER_HANDOVER_LLM_TORRE_EDMON.md")

with open(SEC10_PATH, "r", encoding="utf-8") as f:
    sec10_txt = f.read()

with open(BRAIN_DOC, "r", encoding="utf-8") as f:
    doc_txt = f.read()

# Update header version from V3.3 to V3.4 and embed Lamina 06
doc_txt = doc_txt.replace("V3.3", "V3.4")

addon_block = f"""

---

## SECCIÓN 10 (V3.4): ADQUISICIÓN FOTOGRAMÉTRICA DE LA VISTA AL FUTURO EDIFICIO TORRE EDMON DESDE LA EXPLANADA SUPERIOR DEL ANFITEATRO (`https://maps.app.goo.gl/tkwMtuNneZoYSkT46`)

![Lámina 06 (V3.4) — Vista al Futuro Edificio Torre Edmon desde la Explanada Superior del Anfiteatro Manuel A. Ramírez](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png)

![Fotograma Real Street View — Explanada Superior del Anfiteatro mirando hacia el acceso de Torre Edmon](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg)

{sec10_txt}
"""

if "SECCIÓN 10 (V3.4)" not in doc_txt:
    doc_txt += addon_block

with open(BRAIN_DOC, "w", encoding="utf-8") as f:
    f.write(doc_txt)
with open(ROOT_DOC, "w", encoding="utf-8") as f:
    f.write(doc_txt)

# Also update MASTER_HANDOVER_LLM_TORRE_EDMON.md
with open(HANDOVER_DOC, "r", encoding="utf-8") as f:
    ho_txt = f.read()

ho_addon = """

---

## 10. CÁMARA CANÓNICA EXTERIOR `CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO` (V3.4 — STREET VIEW VERIFICADO)
- **Enlace Google Maps Street View**: `https://maps.app.goo.gl/tkwMtuNneZoYSkT46` (Photo Sphere ID: `CIHM0ogKEICAgICEiuWC9wE`).
- **Coordenadas GPS de Cámara**: `Lat -27.3538357°, Lon -55.8935637°` (interior de la **Explanada Superior del Anfiteatro Manuel Antonio Ramírez**, a `~25 m` al Este del portón de salida sobre la calle Beato Roque González y a `~45-50 m` del frente de Torre Edmon `N° 414`).
- **Encuadre Tripartito Invariante**:
  1. **A la Izquierda (`Sur`, Parcela 17)**: En primer plano izquierdo, el césped y el muro de contención de piedra mora/basalto de la explanada; cruzando la calle, el **pequeño edificio de departamentos de 3 plantas** (`~8,2 m` de ancho, PB de ladrillo visto + 3 niveles de balcones corridos verde oliva claro y persianas de madera), cuya altura llega apenas al `~2°/3° piso` de Torre Edmon.
  2. **Al Centro (`Justo frente y cruzando el portón de salida a la calle`)**: En plano medio, el **portón metálico de rejas de salida a la calle Beato Roque González** flanqueado por muros bajos de ladrillo visto; cruzando la calle, **el gran árbol existente de copa frondosa emplazado al frente del edificio**, que filtra orgánicamente el basamento y los primeros 2-3 pisos; y emergiendo por detrás y muy por encima de la copa del árbol, el **Futuro Edificio Torre Edmon** (`PB de doble altura + 13 plantas iguales de departamentos + Piso 14° Terraza con S.U.M., Piscina Infinita y Gimnasio en el tope superior`), mostrando su fachada Este y el escorzo derecho (Norte) de sus 13 balcones terraza mirando al Río Paraná.
  3. **A la Derecha (`Norte/Este`)**: En primer plano y plano medio derecho, la rampa/vereda de hormigón de la explanada y **la parte superior de las gradas curvas del Anfiteatro Manuel Antonio Ramírez**, dejando ver entre los árboles de la barranca el brillo del **Río Paraná** al fondo a la derecha.
- **Activos de Referencia en el Repositorio**:
  - Fotograma base real: `Recursos/04_Fotografia_Dron_y_Renders/streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg`
  - Lámina Técnica 06: `06_LAMINA_VISTA_EXPLANADA_SUPERIOR_ANFITEATRO_STREETVIEW.png`
"""

if "CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO" not in ho_txt:
    ho_txt += ho_addon
    with open(HANDOVER_DOC, "w", encoding="utf-8") as f:
        f.write(ho_txt)

print("Updated ESTUDIO_PROFUNDO (V3.4):", len(doc_txt), "chars; and MASTER_HANDOVER_LLM_TORRE_EDMON.md")
