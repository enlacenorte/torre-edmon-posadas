# Especificación RAG — Departamento A — Cocina + Living + Comedor
## Fuente maestra para Blender → render arquitectónico fotorrealista → Dreamina

**Versión:** 1.0  
**Fuente geométrica primaria:** plano arquitectónico aportado por el usuario (`333.jfif`)  
**Resolución de la fuente:** 2562 × 1664 px  
**Unidad de referencia del documento:** proporciones relativas del plano.  
**Estado dimensional:** el plano suministrado no contiene cotas numéricas legibles suficientes para establecer dimensiones reales verificables. Por lo tanto, **NO se deben inventar metros**. Las dimensiones reales deben parametrizarse posteriormente a partir de una cota DWG, una medida conocida del proyecto o una escala suministrada por el usuario.

---

# 1. OBJETIVO

Construir una representación 3D fiel del **Departamento A**, concentrando el trabajo visual en el gran ambiente integrado de:

- cocina
- comedor
- living
- expansión exterior/balcón

La finalidad no es reinterpretar la arquitectura sino **reconstruirla** y después producir una imagen de marketing inmobiliario de nivel editorial/fotográfico.

La regla principal es:

> **La arquitectura manda. La decoración puede elevarse; la geometría, proporciones, posición de muros, aberturas, accesos y relación interior-exterior NO deben modificarse.**

El modelo 3D debe permitir cambiar materiales, mobiliario, iluminación y cámara sin alterar la envolvente arquitectónica.

---

# 2. ELECCIÓN DEL DEPARTAMENTO

Se toma como referencia el **Departamento A**, ubicado en la mitad izquierda del plano.

El Departamento B es el espejo aproximado del A, pero **no debe utilizarse como fuente geométrica principal** salvo para comprobar relaciones de simetría.

## Identificación visual

- A está a la izquierda del núcleo central de circulación.
- Su cocina se ubica aproximadamente en la zona central del departamento.
- El comedor y el living se desarrollan hacia la fachada inferior del plano.
- El ambiente principal termina en una amplia expansión exterior/balcón.
- El acceso al departamento se produce desde el corredor central superior.
- El núcleo de ascensor/escalera se encuentra fuera del ambiente principal, hacia el centro superior del conjunto.

---

# 3. SISTEMA DE COORDENADAS DE REFERENCIA

Para evitar que un modelo generativo cambie arbitrariamente la distribución, utilizar un sistema paramétrico.

## Coordenadas normalizadas

Definir el rectángulo de referencia del Departamento A como:

- `X = 0.000` → límite izquierdo del departamento
- `X = 1.000` → límite derecho del departamento
- `Y = 0.000` → fachada/exterior inferior
- `Y = 1.000` → zona interior/corredor superior

La escena Blender puede utilizar:

- `X` = eje longitudinal izquierda → derecha
- `Y` = eje profundidad exterior → interior
- `Z` = altura

**Importante:** estas coordenadas son proporcionales a la imagen, no metros.

---

# 4. ESTRUCTURA ESPACIAL DEL AMBIENTE PRINCIPAL

El ambiente es esencialmente longitudinal y abierto.

La secuencia espacial desde el exterior hacia el interior es:

**BALCÓN / EXPANSIÓN → LIVING + COMEDOR → COCINA → ACCESO / ÁREA DE CIRCULACIÓN**

No existe una pared completa separando living, comedor y cocina. La lectura arquitectónica es la de un **gran ambiente social integrado**.

## Zonas funcionales

### 4.1 Living

Ubicación aproximada:

- sector inferior-izquierdo del Departamento A
- inmediatamente interior al balcón
- cercano a la fachada exterior

Características:

- espacio abierto
- sofá principal orientado hacia el interior
- composición de estar separada visualmente del comedor por mobiliario, no por muro
- posibilidad de mesa baja central
- relación directa con la expansión exterior

### 4.2 Comedor

Ubicación aproximada:

- sector inferior-central/izquierdo del ambiente
- entre el living y la cocina
- inmediatamente antes de la expansión exterior

El plano muestra una mesa rectangular con varias sillas.

