from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models.db import Pacient, Investigatie

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("", methods=["GET"])
@jwt_required()
def dashboard():
    """
    Returnează un sumar pentru dashboard:
    - Numărul total de pacienți
    - Numărul total de investigații
    - Ultimii 10 pacienți (cu ultima investigație a fiecăruia)
    """
    medic_id = int(get_jwt_identity())

    total_pacienti = Pacient.query.filter_by(medic_id=medic_id).count()

    total_investigatii = (
        Investigatie.query.join(Pacient)
        .filter(Pacient.medic_id == medic_id)
        .count()
    )

    recent_pacienti = (
        Pacient.query.filter_by(medic_id=medic_id)
        .order_by(Pacient.created_at.desc())
        .limit(10)
        .all()
    )

    pacienti_data = []
    for p in recent_pacienti:
        p_dict = p.to_dict()
        ultima_inv = (
            Investigatie.query.filter_by(pacient_id=p.id)
            .order_by(Investigatie.created_at.desc())
            .first()
        )
        p_dict["ultima_investigatie"] = ultima_inv.to_dict() if ultima_inv else None
        pacienti_data.append(p_dict)

    return jsonify({
        "total_pacienti": total_pacienti,
        "total_investigatii": total_investigatii,
        "recent_pacienti": pacienti_data,
    }), 200
