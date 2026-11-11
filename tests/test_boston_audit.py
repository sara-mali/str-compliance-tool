"""Boston's sourced hard boundaries and unresolved property prerequisites."""

import pytest

from app.services.assessment import assess_submission
from app.services.questionnaire import FIELD_MAP


def boston_form(**changes):
    """Return an ordinary scoped Limited Share submission with self-reported facts."""
    form = dict(municipality="Boston", state="MA", property_type="single_family",
                primary_residence="yes", rental_type="private_room", host_present="yes",
                annual_rental_days="30", guest_count="2", permit_status="valid",
                ownership_status="owner", accommodation_type="residential", stay_length="3",
                insurance_confirmed="yes", boston_category="limited_share", boston_residency="yes")
    return form | changes


def assess(**changes):
    return assess_submission(boston_form(**changes))[0]


def rule(result, rule_id):
    return next(item for item in result.results if item.id == rule_id)


@pytest.mark.parametrize("rule_id,changes", [
    ("owner_required", {"ownership_status": "tenant"}),
    ("primary_residence", {"primary_residence": "no"}),
    ("residency_duration", {"boston_residency": "no"}),
    ("limited_share_presence", {"host_present": "no"}),
    ("limited_share_guest_ceiling", {"guest_count": "7"}),
    ("home_share_guest_ceiling", {"boston_category": "home_share", "rental_type": "entire_home",
                                  "host_present": "no", "guest_count": "11"}),
])
def test_clear_boston_violation_outweighs_unrelated_unknowns(rule_id, changes):
    result = assess(**(changes | {"permit_status": "unknown", "annual_rental_days": "unknown"}))
    assert result.status == "likely_ineligible"
    assert rule(result, rule_id).outcome == "fail"
    assert result.unresolved
    assert FIELD_MAP["annual_rental_days"].label not in result.unresolved


@pytest.mark.parametrize("category,rental_type,host_present,limit,over,rule_id", [
    ("limited_share", "private_room", "yes", "6", "7", "limited_share_guest_ceiling"),
    ("home_share", "entire_home", "no", "10", "11", "home_share_guest_ceiling"),
])
def test_boston_guest_ceiling_boundaries(category, rental_type, host_present, limit, over, rule_id):
    at_limit = assess(boston_category=category, rental_type=rental_type,
                      host_present=host_present, guest_count=limit)
    assert at_limit.status == "eligible_pending_requirements"
    assert rule(at_limit, rule_id).outcome == "pass"
    above = assess(boston_category=category, rental_type=rental_type,
                   host_present=host_present, guest_count=over)
    assert above.status == "likely_ineligible"
    assert rule(above, rule_id).outcome == "fail"


def test_boston_owner_adjacent_does_not_require_offered_unit_as_primary_residence():
    result = assess(boston_category="owner_adjacent", rental_type="entire_home",
                    primary_residence="no", host_present="no", guest_count="20")
    assert result.status == "manual_review_needed"
    assert rule(result, "primary_residence").outcome == "not_applicable"
    assert rule(result, "owner_adjacent_review").outcome == "review"
    assert rule(result, "local_responder").outcome == "pending"


@pytest.mark.parametrize("changes,rule_id", [
    ({"ownership_status": "unknown"}, "owner_required"),
    ({"primary_residence": "unknown"}, "primary_residence"),
    ({"boston_residency": "unknown"}, "residency_duration"),
    ({"host_present": "unknown"}, "limited_share_presence"),
    ({"guest_count": "unknown"}, "limited_share_guest_ceiling"),
    ({"boston_category": "unknown"}, "primary_residence"),
    ({"stay_length": "unknown"}, "owner_required"),
])
def test_boston_unknown_facts_remain_unknown(changes, rule_id):
    result = assess(**changes)
    assert result.status == "manual_review_needed"
    assert rule(result, rule_id).outcome == "unknown"


def test_boston_scope_and_special_cases_do_not_inherit_hard_failures():
    assert assess(stay_length="27", ownership_status="tenant").status == "likely_ineligible"
    for changes in ({"stay_length": "28", "ownership_status": "tenant"},
                    {"accommodation_type": "special", "ownership_status": "tenant"}):
        result = assess(**changes)
        assert result.status == "manual_review_needed"
        assert not any(item.outcome == "fail" for item in result.results)


def test_boston_category_hides_questions_that_do_not_apply():
    _, _, answers = assess_submission(boston_form(boston_category="owner_adjacent", primary_residence="yes", guest_count="40"))
    assert answers.facts["primary_residence"] is None and answers.facts["guest_count"] is None
    assert answers.facts["host_present"] is True  # still used for the local-responder duty
    from app.services.questionnaire import profile_field_names
    profile = assess_submission(boston_form())[1]
    assert "rental_type" not in profile_field_names(profile)  # Boston's category already describes the space


def test_boston_self_reports_do_not_clear_property_review():
    result = assess(permit_status="valid", insurance_confirmed="yes")
    assert result.status == "eligible_pending_requirements"
    for rule_id in ("registration", "insurance"):
        item = rule(result, rule_id)
        assert item.outcome == "pass"
        assert "self-reported" in item.message
    for rule_id in ("property_type_review", "excluded_housing_review", "property_compliance_review"):
        assert rule(result, rule_id).outcome == "review"


def test_boston_distinct_source_traced_checklist_duties():
    result = assess(host_present="no")
    for rule_id, section in (("local_responder", "9-14.5(F)"),
                             ("listing_number", "9-14.5(J)(1)"),
                             ("abutter_notice", "9-14.5(J)(3)"),
                             ("records", "9-14.5(I)"),
                             ("fire_safety_posting", "9-14.5(J)(1)")):
        item = rule(result, rule_id)
        assert item.category == "checklist"
        assert item.outcome == "pending"
        assert section in item.source_title
        assert item.source_entry == "docs/sources/boston.md#bos-05"
    assert rule(assess(), "local_responder").outcome == "not_applicable"


def test_boston_generic_unknowns_do_not_create_unrelated_review_items():
    result = assess(property_type="unknown", annual_rental_days="unknown")
    assert result.status == "eligible_pending_requirements"
    assert FIELD_MAP["property_type"].label not in result.unresolved
    assert FIELD_MAP["annual_rental_days"].label not in result.unresolved


def test_boston_ambiguous_other_relationship_requires_review():
    result = assess(ownership_status="other")
    assert result.status == "manual_review_needed"
    assert rule(result, "owner_required").outcome == "not_applicable"
    assert rule(result, "other_ownership_review").outcome == "review"


@pytest.mark.parametrize("rule_id", [
    "category_and_bedrooms_review", "property_type_review", "excluded_housing_review",
    "property_compliance_review", "annual_days_review", "tax_review", "state_tax_duration",
])
def test_boston_standing_prerequisites_remain_visible(rule_id):
    result = assess()
    assert result.status == "eligible_pending_requirements"
    assert rule(result, rule_id).outcome == "review"
    assert rule(result, rule_id).source_url.startswith("https://")


@pytest.mark.parametrize("days", ["0", "365", "366", "unknown"])
def test_boston_annual_plan_does_not_create_an_invented_day_cap(days):
    result = assess(annual_rental_days=days)
    assert result.status == "eligible_pending_requirements"
    assert not any(item.outcome == "fail" for item in result.results)
    assert rule(result, "annual_days_review").outcome == "review"
