## 1. Autopsia impiadosa del proceso y del pipeline actual

**Dictamen: NO APTO para producción ni para una nueva tanda generativa.** No hubo cuatro errores aislados de “la IA”: hubo una falla sistémica de control geométrico, coordenadas, cámaras y validación. Los renders actuales deben retirarse como documentos de representación arquitectónica.

| Mala práctica | Consecuencia técnica | Corrección obligatoria |
|---|---|---|
| Usar el render generativo como si pudiera reconstruir información espacial omitida | Inventó una esquina, borró la barranca y alteró la escala del entorno | La arquitectura, el terreno y el contexto próximo deben venir del 3D. La IA solo podrá intervenir zonas expresamente autorizadas por máscara |
| No existir un contrato único de coordenadas entre SKP, NPZ, Blender y scripts | Se mezclaron coordenadas `u/v/z`, coordenadas locales y cotas absolutas como si fueran equivalentes | Manifest de transformaciones `4×4`, unidades y puntos de control por escena |
| Reabrir repetidamente un `.blend` de 266 MB y 183.774 objetos | Coste de carga, construcción de depsgraph y memoria completamente desproporcionados | Extracción única a caché geométrica y apertura posterior de un único maestro ligero |
| Añadir cubos, agua, cierres y contexto mediante operaciones manuales | Se creó geometría que no existe en CAD y se ocultó geometría que sí existe | Prohibidos los parches manuales sin referencia CAD, cota y prueba automática |
| Pedir a prompts literarios que resuelvan óptica, topografía y escala | “Lapachos en flor” terminó siendo más influyente que la altura real de +62 m | Los prompts describen atmósfera; nunca definen implantación ni alturas |
| No automatizar ninguna validación previa | Los cuatro errores llegaron al cliente porque ningún gate los detuvo | Tests geométricos, cámaras de control, pases de diagnóstico y aprobación arquitectónica |

### Fallos concretos adicionales

1. **`scene.use_nodes = False` no soluciona memoria ni carga.** Solo desactiva composición. No evita cargar objetos, evaluar modificadores ni construir la depsgraph. Los 266 MB en disco tampoco representan el consumo real en RAM/VRAM.

2. **El crash en `igxelpicd64.dll` apunta al driver OpenGL de Intel, pero no demuestra por sí solo una única causa.** Puede coexistir con agotamiento de recursos, contexto gráfico headless o una depsgraph excesiva. Actualizar el driver es necesario, pero no es una excusa para seguir abriendo 183.774 objetos.

3. **Los parches del Piso 14 son especialmente graves.** Un rectángulo manual de agua no es un vaso de piscina. Sustituir geometría de proyecto por una caja “aproximada” es una pérdida directa de trazabilidad.

4. **El contexto de Piso 14 y Piso 10 está mal georreferenciado si se mantienen cotas relativas como `-45,5`, `-47,23` o `-33` sin una transformación demostrada.** Esos valores reproducen una terraza elevada sobre su planta baja, pero no una terraza elevada sobre la Costanera.

5. **La cámara exterior también ayudó a fabricar el error de barranca.** Una cámara `EXT_B` en `Z_SKP = 14,50` no es una cámara peatonal sobre una Costanera situada aproximadamente entre `-1,85` y `+1,5`, según la superficie concreta. Además, un encuadre cuyo `z_min` comienza alrededor de `11` excluye deliberadamente gran parte del terreno que debía explicar la implantación.

6. **La perspectiva a dos puntos no certifica nada.** Solo mantiene verticales. No impide inventar una calle, suprimir medianeras o colocar la cámara flotando.

7. **Renderizar Beauty y luego Depth como dos procesos independientes duplica trabajo.** Y una profundidad convertida prematuramente a PNG de 8 bits, saturada a una distancia arbitraria, es un pobre contrato para ControlNet: el fondo lejano pierde precisión precisamente donde más importa.

8. **La pipeline no es idempotente.** Añadir cámaras, cierres, agua o materiales en cada ejecución sin namespaces, limpieza controlada y hashes produce escenas que dependen de cuántas veces se ejecutó un script.

