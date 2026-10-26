import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect each slide to see where logos are
# We can check the text or visual features
slides_info = []

for i in range(1, 34):
    matching = [f for f in os.listdir(raw_dir) if f'p{i:02d}' in f and f.endswith(('.jpeg', '.jpg', '.png'))]
    if not matching:
        matching = [f for f in os.listdir(raw_dir) if f'p{i}' in f and f.endswith(('.jpeg', '.jpg', '.png'))]
    
    if matching:
        for f in matching:
            fp = os.path.join(raw_dir, f)
            im = Image.open(fp)
            slides_info.append((i, f, im.size))

for p_num, f, sz in slides_info:
    print(f'Page {p_num:02d}: {f:30} -> {sz}')
