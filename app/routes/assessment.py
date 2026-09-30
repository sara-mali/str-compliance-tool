from flask import Blueprint, current_app, render_template, request

from app.services.assessment import assess_submission, available_profiles
from app.services.questionnaire import FIELDS, display_answer

assessment_bp = Blueprint("assessment", __name__)


@assessment_bp.route("/check", methods=["GET", "POST"])
def questionnaire():
    """Show the questionnaire; optional POST restores answers for editing."""
    profiles, error = available_profiles(current_app.config["PROFILE_DIRECTORY"])
    return render_template("questionnaire.html", fields=FIELDS, profiles=profiles,
                           data_error=error, values=request.form)


@assessment_bp.route("/results", methods=["POST"])
def results():
    """Render a deterministic assessment without saving submitted information."""
    assessment, profile, answers = assess_submission(request.form, current_app.config["PROFILE_DIRECTORY"])
    active_fields = [f for f in FIELDS if f.group == "common" or (profile and f.group == profile["id"])]
    allowed = {"municipality", "state"} | {f.name for f in active_fields} | {f"{f.name}_unknown" for f in active_fields}
    values = {key: request.form[key][:120] for key in allowed if key in request.form}
    return render_template("results.html", assessment=assessment, profile=profile, answers=answers,
                           fields=active_fields, display_answer=display_answer, values=values)
