---
id: "MAN-ARQ-WEB-TORRE-EDMOND"
tipo: "Manual Tecnico de Arquitectura Web"
proyecto: "[[Dossier Web - Torre Edmond (Fideicomiso Costa Posadas)]]"
tags:
  - "#arquitectura-web"
  - "#frontend"
  - "#threejs"
  - "#web-audio-api"
  - "#css-moderno"
---

# 🛠️ Manual de Arquitectura y Tecnologías Web — Torre Edmond

> Documentacion tecnica profunda del sitio web interactivo de Torre Edmond para el Fideicomiso Inmobiliario Costa Posadas.

---

## 🏗️ 1. Estructura y Capas de la Aplicacion

El proyecto fue desarrollado bajo una arquitectura **Vanilla Modular de Alto Rendimiento (Zero-Bloat)** sin sobrecargas de frameworks pesados, garantizando tiempos de carga inferiores a 0.5 segundos:

```
📦 Proyecto Web Torre Edmond (D:\Proyecto sitio web edificio)
 ┣ 📄 index.html                # Single Page Application (SPA) comercial principal
 ┣ 📄 catalogo_assets.html      # Galeria y curaduria de imagenes/renders en tiempo real
 ┣ 📂 styles/
 ┃ ┗ 📄 main.css                # Sistema de diseño con Design Tokens y Variables CSS3
 ┣ 📂 js/
 ┃ ┣ 📄 app.js                  # Control de interactividad, DOM, modales y tipologias
 ┃ ┣ 📄 audio.js                # Motor de audio sintetizado con Web Audio API
 ┃ ┗ 📄 three-scene.js          # Escena 3D WebGL con particulas y efecto parallax
 ┣ 📂 assets/
 ┃ ┣ 📂 web_optimized/          # Slides y laminas en formato WebP de alto rendimiento
 ┃ ┣ 📂 pure_images/            # Renders extraidos y aislados en alta definicion
 ┃ ┗ 📂 reels/                  # Formatos verticales 9:16 para redes sociales
 ┣ 📂 scripts/                  # Pipeline en Python para procesamiento de activos y HTML
 ┗ 📂 docs/                     # Documentacion tecnica para Git y GitHub
```

---

## 🎨 2. Sistema de Diseño y Tokens CSS (`styles/main.css`)

El diseño implementa una estética de **Lujo Arquitectónico Moderno** con paleta de tonos oro, arena y grafito con soporte bimodal nativo (Modo Claro / Modo Oscuro):

- **Paleta Primaria**:
  - `Oro Champagne`: `#D4AF37` / `#C5A059`
  - `Negro Grafito Profundo`: `#0d0f12` (Modo Oscuro)
  - `Gris Perla / Hueso`: `#F8F9FA` (Modo Claro)
  - `Acentos de Superficie`: `rgba(255, 255, 255, 0.05)` con efecto *Glassmorphism* (Backdrop Blur).
- **Tipografías**:
  - `Cinzel` / `Playfair Display`: Títulos aristocráticos y jerarquía editorial.
  - `Outfit` / `Inter`: Textos de lectura rápida, especificaciones y métricas.

---

## 🌌 3. Motor 3D Three.js (`js/three-scene.js`)

- **Canvas WebGL Flotante**: Renderiza una nube de partículas estelares doradas que reaccionan sutilmente a la posición del cursor del usuario (*cursor-tracking parallax*).
- **Consumo de Memoria Optimizado**: Utiliza `BufferGeometry` con `PointsMaterial` para mantener 60 FPS estables sin drenar batería ni calentar dispositivos móviles.
- **Detección de Rendimiento**: Si el dispositivo no soporta WebGL o tiene aceleración reducida, se degrada elegantemente a un fondo con gradiente radial CSS.

---

## 🔊 4. Sintetizador Armónico Web Audio API (`js/audio.js`)

- **Sin Archivos MP3 Pesados**: El sonido de interacción se sintetiza en tiempo real mediante el oscilador del navegador.
- **Frecuencia Armónica**: Onda senoidal modulada en 520Hz con envolvente ADSR suave (Attack: 10ms, Decay: 80ms) que produce un sonido cálido y de lujo al cambiar de tipología o accionar botones.

---

## 📱 5. Selector Interactivo de Tipologías (`js/app.js`)

- Conmuta instantáneamente entre las unidades:
  1. **1 Dormitorio**: Para profesionales o inversión de renta temporaria.
  2. **2 Dormitorios**: Confort familiar con balcón y parrilla.
  3. **Monoambientes Premium**: Máxima rentabilidad y diseño compacto.
  4. **Pisos Exclusivos y Amenities**: Terraza panorámica, piscina, SUM y gimnasio.
---

## 📐 6. Visor Arquitectónico Panzoom Studio con Delimitación Estricta
- **Control de Bordes (Boundary Clamping)**: El plano nunca puede salirse del marco ni mostrar franjas negras.
- **Focal-Point Zooming**: El zoom con rueda o táctil amplía hacia el punto exacto donde apunta el cursor.
- **Botonera Flotante Glassmorphism**: `[+]`, `[-]`, `[Restablecer]` y `[Pantalla Completa]` con indicador de porcentaje de zoom en tiempo real.
- **Mesa de Trabajo Blueprint**: Fondo técnico con retícula milimétrica dorada de alta gama.
- **Configuración Vercel**: Proyecto configurado con el alias `edmondposadas`.