El comedor debe conservar:

- orientación longitudinal de la mesa
- posición relativa respecto de la cocina
- circulación lateral
- distancia respecto de la fachada

### 4.3 Cocina

Ubicación:

- sector central del Departamento A
- inmediatamente detrás del comedor
- adyacente a los servicios/núcleo sanitario
- próxima al acceso principal

La cocina se representa como una composición lineal/semilineal vinculada a la pared divisoria central.

Elementos claramente visibles en el plano:

- muebles bajos
- muebles altos o columnas según representación
- mesada
- pileta
- artefacto de cocción
- circulación frontal
- vinculación directa con el comedor

**No desplazar la cocina hacia el living.**

### 4.4 Expansión exterior / balcón

Ubicación:

- borde inferior del Departamento A
- ocupa prácticamente todo el ancho social del departamento
- funciona como continuación visual del living/comedor

Características geométricas visibles:

- gran superficie exterior
- perímetro curvo/redondeado en los extremos exteriores
- baranda/cierre perimetral
- grandes paños vidriados entre interior y exterior
- profundidad suficiente para mobiliario exterior
- conexión directa desde el área social

La expansión exterior es una parte fundamental de la composición y **NO debe eliminarse ni reducirse**.

---

# 5. RELACIÓN ENTRE LAS ZONAS

La lectura correcta del ambiente debe ser:

```text
                         INTERIOR / ACCESO
                               ↑
                               │
                    ┌────────────────────┐
                    │      CIRCULACIÓN   │
                    │                    │
                    │      COCINA        │
                    │   ┌────────────┐   │
                    │   │            │   │
                    │   └────────────┘   │
                    │                    │
                    │  COMEDOR           │
                    │                    │
                    │  LIVING            │
                    └────────────────────┘
                    ║ GRANDES ABERTURAS  ║
                    ║                    ║
                    ║ BALCÓN / EXPANSIÓN ║
                    ╚════════════════════╝
```

Este esquema es conceptual y no reemplaza la geometría del plano.

---

# 6. GEOMETRÍA QUE DEBE QUEDAR BLOQUEADA

Estas condiciones son **hard constraints**.

## 6.1 No modificar

1. perímetro del Departamento A
2. posición del acceso
3. posición de cocina
4. posición del comedor
5. posición del living
6. posición de baños adyacentes
7. posición de dormitorios adyacentes
8. muros estructurales
9. tabiques
10. huecos de circulación
11. fachada
12. grandes aberturas hacia balcón
13. profundidad del balcón
14. forma curva de los extremos del balcón
15. posición relativa de ascensor/escalera respecto del departamento
16. relación entre cocina y núcleo sanitario
17. relación entre living/comedor y fachada

## 6.2 Prohibiciones para modelos generativos

No:

- agrandar el living
- achicar la cocina
- cambiar la posición de la cocina
- convertir la cocina en isla central si el modelo original no la contiene
- cerrar el living
- cerrar el comedor
- eliminar el balcón
- transformar el balcón en una habitación
- mover puertas
- agregar paredes
- eliminar paredes
- cambiar la forma del perímetro
- convertir el ambiente en loft de doble altura
- agregar escaleras interiores
- inventar ventanas
- cambiar la ubicación de los baños
- crear una fachada diferente
- espejar el departamento accidentalmente
- incorporar elementos del Departamento B que no correspondan al A

---

# 7. MEDICIONES Y ESCALA

## 7.1 Estado actual

La imagen no proporciona una escala gráfica o cotas numéricas suficientemente fiables.

Por esta razón, cualquier valor expresado en metros sería una **suposición**.

Para un flujo arquitectónico serio se recomienda definir posteriormente un único parámetro:

`KNOWN_REFERENCE_DIMENSION`

Ejemplos válidos:

- ancho real de una puerta
- ancho real de una cama
- distancia entre ejes conocida
- ancho total de fachada
- superficie oficial del departamento
- una cota proveniente del DWG

Una vez conocida esa medida, todas las demás dimensiones pueden escalarse proporcionalmente.

## 7.2 No confundir

