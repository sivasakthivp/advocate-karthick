"""Educational and professional qualification model."""

from app.extensions import db
from app.models.admin import utcnow


class Qualification(db.Model):
    """Stores verified academic and professional credentials for an advocate."""

    __tablename__ = "qualifications"

    id = db.Column(db.Integer, primary_key=True)
    advocate_id = db.Column(
        db.Integer,
        db.ForeignKey("advocates.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    degree = db.Column(db.String(150), nullable=False)
    institution = db.Column(db.String(200), nullable=False)
    completion_year = db.Column(db.Integer, nullable=True, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    advocate = db.relationship("Advocate", back_populates="qualifications")

    def __repr__(self) -> str:
        return f"<Qualification {self.degree} ({self.completion_year})>"
