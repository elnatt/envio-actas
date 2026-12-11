import logging
import os
import shutil
import tempfile
from datetime import datetime
from io import BytesIO

from flask import Blueprint, render_template, request, send_file

from services.image_service import procesar_fotos
from services.pdf_service import generar_pdf
from utils.email import enviar_pdf_por_correo
from utils.images import guardar_firma_base64, image_to_base64

logger = logging.getLogger(__name__)

pdf_bp = Blueprint("pdf", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(BASE_DIR, "assets")


@pdf_bp.route("/")
def formulario():
    return render_template("formulario.html")


@pdf_bp.route("/pdf", methods=["POST"])
def generar_pdf_route():
    acta = (request.form.get("acta") or "ENTREGA").upper()
    usuario = request.form.get("usuario", "")
    cargo = request.form.get("cargo", "")
    gerencia = request.form.get("gerencia", "")
    sede = request.form.get("sede", "")
    anexo = request.form.get("anexo", "")
    correo = (request.form.get("correo") or "").strip()
    ticket = request.form.get("ticket", "")

    accesorios_form = request.form.getlist("accesorios")
    fecha = datetime.now().strftime("%d/%m/%Y")

    campos = [
        "tipo", "marca", "modelo", "codigo", "serie", "procesador",
        "memoria", "disco",
    ]
    listas = {c: request.form.getlist(f"{c}[]") for c in campos}
    hardware = [
        {c: listas[c][i] for c in campos}
        for i in range(len(listas["codigo"]))
    ]

    software = [
        "Windows 11 Pro", "Office 365", "Kaspersky Antivirus",
        "FortiClient VPN", "Google Chrome", "VLC Media Player",
    ]

    accesorios = {
        k: k in accesorios_form
        for k in [
            "cargador", "seguridad", "bateria", "maletin", "red",
            "perifericos",
        ]
    }

    # En Vercel el sistema de archivos es de solo lectura, excepto /tmp.
    # Usamos un directorio temporal unico por solicitud.
    tmp_dir = tempfile.mkdtemp(prefix="acta_")

    try:
        firma_base64 = request.form.get("firma")
        firma_path = os.path.join(tmp_dir, "firma_cliente.png")
        guardar_firma_base64(firma_base64, firma_path)

        data = {
            "acta": acta,
            "usuario": usuario,
            "cargo": cargo,
            "gerencia": gerencia,
            "sede": sede,
            "anexo": anexo,
            "correo": correo,
            "ticket": ticket,
            "fecha": fecha,
            "hardware": hardware,
            "software": software,
            "accesorios": accesorios,
            "logo": image_to_base64(os.path.join(ASSETS, "logo.png")),
            "firma_roger": image_to_base64(
                os.path.join(ASSETS, "firma_roger.png")
            ),
            "firma_cliente": image_to_base64(firma_path),
        }

        pdf_bytes = generar_pdf("acta.html", data)
        rutas_fotos = procesar_fotos(
            request.files.getlist("foto_equipo"), tmp_dir
        )

        if correo:
            try:
                enviar_pdf_por_correo(
                    destinatario=correo,
                    pdf_bytes=pdf_bytes,
                    rutas_fotos=rutas_fotos,
                    acta=acta,
                    hardware=hardware,
                    accesorios=accesorios,
                    nombre=usuario,
                )
                logger.info("Acta %s enviada a %s", acta, correo)
            except Exception:
                # El acta igual se descarga aunque falle el envio de correo.
                logger.exception("No se pudo enviar el acta por correo")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"ACTA_{acta}.pdf",
    )
