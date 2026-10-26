import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect each image
files = sorted([f for f in os.listdir(raw_dir) if f.startswith('img_')])

print(f'Total raw images to analyze: {len(files)}')

for i, f in enumerate(files):
    im = Image.open(os.path.join(raw_dir, f))
    w, h = im.size
    # let's crop the 4 corners: top-left (0,0, 300, 150), top-right (w-300, 0, w, 150),
    # bottom-left (0, h-150, 300, h), bottom-right (w-300, h-150, w, h)
    # Check bounding box variance
    print(f'[{i+1:02d}] {f:30} -> {w}x{h}')
