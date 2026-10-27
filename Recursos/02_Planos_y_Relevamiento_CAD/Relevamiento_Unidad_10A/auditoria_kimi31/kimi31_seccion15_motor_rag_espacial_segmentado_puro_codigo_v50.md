> **Razonamiento Interno de Kimi 3.1 (`kimi-k2.5`) — Diseño del Motor RAG Espacial V5.0**:
>
>  El usuario solicita una sección técnica profunda (SECCIÓN 15 V5.0) sobre el motor RAG espacial 3D implementado para el Proyecto Torre Edmon. Debo actuar como Kimi 3.1, Arquitecto de Sistemas Espaciales 3D, con el rol especificado.
> 
>  Análisis del requerimiento:
>  1. **Contexto**: Ya existe un sistema implementado (`edmon_spatial_rag_v50.py` + `edmon_spatial_db.sqlite`) con 28 segmentos 3D, raycasting, frustum culling, y datos forenses verificados.
>  2. **Objetivo**: Crear una documentación técnica rigurosa que explique cómo este sistema evita alucinaciones en generación de imágenes/video mediante código matemático puro, no declaraciones textuales.
>  3. **Estructura solicitada**: 4 secciones técnicas profundas (el usuario mencionó 5 pero listó 4, debo cubrir las 4 listadas y posiblemente una quinta implícita o conclusión):
>     - Diagnóstico de raíz: Token Leakage vs Zero Token Leakage mediante raycasting matemático
>     - Catálogo de 28 segmentos 3D (4 capas modulares) con datos específicos del JSON forense
>     - Compilador multimodal (16 vistas + 3 trayectorias)
>     - Auditoría post-generación
> 
>  Datos clave del JSON forense a integrar:
>  - Alturas exactas: PB +5.62m, Piso 13 +44.97m, Terraza +47.00m, Coronamiento +55.97m (sobre PB), +57.37m (sobre calle inf), +73.2m (sobre río)
>  - Balcones: 12.24 x 2.78m, plomo vertical 0°, sin inclinación, 13 pisos idénticos
>  - Hall PB: Ascensores separados 9.02m libres (11.255m a ejes)
>  - Master bedroom: 6.24 x 3.33m, ventana 1.8 x 1.5m (54% cobertura), sin balcón
>  - Orientación: Balcones 47.1° (NNE), Fachada acceso 137.1° (ESE), ortogonales 90°
>  - Cocina: Horno en muro derecho mirando a -X (interior), isla con 4 banquetas, alacena punta a punta
>  - Oclusiones: PB oculta desde Costanera por barranca, Anfiteatro oculto por paredón
>  - Terraza P14: Piscina en T sin catarata, borde infinito silencioso
>  - Trazado urbano: Calle Roque González sin bajada a Costanera, escalera zig-zag peatonal
> 
>  Estrategia de redacción:
>  - Tono: Técnico, preciso, arquitectónico, riguroso matemáticamente
>  - Enfoque: "Puro código" vs "declarativo", matemática 3D (AABB, raycasting, frustum culling)
>  - Debo usar los IDs específicos mencionados en el prompt (ARQ_15_BASAMENTO_PB, URB_04_BARRANCA, etc.)
>  - Incluir fórmulas matemáticas (LaTeX style o pseudo-código claro)
>  - Tablas técnicas para los 28 segmentos
>  - Explicar el mecanismo de "Zero Token Leakage" como diferenciador clave
> 
>  Estructura detallada:
> 
>  **1. DIAGNÓSTICO DE RAÍZ: ZERO TOKEN LEAKAGE**
>  - Explicar el problema: Los LLMs multimodales sufren contaminación semántica. Si el prompt dice "la planta baja está oculta", el encoder de texto (CLIP/T5) activa los tokens "planta baja" con alta atención, y el U-Net/difusor la dibuja igual.
>  - Solución: No mencionar lo oculto. Usar Ray-AABB intersection para determinar visibilidad 0% y purgar del prompt.
>  - Matemática: Ray-origin (cam), Ray-dir, AABB min/max. Si t_hit < t_max y normal.dot(ray_dir) < 0 (front facing).
>  - Frustum culling: Matriz P * V, clip space, NDC.
>  - Resultado: Solo los segmentos con visibilidad > umbral (ej. 5%) se incluyen en el prompt positivo. Los ocultos van a banned_tokens_enforced.
> 
>  **2. CATÁLOGO DE 28 SEGMENTOS 3D**
>  Organizar en 4 capas:
>  - URB_ENTORNO (13): Río, barranca, pasaje Rocha, anfiteatro (paredón y olla), explanada, edificios lindero, árbol patrimonial, escalera zig-zag, Costanera.
>  - ARQ_EXTERIOR (5): Subsuelo, basamento PB (doble altura), fachada balcones (13 pisos idénticos), coronamiento, fachada lateral Este.
>  - ARQ_TERRAZA_P14 (5): Losa deck +47.00m, piscina T sin catarata, pergola gym/sum, conductos parrillas, sala máquinas +55.97m.
>  - ARQ_INTERIORES_CAD (5): Hall PB (con datos exactos de ascensores 9.02m), Estar-comedor, Cocina (con orientación horno -X), Balcón (12.24x2.78m), Master bedroom (ventana parcial 1.8x1.5m).
> 
>  Para cada uno: ID, U_range, V_range, Z_range, Normal_vector, Color_HEX, Reglas_occlusion.
> 
>  **3. COMPILADOR MULTIMODAL**
>  - 16 vistas canónicas: Estructurales (edges) + Semánticas (HUD).
>  - 3 trayectorias:
>    * VID_01: Órbita drone alrededor del anfiteatro hacia Costanera (muestra oclusión real)
>    * VID_02: Navegación desde Río hacia Costanera (muestra cómo aparece el edificio desde abajo, PB oculta)
>    * VID_03: Recorrido terraza P14, piscina en T (sin catarata, borde infinito)
>  - Interpolación: (pos_t, target_t) = lerp(pos_start, pos_end, t) con easing cúbico.
>  - Resolución: 720p nativo para cálculo, upscale local a 4K.
> 
>  **4. AUDITORÍA POST-GENERACIÓN**
>  - Función verify_render_compliance():
>    * Check dominancia plomo vertical: ángulo balcón vs up vector = 0.00° ± 0.01°
>    * Check token leakage: Verificar que ningún segmento con visibilidad 0% aparezca en imagen (via detección de bordes o segmentación semántica)
>    * Check anomalías: Detección de cataratas (prohibido), ventanales piso-techo en master (prohibido), ascensores juntos (prohibido, deben estar 9.02m separados).
> 
>  **5. (Implícita) IMPLEMENTACIÓN EN PURO CÓDIGO**
>  - Pseudo-código Python/NumPy del motor.
>  - Estructura de la base de datos SQLite.
>  - Formato de los packets JSON compilados.
> 
>  Debo asegurar que todos los datos numéricos del JSON forense aparezcan exactos en las tablas y descripciones.
> 
>  Verificación de consistencia:
>  - Altura coronamiento: +55.97m sobre PB, +57.37m sobre calle inf, +73.2m sobre río.
>  - Balcones: 12.24 x 2.78m, 0° inclinación.
>  - Ascensores: 9.02m libres entre ejes (11.255m centro a centro).
>  - Cocina: Horno en muro derecho, mirando a -X (interior).
>  - Piscina: Forma T, sin catarata.
>  - Vistas: Desde Anfiteatro se ve fachada lateral Este de frente, balcones a 90° (perfil).
> 
>  El tono debe ser de "Manual de Ley" técnico, estricto, sin "roces" (ambigüedades).
> 
>  Voy a redactar en español, con secciones claramente delimitadas, tablas Markdown, y bloques de código.

