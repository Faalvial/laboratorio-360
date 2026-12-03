# Laboratorio 360° · PC4 de Computación Gráfica (UNI)

Recorrido virtual del Laboratorio de Química Analítica e Instrumental N.° 33-R de la Universidad Nacional de Ingeniería. Tiene siete estaciones en 360° unidas por flechas en el piso, fichas con modelos 3D de los equipos, fotos ampliables, un plano del laboratorio y pictogramas de peligro interactivos.

- **Página publicada:** <https://faalvial.github.io/laboratorio-360/> (GitHub Pages, desde la carpeta `web`).
- **Tecnología:** Three.js r180 (WebGL 2), GLSL, JavaScript sin compilación, HTML y CSS.

## Estructura

| Ruta | Contenido |
| --- | --- |
| `web/` | El recorrido completo. Su [README](web/README.md) explica cada parte. |
| `panorama.py` | Une las fotos de una estación en una panorámica WebP (etapa previa). |
| `requirements.txt` | Dependencias de `panorama.py`. |
| `.github/workflows/pages.yml` | Publica `web/` en GitHub Pages. |

Las fotos originales, las panorámicas sin procesar y los respaldos no se suben al repositorio (ver `.gitignore`).

## Abrir el recorrido en la computadora

```powershell
cd web
py servidor.py
```

Luego abre <http://localhost:8000>. El recorrido necesita un servidor: no funciona abriendo `index.html` con doble clic.

## Publicación

Cada `git push` a la rama `main` ejecuta el flujo **Publicar en GitHub Pages**. La primera vez hay que activar Pages en el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**. La dirección queda como `https://<usuario>.github.io/<repositorio>/`.

## Preparación de panorámicas (`panorama.py`)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe panorama.py "fotos\puerta_entrada"
```

El argumento es la carpeta con las fotos de una estación, tomadas desde el mismo punto y con zonas en común. El resultado se guarda en `panoramas\<estación>.webp`. Las versiones finales de 4096 × 2048 y las de 8192 × 4096 (ampliadas con Real-ESRGAN) están en `web/assets/`.
