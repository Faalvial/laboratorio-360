# App de captura (herramienta de apoyo)

App Android (Kotlin + CameraX) hecha para tomar las fotos de cada zona del recorrido. No arma el recorrido: solo guía la toma y ordena las fotos.

<img src="captura_app.png" width="240" alt="La app en uso">

## Por qué se hizo

1. Primero se probó con un video y sus fotogramas: salían borrosos y sin orientación conocida.
2. Después, unas 60 fotos a mano por zona: quedaban huecos y repeticiones, y la exposición cambiaba.
3. Con la app (y una escoba como soporte, porque no había trípode) cada zona sale con 38 fotos desde el mismo punto.

## Qué hace

- Marca hacia dónde apuntar y dispara sola cuando el celular está alineado (±3°) y quieto 0,5 s.
- 38 posiciones: 16 en el horizonte, 10 a +45°, 10 a −45°, cénit y nadir.
- Fija la exposición, el balance de blancos y el enfoque para que todas las fotos tengan el mismo color.
- Cada zona sale en un `.zip` con las fotos, un `session.json` (orientación de cada foto, ver `ejemplo_session.json`) y un proyecto `.pto` para Hugin.

## Código relacionado con la clase

| Archivo | Qué hace | Clase |
|---|---|---|
| `codigo/Geometry.kt` | `directionOf(yaw, pitch)` calcula hacia dónde apuntar con la misma fórmula del vector *forward* de la cámara de clase. `CameraPose.fromRotationMatrix` toma los ejes derecha, arriba y adelante de las columnas de la matriz de rotación del sensor. | Semana 11, «Transformaciones y Cámara en Shaders 1»: `camera.py` y `Transformation.py` |
| `codigo/OrientationTracker.kt` | Lee el sensor de rotación del teléfono (giroscopio + acelerómetro) y entrega la matriz de rotación. | Semana 11 (matrices de rotación) |
| `codigo/CapturePattern.kt` | Define las filas de fotos (pitch y número de fotos por fila). | — |

El resto de la app (pantallas, cámara, guardado) no se incluye porque no forma parte del recorrido.