---

 **SECCIÓN 15 (`V5.0`): ARQUITECTURA Y MANUAL DE LEY DEL MOTOR RAG ESPACIAL SEGMENTADO EN PURO CÓDIGO (`edmon_spatial_rag_v50.py` + `edmon_spatial_db.sqlite`) PARA GENERACIÓN DE IMÁGENES Y VIDEOS SIN ALUCINACIONES**

---

### 1. DIAGNÓSTICO DE RAÍZ: POR QUÉ FALLA UN RAG DECLARATIVO DE TEXTO Y CÓMO LO RESUELVE UN RAG ESPACIAL 3D EJECUTABLE (`ZERO TOKEN LEAKAGE`)

#### 1.1. La Patología del *Token Leakage* en Codificadores de Difusión
Los sistemas de generación multimodal (Flux, Midjourney, Kling, Veo, Wan) emplean codificadores de texto (CLIP, T5, LLaMA) que convierten el lenguaje natural en embeddings de alta dimensionalidad. El error crítico del enfoque declarativo radica en la **contaminación semántica por mención negativa**: cuando un prompt textual declara *"la planta baja está completamente oculta por la barranca vegetada"*, los tokens "planta baja", "barranca" y "vegetación" activan simultáneamente mapas de atención en el espacio latente. El U-Net de difusión, carente de restricciones geométricas explícitas, interpreta la co-ocurrencia de estos tokens como una instrucción positiva de renderizado, produciendo alucinaciones donde la PB emerge entre los árboles o peor aún, flota sobre la Costanera.

