"""Previas rápidas (EEVEE) de cualquier objeto hecho con comun/utilidades.py.

Uso (PowerShell, desde modelos_blender):
  blender -b --factory-startup --python comun\\previa.py -- extintor\\scripts\\extintor.py extintor\\renders\\v1
  python comun\\hoja.py extintor\\renders\\v1

El script del objeto debe definir construir() y, opcionalmente, REFERENCIA = dict(
  foto="referencias/xxx.jpg", recorte=(x0, y0, x1, y1), vista=(azimut°, elevación°)).
Nunca usa Cycles: cada vista tarda ~1 s (el primer render compila shaders).
"""
import bpy, sys, os, time, json, runpy, math
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
script, prefijo = os.path.abspath(args[0]), os.path.abspath(args[1])
RES = int(args[2]) if len(args) > 2 else 600
os.makedirs(os.path.dirname(prefijo), exist_ok=True)

g = runpy.run_path(script, run_name="objeto")
U = g["U"]
U.limpiar_escena()
t0 = time.time()
g["construir"]()
print(f"CONSTRUIR {time.time() - t0:.2f}s")

lo, hi = U.caja_envolvente()
centro = (lo + hi) / 2
tam = max((hi - lo).length, 0.05)
sc = bpy.context.scene
col = U.coleccion("Escena_Previa")

# suelo, mundo y luces (proporcionales al tamaño del objeto)
suelo = U.material("Mat_Suelo_Previa", (0.55, 0.52, 0.48, 1.0), roughness=0.6)
U.caja("Suelo_Previa", (tam * 8, tam * 8, 0.002), (centro.x, centro.y, -0.001), suelo, col)
if sc.world is None:
    sc.world = bpy.data.worlds.new("Mundo")
fondo = sc.world.node_tree.nodes.get("Background") if sc.world.node_tree else None
if fondo:
    fondo.inputs["Color"].default_value = (0.55, 0.55, 0.58, 1.0)
    fondo.inputs["Strength"].default_value = 0.7
sc.view_settings.view_transform = 'AgX'
sc.view_settings.exposure = -0.3


def apuntar(obj, objetivo):
    obj.rotation_euler = (Vector(objetivo) - obj.location).to_track_quat('-Z', 'Y').to_euler()


for nombre, pos, energia, size in [("Luz_Principal", (-1.2, -1.0, 2.0), 14.0, 0.6),
                                   ("Luz_Relleno", (1.5, -0.8, 1.1), 5.0, 0.8),
                                   ("Luz_Contra", (0.3, 1.5, 1.4), 4.0, 0.6)]:
    ld = bpy.data.lights.new(nombre, 'AREA')
    k = tam / 0.32  # las energías se calibraron con la balanza (~0,32 m)
    ld.energy = energia * k * k
    ld.size = size * k
    lo_ = bpy.data.objects.new(nombre, ld)
    lo_.location = centro + Vector(pos) * k
    col.objects.link(lo_)
    apuntar(lo_, centro)

cam_data = bpy.data.cameras.new("Cam_Previa")
cam_data.lens = 50
cam = bpy.data.objects.new("Cam_Previa", cam_data)
col.objects.link(cam)
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 16
except AttributeError:
    pass
sc.render.resolution_x = sc.render.resolution_y = RES

ref = g.get("REFERENCIA", {})
az_foto, el_foto = ref.get("vista", (0.0, 35.0))
dist = tam * 1.9
VISTAS = {  # azimut 0 = frente (-Y), positivo hacia +X ; elevación en grados
    "foto": (az_foto, el_foto),
    "frontal": (0, 15),
    "lateral_der": (90, 12),
    "lateral_izq": (-90, 12),
    "trasera": (180, 15),
    "superior": (0, 89),
}
for nombre, (az, el) in VISTAS.items():
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = centro + d * dist
    apuntar(cam, centro)
    sc.render.filepath = f"{prefijo}_{nombre}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {nombre} {time.time() - t:.1f}s")

# datos para hoja.py (corre fuera de Blender, con PIL)
base_obj = os.path.dirname(os.path.dirname(script))
info = {"foto": os.path.join(base_obj, ref["foto"]) if "foto" in ref else None,
        "recorte": ref.get("recorte"),
        "vistas_referencia": os.path.join(base_obj, ref["vistas_referencia"]) if "vistas_referencia" in ref else None}
with open(prefijo + "_ref.json", "w", encoding="utf-8") as f:
    json.dump(info, f)
print("Hoja: python comun/hoja.py", prefijo)
