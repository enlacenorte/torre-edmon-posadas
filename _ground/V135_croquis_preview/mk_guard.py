from pathlib import Path
import re
R = Path(r"C:\Proyecto Antigravity Edmon")
t = (R / "qa_canon_v109_guard.py").read_text(encoding="utf-8")
t = t.replace("qa_canon_v109_guard.py", "qa_canon_v135_guard.py")
t = t.replace("Compuerta Determinista Anti-AlucinaciÃ³n V109 (Croquis 14/12/2026)", "Compuerta Determinista Anti-Alucinacion V135 (Croquis 21/12/2026)")
t = t.replace('GEOM_V109_JSON = ROOT / r"_ground\\CANON_DEFINITIVO\\01_GEOMETRIA_MAESTRA_V109.json"', 'GEOM_V135_JSON = ROOT / r"_ground\\CANON_DEFINITIVO\\01_GEOMETRIA_MAESTRA_V135.json"')
t = t.replace('CANON_V109_MD = ROOT / r"_ground\\CANON_DEFINITIVO\\00_FUENTE_CANONICA_V109.md"', 'CANON_V135_MD = ROOT / r"_ground\\CANON_DEFINITIVO\\00_FUENTE_CANONICA_V135.md"')
t = t.replace("GEOM_V109_JSON", "GEOM_V135_JSON").replace("CANON_V109_MD", "CANON_V135_MD")
t = t.replace('"cocina_v109", "balcon_v109", "terraza_p14_v109",', '"cocina_v135", "balcon_v135", "terraza_p14_v109", "overrides_croquis", "p1_planta_2do_piso",')
t = t.replace('checks["geom_v109_schema"]', 'checks["geom_v135_schema"]').replace('checks["canon_v109_md"]', 'checks["canon_v135_md"]')
t = t.replace('FORBIDDEN_PATTERNS_V109', 'FORBIDDEN_PATTERNS_V135')
t = t.replace('"qa_canon_v109_guard:', '"qa_canon_v135_guard:')
extra = '''
    (
        "V135_BLACK_ALUMINUM_FRAMES",
        re.compile(r"(marcos?|carpinter[ií]a|frames?|window\\s+frames?|aluminium?\\s+frames?)[^.\\n]{0,40}(negr[oa]s?|black|antracita|anthracite|bronce\\s+oscuro)", re.IGNORECASE),
        "V135: la carpinteria de aluminio es aluminio anodizado natural (#C3C7CA), NUNCA negro/antracita.",
    ),
    (
        "V135_NICHO_HE",
        re.compile(r"(nicho\\s+(de\\s+)?heladera|\\bHE\\b\\s+niche)", re.IGNORECASE),
        "V135: la heladera es de DOS PUERTAS de espalda al muro exterior con la mesada extendida junto a ella (no hay nicho HE).",
    ),
    (
        "V135_ELEVATOR_DOUBLE_DOOR",
        re.compile(r"(ascensor|elevator)[^.\\n]{0,40}(doble\\s+puerta|double\\s+door|puertas\\s+opuestas)", re.IGNORECASE),
        "V135: ascensores A y B tienen UNA sola puerta por nivel, cara Sur.",
    ),
    (
        "V135_GRILL_AT_BALCONY_END",
        re.compile(r"parrilla\\s+(al\\s+final|en\\s+el\\s+extremo)\\s+del\\s+balc[oó]n|grill\\s+at\\s+the\\s+(far\\s+)?end\\s+of\\s+the\\s+balcony", re.IGNORECASE),
        "V135: la parrilla esta junto a la cocina y a continuacion queda balcon libre (1,16 m).",
    ),
    (
        "V135_GYM_ONLY_TERRACE",
        re.compile(r"(gym|gimnasio)\\s+(solo|only)\\s+(en\\s+)?(terraza|rooftop)", re.IGNORECASE),
        "V135: hay GYM en el Entrepiso (+2,80) ademas del salon/gym de terraza.",
    ),
]
'''
# insertar antes del cierre de la lista FORBIDDEN_PATTERNS_V135
idx = t.index("FORBIDDEN_PATTERNS_V135 = [")
end = t.index("\n]\n", idx)
t = t[:end] + extra.rstrip("\n").rstrip("]").rstrip() + "\n]\n" + t[end + 3:]
(R / "qa_canon_v135_guard.py").write_text(t, encoding="utf-8")
print("guard ok")
