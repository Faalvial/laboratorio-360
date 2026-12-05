"""Frente de la estufa/incubadora Fisher Scientific (referencias/foto_04.jpg, 960x1280).
Uso: python incubadora_fisher/scripts/extraer_texturas.py"""
import sys, os
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_04.jpg")
Q = [(110, 58), (888, 62), (843, 1187), (160, 1187)]
W, H = 700, 1024
img = T.rectificar(foto, Q, W, H)
Mh = cv2.getPerspectiveTransform(np.float32(Q), np.float32([(0, 0), (W, 0), (W, H), (0, H)]))
# la manija (geometría aparte) se borra de la textura con inpainting
pts = cv2.perspectiveTransform(np.float32([[(758, 475), (822, 475), (822, 680), (758, 680)]]), Mh)[0]
x0, y0 = pts.min(0).astype(int); x1, y1 = pts.max(0).astype(int)
mask = np.zeros(img.shape[:2], np.uint8); mask[y0 - 4:y1 + 4, x0 - 4:x1 + 4] = 255
img = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
T.guardar(BASE / "texturas" / "frente.jpg", img)
print("manija u", round(x0 / W, 3), round(x1 / W, 3), "v", round(y0 / H, 3), round(y1 / H, 3))
for nombre, p in [("tapa_abajo", (500, 1000)), ("riel_abajo_top", (500, 993)), ("riel_abajo_bot", (500, 1050)),
                  ("panel_top", (500, 1055)), ("tapa_arriba_bot", (500, 120))]:
    u, v = cv2.perspectiveTransform(np.float32([[p]]), Mh)[0, 0]
    print(nombre, round(v / H, 3))
print("gris sRGB", [round(c, 3) for c in T.color_medio(foto, 200, 850, 300, 950)])
