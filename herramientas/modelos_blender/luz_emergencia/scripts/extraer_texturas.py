"""Texturas de la luz de emergencia Opalux (referencias/foto_34.jpg, 960x1280).
Uso: python luz_emergencia/scripts/extraer_texturas.py"""
import sys, os
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_34.jpg")
out = BASE / "texturas"
# panel central (interruptores) y logo
T.guardar(out / "panel.jpg", T.rectificar(foto, [(363, 584), (536, 584), (536, 736), (363, 736)], 346, 304))
T.guardar(out / "logo.jpg", T.rectificar(foto, [(585, 611), (691, 611), (691, 652), (585, 652)], 256, 100))
# lente del faro izquierdo (recorte cuadrado; en el modelo va sobre un disco)
cx, cy, r = 293, 394, 92
T.guardar(out / "lente.jpg", cv2.resize(foto[cy - r:cy + r, cx - r:cx + r], (256, 256)))
print("blanco sRGB", [round(c, 3) for c in T.color_medio(foto, 250, 780, 330, 830)])
