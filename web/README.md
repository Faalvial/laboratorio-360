# Laboratorio 360° · PC4 de Computación Gráfica

El visor reúne siete estaciones del laboratorio de la UNI y abre frente a la puerta. Arrastra la imagen para mirar y usa las flechas del piso para avanzar. Cada flecha lleva el nombre de la estación a la que conduce. El selector de abajo a la derecha permite saltar a cualquier toma. Las teclas de dirección permiten mirar cuando el visor tiene el foco.

## Interfaz

El diseño sigue el de los recorridos virtuales de museo, como el de Huaca Pucllana:

- una bienvenida con una foto del laboratorio y una banda roja con el botón **Empezar**;
- la marca arriba a la izquierda, y arriba a la derecha los botones de ayuda, ocultar flechas y botones (el ojo), centrar la vista y pantalla completa;
- abajo a la derecha, la barra con el nombre de la estación actual, que despliega la lista de estaciones, y el botón del plano;
- el plano abajo a la izquierda.

Los colores están en las variables de `:root` en `styles.css` (`--rojo`, `--panel`, `--radio`). La foto de la bienvenida (`assets/portada.jpg`) es una vista recta sacada de la panorámica HD de la columna.

## Abrir el recorrido en Windows

1. Extrae el ZIP dentro de la carpeta `PC4`. El archivo `index.html` debe quedar en `PC4/web/`.
2. Desde la terminal de PyCharm, ejecuta desde la raíz de `PC4`.

   ```powershell
   cd web
   py servidor.py
   ```

3. Abre [http://localhost:8000](http://localhost:8000). Usa Ctrl+C en la terminal para detener el servidor.

El visor usa WebGL 2 si está disponible. En su ausencia, el modo Canvas 2D conserva los controles y usa una resolución de pantalla reducida. Three.js 0.180.0 se incluye en `vendor/` con su licencia MIT. Los recursos se sirven desde la propia carpeta. `servidor.py` sirve los archivos con `Cache-Control: no-cache`, para que el navegador no mezcle código viejo con el nuevo, y `panorama.py` corresponde al procesamiento previo de los lotes.

## Cómo está construido

| Ruta | Función |
| --- | --- |
| `assets/panoramas/` | Las siete texturas WebP finales de 4096 × 2048. |
| `assets/miniaturas/` | Las imágenes reducidas que usa el selector de estaciones. |
| `src/stations.js` | Los enlaces, las coordenadas de las flechas y el encuadre de cada estación. |
| `src/main.js` | La escena y la cámara de Three.js, los controles, la carga de texturas por demanda y la selección de flechas con raycasting. |
| `src/shaders/` | El mapeo equirectangular sobre la esfera interior y la mezcla de dos texturas durante la transición. |

Las flechas se proyectan desde puntos del piso visibles en cada foto. Con el ángulo de la imagen se construye un rayo desde la cámara y se intersecta con un plano horizontal virtual. Al seleccionar una flecha, el visor cambia ligeramente el campo visual y mezcla las imágenes en GLSL.

## Equipos y fotos

Cada estación muestra botones redondos sobre la panorámica. El borde dorado con un cubo abre la **ficha 3D** del equipo: el texto de `assets/modelos/objetos.json`, el modelo `.glb` que se puede girar y acercar, y sus fotos reales. El borde verde con una lupa abre una **foto singular** con acercamiento (rueda, doble clic, pellizco o los botones + y −) y, si hay varias, flechas para pasar de una a otra.

| Ruta | Función |
| --- | --- |
| `src/puntos.js` | La posición `[x, y]` de cada botón en la panorámica de 4096 × 2048 y los textos de las fotos. |
| `src/fichas.js` | La proyección de los botones, la ficha con el visor 3D y el visor de fotos. |
| `assets/modelos/` | Los 11 modelos `.glb` y `objetos.json`. |
| `assets/fotos/` | Las fotos individuales con nombre descriptivo. |
| `vendor/addons/` | `GLTFLoader`, `OrbitControls` y `BufferGeometryUtils` de Three.js r180 (MIT), cargados con el *import map* de `index.html`. |

Para mover un botón, cambia su `pos` en `src/puntos.js`: x crece hacia la derecha de la panorámica y y hacia abajo.

Los equipos y carteles que se distinguen desde otras estaciones también tienen botón allí (por ejemplo, la ducha de emergencia desde el centro del laboratorio). Están en `A_DISTANCIA`, dentro del mismo archivo, como `[plantilla, x, y]`; abren la misma ficha o foto, y «Ver en su lugar» solo aparece en la estación propia del equipo.

## Avance y nitidez

Al tocar una flecha, la cámara gira hacia ella solo si está de costado y luego avanza: se acerca hacia el frente mientras aparece la siguiente estación. Al llegar se mira en el sentido del avance, que se calcula como la dirección opuesta a la flecha de regreso (`arrivalX` en `src/stations.js`). Por eso cada enlace necesita su flecha de vuelta en la otra estación.

El shader aplica una máscara de desenfoque (`SHARPEN` en `src/main.js`) para recuperar bordes, y la rueda no acerca más allá de 42° (`MIN_FOV`). El detalle real lo limita la resolución: 4096 px para 360° son unos 11 px por grado, y las fotos originales tienen unos 51. Por eso las siete estaciones tienen además una versión de 8192 × 4096 en `assets/panoramas_8k/`, ampliada ×4 con Real-ESRGAN (`realesrgan-x4plus`) y reducida a 8192 px, con relleno circular para que no aparezca una unión. La lista `PANORAMAS_8K` de `src/stations.js` indica qué estaciones la usan. El visor las usa en computadoras cuya tarjeta gráfica admite texturas de 8192 px y conserva las de 4096 px en celulares.

La referencia de navegación es el [recorrido de Huaca Pucllana](https://visitavirtual.cultura.pe/recorridos/MP/museo-pucllana/index.html). Las carpetas locales del profesor `WebXR-demo2-main` y `Comp-Grafica-UNI-main` deben revisarse desde el equipo que las contiene para identificar los componentes que se pueden reutilizar en la PC4.

## Funciones interactivas

| Función | Dónde está | Cómo se usa |
| --- | --- | --- |
| **Plano** | `src/minimapa.js` | Abajo a la izquierda; se muestra u oculta con el botón del marcador, junto al selector de estaciones. El cono rojo muestra hacia dónde se mira; tocar un punto lleva a esa estación. Las posiciones son esquemáticas (`POSICION`) y la orientación de cada panorámica (`ORIENTACION`) se midió con el muro de ventanas. En celulares empieza plegado. |
| **Ver en su lugar** | `src/en-su-lugar.js` | Botón dentro de la ficha 3D. Coloca el modelo en la panorámica con su tamaño real; se puede girar, volver transparente para compararlo con la foto o quitar. La posición sale de `LUGARES` en `src/puntos.js`. |
| **Controles de la ficha** | `src/fichas.js` | Girar automáticamente (se puede pausar) y centrar el modelo. Se gira arrastrando y se acerca con la rueda o pellizcando. |
| **Pictogramas de peligro** | `src/fichas.js` | En la esquina de la campana, el cartel de pictogramas es interactivo: cada rombo explica qué indica, ejemplos y cómo actuar. |

Para ajustar dónde aparece un modelo con «Ver en su lugar», cambia su entrada en `LUGARES`: `base` es el píxel del borde inferior frontal del equipo, `altura` los metros sobre el piso donde se apoya y `suelo` la fila del piso debajo de un equipo colgado en la pared.
