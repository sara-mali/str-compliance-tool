"""Production WSGI entry point for Gunicorn."""

import os

from app import create_app


if not os.environ.get("SECRET_KEY"):
    raise RuntimeError("Set SECRET_KEY before starting the production WSGI app.")

app = create_app()
