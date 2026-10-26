import os
import json
from PIL import Image, ImageFilter, ImageEnhance

# Directories
OUT_DIR = r"Recursos/04_Fotografia_Dron_y_Renders/Catalogo_Renders_Referencia_Folleto"
os.makedirs(OUT_DIR, exist_ok=True)
RAW_DIR = r"Recursos/08_Sitio_Web_Oficial/assets/raw_pure_extracted"
CLEAN_DIR = r"Recursos/04_Fotografia_Dron_y_Renders/Renders_Interiores_Unidad_A"
BRAND_DIR = r"Recursos/01_Identidad_y_Branding/Logos_Torre_Edmon"

def enhance_image(im, target_min_width=1920):
    """Enhance sharpness, contrast and resolution while preserving authenticity."""
    w, h = im.size
    
    # 1. Upscale if below target_min_width using high-quality Lanczos resampling
    if w < target_min_width:
        ratio = target_min_width / w
        new_w = target_min_width
        new_h = int(h * ratio)
        im = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # 2. Unsharp mask for crisp edges on architectural lines (balconies, mullions, railings)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=125, threshold=2))
    
    # 3. Enhance micro-contrast and color saturation slightly to remove flat JPEG look
    contrast = ImageEnhance.Contrast(im)
    im = contrast.enhance(1.06)
    
    color = ImageEnhance.Color(im)
    im = color.enhance(1.08)
    
    return im

# Definitions of all 30 catalog renders
# Format: (id, filename, category, title, description, source_type, source_file, crop_box)
# crop_box is (left, top, right, bottom) or None for full image

