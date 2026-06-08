from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import bcrypt

from app.models.db import db, Medic

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON lipsă."}), 400

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    nume = (data.get("nume") or "").strip()

    if not email or not password or not nume:
        return jsonify({"error": "Câmpurile email, password și nume sunt obligatorii."}), 400

    if len(password) < 6:
        return jsonify({"error": "Parola trebuie să aibă cel puțin 6 caractere."}), 400

    if Medic.query.filter_by(email=email).first():
        return jsonify({"error": "Există deja un cont cu acest email."}), 409

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    medic = Medic(email=email, password_hash=password_hash, nume=nume)
    db.session.add(medic)
    db.session.commit()

    token = create_access_token(identity=str(medic.id))

    return jsonify({"message": "Cont creat cu succes.", "token": token, "medic": medic.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON lipsă."}), 400

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    medic = Medic.query.filter_by(email=email).first()
    if not medic or not bcrypt.checkpw(password.encode("utf-8"), medic.password_hash.encode("utf-8")):
        return jsonify({"error": "Email sau parolă incorectă."}), 401

    token = create_access_token(identity=str(medic.id))
    return jsonify({"token": token, "medic": medic.to_dict()}), 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    # Cu JWT stateless nu e nevoie de invalidare server-side.
    # Frontend-ul pur și simplu șterge token-ul.
    return jsonify({"message": "Deconectare reușită."}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Returnează datele medicului autentificat."""
    medic_id = int(get_jwt_identity())
    medic = db.session.get(Medic, medic_id)
    if not medic:
        return jsonify({"error": "Medic negăsit."}), 404
    return jsonify(medic.to_dict()), 200
