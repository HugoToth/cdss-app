from flask import Blueprint, jsonify

from app.models.ml_models import get_registry_info

models_bp = Blueprint("models_info", __name__, url_prefix="/api/models")


@models_bp.route("", methods=["GET"])
def list_models():
    """Returnează lista modelelor disponibile cu metadate."""
    return jsonify(get_registry_info()), 200
