import bpy
import bmesh
import math
from mathutils import Vector

# ==========================================================
# CONFIGURACIÓN RÁPIDA
# ==========================================================
LIMPIAR_ESCENA = True          # Cambia a False si ya tienes objetos en tu escena
PLATO_CON_DESGASTE = True      # Cambia a False para un plato de acero limpio/nuevo
AGREGAR_CAMARA_Y_LUCES = True  # Agrega cámara, luces y plano de suelo
USAR_TEXTURAS_FOTO = True      # Etiqueta del panel y plato recortados de la foto real
SUCIEDAD_PLASTICO = True       # Manchas oscuras procedurales en la carcasa

# v2: medidas en el diccionario M (proporciones de la foto).
# v1: texturas de la foto, plástico gris azulado sucio, tapa trasera
# con tornillos, cable apoyado en el suelo y exposición más baja.
import os
DIR_TEXTURAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texturas")

# ==========================================================
# MEDIDAS (metros). v2: proporciones tomadas de la foto real y de la vista
# superior/lateral de referencia con el ancho del script original (18,4 cm).
# Si se mide la balanza real, basta con cambiar estos números.
# ==========================================================
M = dict(
    ancho=0.184,          # ancho de la carcasa
    fondo=0.252,          # de delante hacia atrás (1,37 x ancho)
    z_base=0.008,         # altura de la cara inferior (= alto de las patas)
    alto=0.060,           # alto de la carcasa sin patas
    alto_labio=0.016,     # alto del frente vertical bajo la rampa
    rampa_y=0.069,        # extensión horizontal de la rampa del panel (~33°)
    plano_frente=0.015,   # tramo plano entre la rampa y el pad
    pad_ancho=0.172,      # pad cuadrado bajo el plato (93 % del ancho)
    pad_fondo=0.150,
    pad_alto=0.007,
    pad_margen_atras=0.008,
    plato_radio=0.070,    # 82 % del ancho del pad
    etiqueta=(0.174, 0.063),
    etiqueta_desde_abajo=0.005,  # hueco entre el labio y la etiqueta
    nivel_margen=(0.0085, 0.0135),  # desde el borde derecho y el frontal del pad
    pata_xy=(0.075, 0.105),
)
Y_ATRAS = M["fondo"] / 2
Y_FRENTE = -M["fondo"] / 2
Z_TOP = M["z_base"] + M["alto"]
Z_LABIO = M["z_base"] + M["alto_labio"]
PAD_Y1 = Y_ATRAS - M["pad_margen_atras"]          # borde trasero del pad
PAD_Y0 = PAD_Y1 - M["pad_fondo"]                  # borde frontal del pad
PAD_CY = (PAD_Y0 + PAD_Y1) / 2
RAMPA_Y1 = PAD_Y0 - M["plano_frente"]             # arriba de la rampa
RAMPA_Y0 = RAMPA_Y1 - M["rampa_y"]                # abajo de la rampa (labio)


# ==========================================================
# UTILIDADES
# ==========================================================
def limpiar_escena():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def obtener_coleccion(nombre):
    if nombre in bpy.data.collections:
        return bpy.data.collections[nombre]
    col = bpy.data.collections.new(nombre)
    bpy.context.scene.collection.children.link(col)
    return col


