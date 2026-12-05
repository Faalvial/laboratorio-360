"""Utilidades comunes para modelar objetos del laboratorio por script (Blender 5.x).

Convención de todos los objetos (formato de entrega):
  - metros, base apoyada en z = 0, centrado en x = y = 0
  - el frente mira a -Y en Blender (+Z en glTF)
  - todo cuelga de un Empty raíz llamado "<Nombre>_Root"

Uso desde el script de un objeto:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "comun"))
    import utilidades as U
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector


# ----------------------------------------------------------------- escena
def limpiar_escena():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for bloques in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                    bpy.data.images, bpy.data.lights, bpy.data.cameras):
        for b in list(bloques):
            if b.users == 0:
                bloques.remove(b)


def coleccion(nombre):
    col = bpy.data.collections.get(nombre)
    if col is None:
        col = bpy.data.collections.new(nombre)
        bpy.context.scene.collection.children.link(col)
    return col


def raiz(nombre, col):
    root = bpy.data.objects.new(f"{nombre}_Root", None)
    col.objects.link(root)
    return root


def _enlazar(obj, col, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    obj.location = loc
    obj.rotation_euler = rot
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


# -------------------------------------------------------------- materiales
def cargar_imagen(ruta):
    return bpy.data.images.load(os.path.abspath(ruta), check_existing=True)


def material(nombre, color=(0.8, 0.8, 0.8, 1.0), metallic=0.0, roughness=0.5,
             emision=None, fuerza=0.0, transmision=0.0, ior=1.45, alpha=1.0,
             imagen=None, imagen_emision=None, coat=0.0):
    """Principled BSDF. `imagen` (ruta) va al Base Color usando la UV activa."""
    mat = bpy.data.materials.new(nombre)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = ior
    if transmision > 0:
        bsdf.inputs["Transmission Weight"].default_value = transmision
    if coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            mat.surface_render_method = 'BLENDED'
        except AttributeError:
            mat.blend_method = 'BLEND'
    if emision is not None and fuerza > 0:
        bsdf.inputs["Emission Color"].default_value = emision
        bsdf.inputs["Emission Strength"].default_value = fuerza
    if imagen:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = cargar_imagen(imagen)
        tex.extension = 'EXTEND'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if imagen_emision:
        te = nt.nodes.new("ShaderNodeTexImage")
        te.image = cargar_imagen(imagen_emision)
        nt.links.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = max(fuerza, 1.0)
    return mat


def material_franjas(nombre, color_a, color_b, ancho, angulo=45.0, roughness=0.5):
    """Franjas diagonales procedurales (p. ej. poste amarillo/negro). Hay que hornearlas
    para el .glb (añadir el nombre a HORNEAR en el script del objeto)."""
    mat = material(nombre, color_a, roughness=roughness)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, math.radians(angulo), 0)
    mp.inputs["Scale"].default_value = (1 / ancho, 1 / ancho, 1 / ancho)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.wave_profile = 'SAW'
    wave.inputs["Scale"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].color = color_a
    ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = color_b
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def material_sucio(nombre, color, roughness=0.45, cantidad=0.85, escala=18.0):
    """Plástico/pintura con manchas procedurales (como la carcasa de la balanza).
    Hay que hornearlo para el .glb (HORNEAR)."""
    mat = material(nombre, color, roughness=roughness)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = escala
    n1.inputs["Detail"].default_value = 10.0
    n1.inputs["Roughness"].default_value = 0.7
    r1 = nt.nodes.new("ShaderNodeMapRange")
    r1.inputs["From Min"].default_value = 0.58
    r1.inputs["From Max"].default_value = 0.72
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = escala * 8
    n2.inputs["Detail"].default_value = 4.0
    r2 = nt.nodes.new("ShaderNodeMapRange")
    r2.inputs["From Min"].default_value = 0.66
    r2.inputs["From Max"].default_value = 0.74
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
    fac = nt.nodes.new("ShaderNodeMath"); fac.operation = 'MULTIPLY'
    fac.inputs[1].default_value = cantidad
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = color
    mix.inputs["B"].default_value = (0.06, 0.06, 0.065, 1.0)
    for a, b in [(tc.outputs["Object"], n1.inputs["Vector"]), (tc.outputs["Object"], n2.inputs["Vector"]),
                 (n1.outputs["Fac"], r1.inputs["Value"]), (n2.outputs["Fac"], r2.inputs["Value"]),
                 (r1.outputs["Result"], mx.inputs[0]), (r2.outputs["Result"], mx.inputs[1]),
                 (mx.outputs[0], fac.inputs[0]), (fac.outputs[0], mix.inputs["Factor"]),
                 (mix.outputs["Result"], bsdf.inputs["Base Color"])]:
        nt.links.new(a, b)
    return mat


# ------------------------------------------------------------- geometría
def suavizar(obj, angulo=35.0):
    for p in obj.data.polygons:
        p.use_smooth = True
    try:
        obj.data.set_sharp_from_angle(angle=math.radians(angulo))
    except (AttributeError, TypeError):
        pass


def bevel(obj, ancho, segmentos=3, angulo=30.0):
    mod = obj.modifiers.new("Bevel", 'BEVEL')
    mod.width = ancho
    mod.segments = segmentos
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(angulo)
    return mod


def _malla_desde_bm(nombre, bm):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    return me


def caja(nombre, dims, loc, mat, col, parent=None, bevel_ancho=0.0, rot=(0, 0, 0), segmentos=3):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dims, verts=bm.verts)
    obj = bpy.data.objects.new(nombre, _malla_desde_bm(nombre, bm))
    obj.data.materials.append(mat)
    _enlazar(obj, col, parent, loc, rot)
    if bevel_ancho > 0:
        suavizar(obj, 30)
        bevel(obj, bevel_ancho, segmentos)
    return obj


def cilindro(nombre, radio, altura, loc, mat, col, parent=None, segmentos=48, rot=(0, 0, 0),
             bevel_ancho=0.0, radio_arriba=None):
    """Cilindro (o cono truncado) centrado en `loc`."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segmentos,
                          radius1=radio, radius2=radio if radio_arriba is None else radio_arriba,
                          depth=altura)
    obj = bpy.data.objects.new(nombre, _malla_desde_bm(nombre, bm))
    obj.data.materials.append(mat)
    _enlazar(obj, col, parent, loc, rot)
    suavizar(obj, 40)
    if bevel_ancho > 0:
        bevel(obj, bevel_ancho, 2)
    return obj


