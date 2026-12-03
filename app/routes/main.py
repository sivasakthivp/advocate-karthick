"""Public website routes compliant with Bar Council of India Rule 36 norms."""

from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from app.models import Advocate, OfficeDetail, PracticeArea, SiteContent

main_bp = Blueprint("main", __name__)


def _get_public_context() -> dict:
    """Fetch shared public website entities efficiently per request."""
    advocate = Advocate.query.first()
    office = OfficeDetail.query.first()
    site_content = SiteContent.query.first()
    return {
        "advocate": advocate,
        "office": office,
        "site_content": site_content,
    }


@main_bp.route("/")
def index():
    """Render the public homepage with factual advocate and chamber overview."""
    ctx = _get_public_context()
    practice_areas = (
        PracticeArea.query.filter_by(is_active=True)
        .order_by(PracticeArea.display_order.asc(), PracticeArea.title.asc())
        .all()
    )
    return render_template("index.html", practice_areas=practice_areas, **ctx)


@main_bp.route("/about")
def about():
    """Render the advocate profile, qualifications, and Bar enrolment details."""
    ctx = _get_public_context()
    practice_areas = (
        PracticeArea.query.filter_by(is_active=True)
        .order_by(PracticeArea.display_order.asc(), PracticeArea.title.asc())
        .all()
    )
    return render_template("about.html", practice_areas=practice_areas, **ctx)


@main_bp.route("/practice-areas")
def practice():
    """Render the configurable list of legal practice categories."""
    ctx = _get_public_context()
    practice_areas = (
        PracticeArea.query.filter_by(is_active=True)
        .order_by(PracticeArea.display_order.asc(), PracticeArea.title.asc())
        .all()
    )
    return render_template("practice.html", practice_areas=practice_areas, **ctx)


@main_bp.route("/contact")
def contact():
    """Render verified chamber address, official phone/email, hours, and map link."""
    ctx = _get_public_context()
    return render_template("contact.html", **ctx)


@main_bp.route("/disclaimer")
def disclaimer():
    """Render the Bar Council informational disclaimer."""
    ctx = _get_public_context()
    return render_template("disclaimer.html", **ctx)


@main_bp.route("/privacy-policy")
def privacy():
    """Render the website privacy policy."""
    ctx = _get_public_context()
    return render_template("privacy.html", **ctx)


@main_bp.route("/health")
def health():
    """Lightweight health check endpoint for uptime monitoring."""
    return jsonify({"status": "ok"}), 200
