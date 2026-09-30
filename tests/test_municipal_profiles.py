"""Conservative real-city regression cases grounded in the source logs."""

from pathlib import Path

import pytest

from app.services.assessment import assess_submission
from app.services.rule_engine import evaluate
from app.services.rule_loader import find_profile, load_profiles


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
        assert result.status == "manual_review_needed"
        assert any(r.outcome == "review" for r in result.results)
        assert result.unresolved


def test_nyc_hard_failure_wins_over_missing_facts(nyc):
    result = assess(nyc, rental_type="entire_home", host_present="unknown", counted_guests="unknown", permit_status="unknown")
    assert result.status == "likely_ineligible"
    assert next(r for r in result.results if r.id == "no_entire_unit").outcome == "fail"
    assert result.unresolved


@pytest.mark.parametrize("changes, expected", [
    ({"counted_guests": "3", "guest_count": "3"}, "likely_ineligible"),
    ({"counted_guests": "2", "guest_count": "4"}, "manual_review_needed"),
    ({"counted_guests": "unknown", "guest_count": "4"}, "manual_review_needed"),
    ({"permanent_occupant": "no"}, "likely_ineligible"),
    ({"host_present": "no"}, "likely_ineligible"),
    ({"ownership_status": "tenant"}, "manual_review_needed"),
])
def test_nyc_boundaries(nyc, changes, expected):
    assert assess(nyc, **changes).status == expected


@pytest.mark.parametrize("changes, expected", [
    ({"annual_rental_days": "200", "unhosted_nights": "0"}, "manual_review_needed"),
    ({"unhosted_nights": "90", "host_present": "no"}, "manual_review_needed"),
    ({"unhosted_nights": "91", "annual_rental_days": "91", "host_present": "no"}, "likely_ineligible"),
    ({"unhosted_nights": "unknown", "host_present": "no"}, "manual_review_needed"),
    ({"resident_nights": "274"}, "likely_ineligible"),
    ({"resident_nights": "200", "full_year_resident": "no"}, "manual_review_needed"),
    ({"resident_nights": "200", "full_year_resident": "unknown"}, "manual_review_needed"),
    ({"property_type": "adu"}, "likely_ineligible"),
    ({"permit_status": "pending"}, "manual_review_needed"),
    ({"ownership_status": "tenant"}, "manual_review_needed"),
])
def test_sf_distinguishes_unhosted_nights_and_partial_years(sf, changes, expected):
    assert assess(sf, **changes).status == expected


@pytest.mark.parametrize("changes, expected", [
    ({"ownership_status": "tenant"}, "likely_ineligible"),
    ({"boston_category": "owner_adjacent", "primary_residence": "no"}, "manual_review_needed"),
    ({"boston_category": "unknown", "primary_residence": "no"}, "manual_review_needed"),
    ({"boston_category": "home_share", "primary_residence": "no"}, "likely_ineligible"),
    ({"guest_count": "6"}, "manual_review_needed"),
    ({"guest_count": "7"}, "likely_ineligible"),
    ({"boston_category": "home_share", "guest_count": "10", "host_present": "no"}, "manual_review_needed"),
    ({"boston_category": "home_share", "guest_count": "11"}, "likely_ineligible"),
    ({"boston_category": "owner_adjacent", "guest_count": "11"}, "manual_review_needed"),
    ({"annual_rental_days": "365"}, "manual_review_needed"),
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
            assert rule["last_verified"] == "2026-09-28"
            assert rule["source_url"].startswith("https://")


def test_unverified_real_profile_is_unsupported():
    profile = find_profile(load_profiles(), "Boston", "MA")
    profile["verified"] = False
    assert find_profile([profile], "Boston", "MA") is None
    assert evaluate(profile, {}).status == "unsupported_municipality"


@pytest.mark.parametrize("city,state", [("South San Francisco", "CA"), ("Boston", "NY"), ("New York City", "NJ")])
def test_nearby_names_or_wrong_states_do_not_match(city, state):
    assert assess({"municipality": city, "state": state}).status == "unsupported_municipality"
