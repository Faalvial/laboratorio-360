"""Texturas del extintor desde la foto real (referencias/foto_05.jpg, 960x1280).

Uso:  python extintor/scripts/extraer_texturas.py
Coordenadas medidas a mano sobre la foto (píxeles).
"""
import sys, os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T

BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_05.jpg")
out = BASE / "texturas"
out.mkdir(exist_ok=True)

# Parte cilíndrica del cuerpo (con la etiqueta y el sticker de capacidad).
# Silueta: x 412..565. Desde el inicio del tramo recto (y≈480) hasta antes del fondo (y≈905).
ANG = 60  # grados a cada lado del frente (más allá se cuela la pared y la boquilla)
etiqueta = T.desenrollar_cilindro(foto, 412, 565, 480, 896, ANG, 1024, 1024,
                                  y_arriba_der=476, y_abajo_der=888)
# La boquilla negra tapa el borde izquierdo: rellenar los píxeles muy oscuros
# de las primeras columnas con inpainting (en el modelo la boquilla va delante igual).
import cv2, numpy as np
gris = cv2.cvtColor(etiqueta, cv2.COLOR_BGR2GRAY)
mascara = np.zeros_like(gris)
franja = slice(0, int(etiqueta.shape[1] * 0.16))
mascara[:, franja] = (gris[:, franja] < 70).astype(np.uint8) * 255
mascara = cv2.dilate(mascara, np.ones((9, 9), np.uint8))
etiqueta = cv2.inpaint(etiqueta, mascara, 9, cv2.INPAINT_TELEA)
T.guardar(out / "etiqueta_cuerpo.jpg", etiqueta)

# Color del cuerpo (rojo) tomado de una zona sin etiqueta, en sRGB y lineal
rojo = T.color_medio(foto, 470, 430, 500, 470)
print("rojo sRGB", [round(c, 3) for c in rojo], "lineal", [round(c, 3) for c in T.srgb_a_lineal(rojo)])
print("ok", etiqueta.shape, "ángulo ±", ANG)
