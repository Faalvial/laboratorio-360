# Laboratorio 360° · PC4 de Computación Gráfica (UNI)

Recorrido virtual del Laboratorio de Química Analítica e Instrumental N.° 33-R de la Universidad Nacional de Ingeniería. Tiene siete estaciones en 360° unidas por flechas en el piso, fichas con modelos 3D de los equipos, fotos ampliables, un plano del laboratorio y pictogramas de peligro interactivos.

- **Página publicada:** <https://faalvial.github.io/laboratorio-360/>
- **Tecnología:** Three.js r180 (WebGL 2), GLSL, JavaScript sin compilación, HTML y CSS.

## Estructura

| Ruta | Contenido |
| --- | --- |
| `web/` | La página completa que se publica. Su [README](web/README.md) explica cada parte. |
| `.github/workflows/pages.yml` | Publica `web/` en GitHub Pages en cada `git push` a `main`. |

## Abrir el recorrido en la computadora

El recorrido necesita un servidor; no funciona abriendo `index.html` con doble clic. Desde la raíz del repositorio:

```powershell
py -m http.server 8000 --bind 127.0.0.1 --directory web
```

Luego abre <http://localhost:8000>. Si después de un cambio ves la versión anterior, recarga con Ctrl+Shift+R.

## Publicación

Cada `git push` a la rama `main` ejecuta el flujo **Publicar en GitHub Pages** (en el repositorio, **Settings → Pages → Source: GitHub Actions**). Al cambiar archivos de `web/src/` o `web/styles.css`, sube también el número `?v=` de `web/index.html` para que los navegadores descarguen la versión nueva.
