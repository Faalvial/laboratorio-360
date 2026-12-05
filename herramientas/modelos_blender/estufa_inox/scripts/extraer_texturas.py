"""Frente de la estufa de acero inoxidable (referencias/foto_02.jpg, 960x1280).
Uso: python estufa_inox/scripts/extraer_texturas.py  (imprime las posiciones u,v de las perillas)"""
import sys, os
from pathlib import Path
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_02.jpg")
Q = [(200, 307), (737, 333), (704, 963), (220, 993)]
W, H = 820, 1000
T.guardar(BASE / "texturas" / "frente.jpg", T.rectificar(foto, Q, W, H))
Mh = cv2.getPerspectiveTransform(np.float32(Q), np.float32([(0, 0), (W, 0), (W, H), (0, H)]))
for nombre, p in [("perilla_izq", (349, 403)), ("dial_der", (573, 407)), ("cerradura", (296, 755))]:
    u, v = cv2.perspectiveTransform(np.float32([[p]]), Mh)[0, 0]
    print(nombre, round(u / W, 3), round(v / H, 3))
