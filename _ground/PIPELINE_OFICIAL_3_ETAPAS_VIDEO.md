# Pipeline oficial de video — Torre Edmon (V109)

> Reemplaza la versión del 2026-12-20, que se basaba en las bases legacy de `Galeria_48` (piscina 25 m, pérgola, cocina con isla) y contradecía el canon.

## Regla madre
Blender V109 es la verdad. Prohibido generar keyframes con modelos de imagen, usar bases legacy o imágenes que no figuren en `00_CATALOGO_VERIFICADO_REFERENCIAS.json`. Una locación y un movimiento de cámara por toma.

## Etapas
1. **Fuente:** tomas de `C:\Torre_Edmon_Studio\05_V109_Reels\shots\` (manifiesto `shots_manifest_v109.json`) renderizadas desde `torre_edmon_v109.blend`.
2. **Control y color:** `depth.mp4` como guía de cámara y geometría. La imagen de referencia debe ser un render a color de Blender, no el pase clay gris.
3. **Generación:** V2V con control denso (Wan 2.2 VACE / Fun Control), 720p, prompt de 60 palabras o menos con solo materiales, luz y clima (`_ground/CANON_DEFINITIVO/03_PROMPTS_CURADOS_SECUENCIA_BLUE_HOUR_V109.md`).
4. **Postproceso local ($0.00):** upscale a 1080p con `113_ejecutar_v2v_wan_vace_v109.py --upscale-local`, compuerta `frame_qa_v109.py`, montaje con FFmpeg.

## Antes de gastar API
`qa_canon_v109_guard.py --verify-baseline` y `--check-script <ruta>`, más verificar que cada imagen de entrada esté en el catálogo verificado. Nada de pago sin OK explícito, siempre a 720p.
