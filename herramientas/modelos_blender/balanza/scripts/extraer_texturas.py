"""Recorta de la foto real las texturas de la etiqueta del panel y del plato.

Uso:  python scripts/extraer_texturas.py
Salida: texturas/etiqueta_panel.png y texturas/plato.png
Las coordenadas (en píxeles de foto_original.webp, 960x1280) se midieron a mano.
"""
from pathlib import Path
import cv2
import numpy as np

BASE = Path(__file__).resolve().parent.parent
foto = cv2.imread(str(BASE / "referencias" / "foto_original.webp"))
salida = BASE / "texturas"
salida.mkdir(exist_ok=True)

# --- Etiqueta del panel: esquinas TL, TR, BR, BL (borde exterior de la etiqueta)
esquinas = np.float32([(100, 822), (601, 830), (603, 1012), (88, 1005)])
W = 1024
H = round(W * 0.063 / 0.174)  # misma proporción que M["etiqueta"] en balanza_v2.py
destino = np.float32([(0, 0), (W, 0), (W, H), (0, H)])
M = cv2.getPerspectiveTransform(esquinas, destino)
etiqueta = cv2.warpPerspective(foto, M, (W, H), flags=cv2.INTER_CUBIC)
cv2.imwrite(str(salida / "etiqueta_panel.png"), etiqueta)

# --- Plato: elipse de la cara superior -> círculo
cx, cy, rx, ry = 377.5, 598.0, 172.0, 124.0
N = 1024
r = N / 2
A = np.float32([[rx / r, 0, cx - rx], [0, ry / r, cy - ry]])  # destino -> foto
plato = cv2.warpAffine(foto, A, (N, N), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
yy, xx = np.mgrid[0:N, 0:N]
fuera = (xx - r + 0.5) ** 2 + (yy - r + 0.5) ** 2 > (r * 0.97) ** 2
dentro = ~fuera
plato[fuera] = plato[dentro].mean(axis=0).astype(np.uint8)
cv2.imwrite(str(salida / "plato.png"), plato)

print("etiqueta", etiqueta.shape, "plato", plato.shape)
