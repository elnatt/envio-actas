import html
import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def _config_correo():
    usuario = os.environ.get("EMAIL_USER", "").strip()
    contrasena = os.environ.get("EMAIL_PASSWORD", "").replace(" ", "")
    copia = os.environ.get(
        "EMAIL_CC", "equipo_soporte_aqp@utp.edu.pe"
    )
    copias = [c.strip() for c in copia.split(",") if c.strip()]

    if not usuario or not contrasena:
        raise RuntimeError(
            "Faltan las variables de entorno EMAIL_USER y EMAIL_PASSWORD"
        )

    return usuario, contrasena, copias


def enviar_pdf_por_correo(
    destinatario,
    pdf_bytes,
    rutas_fotos=None,
    acta="ENTREGA",
    hardware=None,
    accesorios=None,
    nombre="",
):
    usuario_correo, contrasena_correo, copia_correo = _config_correo()

    hardware = hardware or []
    accesorios = accesorios or {}
    acta = (acta or "ENTREGA").upper()

    # =========================
    # TEXTO SEGÚN ACTA
    # =========================
    if acta == "DEVOLUCION":
        titulo = "Acta de Devolución de Equipo"
        intro = "Se adjunta el acta de devolución del equipo asignado."
        texto_seguridad = (
            "Cadena de seguridad -- debe devolverse con la clave "
            "<strong>0000</strong>, caso contrario se aplicará la penalidad correspondiente."
        )
    else:
        titulo = "Acta de Entrega de Equipo"
        intro = "Se adjunta el acta de entrega del equipo asignado."
        texto_seguridad = (
            "Cadena de seguridad -- se entrega con la clave <strong>0000</strong>."
        )

    nombre_pdf = f"ACTA_{acta}.pdf"

    # =========================
    # ARMAR HTML DE EQUIPOS
    # =========================
    equipos_html = ""

    for idx, eq in enumerate(hardware, start=1):
        equipos_html += f"""
        <h4 style="margin-bottom:5px;">Activo {idx}</h4>
        <ul>
            <li><b>Tipo:</b> {html.escape(str(eq.get("tipo", "")))}</li>
            <li><b>Marca:</b> {html.escape(str(eq.get("marca", "")))}</li>
            <li><b>Modelo:</b> {html.escape(str(eq.get("modelo", "")))}</li>
            <li><b>Código:</b> {html.escape(str(eq.get("codigo", "")))}</li>
            <li><b>Serie:</b> {html.escape(str(eq.get("serie", "")))}</li>
            <li><b>Procesador:</b> {html.escape(str(eq.get("procesador", "")))}</li>
            <li><b>Memoria RAM:</b> {html.escape(str(eq.get("memoria", "")))}</li>
            <li><b>Disco:</b> {html.escape(str(eq.get("disco", "")))}</li>
        </ul>
        """

    # =========================
    # ARMAR ACCESORIOS
    # =========================
    accesorios_items = ""

    if accesorios.get("cargador"):
        accesorios_items += "<li>Cargador / Cables</li>"

    if accesorios.get("bateria"):
        accesorios_items += "<li>Batería</li>"

    if accesorios.get("maletin"):
        accesorios_items += "<li>Maletín</li>"

    if accesorios.get("red"):
        accesorios_items += "<li>Cable de red</li>"

    if accesorios.get("perifericos"):
        accesorios_items += "<li>Teclado y Mouse</li>"

    if accesorios.get("seguridad"):
        accesorios_items += f"<li>{texto_seguridad}</li>"

    bloque_accesorios = ""
    if accesorios_items:
        bloque_accesorios = f"""
        <p><strong>Accesorios incluidos:</strong></p>
        <ul>
            {accesorios_items}
        </ul>
        """

    # =========================
    # CUERPO HTML
    # =========================
    cuerpo_html = f"""
    <html>
    <body style="font-family: Arial, sans-serif; font-size: 14px; color: #333;">
        <p>Estimado(a) <strong>{html.escape(nombre)}</strong>,</p>

        <p>{intro}</p>

        <p><strong>Recomendaciones:</strong></p>
        <ul>
            <li>Mantener el equipo en buen estado evitando golpes y rayaduras.</li>
            <li>No personalizarlo con pegatinas o adhesivos.</li>
        </ul>

        <p>Ante cualquier inconveniente, comunicarse con
        <strong>Mesa de Ayuda TI</strong> al correo
        <a href="mailto:mesadeayuda@utp.edu.pe">mesadeayuda@utp.edu.pe</a>.
        </p>

        <p><strong>Datos del equipo:</strong></p>

        {equipos_html}

        {bloque_accesorios}

        <p style="margin-top:20px;">
            Saludos cordiales,<br>
            <b>Oficina de Soporte UTP Arequipa</b>
        </p>
    </body>
    </html>
    """

    # =========================
    # ARMAR CORREO
    # =========================
    destinatario = destinatario.strip().replace("\r", "").replace("\n", "")

    msg = MIMEMultipart()
    msg["From"] = usuario_correo
    msg["To"] = destinatario
    if copia_correo:
        msg["Cc"] = ", ".join(copia_correo)
    msg["Subject"] = titulo

    msg.attach(MIMEText(cuerpo_html, "html"))

    # =========================
    # ADJUNTAR PDF
    # =========================
    adjunto_pdf = MIMEApplication(pdf_bytes, _subtype="pdf")
    adjunto_pdf.add_header(
        "Content-Disposition", "attachment", filename=nombre_pdf
    )
    msg.attach(adjunto_pdf)

    # =========================
    # ADJUNTAR FOTOS
    # =========================
    if rutas_fotos:
        for ruta in rutas_fotos:
            if os.path.exists(ruta):
                with open(ruta, "rb") as f:
                    img = MIMEImage(f.read())
                    img.add_header(
                        "Content-Disposition",
                        "attachment",
                        filename=os.path.basename(ruta),
                    )
                    msg.attach(img)

    # =========================
    # ENVIAR
    # =========================
    destinatarios = [destinatario] + copia_correo

    try:
        timeout = int(os.environ.get("SMTP_TIMEOUT", "20"))
    except ValueError:
        timeout = 20

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=timeout) as servidor:
        servidor.starttls()
        servidor.login(usuario_correo, contrasena_correo)
        servidor.sendmail(usuario_correo, destinatarios, msg.as_string())