def revolucion(nombre, perfil, mat, col, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
               segmentos=64, angulo_suave=35.0, ang0=0.0, ang1=2 * math.pi):
    """Sólido de revolución alrededor del eje Z local.
    perfil: lista de (radio, z) de abajo hacia arriba; radio 0 = polo (cierra la tapa).
    Genera UV: u = vuelta (0 en el frente -Y), v = longitud recorrida del perfil (0..1)."""
    completo = abs((ang1 - ang0) - 2 * math.pi) < 1e-6
    ncol = segmentos if completo else segmentos + 1
    bm = bmesh.new()
    filas = []
    for r, z in perfil:
        if r < 1e-7:
            filas.append(("polo", bm.verts.new((0.0, 0.0, z))))
        else:
            fila = []
            for s in range(ncol):
                a = ang0 + (ang1 - ang0) * s / segmentos
                fila.append(bm.verts.new((r * math.sin(a), -r * math.cos(a), z)))
            filas.append(("anillo", fila))
    # longitud acumulada del perfil para la coordenada v
    largo = [0.0]
    for (r0, z0), (r1, z1) in zip(perfil, perfil[1:]):
        largo.append(largo[-1] + math.hypot(r1 - r0, z1 - z0))
    total = largo[-1] or 1.0
    vs = [l / total for l in largo]
    uv_lay = bm.loops.layers.uv.new("UVMap")
    nseg = segmentos

    def nueva_cara(verts, uvs):
        try:
            f = bm.faces.new(verts)
        except ValueError:
            return
        for loop, uv in zip(f.loops, uvs):
            loop[uv_lay].uv = uv

    for i in range(len(filas) - 1):
        (ta, a), (tb, b) = filas[i], filas[i + 1]
        for s in range(nseg):
            s2 = (s + 1) % ncol if completo else s + 1
            u0, u1 = s / nseg, (s + 1) / nseg
            if ta == "anillo" and tb == "anillo":
                nueva_cara([a[s], a[s2], b[s2], b[s]],
                           [(u0, vs[i]), (u1, vs[i]), (u1, vs[i + 1]), (u0, vs[i + 1])])
            elif ta == "polo" and tb == "anillo":
                nueva_cara([a, b[s2], b[s]], [((u0 + u1) / 2, vs[i]), (u1, vs[i + 1]), (u0, vs[i + 1])])
            elif ta == "anillo" and tb == "polo":
                nueva_cara([a[s], a[s2], b], [(u0, vs[i]), (u1, vs[i]), ((u0 + u1) / 2, vs[i + 1])])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = bpy.data.objects.new(nombre, _malla_desde_bm(nombre, bm))
    obj.data.materials.append(mat)
    _enlazar(obj, col, parent, loc, rot)
    suavizar(obj, angulo_suave)
    return obj


