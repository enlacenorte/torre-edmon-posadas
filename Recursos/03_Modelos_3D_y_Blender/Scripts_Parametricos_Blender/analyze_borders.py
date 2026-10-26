import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect each image and check the outer 5% margin to detect borders/logos
files = sorted([f for f in os.listdir(raw_dir) if f.startswith('img_') and not '563x563' in f])

print(f'Analyzing {len(files)} slides...')

for f in files:
    im = Image.open(os.path.join(raw_dir, f))
    w, h = im.size
    
    # Check if there is a white or dark border around
    # Sample top, bottom, left, right strips
    top_strip = im.crop((0, 0, w, int(h * 0.05)))
    bottom_strip = im.crop((0, int(h * 0.95), w, h))
    left_strip = im.crop((0, 0, int(w * 0.05), h))
    right_strip = im.crop((int(w * 0.95), 0, w, h))
    
    # check colors
    def avg_color(img):
        stat = img.resize((1, 1)).getpixel((0, 0))
        return stat
    
    print(f'{f:30} | {w}x{h} | Top: {avg_color(top_strip)} | Bot: {avg_color(bottom_strip)}')