9. **Leer imágenes pesadas en el contexto principal hasta provocar HTTP 400/30 MB es incompetencia operativa.** Un EXR o PNG de diagnóstico no debe convertirse en una conversación multimodal. Se inspeccionan proxies, crops y hojas de contacto; los originales permanecen en disco.

---

## 2. Diagnóstico exacto y solución geométrica para los cuatro errores

### Contrato previo de coordenadas: sin esto, ninguna corrección es válida

Debe crearse `coordinate_manifest.json` con:

- Unidad: **metros**.
- Transformación SKP → mundo:

  ```text
  w(u,v,z) = R90_X · ((u,v,z) + (U0,V0,0))
  ```

- Matrices explícitas:
  - `T_world_from_skp`
  - `T_p14_from_skp`
  - `T_p10_from_skp`
- Origen y significado de `Z_local = 0` en cada escena.
- Puntos de control y error de ida y vuelta. Objetivo: error numérico ≤ `0,0001 m`, salvo tolerancia documentada del archivo de origen.
- Prohibido copiar cotas entre sistemas sin aplicar la matriz correspondiente.

Referencias coherentes:

- Planta baja: `Z_SKP = 15,38`.
- Piso 14 aproximado: `15,38 + 47,20 = 62,58`.
- Esto es consistente con una losa terminada próxima a `62,57/62,58`, pero debe confirmarse por cara y material, no por bounding box.
- Si `Z_local_P14 = 0` corresponde a esa losa terminada, una superficie de agua absoluta en `62,23` debería quedar aproximadamente en `Z_local = -0,35`, no en `-0,02`. Esta diferencia de unos 32–35 cm debe auditarse antes de renderizar.

También hay que resolver la discrepancia de Costanera: la descripción general indica `Z_SKP ≈ 0..1,5`, mientras determinadas caras de `4 COSTANERA`/entorno aparecen alrededor de `-1,85..-1,65`. **No existe una única “cota Costanera” hasta identificar sobre qué superficie está cada cámara.**

### 2.1 Falsa ochava: reconstruir el frente urbano, no mejorar el prompt

**Diagnóstico:** se omitió el contexto que hacía legible el lote entre medianeras y se mezclaron referencias de cámaras distintas. El generador completó el vacío con una tipología urbana frecuente: esquina, ochava y calle transversal.

**Corrección geométrica:**

1. Eliminar del contexto autorizado cualquier calle transversal, esquina u ochava no presente en CAD.
2. Incorporar en el maestro ligero:
   - Los dos bloques vecinos reales.
   - Sus paramentos de medianera y frentes.
   - Vereda continua.
   - Calle Beato Roque González.
   - Los `46,47 m` de frente lineal del basamento.
   - Patio/retiro frontal y posición real del Árbol Patrimonial.
3. Derivar esas mallas de `BLOQUES ENTORNO`, topografía y parcelación; no crear vecinos mediante cajas “parecidas”.
4. Mantener el contexto próximo visible en Beauty, Depth e ID. No ocultarlo por recorte de cámara para “limpiar” la imagen.
5. `EXT_A` debe ser una cámara independiente. **Queda prohibido combinarla con `Cam_Escena0`.**
6. La cámara debe apoyarse en una posición real de vereda/calle, con altura de ojo medida desde la superficie local, no desde una cota arbitraria.

El prompt puede reforzar: “lote entre medianeras, único frente lineal, sin esquina ni calle transversal”, pero esa frase **no sustituye ni un solo polígono del contexto**.

**Gate de aceptación:** clay render y Beauty deben mostrar simultáneamente basamento, continuidad de vereda, ambos vecinos y retiro del árbol. Aprobación visual del arquitecto proyectista; un clasificador de imágenes no basta.

### 2.2 Edificio al nivel de la Costanera: no subir el edificio; reconstruir terreno y cámara

**Diagnóstico:** la torre ya está en la cota de proyecto. Lo que faltó fue representar el sistema territorial completo:

```text
Calle Beato Roque González / PB: Z_SKP 15,38
                ↓
      coronamiento y talud de barranca
                ↓
   Av. Costanera / anfiteatro / superficies inferiores
```

**Corrección:**