def lamina_cilindrica(nombre, radio, z0, z1, ang0, ang1, mat, col, parent=None,
                      centro=(0.0, 0.0), segmentos=48, grosor=0.0, radio_arriba=None):
    """Etiqueta curva sobre un cilindro (o un cono si se da radio_arriba): ángulos en radianes
    medidos desde el frente (-Y), positivos hacia +X. UV 0..1 cubre exactamente la lámina."""
    r1 = radio if radio_arriba is None else radio_arriba
    bm = bmesh.new()
    uv_lay = bm.loops.layers.uv.new("UVMap")
    abajo, arriba = [], []
    for s in range(segmentos + 1):
        a = ang0 + (ang1 - ang0) * s / segmentos
        sa, ca = math.sin(a), math.cos(a)
        abajo.append(bm.verts.new((centro[0] + radio * sa, centro[1] - radio * ca, z0)))
        arriba.append(bm.verts.new((centro[0] + r1 * sa, centro[1] - r1 * ca, z1)))
    for s in range(segmentos):
        f = bm.faces.new([abajo[s], abajo[s + 1], arriba[s + 1], arriba[s]])
        u0, u1 = s / segmentos, (s + 1) / segmentos
        for loop, uv in zip(f.loops, [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]):
            loop[uv_lay].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = bpy.data.objects.new(nombre, _malla_desde_bm(nombre, bm))
    obj.data.materials.append(mat)
    _enlazar(obj, col, parent)
    # que la normal apunte hacia afuera
    if _normal_hacia_adentro(obj, centro):
        obj.data.flip_normals()
    if grosor > 0:
        m = obj.modifiers.new("Grosor", 'SOLIDIFY')
        m.thickness = grosor
        m.offset = -1
    suavizar(obj, 60)
    return obj


def _normal_hacia_adentro(obj, centro):
    p = obj.data.polygons[len(obj.data.polygons) // 2]
    radial = Vector((p.center.x - centro[0], p.center.y - centro[1], 0))
    return p.normal.dot(radial) < 0


def tubo(nombre, puntos, radio, mat, col, parent=None, resolucion=8, orden=4, tapas=True):
    """Tubo/cable/manguera por una curva NURBS que pasa cerca de `puntos` (x, y, z)."""
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radio
    cu.bevel_resolution = resolucion
    cu.use_fill_caps = tapas
    sp = cu.splines.new('NURBS')
    sp.points.add(len(puntos) - 1)
    for i, (x, y, z) in enumerate(puntos):
        sp.points[i].co = (x, y, z, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(orden, len(puntos))
    sp.resolution_u = 16
    obj = bpy.data.objects.new(nombre, cu)
    obj.data.materials.append(mat)
    return _enlazar(obj, col, parent)


# --------------------------------------------------------------------- UV
def uv_planar(obj, eje, rect, invertir_u=False):
    """Proyección plana en coordenadas del mundo. eje: 'X', 'Y' o 'Z' (la normal del plano).
    rect = (a0, a1, b0, b1) en metros sobre los dos ejes restantes (para 'Y': x y z)."""
    ia, ib = {'X': (1, 2), 'Y': (0, 2), 'Z': (0, 1)}[eje]
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    mw = obj.matrix_world
    a0, a1, b0, b1 = rect
    for p in me.polygons:
        for li in p.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            u = (co[ia] - a0) / (a1 - a0)
            uv[li].uv = (1 - u if invertir_u else u, (co[ib] - b0) / (b1 - b0))


# ---------------------------------------------------------------- consultas
def caja_envolvente(objs=None):
    """(min, max) en el mundo de todos los objetos visibles con geometría."""
    dg = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in objs or bpy.context.scene.objects:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        # Se usan los vértices evaluados: en Blender 5.3 el bound_box de las curvas
        # con bevel devuelve ±1 m y no sirve.
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        ev.to_mesh_clear()
    return lo, hi


def placa_foto(nombre, x0, x1, z0, z1, y, mat, col, parent=None, normal="-Y", uv=(0, 1, 0, 1)):
    """Rectángulo plano con UV 0..1 (para una foto rectificada).
    normal "-Y": en el plano XZ mirando al frente; "+Z": horizontal (x0..x1, y=z0..z1, altura y)."""
    me = bpy.data.meshes.new(nombre)
    if normal == "-Y":
        vs = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    elif normal == "+X":   # x0,x1 se interpretan como y0,y1 (de frente -Y hacia atrás)
        vs = [(y, x0, z0), (y, x1, z0), (y, x1, z1), (y, x0, z1)]
    else:
        vs = [(x0, z0, y), (x1, z0, y), (x1, z1, y), (x0, z1, y)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    capa = me.uv_layers.new(name="UVMap")
    u0, u1, v0, v1 = uv
    for i, c in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        capa.data[i].uv = c
    me.materials.append(mat)
    obj = bpy.data.objects.new(nombre, me)
    _enlazar(obj, col, parent)
    return obj
