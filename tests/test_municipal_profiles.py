"""Conservative real-city regression cases grounded in the source logs."""

from pathlib import Path

import pytest

from app.services.assessment import assess_submission
from app.services.rule_engine import evaluate
from app.services.rule_loader import find_profile, load_profiles
from app.services.questionnaire import FIELD_MAP


def city_form(city, state, **changes):
    """Supply a known residential STR scope and typical non-identifying facts."""
    return dict(municipality=city, state=state, property_type="single_family", primary_residence="yes",
                rental_type="private_room", host_present="yes", annual_rental_days="90", guest_count="2",
                permit_status="valid", ownership_status="owner", accommodation_type="residential",
                stay_length="3", insurance_confirmed="yes", **changes)


def assess(form, **changes):
    return assess_submission(form | changes)[0]


@pytest.fixture
def nyc():
    return city_form("New York City", "NY", permanent_occupant="yes", counted_guests="2")


@pytest.fixture
def sf():
    return city_form("San Francisco", "CA", full_year_resident="yes", resident_nights="275",
                     prior_60_nights="yes", unhosted_nights="0")


@pytest.fixture
def boston():
    return city_form("Boston", "MA", boston_category="limited_share", boston_residency="yes")


@pytest.mark.parametrize("city,state", [("New York City", "NY"), ("San Francisco", "CA"), ("Boston", "MA")])
def test_just_city_and_state_needs_review(city, state):
    assert assess({"municipality": city, "state": state}).status == "manual_review_needed"


def test_real_cities_never_approve_unverified_property_facts(nyc, sf, boston):
    for form in (nyc, sf, boston):
        result = assess(form)
        assert result.status == "eligible_pending_requirements"
        assert any(r.outcome == "review" for r in result.results)
        assert result.standing_reviews
        assert not result.unresolved


def test_nyc_hard_failure_wins_over_missing_facts(nyc):
    result = assess(nyc, rental_type="entire_home", host_present="unknown", counted_guests="unknown", permit_status="unknown")
    assert result.status == "likely_ineligible"
    assert next(r for r in result.results if r.id == "no_entire_unit").outcome == "fail"
    assert result.unresolved


@pytest.mark.parametrize("changes, expected", [
    ({"counted_guests": "3", "guest_count": "3"}, "likely_ineligible"),
    ({"counted_guests": "2", "guest_count": "4"}, "eligible_pending_requirements"),
    ({"counted_guests": "unknown", "guest_count": "4"}, "manual_review_needed"),
    ({"permanent_occupant": "no"}, "likely_ineligible"),
    ({"host_present": "no"}, "likely_ineligible"),
    ({"ownership_status": "tenant"}, "manual_review_needed"),
])
def test_nyc_boundaries(nyc, changes, expected):
    assert assess(nyc, **changes).status == expected


def test_nyc_zero_counted_guests_requires_review(nyc):
    result = assess(nyc, counted_guests="0", guest_count="1")
    assert result.status == "manual_review_needed"
    assert next(r for r in result.results if r.id == "counted_guest_limit").outcome == "not_applicable"
    assert next(r for r in result.results if r.id == "zero_counted_guests_review").outcome == "review"
    assert any("count is zero" in item for item in result.unresolved)


def test_nyc_child_age_four_counting_guidance(nyc):
    hint = FIELD_MAP["counted_guests"].hint
    assert "aged four or older" in hint
    assert "under four" in hint
    result = assess(nyc, counted_guests="3", guest_count="4")
    assert result.status == "likely_ineligible"
    guest_rule = next(r for r in result.results if r.id == "counted_guest_limit")
    assert guest_rule.outcome == "fail"
    assert "aged four or older" in guest_rule.message
    assert assess(nyc, counted_guests="2", guest_count="4").status == "eligible_pending_requirements"


def test_nyc_tenant_lease_permission_is_not_inferred(nyc):
    unknown = assess(nyc, ownership_status="tenant", tenant_lease_permission="unknown")
    rule = next(r for r in unknown.results if r.id == "tenant_lease_permission")
    assert unknown.status == "manual_review_needed"
    assert rule.outcome == "unknown"
    assert FIELD_MAP["tenant_lease_permission"].label in unknown.unresolved
    denied = assess(nyc, ownership_status="tenant", tenant_lease_permission="no")
    assert denied.status == "likely_ineligible"
    assert next(r for r in denied.results if r.id == "tenant_lease_permission").outcome == "fail"
    owner = assess(nyc, ownership_status="owner")
    assert next(r for r in owner.results if r.id == "tenant_lease_permission").outcome == "not_applicable"


