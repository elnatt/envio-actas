import os

from PIL import Image as PILImage, ImageOps


def procesar_fotos(fotos, output_dir):
    """Guarda y comprime las fotos del equipo en un directorio temporal."""
    rutas = []
    os.makedirs(output_dir, exist_ok=True)

    for i, foto in enumerate(fotos):
        if not foto or not foto.filename:
            continue

        ruta = os.path.join(output_dir, f"foto_equipo_{i + 1}.jpg")

        try:
            imagen = PILImage.open(foto)
            imagen = ImageOps.exif_transpose(imagen)

            ancho, alto = imagen.size
            if alto > ancho:
                imagen = imagen.rotate(-90, expand=True)

            imagen = imagen.convert("RGB")
            imagen.thumbnail((1024, 1024))
            imagen.save(ruta, "JPEG", quality=70, optimize=True)
        except Exception:
            # Si una foto no se puede procesar, no se bloquea el acta.
            continue

        rutas.append(ruta)

    return rutas
