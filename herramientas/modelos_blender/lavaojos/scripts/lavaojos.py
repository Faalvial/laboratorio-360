"""Ducha de emergencia con lavaojos, estación Campana.

Referencias: referencias/foto_07.jpg (equipo completo de frente), foto_21/22 (lavaojos y paleta PUSH),
foto_23 (brazo de la regadera y tirador) y vistas_referencia.png. La vista de referencia dibuja el brazo recto hacia un
lado; en la foto 23 el brazo sale del poste hacia el frente y sube un poco: manda la foto.
Medidas típicas: poste de 1 1/4" y 2,25 m, regadera Ø 25 cm a ~2,2 m, tazón Ø 28 cm a 0,95 m.
El frente (−Y) es el lado del usuario; la pared queda detrás (+Y).

Previa:   blender -b --factory-startup --python comun\\previa.py -- lavaojos\\scripts\\lavaojos.py lavaojos\\renders\\v1
Exportar: blender -b --factory-startup --python comun\\exportar_glb.py -- lavaojos\\scripts\\lavaojos.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U

NOMBRE = "lavaojos"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_07.jpg", recorte=(300, 120, 640, 1220), vista=(0, 4),
                  vistas_referencia="referencias/vistas_referencia.png")
HORNEAR = ["Mat_Poste_Franjas"]

M = dict(r_poste=0.0185, alto=2.25, franjas_z=(1.05, 2.12),
         regadera=dict(r=0.125, z=2.22, y=-0.55),
         tazon=dict(r=0.14, z=0.95, x=-0.15, y=-0.13, hondo=0.045),
         paleta=dict(x=0.085, z=0.93, dims=(0.10, 0.012, 0.11)),
         tirador_y=-0.30)


def construir():
    col = U.coleccion("Lavaojos")
    root = U.raiz("Lavaojos", col)
    acero = U.material("Mat_Acero", (0.62, 0.62, 0.62, 1), metallic=0.9, roughness=0.25)
    franjas = U.material_franjas("Mat_Poste_Franjas", (0.75, 0.52, 0.02, 1), (0.015, 0.015, 0.015, 1), 0.28,
                                 angulo=40, roughness=0.4)
    verde = U.material("Mat_Boquilla_Verde", (0.02, 0.55, 0.05, 1), roughness=0.35)
    amarillo = U.material("Mat_Amarillo", (0.80, 0.55, 0.01, 1), roughness=0.4)
    push = U.material("Mat_Paleta_PUSH", roughness=0.4, imagen=os.path.join(TEX, "paleta_push.jpg"))
    rp, H = M["r_poste"], M["alto"]
    # poste: acero abajo, franjas amarillas/negras arriba, base atornillada
    fz0, fz1 = M["franjas_z"]
    U.cilindro("Poste_Bajo", rp, fz0, (0, 0, fz0 / 2), acero, col, root, segmentos=24)
    U.cilindro("Poste_Franjas", rp + 0.0005, fz1 - fz0, (0, 0, (fz0 + fz1) / 2), franjas, col, root, segmentos=24)
    U.cilindro("Poste_Alto", rp, H - fz1, (0, 0, (fz1 + H) / 2), acero, col, root, segmentos=24)
    U.caja("Base", (0.15, 0.15, 0.008), (0, 0, 0.004), acero, col, root, bevel_ancho=0.003)
    U.cilindro("Base_Cuello", rp + 0.008, 0.05, (0, 0, 0.033), acero, col, root, segmentos=24)
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        U.cilindro(f"Perno_{i}", 0.007, 0.006, (sx * 0.055, sy * 0.055, 0.011), acero, col, root, segmentos=6)
    U.cilindro("Union", rp + 0.007, 0.04, (0, 0, 1.30), acero, col, root, segmentos=24)
    # brazo de la regadera: sale del poste hacia el frente subiendo un poco
    rg = M["regadera"]
    U.tubo("Brazo", [(0, 0, H - 0.04), (0, -0.02, H), (0, -0.12, H + 0.01), (0, rg["y"] + 0.03, rg["z"] + 0.06),
                     (0, rg["y"], rg["z"] + 0.05), (0, rg["y"], rg["z"] + 0.02)], 0.014, acero, col, root)
    r = rg["r"]
    U.revolucion("Regadera", [(0.02, 0.03), (0.03, 0.025), (r - 0.01, 0.006), (r, 0.0), (r, -0.025),
                              (r - 0.006, -0.025), (r - 0.006, -0.012), (0, -0.012)],
                 acero, col, root, loc=(0, rg["y"], rg["z"] - 0.01), segmentos=48, angulo_suave=30)
    # tirador: varilla que cuelga del brazo con asa triangular amarilla
    ty = M["tirador_y"]
    zt = H + 0.012 + (rg["z"] - H) * 0.4
    U.cilindro("Tirador_Varilla", 0.004, zt - 1.62, (0, ty, (zt + 1.62) / 2), acero, col, root, segmentos=8)
    U.tubo("Tirador_Asa", [(0, ty, 1.63), (-0.03, ty, 1.54), (0.03, ty, 1.54), (0, ty, 1.63)], 0.007, amarillo,
           col, root, orden=2)
    # lavaojos: tubo desde el poste que pasa bajo el tazón y sube al centro
    tz = M["tazon"]
    cx, cy, z = tz["x"], tz["y"], tz["z"]
    U.tubo("Lavaojos_Tubo", [(0, 0, z - 0.11), (cx * 0.4, cy * 0.4, z - 0.12), (cx, cy, z - 0.12),
                             (cx, cy, z - 0.07), (cx, cy, z - tz["hondo"])], 0.013, acero, col, root, orden=3)
    U.cilindro("Lavaojos_Abrazadera", rp + 0.009, 0.05, (0, 0, z - 0.11), acero, col, root, segmentos=24)
    rt, hd = tz["r"], tz["hondo"]
    U.revolucion("Tazon", [(0, -hd), (rt - 0.03, -hd), (rt - 0.006, -0.012), (rt, 0.0), (rt + 0.004, 0.003),
                           (rt + 0.004, 0.008), (rt - 0.002, 0.008), (rt - 0.007, -0.006), (rt - 0.034, -hd + 0.004),
                           (0, -hd + 0.004)],
                 acero, col, root, loc=(cx, cy, z), segmentos=48, angulo_suave=35)
    U.cilindro("Tazon_Desague", 0.02, 0.025, (cx, cy, z - hd + 0.015), acero, col, root, segmentos=16)
    # lazo de tubo con las dos boquillas verdes (orientado de izquierda a derecha)
    a = 0.085
    U.tubo("Boquillas_Lazo", [(cx, cy, z - hd + 0.02), (cx, cy, z - 0.012), (cx - 0.03, cy + 0.01, z - 0.005),
                              (cx - a, cy + 0.015, z + 0.0), (cx - a, cy + 0.0, z + 0.035)], 0.007, acero, col, root)
    U.tubo("Boquillas_Lazo2", [(cx, cy, z - 0.012), (cx + 0.03, cy + 0.01, z - 0.005), (cx + a, cy + 0.015, z),
                               (cx + a, cy + 0.0, z + 0.035)], 0.007, acero, col, root)
    for i, s in enumerate((-1, 1)):
        U.revolucion(f"Boquilla_{i}", [(0, 0), (0.012, 0), (0.016, 0.018), (0.024, 0.032), (0.022, 0.04),
                                       (0, 0.036)], verde, col, root, loc=(cx + s * a, cy, z + 0.03),
                     rot=(math.radians(-25), 0, 0), segmentos=24, angulo_suave=45)
    # paleta PUSH a la derecha del poste, con su varilla
    pl = M["paleta"]
    pw, pt, ph = pl["dims"]
    U.cilindro("Paleta_Eje", 0.006, pl["x"], (pl["x"] / 2, 0, pl["z"]), acero, col, root,
               rot=(0, math.radians(90), 0), segmentos=12)
    U.caja("Paleta", (pw, pt, ph), (pl["x"] + pw / 2 - 0.01, 0, pl["z"] - 0.01), amarillo, col, root,
           bevel_ancho=0.006)
    U.placa_foto("Paleta_Frente", pl["x"] - 0.004, pl["x"] + pw - 0.016, pl["z"] - 0.01 - ph / 2 + 0.006,
                 pl["z"] - 0.01 + ph / 2 - 0.006, -pt / 2 - 0.0008, push, col, root)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
