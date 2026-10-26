import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

def inspect_slide(filename):
    fp = os.path.join(raw_dir, filename)
    im = Image.open(fp)
    w, h = im.size
    print(f'=== {filename} ({w}x{h}) ===')
    # Let's sample 5 vertical slices across the width: 0-20%, 20-40%, 40-60%, 60-80%, 80-100%
    for i in range(5):
        box = (int(w * i / 5), 0, int(w * (i+1) / 5), h)
        sub = im.crop(box)
        stat = sub.resize((1, 1)).getpixel((0, 0))
        print(f'  Col {i+1} ({box[0]}-{box[2]}): {stat}')

for f in ['img_02_p02_2420x1361.jpeg', 'img_05_p05_2420x1361.jpeg', 'img_07_p07_2420x1361.jpeg', 'img_08_p08_2420x1361.jpeg', 'img_26_p24_2666x1499.jpeg', 'img_28_p26_2420x1361.jpeg']:
    inspect_slide(f)
