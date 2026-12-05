"""Lavadero doble de concreto con pozas de acero, estación Campana · Lavadero.

Referencias: referencias/foto_10.jpg y foto_08.jpg. La superficie del mesón (con el desgaste y las
manchas reales) y su canto son la foto rectificada; las pozas, la pared, los caños y el
dispensador de jabón son geometría. Medidas estimadas: mesón 180 × 65 cm a 90 cm del piso.

Previa:   blender -b --factory-startup --python comun\\previa.py -- lavadero\\scripts\\lavadero.py lavadero\\renders\\v1
Exportar: blender -b --factory-startup --python comun\\exportar_glb.py -- lavadero\\scripts\\lavadero.py
"""
import sys, os, math
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, "..", "..", "comun"))
import utilidades as U
import bpy, bmesh

NOMBRE = "lavadero"
TEX = os.path.join(DIR, "..", "texturas")
REFERENCIA = dict(foto="referencias/foto_10.jpg", recorte=(0, 120, 1280, 900), vista=(0, 30))
HORNEAR = []

M = dict(ancho=1.80, fondo=0.65, alto=0.90, losa=0.095,
         pozas=[(-0.76, -0.22), (0.22, 0.76)], poza_y=(-0.20, 0.25), poza_hondo=0.18,
         pared=dict(alto=0.48, grosor=0.12, banda=0.10),
         pedestal=(1.00, 0.50),
         grifos_x=(-0.49, 0.50), grifo_y=0.27, grifo_alto=0.33,
         dispensador=dict(x=0.05, z=0.17, dims=(0.125, 0.10, 0.235)))


