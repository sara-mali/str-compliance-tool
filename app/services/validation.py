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
    if value is None:
        return None
    value = str(value).strip()
    return None if value.lower() in {"", "unknown"} else value


def normalize_answers(data):
    """Convert blanks/unknown/invalid values to None, never to False or zero."""
    facts, issues = {}, []
    for field in FIELDS:
        value = _text(data.get(field.name))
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
    # Preserve confirmed answers so an independent hard failure is not hidden.
    pairs = (("counted_guests", "guest_count"), ("unhosted_nights", "annual_rental_days"))
    for smaller, larger in pairs:
        if facts[smaller] is not None and facts[larger] is not None and facts[smaller] > facts[larger]:
            issues.append(f"{smaller.replace('_', ' ').capitalize()} exceeds {larger.replace('_', ' ')}; review the answers.")
    if facts["host_present"] is True and facts["rental_type"] == "entire_home":
        issues.append("Entire-home exclusive use conflicts with staying in the same unit as guests.")
    if facts["host_present"] is True and facts["unhosted_nights"] is not None and facts["unhosted_nights"] > 0:
        issues.append("Being present during every stay conflicts with reporting unhosted nights.")


def nyc_answer_issues(facts):
    """Flag NYC-specific answer mismatches without inferring a legal finding."""
    issues = []
    primary, permanent = facts["primary_residence"], facts["permanent_occupant"]
    if primary is not None and permanent is not None and primary != permanent:
        issues.append("NYC answers differ: primary residence and permanent occupant are distinct concepts. Review both answers; permanent occupant means at least 30 consecutive days in this unit.")
    if facts["ownership_status"] != "tenant" and facts["tenant_lease_permission"] is not None:
        issues.append("NYC tenant lease-permission answer was supplied without selecting Tenant; review the relationship and agreement answers.")
    return tuple(issues)


def boston_answer_issues(facts):
    """Surface Boston category mismatches without silently reclassifying a rental."""
    category, rental_type = facts["boston_category"], facts["rental_type"]
    issues = []
    if category == "limited_share" and rental_type == "entire_home":
        issues.append("Boston Limited Share describes part of the operator's unit, but Entire home or unit was selected. Review the rental category and offered space.")
    if category in {"home_share", "owner_adjacent"} and rental_type == "private_room":
        issues.append("Boston Home Share and Owner-Adjacent describe an entire unit, but Private room / shared home was selected. Review the rental category and offered space.")
    if category == "owner_adjacent" and facts["primary_residence"] is True:
        issues.append("Boston Owner-Adjacent describes a separate unit from the owner's primary residence; review the offered-unit residence answer.")
    return tuple(issues)


def san_francisco_answer_issues(facts):
    """Flag San Francisco stay-description mismatches without inferring legality."""
    issues = []
    if facts["rental_type"] == "private_room" and facts["host_present"] is False:
        issues.append("San Francisco private-room stay lists an absent host. Review whether this is a hosted or unhosted stay and whether the listing accurately describes the offered space.")
    if facts["primary_residence"] is False and facts["full_year_resident"] is True and facts["resident_nights"] is not None and facts["resident_nights"] >= 275:
        issues.append("San Francisco primary-residence and resident-night answers differ; review the unit and occupancy evidence. A separate hard failure still applies when confirmed.")
    return tuple(issues)