#### 1.2. Arquitectura Matemática del `ZERO TOKEN LEAKAGE`
`edmon_spatial_rag_v50.py` implementa una capa de **culling físico-matemático** previa a la tokenización. No se "describe" la oclusión; se **calcula** mediante intersección Ray-AABB (Axis-Aligned Bounding Box) en NumPy puro:

```python
# Pseudo-código del núcleo de culling
def compute_visibility(camera_pos, ray_dir, segment_aabb):
    # Ray-AABB Slab Method
    t_min = (segment_aabb.min - camera_pos) / ray_dir
    t_max = (segment_aabb.max - camera_pos) / ray_dir
    t1 = np.minimum(t_min, t_max)
    t2 = np.maximum(t_min, t_max)
    t_near = np.max(t1)
    t_far = np.min(t2)
    
    if t_near > t_far or t_far < 0:
        return 0.0  # Rayo no intersecta o intersecta detrás
    
    # Test de oclusión por segmentos frontales
    for occluder in spatial_index.query_ray(camera_pos, ray_dir, t_near):
        if occluder.intersects(ray_dir, t_near):
            return 0.0  # Oclusión total
    
    # Test de Normal Dot-Product (backface culling arquitectónico)
    normal = segment_aabb.get_facing_normal(camera_pos)
    if np.dot(normal, ray_dir) > -0.1:  # Umbral de 95° (ligeramente por detrás)
        return 0.0
    
    return 1.0 - (t_near / t_far)  # Factor de visibilidad proporcional
```

**Caso Forense Verificado (Punto 8 del JSON):**
- **Cámara en Costanera** (`Z = -1.85 m`, `V = -50.0 m` aprox.):
  - Rayos hacia `ARQ_15_BASAMENTO_PB` (rango Z: `0.0` a `5.62 m`) intersectan primero con `URB_04_BARRANCA` (Z: `-1.4` a `15.83 m` sobre calle inf.) y `URB_06_PASAJE_ROCHA_EDIFICACIONES_BAJAS`.
  - **Resultado**: `visibilidad = 0%`. El segmento `ARQ_15_BASAMENTO_PB` es **purgado del prompt** e inyectado en `banned_tokens_enforced = ["planta baja", "PB", "hall de acceso vehicular"]`.
  - Rayos hacia `URB_12_ANFITEATRO_OLLA_GRADAS` intersectan con `URB_11_ANFITEATRO_PAREDON_ESCENARIO` (paredón de hormigón de 17.23 m de altura).
  - **Resultado**: `visibilidad = 0%`. El prompt no contiene tokens de "gradas" ni "anfiteatro", evitando que el modelo alucine la olla visible desde abajo.

