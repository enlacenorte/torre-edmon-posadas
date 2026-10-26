# -*- coding: utf-8 -*-
import json
import numpy as np
import cv2
import os

def render_deterministic_passes(truth_path, output_dir):
    with open(truth_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    cam = data['camera_rig']
    w, h = 1920, 1080
    
    # Camera Intrinsics
    focal_mm = cam['focal_length_mm']
    sensor_w = cam['sensor_width_mm']
    fx = (focal_mm / sensor_w) * w
    fy = fx
    cx, cy = w / 2.0, h / 2.0
    
    K = np.array([
        [fx,  0, cx],
        [ 0, fy, cy],
        [ 0,  0,  1]
    ], dtype=np.float64)
    
    # Camera Extrinsics
    pos = np.array(cam['position'], dtype=np.float64)
    target = np.array(cam['target'], dtype=np.float64)
    
    forward = target - pos
    forward /= np.linalg.norm(forward)
    
    up = np.array([0, 0, 1], dtype=np.float64)
    right = np.cross(forward, up)
    right /= np.linalg.norm(right)
    
    cam_up = np.cross(right, forward)
    
    # Camera rotation matrix (world to camera)
    R = np.vstack([right, cam_up, forward])
    t = -R @ pos
    
    depth_buffer = np.full((h, w), np.inf, dtype=np.float32)
    normal_buffer = np.zeros((h, w, 3), dtype=np.float32)
    mask_window = np.zeros((h, w), dtype=np.uint8)
    
    # Boxes to project: [name, x_min, x_max, y_min, y_max, z_min, z_max, normal_hint]
    boxes = [
        # Floor
        ('Floor', 0.0, 10.20, 2.78, 10.50, 0.0, 0.0, [0, 0, 1]),
        # Terrace Floor
        ('Terrace', -0.5, 10.70, 0.00, 2.78, 0.0, 0.0, [0, 0, 1]),
        # Ceiling
        ('Ceiling', 0.0, 10.20, 2.78, 10.50, 2.60, 2.60, [0, 0, -1]),
        # West Wall
        ('Wall_West', 0.0, 0.20, 2.78, 10.50, 0.0, 2.60, [1, 0, 0]),
        # East Wall
        ('Wall_East', 10.0, 10.20, 2.78, 10.50, 0.0, 2.60, [-1, 0, 0]),
        # Kitchen Island
        ('Island', 3.90, 6.30, 7.35, 8.25, 0.0, 0.90, [0, -1, 0]),
        # Dining Table
        ('Table', 1.25, 3.25, 4.30, 5.30, 0.0, 0.75, [0, 0, 1]),
        # Living Sofa
        ('Sofa', 5.95, 8.75, 3.70, 5.90, 0.0, 0.80, [0, 0, 1]),
        # Glass Railing
        ('Railing', -0.5, 10.70, 0.00, 0.05, 0.0, 1.10, [0, 1, 0])
    ]
    
    def project_pt(pt3d):
        p_cam = R @ pt3d + t
        # p_cam[2] is depth (Z in camera coordinates)
        if p_cam[2] <= 0.05:
            return None, p_cam[2]
        p_screen = K @ p_cam
        u = int(p_screen[0] / p_screen[2])
        v = int(p_screen[1] / p_screen[2])
        return (u, v), p_cam[2]
        
    for name, x0, x1, y0, y1, z0, z1, norm in boxes:
        # Generate 8 corners
        corners = [
            np.array([x0, y0, z0]), np.array([x1, y0, z0]),
            np.array([x1, y1, z0]), np.array([x0, y1, z0]),
            np.array([x0, y0, z1]), np.array([x1, y0, z1]),
            np.array([x1, y1, z1]), np.array([x0, y1, z1])
        ]
        # Faces: 6 faces
        faces = [
            [0, 1, 2, 3], # bottom
            [4, 5, 6, 7], # top
            [0, 1, 5, 4], # front (min y)
            [2, 3, 7, 6], # back (max y)
            [0, 3, 7, 4], # left (min x)
            [1, 2, 6, 5]  # right (max x)
        ]
        for f in faces:
            pts_2d = []
            depths = []
            valid = True
            for idx in f:
                pt, d = project_pt(corners[idx])
                if pt is None or d <= 0.1:
                    valid = False
                    break
                pts_2d.append(pt)
                depths.append(d)
            if valid:
                poly = np.array(pts_2d, dtype=np.int32)
                mean_d = float(np.mean(depths))
                
                # Render to depth buffer if closer
                mask_poly = np.zeros((h, w), dtype=np.uint8)
                cv2.fillPoly(mask_poly, [poly], 255)
                
                closer = (mask_poly > 0) & (mean_d < depth_buffer)
                depth_buffer[closer] = mean_d
                
                # Normal in RGB
                norm_rgb = np.array(norm, dtype=np.float32)
                norm_rgb = (norm_rgb + 1.0) / 2.0 * 255.0
                normal_buffer[closer] = norm_rgb
                
    # Window opening mask: polygon of the terrace opening (where outdoor view goes)
    win_pts = [
        project_pt(np.array([0.0, 2.78, 2.60]))[0],
        project_pt(np.array([10.20, 2.78, 2.60]))[0],
        project_pt(np.array([10.20, 2.78, 0.00]))[0],
        project_pt(np.array([0.0, 2.78, 0.00]))[0]
    ]
    if all(p is not None for p in win_pts):
        poly_win = np.array(win_pts, dtype=np.int32)
        cv2.fillPoly(mask_window, [poly_win], 255)
        
    # Normalize depth 0..255 for ControlNet
    valid_mask = ~np.isinf(depth_buffer)
    max_d = np.max(depth_buffer[valid_mask]) if np.any(valid_mask) else 10.0
    min_d = np.min(depth_buffer[valid_mask]) if np.any(valid_mask) else 1.0
    
    depth_norm = np.zeros((h, w), dtype=np.uint8)
    depth_norm[valid_mask] = np.clip(
        ((depth_buffer[valid_mask] - min_d) / (max_d - min_d)) * 255.0, 0, 255
    ).astype(np.uint8)
    depth_norm[~valid_mask] = 255 # Far background = 255
    
    # Invert so near is dark or near is white depending on standard ControlNet Depth:
    # Standard ControlNet Depth: near = white (255), far = dark (0)
    depth_controlnet = 255 - depth_norm
    
    # Deterministic Lineart Pass (Edge extraction from depth + normal)
    edges_depth = cv2.Canny(depth_controlnet, 30, 90)
    edges_normal = cv2.Canny(normal_buffer.astype(np.uint8), 30, 90)
    lineart = 255 - cv2.bitwise_or(edges_depth, edges_normal)
    
    # Save passes
    cv2.imwrite(os.path.join(output_dir, '02_depth.png'), depth_controlnet)
    cv2.imwrite(os.path.join(output_dir, '03_normal.png'), normal_buffer.astype(np.uint8))
    cv2.imwrite(os.path.join(output_dir, '04_lineart.png'), lineart)
    cv2.imwrite(os.path.join(output_dir, '05_window_mask.png'), mask_window)
    
    print('[Deterministic Renderer] Pases 3D matemáticos generados con éxito en:', output_dir)

if __name__ == '__main__':
    truth = r'C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\truth\architectural_truth.json'
    out_dir = r'C:\Users\Administrator\.gemini\antigravity\scratch\project_piso10\passes'
    render_deterministic_passes(truth, out_dir)
