"""Textura del frente del botiquín (referencias/foto_09.jpg, 960x1280).
Uso: python botiquin/scripts/extraer_texturas.py"""
import sys, os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_09.jpg")
# esquinas del frente (puerta + marco): TL, TR, BR, BL
frente = T.rectificar(foto, [(190, 236), (716, 244), (742, 992), (198, 1002)], 724, 1000)
T.guardar(BASE / "texturas" / "frente.jpg", frente)
print("gris sRGB", [round(c, 3) for c in T.color_medio(foto, 300, 760, 420, 860)])
