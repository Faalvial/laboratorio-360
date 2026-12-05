"""Refrigeradora side-by-side abierta con reactivos, estación Entrada · Refrigeradores.

Referencias: referencias/foto_38.jpg (interior de frente), foto_39 (puertas abiertas) y foto_00.
Todo es geometría: congelador a la izquierda con cubetas de hielo celestes, refrigerador a la
derecha con repisas de vidrio, frascos ámbar y blancos (tapas rojas) y una caja de tecnopor arriba;
las dos puertas abiertas con sus bandejas. Medidas típicas: 90 × 72 × 176 cm.

Previa:   blender -b --factory-startup --python comun\\previa.py -- refrigeradora\\scripts\\refrigeradora.py refrigeradora\\renders\\v1
Exportar: blender -b --factory-startup --python comun\\exportar_glb.py -- refrigeradora\\scripts\\refrigeradora.py
"""
import sys, os, math, random
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U
import bpy

NOMBRE = "refrigeradora"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_39.jpg", recorte=(40, 120, 860, 1240), vista=(-8, 8))
HORNEAR = []

M = dict(ancho=0.90, alto=1.76, fondo=0.64, pared=0.04, zocalo=0.12, divisor=0.035,
         puerta=dict(grosor=0.065, izq=0.43, der=0.47, ang_izq=-105, ang_der=100),
         repisas_cong=(0.52, 0.86, 1.20), repisas_ref=(0.46, 0.86, 1.22, 1.42))