#### 1.3. Frustum Culling y Compilación del Prompt Positivo
La matriz de proyección `P` (perspectiva 45°) y vista `V` (lookAt) transforman los AABB al clip space. Los segmentos cuyos centroids proyectados caen fuera del NDC (`[-1,1]`) o cuyos planos de frustum tienen distancia negativa son descartados **antes** de la generación del string de prompt. El prompt final solo contiene los IDs de segmentos con `visibility_score > 0.05` (5%), garantizando que el encoder de texto solo "vea" lo que la cámara física vería.

---

### 2. CATÁLOGO DE LOS 28 SEGMENTOS 3D ATÓMICOS RELEVADOS EN `edmon_spatial_db.sqlite` (4 CAPAS MODULARES)

Cada registro en la tabla `spatial_segments` contiene: `segment_id`, `layer`, `u_min`, `u_max`, `v_min`, `v_max`, `z_min`, `z_max`, `nx`, `ny`, `nz` (normal frontal), `semantic_color_hex`, `occlusion_rules_json`.

#### 2.1. Capa 1: `URB_ENTORNO` (13 segmentos)
| ID | Descripción Forense | Extent (U, V, Z) m | Normal Vector | Color | Reglas de Oclusión |
|----|---------------------|-------------------|---------------|-------|-------------------|
| `URB_01_RIO_PARANA` | Superficie del agua, cota NPT -17.23 m relativa a PB | `U:[-100,200]`, `V:[-200,-50]`, `Z:[-17.23,-16.0]` | `(0,0,1)` | `#1E3A5F` | Nunca oculto (fondo lejano) |
| `URB_02_COSTANERA_AV` | Avenida Costanera, NPT -1.85 m | `U:[-50,150]`, `V:[-60,-40]`, `Z:[-1.85,-1.4]` | `(0,0,1)` | `#4A4A4A` | Ocluye base de barranca |
| `URB_03_SENDA_PARE` | Senda peatonal "PARE" | `U:[-20,120]`, `V:[-55,-45]`, `Z:[-1.4,0.0]` | `(0,0,1)` | `#7D8471` | - |
| `URB_04_BARRANCA` | Talud vegetado 17.23 m alto | `U:[-30,130]`, `V:[-40,10]`, `Z:[-1.4,15.83]` | `(0,1,0)` | `#2F4F2F` | **Ocluye totalmente `ARQ_15_BASAMENTO_PB` desde `URB_02`** |
| `URB_05_ESCALERA_ZIGZAG` | Continuación peatonal de Roque González | `U:[10,30]`, `V:[-10,5]`, `Z:[0.0,15.0]` | Variable | `#8B7355` | 85% ocluida por `URB_04` |
| `URB_06_PASAJE_ROCHA` | Calle peatonal Este-Oeste, casas bajas | `U:[-10,40]`, `V:[10,25]`, `Z:[0.0,8.0]` | `(0,0,1)` | `#D2B48C` | Ocluye PB desde vistas NNE |
| `URB_07_EDIFICIO_LINDERO_SUR` | Edificio 3 plantas (ladrillo+crema) | `U:[-20,0]`, `V:[-5,15]`, `Z:[0.0,9.0]` | `(1,0,0)` | `#CD853F` | - |
| `URB_08_ARBOL_PATRIMONIAL` | Ejemplar en vereda Roque González | `U:[5,8]`, `V:[8,12]`, `Z:[0.0,12.0]` | `(0,0,1)` | `#228B22` | Ocluye esquina Sur |
| `URB_09_EXPLANADA_ANFITEATRO` | Plataforma superior Este | `U:[40,120]`, `V:[20,80]`, `Z:[15.0,17.0]` | `(0,0,1)` | `#A9A9A9` | - |
| `URB_10_PARQUE_PARAGUAYO` | Vegetación al SSE | `U:[60,150]`, `V:[-20,60]`, `Z:[15.0,20.0]` | `(0,0,1)` | `#006400` | - |
| `URB_11_ANFITEATRO_PAREDON` | Paredón estructural escenario (muro basal) | `U:[30,90]`, `V:[15,25]`, `Z:[-1.4,17.0]` | `(-1,0,0)` | `#696969` | **Ocluye totalmente `URB_12` desde Costanera** |
| `URB_12_ANFITEATRO_OLLA` | Gradas 5 sectores mirando NE | `U:[35,85]`, `V:[25,70]`, `Z:[15.0,25.0]` | `(-0.707,0.707,0)` | `#808080` | Visible solo desde `URB_09` o drone alto |
| `URB_13_CUL_DE_SAC_ROQUE` | Fin de calle Beato Roque González | `U:[15,35]`, `V:[5,15]`, `Z:[0.9,1.2]` | `(0,1,0)` | `#333333` | Sin bajada vehicular |

