import os
from PIL import Image

p = r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A'
names = ['Cocina.jfif', 'Habitacion.jfif', 'Hall acceso.jfif', 'Piscina.jfif', 'Living.png', 'gym.jfif', 'solarium1.png', 'gimnasio1.png', 'balcon.png', '444.jfif', 'ambiente.jfif']

for n in names:
    fp = os.path.join(p, n)
    im = Image.open(fp)
    w, h = im.size
    print(f'{n:20} | {w}x{h}')
