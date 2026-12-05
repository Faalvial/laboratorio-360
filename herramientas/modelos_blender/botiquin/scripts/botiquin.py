"""Botiquín de pared (gabinete metálico gris con letrero de primeros auxilios), estación Campana.

Referencia: referencias/foto_09.jpg (frente casi ortogonal). El frente completo (marco, puerta,
bisagras, letrero) es la foto rectificada; la caja y la perilla son geometría.
Medidas estimadas por la proporción de la foto (ancho/alto = 0,72) y el tamaño típico.

Previa:   blender -b --factory-startup --python comun\previa.py -- botiquin\scripts\botiquin.py botiquin\renders\v1
Exportar: blender -b --factory-startup --python comun\exportar_glb.py -- botiquin\scripts\botiquin.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U

NOMBRE = "botiquin"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_09.jpg", recorte=(120, 160, 820, 1080), vista=(4, 4))
HORNEAR = []

M = dict(ancho=0.42, alto=0.58, fondo=0.14,
         perilla=(0.946, 0.496),   # posición en la foto rectificada (u desde la izq., v desde arriba)
         )


def construir():
    col = U.coleccion("Botiquin")
    root = U.raiz("Botiquin", col)
    gris = U.material("Mat_Gabinete_Gris", (0.36, 0.36, 0.31, 1), roughness=0.55)
    frente = U.material("Mat_Botiquin_Frente", roughness=0.5, imagen=os.path.join(TEX, "frente.jpg"))
    metal = U.material("Mat_Perilla", (0.5, 0.5, 0.5, 1), metallic=1.0, roughness=0.3)
    W, H, D = M["ancho"], M["alto"], M["fondo"]
    U.caja("Caja", (W, D, H), (0, 0, H / 2), gris, col, root, bevel_ancho=0.003)
    U.placa_foto("Frente", -W / 2 + 0.001, W / 2 - 0.001, 0.001, H - 0.001, -D / 2 - 0.0008, frente, col, root)
    u, v = M["perilla"]
    x, z = -W / 2 + u * W, H * (1 - v)
    U.cilindro("Perilla_Base", 0.006, 0.010, (x, -D / 2 - 0.005, z), metal, col, root, rot=(math.radians(90), 0, 0))
    U.revolucion("Perilla", [(0, 0), (0.011, 0), (0.0125, 0.005), (0.011, 0.012), (0, 0.013)], metal, col, root,
                 loc=(x, -D / 2 - 0.009, z), rot=(math.radians(90), 0, 0), segmentos=32)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
