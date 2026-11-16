"""STR Compass Flask application factory."""

import os

from flask import Flask


def create_app(test_config=None):
    """Create the Flask application with an optional isolated test configuration."""
    app = Flask(__name__)
    from app.services.rule_loader import DATA_DIR

    app.config.from_mapping(
        PROFILE_DIRECTORY=DATA_DIR,          # tests point this at temporary profile copies
        MAX_CONTENT_LENGTH=32 * 1024,        # forms are tiny; reject oversized bodies early
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        MAPBOX_ACCESS_TOKEN=os.environ.get("MAPBOX_ACCESS_TOKEN", "").strip() or None,  # optional; Photon otherwise
        DEBUG=False,
    )
    if test_config:
        app.config.update(test_config)

    from app.routes.assessment import assessment_bp
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(assessment_bp)

    @app.context_processor
    def address_provider():
        """Name the active suggestion provider in the address privacy notice."""
        from app.services.address_suggest import provider
        return {"address_provider": provider(app.config.get("MAPBOX_ACCESS_TOKEN"))}

    @app.after_request
    def prevent_answer_caching(response):
        """Pages can contain a user's answers, so browsers and proxies must not cache them."""
        response.headers["Cache-Control"] = "no-store"
        return response

    return app
