import os
from PIL import Image

raw_dir = r'Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted'

# Let's map each slide to its raw file
slides = [
    ("Slide 01", "img_01_p01_2666x1499.jpeg", "Portada / Logo Torre Edmon"),
    ("Slide 02", "img_02_p02_2420x1361.jpeg", "Exterior / Torre completa sobre la barranca (Render diurno)"),
    ("Slide 03", "img_03_p03_2666x1499.jpeg", "Ubicación / Masterplan & mapa entorno"),
    ("Slide 04", "img_04_p04_2666x1499.jpeg", "Exterior / Torre en perspectiva ascendente desde costanera"),
    ("Slide 05", "img_05_p05_2420x1361.jpeg", "Exterior / Vista aérea de la torre y el río Paraná"),
    ("Slide 06", "img_06_p06_2666x1499.jpeg", "Exterior / Vista diurna de fachada frontal al río"),
    ("Slide 07", "img_07_p07_2420x1361.jpeg", "Exterior / Fachada de acceso sobre calle Beato Roque González"),
    ("Slide 08", "img_08_p08_2420x1361.jpeg", "Exterior / Balcones aterrazados mirando al río"),
    ("Slide 09", "img_09_p09_2420x1361.jpeg", "Exterior / Detalle arquitectónico de balcones y vidrio"),
    ("Slide 10", "img_10_p10_2420x1361.jpeg", "Exterior / Vista nocturna de fachada iluminada"),
    ("Slide 11", "img_11_p11_2666x1499.jpeg", "Acceso / Foyer y rampa de cocheras en Planta Baja"),
    ("Slide 12", "img_12_p12_2420x1361.jpeg", "Hall / Lobby principal de acceso en doble altura"),
    ("Slide 13", "img_13_p13_2420x1361.jpeg", "Hall / Detalle de recepción y marquesina"),
    ("Slide 14", "img_14_p14_2420x1361.jpeg", "Hall / Sala de estar del lobby con ventanales"),
    ("Slide 15", "img_15_p15_2420x1361.jpeg", "Exterior / Fachada posterior y lateral"),
    ("Slide 16", "img_16_p16_2420x1361.jpeg", "Exterior / Perspectiva peatonal sobre Roque González"),
    ("Slide 17", "img_17_p17_2420x1361.jpeg", "Hall / Ingreso peatonal ajardinado"),
    ("Slide 18", "img_18_p18_2420x1361.jpeg", "Exterior / Vista crepuscular de la torre"),
    ("Slide 19", "img_19_p19_2420x1361.jpeg", "Hall / Lobby nocturno iluminado"),
    ("Slide 20", "img_20_p20_2666x1499.jpeg", "Planta / Plano esquemático de nivel tipo"),
    ("Slide 21", "img_21_p21_2934x1651.jpeg", "Planta / Plano con cotas generales"),
    ("Slide 22", "img_23_p22_2934x1651.jpeg", "Planta / Planta tipo semipisos amoblada con cotas"),
    ("Slide 23", "img_25_p23_2666x1499.jpeg", "Interior / Estar-comedor y cocina abierta"),
    ("Slide 24", "img_26_p24_2666x1499.jpeg", "Interior / Cocina gourmet con isla"),
    ("Slide 25", "img_27_p25_2420x1361.jpeg", "Interior / Cocina vista desde el estar"),
    ("Slide 26", "img_28_p26_2420x1361.jpeg", "Interior / Gran Living comedor con vista frontal al río"),
    ("Slide 27", "img_29_p27_2420x1361.jpeg", "Interior / Balcón aterrazado con parrilla individual"),
    ("Slide 28", "img_30_p28_2420x1361.jpeg", "Interior / Master Suite dormitorio principal con ventanales"),
    ("Slide 29", "img_31_p29_2666x1499.jpeg", "Amenities / Gimnasio panorámico fitness center"),
    ("Slide 30", "img_32_p30_2666x1499.jpeg", "Amenities / Solárium y deck de madera en azotea"),
    ("Slide 31", "img_33_p31_2666x1499.jpeg", "Amenities / Piscina infinita en Rooftop con vista al Paraná"),
    ("Slide 32", "img_34_p32_2666x1499.jpeg", "Amenities / SUM Quincho climatizado con asador"),
    ("Slide 33", "img_35_p33_2666x1499.jpeg", "Cierre / Logo Inmobiliaria Río Paraná y contacto"),
]

for s, f, desc in slides:
    fp = os.path.join(raw_dir, f)
    if os.path.exists(fp):
        im = Image.open(fp)
        print(f'{s} | {f:28} | {im.size} | {desc}')
    else:
        print(f'{s} | {f:28} | NOT FOUND')
