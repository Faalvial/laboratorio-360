# Laboratorio 360° · PC4 de Computación Gráfica (UNI)

Recorrido virtual del Laboratorio de Química Analítica e Instrumental N.° 33-R de la Universidad Nacional de Ingeniería. Tiene siete estaciones en 360° unidas por flechas en el piso, fichas con modelos 3D de los equipos, fotos ampliables, un plano del laboratorio y pictogramas de peligro interactivos.

- **Página publicada:** <https://faalvial.github.io/laboratorio-360/>
- **Tecnología:** Three.js r180 (WebGL 2), GLSL, JavaScript sin compilación, HTML y CSS.

El visor abre frente a la puerta. Arrastra la imagen para mirar y usa las flechas del piso para avanzar; cada flecha lleva el nombre de la estación a la que conduce. El selector de abajo a la derecha permite saltar a cualquier toma, y las teclas de dirección permiten mirar cuando el visor tiene el foco.

## Abrir el recorrido en la computadora

El recorrido necesita un servidor; no funciona abriendo `index.html` con doble clic. Desde la raíz del repositorio:

```powershell
py -m http.server 8000 --bind 127.0.0.1 --directory web
```

Luego abre <http://localhost:8000> y usa Ctrl+C en la terminal para detener el servidor. Si después de un cambio ves la versión anterior, recarga con Ctrl+Shift+R.

## Publicación

La carpeta `web/` es exactamente lo que se publica. Cada `git push` a la rama `main` ejecuta el flujo **Publicar en GitHub Pages** (`.github/workflows/pages.yml`; en el repositorio, **Settings → Pages → Source: GitHub Actions**). Al cambiar archivos de `web/src/` o `web/styles.css`, sube también el número `?v=` de `web/index.html` para que los navegadores descarguen la versión nueva.

## Interfaz

