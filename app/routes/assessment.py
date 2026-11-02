from flask import Blueprint, current_app, render_template, request

from app.services.assessment import assess_submission, available_profiles
from app.services.states import STATE_NAMES
from app.services.geocode import lookup_jurisdiction
from app.services.rule_loader import find_profile
from app.services.questionnaire import FIELDS, SECTIONS, display_answer, section_for, profile_field_names
from app.services.result_presentation import build_result_presentation, action_title, OUTCOMES

assessment_bp = Blueprint("assessment", __name__)


def _profiles():
    return available_profiles(current_app.config["PROFILE_DIRECTORY"])


def _form_values(data):
    allowed = {"municipality", "state"} | {f.name for f in FIELDS} | {f"{f.name}_unknown" for f in FIELDS}
    return {key: data[key][:120] for key in allowed if key in data}


def _questionnaire(values, profiles, error=None, message=None):
    selected = find_profile(profiles, values.get("municipality"), values.get("state"))
    return render_template("questionnaire.html", fields=FIELDS, profiles=profiles,
                           state_names=STATE_NAMES, data_error=error, location_message=message,
                           values=values, selected_profile=selected, sections=SECTIONS,
                           section_for=section_for, active_names=profile_field_names(selected),
                           profile_field_names=profile_field_names)


@assessment_bp.route("/check", methods=["GET", "POST"])
def questionnaire():
    """Server-rendered city selection and answer editing; no session or storage."""
    profiles, error = _profiles()
    return _questionnaire(_form_values(request.form), profiles, error)


@assessment_bp.route("/results", methods=["POST"])
def results():
    """Render a deterministic assessment without saving submitted information."""
    assessment, profile, answers = assess_submission(request.form, current_app.config["PROFILE_DIRECTORY"])
    active_fields = [f for f in FIELDS if f.name in profile_field_names(profile)]
    values = _form_values(request.form)
    allowed = {"municipality", "state"} | {f.name for f in active_fields} | {f"{f.name}_unknown" for f in active_fields}
    values = {key: value for key, value in values.items() if key in allowed}
    return render_template("results.html", assessment=assessment, profile=profile, answers=answers,
                           presentation=build_result_presentation(assessment), action_title=action_title,
                           outcomes=OUTCOMES, rules_by_id={r.id: r for r in assessment.results},
                           fields=active_fields, display_answer=display_answer, values=values,
                           supported_profiles=[p for p in _profiles()[0] if p["kind"] != "example"])


@assessment_bp.post("/locate")
def locate():
    """Discard the street address after optional server-side city lookup."""
    profiles, error = _profiles()
    location = lookup_jurisdiction(request.form.get("address"), profiles) if not error else None
    values = {}
    message = error or location.message
    if location and location.municipality:
        values = {"municipality": location.municipality, "state": location.state}
        supported = find_profile(profiles, location.municipality, location.state)
        message = ("City found. Confirm the city and state before continuing; address lookup does not verify property eligibility."
                   if supported else "Not yet supported. No verified rule profile is available for this city.")
    return _questionnaire(values, profiles, error, message)
