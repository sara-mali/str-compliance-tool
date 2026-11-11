"""Washington, DC profile: sourced boundaries, unknowns, scope and geocode aliases."""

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


def dc_form(**changes):
    """An owner-host present on the property for every stay."""
    form = dict(municipality="Washington", state="DC", ownership_status="owner", accommodation_type="residential",
                stay_length="3", permit_status="valid", insurance_confirmed="yes", guest_count="4",
                dc_homestead="yes", dc_association="none", dc_host_on_premises="yes", dc_vacation_nights="0")
    return form | changes


@pytest.fixture
def directory(verified_copy):
    return verified_copy("washington")


@pytest.fixture
def assess(directory):
    return lambda **changes: assess_submission(dc_form(**changes), directory)[0]


def rule(result, rule_id):
    return next(item for item in result.results if item.id == rule_id)


def test_shipped_profile_is_supported(client):
    assert find_profile(load_profiles(), "Washington", "District of Columbia")["verified"] is True
    assert assess_submission(dc_form())[0].status == "eligible_pending_requirements"
    page = client.post("/results", data=dc_form()).get_data(as_text=True)
    assert 'data-status="eligible_pending_requirements"' in page
    assert 'name="dc_homestead"' in client.get("/check").get_data(as_text=True)


def test_verified_copy_renders_dc_questions(directory):
    page = create_app({"TESTING": True, "PROFILE_DIRECTORY": directory}).test_client().get("/check").get_data(as_text=True)
    for name in ("dc_homestead", "dc_association", "dc_host_on_premises", "dc_vacation_nights", "dc_vacation_exemption"):
        assert f'name="{name}"' in page


def test_hosted_owner_reaches_pending_requirements(assess):
    result = assess()
    assert result.status == "eligible_pending_requirements" and not result.unresolved
    assert rule(result, "pending_legislation_review").outcome == "review"
    assert rule(result, "vacation_night_cap").outcome == "not_applicable"


@pytest.mark.parametrize("rule_id,changes", [
    ("owner_host", {"ownership_status": "tenant", "dc_homestead": "unknown"}),
    ("homestead_residence", {"dc_homestead": "no"}),
    ("association_permits", {"dc_association": "prohibits"}),
    ("vacation_night_cap", {"dc_host_on_premises": "no", "dc_vacation_nights": "91", "dc_vacation_exemption": "no"}),
])
def test_hard_failures_outweigh_unrelated_unknowns(assess, rule_id, changes):
    result = assess(**(changes | {"permit_status": "unknown"}))
    assert result.status == "likely_ineligible"
    assert rule(result, rule_id).outcome == "fail"
    assert FIELD_MAP["permit_status"].label in result.unresolved


def test_ninety_night_boundary(assess):
    unhosted = {"dc_host_on_premises": "no", "dc_vacation_exemption": "no"}
    assert assess(**unhosted, dc_vacation_nights="90").status == "eligible_pending_requirements"
    assert assess(**unhosted, dc_vacation_nights="91").status == "likely_ineligible"


def test_exemption_is_reviewed_not_approved(assess):
    result = assess(dc_host_on_premises="no", dc_vacation_nights="200", dc_vacation_exemption="yes")
    assert result.status == "manual_review_needed"
    assert rule(result, "vacation_night_cap").outcome == "not_applicable"
    assert rule(result, "vacation_exemption_review").outcome == "review"


@pytest.mark.parametrize("changes,rule_id", [
    ({"dc_homestead": "unknown"}, "homestead_residence"),
    ({"dc_association": "unknown"}, "association_permits"),
    ({"dc_host_on_premises": "unknown"}, "vacation_night_cap"),
    ({"dc_host_on_premises": "no", "dc_vacation_exemption": "unknown"}, "vacation_night_cap"),
    ({"dc_host_on_premises": "no", "dc_vacation_exemption": "no", "dc_vacation_nights": ""}, "vacation_night_cap"),
    ({"ownership_status": ""}, "owner_host"),
    ({"stay_length": ""}, "association_permits"),
])
def test_unknown_answers_never_become_no(assess, changes, rule_id):
    result = assess(**changes)
    assert result.status == "manual_review_needed"
    assert rule(result, rule_id).outcome == "unknown"
    assert not any(item.outcome == "fail" for item in result.results)


