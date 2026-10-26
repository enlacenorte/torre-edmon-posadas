import os

SEC10_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\kimi31_seccion10_vista_explanada_superior_anfiteatro.md"
BRAIN_SEC10 = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf\kimi31_seccion10_vista_explanada_superior_anfiteatro.md"
BRAIN_DOC = r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\antigravity\brain\fe35263d-aa82-454e-a7eb-a80e7e6970bf\ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"
ROOT_DOC = r"c:\Proyecto Antigravity Edmon\ESTUDIO_PROFUNDO_REDTEAM_KIMI31_Y_SISTEMA_ROBUSTO_TORRE_EDMON.md"

COMPLETION = """24 m × 2.78 m cantilevered glass-railing terrace balconies projecting towards the right (North, facing the Río Paraná). Crown at the 14th floor: Rooftop Terrace with S.U.M. social lounge, Infinity Pool, and Gym with architectural pergola and full glazing facing the river. Keep the existing 3-story southern neighbor building on the left (exposed brick ground floor, three levels of olive-moss continuous balconies and brown wooden shutters) reaching only up to the ~2nd/3rd floor of Torre Edmon. Full-Frame 20–24mm Tilt-Shift lens (+12mm vertical shift), two-point perspective with strictly parallel verticals, golden-hour western backlight matching the real Street View plate, warm 2700K interior architectural lighting, 8k photorealistic ArchViz.
```

### 10.4.2 Prompt maestro negativo

```text
invented amphitheatre, amphitheatre on the wrong side, building in front of the tree, tree removed, missing exit gate, missing amphitheatre bleachers on the right, missing 3-story neighbor building on the left, tall neighbor building blocking balconies on the right, SUM on the ground floor front, stepped setbacks on upper floors, corner chamfered building, river in front of the East entrance facade, wide-angle barrel distortion, converging verticals, CGI plastic foliage, cartoon textures.
```

### 10.4.3 Checklist Red-Team de Validación Pre-Entrega (`8 Invariantes Geométricas`)

| # | Gate / Invariante | Criterio de Aceptación Estricto | Estado en Sistema V3.4 |
|---|---|---|---|
| **G1** | **Ubicación de Cámara (`-27.3538357, -55.8935637`)** | Cámara dentro de la Explanada Superior del Anfiteatro mirando al Oeste-Noroeste (`Yaw 292°–312°`) hacia el acceso de Torre Edmon `N° 414`. | **ADQUIRIDO** |
| **G2** | **Borde Derecho (`Gradas del Anfiteatro`)** | En el sector derecho se visualizan la rampa de hormigón y **la parte superior de las gradas curvas del Anfiteatro Manuel A. Ramírez** con el brillo del Río Paraná detrás de la arboleda. | **ADQUIRIDO** |
| **G3** | **Centro-Plano Medio (`Portón + Gran Árbol`)** | El portón metálico de salida a la calle Beato Roque González y, justo al frente cruzando la calle, **el gran árbol emplazado frente a la entrada del edificio**, actuando como máscara de oclusión orgánica (`Alpha Matte`) delante de los pisos bajos. | **ADQUIRIDO** |
| **G4** | **Borde Izquierdo (`Edificio de 3 Plantas + Muro de Piedra`)** | En primer plano izquierdo el muro de piedra mora/basalto de la explanada; cruzando la calle a la izquierda (Sur, Parcela 17), **el pequeño edificio de 3 plantas** (`PB ladrillo + 3 niveles de balcones verde oliva y persianas`), cuya altura llega solo al `~2°/3° piso` de Torre Edmon. | **ADQUIRIDO** |
| **G5** | **Programa Vertical Exacto de Torre Edmon** | Basamento en pendiente (rampa izquierda, escalera central de 7 alzadas + Hall Doble Altura `N° 414`, acceso vehicular derecho más abajo) + **13 plantas iguales de departamentos (`Pisos 1° a 13°`)** + **Piso 14° Terraza (`S.U.M., Piscina Infinita y Gym`) en el tope superior**. | **ADQUIRIDO** |
| **G6** | **Orientación de Fachadas y Balcones** | Se ve de frente/escorzo la **fachada Este** (con sus columnetas blancas sobre Beato Roque González) y hacia la **derecha (Norte)** la proyección de los **13 balcones terraza de `12,24 × 2,78 m`** mirando al Río Paraná. | **ADQUIRIDO** |
| **G7** | **Despeje del Lindero Norte (Derecha abajo)** | La vivienda baja de 2 plantas al Norte queda oculta o muy abajo en la pendiente de la calle, muy por debajo del Piso 1° y separada horizontalmente por el ancho del acceso vehicular (`0%` obstaculización). | **ADQUIRIDO** |
| **G8** | **Óptica Tilt-Shift (`20–24 mm`, Verticales Paralelas)** | Fuga de 2 puntos con aristas verticales perfectamente paralelas de piso 1° a 14° y contraluz vespertino cálido sincronizado con el fotograma real de Street View. | **ADQUIRIDO** |
"""

for p in [SEC10_PATH, BRAIN_SEC10, BRAIN_DOC, ROOT_DOC]:
    with open(p, "r", encoding="utf-8") as f:
        t = f.read()
    if t.endswith("continuous 12."):
        t = t + COMPLETION
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)
        print("Completed:", p)
