from flask import Flask


def create_app():
    app = Flask(__name__)

    from app.routes.assessment import assessment_bp
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(assessment_bp)

    return app