def test_thirty_night_boundary_and_special_scope(assess):
    assert assess(stay_length="30", dc_homestead="no").status == "likely_ineligible"
    for changes in ({"stay_length": "31"}, {"accommodation_type": "special"}):
        result = assess(**changes, dc_homestead="no", dc_association="prohibits")
        assert result.status == "manual_review_needed"
        assert not any(item.outcome == "fail" for item in result.results)


def test_guest_ceiling_needs_bedroom_review_above_eight(assess):
    assert assess(guest_count="8").status == "eligible_pending_requirements"
    result = assess(guest_count="9")
    assert result.status == "manual_review_needed"
    assert rule(result, "guest_ceiling_review").outcome == "review"


def test_other_relationship_and_suspended_need_review(assess):
    assert rule(assess(ownership_status="other"), "other_relationship_review").outcome == "review"
    assert rule(assess(permit_status="suspended"), "revoked_or_denied_review").outcome == "review"


def test_checklists_cite_code_or_agency(assess):
    result = assess(permit_status="none")
    assert rule(result, "license_endorsement").outcome == "pending"
    assert "$250,000" in rule(result, "insurance").message and "9901.3" in rule(result, "insurance").source_title
    assert "directly to prospective guests" in rule(result, "listing_number").message
    for rule_id in ("clean_hands", "housing_code_certification", "safety_equipment", "posted_license_and_phone",
                    "listing_number", "booking_records", "lodging_taxes", "renewal"):
        assert rule(result, rule_id).outcome == "pending"


def test_answers_to_questions_that_do_not_apply_are_discarded(directory):
    _, _, present = assess_submission(dc_form(dc_vacation_nights="200", dc_vacation_exemption="yes"), directory)
    assert present.facts["dc_vacation_nights"] is None and present.facts["dc_vacation_exemption"] is None
    _, _, tenant = assess_submission(dc_form(ownership_status="tenant", dc_homestead="yes"), directory)
    assert tenant.facts["dc_homestead"] is None



def test_city_fields_do_not_leak(verified_copy):
    directory = verified_copy("washington")
    _, _, answers = assess_submission(dc_form(phl_owner_homestead="no", princeton_arrangement="none"), directory)
    assert answers.facts["phl_owner_homestead"] is None and answers.facts["princeton_arrangement"] is None
    result, profile, answers = assess_submission(dict(municipality="Boston", state="MA", dc_homestead="no",
                                                      dc_association="prohibits"), directory)
    assert profile["id"] == "boston" and answers.facts["dc_homestead"] is None
    assert not any(r.id == "association_permits" for r in result.results)


def test_reduced_copy_reaches_likely_eligible(directory):
    result, profile, answers = assess_submission(dc_form(), directory)
    reduced = deepcopy(profile)
    reduced["rules"] = [r for r in reduced["rules"] if r["category"] != "checklist" or "condition" in r]
    assert evaluate(reduced, answers.facts).status == "likely_eligible"


@pytest.mark.parametrize("city", ["WASHINGTON", "Washington DC", "Georgetown"])
def test_census_dc_resolves_on_verified_copy_but_not_washington_state(directory, city):
    def census(state):
        body = {"result": {"addressMatches": [{"addressComponents": {"city": city, "state": state}}]}}
        return lambda *a, **k: BytesIO(json.dumps(body).encode())
    result = lookup_jurisdiction("1 Fictional Ave NW", load_profiles(directory), opener=census("DC"))
    assert (result.municipality, result.state) == ("Washington", "DC")
    assert find_profile(load_profiles(directory), city, "WA") is None
    assert find_profile(load_profiles(directory), "Washington", "Washington") is None
