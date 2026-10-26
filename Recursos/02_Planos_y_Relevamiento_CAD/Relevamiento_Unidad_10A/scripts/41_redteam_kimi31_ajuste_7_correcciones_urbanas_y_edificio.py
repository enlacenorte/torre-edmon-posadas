import os
import sys

sys.path.append(r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
from kimi_agent import query_kimi

OUT_DIR = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf"
REPO_AUD_DIR = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31"

prompt = """Actúa nuevamente como el RED-TEAM MULTIDISCIPLINARIO SENIOR DE ÉLITE (Arquitectura Forense, Urbanismo y Morfología Costera, Dirección de Arte ArchViz y Sistemas RAG).

IMPORTANTE PARA TU RAZONAMIENTO INTERNO (thinking): Sé muy breve en tu bloque thinking (menos de 400 palabras) para dedicar todos los tokens de salida al dictamen técnico y actualización normativa.

### CORRECCIÓN CRÍTICA DEL USUARIO SOBRE LA LÁMINA 04, EL ALZADO URBANO, LA VOLUMETRÍA DE LA TORRE Y EL PERFIL DE LA COSTANERA

El usuario inspeccionó la `Lámina 04` y el estudio previo, y realizó **7 correcciones de precisión milimétrica** sobre la realidad física del sitio y del proyecto definitivo **Torre Edmon**:

1. **Lindero Izquierdo (Sur) — Edificio de 3 plantas en medianera y de frente angosto**:
   - *"1- el edificio de tres plantas en el lindero izquierdo sur posee al menos un tercio del ancho que se representa y se encuentra apoyado en la medianera con el nuevo edificio."*
   - **Ajuste exacto**: No es un bloque ancho ni separado; es un edificio de departamentos de 3 plantas sobre un lote angosto (aprox. `1/3` del ancho que se había dibujado, es decir `~7,0 a 8,3 m` de frente), **apoyado directamente en la medianera Sur** contra Torre Edmon.

2. **Pendiente pronunciada de la Calle Beato Roque González (Sur → Norte) y adaptación del basamento de Torre Edmon**:
   - *"2- la calle va en una pendiente pronunciada desde ese edificio lindero hasta la barranca estando la entrada y frente del edificio edmon diseñado en adaptacion de esa pendiente con un sistema de escaleras y rampa lateral izquierda estando la entrada de vehiculos mas abajo."*
   - **Ajuste exacto**: La calle Beato Roque González desciende con **pendiente pronunciada de Sur (izquierda, cota más alta junto al edificio de 3 plantas) hacia el Norte (derecha, cota más baja hacia la barranca)**. El frente de `21,00 m` de Torre Edmon se adapta a esa pendiente:
     - En el **sector izquierdo (Sur, parte alta de la vereda, pegado a la medianera Sur)**: se desarrolla la **rampa peatonal lateral izquierda** (con baranda de vidrio templado y cantero con el árbol preservado) que salva suavemente el nivel hacia la explanada de acceso.
     - En el **sector central**: el **sistema de escaleras peatonales (7 alzadas)** que sube desde la vereda en pendiente hasta el pórtico `N° 414` y el Hall de Doble Altura.
     - En el **sector derecho (Norte, parte más baja de la pendiente de la calle)**: se ubica **más abajo** la **entrada de vehículos (portón y rampas a cocheras)** aprovechando la cota inferior de la calzada.

3. **Lindero Derecho (Norte) — Vivienda de 2 plantas apoyada en medianera contra el acceso vehicular y de frente reducido**:
   - *"3- la vivienda de dos plantas que se identifica como el lindero derecho norte se encuentra tambien en medianera contra el acceso de vehiculos del proyecto del edificio torre edmon y se trata de una vivienda mas pequeña que lo representado en su longitud sobre la calle."*
   - **Ajuste exacto**: Tal como surge del `Croquis de Relevamiento` del Agrimensor Camblong (`Parcela 9, Casa N° 430`), la vivienda de 2 plantas está **apoyada directamente en la medianera Norte contra el acceso vehicular de Torre Edmon** (sin calle ni separación en el medio) y tiene una **longitud de frente pequeña sobre la calle Beato Roque González (`~6,0 a 7,5 m`)**, además de estar gravada por la Servidumbre Perpetua de Vista (`≤ 8,50 m / 9,00 m`).

4. **Ubicación real del Pasaje o continuación de la Calle Rocha (pasando la última vivienda, en el extremo final de la calle y sobre el barranco)**:
   - *"4- el pasaje o calle rocha se encuentra pasando esta ultima vivienda y en el extremo final de la calle y sobre el barranco."*
   - **Ajuste exacto**: Caminando hacia el Norte (cuesta abajo) por Calle Beato Roque González, se pasa primero el edificio de 3 plantas, luego los `21,00 m` de Torre Edmon, luego la pequeña vivienda de 2 plantas en medianera, y **recién pasando esta última vivienda de 2 plantas, en el extremo final de la calle y sobre el borde mismo del barranco**, se abre la embocadura del **Pasaje peatonal / continuación de la Calle Rocha**, el cual bordea el barranco hacia el Oeste (pasando por detrás de la vivienda de 2 plantas y frente a la fachada Norte de balcones de Torre Edmon).

5. **Escalera pública en zig-zag desde el final de la calle para bajar caminando a la Costanera**:
   - *"5- existe una escalera en zig zag desde el final de la calle para bajar a la costanera caminando."*
   - **Ajuste exacto**: En ese extremo final de la calle Beato Roque González sobre el borde superior de la barranca nace una **escalera peatonal pública en zig-zag** que desciende por el talud vegetado de la barranca hasta la vereda interna de la Av. Costanera (visible en `barranca.JPG` y `02_ref`).

6. **Corrección de Contaminación Documental sobre la Volumetría y Ubicación del S.U.M. / Terraza Superior**:
   - *"6- la terraza sum se encuentra en el tope superior del edificio torre edmon, no en su frente como lo representaste y el edificio posee la pb de doble altura, trece plantas de departamentos iguales y una terraza con sum, piscina infinita, gym... todo proyectado y con vista frontal al rio parana."*
   - **Diagnóstico forense de por qué ocurrió ese error**: Los archivos `KURI_180220-Superficies.pdf` y `KURI_180220-p TIPO 11 13.pdf` (fechados en julio de 2017) y la Figura 1 del informe de Leoni correspondían a un **anteproyecto viejo descartado de 2017** que ponía un SUM en planta baja y escalonaba los pisos 11 a 13.
   - **Verdad Canónica del Proyecto Definitivo TORRE EDMON (`PLANTA_TIPO_OFICIAL_A05.pdf` + `02_ref`, `03_ref`, `05_ref`, `06_ref`, `09_ref`, `11_ref`, `16_ref`, `25_ref` a `29_ref`)**:
     - **Subsuelos**: Cocheras y servicios.
     - **Planta Baja (PB)**: **Hall de Acceso de Doble Altura** (con recepción, sala de estar/lounge vidriada hacia el frente Este `16_ref`, explanada exterior con rampa peatonal izquierda y escalinata central adaptadas a la pendiente de la calle, y acceso vehicular más abajo a la derecha). **NO hay SUM en el frente de Planta Baja.**
     - **Pisos 1° al 13° (`13 plantas de departamentos iguales`)**: **13 pisos tipo idénticos** de semipisos A y B (`PLANTA_TIPO_OFICIAL_A05.pdf`), sin retiros escalonados en los pisos 11 a 13 (fuste puro y uniforme de 13 niveles residenciales, como muestran `02_ref`, `03_ref`, `05_ref` y `06_ref`).
     - **Piso 14° / Tope Superior del Edificio (`Terraza de Amenities`)**: En el remate superior de la torre se ubica la **Terraza con S.U.M. / Quincho Social Climatizado, Piscina Infinita, Solárium y Gimnasio (`Gym`)**, todo proyectado en el tope del edificio con **vista frontal panorámica al Río Paraná** (`25_ref`, `26_ref`, `27_ref`).
     - **Acción de Cuarentena**: Los PDFs preliminares de 2017 (`KURI_180220-Superficies.pdf` y `KURI_180220-p TIPO 11 13.pdf`) pasan inmediatamente a estado `QUARANTINED / SUPERSEDED (Anteproyecto 2017)` en lo relativo a "Planta SUM en PB" y "Pisos 11-13 retirados".

7. **Morfología y Sección Transversal Exacta de la Av. Costanera Monseñor Kemerer (de Sur a Norte, desde el pie de la barranca hasta el Río Paraná)**:
   - *"7- la costanera es una avenida de tipo paseo, posee una pequeña vereda contra la barranca natural, espacio para estacionamiento y doble via, un pequeño boulevard con especies forestales predominantemente palmeras e iluminacion en altura, luego se repite las vias automotores y una vereda mucho mas amplia que la otra con una senda de bicicletas marcada en verde, unos tres metros de vereda, barandas y luego hasta el rio que se encuentra al menos a 1.5 metros mas abajo un talud de tierra y piedras."*
   - **Secuencia transversal obligatoria (Sur → Norte) para todo corte y render exterior**:
     1. **Barranca natural vegetada** con la **escalera peatonal en zig-zag** que baja desde el final de Calle Beato Roque González.
     2. **Vereda Sur angosta (`pequeña vereda`)** pegada contra el pie de la barranca natural.
     3. **Espacio/dársena para estacionamiento + Calzada vehicular de doble vía (mano Sur/Este)**.
     4. **Pequeño boulevard / cantero central** con **especies forestales predominantemente palmeras** e **iluminación vial en altura**.
     5. **Segunda calzada vehicular de doble vía (mano Norte/Oeste)**.
     6. **Vereda Norte de paseo (mucho más amplia)**: incluye **senda de bicicletas (bicisenda) demarcada en color verde** + **unos `3,00 m` de vereda peatonal** + **barandas metálicas costeras**.
     7. **Talud costero de tierra y piedras (escollera/enrocado)** con un desnivel de **al menos `1,50 m` hacia abajo** desde la vereda/baranda hasta la superficie del agua del **Río Paraná**.

---

### ESTRUCTURA DEL DOCUMENTO DE EVALUACIÓN Y RECTIFICACIÓN A ENTREGAR POR EL RED-TEAM (KIMI 3.1 PRO)

Redacta una **Adenda y Rectificación Normativa Completa (Sección 7 del Estudio Maestro)** que contenga:

1. **7.1. Dictamen de Auditoría sobre las 7 Observaciones del Usuario y Depuración de los Planos Preliminares de 2017 (`KURI_180220`)**:
   - Explicación técnica clara de cómo la infiltración del anteproyecto de julio de 2017 (`KURI_180220-Superficies.pdf` y `KURI_180220-p TIPO 11 13.pdf`) introdujo los falsos "SUM en PB" y "Pisos 11-13 escalonados", y su puesta en cuarentena definitiva frente al proyecto aprobado **Torre Edmon** (**PB en Doble Altura + 13 Plantas Iguales de Semipisos + Piso 14 Terraza Superior con SUM, Piscina Infinita y Gym con vista frontal al Río Paraná**).
2. **7.2. Geometría Exacta del Alzado Este sobre Calle Beato Roque González (Pendiente Sur→Norte, Medianeras, Accesos, Calle Rocha y Escalera Zig-Zag)**:
   - Tabla paramétrica cota por cota y tramo por tramo a lo largo de la Calle Beato Roque González (de Sur a Norte):
     - Tramo 1 (Lindero Izquierdo Sur en medianera): Edificio de 3 plantas de frente angosto (`~7–8 m`, un tercio de lo antes dibujado), en la parte alta de la pendiente.
     - Tramo 2 (Torre Edmon — `21,00 m` en adaptación a la pendiente Sur→Norte): Rampa peatonal lateral izquierda (Sur, cota alta) + Escalinata central hacia el pórtico `N° 414` y el Hall de Doble Altura + Entrada vehicular más abajo (Norte, cota baja de la pendiente).
     - Tramo 3 (Lindero Derecho Norte en medianera): Pequeña vivienda de 2 plantas (`Parcela 9`, `~6–7,5 m` de frente, `≤ 8,50 m` de altura) apoyada en medianera contra el acceso vehicular de Torre Edmon.
     - Tramo 4 (Extremo final de la calle sobre el barranco): Embocadura del **Pasaje / continuación de la Calle Rocha** pasando la vivienda de 2 plantas, y arranque de la **escalera peatonal en zig-zag** que desciende por la barranca hacia la Costanera.
3. **7.3. Sección Transversal Paramétrica de la Barranca y de la Av. Costanera Monseñor Kemerer (7 Franjas de Sur a Norte hasta el Río Paraná)**:
   - Especificación dimensional y material de las 7 franjas desde el pie de la barranca hasta el pelo de agua del Río Paraná (`-1,50 m` bajo la baranda por talud de tierra y piedras).
4. **7.4. Actualización de las Recetas de Cámara y Compuertas Pre-Entrega (Bloqueo Duro de los 7 Puntos)**.
"""

print("Consultando a Kimi 3.1 Pro para evaluar y formalizar las 7 correcciones...")
resp = query_kimi(prompt=prompt, max_tokens=12000)

out_repo = os.path.join(REPO_AUD_DIR, "kimi31_adenda_7_correcciones_urbanas_y_edificio.md")
out_art = os.path.join(OUT_DIR, "kimi31_adenda_7_correcciones_urbanas_y_edificio.md")

with open(out_repo, "w", encoding="utf-8") as f:
    f.write(resp)
with open(out_art, "w", encoding="utf-8") as f:
    f.write(resp)

print(f"Adenda Kimi 3.1 guardada ({len(resp)} caracteres).")
