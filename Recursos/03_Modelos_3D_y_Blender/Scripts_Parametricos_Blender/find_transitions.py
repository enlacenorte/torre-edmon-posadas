import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

def find_sidebar_split(im):
    w, h = im.size
    # Check vertical column luminance / color profile at y = h//2
    # Sample along a horizontal line across the middle
    row = [im.getpixel((x, h // 2)) for x in range(w)]
    # Look for sharp transitions or uniform sidebar regions
    return row

for sf in ["img_02_p02_2420x1361.jpeg", "img_05_p05_2420x1361.jpeg", "img_07_p07_2420x1361.jpeg", "img_28_p26_2420x1361.jpeg"]:
    fp = os.path.join(raw_dir, sf)
    im = Image.open(fp)
    w, h = im.size
    print(f'=== {sf} ===')
    # Check if there is a sidebar on right or left
    # In slide 2: the right side is dark solid (26, 29, 19)
    # Let's find where the dark solid begins
    for x in range(w - 1, 0, -20):
        pix = im.getpixel((x, h // 2))
        if pix[0] > 60 or pix[1] > 60 or pix[2] > 60: # not dark sidebar
            print(f'  Right transition near x={x} (w={w})')
            break
    # In slide 5: the left side is dark solid
    for x in range(0, w, 20):
        pix = im.getpixel((x, h // 2))
        if pix[0] > 60 or pix[1] > 60 or pix[2] > 60: # not dark sidebar
            print(f'  Left transition near x={x} (w={w})')
            break
