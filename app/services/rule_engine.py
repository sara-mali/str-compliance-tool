"""Deterministic, three-valued rule evaluation. No network, LLM or persistence.

Every predicate evaluates to True, False or None (unknown). Unknown is never
treated as False, so a missing answer can lead to "review needed" but never to
a denial. See docs/rule-schema.md for the full semantics and status precedence.
"""

from dataclasses import dataclass

from app.services.questionnaire import FIELD_MAP, display_answer, is_known_fact


# Single source of truth for verdict wording: (label, one-sentence meaning).
STATUS_TEXT = {
    "likely_eligible": (
        "Likely eligible",
        "Based on your answers, the modeled checks pass; standing review items remain, and this is not approval."),
    "likely_ineligible": (
        "Likely ineligible",
        "At least one eligibility rule does not match your answers; review the flagged conditions before making "
        "hosting plans."),
    "eligible_pending_requirements": (
        "Eligible pending requirements",
        "Based on your answers, the modeled eligibility checks pass; the checklist and standing review items show "
        "what still needs attention, and this is not approval."),
    "manual_review_needed": (
        "More information or review needed",
        "We need missing answers or a review of the flagged conditions before we can assess your plans."),
    "unsupported_municipality": (
        "Not yet supported",
        "We do not have a verified rule profile for this city and state, so no eligibility assessment was made."),
}


@dataclass(frozen=True)
class RuleResult:
    """An individual evaluated condition, its explanation, evidence and unknowns."""

    id: str
    category: str
    outcome: str
    message: str
    explanation: str
    source_url: str
    source_title: str
    source_entry: str
    last_verified: str
    unresolved: tuple[str, ...] = ()


@dataclass(frozen=True)
class Assessment:
    """Overall status together with every rule result, including skipped rules."""

    status: str
    results: tuple[RuleResult, ...] = ()
    unresolved: tuple[str, ...] = ()
    reasons: tuple[str, ...] = ()

    blocking_unknowns: tuple[str, ...] = ()
    standing_reviews: tuple[RuleResult, ...] = ()
    triggered_reviews: tuple[RuleResult, ...] = ()

    @property
    def label(self):
        """Return the user-facing status label."""
        return STATUS_TEXT[self.status][0]

    @property
    def summary(self):
        """Return the status meaning without suggesting legal authorization."""
        return STATUS_TEXT[self.status][1]


def _condition(condition, facts):
    """Evaluate one predicate: (True | False | None, labels of any missing answers)."""
    op = condition["operator"]
    if op == "always":
        return True, ()
    field, expected = condition["field"], condition["value"]
    value = facts.get(field)
    if not is_known_fact(field, value):
        return None, (FIELD_MAP[field].label,)
    comparisons = {
        "equals": lambda: value == expected,
        "not_equals": lambda: value != expected,
        "in": lambda: value in expected,
        "not_in": lambda: value not in expected,
        "lt": lambda: value < expected,
        "lte": lambda: value <= expected,
        "gte": lambda: value >= expected,
    }
    return comparisons[op](), ()


def _applicable(conditions, facts):
    """AND the `when` predicates. A known False wins over unknowns: the rule simply does not apply."""
    values = [_condition(condition, facts) for condition in conditions]
    if any(value is False for value, _ in values):
        return False, ()
    missing = tuple(dict.fromkeys(f for _, fields in values for f in fields))
    return (None, missing) if missing else (True, ())


def _evaluate_rule(rule, facts):
    """Map one rule to an outcome; the category decides what a false condition means."""
    applies, missing = _applicable(rule.get("when", []), facts)
    if applies is False:
        outcome, explanation = "not_applicable", "The supplied facts do not match this rule's applicability conditions."
    elif applies is None:
        outcome, explanation = "unknown", "Applicability is unknown because required facts are missing."
    elif "condition" not in rule:
        outcome, explanation = "pending", "Action or confirmation required; this tool has not verified completion."
    else:
        matches, missing = _condition(rule["condition"], facts)
        if matches is None:
            outcome, explanation = "unknown", "The needed answer is unknown or was not supplied."
        elif rule["category"] == "manual_review":
            # For review rules a *true* condition is the trigger.
            outcome = "review" if matches else "pass"
            explanation = ("This condition requires manual review." if matches
                           else "This review condition was not triggered.")
        elif matches:
            outcome = "pass"
            explanation = "The supplied answer meets this modeled condition; it has not been independently verified."
        else:
            # Only eligibility rules can fail; an unmet checklist item is still a to-do.
            outcome = "fail" if rule["category"] == "eligibility" else "pending"
            explanation = "The supplied answer does not meet this condition."
        field = rule["condition"].get("field")
        if field and is_known_fact(field, facts.get(field)):
            explanation += f" Answer: {display_answer(field, facts[field])}."
    return RuleResult(**{key: rule[key] for key in (
        "id", "category", "message", "source_url", "source_title", "source_entry", "last_verified")},
        outcome=outcome, explanation=explanation, unresolved=missing)


def evaluate(profile, facts, issues=()):
    """Evaluate all rules; hard failures outrank review, then pending compliance."""
    if profile is None or (not profile["verified"] and profile["kind"] != "example"):
        return Assessment("unsupported_municipality")
    # Every rule is visited (no early return), so all findings stay visible on the results page.
    results = tuple(_evaluate_rule(rule, facts) for rule in profile["rules"])
    missing = [FIELD_MAP[field].label for field in profile["required_fields"]
               if not is_known_fact(field, facts.get(field))]
    # With no applicable eligibility rule we have no basis for a favorable answer.
    if not any(r.category == "eligibility" and r.outcome != "not_applicable" for r in results):
        missing.append("No modeled eligibility rule applies to the supplied facts; separate review is needed.")
    missing.extend(field for result in results for field in result.unresolved)
    # "Standing" reviews (operator "always") are shown but do not block; triggered ones do.
    standing_ids = {rule["id"] for rule in profile["rules"]
                    if rule.get("condition", {}).get("operator") == "always"}
    standing = tuple(r for r in results if r.outcome == "review" and r.id in standing_ids)
    triggered = tuple(r for r in results if r.outcome == "review" and r.id not in standing_ids)
    blocking = tuple(dict.fromkeys([*missing, *issues]))
    unresolved = tuple(dict.fromkeys([*blocking, *(r.message for r in triggered)]))
    failures = [result.message for result in results if result.outcome == "fail"]
    pending = [result.message for result in results if result.outcome == "pending"]
    # Precedence: hard failure > unresolved/triggered review > pending checklist > eligible.
    if failures:
        status, reasons = "likely_ineligible", failures
    elif unresolved:
        status, reasons = "manual_review_needed", list(unresolved)
    elif pending:
        status, reasons = "eligible_pending_requirements", pending
    else:
        status, reasons = "likely_eligible", ["All applicable modeled conditions passed for the supplied facts."]
    return Assessment(status, results, unresolved, tuple(reasons), blocking, standing, triggered)
