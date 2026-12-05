"""Estufa de secado de acero inoxidable (Memmert antigua), estación Interior · esquina de equipos.

Referencias: referencias/foto_02.jpg (frente rectificado = textura) y vistas_referencia.png (lados y
espalda lisos). Medidas típicas de este modelo: 56 × 48 × 68 cm.

Previa:   blender -b --factory-startup --python comun\previa.py -- estufa_inox\scripts\estufa_inox.py estufa_inox\renders\v1
Exportar: blender -b --factory-startup --python comun\exportar_glb.py -- estufa_inox\scripts\estufa_inox.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U

NOMBRE = "estufa_inox"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_02.jpg", recorte=(130, 250, 800, 1050), vista=(-6, 10),
                  vistas_referencia="referencias/vistas_referencia.png")
HORNEAR = []

M = dict(ancho=0.56, alto=0.68, fondo=0.48, pata=0.012,
         perilla=(0.259, 0.121), dial=(0.68, 0.115), cerradura=(0.154, 0.631))


def construir():
    col = U.coleccion("EstufaInox")
    root = U.raiz("EstufaInox", col)
    acero = U.material("Mat_Acero_Inox", (0.62, 0.62, 0.60, 1), metallic=0.85, roughness=0.28)
    frente = U.material("Mat_Estufa_Frente", roughness=0.3, metallic=0.2, imagen=os.path.join(TEX, "frente.jpg"))
    negro = U.material("Mat_Perilla_Negra", (0.02, 0.02, 0.02, 1), roughness=0.4)
    verde = U.material("Mat_Dial_Verde", (0.06, 0.12, 0.05, 1), roughness=0.4)
    cromo = U.material("Mat_Cromo", (0.7, 0.7, 0.7, 1), metallic=1.0, roughness=0.2)
    W, H, D, p = M["ancho"], M["alto"], M["fondo"], M["pata"]
    U.caja("Cuerpo", (W, D, H - p), (0, 0, p + (H - p) / 2), acero, col, root, bevel_ancho=0.004)
    yf = -D / 2 - 0.0008
    U.placa_foto("Frente", -W / 2 + 0.002, W / 2 - 0.002, p + 0.002, H - 0.002, yf, frente, col, root)
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        U.cilindro(f"Pata_{i}", 0.014, p, (sx * (W / 2 - 0.05), sy * (D / 2 - 0.05), p / 2), negro, col, root,
                   segmentos=16)
    x90 = (math.radians(90), 0, 0)

    def pos(uv):
        u, v = uv
        return -W / 2 + u * W, p + (H - p) * (1 - v)
    x, z = pos(M["perilla"])
    U.cilindro("Perilla", 0.020, 0.018, (x, yf - 0.009, z), negro, col, root, rot=x90, bevel_ancho=0.002, segmentos=32)
    U.caja("Perilla_Aleta", (0.006, 0.006, 0.030), (x, yf - 0.020, z), negro, col, root, bevel_ancho=0.002)
    x, z = pos(M["dial"])
    U.revolucion("Dial", [(0.0, 0), (0.034, 0), (0.034, 0.008), (0.028, 0.010), (0.0, 0.010)], verde, col, root,
                 loc=(x, yf, z), rot=(math.radians(90), 0, 0), segmentos=48)
    U.caja("Dial_Aguja", (0.008, 0.010, 0.040), (x, yf - 0.014, z), negro, col, root, bevel_ancho=0.002)
    x, z = pos(M["cerradura"])
    U.cilindro("Cerradura", 0.008, 0.012, (x, yf - 0.006, z), cromo, col, root, rot=x90, segmentos=24)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
