"""Hoja de comparación de previas: foto real (+ vistas de referencia si hay) y las 6 vistas.

Uso:  python comun/hoja.py extintor/renders/v1
"""
import sys, json, os
from PIL import Image, ImageDraw, ImageOps

pref = sys.argv[1]
info = json.load(open(pref + "_ref.json", encoding="utf-8"))
T = 400


def cuadro(im):
    im = im.convert("RGB")
    im.thumbnail((T, T))
    c = Image.new("RGB", (T, T), (40, 40, 40))
    c.paste(im, ((T - im.width) // 2, (T - im.height) // 2))
    return c


def render(v):
    return cuadro(Image.open(f"{pref}_{v}.png"))


arriba = []
if info.get("foto"):
    f = ImageOps.exif_transpose(Image.open(info["foto"]))
    if info.get("recorte"):
        f = f.crop(tuple(info["recorte"]))
    arriba.append(("FOTO REAL", cuadro(f)))
arriba.append(("render: foto", render("foto")))
if info.get("vistas_referencia") and os.path.exists(info["vistas_referencia"]):
    arriba.append(("vistas de referencia", cuadro(Image.open(info["vistas_referencia"]))))
abajo = [(v, render(v)) for v in ["frontal", "lateral_der", "lateral_izq", "trasera", "superior"]]

hoja = Image.new("RGB", (T * 5, T * 2), "white")
d = ImageDraw.Draw(hoja)
for fila, items in enumerate([arriba, abajo]):
    for i, (t, im) in enumerate(items):
        hoja.paste(im, (i * T, fila * T))
        d.rectangle([i * T, fila * T, i * T + 8 + 7 * len(t), fila * T + 22], fill="black")
        d.text((i * T + 5, fila * T + 5), t, fill=(255, 220, 0))
hoja.save(pref + "_hoja.png")
print(pref + "_hoja.png")
