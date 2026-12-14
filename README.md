# Envío de Actas

Aplicación web en Flask para generar actas de **entrega** y **devolución** de equipos de cómputo, firmarlas digitalmente y enviarlas por correo electrónico con el PDF y las fotos del equipo adjuntas.

## Características

- Formulario web con firma digital (canvas, compatible con mouse y pantalla táctil).
- Soporte para varios equipos en una misma acta.
- Generación de PDF de 2 páginas con el diseño institucional.
- Compresión automática de fotos en el navegador.
- Envío del acta y las fotos por Gmail SMTP.
- Compatible con el despliegue en Vercel.

## Tecnologías

- Python 3.12 + Flask
- Jinja2
- xhtml2pdf (generación del PDF, sin Chromium)
- Pillow (procesamiento de imágenes)
- Bootstrap 5 (formulario)

## Ejecutar en local

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Copia `.env.example` como `.env` y completa las credenciales:

```env
EMAIL_USER=tu_correo@gmail.com
EMAIL_PASSWORD=abcd efgh ijkl mnop
EMAIL_CC=equipo_soporte_aqp@utp.edu.pe
SMTP_TIMEOUT=20
```

> `EMAIL_PASSWORD` debe ser una **contraseña de aplicación** de Gmail, no la contraseña normal de la cuenta. Se genera en la configuración de seguridad de la cuenta de Google (verificación en dos pasos).

Ejecuta la aplicación:

```bash
python app.py
```

Abre `http://localhost:5000`.

## Desplegar en Vercel

1. Sube el proyecto a un repositorio de GitHub.
2. En [vercel.com/new](https://vercel.com/new), importa el repositorio.
3. Vercel detecta Flask automáticamente (gracias a `app.py`).
4. En **Settings > Environment Variables**, agrega:
   - `EMAIL_USER`
   - `EMAIL_PASSWORD`
   - `EMAIL_CC` (opcional)
5. Haz clic en **Deploy**.

También puedes desplegar desde la terminal:

```bash
npx vercel
npx vercel --prod
```

## Despliegue actual

- Repositorio: https://github.com/elnatt/envio-actas
- Aplicación: https://envioactas.vercel.app

Para actualizar producción desde la terminal:

```bash
npx vercel --prod
```

También puedes conectar el repositorio en Vercel para que cada push a `main` se despliegue automáticamente.

## Notas importantes

- Las fotos se comprimen en el navegador porque Vercel limita cada solicitud a ~4.5 MB. El formulario rechaza el envío si las fotos superan 3.2 MB después de comprimirlas.
- Los archivos temporales (firma y fotos) se guardan en `/tmp`, ya que en Vercel el resto del sistema de archivos es de solo lectura.
- El formulario espera la respuesta hasta 90 segundos y conserva todos los datos si hay un error, para reintentar sin volver a escribir.
- Si falla el envío de correo, el acta igual se descarga y el formulario avisa. El detalle queda registrado en los logs de Vercel.
- `SMTP_TIMEOUT` controla cuántos segundos espera el servidor a Gmail antes de devolver el acta con el correo marcado como fallido.
- Nunca subas tu archivo `.env` al repositorio.

## Estructura

```
app.py                  # Punto de entrada de Flask
routes/pdf_routes.py    # Rutas y lógica del formulario/acta
services/pdf_service.py # Generación del PDF con xhtml2pdf
services/image_service.py
templates/              # Formulario y plantilla del acta
utils/                  # Correo y manejo de imágenes
assets/                 # Logo y firma institucional
```
