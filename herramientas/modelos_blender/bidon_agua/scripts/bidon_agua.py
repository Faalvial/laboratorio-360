"""Bidón de agua destilada de 20 L con caño (Sumaq Plast) del Laboratorio 01.

Referencias: referencias/foto_20.jpg (real) y vistas_referencia.png (proporciones, tapa con anillos,
posición del caño; el asa metálica de la vista de referencia NO existe en la foto, no se modela).
Medidas reales impresas en la etiqueta: alto 36,5 cm, diámetro 32,2 cm, 20 L.

Previa:   blender -b --factory-startup --python comun\\previa.py -- bidon_agua\\scripts\\bidon_agua.py bidon_agua\\renders\\v1
Exportar: blender -b --factory-startup --python comun\\exportar_glb.py -- bidon_agua\\scripts\\bidon_agua.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U
import bpy

NOMBRE = "bidon_agua"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_20.jpg", recorte=(40, 180, 940, 1240),
                  vista=(8, 25), vistas_referencia="referencias/vistas_referencia.png")
HORNEAR = []

M = dict(
    alto=0.365,
    radio_tapa=0.161,       # 32,2 cm de diámetro
    radio_arriba=0.1475,    # cuerpo bajo el aro de apilado
    radio_abajo=0.137,
    z_aro=(0.305, 0.334),   # aro de apilado bajo la tapa
    nivel_agua=0.22,
    etiqueta_z=(0.112, 0.204),
    etiqueta_ang=38.0,      # ± grados
    logo=dict(ang=16.0, semiancho=20.0, z=(0.192, 0.240)),
    cano=dict(ang=13.0, z=0.045),
)


def radio_en(z):
    """Radio exterior del tramo cónico a la altura z."""
    z0, z1 = 0.012, 0.300
    t = min(max((z - z0) / (z1 - z0), 0.0), 1.0)
    return M["radio_abajo"] + (M["radio_arriba"] - M["radio_abajo"]) * t


def construir():
    col = U.coleccion("Bidon")
    root = U.raiz("Bidon", col)

    plastico = U.material("Mat_Plastico_Translucido", (0.78, 0.86, 0.95, 1), roughness=0.18, alpha=0.32)
    agua = U.material("Mat_Agua", (0.42, 0.66, 0.9, 1), roughness=0.05, alpha=0.22)
    tapa = U.material("Mat_Tapa_Celeste", (0.12, 0.48, 0.72, 1), roughness=0.38)
    blanco = U.material("Mat_Cano_Blanco", (0.85, 0.86, 0.86, 1), roughness=0.35)
    celeste = U.material("Mat_Cano_Perilla", (0.05, 0.3, 0.6, 1), roughness=0.35)
    etiqueta = U.material("Mat_Etiqueta_Bidon", roughness=0.4, imagen=os.path.join(TEX, "etiqueta.jpg"))
    logo = U.material("Mat_Logo_Bidon", roughness=0.4, imagen=os.path.join(TEX, "logo.png"), alpha=0.999)
    # el logo usa el canal alfa de la PNG
    nt = logo.node_tree
    tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    nt.links.new(tex.outputs["Alpha"], nt.nodes.get("Principled BSDF").inputs["Alpha"])

    ra, rb = M["radio_arriba"], M["radio_abajo"]
    za0, za1 = M["z_aro"]
    # 1. Cuerpo (superficie exterior, abierto arriba bajo la tapa)
    U.revolucion("Cuerpo", [(0, 0.0), (rb - 0.007, 0.0), (rb - 0.001, 0.006), (rb, 0.012),
                            (ra, 0.300), (ra + 0.0005, za0), (ra + 0.0055, za0 + 0.005),
                            (ra + 0.0055, za1 - 0.004), (ra + 0.0025, za1), (ra + 0.0025, 0.345)],
                 plastico, col, root, segmentos=72, angulo_suave=30)
    # 2. Agua interior
    za = M["nivel_agua"]
    U.revolucion("Agua", [(0, 0.004), (rb - 0.004, 0.004), (radio_en(za) - 0.004, za), (0, za)],
                 agua, col, root, segmentos=64)
    # 3. Tapa celeste con anillos concéntricos
    rt, H = M["radio_tapa"], M["alto"]
    top = H - 0.005
    U.revolucion("Tapa", [(0, top), (0.035, top), (0.037, H), (0.050, H), (0.052, top), (0.075, top),
                          (0.077, H), (0.095, H), (0.097, top), (0.120, top), (0.122, H - 0.001),
                          (0.140, H - 0.001), (0.142, top), (rt - 0.003, top - 0.001), (rt, top - 0.005),
                          (rt, 0.338), (rt - 0.004, 0.336), (rt - 0.009, 0.338), (rt - 0.009, top - 0.008),
                          (0, top - 0.008)],
                 tapa, col, root, segmentos=96, angulo_suave=30)
    # 4. Etiqueta y logo (fotos reales sobre la superficie cónica)
    ez0, ez1 = M["etiqueta_z"]
    a = math.radians(M["etiqueta_ang"])
    U.lamina_cilindrica("Etiqueta", radio_en(ez0) + 0.0006, ez0, ez1, -a, a, etiqueta, col, root,
                        radio_arriba=radio_en(ez1) + 0.0006)
    lg = M["logo"]
    la, lw = math.radians(lg["ang"]), math.radians(lg["semiancho"])
    lz0, lz1 = lg["z"]
    U.lamina_cilindrica("Logo", radio_en(lz0) + 0.0012, lz0, lz1, la - lw, la + lw, logo, col, root,
                        radio_arriba=radio_en(lz1) + 0.0012)
    # 5. Caño blanco con perilla celeste, ligeramente a la derecha del frente
    cn = M["cano"]
    eje = bpy.data.objects.new("Cano_Root", None)
    eje.rotation_euler = (0, 0, math.radians(cn["ang"]))
    col.objects.link(eje)
    eje.parent = root
    r = radio_en(cn["z"])
    z = cn["z"]
    x90 = (math.radians(90), 0, 0)
    U.cilindro("Cano_Brida", 0.017, 0.006, (0, -(r + 0.002), z), blanco, col, eje, rot=x90, bevel_ancho=0.001)
    U.cilindro("Cano_Cuerpo", 0.0095, 0.034, (0, -(r + 0.020), z), blanco, col, eje, rot=x90, bevel_ancho=0.001)
    U.cilindro("Cano_Salida", 0.0075, 0.026, (0, -(r + 0.032), z - 0.016), blanco, col, eje, bevel_ancho=0.001,
               radio_arriba=0.0085)
    U.cilindro("Cano_Perilla", 0.0085, 0.014, (0, -(r + 0.030), z + 0.015), celeste, col, eje, bevel_ancho=0.001)
    U.caja("Cano_Palanca", (0.006, 0.020, 0.005), (0, -(r + 0.036), z + 0.024), celeste, col, eje,
           bevel_ancho=0.0015)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