def test_nyc_primary_residence_mismatch_is_visible_without_overriding_hard_failure(nyc):
    positive_permanent = assess(nyc, primary_residence="no", permanent_occupant="yes")
    assert positive_permanent.status == "manual_review_needed"
    assert any("primary residence and permanent occupant are distinct" in item for item in positive_permanent.unresolved)
    assert next(r for r in positive_permanent.results if r.id == "permanent_occupancy").outcome == "pass"

    negative_permanent = assess(nyc, primary_residence="yes", permanent_occupant="no")
    assert negative_permanent.status == "likely_ineligible"
    assert any("primary residence and permanent occupant are distinct" in item for item in negative_permanent.unresolved)
    assert next(r for r in negative_permanent.results if r.id == "permanent_occupancy").outcome == "fail"


def test_nyc_unused_generic_unknowns_do_not_create_unresolved_items(nyc):
    result = assess(nyc, property_type="unknown", primary_residence="unknown",
                    annual_rental_days="unknown", guest_count="unknown")
    assert result.status == "eligible_pending_requirements"
    for field in ("property_type", "primary_residence", "annual_rental_days", "guest_count"):
        assert FIELD_MAP[field].label not in result.unresolved


def test_nyc_self_reported_registration_does_not_clear_review(nyc):
    result = assess(nyc, permit_status="valid")
    registration = next(r for r in result.results if r.id == "registration")
    assert registration.outcome == "pass"
    assert "self-reported" in registration.message
    assert "not been checked" in registration.message
    assert "property-specific" in registration.message
    assert result.status == "eligible_pending_requirements"
    assert any(r.outcome == "review" for r in result.results)
    assert assess(nyc, permit_status="expired").status == "eligible_pending_requirements"
    assert next(r for r in assess(nyc, permit_status="expired").results if r.id == "registration").outcome == "pending"


def test_nyc_posting_and_listing_are_distinct_checklist_items(nyc):
    rules = {r.id: r for r in assess(nyc).results}
    assert "safety_and_listing" not in rules
    for rule_id, section in (("posted_safety_documents", "21-10(2)"),
                             ("listing_registration_number", "21-10(4)")):
        rule = rules[rule_id]
        assert rule.category == "checklist"
        assert rule.outcome == "pending"
        assert section in rule.source_title
        assert rule.source_entry == "docs/sources/nyc.md#nyc-05"
    assert rules["common_household_review"].outcome == "review"
    assert rules["legal_occupancy_review"].outcome == "review"
    assert rules["housing_and_violations_review"].source_entry == "docs/sources/nyc.md#nyc-03"
    assert "FINAL-RULES" in rules["housing_and_violations_review"].source_url


def test_nyc_hard_failure_remains_first_with_unrelated_unknowns(nyc):
    result = assess(nyc, rental_type="entire_home", host_present="unknown",
                    annual_rental_days="unknown", property_type="unknown", permit_status="unknown")
    assert result.status == "likely_ineligible"
    assert next(r for r in result.results if r.id == "no_entire_unit").outcome == "fail"
    assert FIELD_MAP["host_present"].label in result.unresolved
    assert FIELD_MAP["permit_status"].label in result.unresolved
    assert FIELD_MAP["annual_rental_days"].label not in result.unresolved
    assert FIELD_MAP["property_type"].label not in result.unresolved


def test_nyc_other_ownership_relationship_needs_clarification(nyc):
    result = assess(nyc, ownership_status="other")
    assert result.status == "manual_review_needed"
    assert next(r for r in result.results if r.id == "owner_or_tenant").outcome == "not_applicable"
    assert next(r for r in result.results if r.id == "other_applicant_review").outcome == "review"


@pytest.mark.parametrize("changes, expected", [
    ({"annual_rental_days": "200", "unhosted_nights": "0"}, "eligible_pending_requirements"),
    ({"unhosted_nights": "90", "host_present": "no"}, "manual_review_needed"),
    ({"unhosted_nights": "91", "annual_rental_days": "91", "host_present": "no"}, "likely_ineligible"),
    ({"unhosted_nights": "unknown", "host_present": "no"}, "manual_review_needed"),
    ({"resident_nights": "274"}, "likely_ineligible"),
    ({"resident_nights": "200", "full_year_resident": "no"}, "manual_review_needed"),
    ({"resident_nights": "200", "full_year_resident": "unknown"}, "manual_review_needed"),
    ({"property_type": "adu"}, "likely_ineligible"),
    ({"permit_status": "pending"}, "manual_review_needed"),
    ({"ownership_status": "tenant"}, "eligible_pending_requirements"),
])
def test_sf_distinguishes_unhosted_nights_and_partial_years(sf, changes, expected):
    assert assess(sf, **changes).status == expected


@pytest.mark.parametrize("changes, expected", [
    ({"ownership_status": "tenant"}, "likely_ineligible"),
    ({"boston_category": "owner_adjacent", "primary_residence": "no"}, "manual_review_needed"),
    ({"boston_category": "unknown", "primary_residence": "no"}, "manual_review_needed"),
    ({"boston_category": "home_share", "primary_residence": "no"}, "likely_ineligible"),
    ({"guest_count": "6"}, "eligible_pending_requirements"),
    ({"guest_count": "7"}, "likely_ineligible"),
    ({"boston_category": "home_share", "guest_count": "10", "host_present": "no"}, "manual_review_needed"),
    ({"boston_category": "home_share", "guest_count": "11"}, "likely_ineligible"),
    ({"boston_category": "owner_adjacent", "guest_count": "11"}, "manual_review_needed"),
    ({"annual_rental_days": "365"}, "eligible_pending_requirements"),
])
def test_boston_category_specific_rules(boston, changes, expected):
    assert assess(boston, **changes).status == expected


