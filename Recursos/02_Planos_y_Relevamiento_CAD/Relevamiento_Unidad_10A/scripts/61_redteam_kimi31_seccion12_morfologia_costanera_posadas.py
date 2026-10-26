import os
import sys

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
import kimi_agent

OUT_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
os.makedirs(OUT_DIR, exist_ok=True)

PROMPT = """Eres el Director Técnico del Red-Team Senior de Diseño Urbano, Paisajismo y Visualización Arquitectónica para el proyecto **Torre Edmon (Fideicomiso Costa Posadas, Posadas, Misiones)**.

El comitente nos provee **11 fotografías reales de la Av. Costanera de Posadas** en las proximidades del proyecto (alojadas en `Recursos/04_Fotografia_Dron_y_Renders/Costanera_Posadas_Real/`) para que adquieras e incorpores en el **Sistema Maestro de Conocimiento (`V3.6 — Sección 12`)** toda la morfología, materiales, diseño constructivo, mobiliario urbano, iluminación y vistas reales de la Costanera, de modo que todo render o video futuro se ajuste 100% a la realidad física.

### INVENTARIO FORENSE VERIFICADO DE LAS 11 IMÁGENES DE LA CARPETA `costanera`

1. **`caption.jpg` (1024×768), `68ea5dc2884e0__800x800.webp` (800×600), `images (1).jpg`, `images (5).jpg` e `images.jpg` — Diseño Exacto del Paseo Costero, Solado, Bicisenda, Bancos, Farolas y Baranda**:
   - **Solado Peatonal Identitario (Vereda Ancha sobre el Río)**:
     - Compuesto por **baldosas calcáreas estriadas antideslizantes (tipo vainillas/panes acanalados) en color ROJO TERRACOTA / LADRILLO MISIONERO**, que conforman el paño base, combinadas con **grandes guardas rectangulares concéntricas en baldosas color CREMA / BLANCO HUESO** y fajas transversales divisorias en gris oscuro.
   - **Senda de Bicicletas (Bicisenda) y Cazuelas de Arbolado (`caption.jpg`)**:
     - Entre el solado peatonal terracota/crema y el cordón de la calzada vehicular corre la **bicisenda pintada en color VERDE** con líneas blancas discontinuas, flanqueada por **cazuelas cuadradas de césped** donde se implantan árboles jóvenes de copa aparasolada (`chivatos / flamboyanes / jacarandás`) y cartelería vertical informativa blanca.
   - **Mobiliario Urbano (`caption.jpg`, `68ea5dc2884e0__800x800.webp`)**:
     - **Bancos del paseo costero**: Bancos dobles/simples con asiento y respaldo de **listones horizontales de madera pintada en negro/marrón muy oscuro**, sostenidos por **dos patas cilíndricas cortas de hormigón/metal pintadas de blanco/gris claro**, orientados mirando hacia el Río Paraná (y alternados con bancos premoldeados de hormigón visto).
   - **Iluminación Peatonal e Iluminación Vial (`caption.jpg`, `68ea5dc2884e0__800x800.webp`, `images (5).jpg`, `images.jpg`)**:
     - **Farolas peatonales sobre la vereda costera**: Columnas cilíndricas metálicas de `~3,20–3,50 m` de altura pintadas en **VERDE OSCURO (`verde inglés municipal`)**, rematadas por una **luminaria troncocónica invertida con difusor blanco/transparente y sombrero circular superior oscuro** (emitiendo luz cálida/blanca al crepúsculo).
     - **Columnas viales altas en el boulevard central**: Postes metálicos altos (`~9–11 m`) de doble brazo curvo en `"V"` pintados en verde/gris.
   - **Baranda Costera (`2472_1322098044.jpg`, `caption.jpg`, `68ea5dc2884e0__800x800.webp`, `images (5).jpg`)**:
     - Montada sobre un **zócalo/cordón continuo de hormigón de `~15–20 cm` de alto** al borde del paseo.
     - Presenta dos variantes reales contiguas en el tramo:
       - **Tipo A (Clásica Costanera - `2472_1322098044.jpg`, `caption.jpg`, `images (5).jpg`)**: Parantes cortos inclinados hacia el interior del paseo, **ancho pasamanos superior plano de madera dura / hormigón gris** y **2 a 3 caños horizontales intermedios**.
       - **Tipo B (Metálica Gris Claro - `68ea5dc2884e0__800x800.webp`)**: Parantes rectangulares de acero abulonados al cordón de hormigón con pasamanos tubular redondo y **3 caños horizontales intermedios pintados en gris aluminio/galvanizado**.

2. **`68ea5dc2884e0__800x800.webp` y `2472_1322098044.jpg` — Morfología y Materiales del Talud Costero hacia el Río Paraná (`1,50 m a 2,50 m` de desnivel)**:
   - Entre el cordón de la baranda y el pelo de agua del Río Paraná existe un **talud inclinado (`~30°–35°`, con un desnivel vertical de `1,50 m a 2,50 m`)** que nunca permite que el agua toque el nivel de la vereda.
   - El talud combina dos materialidades reales:
     - **Enrocado / Escollera de Piedra Basáltica Negra-Gris Oscura Partida (`piedra mora angular suelta con vegetación rastrera verde entre las rocas` — `68ea5dc2884e0__800x800.webp`)**.
     - **Revestimiento de Bloques Articulados de Hormigón en Pendiente (`manta continua de adoquines/bloques de hormigón color ocre-tierra con paños de césped y escalinatas técnicas integradas` — `2472_1322098044.jpg` y fondo de `68ea5dc2884e0__800x800.webp`)**.

3. **`images (2).jpg`, `images (3).jpg`, `images (4).jpg`, `images (6).jpg` y `video_preview_0000.avif` — Sección Vial Completa, Curvas Sinuosas, Barranca con Lapachos Rosados y Vistas Lejanas**:
   - **Sección Transversal de 7 Franjas (de Sur/Barranca a Norte/Río)**:
     1. **Barranca natural vegetada** con pasto verde, afloramientos de piedra basáltica y **árboles de Lapacho Rosado en flor (`images (2).jpg`, `images (4).jpg`, `images (6).jpg`)** + **vereda interna angosta (`~1,20–1,50 m`)** con cordón amarillo al pie del talud/mural del Anfiteatro.
     2. **Calzada Sur (mano hacia el Este/Centro)**: 2 carriles de asfalto gris oscuro con línea divisoria blanca discontinua.
     3. **Boulevard Central Parquizado (`~2,00–3,00 m` de ancho)**: Cordones perimetrales pintados en **amarillo vial**, césped verde, **hilera de palmeras jóvenes (`Pindó / Imperiales`)**, arbustos bajos y columnas altas de alumbrado de doble brazo en `"V"`.
     4. **Calzada Norte (mano hacia el Oeste/Puente) + Dársenas de Estacionamiento**: 2 carriles de circulación más franja de estacionamiento de vehículos junto al paseo costero (`68ea5dc2884e0__800x800.webp`, `images (2).jpg`, `images (3).jpg`).
     5. **Franja de Bicisenda Verde + Cazuelas de Árboles + Bancos**.
     6. **Vereda Paseo Costero Amplia (`~3,50–4,50 m`)** en baldosas calcáreas **rojo terracota con guardas rectangulares crema**, farolas peatonales verdes y baranda continua.
     7. **Talud Costero (`1,50–2,50 m` de desnivel)** de bloques articulados de hormigón ocre y escollera de piedra basáltica oscura hasta el **Río Paraná**.
   - **Hitos Visuales en el Horizonte Costero**:
     - Mirando hacia el Oeste/Suroeste por la Costanera (`caption.jpg`): se divisa a lo lejos sobre el agua la silueta blanca atirantada del **Puente Internacional San Roque González de Santa Cruz**.
     - Mirando desde el Río hacia el Sur (`video_preview_0000.avif`): el Anfiteatro Manuel Antonio Ramírez en el centro de la barranca, el skyline de edificios altos de Villa Sarita detrás del Parque Paraguayo a la izquierda, y el solar de **Torre Edmon** sobre la barranca a la derecha (Oeste).

---

### TAREA DEL RED-TEAM KIMI 3.1 PRO (Generar `Sección 12 — V3.6` concisa, técnica y 100% completa en Markdown)

1. **12.1 Perfil Transversal Constructivo y Materialidad Exacta de las 7 Franjas de la Costanera de Posadas**:
   - Tabla técnica especificando ancho aproximado, materiales, colores HEX/PBR, texturas y prohibiciones anti-slop para cada una de las 7 franjas desde el pie de la barranca hasta el agua del Río Paraná.
2. **12.2 Catálogo de Materiales, Solados, Mobiliario e Iluminación Identitaria (`PBR & Prompting Tokens`)**:
   - Especificación exacta de: (a) Baldosas calcáreas estriadas rojo terracota (`#A8483B`) con guardas rectangulares crema (`#E2D8C5`); (b) Bicisenda verde (`#3B6E4C`); (c) Bancos de listones oscuros y patas blancas; (d) Farolas peatonales de fuste verde oscuro (`#1E4628`) y cabezal troncocónico; (e) Baranda Tipo A (parantes inclinados + pasamanos plano de madera/hormigón) y Tipo B (acero gris claro con 3 caños intermedios); (f) Talud costero de `1,50–2,50 m` en bloques articulados ocre y piedra basáltica negra partida; (g) Flora identitaria (Lapachos rosados en la barranca, Chivatos aparasolados en vereda y Palmeras Pindó en el boulevard de cordón amarillo).
3. **12.3 Guía de Vistas, Atmósferas Horarias (Día Soleado, Atardecer Dorado/Violeta y Noche Vial) y Checklist de 8 Gates**:
   - Receta maestra de prompting positivo y negativo para vistas a nivel peatonal y aéreo de la Costanera frente a Torre Edmon y el Anfiteatro, más las 8 invariantes de validación pre-entrega.
"""

print("Consultando a Kimi 3.1 Pro para Sección 12 (Morfología, Materiales y Diseño de la Costanera - V3.6)...")
res = kimi_agent.query_kimi(prompt=PROMPT, max_tokens=7500)

out_md = os.path.join(OUT_DIR, "kimi31_seccion12_morfologia_materiales_costanera_posadas.md")
with open(out_md, "w", encoding="utf-8") as f:
    f.write(res)

brain_md = os.path.join(BRAIN_DIR, "kimi31_seccion12_morfologia_materiales_costanera_posadas.md")
with open(brain_md, "w", encoding="utf-8") as f:
    f.write(res)

print(f"Respuesta guardada en {out_md} ({len(res)} caracteres)")
