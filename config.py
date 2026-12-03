import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    """Convert environment string values into a boolean."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class BaseConfig:
    """Shared base configuration for all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 280,
        **(
            {"pool_size": 2, "max_overflow": 3}
            if os.environ.get("VERCEL")
            else {}
        ),
    }

    # Session and CSRF protection
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _parse_bool(os.environ.get("SESSION_COOKIE_SECURE"), default=False)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = int(os.environ.get("WTF_CSRF_TIME_LIMIT", "3600"))

    # File upload constraints (2 MB max); use writable /tmp on Vercel serverless runtime
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    _default_upload_dir = (
        "/tmp/advocate_uploads"
        if os.environ.get("VERCEL")
        else str(BASE_DIR / "app" / "static" / "images" / "uploads")
    )
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", _default_upload_dir)
    ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

    # Authentication rate limiting (in-memory / per-worker fallback)
    LOGIN_MAX_ATTEMPTS = int(os.environ.get("LOGIN_MAX_ATTEMPTS", "5"))
    LOGIN_LOCKOUT_SECONDS = int(os.environ.get("LOGIN_LOCKOUT_SECONDS", "300"))


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = True
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-only-ephemeral-change-in-env"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost:3306/advocate_website",
    )


class TestingConfig(BaseConfig):
    """Automated testing configuration."""

    DEBUG = False
    TESTING = True
    SECRET_KEY = os.environ.get("TEST_SECRET_KEY", "test-suite-secret-key")
    WTF_CSRF_ENABLED = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "TEST_DATABASE_URL",
        "sqlite:///:memory:",
    )
    SQLALCHEMY_ENGINE_OPTIONS = {}
    SESSION_COOKIE_SECURE = False


class ProductionConfig(BaseConfig):
    """Hardened production configuration for MySQL + WSGI deployment."""

    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = _parse_bool(os.environ.get("SESSION_COOKIE_SECURE"), default=True)
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")

    @classmethod
    def validate(cls) -> None:
        """Validate mandatory production secrets and non-SQLite database settings."""
        if not cls.SECRET_KEY or cls.SECRET_KEY == "replace_with_secure_random_secret":
            raise RuntimeError("SECRET_KEY must be set to a strong random value in production.")
        if not cls.SQLALCHEMY_DATABASE_URI:
            raise RuntimeError("DATABASE_URL must be configured in production.")
        if cls.SQLALCHEMY_DATABASE_URI.startswith("sqlite"):
            raise RuntimeError("SQLite cannot be used as the production database. Configure MySQL.")


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
