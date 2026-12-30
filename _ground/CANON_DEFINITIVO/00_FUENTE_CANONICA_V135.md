# 00. FUENTE CANÓNICA ÚNICA — TORRE EDMON (BASELINE V135 — CROQUIS 21/12/2026)

> **Autoridad:** `P0_CANON_V135`. Reemplaza y archiva todo V105–V134 (V109, errata V130, pines V131–V134). Lo anterior vive en `Recursos/_archivo_aislado/legacy_pre_v135/` y **no se lee ni se cita**.
> **Geometría única (JSON):** `01_GEOMETRIA_MAESTRA_V135.json` · **Tags del visor:** `04_TAGS_OBJETOS_VISOR.json` · **Constructor único:** `140_construir_maestro_v135.py` · **Compuerta:** `qa_canon_v135_guard.py`
> **Fuentes (únicas y reales):** `C:\Torre_Edmon_Studio\Croquis nuevo` (hashes en `visor_maestro_edmon/canon/fuentes.yaml`).

## 1. Candados P0 V135

1. **Barandas** de balcones y terraza: **vidrio laminado de perfil, h = 1,11 m**, con zócalo de aluminio. Prohibidos barrotes y parantes metálicos oscuros.
2. **Carpintería de aberturas = aluminio anodizado natural satinado `#C3C7CA`** (marcos de ventanas y puertas-ventana). **Prohibido** negro, antracita o bronce. Material 3D: `M_AluarA40Black` (nombre legacy, color aluminio).
3. **Ascensores A y B: UNA sola puerta por nivel, cara SUR**, hacia el paso/palier (riel de puerta dibujado al Sur en PLANTA TIPO, PLANTA 2DO PISO y SS/PB/EP). Se elimina la doble puerta E/W. **Enmienda V136 (usuario, 21/12/2026):** (a) el ascensor B tiene en PB **dos puertas enfrentadas**: Sur = hall de entrada, Norte = cochera (el resto de niveles conserva una sola puerta Sur); (b) A y B paran en **todas las plantas** (SS, PB, EP y P1..P13); en el visor las aberturas nuevas se generan en tiempo de ejecucion (`visor/v136/puertas.js`). Servicio: puerta Este (SS→P14). Escalera presurizada: puerta Oeste.
4. **Terraza P14:** A y B son **salas/cajas ciegas** (sin puertas) hasta el remate `+50,13`; solo el núcleo central (escalera + ascensor de servicio) sube hasta el tanque `+55,67`.
5. **Cocina (Planta Tipo):** lineal contra la espina central (bacha doble + anafe 4 h + extractor), **heladera de DOS PUERTAS de espalda al muro exterior** con la mesada extendida junto a ella (en L), barra desayunadora `0,74 m` con 2 banquetas, lavadero y toilette. **No existe nicho HE** ni península de 4 butacas.
6. **Balcones:** la **parrilla** (boca `0,68 m` + mesada con bacha) está **junto a la salida de cocina** (`Y = 14,38..16,14`) y **a continuación queda balcón libre** (`1,16 m`, hasta `Y = 17,30`). No está al final. Barra exterior `0,88 m` con 2 banquetas.
7. **Numeración:** el primer piso de departamentos (**NPT +5,72**) se rotula **"2° PISO"** (PB y Entrepiso cuentan como 1°). Su distribución es distinta: **3 unidades** — A `68,82 m²` (Este-Sur), B `98,90 m²` (Este-Norte), C `217,00 m²` (Oeste). Pisos **P2..P13** = Planta Tipo (A `218,00 m²` + B `217,00 m²`).
8. **Área técnica Sur** (`6,08 × 4,19 m`): **vacío sin piso en todos los niveles**; condensadoras A/A en el perímetro inferior, sobre plataformas del ancho de cada equipo, bajo las ventanas laterales.
8b. **Ascensores funcionales:** (V136) A y B paran en SS, PB, EP y pisos (B con doble puerta en PB: hall Sur / cochera Norte); servicio en todos + terraza. A y B no llegan a la terraza (salas de máquinas ciegas `+50,13`, con rejilla y puerta); el núcleo central sube a `+55,67`. Cabinas A/B: madera, pulsadores y pantalla LED (hora, clima, pronóstico, piso, dirección); servicio: metálica, solo pulsadores.
8c. **Portones** de cocheras tipo **reja** (transparentes; ingreso/egreso por aproximación). **Jardín vertical** en el muro medianero Sur. Cocheras con señalética, matafuegos con cartel, baldes de arena y plazas EV.
9. **Niveles NPT:** `SS −2,80 · PB ±0,00 · EP +2,80 · P1 +5,72 · paso 3,06 · P13 +42,44 · techo P13 +45,50 · Terraza +47,01 · remate +50,13 · tanque +55,67`.
10. **Cocheras: 22 (SS) + 17 (PB) + 16 (EP) = 55.** Gym en **EP** (`+2,80`, sin colisionar con la rampa Sur, gálibo 2,25 m) y "salón o gym" `7,00 × 6,40` en la terraza.
11. **Terraza:** pileta rectangular `3,50 × 9,00 m` entre 2 soláriums, galería semicubierta con columnas cilíndricas, quincho Oeste con parrilla interior, salón/gym Este, baños y cabina de filtro. Sin pérgola de lamas, sin piscina en T.
12. **Entorno inmutable (V107) y Georreferencia única (`05_GEO_CANON.json`):** lindero Sur `10,15 m` a tope en `Y = 0,00`, Manzana 214 (Parroquia San Roque, techo verde), barranca arbolada, anfiteatro de hormigón, costanera de 7 franjas. Origen único `LAT0 = -27.35351`, `LON0 = -55.8940528` (`27°21'12.6"S 55°53'38.6"W`). **Fachada río (`+Y`, balcones al Paraná)** a **`6,85° NNE`** verdadero; **fachada calle (`+X`, pórtico 414 sobre Roque González)** a **`96,85° ESE`** verdadero; Puente San Roque González a **`134,7° SE`** (`127,85°` a la derecha de la fachada río `+Y`, `37,85°` desde fachada calle `+X`, nunca enfrente).
13. **Video:** "Blender es la verdad" (V2V con control denso, prompt ≤ 60 palabras). **Óptica** rectilínea 18–24 mm, sin fisheye. **Branding:** intro "POSADAS · COSTANERA", nunca "PISO X".

## 2. Qué se modela y qué no (límites declarados de V135)

- P1: muros extraídos automáticamente de `PLANTA 2DO PISO.pdf` (registro de escala 0,974 vs Planta Tipo); **sin mobiliario ni artefactos**; aberturas de fachada heredadas de la Planta Tipo. La terraza de `9,3 m²` del SE no está modelada.
- Basamento (SS/PB/EP, 55 cocheras, hall) proviene de la vectorización V130 de las láminas 1–3, que **no cambiaron** (mismo SHA-256).
- Fotos de frente y hall (`frente y hall de entrada/`) no se usaron para geometría: solo referencia visual.
