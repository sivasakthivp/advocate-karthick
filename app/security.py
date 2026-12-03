"""Security utilities: headers, login rate limiting, URL validation, and image uploads."""

from __future__ import annotations

import io
import threading
import time
import uuid
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

from flask import current_app, Response
from PIL import Image, UnidentifiedImageError
from werkzeug.datastructures import FileStorage


class LoginRateLimiter:
    """In-memory per-client rate limiter for administrator login attempts."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._attempts: dict[str, list[float]] = {}
        self._locked_until: dict[str, float] = {}

    def _prune(self, key: str, now: float, window_seconds: int) -> None:
        cutoff = now - window_seconds
        recent = [ts for ts in self._attempts.get(key, []) if ts >= cutoff]
        if recent:
            self._attempts[key] = recent
        else:
            self._attempts.pop(key, None)

    def is_blocked(self, key: str, lockout_seconds: int) -> tuple[bool, int]:
        """Return whether the key is currently locked out and remaining seconds."""
        now = time.monotonic()
        with self._lock:
            until = self._locked_until.get(key)
            if until and until > now:
                return True, max(1, int(until - now))
            if until:
                self._locked_until.pop(key, None)
            self._prune(key, now, lockout_seconds)
            return False, 0

    def record_failure(self, key: str, max_attempts: int, lockout_seconds: int) -> tuple[bool, int]:
        """Record a failed login attempt and lock out if threshold is reached."""
        now = time.monotonic()
        with self._lock:
            self._prune(key, now, lockout_seconds)
            timestamps = self._attempts.setdefault(key, [])
            timestamps.append(now)
            if len(timestamps) >= max_attempts:
                self._locked_until[key] = now + lockout_seconds
                self._attempts.pop(key, None)
                return True, lockout_seconds
            return False, max(0, max_attempts - len(timestamps))

    def reset(self, key: str) -> None:
        """Clear failed attempts after a successful login."""
        with self._lock:
            self._attempts.pop(key, None)
            self._locked_until.pop(key, None)

    def clear_all(self) -> None:
        """Reset all tracked state (primarily for test isolation)."""
        with self._lock:
            self._attempts.clear()
            self._locked_until.clear()


login_rate_limiter = LoginRateLimiter()


def apply_security_headers(response: Response) -> Response:
    """Attach standard HTTP security headers to every outgoing response."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy",
        "geolocation=(), microphone=(), camera=()",
    )
    response.headers.setdefault(
        "Content-Security-Policy",
        (
            "default-src 'self'; "
            "script-src 'self' https://cdn.jsdelivr.net; "
            "style-src 'self' https://cdn.jsdelivr.net; "
            "font-src 'self' https://cdn.jsdelivr.net; "
            "img-src 'self' data: https:; "
            "frame-ancestors 'self'; "
            "base-uri 'self'; "
            "form-action 'self'"
        ),
    )
    if current_app.config.get("SESSION_COOKIE_SECURE"):
        response.headers.setdefault(
            "Strict-Transport-Security",
            "max-age=31536000; includeSubDomains",
        )
    return response


def is_safe_http_url(url: str | None) -> bool:
    """Validate that a URL uses http or https scheme with a valid host."""
    if not url:
        return True
    parsed = urlparse(url.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def save_validated_image(
    file_storage: FileStorage,
    upload_folder: str,
    allowed_extensions: Iterable[str],
    prefix: str = "img",
    max_dimension: int = 1600,
) -> str:
    """
    Validate an uploaded image via Pillow, strip EXIF/metadata by re-encoding,
    and save under a safe UUID filename. Returns the relative static path.
    """
    if not file_storage or not file_storage.filename:
        raise ValueError("No image file was provided.")

    ext = Path(file_storage.filename).suffix.lower()
    allowed = {e.lower() for e in allowed_extensions}
    if ext not in allowed:
        raise ValueError("Unsupported image format. Allowed formats: JPG, JPEG, PNG, WEBP.")

    raw_bytes = file_storage.read()
    if not raw_bytes:
        raise ValueError("Uploaded image file is empty.")

    try:
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.verify()
        with Image.open(io.BytesIO(raw_bytes)) as img:
            image_format = (img.format or "").upper()
            expected_formats = {
                ".jpg": "JPEG",
                ".jpeg": "JPEG",
                ".png": "PNG",
                ".webp": "WEBP",
            }
            target_format = expected_formats.get(ext)
            if image_format != target_format:
                raise ValueError("File content does not match its image extension.")

            if img.width > max_dimension or img.height > max_dimension:
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)

            if target_format == "JPEG" and img.mode in {"RGBA", "P", "LA"}:
                img = img.convert("RGB")

            upload_dir = Path(upload_folder)
            upload_dir.mkdir(parents=True, exist_ok=True)
            safe_name = f"{prefix}_{uuid.uuid4().hex}{ext}"
            destination = upload_dir / safe_name

            save_kwargs = {"optimize": True}
            if target_format == "JPEG":
                save_kwargs["quality"] = 85
            elif target_format == "WEBP":
                save_kwargs["quality"] = 85

            img.save(destination, format=target_format, **save_kwargs)
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc

    return f"images/uploads/{safe_name}"


def remove_uploaded_image(relative_static_path: str | None, upload_folder: str) -> None:
    """Safely delete a previously uploaded file inside the configured upload folder."""
    if not relative_static_path:
        return
    filename = Path(relative_static_path).name
    candidate = (Path(upload_folder) / filename).resolve()
    upload_root = Path(upload_folder).resolve()
    if candidate.parent == upload_root and candidate.is_file():
        candidate.unlink(missing_ok=True)
