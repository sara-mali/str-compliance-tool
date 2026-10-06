import os

from flask import Flask


def create_app(test_config=None):
    """Create the Flask application with an optional isolated test configuration."""
    app = Flask(__name__)
    from app.services.rule_loader import DATA_DIR

    app.config.from_mapping(
        PROFILE_DIRECTORY=DATA_DIR,
        MAX_CONTENT_LENGTH=32 * 1024,
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        DEBUG=False,
    )
    if test_config:
        app.config.update(test_config)

    from app.routes.assessment import assessment_bp
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(assessment_bp)

    @app.after_request
    def prevent_answer_caching(response):
        response.headers["Cache-Control"] = "no-store"
        return response

    return app