1. Importar en coordenadas absolutas las caras de:
   - `1 TOPOGRAFIA` / TIN.
   - `4 COSTANERA`.
   - `2 ANFITEATRO`.
   - Entorno general y vegetación de barranca.
2. Simplificar el TIN sin alterar sus cotas. No sustituirlo por un plano horizontal.
3. Mantener PB en `15,38`. **No trasladar la torre otros 15 m hacia arriba.**
4. Para cada cámara peatonal, muestrear el terreno mediante ray cast vertical:

   ```text
   camera.z = z_superficie_real(camera.x, camera.y) + 1,60 m
   ```

5. `EXT_B` debe incluir en el encuadre Costanera, pie de barranca, talud completo, coronamiento, basamento y torre. No puede seguir recortando el terreno inferior.
6. Si `EXT_C` permanece en `Z_SKP = 11,5`, debe etiquetarse correctamente como **vista aérea/drone sobre el río**, no como vista peatonal ni cámara al nivel del agua.
7. Para Piso 14/Piso 10, insertar el contexto absoluto y después transformarlo al sistema local. No volver a colocarlo con constantes relativas escritas a mano.

**Gate de aceptación:** con la superficie de referencia `z_costanera` identificada:

```text
14 m ≤ 15,38 - z_costanera ≤ 18 m
```

Desde la Costanera, la secuencia visual obligatoria es: **terreno/talud verde → coronamiento/basamento → torre**. Si la PB toca visualmente el césped inferior, el render se rechaza automáticamente.

### 2.3 Piscina, conductos y copas: corregir topología y alturas absolutas

#### A. Agua y conductos

El rectángulo manual `X = 1.96..26.96, Y = 14.07..15.47` debe eliminarse. No se “ajusta un poco”: se retira.

La geometría candidata `G234_sub20` presenta:

- `u = 1.96..26.96`
- `v = 11.36..14.66`
- `z = 62,23`

Y los conductos SKP llegan aproximadamente hasta `z = 66,50`, atravesando el nivel de terraza. Sin embargo:

- Un bounding box no demuestra intersección entre caras.
- `u/v` no deben equipararse a `X/Y` sin transformación.
- Debe confirmarse si `G234_sub20` es efectivamente la superficie de agua del vaso denominado `G20`, o si el grupo contiene otras caras.

**Procedimiento correcto:**

1. Extraer las caras reales del agua/vaso por material y conectividad, no su AABB.
2. Extraer las huellas 2D reales de `RootG229/G230`, incluyendo únicamente los bordes secos que existan en proyecto.
3. Llevar ambas a un mismo plano local.
4. Construir el contorno con Shapely:

   ```python
   water = source_water_polygon
   dry = unary_union(real_duct_and_dry_deck_footprints)

   corrected_water = water.difference(dry)

   assert corrected_water.intersection(dry).area < 1e-8
   ```

5. No aplicar un buffer físico arbitrario “para que se vea bien”. La junta o borde se toma del detalle constructivo; solo se admite una tolerancia numérica documentada.
6. Triangular el polígono resultante con Earcut/triangulación restringida y generar:
   - Agua.
   - Piso y paredes del vaso.
   - Rebosadero/borde infinito.
   - Tabique seco.
7. Ejecutar los recortes **antes** de fusionar mallas por material.
8. Verificar que el agua conserva su cota absoluta y que ningún triángulo invade el tabique seco o la huella de los conductos.

**Gates numéricos:**

- Intersección agua/zona seca: cero dentro de tolerancia.
- Agua y vaso con la misma transformación.
- Conductos emergiendo exclusivamente del soporte seco.
- Pase Material ID: el ID de agua no puede aparecer dentro de las huellas protegidas.

#### B. Copas de lapachos

La escala se corrige con geometría, no con prosa:

- Terraza: aproximadamente `62,58` en Z_SKP.
- Costanera: según superficie real.
- Copas: `z_terreno + altura_real_del_árbol`.

Si una copa está aproximadamente 50 m por debajo del borde, solo podrá aparecer en una línea de visión descendente y en la posición proyectada correspondiente. **No debe asomar junto a la losa como si la terraza fuese un Piso 3.**

Las únicas flores permitidas junto al borde serían las de vegetación de terraza efectivamente modelada. Si no existe en CAD, no se agrega.

