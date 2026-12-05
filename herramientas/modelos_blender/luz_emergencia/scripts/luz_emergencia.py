"""Luz de emergencia de dos faros (Opalux), sobre la pared del laboratorio.

Referencia: referencias/foto_34.jpg (frontal). Panel de interruptores, logo y lente con fotos
recortadas; el cuerpo y los faros son geometría. Escala: cuerpo de 34 cm de ancho.

Previa:   blender -b --factory-startup --python comun\previa.py -- luz_emergencia\scripts\luz_emergencia.py luz_emergencia\renders\v1
Exportar: blender -b --factory-startup --python comun\exportar_glb.py -- luz_emergencia\scripts\luz_emergencia.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U

NOMBRE = "luz_emergencia"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_34.jpg", recorte=(100, 250, 860, 940), vista=(0, 6))
HORNEAR = []

M = dict(ancho=0.34, alto=0.188, fondo=0.085,
         faro_x=0.092, faro_z=0.266, faro_r=0.060, faro_fondo=0.05, lente_r=0.052,
         cuello=(0.034, 0.028),
         panel=(-0.0555, 0.0466, 0.077, 0.167),   # x0, x1, z0, z1
         logo=(0.0755, 0.138, 0.128, 0.150))


def construir():
    col = U.coleccion("LuzEmergencia")
    root = U.raiz("LuzEmergencia", col)
    blanco = U.material("Mat_Plastico_Blanco", (0.72, 0.71, 0.68, 1), roughness=0.45)
    panel = U.material("Mat_Panel", roughness=0.4, imagen=os.path.join(TEX, "panel.jpg"))
    logo = U.material("Mat_Logo", roughness=0.4, imagen=os.path.join(TEX, "logo.jpg"))
    lente = U.material("Mat_Lente", roughness=0.15, imagen=os.path.join(TEX, "lente.jpg"))
    W, H, D = M["ancho"], M["alto"], M["fondo"]
    U.caja("Cuerpo", (W, D, H), (0, 0, H / 2), blanco, col, root, bevel_ancho=0.014, segmentos=4)
    yf = -D / 2 - 0.0006
    x0, x1, z0, z1 = M["panel"]
    U.placa_foto("Panel", x0, x1, z0, z1, yf, panel, col, root)
    x0, x1, z0, z1 = M["logo"]
    U.placa_foto("Logo", x0, x1, z0, z1, yf, logo, col, root)
    r, rf, rl = M["faro_r"], M["faro_fondo"], M["lente_r"]
    cw, cd = M["cuello"]
    rx = math.radians(90 + 12)  # faros apuntando al frente, un poco hacia abajo
    for i, s in enumerate((-1, 1)):
        x, z = s * M["faro_x"], M["faro_z"]
        U.caja(f"Cuello_{i}", (cw, cd, z - H + 0.01), (x, 0.004, H + (z - H) / 2 - 0.01), blanco, col, root,
               bevel_ancho=0.004)
        # carcasa: copa con borde estriado (perfil de revolución en el eje del faro)
        U.revolucion(f"Faro_{i}", [(0, -rf / 2), (r * 0.8, -rf / 2), (r, -rf / 2 + 0.012), (r, rf / 2 - 0.004),
                                   (r - 0.004, rf / 2), (rl, rf / 2), (rl, rf / 2 - 0.006), (0, rf / 2 - 0.006)],
                     blanco, col, root, loc=(x, -0.004, z), rot=(rx, 0, 0), segmentos=48, angulo_suave=30)
        disco = U.cilindro(f"Lente_{i}", rl, 0.002, (x, -0.004, z), lente, col, root, rot=(rx, 0, 0),
                           segmentos=48)
        # UV del disco: la tapa superior (local +Z) mapea la foto circular
        me = disco.data
        uv = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv = (0.5 + co.x / (2 * rl), 0.5 - co.y / (2 * rl))
        disco.location.y -= (rf / 2 - 0.007) * math.sin(rx)
        disco.location.z -= (rf / 2 - 0.007) * math.cos(rx) * -1
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
