import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect where logos or text overlays appear on:
# Slide 2 (img_02), Slide 6 (img_06), Slide 12 (img_12), Slide 26 (img_28), Slide 27 (img_29), Slide 28 (img_30), Slide 31 (img_33), Slide 32 (img_34)
samples = [
    ("Slide 02", "img_02_p02_2420x1361.jpeg"),
    ("Slide 06", "img_06_p06_2666x1499.jpeg"),
    ("Slide 12", "img_12_p12_2420x1361.jpeg"),
    ("Slide 22", "img_23_p22_2934x1651.jpeg"),
    ("Slide 26", "img_28_p26_2420x1361.jpeg"),
    ("Slide 27", "img_29_p27_2420x1361.jpeg"),
    ("Slide 28", "img_30_p28_2420x1361.jpeg"),
    ("Slide 31", "img_33_p31_2666x1499.jpeg"),
    ("Slide 32", "img_34_p32_2666x1499.jpeg"),
]

for s, fname in samples:
    fp = os.path.join(raw_dir, fname)
    im = Image.open(fp)
    w, h = im.size
    print(f'=== {s}: {fname} ({w}x{h}) ===')
    # Let's check the corners for brightness / logos
    # Usually in the brochure, there is a logo or text box
    c_tl = im.crop((0, 0, int(w*0.1), int(h*0.1))).resize((1,1)).getpixel((0,0))
    c_tr = im.crop((int(w*0.9), 0, w, int(h*0.1))).resize((1,1)).getpixel((0,0))
    c_bl = im.crop((0, int(h*0.9), int(w*0.1), h)).resize((1,1)).getpixel((0,0))
    c_br = im.crop((int(w*0.9), int(h*0.9), w, h)).resize((1,1)).getpixel((0,0))
    print(f'  TL: {c_tl} | TR: {c_tr} | BL: {c_bl} | BR: {c_br}')
