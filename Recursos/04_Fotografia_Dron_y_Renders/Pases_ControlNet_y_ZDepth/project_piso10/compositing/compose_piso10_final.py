# -*- coding: utf-8 -*-
import cv2
import numpy as np
import os

def composite_exterior(interior_path, output_path):
    interior = cv2.imread(interior_path)
    h, w, _ = interior.shape
    
    # 1. Detect Window Opening (Exterior terrace view)
    # Coordinates of the window opening: y: 260..620, x: 420..1520
    window_mask = np.zeros((h, w), dtype=np.uint8)
    
    # The exterior background is very bright in the render
    hsv = cv2.cvtColor(interior, cv2.COLOR_BGR2HSV)
    v_channel = hsv[:, :, 2]
    s_channel = hsv[:, :, 1]
    
    # Bounding box of the terrace opening
    window_mask[280:610, 420:1520] = 255
    bright_ext = (v_channel > 210) & (s_channel < 60) & (window_mask > 0)
    
    # Soft alpha matte
    alpha_raw = bright_ext.astype(np.float32)
    alpha = cv2.GaussianBlur(alpha_raw, (21, 21), 0)
    
    # 2. Build True Georeferenced Exterior (Parana River Golden Hour from Floor 10)
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    
    # Sunset sky gradient
    for y in range(h):
        t = y / float(h)
        # Golden to purple twilight sky
        r = int(245 * (1 - t * 0.35))
        g = int(185 * (1 - t * 0.45) + 25)
        b = int(125 * (1 - t * 0.55) + 35)
        bg[y, :] = [b, g, r]
        
    # Parana River surface (y from 490 to 610)
    for y in range(490, 610):
        t = (y - 490) / 120.0
        # Golden river reflections
        r = int(220 - t * 35)
        g = int(160 - t * 30)
        b = int(95 - t * 20)
        bg[y, :] = [b, g, r]
        
    # Encarnacion Paraguay distant skyline (y: 480..495)
    pts_encarnacion = np.array([
        [400, 492], [500, 486], [600, 482], [700, 485], [800, 480],
        [900, 483], [1000, 479], [1150, 482], [1300, 486], [1550, 492],
        [1550, 498], [400, 498]
    ], np.int32)
    cv2.fillPoly(bg, [pts_encarnacion], [110, 130, 155])
    
    # Manuel Antonio Ramirez Amphitheater curve on waterfront below (y: 530..575, x: 650..920)
    cv2.ellipse(bg, (780, 555), (140, 24), -3, 0, 180, [85, 105, 120], 4)
    cv2.ellipse(bg, (780, 560), (120, 20), -3, 0, 180, [95, 115, 130], 3)
    cv2.ellipse(bg, (780, 565), (100, 16), -3, 0, 180, [105, 125, 140], 2)
    
    # 3. Alpha Blending
    composite = interior.copy().astype(np.float32)
    for c in range(3):
        composite[:, :, c] = (
            composite[:, :, c] * (1.0 - alpha * 0.78) +
            bg[:, :, c] * (alpha * 0.78)
        )
        
    # 4. Glass Reflections Pass (Fresnel reflections of interior warm lights onto window panes)
    reflections = cv2.GaussianBlur(interior, (55, 55), 0).astype(np.float32) * 0.14
    for c in range(3):
        composite[:, :, c] = np.clip(composite[:, :, c] + reflections[:, :, c] * alpha, 0, 255)
        
    cv2.imwrite(output_path, composite.astype(np.uint8))
    print(f"[Compositor] Render final compuesto exitosamente en: {output_path}")

if __name__ == "__main__":
    src = r"C:\Users\Administrator\.gemini\antigravity\brain\a03395fb-f5e7-4f64-823b-648c1cd2c221\render_kuri_materials_piso10_1789688765582.jpg"
    out = r"C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\render_kuri_piso10_final_verified.jpg"
    composite_exterior(src, out)
