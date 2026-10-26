import os
import sys
import shutil

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
from kimi_agent import query_kimi

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_AUD_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"
UPLOADED_IMG = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf\.user_uploaded\media_1793036418538_7a999109.jpg"

# Copy uploaded photo to repo and artifact root for permanent reference
repo_photo = r"c:\Proyecto Antigravity Edmon\Recursos\04_Fotografia_Dron_y_Renders\foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg"
art_photo = os.path.join(OUT_DIR, "foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg")
shutil.copyfile(UPLOADED_IMG, repo_photo)
shutil.copyfile(UPLOADED_IMG, art_photo)

prompt = """Actúa nuevamente como el RED-TEAM MULTIDISCIPLINARIO SENIOR DE ÉLITE (Fotogrametría Arquitectónica, Relevamiento Urbano Forense, Dirección de Arte ArchViz y Sistemas RAG).

IMPORTANTE PARA TU RAZONAMIENTO INTERNO (thinking): Sé muy conciso en tu bloque thinking (menos de 350 palabras) para dedicar la totalidad de los tokens de salida al dictamen técnico y normativo (Sección 9).

### NUEVA EVIDENCIA FOTOGRÁFICA Y 2 AJUSTES DE PRECISIÓN DEL USUARIO SOBRE EL ALZADO URBANO (LÁMINA 04)

El usuario ha subido la **fotografía real tomada desde la Calle Beato Roque González** (`foto_real_lindero_sur_calle_beato_roque_gonzalez.jpg`) y ha ordenado evaluar y ajustar con Kimi 3.1 los siguientes dos puntos críticos:
> "citar a kimi 3.1 para realizar estos nuevos ajustes:
> 1- te adjunto una fotografia del edificio del lindero izquierdo sur para que intentes determinar sus proporciones y morfologia en su fachada.
> 2- en el lindero norte en medianera representaste muy alto la altura del techo de la vivienda y podria obstaculizar a los balcones de la primer planta, se encuentra mas abajo y no representa obstaculo visual, ademas se encuentra un poco mas separado dado que es lindante con la entrada de vehiculos al edificio pero no esta tan cerca de los balcones."

---

### DATOS EXTRAÍDOS POR INSPECCIÓN VISUAL Y FOTOGRAMÉTRICA DIRECTA DE LA FOTOGRAFÍA SUBIDA POR EL USUARIO

1. **Análisis Fotogramétrico y Morfológico del Edificio del Lindero Izquierdo Sur (`Parcela 17 / Lote Yamaguchi Hnos.`)**:
   - **Referencia de Escala en la Fotografía**: Frente al edificio hay estacionada una camioneta SUV Toyota SW4 (`largo real = 4,79 m`, `altura = 1,83 m`) sobre la vereda/dársena de piedra laja negra en pendiente, y a la izquierda se observa el pilar de medianera del lote contiguo Sur con el número domiciliario `456`.
   - **Proporciones Generales del Frente**:
     - **Ancho de frente entre medianeras**: Aproximadamente **`8,00 m a 8,30 m`** (`~1,70 a 1,75 veces` el largo de la Toyota SW4, coincidiendo exactamente con el módulo parcelario de `8,30 m` de la cuadra).
     - **Configuración vertical real**: Consta de **Planta Baja (basamento de cochera/ingreso) + 3 Plantas Superiores de balcones corridos (`PB + 3 pisos = 4 niveles visibles en fachada`)**, rematado por una losa de techo/alero en voladizo.
     - **Altura total estimada**: PB (`~2,65–2,80 m`) + 3 plantas tipo (`3 × ~2,80 m = 8,40 m`) + espesor de losas/alero superior = **`~11,20 m a 11,80 m`**, lo que le otorga una **proporción esbelta y vertical (`Relación Alto : Ancho ≈ 1,38 : 1`)**.
   - **Morfología Arquitectónica Detallada Nivel por Nivel (Estilo Racionalista / Moderno Regional de los años 70–80)**:
     - **Planta Baja (Basamento Retirado en Ladrillo Visto)**:
       - Muro revestido íntegramente en **ladrillo visto color terracota/rojizo** retirado respecto de la línea de voladizo de los balcones superiores.
       - Sector izquierdo/central (`~60%` del ancho): **Portón de cochera de 4 hojas plegables en madera oscura barnizada**, con franja superior de ventilación de listones verticales.
       - Sector derecho (`~40%` del ancho, hacia la medianera con Torre Edmon): **Puerta peatonal de acceso en madera oscura** retirada en porche bajo el balcón del 1° piso, y pilar de ladrillo visto sobre la línea de medianera derecha (Norte).
       - Vereda de acceso vehicular en **piedra laja negra irregular** acompañando la pendiente de la calle.
     - **1° Piso (Primera Planta Alta sobre PB)**:
       - **Balcón corrido en voladizo de punta a punta (`~8,30 m`)** con **frente de losa/viga pintado en tono verde oliva/musgo claro envejecido con pátina del tiempo** y **baranda metálica liviana de parantes finos y pasamanos recto**.
       - Fachada interior revocada y pintada de **blanco**, modulada en **3 vanos simétricos**: ventana izquierda, puerta-ventana central de salida al balcón y ventana derecha, todas equipadas con **postigones/persianas de abrir en madera barnizada color cedro/marrón**.
     - **2° Piso (Segunda Planta Alta)**:
       - **Balcón corrido en voladizo de punta a punta** con frente de losa en el mismo tono **verde oliva claro envejecido** y baranda metálica.
       - Fachada interior **blanca** con la misma modulación de **3 vanos simétricos**, pero con **postigones/persianas pintados de color blanco**.
     - **3° Piso (Tercera Planta Alta / Último Nivel)**:
       - **Balcón corrido en voladizo de punta a punta** con frente de losa en **verde oliva claro envejecido** y **baranda metálica de barrotes verticales más densos**.
       - Remate superior mediante **losa/alero de hormigón en voladizo de punta a punta** con frente en verde oliva claro y cielorraso plano.

2. **Evidencia en la Mitad Derecha de la Fotografía y Análisis del Ajuste #2 del Usuario (Relación Altimétrica y Horizontal de la Vivienda del Lindero Norte respecto de la Entrada Vehicular y los Balcones de la 1° Planta)**:
   - En la mitad derecha de la fotografía subida por el usuario (detrás de la camioneta Toyota SW4 y de la alta palmera pindó), se ve caer la **pendiente pronunciada de la Calle Beato Roque González hacia el Norte (derecha)**, el terreno de Torre Edmon con sus grandes árboles nativos, y **mucho más abajo en la pendiente (detrás del muro de ladrillo y la moto azul)** asoma el techo bajo de tejas y galería de ladrillo de la **vivienda del lindero Norte**.
   - **Por qué la vivienda del Lindero Norte NO obstaculiza jamás a los balcones de la 1° Planta (`Piso 1°`) y por qué está más separada horizontalmente de los balcones**:
     a) **Separación Horizontal (`Fuelle del Acceso Vehicular` — `07_ref`, `09_ref`, `11_ref`, `17_ref`)**:
        - En la fachada de acceso de Torre Edmon sobre Calle Beato Roque González (`21,00 m` totales), el **fuste de la torre con sus 13 pisos de balcones** NO llega hasta la medianera Norte: los balcones de la torre terminan a la altura del borde derecho del pórtico central `N° 414`.
        - Entre el filo Norte de los balcones de la torre y la medianera Norte se desarrolla en Planta Baja el volumen bajo de la **entrada y rampa de vehículos (`~5,00 m a 6,00 m` de ancho)**.
        - La **vivienda del lindero Norte** es lindante con esa **entrada de vehículos en la medianera Norte**, por lo que queda **separada horizontalmente unos `5,00 m a 6,00 m` hacia el Norte respecto del filo de los balcones de la torre** (no está pegada a los balcones).
     b) **Desnivel Altimétrico (`Por debajo de los balcones del Piso 1°`)**:
        - La Calle Beato Roque González cae en pendiente pronunciada hacia el Norte (`~2,50 a 3,50 m` de desnivel a lo largo de la cuadra), por lo que la vivienda del lindero Norte se asienta en la **cota más baja de la calle**.
        - Al mismo tiempo, Torre Edmon posee una **Planta Baja de Doble Altura** cuyo nivel de acceso ya está sobreelevado por las 7 alzadas de la escalinata central sobre la vereda. En consecuencia, la losa del **1° Piso de departamentos (`Piso 1°`)** se ubica a una altura muy superior (`~6,50 m a 7,50 m` por encima de la cota de vereda del extremo Norte).
        - Por lo tanto, la cumbrera/techo de la vivienda del lindero Norte queda **claramente por debajo del nivel de piso y baranda de los balcones de la 1° Planta (`Piso 1°`)**, a la altura de la mitad inferior/media del basamento de Planta Baja de doble altura, **sin representar obstáculo visual alguno para ningún balcón del edificio (ni siquiera para el Piso 1°)**.

---

### ESTRUCTURA DE LA SECCIÓN 9 A REDACTAR POR EL RED-TEAM SENIOR (KIMI 3.1 PRO)

Redacta la **Sección 9 del Estudio Maestro: Relevamiento Fotogramétrico del Edificio Lindero Sur y Rectificación Espacial/Altimétrica del Lindero Norte respecto de los Balcones y el Acceso Vehicular**, incluyendo:

1. **9.1. Relevamiento Fotogramétrico y Morfológico Completo del Edificio del Lindero Izquierdo Sur (`Parcela 17`)**:
   - Tabla de proporciones fotogramétricas (ancho de frente `~8,00–8,30 m`, altura `~11,20–11,80 m`, relación de esbeltez `~1,38:1`, `PB + 3 plantas de balcones corridos = 4 niveles totales`).
   - Descripción constructiva y cromática nivel por nivel (PB en ladrillo visto con portón de madera de 4 hojas y puerta peatonal retirada; 1° Piso con balcón corrido en voladizo verde oliva envejecido, muro blanco y 3 vanos con postigones de madera marrón; 2° Piso con balcón corrido verde oliva, muro blanco y 3 vanos con postigones blancos; 3° Piso con balcón corrido, baranda densa y alero/losa de coronamiento en voladizo).
   - Instrucciones exactas de modelado 3D y prompting para que en toda vista exterior sobre Calle Beato Roque González o desde el Anfiteatro/Costanera este edificio vecino se represente con fidelidad documental.

2. **9.2. Rectificación Geométrica y Altimétrica del Lindero Derecho Norte (Separación Horizontal por el Acceso Vehicular y Cota Inferior sin Obstáculo para el Piso 1°)**:
   - Esquema dimensional en eje `V` (Sur → Norte) de los `21,00 m` de frente de Torre Edmon:
     - Sector Sur y Central (`~15,00 a 15,80 m`): Cuerpo de la Torre (`PB de Doble Altura + 13 pisos iguales de balcones`) con rampa lateral izquierda y escalinata central `N° 414`.
     - Sector Norte (`~5,20 a 6,00 m`): Volumen bajo de **Entrada de Vehículos** en Planta Baja que llega hasta la medianera Norte, actuando como **fuelle de separación horizontal de `5–6 m`** entre los balcones de la torre y la vivienda vecina Norte.
   - Esquema altimétrico en eje `Z`: demostración de por qué la combinación de la **pendiente descendente de la calle hacia el Norte** + la **Planta Baja de Doble Altura** ubica la losa del **Piso 1°** muy por encima de la cubierta de la vivienda lindera Norte, garantizando **0% de obstrucción visual desde el Piso 1° hasta el Piso 14°**.

3. **9.3. Reglas de Bloqueo en el Sistema de Conocimiento (`V3.3`) para Vistas de Fachada de Acceso y Vistas Exteriores**.
"""

print("Consultando a Kimi 3.1 Pro para el relevamiento fotogrametrico del lindero Sur y ajuste espacial/altimetrico del lindero Norte...")
resp = query_kimi(prompt=prompt, max_tokens=10000)

out_repo = os.path.join(REPO_AUD_DIR, "kimi31_seccion9_fotogrametria_lindero_sur_y_despeje_lindero_norte.md")
out_art = os.path.join(OUT_DIR, "kimi31_seccion9_fotogrametria_lindero_sur_y_despeje_lindero_norte.md")

with open(out_repo, "w", encoding="utf-8") as f:
    f.write(resp)
with open(out_art, "w", encoding="utf-8") as f:
    f.write(resp)

print(f"Seccion 9 Kimi 3.1 guardada ({len(resp)} caracteres).")
