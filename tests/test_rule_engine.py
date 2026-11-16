"""Behavior tests for status precedence, boundaries, scope, and missing facts."""

from copy import deepcopy

import pytest

from app.services.assessment import assess_submission
from app.services.rule_engine import evaluate
from app.services.validation import normalize_answers


@pytest.mark.parametrize("changes, expected", [
    ({}, "likely_eligible"),
    ({"guest_count": "5"}, "likely_ineligible"),
    ({"annual_rental_days": "91"}, "likely_ineligible"),
    ({"primary_residence": "no"}, "likely_ineligible"),
    ({"permit_status": "none"}, "eligible_pending_requirements"),
    ({"insurance_confirmed": "no"}, "eligible_pending_requirements"),
    ({"special_restrictions": "yes"}, "manual_review_needed"),
    ({"primary_residence": "unknown"}, "manual_review_needed"),
    ({"permit_status": "unknown"}, "manual_review_needed"),
    ({"insurance_confirmed": ""}, "manual_review_needed"),
    ({"municipality": "Trenton", "state": "NJ"}, "unsupported_municipality"),
])
def test_example_statuses(example_form, changes, expected):
    assessment, _, _ = assess_submission(example_form | changes)
    assert assessment.status == expected


@pytest.mark.parametrize("field", ["primary_residence", "guest_count", "permit_status", "host_present", "special_restrictions"])
def test_omitted_required_fact_is_unknown(example_form, field):
    del example_form[field]
    result, _, answers = assess_submission(example_form)
    assert answers.facts[field] is None
    assert result.status == "manual_review_needed"
    assert result.unresolved


def test_hard_failure_survives_other_unknowns_and_review(example_form):
    result, profile, _ = assess_submission(example_form | {
        "primary_residence": "no", "guest_count": "unknown",
        "permit_status": "unknown", "special_restrictions": "yes",
    })
    assert result.status == "likely_ineligible"
    assert len(result.results) == len(profile["rules"])
    assert result.unresolved
    assert {r.outcome for r in result.results} >= {"fail", "unknown", "review"}


def test_review_outranks_pending(example_form):
    result, _, _ = assess_submission(example_form | {"permit_status": "none", "guest_count": ""})
    assert result.status == "manual_review_needed"


def test_inapplicable_host_presence_does_not_need_an_answer(example_form):
    result, _, _ = assess_submission(example_form | {"rental_type": "entire_home", "host_present": ""})
    assert result.status == "likely_eligible"
    assert next(r for r in result.results if r.id == "room_host_presence").outcome == "not_applicable"


def test_unknown_applicability_is_not_a_pass(example_form):
    result, _, _ = assess_submission(example_form | {"rental_type": "unknown", "host_present": "no"})
    assert result.status == "manual_review_needed"
    assert next(r for r in result.results if r.id == "room_host_presence").outcome == "unknown"


def test_order_does_not_change_status_or_drop_results(example_profile, example_form):
    facts = normalize_answers(example_form | {"primary_residence": "no", "guest_count": ""}).facts
    original = evaluate(example_profile, facts)
    reordered = deepcopy(example_profile)
    reordered["rules"].reverse()
    result = evaluate(reordered, facts)
    assert original.status == result.status == "likely_ineligible"
    assert {r.id: r.outcome for r in original.results} == {r.id: r.outcome for r in result.results}
    assert example_profile["rules"][0]["id"] == "primary_residence"


def test_no_profile_never_uses_example_data():
    result = evaluate(None, {})
    assert result.status == "unsupported_municipality"
    assert result.results == ()


@pytest.mark.parametrize("field,value", [("primary_residence", "unknown"), ("primary_residence", 0),
                                         ("guest_count", True), ("guest_count", -1)])
def test_engine_defensively_treats_untyped_values_as_unknown(example_profile, example_form, field, value):
    facts = normalize_answers(example_form).facts
    facts[field] = value
    assert evaluate(example_profile, facts).status == "manual_review_needed"


def test_no_applicable_eligibility_rules_cannot_approve(example_profile, example_form):
    for rule in example_profile["rules"]:
        if rule["category"] == "eligibility":
            rule["when"] = [{"field": "rental_type", "operator": "equals", "value": "entire_home"}]
    result = evaluate(example_profile, normalize_answers(example_form).facts)
    assert result.status == "manual_review_needed"
