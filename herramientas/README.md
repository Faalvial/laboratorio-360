# Herramientas de apoyo

Lo que se usó para preparar el material del recorrido. Nada de esta carpeta se publica en la página (`web/`).

| Carpeta | Qué hay |
|---|---|
| `app_captura/` | La app Android que guió la toma de fotos: captura de pantalla, un `session.json` de ejemplo y los archivos de código relacionados con la clase. |
| `modelos_blender/` | Los scripts de Python que generan en Blender los 11 modelos de `web/assets/modelos/`. |
| `drive/` | Capturas de la carpeta del grupo con el material original (ver abajo). |

## Material original (carpeta del grupo)

Las fotos originales no están en el repositorio. Se guardan en una carpeta compartida del grupo, que tiene esta estructura:

```
Imagenes_lab01_biologia/
├── centro_lab.zip
├── columna.zip
├── entrada_refrigeradora.zip
├── esquina_almacen.zip
├── esquina_campana.zip
├── esquina_estufa.zip
├── puerta_entrada_lab.zip
├── imagenes_individuales/
└── modelos3D/
```

**Los 7 `.zip`, uno por estación del recorrido.** Cada uno es lo que exporta la app al terminar una zona: las 38 fotos, el `session.json` con la orientación de cada foto y el proyecto de unión. De ellos salen las panorámicas de `web/assets/`.

![Carpeta principal: los 7 zip de las estaciones y dos subcarpetas](drive/01_carpeta_principal.png)

**`imagenes_individuales/`: fotos de detalle de los equipos.** Hay fotos de la refrigeradora, la estufa, el filtro de agua, la incubadora, el extintor, el lavaojos, el lavadero, el botiquín y otros. Sirvieron de referencia para medir y texturizar los modelos 3D.

![Fotos de detalle de los equipos del laboratorio](drive/02_imagenes_individuales.jpg)

**`modelos3D/`: la entrega de los modelos.** Contiene los 11 `.glb` con una miniatura `.png` de cada uno, una hoja resumen (`_resumen.png`) y el script que arma la entrega. Son los mismos archivos que usa la página en `web/assets/modelos/`.

![Modelos 3D exportados con sus miniaturas](drive/03_modelos3D.png)

### Por qué no se enlaza la carpeta

- **El repositorio es público.** Cualquiera que tenga el enlace podría descargar todo, y la carpeta quedaría expuesta indefinidamente.
- **Son fotos sin editar.** En las tomas originales aparecen personas que estaban en el laboratorio. En la página se usan las panorámicas ya procesadas, no estas fotos.
- **No hace falta para ver ni para ejecutar la página.** Todo lo que usa el recorrido (panorámicas, modelos y fotos de las fichas) ya está en `web/`. La carpeta original solo documenta de dónde salió.
- **Es material pesado e intermedio.** Son cientos de fotos en alta resolución que no aportan al código.

Si el profesor necesita revisar el material original, se le comparte la carpeta directamente.
