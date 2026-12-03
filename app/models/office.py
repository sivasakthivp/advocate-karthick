"""Office details model."""

from app.extensions import db
from app.models.admin import utcnow


class OfficeDetail(db.Model):
    """Stores chamber / office contact details and working hours."""

    __tablename__ = "office_details"

    id = db.Column(db.Integer, primary_key=True)
    office_name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(40), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    working_hours = db.Column(db.String(200), nullable=True)
    map_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    def __repr__(self) -> str:
        return f"<OfficeDetail {self.office_name}>"
