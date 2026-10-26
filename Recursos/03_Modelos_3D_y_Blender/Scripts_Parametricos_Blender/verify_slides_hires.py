import os
from PIL import Image

slides_dir = r'Recursos/08_Sitio_Web_Oficial/assets/slides_hires'
raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect the slides to find exact bounding boxes of the 3D renders
# Slide 02 to 32 are candidates for renders and architectural drawings
for i in range(1, 34):
    sf = f'slide_{i:02d}.png'
    sp = os.path.join(slides_dir, sf)
    if not os.path.exists(sp):
        continue
    im = Image.open(sp)
    w, h = im.size
    print(f'Slide {i:02d}: {w}x{h}')
