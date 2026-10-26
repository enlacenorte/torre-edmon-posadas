import os
import json
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect the files to define exact crop boxes for all render slides
# The slides with sidebars have either:
# 1) Sidebar on RIGHT (e.g. Slide 02, Slide 03, Slide 26):
#    Render is from x=0 to where sidebar begins (approx 65-75% width).
# 2) Sidebar on LEFT (e.g. Slide 05, Slide 07):
#    Render is from where sidebar ends to width (approx 25-30% to 100%).
# 3) Full bleed with top/bottom/corner margins:
#    Render covers entire slide except small margins.

# Let's write an inspection script to print width, height and examine sidebar boundaries
test_cases = [
    (2, "img_02_p02_2420x1361.jpeg"),
    (5, "img_05_p05_2420x1361.jpeg"),
    (6, "img_06_p06_2666x1499.jpeg"),
    (7, "img_07_p07_2420x1361.jpeg"),
    (8, "img_08_p08_2420x1361.jpeg"),
    (9, "img_09_p09_2420x1361.jpeg"),
    (10, "img_10_p10_2420x1361.jpeg"),
    (11, "img_11_p11_2666x1499.jpeg"),
    (12, "img_12_p12_2420x1361.jpeg"),
    (13, "img_13_p13_2420x1361.jpeg"),
    (14, "img_14_p14_2420x1361.jpeg"),
    (15, "img_15_p15_2420x1361.jpeg"),
    (16, "img_16_p16_2420x1361.jpeg"),
    (17, "img_17_p17_2420x1361.jpeg"),
    (18, "img_18_p18_2420x1361.jpeg"),
    (19, "img_19_p19_2420x1361.jpeg"),
    (23, "img_25_p23_2666x1499.jpeg"),
    (24, "img_26_p24_2666x1499.jpeg"),
    (25, "img_27_p25_2420x1361.jpeg"),
    (26, "img_28_p26_2420x1361.jpeg"),
    (27, "img_29_p27_2420x1361.jpeg"),
    (28, "img_30_p28_2420x1361.jpeg"),
    (29, "img_31_p29_2666x1499.jpeg"),
    (30, "img_32_p30_2666x1499.jpeg"),
    (31, "img_33_p31_2666x1499.jpeg"),
    (32, "img_34_p32_2666x1499.jpeg"),
]

for s_num, fname in test_cases:
    fp = os.path.join(raw_dir, fname)
    if os.path.exists(fp):
        im = Image.open(fp)
        w, h = im.size
        print(f'Slide {s_num:02d} | {fname:28} | {w}x{h}')
