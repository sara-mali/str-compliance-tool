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


def _needs_review(reason, unresolved):
    return Assessment("manual_review_needed", unresolved=unresolved, blocking_unknowns=unresolved, reasons=(reason,))


def assess_submission(data, directory=DATA_DIR, *, profile_kind=None):
    """Resolve the city, keep only answers that apply to it, and evaluate its rules.

    Returns (Assessment, profile or None, Answers). `profile_kind` keeps the real flow
    and the fictional demo apart: each route only ever assesses its own kind.
    """
    # 1. Identify the city. Without both city and state there is nothing to look up.
    answers = normalize_answers(data)
    if not answers.municipality or not answers.state:
        missing = tuple(name for name, value in (("Municipality", answers.municipality), ("State", answers.state))
                        if not value)
        return _needs_review("Municipality and state are needed to identify the rule profile.",
                             missing + answers.issues), None, answers
    profiles, error = available_profiles(directory)
    if error:
        return _needs_review(error, (error,)), None, answers
    profile = find_profile(profiles, answers.municipality, answers.state)
    if profile and profile_kind and profile["kind"] != profile_kind:
        profile = None

    # 2. Keep only shared questions and this city's questions (stale or forged inputs for
    #    another city are ignored, just as the form disables them).
    active = {f.name for f in FIELDS if f.group == "common" or (profile and f.group == profile["id"])}
    allowed = {"municipality", "state"} | active | {f"{name}_unknown" for name in active}
    answers = normalize_answers({key: data[key] for key in allowed if key in data})

    # 3. Drop answers to conditional questions that do not apply (see city_registry.show_if),
    #    so results are the same with or without JavaScript.
    if profile and (hidden := hidden_fields(profile["id"], answers.facts)):
        allowed -= hidden | {f"{name}_unknown" for name in hidden}
        answers = normalize_answers({key: data[key] for key in allowed if key in data})

    # 4. City-specific contradiction checks, then the deterministic rule engine.
    issues = answers.issues + (answer_issues(profile["id"], answers.facts) if profile else ())
    return evaluate(profile, answers.facts, issues), profile, answers
