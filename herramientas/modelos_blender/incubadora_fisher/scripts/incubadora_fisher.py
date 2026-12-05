"""Estufa / incubadora Fisher Scientific (Isotemp), rotulada "ESTUFA 2", estación Interior.

Referencia: referencias/foto_04.jpg (frente rectificado = textura, con la pintura desgastada real).
Medidas típicas del modelo: 62 × 60 × 94 cm. La manija es geometría (borrada de la textura).

Previa:   blender -b --factory-startup --python comun\previa.py -- incubadora_fisher\scripts\incubadora_fisher.py incubadora_fisher\renders\v1
Exportar: blender -b --factory-startup --python comun\exportar_glb.py -- incubadora_fisher\scripts\incubadora_fisher.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U

NOMBRE = "incubadora_fisher"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_04.jpg", recorte=(60, 20, 940, 1260), vista=(0, 6),
                  vistas_referencia="referencias/vistas_referencia.png")
HORNEAR = []

# v = fracción desde ARRIBA de la textura del frente
M = dict(ancho=0.62, alto=0.94, fondo=0.60, v_base=0.864, v_riel=0.809, v_tapa=0.047,
         manija=(0.846, 0.943, 0.337, 0.517))


def construir():
    col = U.coleccion("Incubadora")
    root = U.raiz("Incubadora", col)
    gris = U.material("Mat_Pintura_Gris", (0.50, 0.50, 0.47, 1), roughness=0.55)
    frente = U.material("Mat_Incubadora_Frente", roughness=0.55, imagen=os.path.join(TEX, "frente.jpg"))
    manija = U.material("Mat_Manija", (0.05, 0.06, 0.09, 1), roughness=0.4)
    W, H, D = M["ancho"], M["alto"], M["fondo"]
    zv = lambda v: H * (1 - v)
    zb = zv(M["v_base"])
    # zócalo con el panel de control (algo más angosto)
    U.caja("Base", (W - 0.03, D - 0.03, zb), (0, 0.0, zb / 2), gris, col, root, bevel_ancho=0.003)
    U.placa_foto("Frente_Base", -W / 2 + 0.015, W / 2 - 0.015, 0.0, zb, -(D - 0.03) / 2 - 0.0008, frente, col, root,
                 uv=(0.03, 0.97, 0.0, 1 - M["v_base"]))
    # gabinete
    U.caja("Gabinete", (W, D, H - zb), (0, 0, zb + (H - zb) / 2), gris, col, root, bevel_ancho=0.012, segmentos=3)
    U.placa_foto("Frente", -W / 2 + 0.006, W / 2 - 0.006, zb + 0.004, H - 0.004, -D / 2 - 0.0008, frente, col, root,
                 uv=(0.0, 1.0, 1 - M["v_base"], 1.0))
    # riel inferior y moldura superior redondeados (sobresalen del frente)
    r1 = (zv(M["v_riel"]) - zb) / 2
    U.cilindro("Riel", r1, W + 0.01, (0, -D / 2 + r1 * 0.4, zb + r1), gris, col, root, rot=(0, math.radians(90), 0),
               segmentos=24)
    r2 = (H - zv(M["v_tapa"])) / 2
    U.cilindro("Moldura", r2, W + 0.02, (0, -D / 2 + r2 * 0.5, H - r2), gris, col, root, rot=(0, math.radians(90), 0),
               segmentos=24)
    # manija vertical en C
    u0, u1, v0, v1 = M["manija"]
    x = -W / 2 + (u0 + u1) / 2 * W
    za, zc = zv(v0), zv(v1)
    yf = -D / 2
    U.tubo("Manija", [(x, yf, za - 0.005), (x, yf - 0.045, za - 0.012), (x, yf - 0.05, (za + zc) / 2),
                      (x, yf - 0.045, zc + 0.012), (x, yf, zc + 0.005)], 0.012, manija, col, root, resolucion=10)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
