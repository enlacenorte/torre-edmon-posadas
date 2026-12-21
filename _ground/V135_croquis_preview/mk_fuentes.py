import hashlib, json
from pathlib import Path
src = Path(r"C:\Torre_Edmon_Studio\Croquis nuevo")
rows = []
for p in sorted(src.rglob("*")):
    if p.is_file():
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        rows.append((p.relative_to(src).as_posix(), p.stat().st_size, h))
role = {
    "1-NIVEL -'2,80 COCHERAS.pdf": "CAD SS -2,80 (22 cocheras) [sin cambios]",
    "2-NIVEL 0,00 PLANTA BAJA.pdf": "CAD PB (17 cocheras, hall) [sin cambios]",
    "3-NIVEL + 2,80 ENTREPISO COCHERAS Y GIM.pdf": "CAD EP (16 cocheras + GYM) [sin cambios]",
    "PLANTA TIPO SIN PISO.pdf": "CAD planta tipo P2..P13 [sin cambios]",
    "PLANTA 2DO PISO.pdf": "CAD P1 '2 piso' 3 unidades A/B/C [NUEVO 21/12]",
    "5-PRIMER PISO.pdf": "CAD implantacion + primer piso + jardin [NUEVO 21/12]",
    "7-terraza.pdf": "CAD terraza [sin cambios]",
    "12-CORTE X NUCLEO.pdf": "Corte por nucleo, niveles NPT [sin cambios]",
}
out = ["# Fuentes primarias UNICAS de V135 (carpeta externa, solo lectura)", "esquema: torre-edmon/fuentes/2", "carpeta: C:\\Torre_Edmon_Studio\\Croquis nuevo", "fuentes:"]
for n, sz, h in rows:
    out += [f'  - archivo: "{n}"', f"    bytes: {sz}", f'    sha256: "{h}"', f'    rol: "{role.get(n, "referencia")}"']
Path(r"C:\Proyecto Antigravity Edmon\visor_maestro_edmon\canon\fuentes.yaml").write_text("\n".join(out) + "\n", encoding="utf-8")
print(len(rows), "fuentes")