ITEMS = [
    # --- GRUPO A: EXTERIORES Y FACHADAS ---
    (
        1, "01_ref_fachada_general_barranca_costanera.png", "exterior",
        "Fachada General sobre Barranca y Costanera",
        "Vista ascendente diurna de la Torre Edmon emplazada sobre la barranca verde del Cerro Pelón y el paseo costero.",
        "clean", os.path.join(CLEAN_DIR, "444.jfif"), None
    ),
    (
        2, "02_ref_volumetria_aerea_torre_rio_parana.png", "exterior",
        "Volumetría Aérea de la Torre y Río Paraná",
        "Perspectiva aérea a vuelo de pájaro mostrando la implantación en Punta Gómez y el espejo de agua del Paraná.",
        "raw", os.path.join(RAW_DIR, "img_05_p05_2420x1361.jpeg"), (500, 35, 2380, 1325) # crop left dark sidebar
    ),
    (
        3, "03_ref_fachada_frontal_balcones_al_rio_diurno.png", "exterior",
        "Fachada Frontal Diurna de Balcones al Río",
        "Elevación frontal pura hacia el Noreste (47°) exhibiendo los 13 niveles de balcones continuos vidriados.",
        "raw", os.path.join(RAW_DIR, "img_06_p06_2666x1499.jpeg"), (65, 35, 2600, 1460)
    ),
    (
        4, "04_ref_fachada_acceso_calle_beato_roque_gonzalez.png", "exterior",
        "Fachada de Acceso sobre Calle Beato Roque González",
        "Perspectiva a nivel de calle mostrando el retiro de 10 m, el cantero ajardinado y el ingreso a cocheras.",
        "raw", os.path.join(RAW_DIR, "img_07_p07_2420x1361.jpeg"), (450, 35, 2380, 1325) # crop left sidebar
    ),
    (
        5, "05_ref_balcones_aterrazados_perspectiva_norte.png", "exterior",
        "Balcones Aterrazados en Perspectiva Norte",
        "Visual en escorzo de los voladizos continuos de 2,80 m y la baranda de cristal templado sin montantes.",
        "raw", os.path.join(RAW_DIR, "img_08_p08_2420x1361.jpeg"), (60, 35, 2050, 1325) # crop right sidebar
    ),
    (
        6, "06_ref_detalle_arquitectonico_balcones_y_carpinterias.png", "exterior",
        "Detalle Arquitectónico de Carpinterías y Cristal",
        "Primer plano constructivo del encuentro entre losas de hormigón, vidrio laminado y perfilería de aluminio negro.",
        "raw", os.path.join(RAW_DIR, "img_09_p09_2420x1361.jpeg"), (60, 35, 2050, 1325)
    ),
    (
        7, "07_ref_fachada_nocturna_torre_iluminada.png", "exterior",
        "Fachada Exterior Nocturna Iluminada",
        "Vista nocturna de la torre con iluminación lineal en cielorrasos de balcones y remate de azotea.",
        "raw", os.path.join(RAW_DIR, "img_10_p10_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        8, "08_ref_fachada_posterior_sur_parque_paraguayo.png", "exterior",
        "Fachada Posterior Sur hacia Parque Paraguayo",
        "Vista posterior de la torre con balcones de servicio técnicos y ventanales de master suites hacia el sur.",
        "raw", os.path.join(RAW_DIR, "img_15_p15_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        9, "09_ref_perspectiva_peatonal_roque_gonzalez.png", "exterior",
        "Perspectiva Peatonal desde Calle Roque González",
        "Escala humana de aproximación al edificio desde la vereda del Parque Paraguayo.",
        "raw", os.path.join(RAW_DIR, "img_16_p16_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        10, "10_ref_ingreso_peatonal_jardines_y_canteros.png", "exterior",
        "Ingreso Peatonal Ajardinado y Plazoleta",
        "Plazoleta de acceso peatonal preservando la arboleda nativa y el árbol histórico patrimonial.",
        "raw", os.path.join(RAW_DIR, "img_17_p17_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        11, "11_ref_fachada_crepuscular_golden_hour_costanera.png", "exterior",
        "Fachada Crepuscular Golden Hour",
        "La torre bañada por la luz rasante ámbar del atardecer con el río Paraná en tonos bronce.",
        "raw", os.path.join(RAW_DIR, "img_18_p18_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        12, "12_ref_torre_completa_eje_vertical_estudio.png", "exterior",
        "Torre Completa en Eje Vertical de Coronamiento",
        "Render vertical completo de la torre desde la cimentación en barranca hasta la piscina en el Rooftop.",
        "clean", os.path.join(BRAND_DIR, "Torre Edmon 1.jfif"), None
    ),

    # --- GRUPO B: ACCESOS Y LOBBY (PLANTA BAJA) ---
    (
        13, "13_ref_foyer_acceso_rampa_cocheras_pb.png", "amenities",
        "Foyer de Acceso y Rampa de Cocheras PB",
        "Espacio de transición semicubierto para vehículos y acceso peatonal a cocheras.",
        "raw", os.path.join(RAW_DIR, "img_11_p11_2666x1499.jpeg"), (65, 35, 2600, 1460)
    ),
    (
        14, "14_ref_lobby_hall_acceso_doble_altura.png", "amenities",
        "Lobby Principal en Doble Altura",
        "Hall monumental vidriado con doble altura, solados de porcelanato pulido y luz natural difusa.",
        "clean", os.path.join(CLEAN_DIR, "Hall acceso.jfif"), None
    ),
    (
        15, "15_ref_lobby_recepcion_marquesina_vidriada.png", "amenities",
        "Recepción del Lobby y Marquesina de Cristal",
        "Detalle del mostrador de conserjería, panel ranurado de madera y luminarias colgantes de diseño.",
        "raw", os.path.join(RAW_DIR, "img_13_p13_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        16, "16_ref_lobby_sala_de_estar_ventanales.png", "amenities",
        "Sala de Estar Lounge del Lobby",
        "Sector de espera amoblado con sillones contemporáneos y vista franca a los canteros ajardinados.",
        "raw", os.path.join(RAW_DIR, "img_14_p14_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        17, "17_ref_lobby_nocturno_iluminacion_calida.png", "amenities",
        "Lobby Hall en Vista Nocturna",
        "Efecto de iluminación escenográfica en el hall de entrada con acentos cálidos y jardín iluminado.",
        "raw", os.path.join(RAW_DIR, "img_19_p19_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),

    # --- GRUPO C: INTERIORES DE LA UNIDAD A ---
    (
        18, "18_ref_gran_living_comedor_vista_rio_parana.png", "interiores",
        "Gran Living Comedor con Vista Frontal al Río",
        "Frente social de 13,62 m con aberturas de piso a techo, boiserie de roble alistonado y vista infinita al Paraná.",
        "clean", os.path.join(CLEAN_DIR, "Living.png"), None
    ),
    (
        19, "19_ref_cocina_gourmet_isla_calacatta.png", "interiores",
        "Cocina Gourmet con Isla Calacatta",
        "Cocina abierta integrada con isla central de mármol blanco veteado, muebles de nogal y banquetas.",
        "clean", os.path.join(CLEAN_DIR, "Cocina.jfif"), None
    ),
    (
        20, "20_ref_estar_comedor_cocina_integrada_social.png", "interiores",
        "Área Social Integrada (Estar, Comedor y Cocina)",
        "Perspectiva continua que articula los 75 m² de superficie social fluida hacia el balcón.",
        "raw", os.path.join(RAW_DIR, "img_25_p23_2666x1499.jpeg"), (65, 35, 2600, 1460)
    ),
    (
        21, "21_ref_cocina_perspectiva_hacia_social_y_rio.png", "interiores",
        "Cocina en Perspectiva hacia el Comedor y Río",
        "Vista desde la zona de preparación de alimentos hacia los ventanales panorámicos y el comedor.",
        "raw", os.path.join(RAW_DIR, "img_27_p25_2420x1361.jpeg"), (60, 35, 2360, 1325)
    ),
    (
        22, "22_ref_balcon_aterrazado_parrilla_asador_inox.png", "interiores",
        "Balcón Aterrazado con Asador Individual Inox",
        "Superficie exterior de 33 m² con baranda de cristal templado, nicho de parrilla inox y mesada de granito.",
        "clean", os.path.join(CLEAN_DIR, "balcon.png"), None
    ),
    (
        23, "23_ref_master_suite_dormitorio_principal.png", "interiores",
        "Master Suite con Vistas al Río Paraná",
        "Dormitorio principal con ventanales apaisados, cabecero texturado, vestidor y baño en suite zonificado.",
        "clean", os.path.join(CLEAN_DIR, "Habitacion.jfif"), None
    ),
    (
        24, "24_ref_living_nocturno_iluminacion_intima.png", "interiores",
        "Área Social Nocturna con Iluminación Íntima",
        "Vista nocturna del living comedor con spots cálidos dimerizados y las luces de Encarnación en el fondo.",
        "clean", os.path.join(CLEAN_DIR, "ambiente.jfif"), None
    ),

    # --- GRUPO D: AMENITIES Y ROOFTOP (PISO 14) ---
    (
        25, "25_ref_gimnasio_fitness_center_panoramico.png", "amenities",
        "Gimnasio Fitness Center Panorámico",
        "Sala de entrenamiento con equipamiento cardiovascular y musculación con ventanales de 180° al río.",
        "clean", os.path.join(CLEAN_DIR, "gimnasio1.png"), None
    ),
    (
        26, "26_ref_solarium_deck_madera_rooftop.png", "amenities",
        "Solárium con Deck de Madera en Azotea",
        "Espacio de relax en el Piso 14 con reposeras de diseño y visuales directas al horizonte náutico.",
        "clean", os.path.join(CLEAN_DIR, "solarium1.png"), None
    ),
    (
        27, "27_ref_piscina_infinita_rooftop_vista_parana.png", "amenities",
        "Piscina Infinita en Rooftop sobre el Río",
        "Piscina panorámica con borde infinito en cota +151 m s.n.m., fundiéndose visualmente con las aguas del Paraná.",
        "clean", os.path.join(CLEAN_DIR, "Piscina.jfif"), None
    ),
    (
        28, "28_ref_sum_quincho_social_climatizado.png", "amenities",
        "SUM / Quincho Social Climatizado en Azotea",
        "Salón de usos múltiples con asador de gran capacidad, mesas familiares, barra y climatización central.",
        "raw", os.path.join(RAW_DIR, "img_34_p32_2666x1499.jpeg"), (65, 35, 2600, 1460)
    ),

    # --- GRUPO E: PLANIMETRÍA Y MASTERPLAN ---
    (
        29, "29_ref_planta_tipo_semipisos_amoblada_cotas.png", "plantas",
        "Planta Tipo Oficial de Semipisos con Cotas",
        "Plano arquitectónico de las Unidades A y B con distribución de recintos, cotas métricas y palieres privados.",
        "raw", os.path.join(RAW_DIR, "img_23_p22_2934x1651.jpeg"), (180, 100, 2750, 1550)
    ),
    (
        30, "30_ref_mapa_masterplan_ubicacion_costanera.png", "exterior",
        "Masterplan de Ubicación en Costanera de Posadas",
        "Mapa de implantación urbana situando la torre en la punta de Punta Gómez frente al puente y Encarnación.",
        "raw", os.path.join(RAW_DIR, "img_03_p03_2666x1499.jpeg"), (65, 35, 2050, 1460) # crop right sidebar
    )
]

processed_catalog = []

print(f"=== PROCESANDO Y MEJORANDO {len(ITEMS)} RENDERS DE REFERENCIA ===")

for item_id, out_name, category, title, description, src_type, src_path, crop_box in ITEMS:
    if not os.path.exists(src_path):
        print(f"[-] ERROR: Archivo fuente no encontrado: {src_path}")
        continue
    
    im = Image.open(src_path).convert("RGB")
    orig_w, orig_h = im.size
    
    # 1. Aplicar recorte si es necesario para eliminar logos y barras laterales
    if crop_box:
        im = im.crop(crop_box)
    
    # 2. Aplicar pipeline de mejora: nitidez, contraste, rango dinámico y resolución
    im_enhanced = enhance_image(im, target_min_width=2200)
    enh_w, enh_h = im_enhanced.size
    
    # 3. Guardar versión lossless PNG
    out_png_path = os.path.join(OUT_DIR, out_name)
    im_enhanced.save(out_png_path, "PNG", optimize=True)
    
    # 4. Guardar versión webp de alta fidelidad
    webp_name = out_name.replace(".png", ".webp")
    out_webp_path = os.path.join(OUT_DIR, webp_name)
    im_enhanced.save(out_webp_path, "WEBP", quality=95, method=6)
    
    size_kb = os.path.getsize(out_png_path) // 1024
    
    processed_catalog.append({
        "id": item_id,
        "filename": out_name,
        "webp_filename": webp_name,
        "png_path": out_png_path,
        "webp_path": out_webp_path,
        "category": category,
        "title": title,
        "description": description,
        "original_resolution": f"{orig_w}x{orig_h}",
        "enhanced_resolution": f"{enh_w}x{enh_h}",
        "size_kb": size_kb
    })
    
    print(f"[+] #{item_id:02d} | {category.upper():11} | {enh_w}x{enh_h} | {out_name}")

# Guardar catálogo JSON estructurado
json_out_path = os.path.join(OUT_DIR, "catalogo_renders_referencia.json")
with open(json_out_path, "w", encoding="utf-8") as f:
    json.dump({"total": len(processed_catalog), "renders": processed_catalog}, f, ensure_ascii=False, indent=2)

print(f"\nProceso completado con éxito. {len(processed_catalog)} renders procesados en: {OUT_DIR}")
