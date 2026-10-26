# -*- coding: utf-8 -*-
"""25_qa_lineas_reales.py — QA geométrica REAL (sin valores fijos).
Para cada imagen: Canny + HoughLinesP.
 - Aplomado: segmentos a <=12° de la vertical, ponderados por longitud -> desvío mediano y P90 (°).
 - Horizonte: segmento casi horizontal (<=3°) más largo en la franja 20–70 % de alto -> inclinación (°).
 - Anclaje: fracción de bordes del pase 3D que tienen un borde del render a <=6 px (en 1280x720).
Veredicto: PASS si desvío mediano vertical <=0,5°, P90 <=1,5°, horizonte <=0,5°. Si no, FAIL (se informa tal cual).
Uso: python 25_qa_lineas_reales.py render1.jpg:pase1.png [render2.jpg:pase2.png ...]"""
import sys, json, math, pathlib
import numpy as np
import cv2

sys.stdout.reconfigure(encoding="utf-8")

def load(p, size=(1280, 720)):
    im = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
    return cv2.resize(im, size, interpolation=cv2.INTER_AREA)

def lines(gray):
    e = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 60, 160)
    L = cv2.HoughLinesP(e, 1, np.pi / 720, threshold=60, minLineLength=70, maxLineGap=6)
    return e, ([] if L is None else L[:, 0, :])

def measure(render_p, pass_p=None):
    g = load(render_p)
    e, L = lines(g)
    vdev, vw, hz = [], [], []
    H = g.shape[0]
    for x1, y1, x2, y2 in L:
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy)
        ang_v = math.degrees(math.atan2(dx, dy))  # 0 = vertical
        ang_v = (ang_v + 90) % 180 - 90
        if abs(ang_v) <= 12:
            vdev.append(ang_v); vw.append(ln)
        ang_h = math.degrees(math.atan2(dy, dx))
        ang_h = (ang_h + 90) % 180 - 90
        ym = (y1 + y2) / 2
        if abs(ang_h) <= 3 and 0.20 * H <= ym <= 0.70 * H:
            hz.append((ln, ang_h, ym))
    res = {"n_lineas": int(len(L))}
    if vdev:
        order = np.argsort(np.abs(vdev))
        a = np.abs(np.array(vdev)); wgt = np.array(vw)
        idx = np.argsort(a); cw = np.cumsum(wgt[idx]) / wgt.sum()
        res["vertical_desvio_mediano_deg"] = round(float(a[idx][np.searchsorted(cw, 0.5)]), 2)
        res["vertical_desvio_p90_deg"] = round(float(a[idx][min(len(a) - 1, np.searchsorted(cw, 0.9))]), 2)
        res["n_verticales"] = len(vdev)
    if hz:
        hz.sort(reverse=True)
        res["horizonte_inclinacion_deg"] = round(abs(hz[0][1]), 2)
        res["horizonte_y_frac"] = round(hz[0][2] / H, 3)
    if pass_p:
        ep = cv2.Canny(load(pass_p), 40, 120) > 0
        ed = cv2.dilate((e > 0).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
        res["anclaje_bordes_pase3d"] = round(float((ep & ed).sum() / max(1, ep.sum())), 3)
    ok = (res.get("vertical_desvio_mediano_deg", 99) <= 0.5 and res.get("vertical_desvio_p90_deg", 99) <= 1.5
          and res.get("horizonte_inclinacion_deg", 0) <= 0.5)
    res["veredicto"] = "PASS" if ok else "FAIL"
    return res

if __name__ == "__main__":
    report = {}
    for arg in sys.argv[1:]:
        r, _, p = arg.partition("::")
        report[pathlib.Path(r).name] = measure(r, p or None)
        print(pathlib.Path(r).name, json.dumps(report[pathlib.Path(r).name], ensure_ascii=False))
    out = pathlib.Path(r"c:\Proyecto Antigravity Edmon\Resultados imagenes y videos\qa_geometria_renders.json")
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
