import os
import sys
import json

sys.path.insert(0, r"C:\Users\enlac.DESKTOP-21V7ONG\.gemini\config\skills\kimi3-coder\scripts")
from kimi_agent import query_kimi

JSON_PATH = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\relevamiento_forense_total_planta_y_fachada.json"
OUT_MD = r"c:\Proyecto Antigravity Edmon\Recursos\02_Planos_y_Relevamiento_CAD\Relevamiento_Unidad_10A\auditoria_kimi31\kimi31_relevamiento_completo_planta_ambas_unidades_servicio_y_fachada.md"

with open(JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

PROMPT = f"""Actúa como el RED-TEAM SENIOR MULTIDISCIPLINARIO (Directores de Arquitectura Forense, Agrimensores Catastrales, Ingenieros de Instalaciones y Especialistas Senior en Visualización Arquitectónica 3D / ArchViz) liderado por Kimi K3.1 Pro.
IMPORTANTE: Razona de forma muy concisa en tu bloque thinking (menos de 600 palabras) para volcar toda la extensión y precisión técnica en la respuesta final en Markdown.

El comitente (Director del Proyecto Torre Edmon / Fideicomiso Costa Posadas en Posadas, Misiones) ha detectado con total exactitud 5 fallos graves en la tanda previa de renders y ha ordenado realizar desde cero un **Relevamiento Forense Completo y Definitivo** de:
1. **La Planta Tipo completa del departamento**: relevando milimétricamente **AMBAS UNIDADES (Unidad A y Unidad B)**, sus **diferencias exactas**, y toda la **PARTE DE SERVICIO y NÚCLEO COMÚN** (Lavaderos independientes A y B, Palier Técnico Central, Caja de Escalera Presurizada, los 2 Ascensores con sus Paliers Privados, Plenos/Conductos de Parrillas y Ventilación al Norte, y el Balcón Técnico Común con su Sala de Condensadoras VRV al Sur).
2. **La Fachada Lateral de Acceso sobre la Calle Beato Roque González (N° 414) con su Escalera Peatonal, Rampa al 10%, Patio del Árbol Patrimonial, Hall de Entrada, los 2 Accesos de Vehículos (a Planta Baja/Entrepiso y a Subsuelo), y la relación con el Frente del edificio hacia el Pasaje de la continuación de la Calle Rocha y el Anfiteatro Manuel Antonio Ramírez**.
3. **La autopsia despiadada y corrección matemática de los 5 errores reportados por el usuario**:
   - Error 1: Haber puesto el acceso y hall de entrada como si estuvieran en el frente hacia el río/costanera, cuando el acceso peatonal, escalera, árbol patrimonial, hall de entrada y accesos vehiculares están en el **LATERAL ESTE/SURESTE sobre la Calle Beato Roque González (N° 414)**, mientras que el **FRENTE de los balcones da al Pasaje de la continuación de la Calle Rocha (8)**.
   - Error 2: Haber invertido la ubicación de Unidad A y Unidad B en el relevamiento anterior por no advertir que el plano `PLANTA_TIPO_OFICIAL_A05.pdf` (`kury_clean.dxf`) tiene el Norte/Río apuntando hacia ABAJO (`-Y_CAD`), por lo que la IZQUIERDA del plano (`Unidad A`, `218 m² com.`) es el **ESTE / SURESTE (Calle Beato Roque González y Anfiteatro)** y la DERECHA del plano (`Unidad B`, `217 m² com.`) es el **OESTE / NOROESTE (Calle Ángel Acuña)**.
   - Error 3: En el render interior del espacio social, la costa de Encarnación se ve demasiado próxima (cuando el Río Paraná tiene ~2,8 km de ancho allí y Encarnación debe verse como una silueta lejana en el horizonte `< 1,5%` de altura).
   - Error 4: En la vista aérea desde arriba, haber construido una "isla" rodeada de agua alrededor del edificio por el recorte de la malla `1 TOPOGRAFIA` de SketchUp.
   - Error 5: En un render puso el Anfiteatro del lado incorrecto (Oeste en vez de Este) y en el de la terraza con piscina y anfiteatro se percibió rotado el edificio (`15,8°` de error por signo invertido `UY = -0.13729` en vez del valor real `uy = +0.13728954` del modelo `Costa Posadas-Modelo 3D.skp`, donde el centro del `2 ANFITEATRO` está en `U = +125,49 m, V = +0,86 m`, exactamente al costado Este de la torre).

Aquí tienes el JSON de Verdad en Tierra extraído directamente de `kury_clean.dxf`, `PLANTA_TIPO_OFICIAL_A05.pdf`, `Planta Baja.pdf`, `2A-COCHERAS PLANTA BAJA SIN COCHESl.pdf`, `croquis de toda la manzana.jpeg` y `Costa Posadas-Modelo 3D.skp`:
```json
{json.dumps(data, ensure_ascii=False, indent=2)}
```

Redacta el **DICTAMEN Y RELEVAMIENTO FORENSE INTEGRAL DEL RED-TEAM KIMI 3.1 PRO** estructurado en 5 secciones exhaustivas, con tablas comparativas completas, cotas milimétricas, áreas CAD vs. Comerciales, códigos de bloques DXF/SKP y las reglas geométricas inquebrantables (`Hard Locks`) para la próxima generación de renders.
"""

print("Consultando a Kimi K3.1 Pro (Red-Team Forense)...")
resp = query_kimi(prompt=PROMPT, max_tokens=16384)
os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(resp)
print(f"Dictamen Kimi 3.1 guardado en {OUT_MD} ({len(resp)} caracteres)")