@pytest.mark.parametrize("length", ["28", "29", "30", "31"])
def test_boston_out_of_scope_is_not_an_eligibility_denial(boston, length):
    result = assess(boston, stay_length=length, ownership_status="tenant")
    assert result.status == "manual_review_needed"
    assert all(r.outcome != "fail" for r in result.results)


def test_nyc_29_day_boundary_is_still_in_scope(nyc):
    assert assess(nyc, stay_length="29", rental_type="entire_home").status == "likely_ineligible"
    assert assess(nyc, stay_length="30", rental_type="entire_home").status == "manual_review_needed"


def test_special_accommodations_are_not_misclassified(nyc, sf, boston):
    for form in (nyc, sf, boston):
        result = assess(form, accommodation_type="special", primary_residence="no", ownership_status="tenant", guest_count="20")
        assert result.status == "manual_review_needed"
        assert not any(r.outcome == "fail" for r in result.results)


def test_unknown_scope_is_not_assumed(nyc):
    result = assess(nyc, stay_length="", rental_type="entire_home")
    assert result.status == "manual_review_needed"
    assert next(r for r in result.results if r.id == "no_entire_unit").outcome == "unknown"


def test_source_provenance_and_dates_are_present():
    root = Path(__file__).resolve().parents[1]
    for profile in load_profiles():
        if profile["kind"] == "example":
            continue
        for rule in profile["rules"]:
            filename, anchor = rule["source_entry"].split("#")
            log = (root / filename).read_text()
            assert f'<a id="{anchor}"></a>' in log
            assert rule["last_verified"] == profile["last_verified"]
            assert rule["source_url"].startswith("https://")


def test_unverified_real_profile_is_unsupported():
    profile = find_profile(load_profiles(), "Boston", "MA")
    profile["verified"] = False
    assert find_profile([profile], "Boston", "MA") is None
    assert evaluate(profile, {}).status == "unsupported_municipality"


@pytest.mark.parametrize("city,state", [("South San Francisco", "CA"), ("Boston", "NY"), ("New York City", "NJ")])
def test_nearby_names_or_wrong_states_do_not_match(city, state):
    assert assess({"municipality": city, "state": state}).status == "unsupported_municipality"


@pytest.mark.parametrize("fixture", ["nyc", "sf", "boston"])
def test_each_city_status_precedence_and_standing_reviews(request, fixture):
    from copy import deepcopy
    form = request.getfixturevalue(fixture)
    result, profile, answers = assess_submission(form)
    assert result.status == "eligible_pending_requirements"
    assert result.standing_reviews and not result.blocking_unknowns
    assert not result.triggered_reviews
    assert all(r.message not in result.unresolved for r in result.standing_reviews)
    assert "based on your answers" in result.summary.lower()
    assert "not approval" in result.summary

    assert assess(form, host_present="no", primary_residence="no").status == "likely_ineligible"
    unknown = assess(form, stay_length="unknown")
    assert unknown.status == "manual_review_needed" and unknown.blocking_unknowns
    triggered = assess(form, stay_length="40")
    assert triggered.status == "manual_review_needed" and triggered.triggered_reviews
    assert assess(form, municipality="Unmodeled city").status == "unsupported_municipality"

    # Production profiles deliberately have duties with no completion input.
    # Exercise the no-pending engine branch without altering shipped legal rules.
    reduced = deepcopy(profile)
    reduced["rules"] = [r for r in reduced["rules"] if r["category"] != "checklist" or "condition" in r]
    clear = evaluate(reduced, answers.facts)
    assert clear.status == "likely_eligible"
    assert clear.standing_reviews
    assert "not approval" in clear.summary


def test_conditional_standing_review_requires_known_applicability(nyc):
    from copy import deepcopy
    result, profile, answers = assess_submission(nyc)
    profile = deepcopy(profile)
    standing = next(r for r in profile["rules"] if r.get("condition", {}).get("operator") == "always")
    standing["when"] = [{"field": "insurance_confirmed", "operator": "equals", "value": True}]
    assert standing["id"] in {r.id for r in evaluate(profile, answers.facts).standing_reviews}
    unknown = evaluate(profile, answers.facts | {"insurance_confirmed": None})
    assert unknown.status == "manual_review_needed"
    assert FIELD_MAP["insurance_confirmed"].label in unknown.blocking_unknowns
    skipped = evaluate(profile, answers.facts | {"insurance_confirmed": False})
    assert standing["id"] not in {r.id for r in skipped.standing_reviews}
