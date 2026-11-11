"""Austin profile: sourced boundaries, unknowns, scope and geocode aliases."""

from copy import deepcopy
from io import BytesIO
import json

import pytest

from app import create_app
from app.services.assessment import assess_submission
from app.services.geocode import lookup_jurisdiction
from app.services.questionnaire import FIELD_MAP
from app.services.rule_engine import evaluate
from app.services.rule_loader import find_profile, load_profiles


def austin_form(**changes):
    """A new licensee operating one STR on a single-family site; no residency needed."""
    form = dict(municipality="Austin", state="TX", ownership_status="owner", accommodation_type="residential",
                stay_length="3", permit_status="valid", property_type="single_family", rental_type="entire_home",
                austin_site_type="three_or_fewer", austin_individual_owner="yes", austin_strs_on_site="1",
                austin_other_site_within_1000ft="no", austin_existing_license="no")
    return form | changes


@pytest.fixture
def directory(verified_copy):
    return verified_copy("austin")


@pytest.fixture
def assess(directory):
    return lambda **changes: assess_submission(austin_form(**changes), directory)[0]


def rule(result, rule_id):
    return next(item for item in result.results if item.id == rule_id)


def test_shipped_profile_is_supported(client):
    assert find_profile(load_profiles(), "Austin", "Texas")["verified"] is True
    assert assess_submission(austin_form())[0].status == "eligible_pending_requirements"
    assert 'name="austin_site_type"' in client.get("/check").get_data(as_text=True)


def test_verified_copy_renders_austin_questions(directory):
    page = create_app({"TESTING": True, "PROFILE_DIRECTORY": directory}).test_client().get("/check").get_data(as_text=True)
    for name in ("austin_site_type", "austin_individual_owner", "austin_strs_on_site",
                 "austin_other_site_within_1000ft", "austin_existing_license"):
        assert f'name="{name}"' in page


def test_non_resident_owner_and_tenant_can_qualify(assess):
    for changes in ({}, {"ownership_status": "tenant"}, {"primary_residence": "no", "annual_rental_days": "366",
                                                          "guest_count": "16"}):
        result = assess(**changes)
        assert result.status == "eligible_pending_requirements", changes
        assert not result.unresolved
    assert rule(assess(ownership_status="tenant"), "tenant_authorization").outcome == "pending"


@pytest.mark.parametrize("rule_id,changes", [
    ("individual_operator", {"austin_individual_owner": "no"}),
    ("two_per_site", {"austin_strs_on_site": "3"}),
    ("site_spacing", {"austin_other_site_within_1000ft": "yes"}),
])
def test_hard_failures_outweigh_unrelated_unknowns(assess, rule_id, changes):
    result = assess(**(changes | {"permit_status": "unknown"}))
    assert result.status == "likely_ineligible"
    assert rule(result, rule_id).outcome == "fail"
    assert FIELD_MAP["permit_status"].label in result.unresolved


def test_two_per_site_boundary(assess):
    assert assess(austin_strs_on_site="2").status == "eligible_pending_requirements"
    assert assess(austin_strs_on_site="3").status == "likely_ineligible"


@pytest.mark.parametrize("site", ["four_plus_residential", "four_plus_mixed_use"])
def test_large_sites_use_share_review_not_small_site_rules(assess, site):
    one = assess(austin_site_type=site, property_type="apartment", austin_individual_owner="", austin_strs_on_site="1",
                 austin_other_site_within_1000ft="yes")
    assert one.status == "eligible_pending_requirements"
    assert rule(one, "individual_operator").outcome == "not_applicable"
    assert rule(one, "site_spacing").outcome == "not_applicable"
    several = assess(austin_site_type=site, property_type="apartment", austin_individual_owner="", austin_strs_on_site="5")
    assert several.status == "manual_review_needed"
    assert rule(several, "large_site_share_review").outcome == "review"
    assert not any(item.outcome == "fail" for item in several.results)


def test_grandfathered_license_skips_new_limits_but_needs_review(assess):
    result = assess(austin_existing_license="yes", austin_individual_owner="no", austin_strs_on_site="4")
    assert result.status == "manual_review_needed"
    assert not any(item.outcome == "fail" for item in result.results)
    assert rule(result, "existing_license_review").outcome == "review"


@pytest.mark.parametrize("changes,rule_id", [
    ({"austin_individual_owner": ""}, "individual_operator"),
    ({"austin_strs_on_site": ""}, "two_per_site"),
    ({"austin_other_site_within_1000ft": ""}, "site_spacing"),
    ({"austin_existing_license": ""}, "individual_operator"),
    ({"austin_site_type": ""}, "two_per_site"),
    ({"ownership_status": ""}, "owns_or_leases"),
    ({"stay_length": ""}, "owns_or_leases"),
])
def test_unknown_answers_never_become_no(assess, changes, rule_id):
    result = assess(**changes)
    assert result.status == "manual_review_needed"
    assert rule(result, rule_id).outcome == "unknown"
    assert not any(item.outcome == "fail" for item in result.results)