El diseño sigue el de los recorridos virtuales de museo, como el de [Huaca Pucllana](https://visitavirtual.cultura.pe/recorridos/MP/museo-pucllana/index.html):

- una bienvenida con una foto del laboratorio y una banda roja con el botón **Empezar**;
- la marca arriba a la izquierda, y arriba a la derecha los botones de ayuda, ocultar flechas y botones (el ojo), centrar la vista y pantalla completa;
- abajo a la derecha, la barra con el nombre de la estación actual, que despliega la lista de estaciones, y el botón del plano;
- el plano abajo a la izquierda.

Los colores están en las variables de `:root` en `web/styles.css` (`--rojo`, `--panel`, `--radio`). La foto de la bienvenida (`web/assets/portada.jpg`) es una vista recta sacada de la panorámica HD de la columna.

El visor usa WebGL 2 si está disponible. En su ausencia, el modo Canvas 2D (`web/src/software-view.js`) conserva los controles con una resolución reducida. Three.js 0.180.0 se incluye en `web/vendor/` con su licencia MIT.

## Cómo está construido

| Ruta | Función |
| --- | --- |
| `web/index.html` | La estructura de la página y el *import map* de los módulos. |
| `web/styles.css` | Todo el diseño de la interfaz. |
| `web/src/stations.js` | Los enlaces, las coordenadas de las flechas y el encuadre de cada estación. |
| `web/src/main.js` | La escena y la cámara de Three.js, los controles, la carga de texturas por demanda y la selección de flechas con raycasting. |
| `web/src/shaders/` | El mapeo equirectangular sobre la esfera interior y la mezcla de dos texturas durante la transición. |
| `web/assets/panoramas/` | Las siete panorámicas WebP de 4096 × 2048. |
| `web/assets/panoramas_8k/` | Las mismas en 8192 × 4096 (ver *Avance y nitidez*). |
| `web/assets/miniaturas/` | Las imágenes reducidas del selector de estaciones. |

Las flechas se proyectan desde puntos del piso visibles en cada foto. Con el ángulo de la imagen se construye un rayo desde la cámara y se intersecta con un plano horizontal virtual. Al seleccionar una flecha, el visor cambia ligeramente el campo visual y mezcla las imágenes en GLSL.

## Equipos y fotos

Cada estación muestra botones redondos sobre la panorámica. El botón rojo con un cubo abre la **ficha 3D** del equipo: el texto de `web/assets/modelos/objetos.json`, el modelo `.glb` que se puede girar y acercar, y sus fotos reales. El botón oscuro con una lupa abre una **foto** con acercamiento (rueda, doble clic, pellizco o los botones + y −) y, si hay varias, flechas para pasar de una a otra.

| Ruta | Función |
| --- | --- |
| `web/src/puntos.js` | La posición `[x, y]` de cada botón en la panorámica de 4096 × 2048 y los textos de las fotos. |
| `web/src/fichas.js` | La proyección de los botones, la ficha con el visor 3D, el visor de fotos y los pictogramas. |
| `web/assets/modelos/` | Los 11 modelos `.glb` y `objetos.json`. |
| `web/assets/fotos/` | Las fotos individuales con nombre descriptivo. |
| `web/vendor/addons/` | `GLTFLoader`, `OrbitControls` y `BufferGeometryUtils` de Three.js r180 (MIT). |

Para mover un botón, cambia su `pos` en `web/src/puntos.js`: x crece hacia la derecha de la panorámica y y hacia abajo.

Los equipos y carteles que se distinguen desde otras estaciones también tienen botón allí (por ejemplo, la ducha de emergencia desde el centro del laboratorio). Están en `A_DISTANCIA`, dentro del mismo archivo, como `[plantilla, x, y]`; abren la misma ficha o foto, y «Ver en su lugar» solo aparece en la estación propia del equipo.

## Avance y nitidez

Al tocar una flecha, la cámara gira hacia ella solo si está de costado y luego avanza: se acerca hacia el frente mientras aparece la siguiente estación. Al llegar se mira en el sentido del avance, que se calcula como la dirección opuesta a la flecha de regreso (`arrivalX` en `web/src/stations.js`). Por eso cada enlace necesita su flecha de vuelta en la otra estación.

El shader aplica una máscara de desenfoque (`SHARPEN` en `web/src/main.js`) para recuperar bordes, y la rueda no acerca más allá de 42° (`MIN_FOV`). El detalle real lo limita la resolución: 4096 px para 360° son unos 11 px por grado, y las fotos originales tienen unos 51. Por eso las siete estaciones tienen además una versión de 8192 × 4096, ampliada ×4 con Real-ESRGAN (`realesrgan-x4plus`) y reducida a 8192 px, con relleno circular para que no aparezca una unión. La lista `PANORAMAS_8K` de `web/src/stations.js` indica qué estaciones la usan. El visor las usa en computadoras cuya tarjeta gráfica admite texturas de 8192 px y conserva las de 4096 px en celulares.

## Funciones interactivas

| Función | Dónde está | Cómo se usa |
| --- | --- | --- |
| **Plano** | `web/src/minimapa.js` | Abajo a la izquierda; se muestra u oculta con el botón del marcador, junto al selector de estaciones. El cono rojo muestra hacia dónde se mira; tocar un punto lleva a esa estación. Las posiciones son esquemáticas (`POSICION`) y la orientación de cada panorámica (`ORIENTACION`) se midió con el muro de ventanas. En celulares empieza plegado. |
| **Ver en su lugar** | `web/src/en-su-lugar.js` | Botón dentro de la ficha 3D. Coloca el modelo en la panorámica con su tamaño real; se puede girar, volver transparente para compararlo con la foto o quitar. La posición sale de `LUGARES` en `web/src/puntos.js`. |
| **Controles de la ficha** | `web/src/fichas.js` | Girar automáticamente (se puede pausar) y centrar el modelo. Se gira arrastrando y se acerca con la rueda o pellizcando. |
| **Pictogramas de peligro** | `web/src/fichas.js` | El cartel de pictogramas de la esquina de la campana (también accesible desde otras estaciones) es interactivo: cada rombo explica qué indica, ejemplos y cómo actuar. |

Para ajustar dónde aparece un modelo con «Ver en su lugar», cambia su entrada en `LUGARES`: `base` es el píxel del borde inferior frontal del equipo, `altura` los metros sobre el piso donde se apoya y `suelo` la fila del piso debajo de un equipo colgado en la pared.