- **dimensión observada:** posición/proporción visible en el plano
- **dimensión estimada:** inferida de una referencia conocida
- **dimensión real:** proveniente de documentación técnica

El modelo debe almacenar estas categorías por separado.

---

# 8. REPRESENTACIÓN PARAMÉTRICA RECOMENDADA

Crear un objeto raíz:

`APT_A_SOCIAL_AREA`

Con los siguientes hijos:

```text
APT_A_SOCIAL_AREA
├── ARCHITECTURE
│   ├── ExteriorWalls
│   ├── InteriorWalls
│   ├── StructuralElements
│   ├── Openings
│   ├── Doors
│   ├── Windows
│   └── Balcony
│
├── KITCHEN
│   ├── BaseCabinets
│   ├── WallCabinets
│   ├── Countertop
│   ├── Sink
│   ├── Cooktop
│   ├── Oven
│   └── Appliances
│
├── DINING
│   ├── DiningTable
│   └── DiningChairs
│
├── LIVING
│   ├── MainSofa
│   ├── CoffeeTable
│   ├── SideTables
│   ├── Rug
│   └── DecorativeObjects
│
├── BALCONY
│   ├── Floor
│   ├── Railing
│   ├── OutdoorTable
│   ├── OutdoorChairs
│   └── Planters
│
├── MATERIALS
├── LIGHTING
└── CAMERAS
```

---

# 9. ARQUITECTURA Y MATERIALIDAD

El plano muestra una estética contemporánea de alta gama.

## Piso interior

Representación visual:

- madera clara
- formato de tablas longitudinales
- tono cálido y natural
- acabado mate/satinado
- juntas discretas

No utilizar parquet excesivamente oscuro.

## Muros

Preferentemente:

- blanco cálido
- blanco roto
- superficies lisas
- algunos elementos arquitectónicos con acabado mineral/piedra si se confirma en documentación posterior

## Cocina

Propuesta visual compatible con el plano:

- mobiliario contemporáneo
- frentes sobrios
- mesada de piedra natural o porcelánico premium
- electrodomésticos integrados
- herrajes mínimos
- composición limpia

La decoración puede ser lujosa, pero la geometría de la cocina debe coincidir con el plano.

## Exterior

- piso de gran formato o acabado pétreo neutro
- baranda contemporánea
- mobiliario exterior minimalista
- vegetación controlada
- continuidad visual interior/exterior

---

# 10. MOBILIARIO — REGLA DE FIDELIDAD

El mobiliario visible en el plano debe utilizarse como **ancla de escala y distribución**.

No reemplazar arbitrariamente las funciones.

## Living

Mantener:

- sofá principal en la zona indicada
- mesa baja
- elementos auxiliares
- circulación libre hacia balcón

Para un render premium se permite convertir el sofá en una pieza de diseño de alta gama, siempre que:

- conserve su posición
- conserve su volumen aproximado
- no invada la circulación
- no tape las aberturas
- no cambie la lectura espacial

## Comedor

Mantener:

- mesa rectangular
- disposición central
- sillas alrededor
- espacio de circulación perimetral

## Cocina

Mantener:

- recorrido de mesada
- equipamiento
- pasillo de trabajo
- relación con comedor

---

# 11. ILUMINACIÓN

La iluminación debe parecer fotografía arquitectónica real, no iluminación CGI genérica.

## Objetivo

Crear sensación de:

- departamento nuevo
- alta gama
- luminosidad natural
- amplitud
- profundidad
- continuidad interior/exterior

## Luz natural

Fuente dominante:

**fachada inferior / balcón / grandes aberturas**

Configurar una luz diurna suave entrando desde el exterior.

Evitar:

- luz solar excesivamente dura
- sombras negras
- sobreexposición de ventanas
- cielo artificialmente saturado

## Iluminación artificial

Utilizar:

- iluminación cálida indirecta
- spots discretos
- iluminación integrada de cocina
- luz ambiental de 2700–3500 K aproximadamente
- luminarias decorativas de diseño

La luz artificial debe complementar la natural, no competir con ella.

---

# 12. CÁMARA BLENDER

Para el render principal:

## Tipo

