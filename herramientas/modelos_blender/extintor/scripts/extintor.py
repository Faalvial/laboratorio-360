"""Extintor de CO2 de 5 lb (SV Industrial Group) del Laboratorio 01.

Referencias: referencias/foto_05.jpg y foto_37.jpg (el mismo modelo) y vistas_referencia.png.
Medidas tomadas de la foto con escala 0,752 mm/px (diámetro del cuerpo ≈ 11,5 cm).
Frente = lado de la etiqueta (-Y). Manguera y boquilla a la izquierda (-X), manijas a +X.

Previa:   blender -b --factory-startup --python comun\\previa.py -- extintor\\scripts\\extintor.py extintor\\renders\\v1
Exportar: blender -b --factory-startup --python comun\\exportar_glb.py -- extintor\\scripts\\extintor.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U
import bmesh, bpy

NOMBRE = "extintor"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_05.jpg", recorte=(300, 150, 720, 1020),
                  vista=(0, 10), vistas_referencia="referencias/vistas_referencia.png")
HORNEAR = []

M = dict(
    radio=0.0575,          # cuerpo
    z_recto=(0.0188, 0.3346),
    z_cuello=(0.410, 0.428),
    radio_cuello=0.0165,
    etiqueta_ang=60.0,     # mismo valor que ANG en extraer_texturas.py
    etiqueta_z=(0.0218, 0.3346),
)


def perfil_extruido(nombre, puntos_xz, grosor, mat, col, parent, y=0.0, bevel=0.0012):
    """Pieza plana (manijas) a partir de un polígono en el plano XZ, con grosor en Y."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y - grosor / 2, z)) for x, z in puntos_xz]
    cara = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[cara])
    nuevos = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, grosor, 0), verts=nuevos)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(nombre, me)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    obj.parent = parent
    U.suavizar(obj, 30)
    if bevel:
        U.bevel(obj, bevel, 2)
    return obj


