"""Texturas del desecador: placa de porcelana perforada y gel de sílice (generadas; la foto
referencias/foto_03.jpg es muy pequeña para recortarlas). Colores medidos en la foto.
Uso: python desecador/scripts/extraer_texturas.py"""
import os
from pathlib import Path
import numpy as np, cv2
BASE = Path(__file__).resolve().parent.parent
out = BASE / "texturas"
rng = np.random.default_rng(3)
# placa blanca con agujeros en anillos concéntricos y agujero central
N = 512
img = np.full((N, N, 3), (232, 234, 234), np.uint8)
c = N / 2
cv2.circle(img, (int(c), int(c)), 26, (150, 155, 158), -1)
for k, (r, n) in enumerate([(70, 10), (115, 16), (160, 22), (205, 28)]):
    for i in range(n):
        a = 2 * np.pi * (i + 0.5 * (k % 2)) / n
        cv2.circle(img, (int(c + r * np.cos(a)), int(c + r * np.sin(a))), 7, (120, 125, 128), -1, cv2.LINE_AA)
ruido = rng.normal(0, 4, img.shape)
cv2.imwrite(str(out / "placa.jpg"), np.clip(img + ruido, 0, 255).astype(np.uint8))
# gel de sílice: granos rosados con manchas azules (BGR)
S = 512
base = np.zeros((S, S, 3), np.float32)
m = cv2.GaussianBlur(rng.random((S, S)).astype(np.float32), (0, 0), 40)
m = (m - m.min()) / (m.max() - m.min())
rosa, azul = np.array([175, 150, 215]), np.array([170, 70, 50])
base = rosa * (1 - m[..., None]) + azul * m[..., None]
granos = rng.normal(0, 22, (S, S, 1))
cv2.imwrite(str(out / "silice.jpg"), np.clip(base + granos, 0, 255).astype(np.uint8))
print("ok")