Perspectiva arquitectónica rectilínea.

## Altura

Aproximadamente nivel de ojos humano:

`Z_camera ≈ 1.50–1.70 m`

Debe ajustarse después en función del encuadre.

## Lente

Rango inicial:

`24–32 mm full-frame equivalent`

No utilizar ultra gran angular extremo.

## Objetivo visual

La cámara debe mostrar simultáneamente:

- cocina
- comedor
- living
- continuidad hacia balcón
- profundidad del ambiente
- relación entre mobiliario y arquitectura

## Punto de vista

Preferentemente desde una posición cercana al acceso/circulación interior mirando diagonalmente hacia la fachada y el balcón.

La cámara debe producir una lectura natural del ambiente, no una vista cenital.

---

# 13. COMPOSICIÓN FOTOGRÁFICA

El resultado final debe parecer una fotografía editorial de arquitectura.

Prioridades:

1. geometría correcta
2. perspectiva correcta
3. escala creíble
4. luz natural
5. materiales físicamente plausibles
6. mobiliario premium
7. profundidad de campo muy sutil
8. microimperfecciones
9. exposición equilibrada
10. ausencia de aspecto de videojuego

Evitar:

- HDR exagerado
- bloom fuerte
- reflejos plásticos
- muebles flotantes
- texturas gigantes
- materiales completamente perfectos
- saturación excesiva
- perspectiva deformada
- líneas verticales convergentes excesivas

---

# 14. BLENDER — REGLAS DE MODELADO

## Prioridad 1: arquitectura

Modelar primero:

- perímetro
- paredes
- vanos
- puertas
- ventanas
- balcón
- pisos
- alturas

## Prioridad 2: instalaciones

Después:

- cocina
- sanitarios
- equipamiento fijo

## Prioridad 3: mobiliario

Después:

- comedor
- living
- exterior

## Prioridad 4: materiales

Después:

- madera
- piedra
- vidrio
- metal
- textiles

## Prioridad 5: iluminación

Al final:

- HDRI/entorno
- sol
- luces interiores
- luces decorativas

**Nunca utilizar el mobiliario para corregir errores de arquitectura.**

---

# 15. CONTROL DE ESCALA

Crear en Blender una colección:

`REFERENCE_SCALE`

Incluir:

- puerta de referencia
- silla
- mesa
- cama visible en el plano
- módulo de cocina

Una vez recibida una dimensión real, ajustar el modelo globalmente.

No escalar objetos individualmente para ocultar inconsistencias.

---

# 16. CONTROL DE FIDELIDAD

Antes de exportar a Dreamina, comparar:

### Vista superior

Debe coincidir con:

- forma del ambiente
- posición de cocina
- comedor
- living
- balcón
- puertas
- ventanas
- muros

### Vista de cámara

Debe comprobar:

- no hay muros inexistentes
- no falta ningún muro real
- cocina está en su ubicación
- balcón está presente
- circulación sigue libre
- aberturas están en la posición correcta

### Checklist binario

```text
architecture_match = TRUE
floorplan_match = TRUE
kitchen_position_match = TRUE
dining_position_match = TRUE
living_position_match = TRUE
balcony_present = TRUE
balcony_geometry_match = TRUE
openings_match = TRUE
doors_match = TRUE
circulation_match = TRUE
scale_verified = FALSE   # hasta recibir una cota real
```

---

# 17. DREAMINA — DIRECTIVA DE RENDER

Dreamina debe utilizar el modelo/render base como **fuente geométrica**, no como inspiración libre.

Prompt conceptual:

> Photorealistic high-end architectural photography of the exact Department A social area reconstructed from the supplied architectural floor plan. Preserve the exact architectural geometry, proportions, wall positions, openings, doors, kitchen location, dining location, living location and balcony geometry. Contemporary luxury apartment, newly built, sophisticated warm minimal interior, premium natural materials, light oak flooring, elegant custom kitchen, refined designer furniture, large comfortable living composition, carefully styled dining area, seamless connection to the generous balcony. Natural daylight entering through the facade, physically accurate reflections, realistic glass, subtle material imperfections, cinematic but neutral exposure, editorial architecture photography, ultra realistic, physically based rendering, realistic global illumination, high dynamic range without overprocessing, straight architectural verticals, natural lens perspective, no fisheye distortion.

