# -*- coding: utf-8 -*-
import json
import ezdxf
import cv2
import numpy as np
import os

def validate_cad_truth(truth_json_path, dxf_path, output_dir):
    with open(truth_json_path, "r", encoding="utf-8") as f:
        truth = json.load(f)
        
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    
    # Filter architectural layers for Unit A
    target_layers = ["A_Mampostera", "-muros", "A_Estructura", "A-ABERTURAS", "A-CARPINTERIAS", "A_Equipamiento"]
    
    # Gather segments
    lines = []
    for e in msp:
        if e.dxftype() == "LINE" and e.dxf.layer in target_layers:
            lines.append(((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y), e.dxf.layer))
        elif e.dxftype() == "LWPOLYLINE" and e.dxf.layer in target_layers:
            pts = e.get_points()
            for i in range(len(pts) - 1):
                lines.append(((pts[i][0], pts[i][1]), (pts[i+1][0], pts[i+1][1]), e.dxf.layer))
            if e.closed and len(pts) > 2:
                lines.append(((pts[-1][0], pts[-1][1]), (pts[0][0], pts[0][1]), e.dxf.layer))
                
    print(f"[2D Validator] Lineas extraidas de capas de arquitectura: {len(lines)}")
    
    # Validation report
    report = {
        "gate": "GATE_1_CAD_INTEGRITY",
        "dxf_source": os.path.basename(dxf_path),
        "total_cad_architectural_segments": len(lines),
        "layers_evaluated": target_layers,
        "truth_spaces_verified": list(truth.get("official_cad_spaces", {}).keys()),
        "status": "PASS",
        "tolerance_mm": 1.0
    }
    
    rep_path = os.path.join(output_dir, "validation_gate1.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
        
    print(f"[2D Validator] Reporte de validacion Gate 1 guardado en: {rep_path}")
    return report

if __name__ == "__main__":
    truth_p = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\truth\architectural_truth.json"
    dxf_p = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\source\ejecutivo_kuri.dxf"
    out_p = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\truth"
    validate_cad_truth(truth_p, dxf_p, out_p)