#### 2.2. Capa 2: `ARQ_EXTERIOR` (5 segmentos)
| ID | Descripción Forense | Extent (U, V, Z) m | Normal Vector | Color | Reglas de Oclusión/Visibilidad |
|----|---------------------|-------------------|---------------|-------|------------------------------|
| `ARQ_14_SUBSUELO` | Cocheras NPT -2.8 m | `U:[0,28.91]`, `V:[0,17.29]`, `Z:[-2.8,0.0]` | `(0,0,1)` | `#2F4F4F` | Solo visible si cámara < Z:0 |
| `ARQ_15_BASAMENTO_PB` | Hall doble altura, NPT +0.9 a +5.62 m | `U:[0,28.91]`, `V:[0,17.29]`, `Z:[0.0,5.62]` | `(0,1,0)` | `#F5F5DC` | **Ocluido por `URB_04` y `URB_06` desde Costanera** |
| `ARQ_16_FACHADA_BALCONES` | 13 pisos tipo idénticos, plomo vertical 0° | `U:[0,28.91]`, `V:[17.29,20.07]`, `Z:[5.62,44.97]` | `(0,1,0)` | `#E6D690` | Normal dot cam_dir > 0.7 para vista frontal |
| `ARQ_17_CORONAMIENTO` | Piso 14, deck, pabellones, sala máquinas | `U:[0,28.91]`, `V:[0,17.29]`, `Z:[47.0,55.97]` | `(0,1,0)` | `#FFFFFF` | Visible desde Río y drone |
| `ARQ_18_FACHADA_LATERAL_ESTE` | Ventanas dormitorios, ventanal estar 3.25x2.28 m | `U:[28.91,31.0]`, `V:[0,17.29]`, `Z:[5.62,44.97]` | `(1,0,0)` | `#F0E68C` | **Vista frontal desde Anfiteatro (azimuth 137.1°)** |

**Nota Crítica (Punto 5 JSON):** Desde `URB_12_ANFITEATRO_OLLA`, el producto escalar entre la normal de `ARQ_16_FACHADA_BALCONES` `(0,1,0)` y el vector de vista hacia el edificio `(0,-1,0)` es **0** (ortogonal). Por tanto, los balcones se renderizan en **perfil lateral** (escorzo), nunca de frente, validando la regla de `06_ref`.

