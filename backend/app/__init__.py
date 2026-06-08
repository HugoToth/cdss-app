import os
import logging

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate

from app.config import Config
from app.models.db import db


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ---- Logging ----
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # ---- Extensions ----
    db.init_app(app)
    Migrate(app, db)
    JWTManager(app)
    CORS(app, origins=app.config["CORS_ORIGINS"], supports_credentials=True)

    # ---- Creare directoare ----
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ---- Blueprints ----
    from app.routes.auth import auth_bp
    from app.routes.pacienti import pacienti_bp
    from app.routes.investigatii import investigatii_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.models_info import models_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(pacienti_bp)
    app.register_blueprint(investigatii_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(models_bp)

    # ---- Încărcare modele ML la startup ----
    with app.app_context():
        from app.models.ml_models import load_all_models

        models_dir = app.config["MODELS_DIR"]
        if os.path.isdir(models_dir):
            load_all_models(models_dir)
        else:
            app.logger.warning(
                "Directorul modelelor ML nu există: %s - inferența nu va fi disponibilă.",
                models_dir,
            )

    # ---- Healthcheck ----
    @app.route("/", methods=["GET"])
    def healthcheck():
        return {
            "status": "ok",
            "service": "CDSS API",
        }        

    # ---- Error handlers ----
    @app.errorhandler(413)
    def too_large(e):
        return {"error": "Fișierul este prea mare. Limita este 16 MB."}, 413

    @app.errorhandler(404)
    def not_found(e):
        return {"error": "Resursa nu a fost găsită."}, 404

    @app.errorhandler(500)
    def internal_error(e):
        return {"error": "Eroare internă a serverului."}, 500

    return app
