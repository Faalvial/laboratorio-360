"""Texturas del lavadero doble (referencias/foto_10.jpg, 1280x960).
Uso: python lavadero/scripts/extraer_texturas.py  (imprime la posición de las pozas en metros)"""
import sys, os
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_10.jpg")
out = BASE / "texturas"
W, D = 1.80, 0.65            # mesón (m)
PX = 800                     # px por metro en las texturas
# superficie del mesón: atrás-izq, atrás-der, frente-der, frente-izq
Q = [(213, 400), (1067, 400), (1260, 567), (53, 587)]
tw, th = int(W * PX), int(D * PX)
T.guardar(out / "meson_arriba.jpg", T.rectificar(foto, Q, tw, th))
Mh = cv2.getPerspectiveTransform(np.float32(Q), np.float32([(0, 0), (tw, 0), (tw, th), (0, th)]))
def a_metros(p):
    u, v = cv2.perspectiveTransform(np.float32([[p]]), Mh)[0, 0]
    return round(u / PX - W / 2, 3), round(D / 2 - v / PX, 3)   # x, y (y>0 = hacia el fondo)
for nombre, pts in [("poza_izq", [(247, 416), (547, 416), (544, 533), (213, 540)]),
                    ("poza_der", [(773, 413), (1067, 413), (1100, 531), (800, 533)]),
                    ("grifo_izq", [(427, 393)]), ("grifo_der", [(887, 393)])]:
    print(nombre, [a_metros(p) for p in pts])
T.guardar(out / "meson_canto.jpg", T.rectificar(foto, [(53, 587), (1260, 567), (1251, 627), (60, 651)], 1440, 80))
T.guardar(out / "pared.jpg", T.rectificar(foto, [(193, 173), (1096, 187), (1067, 400), (213, 400)], 1440, 400))
T.guardar(out / "pedestal.jpg", T.rectificar(foto, [(316, 651), (949, 651), (940, 747), (327, 753)], 1000, 160))
print("ok")

# quitar del mesón la botella y el vaso (son objetos sueltos, no parte del lavadero)
top = cv2.imread(str(out / "meson_arriba.jpg"))
h, w = top.shape[:2]
mask = np.zeros((h, w), np.uint8)
for x0, x1, y1 in [(0.40, 0.485, 0.47), (0.535, 0.62, 0.36)]:
    mask[0:int(y1 * h), int(x0 * w):int(x1 * w)] = 255
top = cv2.inpaint(top, mask, 9, cv2.INPAINT_TELEA)
T.guardar(out / "meson_arriba.jpg", top)
pared = cv2.imread(str(out / "pared.jpg"))
T.guardar(out / "dispensador.jpg", pared[14:250, 670:795])
print("crema sRGB", [round(c, 3) for c in T.color_medio(pared, 100, 60, 300, 250)],
      "banda", [round(c, 3) for c in T.color_medio(pared, 100, 320, 300, 380)])
