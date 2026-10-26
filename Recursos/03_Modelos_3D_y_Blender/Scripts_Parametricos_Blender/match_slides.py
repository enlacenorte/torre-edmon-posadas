import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's map each slide 1..33 to its raw file in raw_pure_extracted
slide_map = {}
for f in os.listdir(raw_dir):
    # e.g. img_01_p01_2666x1499.jpeg -> slide 1
    # img_21_p21_2934x1651.jpeg -> slide 21
    # img_22_p21_563x563.jpeg -> sub-image on slide 21
    if f.startswith('img_'):
        parts = f.split('_')
        if len(parts) >= 3 and parts[2].startswith('p'):
            try:
                page_num = int(parts[2][1:])
                if page_num not in slide_map or '563x563' not in f:
                    slide_map[page_num] = f
            except ValueError:
                pass

for p in sorted(slide_map.keys()):
    f = slide_map[p]
    im = Image.open(os.path.join(raw_dir, f))
    print(f'Slide {p:02d} -> {f:30} ({im.size[0]}x{im.size[1]})')
