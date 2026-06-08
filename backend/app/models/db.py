from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Medic(db.Model):
    __tablename__ = "medici"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    nume = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    pacienti = db.relationship(
        "Pacient", backref="medic", lazy="dynamic", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "nume": self.nume,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Pacient(db.Model):
    __tablename__ = "pacienti"

    id = db.Column(db.Integer, primary_key=True)
    medic_id = db.Column(
        db.Integer, db.ForeignKey("medici.id", ondelete="CASCADE"), nullable=False, index=True
    )
    nume = db.Column(db.String(255), nullable=False)
    prenume = db.Column(db.String(255), nullable=False)
    cnp = db.Column(db.String(13), unique=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    investigatii = db.relationship(
        "Investigatie", backref="pacient", lazy="dynamic", cascade="all, delete-orphan"
    )

    # --------------- CNP helpers ---------------
    @property
    def sex(self) -> str | None:
        """Deduce sexul din primul caracter al CNP-ului.
        1,3,5 → M (masculin)  |  2,4,6 → F (feminin)
        """
        if not self.cnp or len(self.cnp) < 1:
            return None
        return "M" if self.cnp[0] in "135" else "F"

    @property
    def data_nasterii(self) -> str | None:
        """Returnează data nașterii ca string YYYY-MM-DD, dedusă din CNP."""
        if not self.cnp or len(self.cnp) < 7:
            return None
        s = self.cnp[0]
        yy = self.cnp[1:3]
        mm = self.cnp[3:5]
        dd = self.cnp[5:7]
        if s in "12":
            year = 1900 + int(yy)
        elif s in "34":
            year = 1800 + int(yy)
        elif s in "56":
            year = 2000 + int(yy)
        else:
            year = 2000 + int(yy)
        return f"{year}-{mm}-{dd}"

    @property
    def varsta(self) -> int | None:
        """Calculează vârsta curentă pe baza CNP-ului."""
        dn = self.data_nasterii
        if not dn:
            return None
        from datetime import date

        try:
            born = date.fromisoformat(dn)
        except ValueError:
            return None
        today = date.today()
        return today.year - born.year - ((today.month, today.day) < (born.month, born.day))

    def to_dict(self, include_investigatii: bool = False):
        d = {
            "id": self.id,
            "medic_id": self.medic_id,
            "nume": self.nume,
            "prenume": self.prenume,
            "cnp": self.cnp,
            "sex": self.sex,
            "varsta": self.varsta,
            "data_nasterii": self.data_nasterii,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_investigatii:
            d["investigatii"] = [
                inv.to_dict()
                for inv in self.investigatii.order_by(Investigatie.created_at.desc()).all()
            ]
        return d


class Investigatie(db.Model):
    __tablename__ = "investigatii"

    id = db.Column(db.Integer, primary_key=True)
    pacient_id = db.Column(
        db.Integer,
        db.ForeignKey("pacienti.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tip_analiza = db.Column(db.String(100), nullable=False)  # 'melanom' etc.
    imagine_cale = db.Column(db.String(500), nullable=False)
    model_folosit = db.Column(db.String(100), nullable=False)
    threshold = db.Column(db.Float, nullable=False, default=0.3)
    rezultat_ai = db.Column(db.String(50), nullable=False)  # 'benign' / 'malignant'
    confidence = db.Column(db.Float, nullable=False)
    inference_time_ms = db.Column(db.Float)
    nota_doctor = db.Column(db.Text)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "pacient_id": self.pacient_id,
            "tip_analiza": self.tip_analiza,
            "imagine_cale": self.imagine_cale,
            "model_folosit": self.model_folosit,
            "threshold": self.threshold,
            "rezultat_ai": self.rezultat_ai,
            "confidence": self.confidence,
            "inference_time_ms": self.inference_time_ms,
            "nota_doctor": self.nota_doctor,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
