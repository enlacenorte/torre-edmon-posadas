# Cuadro Tarifario — Modelos de Imagen y Video (Referencia Rápida)

> **Última actualización:** 2026-12-20  
> **Uso:** Consultar este archivo antes de cotizar o lanzar llamadas API para evitar búsquedas repetidas. Los precios están en **USD** y son tarifas de referencia pay-as-you-go (sujetos a cambios del proveedor).

---

## 1. Modelos de Imagen (por imagen generada)

| Proveedor | Modelo | Tarifa USD | Unidad | Notas / Estado |
|---|---|---:|---|---|
| **fal.ai** | FLUX Fast / Schnell / Klein | `$0.010 – $0.015` | por imagen | O por megapixel; ideal para borradores |
| **fal.ai** | FLUX Pro / Standard | `$0.030 – $0.050+` | por imagen | Según versión y resolución |
| **fal.ai** | Nano Banana 2.1 (1K / 4K) | `$0.040` (1K) / `$0.134` (4K) | por imagen (tokens) | ~$35.29 / 1M tokens de salida |
| **fal.ai** | Nano Banana 2 (1K) | `$0.080` | por imagen | Tarifa plana 1K |
| **fal.ai** | Nano Banana Pro | `$0.150` | por imagen | Tarifa plana |
| **fal.ai** | Dreamina (log local) | `$0.0276` | por imagen | Costo real registrado en `fal_spend_log.jsonl` (1080p) |
| **Google** | Imagen 3 / Imagen 4 | ~~`$0.02 – $0.06`~~ | por imagen | **RETIRADOS** en Vertex AI y Gemini Developer API; migrar a modelos nativos de imagen Gemini / Nano Banana (facturación por tokens) |

---

## 2. Modelos de Video (por segundo generado)

> **Regla operativa (720p obligatorio):** En APIs de pago (fal.ai, Kling, Veo, Luma, Runway, MiniMax), solicitar siempre **720p** (`1280x720` o `720x1280`) para ahorrar 40–60% y escalar localmente a 1080p/4K a costo `$0.00`.

| Proveedor | Modelo | 720p ($/s) | 1080p ($/s) | 4K ($/s) | Clip 5 s (720p) | Clip 8 s (720p) | Notas / Estado |
|---|---|---:|---:|---:|---:|---:|---|
| **Google (Gemini / Vertex)** | Veo 3.1 Lite | `$0.05` | `$0.08` | — | `$0.25` | `$0.40` | Audio incluido |
| **Google (Gemini / Vertex)** | Veo 3.1 Fast | `$0.10` | `$0.12` | `$0.30` | `$0.50` | `$0.80` | Audio incluido |
| **Google (Gemini / Vertex)** | Veo 3.1 Standard | — | `$0.40` | hasta `$0.60` | `$2.00` (est.) | `$3.20` | Audio incluido |
| **fal.ai** | Wan 2.2 / 14B (open-weights) | `$0.05 – $0.10` | — | — | `$0.25 – $0.50` | `$0.40 – $0.80` | Económico; VACE/Fun Control según cómputo GPU |
| **fal.ai** | Kling 3 / Kling 4 | `$0.07 – $0.15+` | — | — | `$0.35 – $0.75` | `$0.56 – $1.20` | Varía entre Turbo/Standard y Pro |
| **fal.ai** | Veo Lite / Fast (proxy) | `$0.15` | hasta `$0.40` | — | `$0.75` | `$1.20` | Standard/Pro con audio hasta `$0.40/s` |
| **Runway API** | Gen-4.5 (Flagship) | `$0.12` | — | — | `$0.60` | `$0.96` | 12 créditos/s (`$0.01`/crédito), sin audio nativo, clips 2–10 s |
| **Luma API** | Ray 3.2 (SDR) | `$0.06` | `$0.24` | — | `$0.30` | `$0.48` | Draft 360p `$0.012–$0.015/s`, 540p `$0.03/s`; HDR multiplica costo |
| **MiniMax** | Hailuo 2.3 (720p–768p) | `$0.06 – $0.12` | — | — | `$0.30 – $0.60` | `$0.48 – $0.96` | Standard |
| **MiniMax** | H3 / H3 Max (2K) | — | `$0.13 – $0.26` | — | — | — | 2K Flagship |
| **OpenAI** | Sora 2 / Sora 2 Pro | ~~`$0.10 – $0.30`~~ | ~~`$0.50 – $0.70`~~ | — | — | — | **DISCONTINUADO** (app cerrada abr 2026; API retirada 24 sep 2026) |

---

## 3. Reglas de Control de Gasto
- **Sin aprobación explícita:** `$0.00` en APIs de pago.
- **V2V en Torre Edmon:** Usar exclusivamente pases desde Blender (`depth`, `lineart`, `clay`, `masks`, `ref_start`) hacia Wan 2.2 VACE / Fun Control en 720p.
- **Registro real:** Revisar `Torre_Edmond_ArchViz/Scripts_Antigravity/fal_spend_log.jsonl` para costos exactos facturados en ejecuciones previas.
