import os
from PIL import Image

# Let's inspect these original files
p = r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A'
im_names = [
    ('Living.png', os.path.join(p, 'Living.png')),
    ('balcon.png', os.path.join(p, 'balcon.png')),
    ('Cocina.jfif', os.path.join(p, 'Cocina.jfif')),
    ('Habitacion.jfif', os.path.join(p, 'Habitacion.jfif')),
    ('Hall acceso.jfif', os.path.join(p, 'Hall acceso.jfif')),
    ('Piscina.jfif', os.path.join(p, 'Piscina.jfif')),
    ('solarium1.png', os.path.join(p, 'solarium1.png')),
    ('gimnasio1.png', os.path.join(p, 'gimnasio1.png')),
    ('444.jfif', os.path.join(p, '444.jfif')),
    ('Torre Edmon 1.jfif', r'Recursos/01_Identidad_y_Branding/Logos_Torre_Edmon/Torre Edmon 1.jfif'),
]

for label, fp in im_names:
    if os.path.exists(fp):
        im = Image.open(fp)
        w, h = im.size
        print(f'{label:22} | {w}x{h} | Size: {os.path.getsize(fp)//1024} KB')
    else:
        print(f'{label:22} | NOT FOUND')
