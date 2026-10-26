import os
from PIL import Image

cv2_dir = r'Recursos/08_Sitio_Web_Oficial/assets/curated_v2'

for f in sorted(os.listdir(cv2_dir)):
    if f.endswith('.webp') or f.endswith('.jpg'):
        im = Image.open(os.path.join(cv2_dir, f))
        print(f'{f:32} | {im.size}')
