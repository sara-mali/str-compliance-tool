"""Application-level assessment orchestration, separate from Flask routes."""

from app.services.rule_engine import Assessment, evaluate
from app.services.rule_loader import DATA_DIR, ProfileError, find_profile, load_profiles
from app.services.validation import normalize_answers
from app.services.city_registry import answer_issues, hidden_fields
from app.services.questionnaire import FIELDS


def available_profiles(directory=DATA_DIR):
    """Return publishable profiles or a safe data-unavailable message."""
    try:
        return [p for p in load_profiles(directory) if p["verified"] or p["kind"] == "example"], None
    except ProfileError:
        return [], "Rule data is unavailable or invalid. Assessments need manual review."


def assess_submission(data, directory=DATA_DIR, *, profile_kind=None):
    """Resolve jurisdiction and evaluate all applicable rules from normalized input."""
    answers = normalize_answers(data)
    if not answers.municipality or not answers.state:
        missing = tuple(name for name, value in (("Municipality", answers.municipality), ("State", answers.state)) if not value)
        result = Assessment("manual_review_needed", unresolved=missing + answers.issues, blocking_unknowns=missing + answers.issues,
                            reasons=("Municipality and state are needed to identify the rule profile.",))
        return result, None, answers
    profiles, error = available_profiles(directory)
    if error:
        return Assessment("manual_review_needed", unresolved=(error,), blocking_unknowns=(error,), reasons=(error,)), None, answers
    profile = find_profile(profiles, answers.municipality, answers.state)
    if profile and profile_kind and profile["kind"] != profile_kind:
        profile = None
    # Ignore stale/forged extra inputs for another city, just as the form does.
    active = {f.name for f in FIELDS if f.group == "common" or (profile and f.group == profile["id"])}
    allowed = {"municipality", "state"} | active | {f"{name}_unknown" for name in active}
    answers = normalize_answers({key: data[key] for key in allowed if key in data})
    if profile:
        # Discard answers to questions that do not apply, exactly as the form hides them.
        hidden = hidden_fields(profile["id"], answers.facts)
        if hidden:
            allowed -= hidden | {f"{name}_unknown" for name in hidden}
            answers = normalize_answers({key: data[key] for key in allowed if key in data})
    issues = answers.issues
    if profile:
        issues += answer_issues(profile["id"], answers.facts)
    return evaluate(profile, answers.facts, issues), profile, answers
