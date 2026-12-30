# Auditoría Forense RedTeam — Pipeline 3D PBR + IA Generativa (`v100` → `v101`)

**Fecha:** 2026-11-13  
**Alcance:** Auditoría forense de [`94_construir_blender_canonico_v100.py`](file:///c:/Proyecto%20Antigravity%20Edmon/94_construir_blender_canonico_v100.py), [`95_render_seedream5_v100_06J.py`](file:///c:/Proyecto%20Antigravity%20Edmon/95_render_seedream5_v100_06J.py), todos los pases `v100_canon_passes` (`06J` y `verif_z1..z6`), benchmark real en Blender 4.2.16 LTS y arquitectura definitiva `v101`. *(Cero créditos consumidos en fal.ai).*

---

## 1. Diagnóstico Forense: Por qué falló `Seedream 5 Pro Edit` en `06J`

### Métricas reales de alineación geométrica (Canny ±4 px vs pase 3D Blender)

| Par comparado | Global Edge Recall | Tower ROI Edge Recall | Pisos Torre Edmon | Veredicto |
| :--- | :---: | :---: | :---: | :--- |
| `06I_blender_beauty` vs `06I_Costanera_Curva_Krea3_Edit` | **0.830** | **0.938** | **13** | **PASS estructural** |
| `06I_blender_beauty` vs `06I_Costanera_Curva_Seedream5_Pro` | 0.791 | 0.826 | 13 | Marginal |
| `06J_blender_beauty` vs `06J_Costanera_Curva_v100_Seedream5_Pro` | **0.740** | **0.586** | **~9** | **FAIL crítico (-35.2 pp vs Krea 3)** |

### Tres causas raíz del desvío en `06J_Costanera_Curva_v100_Seedream5_Pro.png`

1. **Entrada Blender plana/facetada + Freestyle + cajas blancas vecinas (`06J_blender_beauty.png`):**
   - El pase Beauty EEVEE Next (`1920×1080`, `mean_rgb=[186.7, 198.0, 191.9]`) usa `Principled BSDF` planos sin mapas de ruido/bump/fresnel, trazos **Freestyle de 1.05 px** (`#171F29`), árboles `icosphere` (`subdivisions=2`) poligonales, río/asfalto/terreno sin textura y **grandes cubos blancos (`EdifOSM_*`)** pegados a la base derecha de Torre Edmon.
   - Al parecer un diagrama CAD/toon sin señal PBR real, Seedream trata la imagen como un borrador semántico libre y re-inventa la escala de los pisos (~40 % más altos por losa ⇒ **9 pisos** en vez de **13**) y desplaza el encuadre hacia la derecha.

2. **Prompt de 2.235 caracteres con comandos de edición destructiva + `enhance_prompt_mode="standard"`:**
   - [`95_render_seedream5_v100_06J.py`](file:///c:/Proyecto%20Antigravity%20Edmon/95_render_seedream5_v100_06J.py) envía `PROMPT_06J` (`2.235` chars) con `enhance_prompt_mode: "standard"` (que activa el reescritor LLM interno de Seedream y diluye el anclaje espacial frente a `"fast"`).
   - La orden *"CRITICAL BASE DETAIL: ... ZERO extra large white base buildings..."* frente a una imagen que **sí contiene cubos blancos grandes en la base** forzó al modelo a inpaint/reconstruir toda la mitad derecha de la escena, re-anclando la torre y reduciendo el conteo de pisos.
   - La orden *"panoramic elevator tower (with vertical white stripe) PHYSICALLY CONNECTED to the stage wing by an upper cantilevered bridge and adjoining exterior concrete stairs down the slope"* mientras en `06J_blender_beauty.png` el ascensor real (`U=122.4, V=12.5`, lado Este) quedaba pequeño y oculto tras el escenario provocó que Seedream **inventara una torre de ascensor enorme del lado Oeste/visible del escenario**, entre el anfiteatro y la barranca de Torre Edmon.

3. **Referencia única (`image_urls: [beauty_url]`) sin ControlNet ni foto real de soporte:**
   - `bytedance/seedream/v5/pro/edit` no recibe mapas `Depth`/`Canny` en la llamada y, sin una `<image-2>` fotográfica real de Posadas, compensa la falta de detalle PBR de `06J_blender_beauty.png` alucinando geometría nueva. En contraste, en `06I`, `krea/v3/edit` (`<image-1>` + `reasoning_level="high"` + `seed`) mantuvo **93,8 %** de los bordes de la torre y los **13 pisos exactos**.

---

## 2. Auditoría de Defectos 3D en `v100` (`06J` y `verif_z1..z6`)

### 2.1. `verif_z3_roque_gonzalez_pb.png` — Muro vidriado inventado frente a cocheras
- **Objeto defectuoso:** `Edmon_Sur_Vidrio_HallPB` en [`94_construir_blender_canonico_v100.py#L795`](file:///c:/Proyecto%20Antigravity%20Edmon/94_construir_blender_canonico_v100.py#L795):
  `U=[18.20..35.80]`, `V=[0.25..0.45]`, `Z=[15.40..20.55]`.
- **Qué rompe:** Crea una pared vidriada continua de **17,60 m × 5,15 m** que sale **6,89 m por fuera** del fuste (`U=28.91`) y **10,55 m por fuera** del cierre Este real del Hall (`U=25.25`), cruzando la playa de maniobras de cocheras hasta `U=35.80`, **chocando perpendicularmente contra el portón blanco de listones (`U=35.14..36.18`)** y sobresaliendo **2,66 m por encima** del techo del ala de cocheras (`Z=17.89`).
- **Verdad verificada en [`edificio_completo_meshes_uvz_v80_clean.npz`](file:///c:/Proyecto%20Antigravity%20Edmon/Recursos/04_Fotografia_Dron_y_Renders/Pases_ControlNet_y_ZDepth/passes_maestros_3d/edificio_completo_meshes_uvz_v80_clean.npz), [`especificacion_arquitectonica_real.json`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/relevamiento_v100/especificacion_arquitectonica_real.json), [`osm_topografia_450m.json`](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/relevamiento_v100/osm_topografia_450m.json) y renders oficiales `08_ref` / `15_ref`:**
  - **Calle Beato Roque González 414** corre por el borde **ESTE** (`U=41.3..45.0 m`, way OSM `43573581`). *(Nota: el texto antiguo de [`RELEVAMIENTO_FACHADA_Y_HALL_ENTRADA_TORRE_EDMON.md`](file:///c:/Proyecto%20Antigravity%20Edmon/RELEVAMIENTO_FACHADA_Y_HALL_ENTRADA_TORRE_EDMON.md) tenía los ejes U invertidos en §2.4/4.1, ya corregido en [`edmon_pipeline_config.json`](file:///c:/Proyecto%20Antigravity%20Edmon/edmon_pipeline_config.json) `ssot_fixes`).*
  - El **Hall en doble altura (`h=5,23 m`, `Z=15.38..20.61`)** cierra únicamente en su frente Norte retranqueado `3,31 m` (`V=14.09, U=17.68..25.05`, tras las 5 columnas monumentales PB) y en su lateral Este (`U=25.05..25.25, V=3.35..14.09`), más las ventanas de Entrepiso (`U=27.83..28.03, V=0.24..6.44, Z=18.18..20.61`).
  - El **Ala Este de Cocheras** (`U=28.08..41.47, V=-0.06..20.93, Z=12.10..17.89`) tiene portones vehiculares metálicos/vidriados en `U=35.14..36.18` (triángulos NPZ verificados en `U=35.29..36.23, V=3.30..14.48, Z=15.31..17.79`), libres por el frente Sur.
- **Defectos adicionales en PB:** `rm_base_fuera_huella` (`L718`) recortó 58 triángulos legítimos del basamento Oeste (`U<0, Z=14.58..23.23`), la calzada/vereda de Roque González se solapa con el terreno verde y en `verif_z6` se ven dos picos triangulares blancos diagonales en las esquinas SE/SW de la base.

### 2.2. `verif_z4_interior_anfiteatro.png` — 2 triángulos verdes sobrantes frente al escenario
- **Causa matemática exacta ([`94_construir_blender_canonico_v100.py#L621-L653`](file:///c:/Proyecto%20Antigravity%20Edmon/94_construir_blender_canonico_v100.py#L621-L653)):**
  - `terrain_z()` excava la olla y fosa con `(r_bowl < 48.0 and fwd_b < 14.0) or (10.0 <= fwd_b <= 30.0 and lat_b < 24.0)` sobre una grilla regular gruesa de **5,5 m de paso**.
  - La huella real del escenario (`esc_poly`: `U=[80.6..124.5], V=[5.3..39.6]`, `fwd_b` hasta `~40 m`, `lat_b` hasta `~29 m`, con `asc_center=(122.4, 12.53)`) excede esa caja; las celdas de 5,5 m que cruzan el borde saltan abruptamente de `Z=0,45 m` a `Z=11–14 m`, proyectando **dos cuñas triangulares verdes** frente a ambos flancos del escenario (y un montículo verde que entierra parte de `Anfi_EscaleraEste`, visible en `verif_z1`). Además falta una losa solada en el foso (`m_cesped` queda expuesto).

### 2.3. Otras vistas (`verif_z1`, `verif_z2`, `verif_z5`, `verif_z6`) y Benchmark Hardware Blender 4.2.16 LTS
- **`verif_z1_paseo_anfi_300m`:** `Anfi_EscaleraEste` sufre Z-fighting dentro de la barranca de 5,5 m; ladera verde plana sin textura ni arbustos.
- **`verif_z2` / `verif_z5_parque360`:** Z-fighting entre `Via_*` (`z+0.08`) y `Senda_*` (`z+0.09`); edificios cívicos/Legislatura sin textura ni articulación.
- **Benchmark medido en esta PC (`costa_posadas_canon_v100.blend`, `1920×1080`):**
  - **Hardware:** CPU `Intel Core i5-14450HX` (**sin GPU detectada** por Cycles en OPTIX/CUDA/HIP/ONEAPI).
  - **`BLENDER_EEVEE_NEXT` (32 TAA samples):** **`56,72 s / frame`**.
  - **`CYCLES` CPU (32 samples + Adaptive `0.03` + OpenImageDenoise):** **`169,93 s / frame`** (Peak Mem `572,56 MB`) y además presenta **artefactos negros en las barandas de vidrio de pisos 2–3** (`MAT_VIDRIO_BARANDAS`, `alpha=0.42` sobre caras dobles/solapadas del NPZ sin bypass `Is Shadow Ray` ni `Max Bounces=12`).

---

## 3. Arquitectura Definitiva `v101`

### 3.1. Motor Blender y Correcciones Geométricas (`96_construir_blender_canonico_v101.py`)
1. **Motor primario recomendado:** **`BLENDER_EEVEE_NEXT` con Raytracing (`use_raytracing=True`), GTAO (`use_gtao=True`), sombras suaves (`use_soft_shadows=True`), `taa_render_samples=24`, y `use_freestyle=False` en el pase Beauty** (~35–60 s/frame vs ~3 min en Cycles CPU). Cycles CPU (48 samples + OIDN, `transmission/transparent bounces=12`, bypass `Light Path -> Is Shadow Ray`) queda solo para close-ups Hero puntuales tras soldar/limpiar barandas.
2. **Fixes 3D obligatorios:**
   - **PB Torre Edmon:** Eliminar `Edmon_Sur_Vidrio_HallPB` (`L795`). Conservar solo cerramientos reales del NPZ (`V=14.09`, `U=25.15`, `U=27.93`). Corregir `rm_base_fuera_huella` para no borrar basamento Oeste válido, limpiar picos diagonales SE/SW y deprimir `-0,25 m` el terreno bajo Calle Roque González (`U=40.5..46.0`) y ala cocheras (`U=28..41.5, V=0..21`).
   - **Anfiteatro:** Subdividir la malla local a **1,75 m** (`U=[45..150], V=[-55..55]`), ampliar excavación a `lat_b < 32.0, fwd_b < 45.0` (100 % del escenario + ascensor + escalera con transición coseno suave), colocar solado de foso `m_anf_horm` a `Z=0.50 m` y elevar `Anfi_EscaleraEste` `+0.25 m`.
   - **Parque y Calles:** Separar alturas (`Via +0.06 m`, `Explanada +0.08 m`, `Senda +0.11 m`) para 0 % Z-fighting.
   - **Entorno en `CAM_01`:** Bajar prominencia/apantallar con arboleda real las cajas blancas `EdifOSM_*` pegadas a Torre Edmon para no depender de órdenes negativas en el prompt.

### 3.2. Shaders Procedurales PBR en Blender 4.2 (sin texturas externas pesadas)
- **Río Paraná (`ENV_Rio_Parana`):** Doble `TexNoise` anisotrópico (`Scale=18` + `Scale=115`) → `Bump(Strength=0.16, Distance=0.06)` + `Fresnel(IOR=1.333)` controlando `Roughness` (`0.03..0.15`) y tinte `#163747`→`#2C5C6E`.
- **Escollera basáltica (`ENV_Escollera_Basalto`):** 4 prototipos de roca desplazados (`subdivisions=2` + noise displacement), **900+ instancias densas** sobre `F7_PuntaGomez_Basalto`, shader `TexVoronoi(F1, Scale=3.5)` + `TexNoise(Scale=20, Detail=10)` → `Bump(Strength=0.75)` y `ColorRamp` carbón/basalto/óxido ocre (`#222427..#5C493C`).
- **Césped / Barranca (`ENV_Cesped_Parque`):** Triple escala `TexNoise` (`0.07`, `5.5`, `42.0`) → `ColorRamp` (`#26511F..#667834`) + `Bump(Strength=0.32)` + `Roughness=0.82`.
- **Árboles densos multi-copa:** 5 prototipos orgánicos de 8–12 lóbulos fusionados con `Noise` vertex displacement + `use_smooth=True`, variación por `Object Info -> Random` (verdes Misiones + lapachos rosa `#D96B98` y amarillo `#E5C039`). *Cero árboles en Franja 7.*
- **Asfalto (`ENV_Asfalto`):** `TexNoise(Scale=95, Detail=12)` + `TexVoronoi(Scale=190)` → `Bump(Strength=0.22)`, `Roughness` `0.55..0.78`.
- **Solado Terracota / Crema (`ENV_Paseo_Terracota`, `ENV_Paseo_Crema`):** `TexBrick(Scale=3.8, Mortar Size=0.028)` con junta `#6B645C` y `Bump(Strength=0.28)`.
- **Torre Edmon PBR:** Hormigón `#EDE6DB` con `TexNoise(Scale=14)` + `Bump(0.07)`; perfilería Aluar A40 `#181818` (`Metallic=0.85, Roughness=0.26`); vidrios con `Layer Weight (Facing)` (`IOR=1.52, Roughness=0.04, Coat=0.35`) + `Is Shadow Ray -> Transparent BSDF` en Cycles.

### 3.3. Estrategia `fal.ai` y Validación `edmon_rag.py`
- **Motor Principal (`krea/v3/edit`):**
  - `image_urls`: `[beauty_pbr_url (<image-1>), real_site_costanera_url (<image-2>, p.ej. 2472_1322098044.jpg)]`
  - `reasoning_level: "high"`, `image_size: {"width": 1856, "height": 1044}`, `output_format: "png"`, `seed: 606101`
- **Alternativa A/B (`bytedance/seedream/v5/pro/edit`):** usar **`enhance_prompt_mode="fast"`** (nunca `"standard"`), entrada PBR limpia sin Freestyle ni cubos blancos, y prompt ≤ 1.500 caracteres sin negaciones destructivas (`ZERO ...`).
- **Prompt v101 (1.498 chars — verificado con `edmon_rag.py gate --topic costanera` → `status: PASS`, `missing_required_groups: []`, `forbidden_hits: []`):**
  > `<image-1> Photorealistic late-afternoon Golden Hour aerial photograph of Posadas Costanera curving around Punta Gomez, strictly preserving the exact camera angle, framing, 13-story tower height, and 3D geometry of <image-1> with zero structural edits. Center-right on the dense lush Misiones green bluff with pink lapachos stands Torre Edmon: 13 residential floors plus 14th-floor white coffered bilateral pergola, ivory-sand concrete slabs (#EDE6DB), oak soffits, matte black frames, 90-degree balcony corners, central spine, twin 12.55m glass-balustrade balcony wings with built-in parrilla BBQ niches on every level. Left along the bluff stands the Manuel Antonio Ramirez Amphitheatre: compact stone retaining wall with folkloric mural only at the amphitheatre base, topped by the slate-blue Alcibiades Alarcon stage building, black steel columns, and east anthracite elevator. Foreground divided two-way Avenida Costanera: narrow inner concrete sidewalk, South asphalt carriageway, yellow-curbed central median with Pindo palms and straight lighting poles with double-arm fixtures, North carriageway with straight poles, bike lane next to the road (#3B6E4C) with 3 sparse black slatted benches with white cylindrical legs near the road facing the river, terracotta (#A8483B) and cream (#E2D8C5) tiled promenade, and purely mineral basalt rock revetment embankment into the bronze-blue Parana River. Golden Hour sky with light wispy clouds, realistic reflections, 35mm architectural photography.`
- **Compuerta post-generación obligatoria:** Rechazar automáticamente cualquier output cuyo `tower_roi_edge_recall < 0.85` o `global_edge_recall < 0.78` frente al render PBR de Blender.
