"""Questionnaire, results, address lookup and suggestion routes.

Routes only parse requests and render templates; all decisions live in app/services.
Nothing submitted is stored, logged, or put in a cookie or session.
"""

from flask import Blueprint, current_app, jsonify, render_template, request

from app.services.address_suggest import suggest_addresses
from app.services.assessment import assess_submission, available_profiles
from app.services.geocode import lookup_jurisdiction
from app.services.questionnaire import FIELDS, SECTIONS, display_answer, form_conditions, profile_field_names, section_for
from app.services.result_presentation import OUTCOMES, action_title, build_result_presentation
from app.services.rule_loader import find_profile
from app.services.states import STATE_NAMES

assessment_bp = Blueprint("assessment", __name__)

FOUND_MESSAGE = "City found. Confirm the city and state before continuing; address lookup does not verify property eligibility."
UNSUPPORTED_MESSAGE = "Not yet supported. No verified rule profile is available for this city."


def _profiles(demo=False):
    """Real routes see only real profiles; demo routes see only the fictional Example City."""
    profiles, error = available_profiles(current_app.config["PROFILE_DIRECTORY"])
    kind = "example" if demo else "verified_municipality"
    return [p for p in profiles if p["kind"] == kind], error


def _form_values(data):
    """Whitelisted, length-capped answers to echo back into forms (never the street address)."""
    allowed = {"municipality", "state"} | {f.name for f in FIELDS} | {f"{f.name}_unknown" for f in FIELDS}
    return {key: data[key][:120] for key in allowed if key in data}


def _questionnaire(values, profiles, error=None, message=None, demo=False, start_step=0):
    """Render the form; `start_step=1` opens on "The property" once a supported city is found."""
    selected = find_profile(profiles, values.get("municipality"), values.get("state"))
    groups = {p["id"] for p in profiles}
    fields = [f for f in FIELDS if f.group == "common" or f.group in groups]
    return render_template("questionnaire.html", fields=fields, profiles=profiles, demo_mode=demo,
                           state_names=STATE_NAMES, data_error=error, location_message=message,
                           values=values, selected_profile=selected, sections=SECTIONS,
                           section_for=section_for, active_names=profile_field_names(selected),
                           profile_field_names=profile_field_names, form_conditions=form_conditions, start_step=start_step)


@assessment_bp.route("/demo/check", methods=["GET", "POST"], defaults={"demo": True})
@assessment_bp.route("/check", methods=["GET", "POST"], defaults={"demo": False})
def questionnaire(demo):
    """Server-rendered city selection and answer editing; no session or storage."""
    profiles, error = _profiles(demo)
    values = _form_values(request.form)
    if demo and request.method == "GET":
        values = {"municipality": "Example City", "state": "DEMO"}
    if not demo and not error and request.form.get("located") == "yes" and values.get("municipality"):
        # A picked address suggestion: confirm the city and skip ahead when supported.
        supported = find_profile(profiles, values["municipality"], values.get("state"))
        return _questionnaire(values, profiles, error, FOUND_MESSAGE if supported else UNSUPPORTED_MESSAGE,
                              start_step=1 if supported else 0)
    return _questionnaire(values, profiles, error, demo=demo)


@assessment_bp.route("/demo/results", methods=["POST"], defaults={"demo": True})
@assessment_bp.route("/results", methods=["POST"], defaults={"demo": False})
def results(demo):
    """Render a deterministic assessment without saving submitted information."""
    assessment, profile, answers = assess_submission(request.form, current_app.config["PROFILE_DIRECTORY"],
        profile_kind="example" if demo else "verified_municipality")
    active_fields = [f for f in FIELDS if f.name in profile_field_names(profile)]
    # "Edit answers" posts these back to /check; keep only fields that belong to this city.
    values = _form_values(request.form)
    editable_fields = [f for f in FIELDS if f.group == "common" or (profile and f.group == profile["id"])]
    allowed = {"municipality", "state"} | {f.name for f in editable_fields} | {f"{f.name}_unknown" for f in editable_fields}
    values = {key: value for key, value in values.items() if key in allowed}
    return render_template("results.html", assessment=assessment, profile=profile, answers=answers, demo_mode=demo,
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
        message = FOUND_MESSAGE if supported else UNSUPPORTED_MESSAGE
        return _questionnaire(values, profiles, error, message, start_step=1 if supported else 0)
    return _questionnaire(values, profiles, error, message)


@assessment_bp.post("/suggest")
def suggest():
    """Relay a partial address for type-ahead suggestions; nothing is stored or logged."""
    profiles, error = _profiles()
    opener = current_app.config.get("ADDRESS_SUGGEST_OPENER")
    matches = () if error else suggest_addresses(request.form.get("q"), profiles, opener=opener,
                                                 mapbox_token=current_app.config.get("MAPBOX_ACCESS_TOKEN"))
    return jsonify(suggestions=[{"label": m.label, "municipality": m.municipality, "state": m.state,
                                 "supported": m.supported} for m in matches])
