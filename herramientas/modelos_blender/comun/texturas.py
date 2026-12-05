"""Recortes de texturas desde fotos reales (OpenCV). Se usa desde <objeto>/scripts/extraer_texturas.py.

    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
    import texturas as T
"""
import cv2
import numpy as np


def leer(ruta):
    """Lee respetando la orientación EXIF (las fotos de WhatsApp vienen sin EXIF, pero por si acaso)."""
    img = cv2.imread(str(ruta), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(ruta)
    return img


def rectificar(img, esquinas, ancho, alto):
    """Cuadrilátero (TL, TR, BR, BL en píxeles) → rectángulo ancho x alto."""
    src = np.float32(esquinas)
    dst = np.float32([(0, 0), (ancho, 0), (ancho, alto), (0, alto)])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(img, M, (ancho, alto), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def desenrollar_cilindro(img, x_izq, x_der, y_arriba, y_abajo, ang_max_deg, ancho, alto,
                         y_arriba_der=None, y_abajo_der=None):
    """Desenrolla la parte visible de un cilindro vertical fotografiado de frente.
    x_izq/x_der: bordes de la silueta del cilindro; y_arriba/y_abajo: límites de la etiqueta
    en el centro (y opcionalmente en el borde, por la perspectiva). Devuelve la franja que
    cubre los ángulos [-ang_max, +ang_max] (0 = frente), lista para lamina_cilindrica()."""
    cx, R = (x_izq + x_der) / 2.0, (x_der - x_izq) / 2.0
    a = np.radians(np.linspace(-ang_max_deg, ang_max_deg, ancho))
    xs = cx + R * np.sin(a)
    # curvatura de los bordes superior/inferior: en el centro y0, en los bordes y0_borde
    ya_b = y_arriba if y_arriba_der is None else y_arriba_der
    yb_b = y_abajo if y_abajo_der is None else y_abajo_der
    c = np.cos(a)  # 1 en el centro, ~0 en el borde
    top = ya_b + (y_arriba - ya_b) * c
    bot = yb_b + (y_abajo - yb_b) * c
    t = np.linspace(0, 1, alto)[:, None]
    map_x = np.repeat(xs[None, :], alto, axis=0).astype(np.float32)
    map_y = (top[None, :] + (bot - top)[None, :] * t).astype(np.float32)
    return cv2.remap(img, map_x, map_y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def color_medio(img, x0, y0, x1, y1):
    """Color medio (sRGB 0..1, orden RGB) de una zona; útil para elegir colores de materiales."""
    b, g, r = img[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0) / 255.0
    return float(r), float(g), float(b)


def srgb_a_lineal(c):
    c = np.asarray(c, dtype=float)
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist())


def guardar(ruta, img, calidad=92):
    ruta = str(ruta)
    if ruta.lower().endswith((".jpg", ".jpeg")):
        cv2.imwrite(ruta, img, [cv2.IMWRITE_JPEG_QUALITY, calidad])
    else:
        cv2.imwrite(ruta, img)
    return ruta
