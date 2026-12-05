"""Desecador de vidrio con tapa (perilla azul), placa de porcelana perforada y gel de sílice.

Referencias: referencias/foto_03.jpg (los tres desecadores del mesón, se modela el grande) y
vistas_referencia.png (perfil y corte transversal). Medidas: brida Ø 29 cm, alto 26 cm con perilla.

Previa:   blender -b --factory-startup --python comun\previa.py -- desecador\scripts\desecador.py desecador\renders\v1
Exportar: blender -b --factory-startup --python comun\exportar_glb.py -- desecador\scripts\desecador.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U

NOMBRE = "desecador"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_03.jpg", recorte=(1000, 590, 1225, 810), vista=(0, 14),
                  vistas_referencia="referencias/vistas_referencia.png")
HORNEAR = []

M = dict(r_fondo=0.100, r_pared=0.128, r_brida=0.145, z_brida=(0.135, 0.151),
         r_cuello=0.014, z_cuello=0.226, perilla=(0.018, 0.032),
         placa=(0.118, 0.052), silice=(0.104, 0.026))


def construir():
    col = U.coleccion("Desecador")
    root = U.raiz("Desecador", col)
    vidrio = U.material("Mat_Vidrio", (0.80, 0.88, 0.86, 1), roughness=0.05, alpha=0.28)
    borde = U.material("Mat_Vidrio_Borde", (0.55, 0.68, 0.66, 1), roughness=0.08, alpha=0.45)
    azul = U.material("Mat_Perilla_Azul", (0.01, 0.10, 0.62, 1), roughness=0.35)
    placa = U.material("Mat_Placa_Porcelana", roughness=0.4, imagen=os.path.join(TEX, "placa.jpg"))
    silice = U.material("Mat_Silice", roughness=0.8, imagen=os.path.join(TEX, "silice.jpg"))
    rf, rp, rb = M["r_fondo"], M["r_pared"], M["r_brida"]
    zb0, zb1 = M["z_brida"]
    zm = (zb0 + zb1) / 2
    # base: fondo redondeado, pared que se abre y media brida
    U.revolucion("Base", [(0, 0.0), (rf - 0.012, 0.0), (rf, 0.006), (rf + 0.006, 0.020), (rp - 0.006, 0.060),
                          (rp, 0.100), (rp + 0.002, zb0), (rb, zb0), (rb, zm - 0.0005), (rp - 0.004, zm - 0.0005)],
                 vidrio, col, root, segmentos=72, angulo_suave=30)
    # tapa: media brida, cúpula y cuello
    rc, zc = M["r_cuello"], M["z_cuello"]
    domo = [(rp - 0.004, zm + 0.0005), (rb, zm + 0.0005), (rb, zb1), (rp, zb1)]
    for i in range(1, 9):
        t = i / 8
        a = t * math.pi / 2
        r = rc + (rp - rc) * math.cos(a) ** 0.85
        z = zb1 + (zc - zb1) * math.sin(a) ** 1.25
        domo.append((r, z))
    domo += [(rc, zc + 0.008), (0, zc + 0.008)]
    U.revolucion("Tapa", domo, vidrio, col, root, segmentos=72, angulo_suave=40)
    # bordes de las bridas más visibles (el vidrio se ve más grueso de canto)
    U.revolucion("Brida_Canto", [(rb - 0.001, zb0), (rb + 0.0005, zb0), (rb + 0.0005, zb1), (rb - 0.001, zb1)],
                 borde, col, root, segmentos=72)
    pr, ph = M["perilla"]
    U.revolucion("Perilla", [(0, zc + 0.006), (pr, zc + 0.006), (pr, zc + ph - 0.003), (pr - 0.003, zc + ph),
                             (0, zc + ph)], azul, col, root, segmentos=24, angulo_suave=50)
    # placa de porcelana perforada y gel de sílice
    r, z = M["placa"]
    p = U.cilindro("Placa", r, 0.004, (0, 0, z), placa, col, root, segmentos=64)
    me = p.data
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (0.5 + co.x / (2 * r), 0.5 + co.y / (2 * r))
    U.cilindro("Placa_Soporte", 0.010, z - 0.02, (0, 0, 0.02 + (z - 0.02) / 2), placa, col, root, segmentos=16)
    r, h = M["silice"]
    s = U.revolucion("Silice", [(0, 0.004), (r - 0.012, 0.004), (r - 0.002, 0.012), (r + 0.004, h - 0.004),
                                (r + 0.002, h), (0, h + 0.003)], silice, col, root, segmentos=48)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
