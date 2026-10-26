import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's inspect some of the slides
# On Slide 06 (img_06_p06_2666x1499.jpeg): where is the logo?
# On Slide 26 (img_28_p26_2420x1361.jpeg): where is the logo?
# On Slide 27 (img_29_p27_2420x1361.jpeg): where is the logo?
# On Slide 31 (img_33_p31_2666x1499.jpeg): where is the logo?

im26 = Image.open(os.path.join(raw_dir, 'img_28_p26_2420x1361.jpeg'))
w, h = im26.size
print('img_28_p26 size:', w, h)
# Let's check top-left, top-right, bottom-left, bottom-right
# In slide 26, is there a logo in the top-left or top-right?
top_left = im26.crop((0, 0, 400, 250))
top_right = im26.crop((w-400, 0, w, 250))
bot_left = im26.crop((0, h-250, 400, h))
bot_right = im26.crop((w-400, h-250, w, h))

print('Top-Left avg:', top_left.resize((1,1)).getpixel((0,0)))
print('Top-Right avg:', top_right.resize((1,1)).getpixel((0,0)))
print('Bot-Left avg:', bot_left.resize((1,1)).getpixel((0,0)))
print('Bot-Right avg:', bot_right.resize((1,1)).getpixel((0,0)))
