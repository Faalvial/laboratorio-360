"""Exporta la balanza a export/balanza.glb para la web (PC4).

Uso (PowerShell, desde modelos_blender/balanza):
  blender -b --factory-startup --python scripts\\exportar_glb.py -- scripts\\balanza_v2.py

glTF no entiende nodos procedurales ni coordenadas "Object", así que:
  1. Convierte todo a malla (aplica bevels, curvas del cable).
  2. Genera UVs por proyección para la etiqueta, los botones y el plato
     (misma proyección que usan los materiales en Blender).
  3. Une las piezas de plástico, les hace UV automático y hornea su color
     (con la suciedad) a una imagen de 1024 px. Horneado DIFFUSE/COLOR con
     1 muestra: tarda segundos, no es un render.
  4. Crea la máscara de emisión del display con numpy.
  5. Reemplaza los materiales por versiones simples (Principled + imagen) y exporta.
"""
import bpy, bmesh, sys, os, runpy, time
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
SCRIPT = os.path.abspath(args[0])
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(BASE, "texturas")
OUT = os.path.join(BASE, "export")
os.makedirs(OUT, exist_ok=True)
t0 = time.time()

# --- 1. Construir sin suelo, luces ni cámara
g = runpy.run_path(SCRIPT, run_name="balanza")
construir = g["construir_balanza"]
construir.__globals__["AGREGAR_CAMARA_Y_LUCES"] = False
construir.__globals__["USAR_TEXTURAS_FOTO"] = True
construir()
M = construir.__globals__["M"]
PAD_CY = construir.__globals__["PAD_CY"]
ANCHO_ET, ALTO_ET = M["etiqueta"]
R_PLATO = M["plato_radio"] * 0.977

sc = bpy.context.scene
vl = bpy.context.view_layer
panel_root = bpy.data.objects["Panel_Frontal_Root"]

def seleccionar(objs, activo=None):
    for o in vl.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = activo or objs[0]

# Cable más corto para la web: si no, el visor encuadra también el tramo del suelo
# y la balanza queda pequeña. CABLE_FRACCION = 1.0 lo deja completo.
CABLE_FRACCION = 0.45
cable = bpy.data.objects.get("Cable_Alimentacion")
if cable:
    cable.data.bevel_factor_mapping_end = 'SPLINE'
    cable.data.bevel_factor_end = CABLE_FRACCION

convertibles = [o for o in sc.objects if o.type in {"MESH", "CURVE", "FONT"}]
seleccionar(convertibles)
bpy.ops.object.convert(target='MESH')
mallas = [o for o in sc.objects if o.type == "MESH"]


def uv_por_proyeccion(obj, funcion):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    mw = obj.matrix_world
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = funcion(co)


# --- 2. UVs proyectadas
inv_panel = panel_root.matrix_world.inverted()
def uv_etiqueta(co):
    p = inv_panel @ co
    return (p.x / ANCHO_ET + 0.5, p.y / ALTO_ET + 0.5)
def uv_plato(co):
    return (co.x / (2 * R_PLATO) + 0.5, (co.y - PAD_CY) / (2 * R_PLATO) + 0.5)

for o in mallas:
    nombres = {m.name for m in o.data.materials if m}
    if "Mat_Etiqueta_Foto" in nombres:
        uv_por_proyeccion(o, uv_etiqueta)
    elif "Mat_Plato_Foto" in nombres:
        uv_por_proyeccion(o, uv_plato)

# --- 3. Plástico: unir, UV automático y hornear el color
plastico = [o for o in mallas if o.data.materials and o.data.materials[0].name == "Mat_Carcasa_Gris"]
carcasa = bpy.data.objects["Carcasa_Principal"]
seleccionar(plastico, carcasa)
bpy.ops.object.join()
carcasa.name = "Carcasa"
seleccionar([carcasa])
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
bpy.ops.object.mode_set(mode='OBJECT')

TAM = 1024
img_bake = bpy.data.images.new("carcasa_color", TAM, TAM)
mat_c = carcasa.data.materials[0]
nodo_bake = mat_c.node_tree.nodes.new("ShaderNodeTexImage")
nodo_bake.image = img_bake
mat_c.node_tree.nodes.active = nodo_bake

sc.render.engine = 'CYCLES'
sc.cycles.samples = 1
sc.cycles.device = 'CPU'
sc.render.bake.use_pass_direct = False
sc.render.bake.use_pass_indirect = False
sc.render.bake.use_pass_color = True
sc.render.bake.margin = 8
tb = time.time()
bpy.ops.object.bake(type='DIFFUSE')
print(f"HORNEADO {time.time() - tb:.1f}s")
img_bake.filepath_raw = os.path.join(TEX, "carcasa_color.png")
img_bake.file_format = 'PNG'
img_bake.save()

# --- 4. Máscara de emisión del display (verde dominante), como en Blender
img_et = bpy.data.images.load(os.path.join(TEX, "etiqueta_panel.png"), check_existing=True)
w, h = img_et.size
px = np.array(img_et.pixels[:], dtype=np.float32).reshape(h, w, 4)
rgb = px[..., :3]
mascara = np.clip(rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]), 0, 1)
mascara = np.clip(mascara * 4.0, 0, 1)[..., None]
emision = np.concatenate([rgb * mascara, np.ones((h, w, 1), np.float32)], axis=2)
img_em = bpy.data.images.new("etiqueta_emision", w, h)
img_em.pixels[:] = emision.ravel()
img_em.filepath_raw = os.path.join(TEX, "etiqueta_emision.png")
img_em.file_format = 'PNG'
img_em.save()

# --- 5. Materiales simples para glTF
def material_simple(mat, imagen, metallic=0.0, roughness=0.5, emision=None, fuerza=1.0):
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = imagen
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emision is not None:
        te = nt.nodes.new("ShaderNodeTexImage")
        te.image = emision
        nt.links.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = fuerza

material_simple(mat_c, img_bake, roughness=0.55)
material_simple(bpy.data.materials["Mat_Etiqueta_Foto"], img_et, roughness=0.35,
                emision=img_em, fuerza=1.5)
img_plato = bpy.data.images.load(os.path.join(TEX, "plato.png"), check_existing=True)
material_simple(bpy.data.materials["Mat_Plato_Foto"], img_plato, metallic=0.55, roughness=0.5)

# Borrar materiales que ya nadie usa (los del panel geométrico)
for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)

# --- 6. Exportar
ruta = os.path.join(OUT, "balanza.glb")
bpy.ops.export_scene.gltf(
    filepath=ruta,
    export_format='GLB',
    export_apply=True,
    export_image_format='JPEG',
    export_jpeg_quality=88,
    export_yup=True,
)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "balanza_export.blend"))
tris = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in sc.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
print(f"GLB {ruta} {os.path.getsize(ruta) / 1e6:.2f} MB, {tris} triángulos, total {time.time() - t0:.1f}s")
