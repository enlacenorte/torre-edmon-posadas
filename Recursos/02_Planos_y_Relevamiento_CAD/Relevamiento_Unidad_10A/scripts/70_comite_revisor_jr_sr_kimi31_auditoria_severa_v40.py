import os
import json
import base64
import requests

BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
AUDIT_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"
os.makedirs(AUDIT_DIR, exist_ok=True)

def encode_img(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

img_a05 = encode_img(os.path.join(BRAIN_DIR, "prev_a05_full.jpg"))
img_ext = encode_img(os.path.join(BRAIN_DIR, "zoom_brochure_ext_hall.jpg"))
img_int = encode_img(os.path.join(BRAIN_DIR, "zoom_brochure_int_rooftop.jpg"))
img_v36 = encode_img(os.path.join(BRAIN_DIR, "09_LAMINA_CATALOGO_16_RENDERS_CANONICOS_V36_preview.jpg"))

with open(os.path.join(AUDIT_DIR, "sonda_forense_10_puntos_v40.json"), "r", encoding="utf-8") as f:
    sonda_data = json.load(f)

PROMPT = f"""Eres **Kimi 3.1 (kimi-k2.5 Multimodal Thinking)** actuando como el **COMITÉ REVISOR MULTIDISCIPLINARIO JUNIOR + SENIOR (8 Especialistas en 4 Pares)** convocado de urgencia por el Director del Proyecto **Torre Edmon / Fideicomiso Costa Posadas** para realizar una **AUDITORÍA SEVERA, IMPIADOSA Y ESTRICTA** del sistema de conocimiento y de los errores detectados en los renders `V3.6`, con el mandato explícito de **NO regenerar renders a tontas y locas**, sino **depurar el sistema y establecer un SISTEMA DE LA VERDAD Y RAG ESTRICTO (`V4.0`) + PIPELINE DETERMINISTA BLENDER 4.2** que sea **LEY INQUEBRANTABLE** ante cualquier generación futura.

### COMPOSICIÓN DEL COMITÉ REVISOR (4 PARES JUNIOR + SENIOR)
1. **Comisión de Arquitectura (Arquitecto Junior + Arquitecto Senior)**:
   - Junior: releva cotas vectoriales de `PLANTA_TIPO_OFICIAL_A05.pdf`, `kury_clean.dxf` y `Costa Posadas-Modelo 3D.skp`.
   - Senior: audita y dicta ley sobre alturas reales piso por piso, plomo vertical de balcones, distancia real entre ascensores en Hall PB y Planta Tipo, layout exacto de Master Bedroom (`A-05` y `23_ref`), y layout exacto de Cocina (`A-05`, `19_ref`, `20_ref`), orientación del horno y vínculo real con el balcón.
2. **Comisión de Agrimensura y Topografía (Agrimensor Junior + Agrimensor Senior)**:
   - Junior: releva rumbos geodésicos (`47,1° NE` frente al Río/Pasaje Rocha vs. `137,1° SE` lateral sobre Calle Beato Roque González N° 414), cotas de barranca (`+17,23 m`), pendientes de calle y límites parcelarios (`Sección 01, Chacra 166, Manzana 214`).
   - Senior: audita y dicta ley sobre conos visuales desde el Anfiteatro (por qué los balcones miran a la derecha hacia el río y jamás de frente al Anfiteatro), cul-de-sac de Roque González sin bajada vehicular a la Costanera, y trazado inmutable de Calle Rocha, Calle Beato Roque González, edificio vecino de 3 plantas, escalera zig-zag y Parque Paraguayo en tomas de dron.
3. **Comisión de Paisajismo y Morfología Urbana (Paisajista Junior + Paisajista Senior)**:
   - Junior: releva la masa arbórea subtropical de la barranca, las casas bajas sobre Pasaje Rocha y el paredón basal del Anfiteatro Manuel Antonio Ramírez.
   - Senior: audita y dicta ley sobre la **oclusión visual obligatoria desde la Costanera** (el basamento y los primeros niveles del edificio están totalmente tapados por las plantas de la barranca y las edificaciones bajas sobre Pasaje Rocha; la escalera en zig-zag es continuación de Roque González y queda prácticamente oculta por el verde; las gradas del Anfiteatro NUNCA se ven desde la Costanera porque las cubre el gran paredón estructural con mural que soporta el escenario).
4. **Comisión de Diseño Gráfico, Blender 3D y Sistemas RAG (Diseñador/3D Junior + Diseñador/3D Senior)**:
   - Junior: audita el catálogo de 30 archivos de `Catalogo_Renders_Referencia_Folleto` (detectando los archivos con nombres invertidos/erróneos) y las alucinaciones de difusión 2D en la terraza (piscina tipo "catarata", "media terraza", balcones inclinados tipo crucero).
   - Senior: diseña la arquitectura del **Sistema de la Verdad `V4.0` (RAG Estricto + Blender 4.2 Headless Pass Generator + Compuerta Programática `rag_strict_gate_v40.py`)** y especifica las herramientas deterministas en Blender (`sketchup_importer`, `bpy` camera frustum lock, depth/normal/clay passes, validación geométrica).

---

### DATOS MATEMÁTICOS EXTRAÍDOS POR LA SONDA FORENSE (`sonda_forense_10_puntos_v40.json`)
```json
{json.dumps(sonda_data, indent=2, ensure_ascii=False)}
```

Además, la sonda en `skp_pb_hall_fachada_items.json` y `g234_terraza_inventario.json` demostró matemáticamente que:
- En el Hall de Planta Baja (`Z_SKP = 15,38 .. 20,61 m`) y en toda la torre:
  - **Ascensor 1 (Unidad A, `RootG93` / `G6`)** está en `U = 18,62 .. 20,86 m`, `V = 7,81 .. 10,05 m`.
  - **Ascensor 2 (Unidad B, `RootG214` / `G25`)** está en `U = 7,37 .. 9,60 m`, `V = 7,82 .. 10,05 m`.
  - Entre ambos pasadizos de ascensor corre el **muro continuo `RootG213` de `9,02 metros` de largo (`U = 9,60 .. 18,62 m`)** (`11,25 m` entre ejes de ascensores), donde se ubica la recepción/estar del Hall, mientras que el **3° Ascensor (Servicio/Camillero)** y la **Caja de Escalera (`RootG100`)** están detrás del muro central en `V = 4,13 .. 6,73 m`. ¡Jamás hay dos puertas de ascensor pegadas a 30 cm en el Hall!

---

### LOS 10 ERRORES CRÍTICOS DETECTADOS POR EL USUARIO QUE DEBEN SER AUDITADOS Y CONVERTIDOS EN LEY RAG ESTRICTA (`V4.0`)

1. **Altura del edificio mal estimada (RECALCULAR ALTURA)**:
   - Es una Planta Baja de doble altura (`+5,62 m` sobre `±0,00 m` / `+7,02 m` desde el acceso vehicular inferior en `-1,40 m`; o `+9,08 m` en plano Kuri `180220`) + **13 plantas iguales de departamentos** (`13 × 3,06 m = 39,78 m`) + **lo edificado en la terraza Piso 14°** (`2,03 m` de losa/sub-base de piscina hasta deck `+47,00 m` + `3,59 m` de pabellones de Gym/SUM/Pérgola hasta `+50,58 m` + `4,13 m` de conductos negros hasta `+51,12 m` + **`8,98 m` sobre deck de Sala de Máquinas y Tanques `G26` hasta `+55,97 m ≈ 56,00 m` sobre PB** / **`+57,37 m` desde cota vehicular inferior** / **`+73,20 m` sobre Costanera y Río Paraná**).
2. **Corregir los balcones inclinados / escalonados**:
   - Las 13 plantas de departamentos (`Pisos 1° a 13°`) son 100% idénticas en planta y están a **plomo vertical absoluto (`0,00°` de inclinación)**. Purgar toda mención a "retranqueos en pisos 11-13" o balcones escalonados tipo crucero.
3. **¿Los ascensores en el Hall están así de cercanos?**:
   - Corrección radical: `RootG93` (Ascensor Unidad A) y `RootG214` (Ascensor Unidad B) están separados por **`9,02 metros` libres (`11,25 m` entre ejes)** unidos por el muro `RootG213` del Hall; en Planta Tipo (`A-05`) entre ambos están los 2 Toilettes y los 2 Lavaderos (`8,54 m` a `9,02 m`), y el ascensor de servicio está atrás junto a la escalera.
4. **La habitación Master Bedroom no tiene esa disposición y el ventanal no cubre completo la pared**:
   - En `PLANTA_TIPO_OFICIAL_A05.pdf` y `23_ref_master_suite_dormitorio_principal.png`: el Dormitorio en Suite (`6,24 × 3,33 m`) NO tiene balcón ni ventanal de pared a pared. En el muro exterior de `3,33 m` tiene una **ventana centrada de `~1,80 × 1,50 m` (`54%` del muro)** con mochetas de mampostería a ambos lados. El respaldar de la cama King apoya contra el tabique del baño en suite (derecha en `23_ref`), el mueble de TV está en la pared opuesta (izquierda en `23_ref`), y el vestidor pasante (`2,29 m`) está hacia el interior antes del baño.
5. **¿Balcones con vista al Anfiteatro y paredes laterales?**:
   - Los balcones corridos (`12,24 × 2,78 m`) miran frontalmente al **Río Paraná (`47,1° NE`)**, NO al Anfiteatro (que queda al Este `137,1° SE`). Además, en sus extremos exteriores los balcones **NO tienen paredes laterales ciegas**: tienen baranda de vidrio laminado continua con esquina curva y retorno lateral de `2,78 m` (`05_ref`, `22_ref`). El único muro sólido es el tabique divisorio central entre Unidad A y B donde apoya la parrilla.
6. **La cocina en ningún caso se comunica así con el balcón y además el horno está orientado de otra forma**:
   - En `A-05`, `19_ref` y `20_ref`: la cocina (`3,39 × 4,09 m`) tiene la mesada principal y la alacena superior de punta a punta sobre el tabique divisorio central (entre A y B), y la isla/barra desayunadora paralela hacia el comedor. Sobre el muro que da la espalda a la parrilla del balcón (a la derecha mirando desde el comedor), la columna de **horno y microondas (y/o anafe) está orientada mirando hacia el INTERIOR de la cocina (hacia la izquierda / hacia el lavadero, perpendicular al comedor)**, jamás de frente al comedor. Y entre la cocina y el balcón existe el **grueso machón estructural en "T"** y el muro de respaldo de la parrilla (con una puerta-ventana corrediza controlada en el pasillo entre isla y mesada, nunca toda la cocina abierta al balcón).
7. **La vista frontal desde el Anfiteatro está mostrando balcones fuera de la orientación frontal del río**:
   - Como demuestra `06_ref_detalle_arquitectonico_balcones_y_carpinterias.png` (que es la verdadera vista desde las gradas del Anfiteatro), al mirar hacia Torre Edmon desde el Anfiteatro (mirando de Este a Oeste cruzando Calle Beato Roque González), se ve de frente la **fachada lateral Este (de acceso y ventanas de dormitorios/estar)**, mientras que los **balcones de `12,24 m` apuntan hacia la DERECHA (Norte/Noreste, hacia el Río Paraná), viéndose de perfil/escorzo lateral**, jamás de frente hacia el Anfiteatro.
8. **Vista desde la Costanera (oclusión de base, escalera oculta y paredón del Anfiteatro) + Vista desde el Río (falsa bajada vehicular)**:
   - **8a (Desde Costanera)**: Como confirman `02_ref` y `04_ref`, desde la Av. Costanera abajo **NUNCA se ve el frente inferior / Planta Baja de Torre Edmon**, porque está tapado por la densa vegetación de la barranca (`17,23 m`) y las edificaciones bajas sobre el Pasaje Peatonal Rocha (solo asoman los pisos medios y altos por encima de la copa de los árboles). La **escalera en zig-zag** es la continuación peatonal de Calle Beato Roque González y desde abajo **prácticamente no se ve por las plantas y el verde**. Y desde la Costanera **TAMPOCO se ven jamás las gradas del Anfiteatro**, porque el Anfiteatro posee sobre la Costanera el **gran paredón de hormigón (con el mural artístico) de la estructura que soporta al escenario**, el cual tapa totalmente las gradas desde abajo.
   - **8b (Desde Embarcación en el Río)**: **NO existe ninguna bajada vehicular** de la Calle Beato Roque González a la Costanera; Roque González muere arriba en la barranca en un cul-de-sac a `+17,23 m`.
9. **La vista aérea de la terraza es calamitosa (balcones inclinados, agua como catarata y media terraza)**:
   - La terraza Piso 14° (`G234`, `28,91 × 17,29 m`, `NPT +47,00 m`) ocupa la planta completa con balcones inferiores 100% verticales, piscina panorámica en "T" de `25,00 m` de frente con **desborde infinito silencioso al ras del borde** (PROHIBIDO dibujar agua cayendo como catarata por la fachada), 2 islas de solárium con 8 reposeras, los 2 conductos negros `RootG229/G230`, pérgola casetonada de 57 viguetas y 5 columnas cilíndricas, Pabellón Oeste de Gym (`56,07 m²`), Núcleo Central (`63,88 m²`) con Sala de Máquinas arriba (`+55,97 m`), y Pabellón Este de SUM (`44,17 m²`).
10. **En la vista de dron se modificó toda la disposición de Calle Rocha, Calle Roque González, edificio vecino, diseño de Costanera, Parque Paraguayo y escalera**:
   - Establecer las coordenadas geodésicas y vectoriales inmutables del masterplan aéreo para que en Blender 3D y en el RAG estricto la traza urbana sea 100% fija e inalterable.

---

### ESTRUCTURA OBLIGATORIA DE TU DICTAMEN (`Markdown Exhaustivo y Riguroso`)
Redacta el documento técnico completo dividido en:
1. **ACTA DEL COMITÉ REVISOR MULTIDISCIPLINARIO JUNIOR + SENIOR (Las 4 Comisiones: Arquitectura, Agrimensura, Paisajismo y Diseño Gráfico/3D/RAG)**: Diagnóstico cruzado Junior vs. Senior de por qué ocurrieron los fallos y dictamen técnico severo.
2. **AUDITORÍA FORENSE Y LEY MATEMÁTICA DE LOS 10 PUNTOS CRÍTICOS (Puntos 1 al 10)**: Tabla y desarrollo exhaustivo punto por punto con cotas exactas en metros, coordenadas `(U, V, Z)` de SketchUp/Blender y `(X, Y)` de CAD `A-05`. Incluye el **Recálculo Oficial Definitivo de la Altura de Torre Edmon** nivel por nivel.
3. **DEPURACIÓN DEL CATÁLOGO DE 30 REFERENCIAS (`Catalogo_Renders_Referencia_Folleto`)**: Tabla de re-indexación semántica que corrige los nombres engañosos de los archivos (`01_ref`, `02_ref`, `04_ref`, `06_ref`, `08_ref`, `11_ref`, `12_ref`, `13_ref`, `17_ref`, `28_ref`, etc.) para que ningún script vuelva a cargar una referencia equivocada.
4. **ARQUITECTURA DEL SISTEMA DE LA VERDAD `V4.0`: RAG ESTRICTO + MOTOR DETERMINISTA BLENDER 4.2 + COMPUERTA `rag_strict_gate_v40.py` + HERRAMIENTAS OPEN-SOURCE**:
   - Cómo el modelo 3D en Blender 4.2 (`costa_posadas_base.blend` / `edificio_edmond_cad_exacto_v2.blend` / `terraza_piso14_cad_exacto.blend` + `bpy`) gobierna el 100% de la geometría, cámaras, alturas y oclusiones (incluyendo volúmenes de oclusión de vegetación/casas en Rocha y paredón del escenario del Anfiteatro).
   - Reglas de bloqueo duro (`Hard Locks V4.0`) que todo prompt o pase 3D debe aprobar antes de cualquier renderizado futuro.
"""

api_key = os.getenv("OPENROUTER_API_KEY")
r = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    json={
        "model": "moonshotai/kimi-k2.5",
        "temperature": 0.2,
        "max_tokens": 16000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_a05}"}},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_ext}"}},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_int}"}},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_v36}"}},
                    {"type": "text", "text": PROMPT},
                ],
            }
        ],
    },
    timeout=300,
)

print("Status:", r.status_code)
j = r.json()
msg = j["choices"][0]["message"]
content = msg.get("content", "")
reasoning = msg.get("reasoning", "") or msg.get("reasoning_content", "")

out_md = os.path.join(AUDIT_DIR, "kimi31_seccion14_comite_jr_sr_auditoria_severa_y_rag_estricto_v40.md")
with open(out_md, "w", encoding="utf-8") as f:
    if reasoning:
        f.write("> **Razonamiento Interno del Comité Revisor Kimi 3.1 (`kimi-k2.5`)**:\n>\n")
        for line in reasoning.splitlines():
            f.write(f"> {line}\n")
        f.write("\n---\n\n")
    f.write(content)

print("Saved:", out_md, "chars:", len(content), "reasoning chars:", len(reasoning))