def mesa_con_huecos(nombre, mat, col, parent, z=None):
    """Superficie del mesón (plano z = alto) con dos huecos para las pozas; UV = foto rectificada."""
    W, D, H = M["ancho"], M["fondo"], M["alto"] if z is None else z
    xs = sorted({-W / 2, W / 2} | {x for p in M["pozas"] for x in p})
    ys = sorted({-D / 2, D / 2, *M["poza_y"]})
    vs = [(x, y, H) for y in ys for x in xs]
    nx = len(xs)
    caras = []
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            hueco = M["poza_y"][0] < cy < M["poza_y"][1] and any(a < cx < b for a, b in M["pozas"])
            if not hueco:
                caras.append((j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(vs, [], caras)
    capa = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            x, y, _ = me.vertices[me.loops[li].vertex_index].co
            capa.data[li].uv = ((x + W / 2) / W, (y + D / 2) / D)
    me.materials.append(mat)
    obj = bpy.data.objects.new(nombre, me)
    col.objects.link(obj)
    obj.parent = parent
    return obj


def caja_abierta(nombre, dims, loc, mat, col, parent, bevel_ancho=0.0, sin_fondo=False):
    """Caja sin la cara de arriba (pozas, y la losa para que no tape las pozas)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dims, verts=bm.verts)
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    sel = [f for f in bm.faces if f.normal.z > 0.9 or (sin_fondo and f.normal.z < -0.9)]
    bmesh.ops.delete(bm, geom=sel, context='FACES')
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    obj = bpy.data.objects.new(nombre, me)
    obj.location = loc
    col.objects.link(obj)
    obj.parent = parent
    if bevel_ancho:
        U.bevel(obj, bevel_ancho, 3)
    return obj


def construir():
    col = U.coleccion("Lavadero")
    root = U.raiz("Lavadero", col)
    arriba = U.material("Mat_Meson_Arriba", roughness=0.7, imagen=os.path.join(TEX, "meson_arriba.jpg"))
    canto = U.material("Mat_Meson_Canto", roughness=0.75, imagen=os.path.join(TEX, "meson_canto.jpg"))
    concreto = U.material("Mat_Concreto", (0.13, 0.12, 0.11, 1), roughness=0.8)
    crema = U.material("Mat_Pared_Crema", (0.20, 0.19, 0.16, 1), roughness=0.8)
    banda = U.material("Mat_Pared_Banda", (0.055, 0.053, 0.048, 1), roughness=0.75)
    pedestal = U.material("Mat_Pedestal", roughness=0.6, imagen=os.path.join(TEX, "pedestal.jpg"))
    blanco = U.material("Mat_Mayolica_Blanca", (0.55, 0.53, 0.48, 1), roughness=0.5)
    cromo = U.material("Mat_Cromo", (0.75, 0.75, 0.75, 1), metallic=1.0, roughness=0.18)
    disp = U.material("Mat_Dispensador", roughness=0.35, imagen=os.path.join(TEX, "dispensador.jpg"))
    disp_lado = U.material("Mat_Dispensador_Lado", (0.55, 0.56, 0.57, 1), roughness=0.35)
    W, D, H, L = M["ancho"], M["fondo"], M["alto"], M["losa"]
    # losa: superficie con huecos + caja sin tapa + canto frontal con foto
    mesa_con_huecos("Meson_Arriba", arriba, col, root)
    caja_abierta("Meson_Losa", (W, D, L), (0, 0, H - L / 2 - 0.001), concreto, col, root, sin_fondo=True)
    abajo = mesa_con_huecos("Meson_Abajo", concreto, col, root, z=H - L)
    abajo.data.flip_normals()
    U.placa_foto("Meson_Canto", -W / 2, W / 2, H - L, H, -D / 2 - 0.0008, canto, col, root)
    # pozas de acero
    y0, y1 = M["poza_y"]
    ph = M["poza_hondo"]
    for i, (a, b) in enumerate(M["pozas"]):
        poza = caja_abierta(f"Poza_{i}", (b - a, y1 - y0, ph), ((a + b) / 2, (y0 + y1) / 2, H - ph / 2), arriba,
                            col, root)
        # el interior de la poza usa la misma foto del mesón proyectada desde arriba
        me = poza.data
        capa = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            for li in p.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                k = 0.97 if v.z > 0 else 0.62   # paredes: del borde hacia el fondo de la poza en la foto
                x, y = k * v.x + (a + b) / 2, k * v.y + (y0 + y1) / 2
                capa.data[li].uv = ((x + W / 2) / W, (y + D / 2) / D)
        U.cilindro(f"Desague_{i}", 0.03, 0.004, ((a + b) / 2, (y0 + y1) / 2, H - ph + 0.003), cromo, col, root,
                   segmentos=24)
    # pedestal de mayólica
    pw, pd = M["pedestal"]
    ped_h = H - M["poza_hondo"] - 0.015  # bajo las pozas (si no, su tapa las cubre)
    U.caja("Pedestal", (pw, pd, ped_h), (0, 0.04, ped_h / 2), blanco, col, root)
    U.placa_foto("Pedestal_Frente", -pw / 2, pw / 2, 0.0, ped_h * 0.45, 0.04 - pd / 2 - 0.0008, pedestal, col, root)
    # pared posterior (crema con banda oscura sobre el mesón)
    pr = M["pared"]
    gy = D / 2 + pr["grosor"] / 2
    U.caja("Pared", (W, pr["grosor"], L + pr["alto"]), (0, gy, H - L + (L + pr["alto"]) / 2), crema, col, root,
           bevel_ancho=0.004)
    U.caja("Pared_Banda", (W, 0.004, pr["banda"]), (0, D / 2 - 0.001, H + pr["banda"] / 2), banda, col, root)
    # caños de cuello de ganso con resorte
    gz = M["grifo_alto"]
    for i, x in enumerate(M["grifos_x"]):
        y = M["grifo_y"]
        U.cilindro(f"Grifo_Base_{i}", 0.022, 0.03, (x, y, H + 0.015), cromo, col, root, segmentos=24)
        U.tubo(f"Grifo_{i}", [(x, y, H + 0.02), (x, y, H + gz * 0.7), (x, y - 0.01, H + gz),
                              (x, y - 0.06, H + gz * 0.97), (x, y - 0.085, H + gz * 0.8)], 0.010, cromo, col, root)
        U.cilindro(f"Grifo_Resorte_{i}", 0.014, gz * 0.45, (x, y, H + 0.05 + gz * 0.225), cromo, col, root,
                   segmentos=16)
        U.cilindro(f"Grifo_Llave_{i}", 0.016, 0.05, (x, y, H + 0.07), cromo, col, root, segmentos=6)
    # dispensador de jabón en la pared
    dp = M["dispensador"]
    dw, dd, dh = dp["dims"]
    U.caja("Dispensador", (dw, dd, dh), (dp["x"], D / 2 - dd / 2, H + dp["z"] + dh / 2), disp_lado, col, root,
           bevel_ancho=0.01)
    U.placa_foto("Dispensador_Frente", dp["x"] - dw / 2 + 0.004, dp["x"] + dw / 2 - 0.004, H + dp["z"] + 0.004,
                 H + dp["z"] + dh - 0.004, D / 2 - dd - 0.0008, disp, col, root)
    return root


if __name__ == "__main__":
    U.limpiar_escena()
    construir()
