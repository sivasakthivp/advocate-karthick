"""Pytest fixtures for testing the Advocate Website application."""

from __future__ import annotations

import re
import tempfile
from pathlib import Path

import pytest

from app import create_app
from app.extensions import db
from app.models import AdminUser
from app.security import login_rate_limiter
from app.seed import ensure_default_content


@pytest.fixture()
def app(tmp_path: Path):
    """Create a fresh isolated Flask application for each test."""
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    application = create_app("testing")
    application.config["UPLOAD_FOLDER"] = str(upload_dir)
    application.config["LOGIN_MAX_ATTEMPTS"] = 3
    application.config["LOGIN_LOCKOUT_SECONDS"] = 60

    with application.app_context():
        db.create_all()
        ensure_default_content()
        admin = AdminUser(
            username="chamber_admin",
            email="admin@advocate-example.in",
            is_active=True,
        )
        admin.set_password("StrongTestPass123!")
        db.session.add(admin)
        db.session.commit()
        login_rate_limiter.clear_all()
        yield application
        db.session.remove()
        db.drop_all()
        login_rate_limiter.clear_all()


@pytest.fixture()
def client(app):
    """Provide a Flask test client."""
    return app.test_client()


def extract_csrf_token(html_bytes: bytes) -> str:
    """Extract a Flask-WTF CSRF token from rendered HTML."""
    html = html_bytes.decode("utf-8")
    match = re.search(r'name="csrf_token"\s+type="hidden"\s+value="([^"]+)"', html)
    if not match:
        match = re.search(r'value="([^"]+)"\s+name="csrf_token"', html)
    assert match is not None, "CSRF token not found in HTML response"
    return match.group(1)


def login_as_admin(client, username: str = "chamber_admin", password: str = "StrongTestPass123!"):
    """Sign in as the test administrator using a real CSRF token."""
    login_page = client.get("/admin/login")
    token = extract_csrf_token(login_page.data)
    return client.post(
        "/admin/login",
        data={
            "csrf_token": token,
            "username": username,
            "password": password,
        },
        follow_redirects=True,
    )