def test_thirty_day_boundary_and_special_scope(assess):
    assert assess(stay_length="29", austin_strs_on_site="3").status == "likely_ineligible"
    for changes in ({"stay_length": "30"}, {"accommodation_type": "special"}):
        result = assess(**changes, austin_strs_on_site="3", austin_individual_owner="no")
        assert result.status == "manual_review_needed"
        assert not any(item.outcome == "fail" for item in result.results)


def test_pending_application_is_not_a_license(assess):
    for status in ("pending", "suspended"):
        result = assess(permit_status=status)
        assert result.status == "manual_review_needed"
        assert rule(result, "pending_or_revoked_review").outcome == "review"


def test_other_relationship_needs_review(assess):
    result = assess(ownership_status="other")
    assert result.status == "manual_review_needed"
    assert rule(result, "other_relationship_review").outcome == "review"


def test_checklists_and_standing_reviews(assess):
    result = assess(permit_status="none", rental_type="private_room")
    assert result.status == "eligible_pending_requirements"
    for rule_id in ("austin_operator_license", "license_number_in_ads", "safety_checklist", "local_contact",
                    "information_packet", "noise_limits", "shared_space_standards", "update_information",
                    "city_hotel_tax", "state_hotel_tax"):
        assert rule(result, rule_id).outcome == "pending", rule_id
    for rule_id in ("jurisdiction_review", "violations_certification_review"):
        assert rule(result, rule_id) in result.standing_reviews
    assert rule(assess(), "shared_space_standards").outcome == "not_applicable"


def test_large_site_hides_small_site_questions(directory):
    _, _, answers = assess_submission(austin_form(austin_site_type="four_plus_residential", austin_individual_owner="no",
                                                  austin_other_site_within_1000ft="yes"), directory)
    assert answers.facts["austin_individual_owner"] is None and answers.facts["austin_other_site_within_1000ft"] is None
    assert answers.facts["austin_strs_on_site"] == 1


def test_extra_individual_answer_on_large_site_does_not_block(assess):
    result = assess(austin_site_type="four_plus_mixed_use", property_type="apartment", austin_individual_owner="yes")
    assert result.status == "eligible_pending_requirements" and not result.unresolved


def test_grandfathered_license_is_exempt_from_all_eligibility_limits(assess):
    result = assess(austin_existing_license="yes", ownership_status="other")
    assert rule(result, "owns_or_leases").outcome == "not_applicable"
    assert not any(item.outcome == "fail" for item in result.results)


def test_other_laws_review_prevents_a_no_limits_reading(assess):
    result = assess(guest_count="30")
    assert rule(result, "other_laws_review") in result.standing_reviews
    assert "occupancy" in rule(result, "other_laws_review").message


def test_city_fields_do_not_leak(verified_copy):
    directory = verified_copy("austin", "washington")
    _, _, answers = assess_submission(austin_form(dc_homestead="no", boston_category="home_share"), directory)
    assert answers.facts["dc_homestead"] is None and answers.facts["boston_category"] is None
    result, profile, answers = assess_submission(dict(municipality="Washington", state="DC",
                                                      austin_strs_on_site="9", austin_individual_owner="no"), directory)
    assert profile["id"] == "washington" and answers.facts["austin_strs_on_site"] is None
    assert not any(r.id == "two_per_site" for r in result.results)


def test_reduced_copy_reaches_likely_eligible(directory):
    result, profile, answers = assess_submission(austin_form(), directory)
    reduced = deepcopy(profile)
    reduced["rules"] = [r for r in reduced["rules"] if r["category"] != "checklist" or "condition" in r]
    assert evaluate(reduced, answers.facts).status == "likely_eligible"


@pytest.mark.parametrize("city,state,expected", [("AUSTIN", "TX", "Austin"), ("Austin", "MN", "Austin"),
                                                 ("West Lake Hills", "TX", "West Lake Hills")])
def test_geocode_resolves_only_texas_austin(directory, city, state, expected):
    body = {"result": {"addressMatches": [{"addressComponents": {"city": city, "state": state}}]}}
    result = lookup_jurisdiction("1 Fictional Dr", load_profiles(directory), opener=lambda *a, **k: BytesIO(json.dumps(body).encode()))
    assert result.municipality == expected
    assert (find_profile(load_profiles(directory), city, state) is not None) == (state == "TX" and expected == "Austin")
