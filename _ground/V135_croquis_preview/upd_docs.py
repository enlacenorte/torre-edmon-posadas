from pathlib import Path
R = Path(r"C:\Proyecto Antigravity Edmon")
p = R / "visor_maestro_edmon/visor/index.html"
h = p.read_text(encoding="utf-8")
p.write_text(h.replace("position:fixed;left:12px;bottom:12px;z-index:30", "position:fixed;right:12px;bottom:12px;z-index:30"), encoding="utf-8")
edits = [
 ("AGENTS.md", "7. **Balcón técnico Sur** en P2..P13 (`6,08 × 4,19 m`); en P1 es vacío.",
  "7. **Área técnica Sur** (`6,08 × 4,19 m`): **VACÍO sin piso en todos los niveles**; equipos A/A en el perímetro inferior sobre plataformas del ancho de cada equipo, bajo las ventanas laterales."),
 ("AGENTS.md", "3. **Ascensores A y B: UNA puerta por nivel, cara SUR**",
  "3. **Ascensores A y B: UNA puerta por nivel, cara SUR** (apertura automática central, botón de llamado y pantalla de piso con flechas; paradas: A = PB y pisos; **B = SS, PB, EP y pisos** (único que sirve estacionamientos); servicio = todos + terraza; cabinas A/B en madera con pantalla LED, servicio metálico sin pantalla)"),
 ("_ground/CANON_DEFINITIVO/00_FUENTE_CANONICA_V135.md",
  "8. **Balcón técnico Sur** (`6,08 × 4,19 m`): existe en P2..P13 (Planta Tipo, con condensadoras A/A); en P1 es **vacío** (cruz de vacío en PLANTA 2DO PISO).",
  "8. **Área técnica Sur** (`6,08 × 4,19 m`): **vacío sin piso en todos los niveles**; condensadoras A/A en el perímetro inferior, sobre plataformas del ancho de cada equipo, bajo las ventanas laterales.\n8b. **Ascensores funcionales:** A para en PB y pisos; **B para en SS, PB, EP y pisos**; servicio en todos + terraza. A y B no llegan a la terraza (salas de máquinas ciegas `+50,13`, con rejilla y puerta); el núcleo central sube a `+55,67`. Cabinas A/B: madera, pulsadores y pantalla LED (hora, clima, pronóstico, piso, dirección); servicio: metálica, solo pulsadores.\n8c. **Portones** de cocheras tipo **reja** (transparentes; ingreso/egreso por aproximación). **Jardín vertical** en el muro medianero Sur. Cocheras con señalética, matafuegos con cartel, baldes de arena y plazas EV."),
]
for f, old, new in edits:
    q = R / f
    t = q.read_text(encoding="utf-8")
    assert old in t, (f, old[:30])
    q.write_text(t.replace(old, new, 1), encoding="utf-8")
print("docs ok")