def crear_material(
    nombre,
    color=(0.8, 0.8, 0.8, 1.0),
    metallic=0.0,
    roughness=0.45,
    emission_color=None,
    emission_strength=0.0,
    transmission=0.0,
    desgaste_metal=False,
):
    mat = bpy.data.materials.new(name=nombre)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    if emission_color is not None and emission_strength > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission_color
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission_strength

    if transmission > 0.0:
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = transmission
        elif "Transmission" in bsdf.inputs:
            bsdf.inputs["Transmission"].default_value = transmission

    if desgaste_metal:
        tex_coord = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 38.0
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Roughness"].default_value = 0.65

        ramp_color = nodes.new("ShaderNodeValToRGB")
        ramp_color.color_ramp.elements[0].position = 0.42
        ramp_color.color_ramp.elements[0].color = (0.64, 0.63, 0.60, 1.0)  # Acero
        ramp_color.color_ramp.elements[1].position = 0.72
        ramp_color.color_ramp.elements[1].color = (0.28, 0.20, 0.13, 1.0)  # Óxido/manchas

        ramp_rough = nodes.new("ShaderNodeValToRGB")
        ramp_rough.color_ramp.elements[0].position = 0.40
        ramp_rough.color_ramp.elements[0].color = (0.28, 0.28, 0.28, 1.0)
        ramp_rough.color_ramp.elements[1].position = 0.75
        ramp_rough.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)

        links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp_color.inputs["Fac"])
        links.new(noise.outputs["Fac"], ramp_rough.inputs["Fac"])
        links.new(ramp_color.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(ramp_rough.outputs["Color"], bsdf.inputs["Roughness"])

    return mat


def nodo_imagen_proyectada(mat, archivo, objeto_ref, ancho, alto, centro=(0.0, 0.0)):
    """Image Texture proyectada en el plano XY local de `objeto_ref`
    (rectángulo ancho x alto centrado en `centro`). Devuelve el nodo imagen."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tc = nodes.new("ShaderNodeTexCoord")
    tc.object = objeto_ref
    mp = nodes.new("ShaderNodeMapping")
    sx, sy = 1.0 / ancho, 1.0 / alto
    mp.inputs["Scale"].default_value = (sx, sy, 1.0)
    mp.inputs["Location"].default_value = (0.5 - centro[0] * sx, 0.5 - centro[1] * sy, 0.0)
    img = nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(DIR_TEXTURAS, archivo), check_existing=True)
    img.extension = 'EXTEND'
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    links.new(mp.outputs["Vector"], img.inputs["Vector"])
    return img


def material_etiqueta(panel_root, ancho, alto):
    """Etiqueta del panel con la foto; el display verde brilla un poco."""
    mat = crear_material("Mat_Etiqueta_Foto", roughness=0.30)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    img = nodo_imagen_proyectada(mat, "etiqueta_panel.png", panel_root, ancho, alto)
    links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    # Máscara de "verde dominante": G - max(R, B)
    sep = nodes.new("ShaderNodeSeparateColor")
    links.new(img.outputs["Color"], sep.inputs["Color"])
    mx = nodes.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'
    links.new(sep.outputs[0], mx.inputs[0]); links.new(sep.outputs[2], mx.inputs[1])
    dif = nodes.new("ShaderNodeMath"); dif.operation = 'SUBTRACT'
    dif.use_clamp = True  # sin esto el rojo da emisión negativa (botón TARA negro)
    links.new(sep.outputs[1], dif.inputs[0]); links.new(mx.outputs[0], dif.inputs[1])
    fuerza = nodes.new("ShaderNodeMath"); fuerza.operation = 'MULTIPLY'; fuerza.use_clamp = False
    fuerza.inputs[1].default_value = 12.0
    links.new(dif.outputs[0], fuerza.inputs[0])
    links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
    links.new(fuerza.outputs[0], bsdf.inputs["Emission Strength"])
    return mat


def material_plato(radio, centro_y):
    mat = crear_material("Mat_Plato_Foto", metallic=0.55, roughness=0.55)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    img = nodo_imagen_proyectada(mat, "plato.png", None, 2 * radio, 2 * radio, (0.0, centro_y))
    links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    # Donde la foto es más oscura (óxido, manchas) el metal es más áspero
    inv = nodes.new("ShaderNodeMapRange")
    inv.inputs["From Min"].default_value = 0.2
    inv.inputs["From Max"].default_value = 0.7
    inv.inputs["To Min"].default_value = 0.75
    inv.inputs["To Max"].default_value = 0.40
    links.new(img.outputs["Color"], inv.inputs["Value"])
    links.new(inv.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def material_plastico_sucio(nombre, color):
    mat = crear_material(nombre, color, roughness=0.45)
    if not SUCIEDAD_PLASTICO:
        return mat
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    tc = nodes.new("ShaderNodeTexCoord")
    # Manchas grandes y difusas
    n1 = nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 18.0
    n1.inputs["Detail"].default_value = 10.0
    n1.inputs["Roughness"].default_value = 0.7
    r1 = nodes.new("ShaderNodeMapRange")
    r1.inputs["From Min"].default_value = 0.58
    r1.inputs["From Max"].default_value = 0.72
    # Pequeñas motas
    n2 = nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 140.0
    n2.inputs["Detail"].default_value = 4.0
    r2 = nodes.new("ShaderNodeMapRange")
    r2.inputs["From Min"].default_value = 0.66
    r2.inputs["From Max"].default_value = 0.74
    suma = nodes.new("ShaderNodeMath"); suma.operation = 'MAXIMUM'
    mix = nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = color
    mix.inputs["B"].default_value = (0.06, 0.06, 0.065, 1.0)
    fac = nodes.new("ShaderNodeMath"); fac.operation = 'MULTIPLY'
    fac.inputs[1].default_value = 0.85
    links.new(tc.outputs["Object"], n1.inputs["Vector"])
    links.new(tc.outputs["Object"], n2.inputs["Vector"])
    links.new(n1.outputs["Fac"], r1.inputs["Value"])
    links.new(n2.outputs["Fac"], r2.inputs["Value"])
    links.new(r1.outputs["Result"], suma.inputs[0])
    links.new(r2.outputs["Result"], suma.inputs[1])
    links.new(suma.outputs[0], fac.inputs[0])
    links.new(fac.outputs[0], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    rr = nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.42
    rr.inputs["To Max"].default_value = 0.75
    links.new(fac.outputs[0], rr.inputs["Value"])
    links.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def crear_tapa_trasera(mat, mat_metal, col, parent, y_atras=0.115):
    """Tapa rectangular atornillada en la cara trasera (como en la vista trasera)."""
    cx = 0.012
    crear_caja("Tapa_Trasera", (0.104, 0.0030, 0.036), (cx, y_atras + 0.0015, 0.030),
               mat, col, parent, bevel=0.0012)
    crear_caja("Tapa_Trasera_Pestana", (0.014, 0.0030, 0.010), (cx, y_atras + 0.0015, 0.051),
               mat, col, parent, bevel=0.0010)
    for i, (sx, sz) in enumerate([(cx, 0.052), (cx - 0.045, 0.043), (cx + 0.045, 0.043)]):
        crear_cilindro(f"Tornillo_{i+1}", 0.0022, 0.0012, (sx, y_atras + 0.0034, sz),
                       mat_metal, col, parent, segmentos=16, rot=(math.radians(90), 0, 0), bevel=0.0004)


def asignar_suavizado(obj, usar_bevel=False, bevel_width=0.002, bevel_segments=3):
    for poly in obj.data.polygons:
        poly.use_smooth = True
    if usar_bevel:
        mod = obj.modifiers.new(name="Bevel", type='BEVEL')
        mod.width = bevel_width
        mod.segments = bevel_segments
        mod.limit_method = 'ANGLE'
        mod.angle_limit = math.radians(28)


def crear_caja(nombre, dimensiones, loc, mat, col, parent=None, bevel=0.0):
    mesh = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dimensiones, verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(nombre, mesh)
    obj.location = loc
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent:
        obj.parent = parent
    if bevel > 0.0:
        asignar_suavizado(obj, usar_bevel=True, bevel_width=bevel, bevel_segments=3)
    return obj


def crear_cilindro(nombre, radio, altura, loc, mat, col, parent=None, segmentos=36, rot=(0, 0, 0), bevel=0.0):
    mesh = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    try:
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segmentos,
            radius1=radio, radius2=radio, depth=altura
        )
    except TypeError:
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segmentos,
            diameter1=radio, diameter2=radio, depth=altura
        )
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(nombre, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent:
        obj.parent = parent
    asignar_suavizado(obj, usar_bevel=(bevel > 0.0), bevel_width=bevel, bevel_segments=2)
    return obj


def crear_texto(nombre, texto, loc, size, mat, col, parent, align_x='CENTER', extrude=0.00015):
    font_data = bpy.data.curves.new(type="FONT", name=nombre)
    font_data.body = texto
    font_data.size = size
    font_data.align_x = align_x
    font_data.align_y = 'CENTER'
    font_data.extrude = extrude

    obj = bpy.data.objects.new(nombre, font_data)
    obj.location = loc
    obj.data.materials.append(mat)
    col.objects.link(obj)
    obj.parent = parent
    return obj


# ==========================================================
# GEOMETRÍAS PRINCIPALES DE LA BALANZA
# ==========================================================
def crear_carcasa_principal(mat, col, parent):
    """Genera la carcasa trapezoidal con faldón frontal suavemente curvado."""
    mesh = bpy.data.meshes.new("Carcasa_Principal")
    bm = bmesh.new()

    hw = M["ancho"] / 2
    cortes_x = 12

    # Perfil lateral (Y, Z): atrás-abajo, frente-abajo, labio-frente, base-panel, tope-panel, atrás-arriba
    zb = M["z_base"]
    perfil_base = [
        (Y_ATRAS, zb),
        (RAMPA_Y0 - 0.004, zb),
        (RAMPA_Y0 - 0.008, Z_LABIO - 0.004),
        (RAMPA_Y0, Z_LABIO),
        (RAMPA_Y1, Z_TOP),
        (Y_ATRAS, Z_TOP),
    ]

    anillos = []
    for i in range(cortes_x + 1):
        t = -1.0 + 2.0 * (i / cortes_x)  # de -1 a +1
        x = t * hw
        # Curvatura sutil hacia adelante en el borde inferior frontal
        curva_frente = 0.0055 * math.cos(t * math.pi * 0.5)

        anillo = []
        for idx, (y, z) in enumerate(perfil_base):
            y_mod = y - curva_frente if idx in (1, 2) else y
            anillo.append(bm.verts.new((x, y_mod, z)))
        anillos.append(anillo)

    n_pts = len(perfil_base)
    for i in range(cortes_x):
        for k in range(n_pts):
            kn = (k + 1) % n_pts
            bm.faces.new((
                anillos[i][k],
                anillos[i + 1][k],
                anillos[i + 1][kn],
                anillos[i][kn],
            ))

    # Tapas laterales izquierda y derecha
    bm.faces.new(list(reversed(anillos[0])))
    bm.faces.new(anillos[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Carcasa_Principal", mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    obj.parent = parent
    asignar_suavizado(obj, usar_bevel=True, bevel_width=0.0045, bevel_segments=4)
    return obj


def crear_plato_pesaje(mat, col, parent, centro_y=0.040, base_z=0.075, radio=0.064):
    """Genera el plato circular de acero inoxidable por revolución (torno)."""
    mesh = bpy.data.meshes.new("Plato_Pesaje")
    bm = bmesh.new()

    segmentos = 64
    k = radio / 0.064  # el perfil original es para 6,4 cm de radio
    # Perfil radial (radio, altura local)
    perfil = [
        (0.000, 0.0000),
        (0.061, 0.0000),
        (0.064, 0.0015),
        (0.064, 0.0065),
        (0.0625, 0.0076),
        (0.0605, 0.0066),
        (0.0595, 0.0058),
        (0.000, 0.0058),
    ]
    perfil = [(r * k, z) for r, z in perfil]

    v_centro_abajo = bm.verts.new((0.0, centro_y, base_z + perfil[0][1]))
    v_centro_arriba = bm.verts.new((0.0, centro_y, base_z + perfil[-1][1]))

    anillos = []
    for s in range(segmentos):
        ang = 2.0 * math.pi * s / segmentos
        ca, sa = math.cos(ang), math.sin(ang)
        col_verts = []
        for r, z in perfil[1:-1]:
            col_verts.append(bm.verts.new((r * ca, centro_y + r * sa, base_z + z)))
        anillos.append(col_verts)

    n_mid = len(perfil) - 2
    for s in range(segmentos):
        sn = (s + 1) % segmentos
        # Tapa inferior
        bm.faces.new((v_centro_abajo, anillos[sn][0], anillos[s][0]))
        # Paredes y borde superior
        for k in range(n_mid - 1):
            bm.faces.new((
                anillos[s][k],
                anillos[sn][k],
                anillos[sn][k + 1],
                anillos[s][k + 1],
            ))
        # Superficie superior
        bm.faces.new((v_centro_arriba, anillos[s][-1], anillos[sn][-1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Plato_Pesaje", mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    obj.parent = parent
    asignar_suavizado(obj, usar_bevel=False)
    return obj


def crear_cable_poder(mat, col, parent):
    """Genera el cable negro trasero con conector y recorrido curvo."""
    # Conector trasero izquierdo
    crear_cilindro(
        "Conector_Cable", radio=0.0065, altura=0.016,
        loc=(-0.055, Y_ATRAS + 0.006, 0.024), mat=mat, col=col,
        parent=parent, rot=(math.radians(90), 0, 0), bevel=0.001
    )

    curve_data = bpy.data.curves.new("Cable_Alimentacion", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.0032
    curve_data.bevel_resolution = 6

    spline = curve_data.splines.new('NURBS')
    puntos = [
        (-0.055, 0.125, 0.024, 1.0),
        (-0.070, 0.150, 0.0032, 1.0),
        (-0.120, 0.140, 0.0032, 1.0),
        (-0.095, 0.175, 0.0032, 1.0),
        (0.020,  0.165, 0.0032, 1.0),
        (0.145,  0.140, 0.0032, 1.0),
        (0.165,  0.195, 0.0032, 1.0),
        (0.150,  0.300, 0.0032, 1.0),  # v1: sigue por el suelo hacia el enchufe
    ]
    dy = Y_ATRAS - 0.115  # el recorrido original suponía la cara trasera en y=0.115
    puntos = [(x, y + dy, z, w) for x, y, z, w in puntos]
    spline.points.add(len(puntos) - 1)
    for i, pt in enumerate(puntos):
        spline.points[i].co = pt
    spline.use_endpoint_u = True

    obj = bpy.data.objects.new("Cable_Alimentacion", curve_data)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    obj.parent = parent
    return obj


# ==========================================================
# ENSAMBLAJE PRINCIPAL
# ==========================================================
def construir_balanza():
    if LIMPIAR_ESCENA:
        limpiar_escena()

    col = obtener_coleccion("Balanza_Henkel")

    # Empty raíz para mover toda la balanza junta
    root = bpy.data.objects.new("Balanza_Root", None)
    col.objects.link(root)

    # Materiales
    # v1: gris azulado medido en la foto (sRGB ~175,185,200 -> lineal)
    mat_carcasa = material_plastico_sucio("Mat_Carcasa_Gris", (0.30, 0.37, 0.48, 1.0))
    mat_metal_tornillo = crear_material("Mat_Tornillo", (0.6, 0.6, 0.6, 1.0), metallic=1.0, roughness=0.35)
    mat_negro = crear_material("Mat_Panel_Negro", (0.04, 0.04, 0.045, 1.0), roughness=0.32)
    mat_goma = crear_material("Mat_Goma_Negra", (0.03, 0.03, 0.03, 1.0), roughness=0.72)
    mat_blanco = crear_material("Mat_Blanco", (0.90, 0.90, 0.90, 1.0), roughness=0.35)
    mat_franja = crear_material("Mat_Franja_GrisClaro", (0.78, 0.79, 0.78, 1.0), roughness=0.35)
    mat_pantalla = crear_material("Mat_Pantalla_Fondo", (0.04, 0.11, 0.07, 1.0), roughness=0.12)
    mat_led_verde = crear_material(
        "Mat_LED_Verde", (0.08, 0.85, 0.30, 1.0), roughness=0.2,
        emission_color=(0.10, 0.95, 0.35, 1.0), emission_strength=2.2
    )
    mat_btn_turquesa = crear_material("Mat_Boton_Turquesa", (0.05, 0.50, 0.45, 1.0), roughness=0.35)
    mat_btn_rojo = crear_material("Mat_Boton_Rojo", (0.72, 0.08, 0.08, 1.0), roughness=0.35)
    mat_acero = crear_material(
        "Mat_Acero_Plato", (0.68, 0.68, 0.67, 1.0),
        metallic=0.92, roughness=0.30, desgaste_metal=PLATO_CON_DESGASTE
    )
    mat_vidrio_nivel = crear_material(
        "Mat_Nivel_Vidrio", (0.45, 0.65, 0.55, 1.0),
        roughness=0.08, transmission=0.85
    )

    # 1. Carcasa principal
    crear_carcasa_principal(mat_carcasa, col, root)

    # 2. Sub-plataforma superior elevada
    crear_caja(
        "Subplataforma_Superior",
        dimensiones=(M["pad_ancho"], M["pad_fondo"], M["pad_alto"]),
        loc=(0.0, PAD_CY, Z_TOP + M["pad_alto"] / 2 - 0.0005),
        mat=mat_carcasa, col=col, parent=root, bevel=0.0025
    )

    # 3. Nivel de burbuja (esquina inferior derecha de la sub-plataforma)
    crear_cilindro(
        "Nivel_Aro", radio=0.0072, altura=0.0025,
        loc=(M["pad_ancho"] / 2 - M["nivel_margen"][0], PAD_Y0 + M["nivel_margen"][1], Z_TOP + M["pad_alto"] - 0.0005), mat=mat_negro, col=col, parent=root, bevel=0.0005
    )
    crear_cilindro(
        "Nivel_Vidrio", radio=0.0056, altura=0.0022,
        loc=(M["pad_ancho"] / 2 - M["nivel_margen"][0], PAD_Y0 + M["nivel_margen"][1], Z_TOP + M["pad_alto"] - 0.0005 + 0.0007), mat=mat_vidrio_nivel, col=col, parent=root
    )

    # 4. Soporte central y plato metálico de pesaje
    crear_cilindro(
        "Eje_Plato", radio=0.014, altura=0.008,
        loc=(0.0, PAD_CY, Z_TOP + M["pad_alto"] - 0.0005 + 0.003), mat=mat_negro, col=col, parent=root
    )
    if USAR_TEXTURAS_FOTO:
        mat_acero = material_plato(radio=M["plato_radio"] * 0.977, centro_y=PAD_CY)
    crear_plato_pesaje(mat_acero, col, root, centro_y=PAD_CY, base_z=Z_TOP + M["pad_alto"] - 0.0005 + 0.0065, radio=M["plato_radio"])

    # 5. Cuatro patas de goma
    px_, py_ = M["pata_xy"]
    for i, (px, py) in enumerate([(-px_, -py_), (px_, -py_), (-px_, py_), (px_, py_)]):
        crear_cilindro(
            f"Pata_Goma_{i+1}", radio=0.010, altura=0.008,
            loc=(px, py, 0.004), mat=mat_goma, col=col, parent=root, bevel=0.001
        )

    # 6. Panel frontal inclinado (coordenadas locales exactas sobre la cara inclinada)
    p2_y, p2_z = RAMPA_Y0, Z_LABIO
    p3_y, p3_z = RAMPA_Y1, Z_TOP
    panel_angle = math.atan2(p3_z - p2_z, p3_y - p2_y)

    panel_root = bpy.data.objects.new("Panel_Frontal_Root", None)
    # v2: la etiqueta no va centrada en la rampa sino cerca del labio
    largo_rampa = math.hypot(p3_y - p2_y, p3_z - p2_z)
    centro_et = M["etiqueta_desde_abajo"] + M["etiqueta"][1] / 2 + 0.002
    t = centro_et / largo_rampa
    panel_root.location = (0.0, p2_y + t * (p3_y - p2_y), p2_z + t * (p3_z - p2_z))
    panel_root.rotation_euler = (panel_angle, 0.0, 0.0)
    col.objects.link(panel_root)
    panel_root.parent = root

    # Marco plateado exterior y base negra del panel
    crear_caja("Panel_Borde_Blanco", (M["etiqueta"][0] + 0.004, M["etiqueta"][1] + 0.004, 0.0008), (0.0, 0.0, 0.0004), mat_blanco, col, panel_root, bevel=0.0003)
    if USAR_TEXTURAS_FOTO:
        # v1: una sola lámina con la etiqueta real; los botones son relieves que
        # reutilizan la misma proyección, así que muestran el botón de la foto.
        ancho_et, alto_et = M["etiqueta"]
        mat_et = material_etiqueta(panel_root, ancho_et, alto_et)
        crear_caja("Panel_Etiqueta", (ancho_et, alto_et, 0.0008), (0.0, 0.0, 0.0010), mat_et, col, panel_root)
        # Centros de los botones en la textura (u, v desde arriba) -> coords locales
        for nombre_b, u in [("Btn_UNIT", 0.684), ("Btn_PCS", 0.781), ("Btn_TARA", 0.877)]:
            bx, by = (u - 0.5) * ancho_et, (0.5 - 0.47) * alto_et
            crear_cilindro(f"{nombre_b}_Tapa", 0.0058, 0.0016, (bx, by, 0.0020), mat_et, col, panel_root,
                           segmentos=32, bevel=0.0005)
    else:
        construir_panel_geometrico(col, panel_root, mat_negro, mat_franja, mat_blanco,
                                   mat_pantalla, mat_led_verde, mat_btn_turquesa, mat_btn_rojo)

    # 7. Cable de alimentación trasero
    crear_cable_poder(mat_goma, col, root)

    # 7b. Tapa trasera con tornillos (v1)
    crear_tapa_trasera(mat_carcasa, mat_metal_tornillo, col, root, y_atras=Y_ATRAS)

    # 8. Escena de render opcional (suelo, luces y cámara)
    if AGREGAR_CAMARA_Y_LUCES:
        preparar_escena(col)


def construir_panel_geometrico(col, panel_root, mat_negro, mat_franja, mat_blanco,
                               mat_pantalla, mat_led_verde, mat_btn_turquesa, mat_btn_rojo):
    """Panel original del script v0 (texto y formas), sin texturas de foto."""
    crear_caja("Panel_Base_Negra",   (0.160, 0.066, 0.0008), (0.0, 0.0, 0.0010), mat_negro,  col, panel_root, bevel=0.0003)

    # Franja central gris claro
    crear_caja("Panel_Franja_Central", (0.156, 0.026, 0.0006), (0.0, 0.002, 0.0016), mat_franja, col, panel_root)

    # Texto superior
    crear_texto("Txt_Balanza", "BALANZA ELECTRONICA", (-0.074, 0.0235, 0.0016), 0.0052, mat_blanco, col, panel_root, align_x='LEFT')

    # Pantalla digital y dígitos 8.8.8.8.8.8
    crear_caja("Pantalla_Marco", (0.065, 0.021, 0.0006), (-0.039, 0.002, 0.0021), mat_pantalla, col, panel_root, bevel=0.0002)
    crear_texto("Pantalla_Digitos", "8.8.8.8.8.8", (-0.039, 0.002, 0.0026), 0.0108, mat_led_verde, col, panel_root)

    # Indicadores de unidad (g / oz)
    for nombre_u, lbl, uy in [("Ind_g", "g", 0.008), ("Ind_oz", "oz", -0.005)]:
        crear_cilindro(f"{nombre_u}_Dot", 0.0016, 0.0006, (-0.003, uy, 0.0021), mat_negro, col, panel_root, segmentos=16)
        crear_texto(f"{nombre_u}_Txt", lbl, (0.0005, uy, 0.0021), 0.0038, mat_negro, col, panel_root, align_x='LEFT')

    # Botones circulares (UNIT, PCS, CERO/TARA)
    botones = [
        ("Btn_UNIT", "UNIT", 0.021, mat_btn_turquesa, 0.0038),
        ("Btn_PCS",  "PCS",  0.039, mat_btn_turquesa, 0.0038),
        ("Btn_TARA", "CERO\nTARA", 0.057, mat_btn_rojo, 0.0029),
    ]
    for nombre_b, etiqueta, bx, mat_b, txt_sz in botones:
        crear_cilindro(f"{nombre_b}_Aro",  0.0072, 0.0014, (bx, 0.002, 0.0024), mat_negro, col, panel_root, segmentos=32)
        crear_cilindro(f"{nombre_b}_Tapa", 0.0060, 0.0020, (bx, 0.002, 0.0028), mat_b,     col, panel_root, segmentos=32, bevel=0.0006)
        crear_texto(f"{nombre_b}_Txt", etiqueta, (bx, 0.002, 0.0039), txt_sz, mat_blanco, col, panel_root)

    # Logo inferior HENKEL y etiqueta blanca
    crear_texto("Txt_Henkel", "HENKEL", (0.0, -0.019, 0.0016), 0.0085, mat_blanco, col, panel_root)
    crear_caja("Logo_Linea_Roja", (0.034, 0.0012, 0.0004), (0.003, -0.0145, 0.0016), mat_btn_rojo, col, panel_root)
    crear_caja("Etiqueta_Blanca", (0.044, 0.0045, 0.0004), (0.0, -0.028, 0.0016), mat_blanco, col, panel_root)


def apuntar(obj, objetivo=(0.0, 0.02, 0.04)):
    obj.rotation_euler = (Vector(objetivo) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def preparar_escena(col):
    """Suelo, mundo, luces y cámara. v1: luces más suaves y exposición controlada."""
    sc = bpy.context.scene
    mat_suelo = crear_material("Mat_Suelo_Ceramica", (0.60, 0.50, 0.40, 1.0), roughness=0.55)
    crear_caja("Suelo", (1.2, 1.2, 0.01), (0.0, 0.05, -0.005), mat_suelo, col)

    if sc.world is None:
        sc.world = bpy.data.worlds.new("Mundo")
    fondo = sc.world.node_tree.nodes.get("Background") if sc.world.node_tree else None
    if fondo:
        fondo.inputs["Color"].default_value = (0.55, 0.55, 0.58, 1.0)
        fondo.inputs["Strength"].default_value = 0.6
    else:
        sc.world.color = (0.33, 0.33, 0.35)
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = -0.3

    # Luz principal (arriba a la izquierda, como la ventana de la foto)
    luz_data = bpy.data.lights.new(name="Luz_Principal", type='AREA')
    luz_data.energy = 14.0
    luz_data.size = 0.6
    luz_obj = bpy.data.objects.new(name="Luz_Principal", object_data=luz_data)
    luz_obj.location = (-0.35, -0.30, 0.60)
    col.objects.link(luz_obj)
    apuntar(luz_obj)

    # Luz de relleno suave
    fill_data = bpy.data.lights.new(name="Luz_Relleno", type='AREA')
    fill_data.energy = 5.0
    fill_data.size = 0.8
    fill_obj = bpy.data.objects.new(name="Luz_Relleno", object_data=fill_data)
    fill_obj.location = (0.45, -0.25, 0.35)
    col.objects.link(fill_obj)
    apuntar(fill_obj)

    if True:
        # Cámara apuntando a la balanza
        cam_data = bpy.data.cameras.new("Camara_Balanza")
        cam_data.lens = 50
        cam_obj = bpy.data.objects.new("Camara_Balanza", cam_data)
        cam_obj.location = (0.0, -0.38, 0.30)
        direccion = Vector((0.0, 0.01, 0.04)) - cam_obj.location
        cam_obj.rotation_euler = direccion.to_track_quat('-Z', 'Y').to_euler()
        col.objects.link(cam_obj)
        bpy.context.scene.camera = cam_obj


if __name__ == "__main__":
    construir_balanza()
