import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect some sample images to check where logos or text overlays appear
sample_files = [
    "img_02_p02_2420x1361.jpeg",
    "img_06_p06_2666x1499.jpeg",
    "img_12_p12_2420x1361.jpeg",
    "img_26_p24_2666x1499.jpeg",
    "img_28_p26_2420x1361.jpeg",
    "img_29_p27_2420x1361.jpeg",
    "img_30_p28_2420x1361.jpeg",
    "img_33_p31_2666x1499.jpeg",
]

for sf in sample_files:
    fp = os.path.join(raw_dir, sf)
    im = Image.open(fp)
    w, h = im.size
    print(f'=== {sf} ({w}x{h}) ===')
    # Let's check the corners: top-left, top-right, bottom-left, bottom-right
    # and check bounding boxes or let's inspect crop data in assets_curados_edmon.json
