"""Unknown, invalid, and contradictory form values cannot create approval."""

import pytest

from app.services.validation import normalize_answers


@pytest.mark.parametrize("raw", [None, "", "  ", "unknown", "UNKNOWN"])
def test_missing_is_none(raw):
    answers = normalize_answers({"primary_residence": raw, "guest_count": raw})
    assert answers.facts["primary_residence"] is None
    assert answers.facts["guest_count"] is None


def test_explicit_no_and_zero_are_known_values():
    answers = normalize_answers({"primary_residence": "no", "annual_rental_days": "0"})
    assert answers.facts["primary_residence"] is False
    assert answers.facts["annual_rental_days"] == 0


@pytest.mark.parametrize("raw", ["-1", "4.5", "nan", "1e2", "999999999999", "<script>"])
def test_invalid_numbers_remain_unknown(raw):
    answers = normalize_answers({"guest_count": raw})
    assert answers.facts["guest_count"] is None
    assert answers.issues


def test_unknown_checkbox_overrides_stale_number():
    assert normalize_answers({"guest_count": "4", "guest_count_unknown": "yes"}).facts["guest_count"] is None


def test_invalid_enum_never_becomes_false():
    answers = normalize_answers({"primary_residence": "false", "permit_status": "approved"})
    assert answers.facts["primary_residence"] is None
    assert answers.facts["permit_status"] is None
    assert len(answers.issues) == 2


def test_contradiction_is_reported_without_hiding_hard_answers():
    answers = normalize_answers({"rental_type": "entire_home", "host_present": "yes"})
    assert answers.issues
    assert answers.facts["rental_type"] == "entire_home"


def test_nyc_entire_home_with_present_host_is_reported_not_corrected():
    from app.services.assessment import assess_submission
    form = {"municipality": "New York City", "state": "NY", "rental_type": "entire_home", "host_present": "yes"}
    result, _, answers = assess_submission(form)
    assert "Entire-home exclusive use conflicts with staying in the same unit as guests." in result.unresolved
    assert answers.facts["rental_type"] == "entire_home" and answers.facts["host_present"] is True
