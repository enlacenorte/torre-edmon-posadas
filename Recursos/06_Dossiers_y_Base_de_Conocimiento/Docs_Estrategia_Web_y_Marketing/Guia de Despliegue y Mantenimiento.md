---
id: "GUIA-DESP-TORRE-EDMOND"
tipo: "Guia de Despliegue y Operaciones"
proyecto: "[[Dossier Web - Torre Edmond (Fideicomiso Costa Posadas)]]"
tags:
  - "#despliegue"
  - "#github-pages"
  - "#vercel"
  - "#ci-cd"
---

# 🚀 Guía de Despliegue y Mantenimiento — Torre Edmond

> Instrucciones de operación, integración continua (CI/CD) y actualización para el sitio web de Torre Edmond.

---

## 🌐 1. Despliegue en GitHub Pages

El proyecto incluye un pipeline automatizado de GitHub Actions configurado en `.github/workflows/deploy.yml`:

1. **Crear Repositorio en GitHub**:
   - Nombre recomendado: `torre-edmon-web` (Privado o Público).
2. **Vincular y Subir Código**:
   ```bash
   git remote add origin https://github.com/<TU_USUARIO>/torre-edmon-web.git
   git branch -M main
   git push -u origin main
   ```
3. **Activar GitHub Pages**:
   - Ir a `Settings` > `Pages`.
   - En *Source*, seleccionar **GitHub Actions**.
   - El sitio se publicará automáticamente en:
     `https://<TU_USUARIO>.github.io/torre-edmon-web/`

---

## ⚡ 2. Despliegue en Vercel (Recomendado para Repositorios Privados)

Vercel permite alojar sitios estáticos desde repositorios privados de GitHub de forma totalmente gratuita y ultrarrápida:

1. Ingresar a [vercel.com](https://vercel.com).
2. Conectar la cuenta de GitHub y hacer clic en **Import Repository**.
3. Seleccionar `torre-edmon-web`.
4. Dejar la configuración por defecto y pulsar **Deploy**.
5. Vercel asignará una URL instantánea tipo `https://torre-edmon-web.vercel.app` y actualizará el sitio con cada `git push`.

---

## 🔄 3. Mantenimiento y Actualización de Contenidos

- **Modificar Textos o Teléfonos**: Editar directamente `index.html` (los botones de WhatsApp apuntan al número comercial configurado).
- **Procesar Nuevas Imágenes**: Colocar imágenes de alta resolución en `assets/` y ejecutar:
  ```bash
  python scripts/prepare_assets.py
  ```
