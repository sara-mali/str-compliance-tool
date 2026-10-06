from flask import Blueprint, current_app, render_template

from app.services.assessment import available_profiles

main_bp = Blueprint("main", __name__)


@main_bp.get("/health")
def health():
    """Report that the Flask application is responding."""
    return "ok\n", 200, {"Content-Type": "text/plain; charset=utf-8"}


@main_bp.route("/")
def index():
    """Render the existing landing page."""
    return render_template("index.html")


@main_bp.route("/example-rules")
def example_rules():
    """Show local fictional rule citations without impersonating official sources."""
    profiles, error = available_profiles(current_app.config["PROFILE_DIRECTORY"])
    profile = next((p for p in profiles if p["kind"] == "example"), None)
    return render_template("example_rules.html", profile=profile, data_error=error)
