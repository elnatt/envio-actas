import os
from io import BytesIO

from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(BASE_DIR, "..", "templates")


def generar_pdf(template_name, data):
    """Genera un PDF a partir de una plantilla HTML (compatible con Vercel)."""
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=True,
    )
    template = env.get_template(template_name)
    html = template.render(**data)

    resultado = BytesIO()
    estado = pisa.CreatePDF(
        src=html,
        dest=resultado,
        encoding="utf-8",
    )

    if estado.err:
        raise RuntimeError(f"Error generando el PDF (codigo {estado.err})")

    return resultado.getvalue()