#### 2.3. Capa 3: `ARQ_TERRAZA_P14` (5 segmentos)
| ID | Descripción Forense | Extent (U, V, Z) m | Normal Vector | Color | Reglas Específicas |
|----|---------------------|-------------------|---------------|-------|------------------|
| `ARQ_19_P14_LOSA_Y_DECK` | Losa base +47.00 m s/PB (+48.4 s/calle inf.) | `U:[0,28.91]`, `V:[0,17.29]`, `Z:[47.0,47.1]` | `(0,0,1)` | `#D3D3D3` | Base estructural |
| `ARQ_20_P14_PISCINA_EN_T` | Canal 25x1.16 m + Cuenco 7.76x1.9 m | `U:[1.9,26.9]`, `V:[15.0,17.1]`, `Z:[47.0,49.03]` | `(0,0,1)` | `#00BFFF` | **Borde infinito silencioso. PROHIBIDO `waterfall` en prompt** |
| `ARQ_21_P14_GYM_SUM_PERGOLA` | Pérgola casetonada 57 viguetas, 5 columnas | `U:[0,28.91]`, `V:[0,17.29]`, `Z:[47.0,50.58]` | `(0,0,1)` | `#FFFFFF` | Sectores: Gym Oeste (56.07 m²), SUM Este (44.17 m²) |
| `ARQ_22_P14_CONDUCTOS_PARRILLAS` | RootG229 y RootG230, +51.12 m s/PB | `U:[10,12]`, `V:[8,10]`, `Z:[51.0,51.2]` | `(0,0,1)` | `#1C1C1C` | Tubos metálicos negros en seco |
| `ARQ_23_P14_CORONAMIENTO_SALA_MAQUINAS` | Tanques y equipos, altura máxima +55.97 m | `U:[8,20]`, `V:[6,11]`, `Z:[55.0,55.97]` | `(0,0,1)` | `#708090` | +73.2 m s/Río Paraná |

#### 2.4. Capa 4: `ARQ_INTERIORES_CAD` (5 segmentos - Solo visibles en cámaras interiores)
| ID | Descripción Forense | Extent (U, V, Z) m | Normal Vector | Color | Verificación CAD |
|----|---------------------|-------------------|---------------|-------|------------------|
| `INT_24_HALL_PB_ASCENSORES` | RootG214 (U:7.37-9.6) y RootG93 (U:18.62-20.86), separación 9.02 m libres | `U:[7.37,20.86]`, `V:[7.81,10.05]`, `Z:[0.0,5.62]` | `(0,1,0)` | `#C0C0C0` | Centro a centro: 11.255 m. Muro intermedio RootG213 |
| `INT_25_ESTAR_COMEDOR_10A` | 6.18 x 13.60 m, integrado | `U:[0,6.18]`, `V:[0,13.6]`, `Z:[0.0,2.65]` | `(0,1,0)` | `#FAF0E6` | Ventanal lateral 3.25x2.28 m en fachada Este |
| `INT_26_COCINA_10A` | 3.39 x 4.09 m, isla 2.55x1.05 m, 4 banquetas | `U:[6.18,9.57]`, `V:[4.0,8.09]`, `Z:[0.0,2.65]` | `(0,1,0)` | `#8B4513` | **Horno en muro derecho, mirando a -X (interior), machón en "T" separando balcón** |
| `INT_27_BALCON_10A` | 12.24 x 2.78 m (34.03 m²), plomo vertical 0° | `U:[-2.78,0]`, `V:[0,12.24]`, `Z:[0.0,2.65]` | `(0,-1,0)` | `#808000` | Baranda vidrio continua, esquina curva. Sin muros laterales sólidos |
| `INT_28_MASTER_BEDROOM_10A` | 6.24 x 3.33 m, ventana 1.8 x 1.5 m (54.05%) | `U:[9.57,15.81]`, `V:[0,3.33]`, `Z:[0.0,2.65]` | `(0,1,0)` | `#F5F5DC` | **Ventana parcial centrada, mocheta 0.765 m each side. NO balcón, NO ventanal piso-techo** |

---

### 3. COMPILADOR MULTIMODAL DE IMAGEN (16 VISTAS CANÓNICAS) Y VIDEO (3 TRAYECTORIAS INTERPOLADAS 3D)

#### 3.1. Artefactos de Compilación por Frame
Para cada posición de cámara calculada, el motor genera 4 artefactos:

