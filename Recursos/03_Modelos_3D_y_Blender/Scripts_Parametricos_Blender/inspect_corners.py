import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect the corner crops of Slide 06, 12, 26, 27, 28, 31
# We can save small thumbnails of the corners to analyze
test_slides = [
    ("Slide_06", "img_06_p06_2666x1499.jpeg"),
    ("Slide_12", "img_12_p12_2420x1361.jpeg"),
    ("Slide_26", "img_28_p26_2420x1361.jpeg"),
    ("Slide_27", "img_29_p27_2420x1361.jpeg"),
    ("Slide_28", "img_30_p28_2420x1361.jpeg"),
    ("Slide_31", "img_33_p31_2666x1499.jpeg"),
    ("Slide_32", "img_34_p32_2666x1499.jpeg"),
]

for s_name, fname in test_slides:
    im = Image.open(os.path.join(raw_dir, fname))
    w, h = im.size
    # let's check variance or min/max in corners
    # TL: (0, 0, 350, 200)
    # TR: (w-350, 0, w, 200)
    # BL: (0, h-200, 350, h)
    # BR: (w-350, h-200, w, h)
    print(f'=== {s_name} ({fname}) ===')
    for c_name, box in [('TL', (0, 0, 350, 200)), ('TR', (w-350, 0, w, 200)), ('BL', (0, h-200, 350, h)), ('BR', (w-350, h-200, w, h))]:
        sub = im.crop(box)
        stat = sub.resize((1, 1)).getpixel((0, 0))
        # check pixel range
        extrema = sub.getextrema()
        print(f'  {c_name}: avg={stat}, extrema={extrema}')
