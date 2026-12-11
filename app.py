import os

from dotenv import load_dotenv
from flask import Flask

load_dotenv()

from routes.pdf_routes import pdf_bp  # noqa: E402


def create_app():
    app = Flask(__name__)
    # Vercel limita el cuerpo de las solicitudes a ~4.5 MB.
    app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024
    app.register_blueprint(pdf_bp)
    return app


app = create_app()  # Necesario para Vercel / Gunicorn

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
