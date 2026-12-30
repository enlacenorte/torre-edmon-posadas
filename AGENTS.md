# REGLAS OBLIGATORIAS DEL PROYECTO — TORRE EDMON (BASELINE CONGELADA V135 — CROQUIS 21/12/2026)

> **Prioridad P0 en este workspace (`c:\Proyecto Antigravity Edmon`):** toda sesión, subagente o script que trabaje en exteriores, interiores, Blender 3D, renders o videos de Torre Edmon DEBE respetar esta baseline V135, basada **únicamente** en los croquis de `C:\Torre_Edmon_Studio\Croquis nuevo`. Todo lo anterior (V105–V134) está archivado en `Recursos/_archivo_aislado/legacy_pre_v135/` y **no se lee ni se reutiliza**.

## 1. ÚNICA FUENTE DE VERDAD VIVA (SOLO LECTURA)
- **Canon V135 (candados):** `_ground/CANON_DEFINITIVO/00_FUENTE_CANONICA_V135.md`
- **Geometría única (JSON, errata ya fusionada):** `_ground/CANON_DEFINITIVO/01_GEOMETRIA_MAESTRA_V135.json`
- **Tags canónicos del visor 3D:** `_ground/CANON_DEFINITIVO/04_TAGS_OBJETOS_VISOR.json` (leer con `python visor_maestro_edmon/tools/tags_a_prompt.py` ANTES de cualquier prompt; los tags no pisan los candados).
- **Constructor único del modelo 3D:** `140_construir_maestro_v135.py` → `visor_maestro_edmon/assets/v112_torre_integral.glb` (+ `Recursos/03_Modelos_3D_y_Blender/Modelo_Maestro_Blender/torre_edmon_integral_v135.blend`).
- **Fuentes y hashes:** `visor_maestro_edmon/canon/fuentes.yaml`.
- **Entorno base inmutable (solo lectura, no modificar):** `costa_posadas_maestro_v107_hd.blend` (`SHA256: 90C1704E2FB155EDAA5F53D418EF4DC89CC7CDFF3987F96ACCCB4F0B7DEE1DC6`).
- **Compuerta vigente:** `qa_canon_v135_guard.py` (se conserva `qa_canon_v107_guard.py` solo para auditar el entorno base).

## 2. CUARENTENA ESTRICTA
- Todo bajo `Recursos/_archivo_aislado/` está **PROHIBIDO** citar, leer o reutilizar (incluye `legacy_pre_v135/`).
- Nunca elegir imágenes de `Catalogo_Renders_Referencia_Folleto/` por nombre de archivo.

## 3. CANDADOS P0 V135
1. **Barandas** de balcones y terraza: vidrio laminado **de perfil**, `h = 1,11 m`, zócalo de aluminio. Prohibidos barrotes/parantes.
2. **Carpintería de aberturas = aluminio anodizado natural `#C3C7CA`**. Prohibido negro, antracita o bronce oscuro.
3. **Ascensores A y B: UNA puerta por nivel; pisos P1..P13 y EP-A cara SUR; en SS A cara OESTE y B cara ESTE; en PB A cara ESTE (enmienda V139 del usuario 21/12/2026: se ve al entrar al hall) y B cara ESTE; en EP-B cara ESTE** (enmienda V136 del usuario: B tiene DOS puertas enfrentadas en PB, Sur = hall y Norte = cochera; A y B paran en todas las plantas SS..P13) (apertura automática central, botón de llamado y pantalla de piso con flechas; paradas: A = PB y pisos; **B = SS, PB, EP y pisos** (único que sirve estacionamientos); servicio = todos + terraza; cabinas A/B en madera con pantalla LED, servicio metálico sin pantalla) (hacia el paso/palier). Prohibida la doble puerta E/W. Terraza: A y B son salas ciegas hasta `+50,13`; el núcleo central sube hasta `+55,67`.
3b. **Hall de entrada PB (enmienda V143 del usuario 21/12/2026):** TODAS sus paredes y columnas van revestidas en **mármol negro brillante veteado**, respetando estrictamente la distribución y tabiquería de `PLANTA BAJA.pdf`.
4. **Cocina:** lineal contra la espina; **heladera de DOS PUERTAS de espalda al muro exterior con la mesada extendida junto a ella**; barra `0,74 m` con 2 banquetas. Sin nicho HE ni península de 4 butacas.
5. **Balcón:** la parrilla (`0,68 m` + mesada) está junto a la cocina y **a continuación queda balcón libre** (`1,16 m`); no está al final. Barra exterior `0,88 m` con 2 banquetas.
6. **Numeración y plantas:** el primer piso de deptos (`+5,72`) es el **"2° PISO"** con **3 unidades** A `68,82` / B `98,90` / C `217,00 m²`. P2..P13 = Planta Tipo (A `218` + B `217 m²`).
7. **Área técnica Sur** (`6,08 × 4,19 m`): **VACÍO sin piso en todos los niveles**; equipos A/A en el perímetro inferior sobre plataformas del ancho de cada equipo, bajo las ventanas laterales.
8. **Niveles NPT:** `SS −2,80`, `PB ±0,00`, `EP +2,80`, `P1 +5,72`, paso `3,06`, `P13 +42,44`, techo P13 `+45,50`, Terraza `+47,01`, remate `+50,13`, tanque `+55,67`.
9. **Cocheras:** `22 SS + 17 PB + 16 EP = 55`. **GYM en EP** y "salón o gym" en la terraza.
10. **Terraza P14:** pileta `3,50 × 9,00`, 2 soláriums, galería semicubierta con columnas cilíndricas, quincho Oeste con parrilla interior, salón/gym Este. Sin pérgola de lamas ni piscina en T.
11. **Entorno inmutable V107:** lindero Sur `10,15 m` en `Y = 0,00`, Manzana 214 (Parroquia San Roque techo verde), barranca arbolada, anfiteatro de hormigón, costanera 7 franjas.
12. **Georreferenciación:** lote `(-27.35351, -55.8940528)`, frente `+Y` a `6,9° NNE` (azimut catastral de calle Roque Gonzalez; el 47,1° del canon previo estaba desactualizado, V138); **Puente San Roque González a `134,7° SE`** (`3,07 km`), nunca enfrente.
13. **Video "Blender es la Verdad":** sin keyframes generativos ni I2V/FLF2V en tomas `> 3 s`; V2V con control denso; prompt `<= 60` palabras (materiales, luz, clima).
14. **Óptica rectilínea** `18–20 mm` (interiores) / `20–24 mm` (exteriores), 16:9; prohibido fisheye.
15. **Branding en videos:** intro solo `"POSADAS · COSTANERA"`; nunca `"PISO X"`.

## 4. COMPUERTA OBLIGATORIA PRE-RENDER
```powershell
python "C:\Proyecto Antigravity Edmon\qa_canon_v135_guard.py" --verify-baseline
python "C:\Proyecto Antigravity Edmon\qa_canon_v135_guard.py" --check-script "<ruta_script_o_prompt>"
```
Para prompts de video V2V agregar `--video-prompt`.