def construir():
    random.seed(7)
    col = U.coleccion("Refrigeradora")
    root = U.raiz("Refrigeradora", col)
    blanco = U.material("Mat_Blanco_Exterior", (0.78, 0.78, 0.75, 1), roughness=0.35)
    interior = U.material("Mat_Interior", (0.70, 0.68, 0.60, 1), roughness=0.5)
    vidrio = U.material("Mat_Repisa_Vidrio", (0.75, 0.85, 0.85, 1), roughness=0.05, alpha=0.35)
    bandeja = U.material("Mat_Bandeja", (0.85, 0.88, 0.9, 1), roughness=0.1, alpha=0.4)
    celeste = U.material("Mat_Cubeta_Celeste", (0.15, 0.55, 0.85, 1), roughness=0.3)
    gris = U.material("Mat_Rejilla", (0.25, 0.25, 0.25, 1), roughness=0.6)
    luz = U.material("Mat_Luz", (1, 1, 1, 1), emision=(1, 0.97, 0.9, 1), fuerza=3.0)
    tecnopor = U.material("Mat_Tecnopor", (0.85, 0.84, 0.80, 1), roughness=0.9)
    ambar = U.material("Mat_Frasco_Ambar", (0.25, 0.08, 0.01, 1), roughness=0.15)
    plast = U.material("Mat_Frasco_Blanco", (0.82, 0.82, 0.80, 1), roughness=0.4)
    rojo = U.material("Mat_Tapa_Roja", (0.6, 0.02, 0.02, 1), roughness=0.4)
    negro = U.material("Mat_Tapa_Negra", (0.02, 0.02, 0.02, 1), roughness=0.4)
    azul = U.material("Mat_Tapa_Azul", (0.02, 0.1, 0.5, 1), roughness=0.4)
    W, H, D, t = M["ancho"], M["alto"], M["fondo"], M["pared"]
    z0 = M["zocalo"]
    # carcasa abierta por delante: paredes, techo, piso interior, fondo y divisor
    U.caja("Lado_Izq", (t, D, H), (-W / 2 + t / 2, 0, H / 2), blanco, col, root)
    U.caja("Lado_Der", (t, D, H), (W / 2 - t / 2, 0, H / 2), blanco, col, root)
    U.caja("Techo", (W, D, t), (0, 0, H - t / 2), blanco, col, root)
    U.caja("Zocalo", (W, D, z0), (0, 0, z0 / 2), blanco, col, root)
    U.caja("Rejilla", (W - 0.1, 0.004, 0.06), (0, -D / 2 - 0.001, 0.05), gris, col, root)
    U.caja("Fondo", (W, t, H), (0, D / 2 - t / 2, H / 2), blanco, col, root)
    U.caja("Divisor", (M["divisor"], D - t, H - z0 - t), (-0.02, -t / 2, z0 + (H - z0 - t) / 2), interior, col, root)
    # forro interior (más cálido) para que se lea el hueco
    ix0, ix1 = -W / 2 + t, W / 2 - t
    U.caja("Forro_Fondo", (ix1 - ix0, 0.003, H - z0 - t), (0, D / 2 - t - 0.0015, z0 + (H - z0 - t) / 2), interior,
           col, root)
    xc0, xc1 = ix0, -0.02 - M["divisor"] / 2     # congelador
    xr0, xr1 = -0.02 + M["divisor"] / 2, ix1     # refrigerador
    prof = D - t - 0.02
    yc = -t / 2
    for i, z in enumerate(M["repisas_cong"]):
        U.caja(f"Repisa_Cong_{i}", (xc1 - xc0, prof, 0.008), ((xc0 + xc1) / 2, yc, z), vidrio, col, root)
        # cubetas celestes
        for k in range(2):
            U.caja(f"Cubeta_{i}_{k}", (0.12, 0.26, 0.05), (xc0 + 0.08 + k * 0.15, yc - 0.05, z + 0.03), celeste, col,
                   root, bevel_ancho=0.006)
    U.caja("Cajon_Cong", (xc1 - xc0 - 0.02, prof - 0.05, 0.25), ((xc0 + xc1) / 2, yc, z0 + 0.13), bandeja, col, root,
           bevel_ancho=0.01)
    for i, z in enumerate(M["repisas_ref"]):
        U.caja(f"Repisa_Ref_{i}", (xr1 - xr0, prof, 0.008), ((xr0 + xr1) / 2, yc, z), vidrio, col, root)
    U.caja("Cajon_Ref", (xr1 - xr0 - 0.02, prof - 0.05, 0.28), ((xr0 + xr1) / 2, yc, z0 + 0.15), bandeja, col, root,
           bevel_ancho=0.01)
    U.caja("Luz", (0.12, 0.03, 0.012), ((xr0 + xr1) / 2, 0.0, H - t - 0.006), luz, col, root)
    U.caja("Tecnopor", (0.30, 0.30, 0.17), ((xr0 + xr1) / 2, yc + 0.03, M["repisas_ref"][2] + 0.09), tecnopor, col,
           root, bevel_ancho=0.006)

    def frasco(nombre, x, y, z, r, h, cuerpo, tapa, parent=root):
        U.cilindro(nombre, r, h, (x, y, z + h / 2), cuerpo, col, parent, segmentos=16, bevel_ancho=0.002)
        U.cilindro(nombre + "_Tapa", r * 0.6, h * 0.18, (x, y, z + h + h * 0.09), tapa, col, parent, segmentos=12)

    # frascos de reactivos en las repisas del refrigerador
    filas = [(M["repisas_ref"][1], [ambar, ambar, plast, ambar, ambar, ambar, plast]),
             (M["repisas_ref"][0], [plast, plast, ambar, plast, ambar, ambar])]
    n = 0
    for z, mats in filas:
        xs = [xr0 + 0.04 + i * (xr1 - xr0 - 0.08) / (len(mats) - 1) for i in range(len(mats))]
        for x, m in zip(xs, mats):
            r = random.uniform(0.022, 0.032)
            h = random.uniform(0.10, 0.17) if m is ambar else random.uniform(0.14, 0.24)
            frasco(f"Frasco_{n}", x, yc - random.uniform(0.0, 0.12), z + 0.004, r, h, m,
                   random.choice([negro, rojo, azul]) if m is ambar else rojo)
            n += 1
    frasco("Frasco_Grande", xr0 + 0.12, yc - 0.1, z0 + 0.30, 0.045, 0.22, plast, rojo)

    # puertas abiertas con bandejas y frascos
    pt = M["puerta"]
    for lado, ancho, ang, hx, sx in [("Izq", pt["izq"], pt["ang_izq"], -W / 2, 1), ("Der", pt["der"], pt["ang_der"], W / 2, -1)]:
        eje = bpy.data.objects.new(f"Puerta_{lado}_Eje", None)
        eje.location = (hx, -D / 2, 0)
        eje.rotation_euler = (0, 0, math.radians(ang))
        col.objects.link(eje)
        eje.parent = root
        g = pt["grosor"]
        cx = sx * ancho / 2
        U.caja(f"Puerta_{lado}", (ancho, g, H - 0.03), (cx, -g / 2, (H - 0.03) / 2 + 0.015), blanco, col, eje,
               bevel_ancho=0.008)
        U.caja(f"Puerta_{lado}_Forro", (ancho - 0.06, 0.01, H - 0.2), (cx, 0.004, H / 2 + 0.03), interior, col, eje,
               bevel_ancho=0.003)
        U.caja(f"Manija_{lado}", (0.025, 0.035, 0.55), (sx * (ancho - 0.04), -g - 0.02, 1.05), blanco, col, eje,
               bevel_ancho=0.008)
        for k, zb in enumerate((0.45, 0.85, 1.25)):
            U.caja(f"Bandeja_{lado}_{k}", (ancho - 0.08, 0.10, 0.09), (cx, 0.06, zb), bandeja, col, eje,
                   bevel_ancho=0.006)
            if lado == "Der" or k == 0:
                for j in range(4):
                    frasco(f"Frasco_P{lado}{k}{j}", cx + (j - 1.5) * (ancho - 0.14) / 3, 0.06, zb - 0.035, 0.024,
                           random.uniform(0.12, 0.19), plast, rojo if j % 2 == 0 else negro, parent=eje)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
