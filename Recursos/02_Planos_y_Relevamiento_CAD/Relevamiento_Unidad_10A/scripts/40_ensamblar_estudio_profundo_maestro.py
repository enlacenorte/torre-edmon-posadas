import os

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_AUD_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"

with open(os.path.join(REPO_AUD_DIR, "kimi31_estudio_profundo_y_sistema_conocimiento.md"), "r", encoding="utf-8") as f:
    kimi_base = f.read().replace("\r\n", "\n")

with open(os.path.join(REPO_AUD_DIR, "kimi31_adenda_7_correcciones_urbanas_y_edificio.md"), "r", encoding="utf-8") as f:
    kimi_sec7 = f.read().replace("\r\n", "\n")

with open(os.path.join(REPO_AUD_DIR, "kimi31_seccion8_medidas_a05_optica_y_cocina_ultraluxury.md"), "r", encoding="utf-8") as f:
    kimi_sec8 = f.read().replace("\r\n", "\n")

with open(os.path.join(REPO_AUD_DIR, "kimi31_seccion9_fotogrametria_lindero_sur_y_despeje_lindero_norte.md"), "r", encoding="utf-8") as f:
    kimi_sec9 = f.read().replace("\r\n", "\n")

header = """# ESTUDIO PROFUNDO RED-TEAM SENIOR (KIMI 3.1 PRO) Y SISTEMA ROBUSTO DE CONOCIMIENTO — PROYECTO TORRE EDMON (V3.3 CANÓNICA)
**Fecha de Emisión:** 26 de Octubre de 2026 | **Estado:** V3.3 — Fotogrametría del Edificio Lindero Sur (`PB Ladrillo + 3 Pisos Balcón Corrido`), Despeje Horizontal y Altimétrico de la Vivienda Lindera Norte (`0% obstáculo al Piso 1°`), Exactitud `A05` (`13,60 m`) y Estándar Ultra-Luxury
**Órgano Auditor:** Red-Team Multidisciplinario Senior (Kimi 3.1 Pro + Motor Forense CAD/BIM/Geotécnico)
**Base de Datos Estructurada Activa:** [`SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json`](file:///c:/Proyecto%20Antigravity%20Edmon/SISTEMA_CONOCIMIENTO_MAESTRO_TORRE_EDMON.json)
**Catálogo Visual Depurado (30 Archivos):** [`CATALOGO_RENDERS_REFERENCIA_FOLLETO.md`](file:///c:/Proyecto%20Antigravity%20Edmon/CATALOGO_RENDERS_REFERENCIA_FOLLETO.md)

---

## LÁMINAS TÉCNICAS DE EVIDENCIA PRIMARIA Y CONCILIACIÓN ARQUITECTÓNICA (V3.3)

````carousel
![Lámina 04 (V3.3 Corregida) — Fotogrametría y Morfología Real del Edificio Lindero Sur (PB Ladrillo Visto + Portón Madera + 3 Pisos de Balcones Corridos Verde Oliva y Persianas), Fuelle Horizontal del Acceso Vehicular (~5,5 m) y Vivienda Lindera Norte ubicada Más Abajo en la Pendiente sin Obstaculizar los Balcones del Piso 1°](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/04_LAMINA_ESTUDIO_BARRIO_LINDEROS_BARRANCA_Y_SIGHTLINES.png)
<!-- slide -->
![Fotografía Real de Campo Subida por el Usuario — Edificio del Lindero Izquierdo Sur (Parcela 17) y Pendiente Descendente de Calle Beato Roque González hacia el Norte](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg)
<!-- slide -->
![Lámina 05 (V3.2 Corregida) — Exactitud de Medidas A05 (13,60 m frente social integrado, 6,18 m profundidad en comedor/recepción, 3,39 × 4,09 m en cocina), Alacena Superior de Punta a Punta sin espacios libres, Isla Calacatta de 2,55 m para 4 Banquetas Cómodas, Óptica Gran Angular 24–28 mm y Estándar Ultra-Luxury Poliform/Boffi/Dreamina](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/05_LAMINA_ANATOMIA_FIEL_COCINA_10A_Y_ESTANDAR_DREAMINA_LUXURY.png)
<!-- slide -->
![Lámina 01 — Relevamiento Integral de Planta Tipo Oficial: Unidades A y B + Núcleo de Servicio](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/01_LAMINA_PLANTA_TIPO_AMBAS_UNIDADES_Y_SERVICIO.png)
<!-- slide -->
![Lámina 02 — Relevamiento Integral de la Fachada de Acceso sobre Calle Beato Roque González N° 414: Escalinata, Hall y Cocheras](C:/Users/enlac.DESKTOP-21V7ONG/.gemini/antigravity/brain/fe35263d-aa82-454e-a7eb-a80e7e6970bf/02_LAMINA_FACHADA_ESCALINATA_Y_ACCESO_VEHICULAR.png)
````

---

"""

full_doc = header + kimi_sec9 + "\n\n---\n\n" + kimi_sec8 + "\n\n---\n\n" + kimi_sec7 + "\n\n---\n\n" + kimi_base

art_path = os.path.join(OUT_DIR, "ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md")
repo_path = r"c:\Proyecto Antigravity Edmon\ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"

with open(art_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(full_doc)
with open(repo_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(full_doc)

print("Ensamblado V3.3 completo:", len(full_doc), "caracteres.")
