import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect each slide in detail
# We will check each slide's dimensions and test where the render viewport is
files = sorted([f for f in os.listdir(raw_dir) if f.startswith('img_') and not '563x563' in f])

print(f'Inspecting {len(files)} slides...')
for f in files:
    im = Image.open(os.path.join(raw_dir, f))
    w, h = im.size
    print(f'{f:30} -> {w}x{h}')
