"""Flask application factory and CLI command registration."""

from __future__ import annotations

import os
from datetime import datetime, timezone

import click
from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from config import CONFIG_MAP
from app.extensions import csrf, db, login_manager, migrate
from app.models import AdminUser
from app.routes import register_blueprints
from app.security import apply_security_headers
from app.seed import ensure_default_content


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    resolved_env = config_name or os.environ.get("FLASK_ENV", "development")
    config_cls = CONFIG_MAP.get(resolved_env, CONFIG_MAP["development"])

    if resolved_env == "production" and hasattr(config_cls, "validate"):
        config_cls.validate()

    app = Flask(__name__)
    app.config.from_object(config_cls)

    if resolved_env == "production":
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    try:
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    except OSError:
        # Read-only serverless filesystems only allow writes under /tmp
        pass

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str) -> AdminUser | None:
        try:
            uid = int(user_id)
        except (TypeError, ValueError):
            return None
        user = db.session.get(AdminUser, uid)
        if user and user.is_active:
            return user
        return None

    register_blueprints(app)

    @app.after_request
    def _set_security_headers(response):
        return apply_security_headers(response)

    @app.context_processor
    def inject_global_dates():
        return {"current_year": datetime.now(timezone.utc).year}

    register_error_handlers(app)
    register_cli_commands(app)

    return app


def register_error_handlers(app: Flask) -> None:
    """Register clean, non-leaky HTTP error pages."""

    @app.errorhandler(404)
    def not_found_error(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def payload_too_large(_error):
        return render_template("errors/413.html"), 413

    @app.errorhandler(500)
    def internal_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500


def register_cli_commands(app: Flask) -> None:
    """Register administrative database and seed CLI commands."""

    @app.cli.command("seed-data")
    def seed_data_command() -> None:
        """Seed initial compliant factual content if tables are empty."""
        ensure_default_content()
        click.echo("Default compliant content verified/seeded.")

    @app.cli.command("seed-admin")
    @click.option("--username", envvar="ADMIN_USERNAME", prompt="Admin username")
    @click.option("--email", envvar="ADMIN_EMAIL", prompt="Admin email")
    @click.option(
        "--password",
        envvar="ADMIN_PASSWORD",
        prompt=True,
        hide_input=True,
        confirmation_prompt=True,
    )
    def seed_admin_command(username: str, email: str, password: str) -> None:
        """Create or update an administrator user via environment or interactive prompt."""
        clean_username = username.strip()
        clean_email = email.strip().lower()
        existing = AdminUser.query.filter(
            (AdminUser.username == clean_username) | (AdminUser.email == clean_email)
        ).first()
        if existing:
            existing.username = clean_username
            existing.email = clean_email
            existing.is_active = True
            existing.set_password(password)
            click.echo(f"Updated administrator '{clean_username}'.")
        else:
            admin = AdminUser(
                username=clean_username,
                email=clean_email,
                is_active=True,
            )
            admin.set_password(password)
            db.session.add(admin)
            click.echo(f"Created administrator '{clean_username}'.")
        db.session.commit()
