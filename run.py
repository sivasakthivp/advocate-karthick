"""WSGI entry point for Vercel, Gunicorn production, and local development."""

import os

from app import create_app

_resolved_env = os.environ.get("FLASK_ENV")
if not _resolved_env:
    _resolved_env = "production" if os.environ.get("VERCEL") else "development"

app = create_app(_resolved_env)

if __name__ == "__main__":
    is_debug = _resolved_env == "development"
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=is_debug)