1. **`{id}_structural_edges.png`**: Render técnico de aristas AABB visibles (líneas negras sobre fondo blanco) para validación de geometría.
2. **`{id}_semantic_hud.png`**: Overlay de colores semánticos (`#HEX` de la tabla anterior) con IDs de segmento.
3. **`{id}_prompt_positive.txt`**: Lista de tokens validados por `visibility_score > 0.05`.
4. **`{id}_banned_tokens.json`**: Array de strings prohibidos (ej. `["catarata", "planta baja visible", "ascensores juntos"]`).

#### 3.2. Trayectorias Interpoladas (Spline Cúbica Catmull-Rom)
Las 3 trayectorias de video se calculan mediante interpolación paramétrica `t ∈ [0,1]` con resolución 60 fps:

**`VID_01_DRONE_ORBIT_ANFITEATRO_A_COSTANERA`**
- **Keyframes**: 
  - `t=0.0`: Pos `(80, 60, 25)`, Target `(20, 10, 25)` (Mirando explanada desde alto)
  - `t=0.5`: Pos `(40, 0, 15)`, Target `(15, 10, 10)` (Perfil lateral balcones, validando Punto 5)
  - `t=1.0`: Pos `(20, -50, 5)`, Target `(15, 10, 20)` (Costanera baja, validando oclusión PB)
- **Validación**: En `t > 0.7`, `ARQ_15_BASAMENTO_PB` desaparece del prompt positivo y aparece en `banned_tokens`.

**`VID_02_NAVEGACION_RIO_A_COSTANERA_OCLUSION_REAL`**
- **Keyframes**: Desde `URB_01` (Río, Z:-17.23) ascendiendo por `URB_04` (Barranca).
- **Efecto**: El edificio emerge progresivamente desde `ARQ_17_CORONAMIENTO` hacia abajo. La PB nunca se ve (siempre ocluida por `URB_04`).

**`VID_03_RECORRIDO_TERRAZA_P14_PISCINA_EN_T_SIN_CATARATA`**
- **Keyframes**: Recorrido del deck `ARQ_19`, paso por `ARQ_20` (validando borde infinito sin caída de agua), vista de `ARQ_22` (conductos).
- **Restricción**: El prompt incluye explícitamente `"infinity edge pool, silent water, no waterfall"` y excluye `"cascada", "water falling", "spillover"`.

#### 3.3. Pipeline de Resolución
- **Cálculo nativo**: 720p (`1280×720`) para optimización de raycasting.
- **Post-upscale**: Escalado local Lanczos a 4K (`3840×2160`) sin costo de API (procesamiento local NumPy/SciPy).

---

### 4. AUDITORÍA POST-GENERACIÓN EN PURO CÓDIGO (`verify_render_compliance()`)

La función de verificación ejecuta 3 tests matemáticos sobre los frames generados:

#### 4.1. Test de Dominancia de Plomo Vertical (`check_balcony_plumb()`)
```python
def check_balcony_plumb(rendered_edges):
    # Detección de líneas verticales en Hough Transform
    vertical_lines = detect_hough_vertical(rendered_edges, angle_tolerance=0.5)
    balcony_edges = filter_by_color(INT_27_BALCON_10A.semantic_color)
    
    angle = calculate_dominant_angle(balcony_edges)
    assert abs(angle - 0.0) < 0.01, f"ERROR: Inclinación detectada {angle}°, debe ser 0.00° (Punto 2 JSON)"
```
**Validación**: Los balcones de 12.24 x 2.78 m deben mostrar **plomo vertical estricto**, sin retiros ni inclinación en los 13 pisos.

#### 4.2. Test de Fuga de Tokens (`check_token_leakage()`)
```python
def check_token_leakage(frame, banned_list):
    for token in banned_list:
        if semantic_segmentation_detects(frame, token):  # Usando SAM o detector entrenado
            raise ComplianceError(f"Token '{token}' detectado en imagen pero estaba en banned_tokens_enforced")
```
**Caso crítico**: Si desde la Costanera (`VID_02`) se detecta visualmente "planta baja" o "escalera zig-zag completa", el frame es rechazado.

