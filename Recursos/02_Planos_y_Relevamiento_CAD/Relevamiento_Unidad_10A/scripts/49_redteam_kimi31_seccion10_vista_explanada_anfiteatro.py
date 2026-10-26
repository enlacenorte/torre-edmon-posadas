import os
import sys
import json

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
import kimi_agent

OUT_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"
BRAIN_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
os.makedirs(OUT_DIR, exist_ok=True)

PROMPT = """Eres el Director Técnico del Red-Team Senior de Visualización Arquitectónica, Fotogrametría Urbana y Cámara Física de precisión para el proyecto **Torre Edmon (Fideicomiso Costa Posadas, Posadas, Misiones)**.

El comitente nos pide evaluar, comprender y adquirir dentro del **Sistema Maestro de Conocimiento del Proyecto (`V3.4`)** una nueva vista exterior canónica fundamental:
**LA VISTA AL FUTURO EDIFICIO TORRE EDMON DESDE LA EXPLANADA SUPERIOR DEL ANFITEATRO MANUEL ANTONIO RAMÍREZ (`https://maps.app.goo.gl/tkwMtuNneZoYSkT46`)**.

### 1. DATOS EXACTOS EXTRAÍDOS DEL GOOGLE MAPS STREET VIEW (`https://maps.app.goo.gl/tkwMtuNneZoYSkT46`)
- **URL Resuelta**: `https://www.google.com/maps/place/Posadas,+Misiones/@-27.3538357,-55.8935637,3a,41.4y,312.4h,106.38t/data=!3m8!1e1!3m6!1sCIHM0ogKEICAgICEiuWC9wE...`
- **Coordenadas GPS exactas del punto de cámara (Photo Sphere `CIHM0ogKEICAgICEiuWC9wE`)**:
  - Latitud: **`-27.3538357`**
  - Longitud: **`-55.8935637`**
  - Ubicación física: Interior de la **Explanada Superior del Anfiteatro Manuel Antonio Ramírez**, a ~25-30 metros al Este del portón de salida hacia la calle Beato Roque González, mirando hacia el Oeste-Noroeste (`Heading / Yaw: 280° a 312.4°`, `Pitch: +16.38° a +22°` hacia arriba).
- **Elementos reales verificados en la captura fotográfica de Street View (`streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg`)**:
  1. **Primer Plano y Plano Medio (Interior de la Explanada Superior del Anfiteatro)**:
     - **Suelo central**: Explanada abierta de tierra compactada/grava oscura que conduce en línea recta hacia el **portón metálico de rejas de salida a la calle Beato Roque González** (flanqueado a izquierda y derecha por muros bajos y pilares de ladrillo visto / mampostería ocre-terracota con portón azul/gris).
     - **Borde Izquierdo (Sur de la explanada)**: Franja de césped verde y un imponente **muro de contención de piedra mora / basalto en sillares oscuros con coronamiento de ladrillo visto** y farolas tipo globo blanco sobre postes, que contiene la cota más alta hacia el Sur (calle Alberdi).
     - **Borde Derecho (Norte/Este de la explanada)**: Vereda/rampa de hormigón claro que desciende suavemente hacia el portón, delimitada a su derecha por un murete/parapeto bajo de hormigón gris y, pegado a él a la derecha, **la parte superior de las gradas curvas de hormigón del Anfiteatro Manuel Antonio Ramírez** (pintadas en tonos celeste/gris claro) descendiendo hacia el escenario y dejando entrever el brillo del **Río Paraná** entre las copas de los árboles a la extrema derecha.
  2. **Plano de Fondo (Cruzando el portón de salida y la calle Beato Roque González, mirando hacia el Oeste `U = -1`)**:
     - **A la Izquierda (`Sur`, Parcela 17)**: Se visualiza claramente entre y por detrás de la arboleda el **pequeño edificio de departamentos de tres plantas (`PB + 3 pisos`)** que relevamos fotogramétricamente en la Sección 9 (`~8,0-8,3 m` de frente, muros laterales blancos, tres niveles de balcones corridos verde oliva claro y persianas de madera marrón en el 1° piso).
     - **Al Centro (`Justo frente y cruzando el portón de salida a la calle`, frente al lote de Torre Edmon `N° 414`)**: Se emplaza el **gran árbol existente de copa ancha y frondosa (`el árbol emplazado al frente del edificio, justo frente y cruzando el portón de salida a la calle`)**, acompañado hacia la izquierda por los árboles de la vereda/rampa.
     - **Detrás y por encima del árbol central (entre el edificio de 3 plantas a la izquierda y el descenso de la barranca a la derecha)**: Es exactamente el solar de **`21,00 m` de frente (`Parcelas 18A y 19, Beato Roque González N° 414`)** donde se erige el **Futuro Edificio Torre Edmon**:
       - **Basamento en pendiente (parcialmente filtrado por el portón de rejas y el tronco/copa baja del gran árbol)**: Rampa peatonal izquierda (Sur, junto a la medianera del edificio de 3 plantas), escalera central de 7 alzadas y pórtico `N° 414` hacia el Hall de Doble Altura, y más abajo a la derecha (Norte) el acceso vehicular de 1 nivel.
       - **Fuste de 13 Plantas Iguales de Departamentos (`Pisos 1° a 13°`)**: Emergiendo imponente por detrás y muy por encima de la copa del árbol central (la copa del árbol llega aproximadamente hasta el Piso 2°/3°, dejando los **Pisos 3° a 13°** completamente limpios y dominantes contra el cielo), mostrando su fachada Este (lateral de ingreso sobre Beato Roque González con sus columnetas verticales blancas y aberturas de cocinas/dormitorios) y el escorzo de los **grandes balcones terraza corridos de `12,24 × 2,78 m` proyectados hacia la derecha (Norte, mirando al Río Paraná)**.
       - **Remate Superior en el Piso 14° (`Terraza S.U.M., Piscina Infinita y Gimnasio`)**: Coronando la cima del edificio a `~48,5 m` de altura sobre la calle (`Cota IGM ~+147,5 m`), con su pérgola/cubierta superior y frente vidriado hacia el río.
       - **Lindero Derecho Norte (más abajo en la pendiente)**: La pequeña vivienda baja en medianera con el acceso vehicular queda oculta o muy baja a la derecha detrás del muro de ladrillo del portón y muy por debajo del Piso 1°, sin obstaculizar jamás los balcones.

---

### TAREA DEL RED-TEAM KIMI 3.1 PRO (Generar `Sección 10` exhaustiva en Markdown técnico)

1. **10.1 Análisis Fotogramétrico y Espacial del Punto de Vista (`CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO`)**:
   - Coordenadas GPS (`-27.3538357, -55.8935637`), distancia horizontal desde la cámara hasta el portón de salida (`~25 m`), distancia hasta la línea municipal de Torre Edmon (`~42-45 m`), y distancia al eje del fuste de la torre (`~50-55 m`).
   - Desglose riguroso de las **5 Capas de Profundidad (Depth Layers Z-Buffer)** desde la cámara hacia el fondo:
     - **Capa 1 (Primer Plano `0 a 20 m`)**: Playón/explanada superior del Anfiteatro (suelo de grava oscura al centro, césped y muro de piedra mora/basalto a la izquierda, rampa de hormigón y **parte superior de las gradas del Anfiteatro a la derecha**).
     - **Capa 2 (Plano Medio-Cercano `22 a 28 m`)**: Cerramiento oeste del Anfiteatro sobre Beato Roque González (portón metálico de rejas abierto/semiabierto al centro y muros/pilares bajos de ladrillo visto a los lados + columna de alumbrado).
     - **Capa 3 (Plano Medio `28 a 38 m` - Calle Beato Roque González en pendiente y Vereda Oeste)**: Calzada en pendiente descendente de Izquierda (Sur) a Derecha (Norte) y **el gran árbol emplazado al frente del edificio, justo frente y cruzando el portón de salida a la calle**, cuya copa filtra orgánicamente el basamento y los primeros 2-3 niveles sin tapar el acceso ni el fuste superior.
     - **Capa 4 ( Sujeto Principal `42 a 65 m` - Futuro Edificio Torre Edmon y Linderos)**:
       - A la izquierda (Sur): El pequeño edificio de 3 plantas (`PB ladrillo + 3 pisos de balcones verde oliva y persianas de madera`), que llega apenas hasta el ~2°/3° piso de Torre Edmon.
       - Al centro: El **Futuro Edificio Torre Edmon** (`PB doble altura + 13 pisos iguales + Piso 14° Terraza S.U.M./Piscina/Gym`), mostrando su fachada Este sobre Beato Roque González y el escorzo derecho (Norte) de sus 13 balcones terraza mirando al río.
       - A la derecha (Norte, abajo en la barranca): Vivienda baja de 2 plantas muy por debajo del Piso 1° y apertura hacia el Pasaje/Calle Rocha.
     - **Capa 5 (Fondo Lejano `> 100 m a 2,85 km`)**: El espejo de agua del Río Paraná visible a la derecha por detrás de las gradas del Anfiteatro y de los árboles de la barranca, y el cielo misionero.

2. **10.2 Geometría Óptica y Ángulo Vertical para Capturar los 14 Niveles sin Deformación**:
   - Cálculo trigonométrico de la altura angular del edificio Torre Edmon (`~48,5 m` de altura a `~48 m` de distancia = ángulo vertical de `~45°` sobre el horizonte).
   - Por qué en el Street View (`pitch +16.4° a +22°`) el cielo superior tiene el espacio exacto donde se alzará el fuste de 13 plantas + Terraza S.U.M.
   - Especificación de lente física obligatoria: **Cámara Full-Frame con lente Tilt-Shift `20 mm - 24 mm` (`Shift Vertical +10 mm a +12 mm`, `Pitch 0°` para mantener verticales perfectamente paralelas de las 14 plantas, o `Pitch +12°` con corrección de 2 puntos)** y relación de aspecto `16:9` (paisaje urbano contextual) o `4:5 / 3:4` (hero shot arquitectónico vertical).

3. **10.3 Flujo Técnico de Inserción Fotogramétrica Exacta (Inpainting / ControlNet sobre la Foto Real de Street View)**:
   - Cómo usar directamente el fotograma real [`streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/04_Fotografia_Dron_y_Renders/streetview_explanada_superior_anfiteatro_beato_roque_gonzalez.jpg) como **Imagen Base de Verdad Absoluta (Background Plate + Masking)**:
     - **Zona Intocable (Máscara 0% - Preservar 100% píxeles reales o geometría exacta)**: Las gradas superiores del Anfiteatro a la derecha, la explanada y rampa de hormigón en primer plano, el muro de piedra mora a la izquierda, el portón de salida al centro, el pequeño edificio de 3 plantas a la izquierda, y el gran árbol frente al portón (como máscara de oclusión frontal `Alpha Matte` de ramas/hojas).
     - **Zona de Inserción Arquitectónica (Máscara 100% detrás de la copa del árbol y entre el edificio de 3 plantas y el árbol derecho)**: Inserción milimétrica del volumen de **Torre Edmon** respetando la dirección solar real del Street View (sol de tarde desde el Oeste/Noroeste generando contraluz cálido *golden hour* sobre los bordes de losas, balcones vidriados iluminados cálidamente desde el interior `2700K-3000K` y reflejos del cielo en las barandas de vidrio).

4. **10.4 Receta Maestra de Prompting (`CAM_EXT_02_EXPLANADA_SUPERIOR_ANFITEATRO`) y Checklist Red-Team de Validación (`8 puntos`)**:
   - Prompt Maestro Positivo y Negativo listo para producción, más las 8 invariantes geométricas de validación pre-entrega.
"""

print("Consultando a Kimi 3.1 Pro para Sección 10 (Vista desde Explanada Superior del Anfiteatro - Street View)...")
res = kimi_agent.query_kimi(prompt=PROMPT, max_tokens=10000)

out_md = os.path.join(OUT_DIR, "kimi31_seccion10_vista_explanada_superior_anfiteatro.md")
with open(out_md, "w", encoding="utf-8") as f:
    f.write(res)

brain_md = os.path.join(BRAIN_DIR, "kimi31_seccion10_vista_explanada_superior_anfiteatro.md")
with open(brain_md, "w", encoding="utf-8") as f:
    f.write(res)

print(f"Respuesta guardada en {out_md} ({len(res)} caracteres)")
