"""Normalize untrusted form values and preserve missing facts explicitly."""

from dataclasses import dataclass
import re

from app.services.questionnaire import FIELDS


@dataclass(frozen=True)
class Answers:
    """Normalized facts and user-visible problems; no persistence or identity data."""

    municipality: str | None
    state: str | None
    facts: dict
    issues: tuple[str, ...]


def _text(value):
    """Trim a submitted value; blank and the legacy literal "unknown" both mean no answer."""
    if value is None:
        return None
    value = str(value).strip()
    return None if value.lower() in {"", "unknown"} else value


def normalize_answers(data):
    """Convert blanks/unknown/invalid values to None, never to False or zero."""
    facts, issues = {}, []
    for field in FIELDS:
        value = _text(data.get(field.name))
        # Legacy "I don't know" checkbox: still honored for old links, no longer rendered.
        if field.kind == "integer" and data.get(f"{field.name}_unknown") == "yes":
            value = None
        parsed = None
        if value is not None:
            if field.kind == "boolean" and value in {"yes", "no"}:
                parsed = value == "yes"
            elif field.kind == "choice" and value in dict(field.options):
                parsed = value
            elif field.kind == "integer" and re.fullmatch(r"[0-9]{1,5}", value):
                number = int(value)
                if field.minimum <= number <= field.maximum:
                    parsed = number
            if parsed is None:
                issues.append(f"{field.label}: invalid answer treated as unknown.")
        facts[field.name] = parsed
    _check_consistency(facts, issues)
    city, state = _text(data.get("municipality")), _text(data.get("state"))
    if city and len(city) > 120:
        city = None
        issues.append("Municipality is too long; treated as unknown.")
    if state and len(state) > 30:
        state = None
        issues.append("State is too long; treated as unknown.")
    return Answers(city, state, facts, tuple(issues))


def _check_consistency(facts, issues):
    """Report contradictions between shared answers as review items.

    Answers are kept as given (not "corrected"), so an independent hard failure still
    shows. City-specific contradictions live in city_registry answer checks; most others
    are prevented by conditional questions instead.
    """
    if facts["host_present"] is True and facts["rental_type"] == "entire_home":
        issues.append("Entire-home exclusive use conflicts with staying in the same unit as guests.")

