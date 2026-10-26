import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect the files to see which ones have sidebars
# We check slide 02, 05, 07, 08, 09, 10, 12, 13, 14, 15, 16, 17, 18, 19, 24, 25, 26, 27, 28, 29, 30, 31, 32
# Let's see what layout each page has
# We can check the vertical edges: is there a black/dark sidebar on the left or right?
for p in range(1, 34):
    matching = [f for f in os.listdir(raw_dir) if f'p{p:02d}' in f and not '563x563' in f]
    if not matching: continue
    f = matching[0]
    im = Image.open(os.path.join(raw_dir, f))
    w, h = im.size
    
    # sample left column (0 to 15% width), center (15% to 85%), right column (85% to 100%)
    left = im.crop((0, 0, int(w * 0.15), h)).resize((1, 1)).getpixel((0,0))
    right = im.crop((int(w * 0.85), 0, w, h)).resize((1, 1)).getpixel((0,0))
    center = im.crop((int(w * 0.25), int(h * 0.25), int(w * 0.75), int(h * 0.75))).resize((1, 1)).getpixel((0,0))
    
    print(f'P{p:02d} | {f:28} | Left: {left} | Center: {center} | Right: {right}')
