import os
from PIL import Image

cv2_dir = r'Recursos/08_Sitio_Web_Oficial/assets/curated_v2'

for f in sorted(os.listdir(cv2_dir)):
    fp = os.path.join(cv2_dir, f)
    im = Image.open(fp)
    print(f'{f:32} | {im.size} | {im.format} | {os.path.getsize(fp)//1024} KB')
