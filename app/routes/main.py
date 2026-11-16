"""Landing page, health check and the fictional example-rules page."""

from flask import Blueprint, current_app, render_template

from app.services.assessment import available_profiles
from app.services.states import STATE_NAMES

main_bp = Blueprint("main", __name__)


@main_bp.get("/health")
def health():
    """Report that the Flask application is responding."""
    return "ok\n", 200, {"Content-Type": "text/plain; charset=utf-8"}


@main_bp.route("/")
def index():
    """Render the landing page with the currently supported real cities."""
    profiles, _ = available_profiles(current_app.config["PROFILE_DIRECTORY"])
    state_titles = {}
    for name, abbreviation in STATE_NAMES.items():
        state_titles.setdefault(abbreviation, " ".join(w if w == "of" else w.capitalize() for w in name.split()))
    cities = [(p["name"], state_titles.get(p["state"], p["state"])) for p in profiles if p["kind"] != "example"]
    return render_template("index.html", cities=cities)


@main_bp.route("/example-rules")
def example_rules():
    """Show local fictional rule citations without impersonating official sources."""
    profiles, error = available_profiles(current_app.config["PROFILE_DIRECTORY"])
    profile = next((p for p in profiles if p["kind"] == "example"), None)
    return render_template("example_rules.html", profile=profile, data_error=error)
