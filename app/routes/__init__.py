"""Blueprint registration for public and administrative modules."""

from flask import Flask

from app.routes.admin import admin_bp
from app.routes.main import main_bp


def register_blueprints(app: Flask) -> None:
    """Register all application blueprints."""
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
