import os
from PIL import Image

paths = [
    r'Recursos/01_Identidad_y_Branding/Logos_Torre_Edmon/Torre Edmon 1.jfif',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/Living.png',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/balcon.png',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/Cocina.jfif',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/Habitacion.jfif',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/Hall acceso.jfif',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/Piscina.jfif',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/solarium1.png',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/gimnasio1.png',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/444.jfif',
    r'Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A/ambiente.jfif',
]

for p in paths:
    if os.path.exists(p):
        im = Image.open(p)
        print(f'{os.path.basename(p):25} | {im.size} | {im.format} | {os.path.getsize(p)//1024} KB')
