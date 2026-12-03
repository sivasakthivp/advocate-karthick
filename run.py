"""WSGI entry point for development and Gunicorn production deployment."""

import os

from app import create_app

app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    is_debug = os.environ.get("FLASK_ENV", "development") == "development"
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=is_debug)
