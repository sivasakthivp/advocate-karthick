"""Configurable website content and image metadata model."""

from app.extensions import db
from app.models.admin import utcnow


class SiteContent(db.Model):
    """Stores editable factual website copy, compliance notices, and chamber images."""

    __tablename__ = "site_contents"

    id = db.Column(db.Integer, primary_key=True)
    site_title = db.Column(db.String(160), nullable=False, default="Advocate Chambers")
    tagline = db.Column(
        db.String(255),
        nullable=False,
        default="Factual Legal Information & Chamber Details",
    )
    home_intro = db.Column(db.Text, nullable=False)
    about_overview = db.Column(db.Text, nullable=False)
    disclaimer_text = db.Column(db.Text, nullable=False)
    privacy_policy_text = db.Column(db.Text, nullable=False)
    chamber_image = db.Column(db.String(255), nullable=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    def __repr__(self) -> str:
        return f"<SiteContent {self.site_title}>"
