"""Texturas del bidón de agua destilada desde la foto real (referencias/foto_20.jpg, 960x1280).

Uso:  python bidon_agua/scripts/extraer_texturas.py
"""
import sys, os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
import cv2
import numpy as np

BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_20.jpg")
out = BASE / "texturas"
out.mkdir(exist_ok=True)

# Etiqueta blanca "AGUA DESTILADA" (esquinas TL, TR, BR, BL en píxeles de la foto)
etiqueta = T.rectificar(foto, [(352, 708), (662, 698), (652, 856), (360, 866)], 1024, 512)
T.guardar(out / "etiqueta.jpg", etiqueta)

# Logo ovalado de arriba a la derecha, con transparencia fuera del óvalo
x0, y0, x1, y1 = 490, 640, 666, 726
logo = foto[y0:y1, x0:x1].copy()
logo = cv2.resize(logo, (512, round(512 * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_CUBIC)
h, w = logo.shape[:2]
alfa = np.zeros((h, w), np.uint8)
cv2.ellipse(alfa, (w // 2, h // 2), (w // 2 - 4, int(h * 0.40)), -7, 0, 360, 255, -1)
alfa = cv2.GaussianBlur(alfa, (5, 5), 0)
cv2.imwrite(str(out / "logo.png"), np.dstack([logo, alfa]))

for nombre, (a, b, c, d) in {"tapa": (300, 300, 340, 320), "plastico": (300, 520, 340, 560)}.items():
    rgb = T.color_medio(foto, a, b, c, d)
    print(nombre, "sRGB", [round(v, 3) for v in rgb], "lineal", [round(v, 3) for v in T.srgb_a_lineal(rgb)])
print("ok")
