import argparse
from pathlib import Path


FORMATOS = {".jpg", ".jpeg", ".png", ".webp"}
ANCHO_MAXIMO = 4096
CALIDAD_WEBP = 85


def main():
    parser = argparse.ArgumentParser(
        description="Une las fotos de una estación y exporta una panorámica WebP."
    )
    parser.add_argument("carpeta", type=Path, help="Carpeta extraída de una estación.")
    args = parser.parse_args()

    carpeta = args.carpeta.resolve()
    if not carpeta.is_dir():
        parser.error(f"No se encontró la carpeta: {carpeta}")

    rutas = sorted(
        ruta for ruta in carpeta.iterdir()
        if ruta.is_file() and ruta.suffix.lower() in FORMATOS
    )
    if len(rutas) < 2:
        parser.error("Coloca al menos dos fotos con solapamiento en esa carpeta.")

    try:
        import cv2
        import numpy as np
    except ImportError:
        parser.exit(1, "Instala las dependencias con python -m pip install -r requirements.txt\n")

    fotos = []
    for ruta in rutas:
        # Leer los bytes admite rutas con tildes en Windows.
        datos = np.frombuffer(ruta.read_bytes(), dtype=np.uint8)
        foto = cv2.imdecode(datos, cv2.IMREAD_COLOR) if datos.size else None
        if foto is None:
            parser.exit(1, f"No se pudo leer la imagen: {ruta}\n")
        fotos.append(foto)

    print(f"Uniendo {len(fotos)} fotos de {carpeta.name}...", flush=True)
    stitcher = cv2.Stitcher.create(cv2.Stitcher_PANORAMA)
    estado, panorama = stitcher.stitch(fotos)
    if estado != cv2.Stitcher_OK:
        parser.exit(
            1,
            f"OpenCV no pudo unir las fotos (código {estado}). "
            "Revisa el solapamiento y usa tomas del mismo punto.\n",
        )

    alto, ancho = panorama.shape[:2]
    if ancho > ANCHO_MAXIMO:
        alto_reducido = max(1, round(alto * ANCHO_MAXIMO / ancho))
        panorama = cv2.resize(
            panorama, (ANCHO_MAXIMO, alto_reducido), interpolation=cv2.INTER_AREA
        )

    ok, contenido = cv2.imencode(
        ".webp", panorama, [cv2.IMWRITE_WEBP_QUALITY, CALIDAD_WEBP]
    )
    if not ok:
        parser.exit(1, "No se pudo exportar la panorámica en WebP.\n")

    directorio_salida = Path(__file__).resolve().parent / "panoramas"
    directorio_salida.mkdir(exist_ok=True)
    salida = directorio_salida / f"{carpeta.name}.webp"
    if salida in rutas:
        parser.exit(1, "Escoge otra carpeta de entrada para conservar la foto original.\n")
    salida.write_bytes(contenido.tobytes())

    alto, ancho = panorama.shape[:2]
    print(f"Guardada: {salida} ({ancho} × {alto} px).")
    print("Abre la imagen para revisar las uniones y la cobertura de la estación.")


if __name__ == "__main__":
    main()
