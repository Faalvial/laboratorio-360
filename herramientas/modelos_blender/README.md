# Modelos 3D en Blender

Scripts de Python que generan los 11 modelos de `web/assets/modelos/` en Blender, sin abrir la interfaz.

## Cómo se hicieron

1. **Texturas desde la foto:** `<equipo>/scripts/extraer_texturas.py` endereza etiquetas y paneles de la foto real con OpenCV (`cv2.warpPerspective`, o desenrollando la parte cilíndrica en el extintor) y los guarda como imágenes.
2. **Un script por equipo** (`extintor.py`, `estufa_inox.py`…): las medidas van en un diccionario al inicio y las piezas se arman con `comun/utilidades.py`:
   - `caja`, `cilindro`, `tubo`;
   - `revolucion`: hace girar un perfil (radio, altura) alrededor del eje Z. Cada anillo de vértices se une con el siguiente como un *triangle strip*, y las tapas cierran como un *triangle fan*.
3. **Previas rápidas:** `comun/previa.py` saca 6 vistas con EEVEE en segundos y `comun/hoja.py` las junta con la foto real para comparar.
4. **Exportación:** `comun/exportar_glb.py` guarda el modelo como `.glb` para la página.

La balanza fue el primer modelo y tiene sus propios scripts (`balanza/scripts/`).

## Uso

Desde esta carpeta, con Blender 5.x en el PATH:

```powershell
blender -b --factory-startup --python comun\previa.py -- extintor\scripts\extintor.py extintor\renders\v1
blender -b --factory-startup --python comun\exportar_glb.py -- extintor\scripts\extintor.py
```

Las fotos de referencia de cada equipo (`<equipo>/referencias/`) no están en el repositorio: están en la carpeta del grupo (`imagenes_individuales/`, ver [`../README.md`](../README.md)).

## Relación con la clase

| Tema | Dónde se usa |
|---|---|
| Semana 10, «Polygon TriangleFan y Strip» | `revolucion()` y `cilindro()` en `comun/utilidades.py` |
| Semana 10, `LeerMalla.py` (`teapot.obj`) | Las mallas son vértices y caras; se exportan como `.glb` |
| Semana 2, `warpPerspective` | `extraer_texturas.py` |