def construir():
    col = U.coleccion("Extintor")
    root = U.raiz("Extintor", col)

    rojo = U.material("Mat_Rojo_Extintor", (0.42, 0.012, 0.018, 1), roughness=0.32, coat=0.4)
    etiqueta = U.material("Mat_Etiqueta_Extintor", roughness=0.38, coat=0.3,
                          imagen=os.path.join(TEX, "etiqueta_cuerpo.jpg"))
    cromo = U.material("Mat_Cromo", (0.45, 0.45, 0.46, 1), metallic=1.0, roughness=0.28)
    bronce = U.material("Mat_Bronce", (0.78, 0.56, 0.28, 1), metallic=1.0, roughness=0.3)
    goma = U.material("Mat_Goma_Negra", (0.02, 0.02, 0.02, 1), roughness=0.55)
    rojo_manija = U.material("Mat_Rojo_Manija", (0.55, 0.02, 0.02, 1), roughness=0.4)
    amarillo = U.material("Mat_Precinto_Amarillo", (0.85, 0.6, 0.02, 1), roughness=0.45)
    acero = U.material("Mat_Soporte_Acero", (0.6, 0.6, 0.62, 1), metallic=1.0, roughness=0.4)

    R = M["radio"]
    z0, z1 = M["z_recto"]
    zc0, zc1 = M["z_cuello"]
    rc = M["radio_cuello"]

    # 1. Cuerpo por revolución: fondo redondeado, tramo recto, domo y cuello
    perfil = [(0, 0), (0.040, 0.0), (0.050, 0.003), (0.0555, 0.009), (R, z0),
              (R, z1), (0.0555, 0.356), (0.050, 0.374), (0.041, 0.389), (0.030, 0.400),
              (0.021, 0.407), (rc + 0.001, zc0), (rc, zc0 + 0.002), (rc, zc1), (0, zc1)]
    U.revolucion("Cuerpo", perfil, rojo, col, root, segmentos=72)

    # 2. Etiqueta desenrollada de la foto (±60° alrededor del frente)
    a = math.radians(M["etiqueta_ang"])
    ez0, ez1 = M["etiqueta_z"]
    U.lamina_cilindrica("Etiqueta", R + 0.0004, ez0, ez1, -a, a, etiqueta, col, root, segmentos=48)

    # 3. Válvula: collar de bronce, cuerpo cromado, conexión hexagonal de la manguera
    U.cilindro("Valvula_Collar", 0.019, 0.010, (0, 0, zc1 + 0.004), bronce, col, root, segmentos=6,
               bevel_ancho=0.0008)
    U.caja("Valvula_Cuerpo", (0.030, 0.026, 0.040), (0.0, 0, zc1 + 0.029), cromo, col, root,
           bevel_ancho=0.004)
    U.cilindro("Valvula_Conexion", 0.0095, 0.022, (-0.026, 0, zc1 + 0.020), bronce, col, root,
               segmentos=6, rot=(0, math.radians(90), 0), bevel_ancho=0.0008)
    U.cilindro("Valvula_Tuerca", 0.012, 0.008, (0, 0, zc1 + 0.053), bronce, col, root, segmentos=6,
               bevel_ancho=0.0006)
    U.cilindro("Valvula_Pasador", 0.0025, 0.036, (0.008, 0, zc1 + 0.036), cromo, col, root,
               segmentos=12, rot=(math.radians(90), 0, 0))

    # 4. Manijas rojas (de transporte arriba y de disparo abajo), hacia +X
    zv = zc1
    perfil_extruido("Manija_Transporte",
                    [(-0.008, zv + 0.030), (0.060, zv + 0.060), (0.110, zv + 0.084), (0.120, zv + 0.096),
                     (0.111, zv + 0.104), (0.056, zv + 0.082), (-0.006, zv + 0.054)],
                    0.020, rojo_manija, col, root)
    perfil_extruido("Manija_Disparo",
                    [(0.0, zv + 0.017), (0.060, zv + 0.010), (0.112, zv + 0.004), (0.124, zv + 0.011),
                     (0.117, zv + 0.020), (0.060, zv + 0.027), (0.004, zv + 0.034)],
                    0.018, rojo_manija, col, root)

    # 5. Precinto amarillo (alambre colgando desde el pasador + etiqueta)
    U.tubo("Precinto", [(0.010, -0.019, zv + 0.036), (0.018, -0.024, zv + 0.020), (0.030, -0.030, zv - 0.010),
                        (0.044, -0.034, zv - 0.060), (0.052, -0.036, zv - 0.090)], 0.0012, amarillo, col, root)
    U.caja("Precinto_Sello", (0.010, 0.004, 0.016), (0.012, -0.020, zv + 0.030), amarillo, col, root,
           bevel_ancho=0.001)

    # 6. Manguera negra y boquilla (difusor) a la izquierda
    xb, yb = -0.090, -0.012
    U.tubo("Manguera", [(-0.034, 0, zv + 0.020), (-0.060, 0, zv + 0.024), (-0.082, -0.004, zv + 0.012),
                        (-0.094, -0.008, zv - 0.020), (-0.096, -0.010, zv - 0.060), (xb - 0.004, yb, 0.333)],
           0.0065, goma, col, root)
    perfil_boquilla = [(0, 0), (0.027, 0.0), (0.028, 0.008), (0.024, 0.06), (0.016, 0.17),
                       (0.011, 0.195), (0.0095, 0.205), (0, 0.205)]
    U.revolucion("Boquilla", perfil_boquilla, goma, col, root, loc=(xb + 0.006, yb, 0.128),
                 rot=(0, math.radians(-2.5), 0), segmentos=40)

    # 7. Soporte metálico en la espalda (vista trasera de referencia)
    U.caja("Soporte_Placa", (0.024, 0.004, 0.064), (0, R + 0.002, 0.300), acero, col, root,
           bevel_ancho=0.001)
    U.caja("Soporte_Gancho", (0.024, 0.014, 0.004), (0, R + 0.009, 0.331), acero, col, root,
           bevel_ancho=0.001)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
