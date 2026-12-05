"""Paleta PUSH del lavaojos (referencias/foto_21.jpg, 960x1280).
Uso: python lavaojos/scripts/extraer_texturas.py"""
import sys, os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
import texturas as T
BASE = Path(__file__).resolve().parent.parent
foto = T.leer(BASE / "referencias" / "foto_21.jpg")
T.guardar(BASE / "texturas" / "paleta_push.jpg", T.rectificar(foto, [(737, 589), (907, 707), (815, 872), (690, 770)], 300, 300))
print("ok")