### 2.4 Ventanal del living 10 A: abrir el muro con evidencia, no inventar otra ventana

**Diagnóstico:** `Muro_Oeste_RoqueGonzalez`, en `X = -14,0`, fue convertido en una superficie ciega y luego ocupado por una boiserie/TV. Esto eliminó una abertura arquitectónica real.

**Bloqueo de información:** el conjunto de datos disponible indica `piso_tipo_ventanas_oeste: []`. Por tanto, **no hay dimensiones verificables de vano, antepecho o dintel**. Inventarlas para entregar rápido repetiría exactamente la práctica que se está auditando.

**Corrección paramétrica:**

1. Recuperar el vano desde elevación, plano de carpinterías o malla original SKP.
2. Medir el bounding box real del muro para conocer su espesor y su plano; no asumir que `X = -14` es simultáneamente eje, cara interior y cara exterior.
3. Definir en el plano local `Y/Z`:

   ```text
   y0, y1       = extremos reales del vano
   z_sill       = antepecho real
   z_head       = dintel real
   ```

4. Crear un cutter que atraviese completamente el espesor del muro, con exceso técnico mínimo.
5. Aplicar Boolean Exact sobre el muro aislado, antes de fusionarlo.
6. Recalcular normales y añadir:
   - Revestimiento de vierteaguas/revellos según corresponda.
   - Marco.
   - Hojas y montantes.
   - Vidrio con espesor o convención óptica coherente.
7. Recortar o reubicar la boiserie para que no ocupe el vano ni sus revechos.
8. Reencuadrar `24_camaras_depto_10A_balcon_y_social.py` para que el ventanal sea visible y mantenga relación espacial con los sillones.

**Gate de aceptación:** rayos desde el área de estar hacia varios puntos del vano sin obstrucción por muro o boiserie; Material ID de carpintería/vidrio visible; coincidencia dimensional con la fuente CAD. Sin esa fuente, la vista queda bloqueada para aprobación.

---

## 3. Arquitectura del nuevo motor “One-Shot Zero-Hallucination ArchViz Engine v2”

### 3.1 Flujo obligatorio

```text
SKP/CAD original, inmutable
        ↓ una sola extracción
geometry_cache.npz + manifest.json + hashes + transformaciones
        ↓
correcciones geométricas versionadas y testeadas
        ↓
edmon_master_v2.blend ligero
        ↓ un solo proceso Blender
Beauty + Z + Material/Object ID [+ Cryptomatte si el motor lo soporta]
        ↓
EXR multilayer + proxies PNG/JPEG + Canny OpenCV
        ↓
QA geométrico y visual
        ↓
generación/inpainting solo en máscara autorizada
        ↓
composición con arquitectura protegida píxel a píxel
```

El `.blend` de 183.774 objetos queda archivado como evidencia de origen. **Nunca más forma parte del bucle de render.**

### 3.2 Caché y construcción ligera

El caché debe conservar, como mínimo:

- Vértices y triángulos.
- Matrices de transformación.
- Material original.
- ID semántico: muro, agua, vidrio, terreno, vecino, conducto, etc.
- ID de objeto de origen y grupo CAD.
- Bounding boxes solo como metadatos, nunca como sustituto de geometría.
- Hash de origen y versión del extractor.

Para construir el maestro:

- Agrupar por escena/material, manteniendo atributos semánticos por cara.
- Corregir piscina y ventanal antes del merge.
- Usar `numpy` contiguo y `foreach_set` para vértices, loops y polígonos.
- Evitar `bpy.ops` dentro de bucles.
- Usar instancias para vegetación repetida.
- Simplificar únicamente contexto lejano, con control de error geométrico.

**“Aproximadamente 15 mallas” es un presupuesto de draw calls, no una excusa para destruir identificadores, aberturas o topología.**

### 3.3 Render y pases