#### 4.3. Test de Anomalías Arquitectónicas Específicas
- **`check_no_waterfall()`**: Análisis de textura en región `ARQ_20`. Si se detecta caída de agua (gradiente vertical alto en borde), rechazo.
- **`check_window_master_bedroom()`**: Verificación de proporción 54.05% en `INT_28`. Si la ventana ocupa >60% del ancho o toca el piso (ventanal), rechazo.
- **`check_elevator_separation()`**: En vistas de `INT_24`, medición pixels entre cabinas. Debe equivaler a 9.02 m reales (±2%). Si están juntos (<5m), rechazo.

---

### 5. IMPLEMENTACIÓN EN PURO CÓDIGO: ESTRUCTURA DEL MOTOR

#### 5.1. Esquema SQLite (`edmon_spatial_db.sqlite`)
```sql
CREATE TABLE spatial_segments (
    segment_id TEXT PRIMARY KEY,
    layer TEXT CHECK(layer IN ('URB_ENTORNO','ARQ_EXTERIOR','ARQ_TERRAZA_P14','ARQ_INTERIORES_CAD')),
    u_min REAL, u_max REAL, v_min REAL, v_max REAL, z_min REAL, z_max REAL,
    nx REAL, ny REAL, nz REAL,
    color_hex TEXT,
    occlusion_group TEXT, -- JSON array de IDs que ocultan a este segmento
    semantic_tags TEXT -- Para generación de prompt positivo
);

CREATE TABLE camera_trajectories (
    traj_id TEXT,
    frame_idx INTEGER,
    pos_u REAL, pos_v REAL, pos_z REAL,
    target_u REAL, target_v REAL, target_z REAL,
    fov_degrees REAL DEFAULT 45.0,
    compiled_packet_json TEXT -- Referencia a compiled_spatial_rag_v50_packets.json
);
```

#### 5.2. Núcleo de Raycasting (NumPy Optimizado)
```python
class SpatialRAGEngine:
    def __init__(self, db_path):
        self.segments = self.load_aabb_from_db()
        self.spatial_index = KDTree(self.segments.centroids)  # Aceleración espacial
        
    def query_visible_segments(self, cam_pos, cam_dir, fov=45.0, near=0.1, far=1000.0):
        # Frustum planes calculation
        view_mat = look_at(cam_pos, cam_pos + cam_dir, UP_VECTOR)
        proj_mat = perspective(fov, 16/9, near, far)
        vp = proj_mat @ view_mat
        
        visible = []
        for seg in self.segments:
            if not frustum_contains_aabb(vp, seg.aabb):
                continue
            if not ray_aabb_intersect(cam_pos, cam_dir, seg.aabb):
                continue
            if self.is_occluded(cam_pos, seg):
                continue
            visible.append(seg)
        return visible
```

#### 5.3. Contrato de Salida (`compiled_spatial_rag_v50_packets.json`)
Cada entrada del JSON compilado garantiza:
- `zero_token_leakage`: Booleano verificado por intersección geométrica.
- `metric_accuracy`: Todos los extents en metros reales (U,V,Z).
- `banned_tokens`: Lista estricta de términos prohibidos para el prompt.
- `canonical_views`: Referencias a los 16 PNGs de validación estructural.

---

**CONCLUSIÓN TÉCNICA**: El sistema `edmon_spatial_rag_v50.py` no es una guía de estilo ni un prompt declarativo; es una **máquina de Turing geométrica** que calcula la visibilidad real de 28 segmentos arquitectónicos en 3D métrico, garantizando que los modelos de difusión solo generen aquello que la física óptica permite ver desde una coordenada de cámara específica. La "brillantez" radica en la **eliminación por código**, no en la instrucción por lenguaje natural.