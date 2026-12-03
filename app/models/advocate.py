"""Advocate profile model."""

from app.extensions import db
from app.models.admin import utcnow


class Advocate(db.Model):
    """Stores factual professional information for the advocate."""

    __tablename__ = "advocates"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False, index=True)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(30), nullable=True)
    enrolment_number = db.Column(db.String(100), nullable=False, index=True)
    bar_council = db.Column(db.String(150), nullable=False)
    profile_image = db.Column(db.String(255), nullable=True)
    biography = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    qualifications = db.relationship(
        "Qualification",
        back_populates="advocate",
        cascade="all, delete-orphan",
        order_by="Qualification.completion_year.desc()",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Advocate {self.full_name} ({self.enrolment_number})>"
