"""Exporta cualquier objeto hecho con comun/utilidades.py a <objeto>/export/<nombre>.glb.

Uso (PowerShell, desde modelos_blender):
  blender -b --factory-startup --python comun\\exportar_glb.py -- extintor\\scripts\\extintor.py

Variables opcionales en el script del objeto:
  NOMBRE = "extintor"                 # nombre del .glb (por defecto, el del script)
  HORNEAR = ["Mat_Poste_Franjas"]     # materiales procedurales que se hornean a imagen
  def antes_de_exportar(): ...        # ajustes solo para la web (p. ej. recortar un cable)

Las texturas de foto ya van con UV desde el script, así que se exportan tal cual.
El horneado (DIFFUSE/COLOR, 1 muestra) tarda segundos; no es un render.
"""
import bpy, sys, os, runpy, time

args = sys.argv[sys.argv.index("--") + 1:]
SCRIPT = os.path.abspath(args[0])
BASE_OBJ = os.path.dirname(os.path.dirname(SCRIPT))
OUT = os.path.join(BASE_OBJ, "export")
TEX = os.path.join(BASE_OBJ, "texturas")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TEX, exist_ok=True)
t0 = time.time()

g = runpy.run_path(SCRIPT, run_name="objeto")
U = g["U"]
U.limpiar_escena()
g["construir"]()
if "antes_de_exportar" in g:
    g["antes_de_exportar"]()
NOMBRE = g.get("NOMBRE", os.path.splitext(os.path.basename(SCRIPT))[0])
sc = bpy.context.scene
vl = bpy.context.view_layer


vl.update()  # tras limpiar_escena la lista del view layer puede traer referencias viejas


def seleccionar(objs, activo=None):
    for o in list(vl.objects):
        if o is not None:
            o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = activo or objs[0]


conv = [o for o in sc.objects if o.type in {"MESH", "CURVE", "FONT"}]
seleccionar(conv)
bpy.ops.object.convert(target='MESH')


def material_simple(mat, imagen):
    nt = mat.node_tree
    viejo = nt.nodes.get("Principled BSDF")
    metal = viejo.inputs["Metallic"].default_value if viejo else 0.0
    rough = viejo.inputs["Roughness"].default_value if viejo else 0.5
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = imagen
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough


for nombre_mat in g.get("HORNEAR", []):
    mat = bpy.data.materials.get(nombre_mat)
    objs = [o for o in sc.objects if o.type == "MESH" and any(m == mat for m in o.data.materials)]
    if not mat or not objs:
        print("HORNEAR: sin objetos para", nombre_mat)
        continue
    seleccionar(objs)
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = vl.objects.active
    seleccionar([obj])
    # UV propia para el horneado (reemplaza la que tuviera)
    while obj.data.uv_layers:
        obj.data.uv_layers.remove(obj.data.uv_layers[0])
    obj.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
    bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new(f"{nombre_mat}_horneado", 1024, 1024)
    nodo = mat.node_tree.nodes.new("ShaderNodeTexImage")
    nodo.image = img
    mat.node_tree.nodes.active = nodo
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 1
    sc.cycles.device = 'CPU'
    sc.render.bake.use_pass_direct = False
    sc.render.bake.use_pass_indirect = False
    sc.render.bake.use_pass_color = True
    sc.render.bake.margin = 8
    tb = time.time()
    bpy.ops.object.bake(type='DIFFUSE')
    print(f"HORNEADO {nombre_mat} {time.time() - tb:.1f}s")
    img.filepath_raw = os.path.join(TEX, f"{nombre_mat}_horneado.png")
    img.file_format = 'PNG'
    img.save()
    material_simple(mat, img)

for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)

ruta = os.path.join(OUT, f"{NOMBRE}.glb")
bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', export_apply=True,
                          # AUTO: las JPEG siguen en JPEG y las PNG con alfa (logos) conservan la transparencia
                          export_image_format='AUTO', export_jpeg_quality=88, export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{NOMBRE}_export.blend"))
tris = 0
for o in sc.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
lo, hi = U.caja_envolvente()
dim = hi - lo
print(f"GLB {ruta} {os.path.getsize(ruta) / 1e6:.2f} MB, {tris} triángulos, "
      f"{dim.x * 100:.1f} x {dim.y * 100:.1f} x {dim.z * 100:.1f} cm, total {time.time() - t0:.1f}s")
