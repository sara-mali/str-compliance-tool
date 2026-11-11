"""Philadelphia profile: sourced boundaries, unknowns, scope and geocode aliases."""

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


def phl_form(**changes):
    """An owner-resident offering Limited Lodging for a scoped stay."""
    form = dict(municipality="Philadelphia", state="PA", ownership_status="owner",
                accommodation_type="residential", stay_length="3", permit_status="valid",
                phl_use_category="limited_lodging", phl_owner_homestead="yes",
                phl_unrelated_within_three="yes")
    return form | changes


@pytest.fixture
def directory(verified_copy):
    return verified_copy("philadelphia")


@pytest.fixture
def assess(directory):
    return lambda **changes: assess_submission(phl_form(**changes), directory)[0]


def rule(result, rule_id):
    return next(item for item in result.results if item.id == rule_id)


def test_shipped_profile_is_supported(client):
    assert find_profile(load_profiles(), "Philly", "Pennsylvania")["verified"] is True
    assert assess_submission(phl_form())[0].status == "eligible_pending_requirements"
    page = client.post("/results", data=phl_form()).get_data(as_text=True)
    assert 'data-status="eligible_pending_requirements"' in page
    assert 'name="phl_use_category"' in client.get("/check").get_data(as_text=True)


def test_verified_copy_renders_philadelphia_questions(directory):
    client = create_app({"TESTING": True, "PROFILE_DIRECTORY": directory}).test_client()
    page = client.get("/check").get_data(as_text=True)
    for name in ("phl_use_category", "phl_owner_homestead", "phl_tenant_domicile", "phl_unrelated_within_three"):
        assert f'name="{name}"' in page


def test_loader_accepts_profile_and_cites_only_reread_entries():
    profile = next(p for p in load_profiles() if p["id"] == "philadelphia")
    entries = {r["source_entry"] for r in profile["rules"]}
    assert all(e.startswith("docs/sources/philadelphia-pa.md#phl-") for e in entries)
    assert "docs/sources/philadelphia-pa.md#phl-05" not in entries


def test_scoped_owner_reaches_only_pending_requirements(assess):
    result = assess()
    assert result.status == "eligible_pending_requirements"
    assert not result.unresolved
    for rule_id in ("zoning_review", "building_permit_review", "private_restrictions_review",
                    "property_compliance_review", "tax_review"):
        assert rule(result, rule_id).outcome == "review"
    assert rule(result, "tenth_district_review").outcome == "not_applicable"


@pytest.mark.parametrize("rule_id,changes", [
    ("owner_primary_resident", {"phl_owner_homestead": "no"}),
    ("tenant_primary_resident", {"ownership_status": "tenant", "phl_owner_homestead": "unknown",
                                 "phl_tenant_domicile": "no"}),
    ("unrelated_occupant_limit", {"phl_unrelated_within_three": "no"}),
])
def test_hard_failures_outweigh_unrelated_unknowns(assess, rule_id, changes):
    result = assess(**(changes | {"permit_status": "unknown"}))
    assert result.status == "likely_ineligible"
    assert rule(result, rule_id).outcome == "fail"
    assert FIELD_MAP["permit_status"].label in result.unresolved


@pytest.mark.parametrize("changes,rule_id", [
    ({"phl_owner_homestead": "unknown"}, "owner_primary_resident"),
    ({"phl_unrelated_within_three": "unknown"}, "unrelated_occupant_limit"),
    ({"phl_use_category": "unknown"}, "owner_primary_resident"),
    ({"ownership_status": "tenant", "phl_owner_homestead": "unknown", "phl_tenant_domicile": "unknown"},
     "tenant_primary_resident"),
    ({"ownership_status": "unknown", "phl_owner_homestead": "unknown"}, "owner_primary_resident"),
    ({"stay_length": "unknown"}, "unrelated_occupant_limit"),
])
def test_unknown_answers_never_become_no(assess, changes, rule_id):
    result = assess(**changes)
    assert result.status == "manual_review_needed"
    assert rule(result, rule_id).outcome == "unknown"
    assert not any(item.outcome == "fail" for item in result.results)


def test_thirty_day_conflict_and_longer_stays_are_reviewed_not_denied(assess):
    assert assess(stay_length="29", phl_unrelated_within_three="no").status == "likely_ineligible"
    for length, review in (("30", "thirty_day_boundary_review"), ("31", "longer_stay_scope")):
        result = assess(stay_length=length, phl_unrelated_within_three="no", phl_owner_homestead="no")
        assert result.status == "manual_review_needed"
        assert not any(item.outcome == "fail" for item in result.results)
        assert rule(result, review).outcome == "review"
    special = assess(accommodation_type="special", phl_owner_homestead="no")
    assert special.status == "manual_review_needed"
    assert rule(special, "special_accommodation_scope").outcome == "review"


