import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect all 33 slides
for p in range(1, 34):
    matching = [f for f in os.listdir(raw_dir) if f'p{p:02d}' in f and not '563x563' in f]
    if not matching: continue
    f = matching[0]
    im = Image.open(os.path.join(raw_dir, f))
    w, h = im.size
    
    # Let's inspect the edges
    # Top 5%, Bottom 5%, Left 5%, Right 5%
    # Also check if there's a black/dark strip
    left_10pct = im.crop((0, 0, int(w*0.1), h)).resize((1, 1)).getpixel((0,0))
    right_10pct = im.crop((int(w*0.9), 0, w, h)).resize((1, 1)).getpixel((0,0))
    top_10pct = im.crop((0, 0, w, int(h*0.1))).resize((1, 1)).getpixel((0,0))
    bot_10pct = im.crop((0, int(h*0.9), w, h)).resize((1, 1)).getpixel((0,0))
    
    has_dark_left = (left_10pct[0] < 35 and left_10pct[1] < 35 and left_10pct[2] < 35)
    has_dark_right = (right_10pct[0] < 35 and right_10pct[1] < 35 and right_10pct[2] < 35)
    
    print(f'P{p:02d} | {f:28} | DarkL: {has_dark_left} | DarkR: {has_dark_right} | L:{left_10pct} R:{right_10pct}')
