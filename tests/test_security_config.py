"""Tests validating production configuration hardening and Vercel entrypoint."""

import tomllib
from pathlib import Path

import pytest
from flask import Flask

from config import ProductionConfig


def test_production_config_validation_rejects_weak_secrets_and_sqlite(monkeypatch):
    """ProductionConfig.validate must reject missing/default SECRET_KEY and SQLite URLs."""
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "replace_with_secure_random_secret")
    monkeypatch.setattr(
        ProductionConfig,
        "SQLALCHEMY_DATABASE_URI",
        "mysql+pymysql://user:pass@localhost:3306/advocate_website",
    )
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        ProductionConfig.validate()

    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "a-strong-random-production-secret-value")
    monkeypatch.setattr(ProductionConfig, "SQLALCHEMY_DATABASE_URI", "sqlite:///prod.db")
    with pytest.raises(RuntimeError, match="SQLite"):
        ProductionConfig.validate()


def test_production_cookie_and_debug_flags():
    """Verify mandatory production flags match security requirements."""
    assert ProductionConfig.DEBUG is False
    assert ProductionConfig.TESTING is False
    assert ProductionConfig.SESSION_COOKIE_HTTPONLY is True
    assert ProductionConfig.SESSION_COOKIE_SAMESITE == "Lax"


def test_vercel_pyproject_entrypoint_and_run_export():
    """Verify pyproject.toml defines Vercel entrypoint run:app and run exports Flask app."""
    pyproject_path = Path(__file__).resolve().parent.parent / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    assert data["tool"]["vercel"]["entrypoint"] == "run:app"

    import run

    assert isinstance(run.app, Flask)
