# 02. Sistema de Etiquetado Paramétrico Anti-Alucinación — Renders y Videos Torre Edmon (V108.5)

> **Fuente consumida por código:** [02_SISTEMA_ETIQUETADO_RENDERS_VIDEOS_EDMON.json](file:///c:/Proyecto%20Antigravity%20Edmon/_ground/CANON_DEFINITIVO/02_SISTEMA_ETIQUETADO_RENDERS_VIDEOS_EDMON.json)  
> **Propósito:** Recopilar todas las directivas acumuladas del proyecto (formas, materiales, hora del día, época del año, colores, amoblamientos, revestimientos y constitución del entorno real de Posadas/Encarnación) en etiquetas seleccionables deterministas que se inyectan automáticamente en cada prompt de **Edmon Drone Studio** (`ai_router.py`).

## 1. Taxonomía de Etiquetas

| Dimensión | Código JSON | Etiquetas Disponibles | Valor por Defecto |
|---|---|---|---|
| **Hora del Día** | `time_of_day` | `golden_hour_posadas`, `manana_luminosa`, `hora_azul_crepusculo`, `mediodia_editorial` | `golden_hour_posadas` (17:45 hs) |
| **Época / Vegetación** | `season_flora` | `primavera_lapachos`, `verano_exuberante`, `otono_templado` | `primavera_lapachos` (Lapachos rosados/amarillos + selva `11–16 m` + Ybirá Pitá) |
| **Materiales y Revestimientos** | `materials_palette` | `frente_y_lujo_calido`, `fachada_hormigon_cristal`, `interior_calido_nogal` | `frente_y_lujo_calido` (`#EDE6DB`, `#A98F71`, vidrio puro, Aluar A40, Calacatta, nogal) |
| **Amoblamiento** | `furnishing_style` | `editorial_ad_minimal`, `habitado_lifestyle`, `arquitectonico_vacio` | `editorial_ad_minimal` (Architectural Digest cálido) |
| **Entorno Urbano (Multi)** | `env_blocks` | `costanera_7_franjas`, `anfiteatro_hormigon`, `frente_calle_414`, `calle_rocha_chalet`, `parque_legislatura_encarnacion` | Todas activas en Exterior |

## 2. Reglas Duras Inyectadas Automáticamente (No Desactivables)
1. Balcones en voladizo a **`90,00°`** al ras de fachada lateral (`cero curvas`, `cero columnas en esquina`, `cero alero/baranda envolviendo el ventanal lateral del Living`).
2. Machón lateral ciego sellado entre `Dormitorio 2` y `Living PV1` en los 13 pisos (exactamente 5 columnas de aberturas `V1, V2, V1, V2, PV1`).
3. Barandas **100% cristal laminado transparente puro** (`h = 1,00 m`, cero perfiles ni barrotes metálicos en Torre Edmon).
4. **26 parrillas + mesaditas con bacha** presentes en los 13 pisos junto a la espina central (`3,81 m`).
5. **Anfiteatro Manuel Antonio Ramírez 100% hormigón visto gris sin gradas pintadas en colores**, escenario descubierto, playón de grava oscura, explanada frontal y pequeño obelisco (Monolito) en bifurcación de Av. Sargento Cabral.
6. **Calle Rocha** angosta peatonal con casas bajas sutiles y chalet de 2 plantas en la esquina parcialmente cubiertos por vegetación frondosa, estrictamente por debajo del 1° Piso.
7. **Skyline de Encarnación, Paraguay** (Playa San José, Molino/Silo San José y torres costeras) + Puente Internacional San Roque González visibles al otro lado del Río Paraná.
8. **Protocolo de Costos:** borradores siempre en **`480p` / `360p`** vía **Google Flow** (prioridad 1 = `\$0` extra), y escalado final local **`1080p` (`\$0.00`)** o Colab **`4K` (`\$0.00`)** recién tras aprobación humana.