---

# 18. DREAMINA — NEGATIVE CONSTRAINTS

```text
DO NOT change the floor plan.
DO NOT redesign the apartment.
DO NOT move the kitchen.
DO NOT move the dining area.
DO NOT move the living area.
DO NOT remove the balcony.
DO NOT reduce the balcony.
DO NOT add rooms.
DO NOT add walls.
DO NOT remove walls.
DO NOT move doors.
DO NOT invent windows.
DO NOT mirror the apartment.
DO NOT alter structural geometry.
DO NOT create double-height ceilings.
DO NOT create an open-plan layout different from the reference.
DO NOT use exaggerated wide-angle perspective.
DO NOT create CGI/game-engine appearance.
DO NOT distort furniture scale.
DO NOT block the main circulation.
```

---

# 19. NIVEL DE CONFIANZA DE LA INFORMACIÓN

| Elemento | Confianza |
|---|---|
| Departamento A seleccionado | Alta |
| Living en zona inferior/social | Alta |
| Comedor entre living y cocina | Alta |
| Cocina en zona central | Alta |
| Balcón/expansión en fachada inferior | Alta |
| Grandes aberturas hacia exterior | Alta |
| Relación con circulación central | Alta |
| Forma exacta de algunos muebles | Media |
| Materiales finales | Media |
| Alturas de cielorraso | Baja/no verificable |
| Espesores reales de muros | Baja/no verificable |
| Medidas reales en metros | **No verificables** |
| Orientación geográfica | No indicada |
| Cotas estructurales oficiales | No disponibles |

---

# 20. PRINCIPIO FUNDAMENTAL PARA EL RAG

Cuando exista conflicto entre:

1. estética
2. decoración
3. interpretación generativa
4. referencia visual
5. geometría del plano

la prioridad absoluta debe ser:

**5 → 4 → 3 → 2 → 1**

Es decir:

**GEOMETRÍA > REFERENCIA > INTERPRETACIÓN > DECORACIÓN > ESTÉTICA**

Nunca sacrificar geometría para obtener una imagen "más linda".

---

# 21. DATOS PENDIENTES PARA UNA VERSIÓN MÉTRICA

Para transformar esta especificación proporcional en un modelo arquitectónico con medidas reales se necesita al menos **una** referencia dimensional confiable.

Idealmente:

- DWG original
- PDF acotado
- ancho total del Departamento A
- superficie oficial
- una cota de fachada
- ancho de una puerta
- cualquier medida arquitectónica conocida

Con una sola dimensión fiable puede construirse una primera escala proporcional; con varias cotas puede hacerse una reconstrucción mucho más precisa.

---

# 22. ESTRATEGIA RECOMENDADA DEL PIPELINE

```text
PLANO ORIGINAL
      ↓
EXTRACCIÓN GEOMÉTRICA
      ↓
MODELO PARAMÉTRICO BLENDER
      ↓
VALIDACIÓN TOP-DOWN CONTRA PLANO
      ↓
VALIDACIÓN DE CÁMARA
      ↓
MATERIALES PBR
      ↓
ILUMINACIÓN FOTOGRÁFICA
      ↓
RENDER BASE
      ↓
DREAMINA
      ↓
MEJORA FOTORREALISTA
      ↓
CONTROL FINAL DE GEOMETRÍA
```

Dreamina debe actuar principalmente como **refinador visual**, no como diseñador arquitectónico.

---

# 23. RESULTADO FINAL ESPERADO

El resultado debe comunicar inmediatamente:

- departamento nuevo
- categoría premium
- gran ambiente social
- cocina integrada
- living sofisticado
- comedor elegante
- fuerte conexión con el exterior
- amplitud
- luz natural
- materiales de alta gama
- fotografía arquitectónica profesional

Pero, sobre todo:

> **Al superponer mentalmente el render sobre el plano, la distribución debe seguir siendo reconocible y coincidente.**

