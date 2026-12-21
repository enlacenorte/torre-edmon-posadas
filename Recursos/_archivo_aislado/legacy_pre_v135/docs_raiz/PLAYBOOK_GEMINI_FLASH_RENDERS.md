# PLAYBOOK — Renders Torre Edmon (instrucciones obligatorias para Gemini Flash)

Contexto: los lotes anteriores fallaron por entradas sucias, geometría inventada y falta de verificación visual. Este documento fija el método. Informe completo: `REDTEAM_RELEVAMIENTO_Y_SISTEMA_RENDERS_TORRE_EDMON.md` (en el directorio de artefactos de la conversación 80ae19dd).

## Reglas duras

1. **Una vista por tarea.** Nunca lotes de 20 sin una piloto aprobada por el usuario.
2. **Antes de escribir, leer** `canon_torre_edmon.json` y `vistas.yaml`. Si no existen: DETENTE y avisa. No inventes cotas.
3. **Ninguna imagen con texto, banner, logo ni leyenda entra a un modelo de IA.** Los rótulos se agregan al final en la lámina de presentación.
4. **No gastes créditos** (fal.ai u otros) sin: `--dry-run` previo, costo estimado, saldo, y OK explícito del usuario.
5. **No inventes contexto**: sin montañas, torres lejanas, ciudades ni vecinos que no estén en el canon. Si falta una referencia, pregunta.
6. **Abre cada PNG generado** y completa el checklist. Sin checklist no se entrega.
7. **No crees scripts numerados nuevos.** Edita el orquestador. Los viejos se archivan en `Recursos/_archivo_aislado/` solo con OK del usuario.
8. **Declara el estado real**: "verificado visualmente" o "sin verificar". Prohibido escribir GREEN_PASS sin compuerta de píxeles.
9. Si un paso falla 2 veces, DETENTE y reporta la causa. No reintentes a ciegas.

## Checklist visual (8 puntos, por imagen)

1. Resolución y relación de aspecto = las pedidas, sin recortes.
2. El edificio completo está en cuadro (si la vista lo exige) y los verticales son rectos.
3. Conteo correcto de pisos, columnas y balcones según el canon.
4. Sin texto legible o ilegible en ningún lugar.
5. Vecinos y entorno = los del canon (no inventados).
6. Materiales creíbles (sin plástico, sin empastado, sin repetición evidente).
7. Luz coherente (una sola dirección de sol, sombras acordes, reflejos plausibles).
8. Comparada al 100 % contra el render base: sin vanos movidos ni elementos duplicados.

## Método

Blender (Cycles, PBR, HDRI) pone geometría y materiales → pases limpios → la IA solo refina con fuerza baja y control estructural → compuerta de píxeles → revisión humana de la piloto → lote.

## Hardware (verificado)

i5-14450HX, 10 núcleos, 31,7 GB RAM, sin GPU NVIDIA. Blender en `C:\Program Files\Blender Foundation\Blender 4.2\blender.exe`. Cycles corre en CPU; mide el tiempo en la piloto antes de planificar el lote.