def test_visitor_accommodation_is_reviewed_not_denied(assess):
    result = assess(phl_use_category="visitor_accommodation", phl_owner_homestead="unknown",
                    phl_unrelated_within_three="no")
    assert result.status == "manual_review_needed"
    assert rule(result, "visitor_accommodation_review").outcome == "review"
    assert not any(item.outcome == "fail" for item in result.results)


def test_tenant_path_keeps_tenth_district_review(assess):
    result = assess(ownership_status="tenant", phl_owner_homestead="unknown", phl_tenant_domicile="yes")
    assert result.status == "eligible_pending_requirements"
    assert rule(result, "tenant_primary_resident").outcome == "pass"
    assert rule(result, "tenth_district_review") in result.standing_reviews
    assert rule(result, "tenant_rental_license").outcome == "pending"


def test_other_relationship_and_suspended_license_need_review(assess):
    other = assess(ownership_status="other", phl_owner_homestead="unknown")
    assert other.status == "manual_review_needed"
    assert rule(other, "other_relationship_review").outcome == "review"
    assert rule(assess(permit_status="suspended"), "revoked_or_denied_review").outcome == "review"


def test_checklists_are_pending_and_sourced(assess):
    result = assess(permit_status="none")
    assert result.status == "eligible_pending_requirements"
    assert rule(result, "operator_license").outcome == "pending"
    for rule_id in ("zoning_permit", "business_registrations", "lead_certification", "licensed_booking_agent",
                    "license_number_in_ads", "smoke_and_co_alarms", "residential_character",
                    "guest_disclosures", "records", "city_hotel_tax", "state_hotel_tax"):
        item = rule(result, rule_id)
        assert item.category == "checklist" and item.outcome == "pending"
        assert item.source_url.startswith("https://www.")


def test_guest_count_and_nights_do_not_decide_occupancy(assess):
    for changes in ({"guest_count": "2", "phl_unrelated_within_three": "unknown"},
                    {"annual_rental_days": "366"}):
        result = assess(**changes)
        assert not any(item.outcome == "fail" for item in result.results)


def test_answers_to_questions_that_do_not_apply_are_discarded(directory):
    _, _, owner = assess_submission(phl_form(phl_tenant_domicile="no"), directory)
    assert owner.facts["phl_tenant_domicile"] is None
    _, _, visitor = assess_submission(phl_form(phl_use_category="visitor_accommodation", phl_owner_homestead="no",
                                               phl_unrelated_within_three="no"), directory)
    assert visitor.facts["phl_owner_homestead"] is None and visitor.facts["phl_unrelated_within_three"] is None



def test_city_fields_do_not_leak(verified_copy):
    directory = verified_copy("princeton", "philadelphia")
    _, _, answers = assess_submission(phl_form(princeton_arrangement="none", permanent_occupant="no"), directory)
    assert answers.facts["princeton_arrangement"] is None and answers.facts["permanent_occupant"] is None
    for city, state in (("Princeton", "NJ"), ("New York City", "NY")):
        result, profile, answers = assess_submission(
            dict(municipality=city, state=state, phl_owner_homestead="no", phl_unrelated_within_three="no"), directory)
        assert profile["id"] != "philadelphia"
        assert answers.facts["phl_owner_homestead"] is None
        assert not any(r.id == "unrelated_occupant_limit" for r in result.results)


def test_reduced_copy_reaches_likely_eligible(directory):
    result, profile, answers = assess_submission(phl_form(), directory)
    reduced = deepcopy(profile)
    reduced["rules"] = [r for r in reduced["rules"] if r["category"] != "checklist" or "condition" in r]
    clear = evaluate(reduced, answers.facts)
    assert clear.status == "likely_eligible" and clear.standing_reviews


def census(city, state="PA"):
    body = {"result": {"addressMatches": [{"addressComponents": {"city": city, "state": state}}]}}
    return lambda *a, **k: BytesIO(json.dumps(body).encode())


@pytest.mark.parametrize("city", ["PHILADELPHIA", "Philly", "Manayunk", "South Philadelphia"])
def test_geocode_aliases_on_verified_copy(directory, city):
    result = lookup_jurisdiction("1 Fictional St", load_profiles(directory), opener=census(city))
    assert (result.municipality, result.state) == ("Philadelphia", "PA")


def test_geocode_does_not_resolve_lookalikes(directory):
    for city, state in (("New Philadelphia", "PA"), ("Philadelphia", "MS"), ("Philadelphia", "NY")):
        result = lookup_jurisdiction("1 Fictional St", load_profiles(directory), opener=census(city, state))
        assert result.municipality == city
        assert find_profile(load_profiles(directory), city, state) is None