- Un único proceso Blender para toda la tanda.
- `persistent_data = True`.
- Cámaras declaradas en archivos `shot_spec.json`, con posición, target, lente, shift, clip, cota de apoyo y máscara de contexto.
- Beauty y Z en el mismo render siempre que el motor lo permita.
- Material ID determinista mediante AOV o pase dedicado de emisión plana.
- Cryptomatte solo si la combinación Blender/motor elegida lo soporta de forma verificada; no asumir paridad entre Cycles y EEVEE.
- Guardar Z lineal en EXR de 32 bits. Los PNG normalizados son solo previews.
- Canny por OpenCV a partir de Depth/Normal/Material ID; Freestyle o Line Art quedan como opción de producción, no como requisito para cada previo.
- Una hoja de contacto por tanda y crops de riesgo: piscina, ventanal, basamento y frente urbano.

### 3.4 IA con bloqueo arquitectónico real

No basta con escribir “no cambiar la arquitectura” en un prompt. Debe imponerse por composición:

```text
M = dilatar(máscara de arquitectura + terreno de proyecto + elementos protegidos)

I_final = M · I_beauty + (1 - M) · I_generada
```

Dentro de `M`, la diferencia respecto del Beauty aprobado debe ser exactamente cero. Se dilata la máscara unos píxeles para proteger antialiasing y bordes. Cielo, atmósfera o vegetación estrictamente autorizada pueden regenerarse fuera de ella.

Si se entrega directamente la salida completa de un modelo generativo, **no puede garantizarse que no alteró ni un píxel**.

### 3.5 Presupuesto de rendimiento: sin humo

- Construcción del maestro desde caché en `<3 s`: plausible para una geometría simplificada y carga vectorizada, pero debe medirse.
- `<10 s` en total: defendible únicamente como objetivo de **previos de baja resolución**, pocos samples y hardware validado.
- No es serio prometer cuatro finales PBR 1080p/4K, con varios pases, Freestyle e inpainting en menos de diez segundos totales.

El benchmark debe registrar por cámara: carga, depsgraph, Beauty, pases, composición, escritura y postproceso. El requisito se acepta o se corrige con datos, no con entusiasmo.

---

## 4. Adquisición de herramientas, addons y habilidades

| Herramienta | Función obligatoria |
|---|---|
| **Blender 4.2 LTS actualizado** | Maestro, cámaras, render, USD, compositor y pases |
| **Python externo fijado + NumPy** | Extracción, manifests y procesamiento vectorizado |
| **Shapely 2.x** | Contornos de agua, huellas y diferencias planas |
| **mapbox-earcut o triangulación equivalente** | Triangulación correcta de polígonos con recortes |
| **Trimesh + SciPy** | Inspección, ray casts, secciones y controles de malla |
| **Manifold3D o Boolean Exact de Blender** | Sólidos y vanos; Shapely no sustituye booleanos 3D |
| **OpenCV headless** | Canny, máscaras, dilatación, diffs y proxies |
| **Pillow/ImageIO + OpenImageIO/OpenEXR** | EXR, conversiones, crops y hojas de contacto |
| **Pydantic/JSON Schema + pytest** | Validación de shot specs y tests automáticos |
| **Git + hashes de artefactos** | Trazabilidad de geometría, cámaras, prompts y resultados |

### Addons: comprar menos, controlar más

No hace falta una colección de addons de ArchViz. Dejar habilitados únicamente los módulos integrados que se utilicen: USD, Freestyle/Line Art y, si aporta valor, Node Wrangler. Evitar importadores o addons abandonados que vuelvan a introducir dependencias opacas.

### Estabilidad gráfica

- Actualizar Blender dentro de 4.2 LTS y el driver Intel mediante canal OEM/fabricante.
- Probar `--factory-startup`, consola headless, logs y una escena mínima.
- Identificar GPU/backend realmente utilizados.
- Si existe GPU discreta soportada, fijarla explícitamente.
- No declarar “crash resuelto” hasta completar una tanda completa con códigos de salida y logs limpios.

### Eficiencia de contexto y tokens

- Nunca adjuntar EXR ni PNG grandes al contexto principal.
- Generar proxies de aproximadamente 1280–1600 px y JPEG razonable.
- Usar crops para defectos y hojas de contacto para revisión general.
- Entregar al agente `manifest.json`, métricas y rutas; no volcar archivos enteros.
- Mantener cada solicitud muy por debajo del límite HTTP, no justo en 30 MB.
- Los renders finales se auditan desde disco; el contexto recibe únicamente evidencia ligera.

