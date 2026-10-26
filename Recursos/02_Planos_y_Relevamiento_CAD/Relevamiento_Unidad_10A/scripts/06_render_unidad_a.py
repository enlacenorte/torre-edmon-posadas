"""Render monocromo de la Unidad A desde kury_clean.dxf (solo entidades dentro del recorte)."""
import sys
from pathlib import Path
import ezdxf
from ezdxf import bbox
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
doc = ezdxf.readfile(ROOT.parent / "Archivos_CAD_DWG_DXF" / "kury_clean.dxf")
msp = doc.modelspace()
cfg = Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE,
                    lineweight_scaling=0.6)

def render(box, name, dpi):
    ents = []
    for e in msp:
        try:
            b = bbox.extents([e])
            if not b.has_data: continue
            cx, cy = (b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2
            if box[0] <= cx <= box[1] and box[2] <= cy <= box[3] and b.size.x < 60:
                ents.append(e)
        except Exception:
            pass
    w, h = box[1] - box[0], box[3] - box[2]
    fig = plt.figure(figsize=(w / 2.0, h / 2.0)); ax = fig.add_axes([0, 0, 1, 1])
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_entities(ents)
    ax.set_aspect("equal", adjustable="box"); ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.axis("off")
    fig.savefig(ROOT / "img" / name, dpi=dpi, facecolor="white"); plt.close(fig)
    print(name, len(ents), "entidades")

render((3896.0, 3948.0, 336.0, 362.0), "dxf_planta_tipo_completa.png", 150)
render((3906.0, 3923.5, 339.5, 361.0), "dxf_unidad_A.png", 220)
