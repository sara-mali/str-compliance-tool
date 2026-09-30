"""Application-level assessment orchestration, separate from Flask routes."""

from app.services.rule_engine import Assessment, evaluate
from app.services.rule_loader import DATA_DIR, ProfileError, find_profile, load_profiles
from app.services.validation import (boston_answer_issues, normalize_answers, nyc_answer_issues,
                                     san_francisco_answer_issues)


def available_profiles(directory=DATA_DIR):
    """Return publishable profiles or a safe data-unavailable message."""
    try:
        return [p for p in load_profiles(directory) if p["verified"] or p["kind"] == "example"], None
    except ProfileError:
        return [], "Rule data is unavailable or invalid. Assessments need manual review."


def assess_submission(data, directory=DATA_DIR):
    """Resolve jurisdiction and evaluate all applicable rules from normalized input."""
    answers = normalize_answers(data)
    if not answers.municipality or not answers.state:
        missing = tuple(name for name, value in (("Municipality", answers.municipality), ("State", answers.state)) if not value)
        result = Assessment("manual_review_needed", unresolved=missing + answers.issues,
                            reasons=("Municipality and state are needed to identify the rule profile.",))
        return result, None, answers
    profiles, error = available_profiles(directory)
    if error:
        return Assessment("manual_review_needed", unresolved=(error,), reasons=(error,)), None, answers
    profile = find_profile(profiles, answers.municipality, answers.state)
    issues = answers.issues
    if profile and profile["id"] == "nyc":
        issues += nyc_answer_issues(answers.facts)
    if profile and profile["id"] == "boston":
        issues += boston_answer_issues(answers.facts)
    if profile and profile["id"] == "san_francisco":
        issues += san_francisco_answer_issues(answers.facts)
    return evaluate(profile, answers.facts, issues), profile, answers
