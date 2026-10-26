import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

files = sorted(os.listdir(raw_dir))
print(f'Total files in raw_pure_extracted: {len(files)}')

# Let's inspect each file
for f in files:
    fp = os.path.join(raw_dir, f)
    im = Image.open(fp)
    w, h = im.size
    print(f'{f:30} | {w}x{h} | format: {im.format} | mode: {im.mode}')
