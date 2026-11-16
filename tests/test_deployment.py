"""Production entry-point and configuration checks without a web server."""

import os
import subprocess
import sys

from app import create_app


def test_factory_reads_secret_from_environment_and_disables_debug(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-only-secret")
    app = create_app({"TESTING": True})
    assert app.secret_key == "test-only-secret"
    assert app.debug is False


def test_wsgi_entry_point_requires_secret_key():
    env = os.environ.copy()
    env.pop("SECRET_KEY", None)
    result = subprocess.run(
        [sys.executable, "-c", "import wsgi"],
        env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode != 0
    assert "Set SECRET_KEY before starting" in result.stderr


def test_wsgi_entry_point_exposes_flask_app():
    env = os.environ.copy()
    env["SECRET_KEY"] = "test-only-secret"
    result = subprocess.run(
        [sys.executable, "-c",
         "import wsgi; print(wsgi.app.debug, wsgi.app.secret_key, wsgi.app.test_client().get('/health').status_code)"],
        env=env, capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "False test-only-secret 200"
