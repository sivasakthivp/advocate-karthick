"""Tests for public routes, dynamic database rendering, and security headers."""

from app.extensions import db
from app.models import PracticeArea


def test_public_pages_render_and_link_navigation(client):
    """Verify all public pages return HTTP 200 and include required navigation links."""
    routes = [
        ("/", b"Advocate Information Portal"),
        ("/about", b"About the Advocate"),
        ("/practice-areas", b"Practice Areas"),
        ("/contact", b"Office &amp; Contact Information"),
        ("/disclaimer", b"Informational Website Disclaimer"),
        ("/privacy-policy", b"Website Privacy Policy"),
    ]
    for path, marker in routes:
        resp = client.get(path)
        assert resp.status_code == 200
        assert marker in resp.data
        assert b'href="/about"' in resp.data
        assert b'href="/practice-areas"' in resp.data
        assert b'href="/contact"' in resp.data
        assert b'href="/disclaimer"' in resp.data
        assert b'href="/privacy-policy"' in resp.data


def test_advocate_profile_and_practice_areas_retrieved(app, client):
    """Verify advocate particulars and only active practice areas appear on public pages."""
    with app.app_context():
        hidden_area = PracticeArea(
            title="Hidden Maritime Practice",
            description="Should not appear publicly when inactive.",
            is_active=False,
            display_order=99,
        )
        db.session.add(hidden_area)
        db.session.commit()

    about_resp = client.get("/about")
    assert about_resp.status_code == 200
    assert b"Adv. Rajeshwari Deshmukh" in about_resp.data
    assert b"MAH/0000/2014" in about_resp.data
    assert b"LL.M." in about_resp.data

    practice_resp = client.get("/practice-areas")
    assert practice_resp.status_code == 200
    assert b"Civil Law" in practice_resp.data
    assert b"Constitutional Law" in practice_resp.data
    assert b"Hidden Maritime Practice" not in practice_resp.data


def test_security_headers_present_and_health_endpoint(client):
    """Verify HTTP security headers and health endpoint."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "Content-Security-Policy" in resp.headers
