import os
import sys

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
from kimi_agent import query_kimi

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_AUD_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"

prompt = """Actúa nuevamente como el RED-TEAM MULTIDISCIPLINARIO SENIOR DE ÉLITE (Arquitectura Forense CAD/BIM, Óptica Fotográfica ArchViz, Diseño de Interiores Ultra-Luxury estilo Poliform/Boffi/Minotti/Dreamina/Pinterest y Sistemas RAG).

IMPORTANTE PARA TU RAZONAMIENTO INTERNO (thinking): Sé muy conciso en tu bloque thinking (menos de 400 palabras) para dedicar todos los tokens de salida al dictamen técnico, geométrico, óptico y de interiorismo de lujo.

### NUEVA OBSERVACIÓN CRÍTICA DEL USUARIO SOBRE LA LÁMINA 05 (PROPORCIONES DEL ÁREA SOCIAL/COCINA, ÓPTICA DE CÁMARA, ALACENA DE PUNTA A PUNTA, ISLA DE 4 BANQUETAS Y NIVEL DE LUJO)

El usuario ha inspeccionado la `Lámina 05` y formuló la siguiente directiva exacta:
> "citar nuevamente a kimi 3.1 para que evalue la exactitud de las medidas y proporciones del area social y cocina ya que a simple vista viendo la lamina numero cinco en la imagen canon B da la impresion de poseer un ancho en el ambiente inferior quedando muy estrecho aunque podria tratarse tambien una cuestion del lente usado en la toma, la idea es que se vea ese ambiente mas ancho. ademas los muebles de cocina, decoraciones, iluminacion... se ven basicos. el mueble de alacena sobre la cocina va de punta a punta sin dejar espacios libres visuales y en la mesa isla de cocina deberian entrar comodamente cuatro banquetas tipo desayunador"

---

### EVIDENCIA VECTORIAL PRIMARIA RECIÉN EXTRAÍDA CON LUPA DE `PLANTA_TIPO_OFICIAL_A05.pdf` (`zoom_a05_area_social_y_cocina_cotas.jpg`)

Al inspeccionar en alta resolución (`250 DPI`) las cotas impresas directamente sobre el plano oficial vigente `PLANTA_TIPO_OFICIAL_A05.pdf`, se descubrió que las medidas que figuraban en documentos viejos (`7,26 x 5,32 m` y `4,40 x 2,75 m`, provenientes del anteproyecto en cuarentena de 2017 `KURI_180220`) NO eran las cotas reales del plano oficial vigente `PLANTA_TIPO_OFICIAL_A05.pdf`.

Las **COTAS REALES IMPRESAS EN `PLANTA_TIPO_OFICIAL_A05.pdf`** son:
1. **Desarrollo Longitudinal Total del Frente Social Integrado (`ESTAR + COMEDOR + COCINA`, eje Oeste–Este)**:
   - **`13,60 m` continuos** de punta a punta (desde el ventanal lateral Oeste del Estar hasta el muro medianero Este de la Cocina).
   - Desglose longitudinal (Oeste–Este):
     - **`ESTAR + COMEDOR`**: **`10,14 m`** (desde la pared exterior Oeste hasta el filo de la barra/nicho de heladera de la cocina).
     - **`COCINA`**: **`3,39 m`** de ancho libre (desde el filo de la barra/nicho `HE` hasta el muro medianero Este). (`10,14 m + 3,39 m + 0,07 m = 13,60 m`).
2. **Ancho Transversal / Profundidad (eje Norte–Sur, desde los tabiques interiores hacia el gran ventanal del Balcón)**:
   - En el sector **`ESTAR`** (frente a los sillones, entre el tabique del dormitorio de `4,99 x 3,21 m` y el ventanal Norte): **`4,05 m`**.
   - En el sector central **`COMEDOR / RECEPCIÓN`** (entre el acceso desde el palier privado de `1,91 m` junto al ascensor de `2,27 m` y el ventanal Norte): se abre hasta **`6,18 m` de profundidad transversal**!
   - En el sector **`COCINA`** (entre el tabique Sur que la separa del `LAVADERO` y el ventanal/puerta Norte de salida independiente al balcón): **`4,09 m` de largo/profundidad Norte–Sur**!
3. **Ambientes Complementarios y Balcón en `PLANTA_TIPO_OFICIAL_A05.pdf`**:
   - **`BALCÓN TERRAZA CON PARRILLA`**: **`12,24 m` de largo (Oeste–Este) × `2,78 m` de ancho/profundidad (Norte–Sur)** = **`34,03 m²`** (más retiro/vuelo lateral de `3,65 m`).
   - **`LAVADERO`**: **`2,64 m` (Oeste–Este) × `1,99 m` (Norte–Sur)** = **`5,25 m²`**, ubicado al Sur de la cocina con puerta de comunicación interior.
   - **`TOILET`**: **`1,60 m` (Oeste–Este) × `1,12 m` (Norte–Sur)**, ubicado al Oeste del lavadero.
   - **`DORMITORIO CONTIGUO AL ESTAR`**: **`4,99 m × 3,21 m`**.

---

### PUNTOS QUE EL RED-TEAM SENIOR (KIMI 3.1 PRO) DEBE EVALUAR, DIAGNOSTICAR Y RESOLVER EN ESTA SECCIÓN 8

Redacta la **Sección 8 del Estudio Maestro: Auditoría de Exactitud Dimensional de `A05`, Ingeniería Óptica de Amplitud Espacial y Rediseño Ultra-Luxury de Cocina y Área Social**, cubriendo exhaustivamente:

1. **8.1. Auditoría de Exactitud de Medidas y Proporciones (`PLANTA_TIPO_OFICIAL_A05.pdf`) y Por Qué `Canon B (20_ref)` Luce Estrecho**:
   - Tabla comparativa entre las cotas viejas descartadas (`2017`) y las **cotas verdaderas de `PLANTA_TIPO_OFICIAL_A05.pdf`** (`13,60 m` de frente total integrado = `10,14 m` Estar-Comedor + `3,39 m` Cocina; anchos transversales de `4,05 m` en Estar, **`6,18 m` en Comedor/Foyer** y `4,09 m` en Cocina; Balcón de `12,24 × 2,78 m`).
   - **Diagnóstico Óptico y Arquitectónico de `Canon B (20_ref)`**:
     - Explicar con rigor técnico por qué en `20_ref` el ambiente parece un "tubo estrecho" de menos de 3 metros:
       a) **Error geométrico del viejo render `20_ref`**: adelantó el muro gris del toilette/ascensor invadiendo la zona de **`6,18 m`** del comedor, eliminando el desahogo espacial del foyer de recepción (`1,91 m` de ancho × `2,13 m` de receso) y cerrando la pared con un muro ciego gris.
       b) **Error óptico y de posición de cámara en `20_ref`**: colocó una cámara con lente cerrado (`~45–50 mm`) pegada al eje central mirando en túnel hacia el fondo de `3,39 m`, comprimiendo la perspectiva y recortando tanto la expansión hacia el `Estar` (`10,14 m`) como la expansión visual hacia el `Balcón` (`2,78 m` de profundidad adicional a través de los grandes paños vidriados).
     - **Solución Óptica y Espacial Obligatoria para que el Ambiente se vea Ancho, Generoso y Señorial**:
       - Uso de **lente arquitectónico Gran Angular Rectilíneo (Tilt-Shift `24 mm a 28 mm` Full-Frame equivalente, FOV horizontal `74°–84°`, vertical tilt `0°` para verticales 100% paralelas)**.
       - Posicionamiento de cámara levemente desplazado hacia el Sur-Oeste o Norte-Oeste con un ángulo oblicuo suave (`15° a 22°`), incorporando en el encuadre: (1) el receso espacial real de **`6,18 m`** en el comedor/recepción, (2) la continuidad de piso a través de los ventanales de piso a techo hacia los **`2,78 m` del balcón aterrazado** (sumando `4,05 + 2,78 = 6,83 m` a `6,18 + 2,78 = 8,96 m` de amplitud visual percibida Norte–Sur), y (3) cielorrasos con gargantas perimetrales continuas e iluminación indirecta que ensanchan visualmente la proporción transversal.

2. **8.2. Ingeniería Milimétrica de la Cocina (`3,39 m × 4,09 m`) según las Directivas Exactas del Usuario**:
   - **Directiva A — Alacena Superior de Punta a Punta sin Espacios Libres Visuales**:
     - En `20_ref` la alacena superior terminaba antes de llegar a la pared izquierda dejando un hueco vacío antiestético.
     - **Regla Constructiva Canónica**: Sobre el muro medianero Este (`4,09 m` de largo total Norte–Sur), el conjunto de carpintería superior e inferior cubre el **100% de la pared de punta a punta (`4,09 m` completos)** sin dejar ni un solo centímetro de muro libre o hueco visual: desde el encuentro con el tabique Sur (o columna de heladera/despensa) corre de forma ininterrumpida el módulo de **alacenas superiores de piso a cielorraso (doble nivel o altura completa hasta la cenefa LED)** hasta empalmar a plomo con la **columna vertical de horno y microondas empotrados** en el extremo Norte junto al ventanal del balcón.
   - **Directiva B — Isla de Cocina Dimensionada para 4 Banquetas Tipo Desayunador Cómodas**:
     - En el plano `A05` la cocina mide **`4,09 m` en sentido Norte–Sur** y **`3,39 m` en sentido Oeste–Este**.
     - **Cálculo Ergonómico Exacto**:
       - Cada banqueta desayunadora de alta gama requiere **`0,60 m a 0,62 m` de ancho de módulo por comensal** para sentarse con total comodidad y separación elegante entre respaldos (`4 × 0,60 m = 2,40 m` libres entre patas/cascadas laterales).
       - Sumando dos faldones laterales en cascada de mármol Calacatta (`2 × 0,06 m = 0,12 m`), la **Isla / Mesa Desayunadora debe medir `2,52 m a 2,60 m` de largo × `0,95 m a 1,00 m` de ancho (profundidad)**, con un vuelo libre de tapa de `0,32 m` hacia el comedor para las rodillas.
       - Verificación de paso en los **`4,09 m`** totales: `2,55 m` (Isla de 4 banquetas) + `0,70 m` (Nicho/columna de Heladera `HE` en el extremo Sur) + `0,84 m` (Paso libre Norte frente a la puerta-ventana corrediza de salida independiente al balcón y parrilla) = **`4,09 m` exactos**.
       - Verificación en los **`3,39 m`** de ancho (Oeste–Este): `0,95 m` (Isla) + `1,24 m` (Corredor de trabajo interior de cocina entre isla y mesada, medida ideal de cocina gourmet para dos personas trabajando en simultáneo y apertura de horno/lavavajillas) + `0,65 m` (Mesada/columnas contra muro Este) + `0,55 m` (Proyección de banquetas hacia el comedor) = **`3,39 m` exactos**.

3. **8.3. Elevación del Estándar de Interiorismo: De los Renders Básicos del Folleto (`19_ref`, `20_ref`) al Nivel Ultra-Luxury (`Dreamina / Pinterest / Poliform / Boffi / Minotti`)**:
   - Auditoría crítica de por qué los muebles de cocina, decoración e iluminación de `19_ref` y `20_ref` se perciben básicos/económicos y cómo reemplazarlos por un **Sistema de Especificación Ultra-Luxury**:
     - **Muebles de Cocina (Bespoke Kitchen Architecture — Nivel Poliform Artex / Boffi Combine)**:
       - Cero melamina lisa básica. Frentes de bajo-mesada y columnas en **madera natural de Nogal Canaletto o Roble Ahumado con microrranurado vertical (*fluted/ribbed wood*) o veta entablillada continua con uñero oculto en bronce bruñido/negro anodizado**.
       - **Alacena superior de punta a punta en doble estrato**: módulo superior llegando al cielorraso en madera nogal a plomo + módulo intermedio o vitrina integrada de punta a punta con puertas en **vidrio acanalado (*fluted smoked glass*) con marco ultrafino de aluminio anodizado champagne/bronce e iluminación LED cálida (`2700K`) interior difusa**.
       - **Isla Monolítica Escultural**: Tapa y laterales en cascada (`waterfall`) de `60 mm` con unión a 45° (*mitered edge*) en **mármol Calacatta Oro / Calacatta Viola pulido mate (*honed*)** de veta dramática continua entre tapa, faldón lateral, mesada y alzada (*bookmatched marble backsplash*). Frente de la isla hacia el comedor revestido en listones verticales de nogal con **garganta LED inferior en el zócalo remetido** que genera efecto de isla flotante.
       - **Las 4 Banquetas Desayunadoras de Autor**: 4 banquetas de diseño italiano contemporáneo (tipo *Minotti / Poltrona Frau / Cattelan*), con asiento y respaldo envolvente curvo tapizado en **cuero suela/cognac o bouclé marfil con costuras de talabartería**, apoyapiés en bronce cepillado y estructura esbelta.
     - **Mobiliario de Comedor y Estar (Nivel Penthouse Pinterest / Dreamina)**:
       - **Mesa de Comedor**: Mesa escultórica para 8 a 10 comensales (`2,60 × 1,15 m`) con tapa ovalada/rectangular de bordes biselados en piedra natural travertino/Calacatta o nogal macizo y base arquitectónica doble en bronce oscuro/madera.
       - **Sillas de Comedor**: 8 sillas de diseño orgánico en madera de nogal torneada y tapizado en lino bouclé texturado.
       - **Revestimientos de Pared (Cero muros grises vacíos como en `20_ref`)**: Los muros del comedor/foyer se visten con **boiserie contemporánea de listones verticales de nogal (*slatted wood wall panels*), placas de piedra travertino/mármol con luz rasante (*wall grazing LED*) y arte contemporáneo de gran formato (`1,50 × 2,00 m`) con iluminación puntual de galería**.
     - **Iluminación Arquitectónica y Decorativa a 4 Capas (Lighting Design)**:
       1. *Capa 1 (Luz Arquitectónica Indirecta)*: Gargantas perimetrales continuas en cielorraso (`2700K`), luz rasante en alzada de mármol, interior de alacenas vitrina y zócalo flotante bajo la isla.
       2. *Capa 2 (Luminarias Esculturales Colgantes)*: Sobre la isla de 4 banquetas y sobre la mesa de comedor, **luminarias lineales suspendidas de diseño escultórico en latón cepillado, bronce y difusores de cristal alabastro/soplado** (reemplazando los colgantes básicos de `20_ref`).
       3. *Capa 3 (Acentos Técnicos)*: Spots embutidos *trimless* (sin marco) de bajo deslumbramiento (`dark-light`) dirigidos a las superficies de mármol y obras de arte.
       4. *Capa 4 (Luz Natural Subtropical)*: Entrada profunda de sol cálido (*Golden Hour* o *Morning Sun*) desde el Norte y el Oeste reflejándose en el piso de porcelanato/piedra de gran formato (`120 × 120 cm` o `120 × 240 cm`).
     - **Decoración y Estilismo (*High-End ArchViz Styling*)**: Jarrones escultóricos en cerámica artesanal/travertino con ramas naturales de olivo/eucalipto, bandejas de mármol con cristalería ahumada, libros de arquitectura (*coffee table books*), grifería gourmet negro mate/bronce cepillado y cafetera/hornos empotrados de alta gama (*Gaggenau/Miele*).

4. **8.4. Receta Canónica de Cámara, Geometría y Prompt Maestro para Regenerar el Ambiente Social y la Cocina (Amplitud `13,60 m × 6,18 m / 4,09 m` + Alacena de Punta a Punta + Isla de 4 Banquetas + Estética Dreamina Luxury)**.
"""

print("Consultando a Kimi 3.1 Pro para evaluar la exactitud de medidas A05, optica de amplitud y rediseño Ultra-Luxury de cocina y area social...")
resp = query_kimi(prompt=prompt, max_tokens=12000)

out_repo = os.path.join(REPO_AUD_DIR, "kimi31_seccion8_medidas_a05_optica_y_cocina_ultraluxury.md")
out_art = os.path.join(OUT_DIR, "kimi31_seccion8_medidas_a05_optica_y_cocina_ultraluxury.md")

with open(out_repo, "w", encoding="utf-8") as f:
    f.write(resp)
with open(out_art, "w", encoding="utf-8") as f:
    f.write(resp)

print(f"Seccion 8 Kimi 3.1 guardada ({len(resp)} caracteres).")