La habilidad crítica no es “escribir mejores prompts”: es **validar geometría, coordenadas, cámaras y composición de forma reproducible**.

---

## 5. Plan de acción inmediato: checklist de preparación pre-render

### P0 — Bloqueo y fuente de verdad

- [ ] Retirar de circulación los cuatro renders afectados y congelar la tanda generativa.
- [ ] Archivar como solo lectura SKP, CAD, NPZ y `.blend` original; registrar hashes.
- [ ] Crear `coordinate_manifest.json` y comprobar transformaciones de ida y vuelta.
- [ ] Identificar la superficie exacta de Costanera utilizada por cada cámara.
- [ ] Confirmar el origen de `Z_local = 0` en Piso 14 y Piso 10.
- [ ] Resolver la correspondencia `G20` / `G234_sub20`.
- [ ] Recuperar las dimensiones CAD del ventanal Oeste. **Sin ellas, esa vista permanece bloqueada.**

### P1 — Correcciones geométricas

- [ ] Incorporar vecinos, medianeras, vereda continua, frente de `46,47 m` y retiro del Árbol Patrimonial.
- [ ] Eliminar cualquier geometría de esquina o calle transversal no documentada.
- [ ] Importar TIN, barranca, Costanera y anfiteatro en Z absoluta.
- [ ] Mantener PB en `15,38`; no trasladar la torre.
- [ ] Eliminar el agua rectangular manual y los contextos colocados por constantes arbitrarias.
- [ ] Reconstruir agua/vaso desde caras reales y ejecutar la diferencia con zonas secas.
- [ ] Verificar cota de agua, desnivel respecto de losa y alineación del borde infinito.
- [ ] Colocar árboles mediante `z_terreno + altura_real`; eliminar copas ficticias junto a la losa.
- [ ] Abrir `Muro_Oeste_RoqueGonzalez` con Boolean Exact y reponer carpintería/vidrio.
- [ ] Recortar o reubicar la boiserie que invada el vano.

### P2 — Cámaras y motor

- [ ] Recalcular `EXT_B` como cámara peatonal apoyada en terreno real.
- [ ] Rehacer su encuadre para incluir el talud completo.
- [ ] Etiquetar `EXT_C` como drone si conserva altura aérea.
- [ ] Separar definitivamente `EXT_A` de `Cam_Escena0`.
- [ ] Reencuadrar el living 10 A para demostrar la existencia del ventanal.
- [ ] Generar el caché vectorizado y construir `edmon_master_v2.blend`.
- [ ] Renderizar todas las vistas desde un único proceso, sin reabrir el archivo pesado.
- [ ] Guardar EXR multilayer, Z lineal, Material ID y proxies.
- [ ] Registrar benchmark real por etapa; no prometer tiempos no medidos.

### P3 — Gates antes de autorizar producción

- [ ] Test de intersección agua/conductos/zona seca: **aprobado**.
- [ ] Test de desnivel PB–Costanera dentro de `14–18 m`: **aprobado**.
- [ ] Test de altura de contexto Piso 14/Piso 10: **aprobado**.
- [ ] Test de visibilidad y dimensiones del ventanal Oeste: **aprobado**.
- [ ] Clay de fachada con frente lineal y ambos vecinos: **aprobado por arquitectura**.
- [ ] Clay desde Costanera con barranca visible: **aprobado por arquitectura**.
- [ ] Revisión de piscina a alta ampliación: conductos sobre tabique seco.
- [ ] Revisión de Piso 14: ninguna copa de Costanera pegada al borde de losa.
- [ ] Si hay inpainting, diferencia dentro de la máscara protegida: **cero píxeles modificados**.
- [ ] Entregar junto con los finales una hoja de evidencia: Beauty, clay, Depth/ID, cotas, cámara y hash de escena.

**Criterio de cierre:** no se aprueba porque una imagen “se vea creíble”. Se aprueba cuando cada afirmación territorial visible puede rastrearse a una malla, una cota, una cámara y un test. Hasta entonces, cualquier nuevo render sería únicamente otra mentira con mejor iluminación.