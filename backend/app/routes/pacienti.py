from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.db import db, Pacient
from app.utils.cnp import validate_cnp

pacienti_bp = Blueprint("pacienti", __name__, url_prefix="/api/pacienti")


@pacienti_bp.route("", methods=["GET"])
@jwt_required()
def list_pacienti():
    """
    Lista pacienților medicului autentificat.
    Query params opționali: ?search=<text>  (caută după nume/prenume)
    """
    medic_id = int(get_jwt_identity())
    query = Pacient.query.filter_by(medic_id=medic_id)

    search = request.args.get("search", "").strip()
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Pacient.nume.ilike(pattern),
                Pacient.prenume.ilike(pattern),
            )
        )

    pacienti = query.order_by(Pacient.created_at.desc()).all()
    return jsonify([p.to_dict() for p in pacienti]), 200


@pacienti_bp.route("", methods=["POST"])
@jwt_required()
def create_pacient():
    medic_id = int(get_jwt_identity())
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON lipsă."}), 400

    nume = (data.get("nume") or "").strip()
    prenume = (data.get("prenume") or "").strip()
    cnp = (data.get("cnp") or "").strip()

    if not nume or not prenume or not cnp:
        return jsonify({"error": "Numele, prenumele și CNP-ul sunt obligatorii."}), 400

    if cnp:
        valid, err = validate_cnp(cnp)
        if not valid:
            return jsonify({"error": err}), 400
        existing = Pacient.query.filter_by(cnp=cnp).first()
        if existing:
            return jsonify({"error": "Există deja un pacient cu acest CNP."}), 409

    pacient = Pacient(
        medic_id=medic_id,
        nume=nume,
        prenume=prenume,
        cnp=cnp or None,
    )
    db.session.add(pacient)
    db.session.commit()

    return jsonify(pacient.to_dict()), 201


@pacienti_bp.route("/<int:pacient_id>", methods=["GET"])
@jwt_required()
def get_pacient(pacient_id: int):
    """Detalii pacient + lista investigațiilor (include_investigatii=True)."""
    medic_id = int(get_jwt_identity())
    pacient = Pacient.query.filter_by(id=pacient_id, medic_id=medic_id).first()
    if not pacient:
        return jsonify({"error": "Pacient negăsit."}), 404
    return jsonify(pacient.to_dict(include_investigatii=True)), 200


@pacienti_bp.route("/<int:pacient_id>", methods=["PUT"])
@jwt_required()
def update_pacient(pacient_id: int):
    """Actualizare date pacient."""
    medic_id = int(get_jwt_identity())
    pacient = Pacient.query.filter_by(id=pacient_id, medic_id=medic_id).first()
    if not pacient:
        return jsonify({"error": "Pacient negăsit."}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON lipsă."}), 400

    if "nume" in data:
        pacient.nume = data["nume"].strip()
    if "prenume" in data:
        pacient.prenume = data["prenume"].strip()
    if "cnp" in data:
        cnp = data["cnp"].strip()
        if cnp:
            valid, err = validate_cnp(cnp)
            if not valid:
                return jsonify({"error": err}), 400
            existing = Pacient.query.filter(Pacient.cnp == cnp, Pacient.id != pacient_id).first()
            if existing:
                return jsonify({"error": "Există deja un pacient cu acest CNP."}), 409
        pacient.cnp = cnp or None

    db.session.commit()
    return jsonify(pacient.to_dict()), 200


@pacienti_bp.route("/<int:pacient_id>", methods=["DELETE"])
@jwt_required()
def delete_pacient(pacient_id: int):
    medic_id = int(get_jwt_identity())
    pacient = Pacient.query.filter_by(id=pacient_id, medic_id=medic_id).first()
    if not pacient:
        return jsonify({"error": "Pacient negăsit."}), 404

    db.session.delete(pacient)
    db.session.commit()
    return jsonify({"message": "Pacient șters cu succes."}), 200
