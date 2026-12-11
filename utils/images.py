import base64
from PIL import Image
import io
import os


def image_to_base64(path):
    if not os.path.exists(path):
        return None

    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def guardar_firma_base64(firma_base64, ruta_salida):
    """
    Guarda una firma enviada en base64 como PNG
    """
    if not firma_base64:
        return None

    if firma_base64.startswith("data:image"):
        firma_base64 = firma_base64.split(",")[1]

    firma_bytes = base64.b64decode(firma_base64)
    imagen = Image.open(io.BytesIO(firma_bytes)).convert("RGBA")

    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    imagen.save(ruta_salida, "PNG")

    return ruta_salida
