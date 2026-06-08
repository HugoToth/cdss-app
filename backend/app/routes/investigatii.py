import os
import uuid

from flask import Blueprint, request, jsonify, current_app, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.db import db, Pacient, Investigatie
from app.models.ml_models import get_model, MODEL_REGISTRY
from app.utils.inference import load_and_preprocess_image, run_inference

investigatii_bp = Blueprint("investigatii", __name__, url_prefix="/api/investigatii")

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@investigatii_bp.route("", methods=["POST"])
@jwt_required()
def create_investigatie():
    """
    Creare investigație nouă: upload imagine + inferență AI.
    Expects multipart/form-data cu:
      - imagine (file)
      - pacient_id (int)
      - tip_analiza (str) — default 'melanom'
      - model (str) — cheie model
      - threshold (float) — default 0.5
    """
    medic_id = int(get_jwt_identity())

    # --- Validare câmpuri ---
    pacient_id = request.form.get("pacient_id", type=int)
    if not pacient_id:
        return jsonify({"error": "pacient_id este obligatoriu."}), 400

    pacient = Pacient.query.filter_by(id=pacient_id, medic_id=medic_id).first()
    if not pacient:
        return jsonify({"error": "Pacient negăsit sau nu aparține medicului autentificat."}), 404

    tip_analiza = request.form.get("tip_analiza", "melanom").strip()
    model_key = request.form.get("model", "melanom-vres").strip()
    threshold = request.form.get("threshold", 0.5, type=float)

    if threshold < 0.1 or threshold > 0.9:
        return jsonify({"error": "Threshold-ul trebuie să fie între 0.1 și 0.9."}), 400

    # Verifică modelul
    valid_keys = [m["key"] for m in MODEL_REGISTRY]
    if model_key not in valid_keys:
        return jsonify({"error": f"Model necunoscut. Opțiuni: {valid_keys}"}), 400

    model = get_model(model_key)
    if model is None:
        return jsonify({"error": f"Modelul {model_key} nu este încărcat pe server."}), 503

    # --- Imagine ---
    if "imagine" not in request.files:
        return jsonify({"error": "Câmpul 'imagine' (fișier) este obligatoriu."}), 400

    file = request.files["imagine"]
    if file.filename == "" or not _allowed_file(file.filename):
        return jsonify({"error": "Formatul imaginii trebuie să fie JPG sau PNG."}), 400

    # Preprocess imagine
    image_array = load_and_preprocess_image(file)

    # Salvare fișier pe disk
    ext = file.filename.rsplit(".", 1)[1].lower()
    inv_uuid = uuid.uuid4().hex[:12]
    relative_dir = os.path.join(str(pacient_id))
    abs_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], relative_dir)
    os.makedirs(abs_dir, exist_ok=True)

    filename = f"{inv_uuid}.{ext}"
    filepath = os.path.join(abs_dir, filename)
    file.save(filepath)

    imagine_cale = os.path.join(relative_dir, filename)  # path relativ stocat în DB

    # --- Inferență ---
    entry = next(m for m in MODEL_REGISTRY if m["key"] == model_key)
    result = run_inference(
        model, image_array, entry["class_names"],
        threshold=threshold, temperature=entry["temperature"]
    )

    # --- Salvare în DB ---
    investigatie = Investigatie(
        pacient_id=pacient_id,
        tip_analiza=tip_analiza,
        imagine_cale=imagine_cale,
        model_folosit=model_key,
        threshold=threshold,
        rezultat_ai=result["rezultat_ai"],
        confidence=result["confidence"],
        inference_time_ms=result["inference_time_ms"],
    )
    db.session.add(investigatie)
    db.session.commit()

    response = investigatie.to_dict()
    for key, value in result.items():
        if key.startswith("prob_"):
            response[key] = value
    return jsonify(response), 201


@investigatii_bp.route("/<int:inv_id>", methods=["GET"])
@jwt_required()
def get_investigatie(inv_id: int):
    """Detalii investigație (doar dacă aparține pacientului medicului logat)."""
    medic_id = int(get_jwt_identity())
    inv = (
        db.session.query(Investigatie)
        .join(Pacient)
        .filter(Investigatie.id == inv_id, Pacient.medic_id == medic_id)
        .first()
    )
    if not inv:
        return jsonify({"error": "Investigație negăsită."}), 404
    return jsonify(inv.to_dict()), 200


@investigatii_bp.route("/<int:inv_id>", methods=["PATCH"])
@jwt_required()
def update_nota(inv_id: int):
    """Actualizare nota doctorului."""
    medic_id = int(get_jwt_identity())
    inv = (
        db.session.query(Investigatie)
        .join(Pacient)
        .filter(Investigatie.id == inv_id, Pacient.medic_id == medic_id)
        .first()
    )
    if not inv:
        return jsonify({"error": "Investigație negăsită."}), 404

    data = request.get_json(silent=True)
    if data and "nota_doctor" in data:
        inv.nota_doctor = data["nota_doctor"]
        db.session.commit()

    return jsonify(inv.to_dict()), 200


@investigatii_bp.route("/imagine/<path:imagine_cale>", methods=["GET"])
def serve_imagine(imagine_cale: str):
    """Servește imaginea uploadată (protejată prin JWT)."""
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    directory = os.path.join(upload_folder, os.path.dirname(imagine_cale))
    filename = os.path.basename(imagine_cale)

    if not os.path.isfile(os.path.join(directory, filename)):
        return jsonify({"error": "Imaginea nu a fost găsită."}), 404

    return send_from_directory(directory, filename)
