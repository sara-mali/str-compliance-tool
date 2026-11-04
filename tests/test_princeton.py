"""Princeton profile: sourced boundaries, unknowns, scope and geocode aliases."""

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


def princeton_form(**changes):
    """An owner renting their own principal residence for a scoped stay."""
    form = dict(municipality="Princeton", state="NJ", property_type="single_family",
                ownership_status="owner", accommodation_type="residential", stay_length="3",
                permit_status="valid", insurance_confirmed="yes",
                princeton_arrangement="principal_residence", princeton_residence_tests="yes",
                princeton_transition_permit="no")
    return form | changes


@pytest.fixture
def directory(verified_copy):
    return verified_copy("princeton")


@pytest.fixture
def assess(directory):
    return lambda **changes: assess_submission(princeton_form(**changes), directory)[0]


def rule(result, rule_id):
    return next(item for item in result.results if item.id == rule_id)


def test_shipped_profile_is_supported(client):
    assert find_profile(load_profiles(), "Princeton", "NJ")["verified"] is True
    assert assess_submission(princeton_form())[0].status == "eligible_pending_requirements"
    page = client.post("/results", data=princeton_form()).get_data(as_text=True)
    assert 'data-status="eligible_pending_requirements"' in page
    assert 'name="princeton_arrangement"' in client.get("/check").get_data(as_text=True)


def test_unverified_copy_is_not_supported():
    profile = find_profile(load_profiles(), "Princeton", "NJ")
    profile["verified"] = False
    assert find_profile([profile], "Princeton", "NJ") is None
    assert evaluate(profile, {}).status == "unsupported_municipality"


def test_verified_copy_renders_princeton_questions(directory):
    client = create_app({"TESTING": True, "PROFILE_DIRECTORY": directory}).test_client()
    page = client.get("/check").get_data(as_text=True)
    for name in ("princeton_arrangement", "princeton_residence_tests",
                 "princeton_lease_authorized", "princeton_transition_permit"):
        assert f'name="{name}"' in page


def test_loader_accepts_profile_and_source_log():
    profile = next(p for p in load_profiles() if p["id"] == "princeton")
    assert all(r["source_entry"].startswith("docs/sources/princeton-nj.md#pri-") for r in profile["rules"])
    assert all(r["last_verified"] == profile["last_verified"] for r in profile["rules"])


def test_scoped_owner_reaches_only_pending_requirements(assess):
    result = assess()
    assert result.status == "eligible_pending_requirements"
    assert not result.unresolved
    for rule_id in ("municipal_boundary_review", "property_compliance_review", "occupancy_review",
                    "zoning_and_other_law_review", "affordable_unit_review", "tax_review"):
        assert rule(result, rule_id).outcome == "review"
    assert rule(result, "unit_count_review").outcome == "not_applicable"


@pytest.mark.parametrize("rule_id,changes", [
    ("long_term_lessee", {"ownership_status": "tenant", "princeton_lease_authorized": "no"}),
    ("principal_residence_definition", {"princeton_residence_tests": "no"}),
    ("principal_residence_definition", {"princeton_arrangement": "adu", "property_type": "adu",
                                        "princeton_residence_tests": "no"}),
    ("eligible_arrangement", {"princeton_arrangement": "none", "princeton_transition_permit": "no"}),
])
def test_hard_failures_outweigh_unrelated_unknowns(assess, rule_id, changes):
    result = assess(**(changes | {"permit_status": "unknown", "insurance_confirmed": "unknown"}))
    assert result.status == "likely_ineligible"
    assert rule(result, rule_id).outcome == "fail"
    assert FIELD_MAP["permit_status"].label in result.unresolved


@pytest.mark.parametrize("changes,rule_id", [
    ({"princeton_residence_tests": "unknown"}, "principal_residence_definition"),
    ({"princeton_arrangement": "unknown"}, "principal_residence_definition"),
    ({"princeton_arrangement": "none", "princeton_transition_permit": "unknown"}, "eligible_arrangement"),
    ({"ownership_status": "tenant", "princeton_lease_authorized": "unknown"}, "long_term_lessee"),
    ({"ownership_status": "unknown"}, "long_term_lessee"),
    ({"stay_length": "unknown"}, "principal_residence_definition"),
])
def test_unknown_answers_never_become_no(assess, changes, rule_id):
    result = assess(**changes)
    assert result.status == "manual_review_needed"
    assert rule(result, rule_id).outcome == "unknown"
    assert not any(item.outcome == "fail" for item in result.results)


def test_thirty_day_boundary_and_special_scope(assess):
    assert assess(stay_length="29", princeton_residence_tests="no").status == "likely_ineligible"
    for changes in ({"stay_length": "30"}, {"accommodation_type": "special"}):
        result = assess(**changes, princeton_residence_tests="no", ownership_status="tenant",
                        princeton_lease_authorized="no")
        assert result.status == "manual_review_needed"
        assert not any(item.outcome == "fail" for item in result.results)
    assert rule(assess(stay_length="30"), "longer_stay_scope").outcome == "review"
    assert rule(assess(accommodation_type="special"), "special_accommodation_scope").outcome == "review"


def test_transition_permit_never_clears_review(assess):
    result = assess(princeton_arrangement="none", princeton_transition_permit="yes")
    assert result.status == "manual_review_needed"
    assert rule(result, "eligible_arrangement").outcome == "pass"
    assert rule(result, "transition_review").outcome == "review"
    assert rule(result, "principal_residence_definition").outcome == "not_applicable"


def test_qualifying_lessee_and_second_unit(assess):
    lessee = assess(ownership_status="tenant", princeton_lease_authorized="yes")
    assert lessee.status == "eligible_pending_requirements"
    assert rule(lessee, "long_term_lessee").outcome == "pass"
    second = assess(princeton_arrangement="second_unit", property_type="two_family")
    assert second.status == "eligible_pending_requirements"
    assert rule(second, "unit_count_review").outcome == "review"


def test_other_relationship_and_revoked_permit_need_review(assess):
    other = assess(ownership_status="other")
    assert other.status == "manual_review_needed"
    assert rule(other, "other_relationship_review").outcome == "review"
    revoked = assess(permit_status="suspended")
    assert revoked.status == "manual_review_needed"
    assert rule(revoked, "revoked_or_denied_review").outcome == "review"


def test_self_reports_and_checklists(assess):
    result = assess(permit_status="none", insurance_confirmed="no")
    assert result.status == "eligible_pending_requirements"
    assert rule(result, "permit").outcome == "pending"
    assert "$500,000" in rule(result, "insurance").message
    for rule_id, section in (("listing_permit_number", "16-82(c)(3)"), ("placard", "16-85(g)"),
                             ("ledger_records", "16-85(b)"), ("responder", "16-85(e)"),
                             ("renewal", "16-83")):
        item = rule(result, rule_id)
        assert item.category == "checklist" and item.outcome == "pending"
        assert section in item.source_title


def test_no_invented_night_or_guest_cap(assess):
    for changes in ({"annual_rental_days": "366"}, {"guest_count": "100"}):
        assert assess(**changes).status == "eligible_pending_requirements"


@pytest.mark.parametrize("changes,text", [
    ({"princeton_lease_authorized": "yes"}, "long-term lessee answer was supplied without selecting Tenant"),
    ({"princeton_arrangement": "adu"}, "differ on whether the offered unit is an ADU"),
    ({"property_type": "adu"}, "differ on whether the offered unit is an ADU"),
    ({"princeton_arrangement": "second_unit"}, "second-unit arrangement describes"),
])
def test_answer_consistency_checks(assess, changes, text):
    result = assess(**changes)
    assert result.status == "manual_review_needed"
    assert any(text in item for item in result.unresolved)


def test_city_fields_do_not_leak(directory):
    _, _, answers = assess_submission(princeton_form(boston_category="home_share", counted_guests="9"), directory)
    assert answers.facts["boston_category"] is None and answers.facts["counted_guests"] is None
    form = dict(municipality="Boston", state="MA", princeton_arrangement="none",
                princeton_transition_permit="no", princeton_residence_tests="no")
    result, profile, answers = assess_submission(form, directory)
    assert profile["id"] == "boston"
    assert answers.facts["princeton_arrangement"] is None
    assert not any(r.id == "eligible_arrangement" for r in result.results)


def test_reduced_copy_reaches_likely_eligible(directory):
    result, profile, answers = assess_submission(princeton_form(), directory)
    reduced = deepcopy(profile)
    reduced["rules"] = [r for r in reduced["rules"] if r["category"] != "checklist" or "condition" in r]
    clear = evaluate(reduced, answers.facts)
    assert clear.status == "likely_eligible" and clear.standing_reviews


def census(city, state="NJ"):
    body = {"result": {"addressMatches": [{"addressComponents": {"city": city, "state": state}}]}}
    return lambda *a, **k: BytesIO(json.dumps(body).encode())


@pytest.mark.parametrize("city", ["PRINCETON", "Princeton Township", "Princeton Borough"])
def test_geocode_aliases_on_verified_copy(directory, city):
    result = lookup_jurisdiction("1 Fictional Rd", load_profiles(directory), opener=census(city))
    assert (result.municipality, result.state) == ("Princeton", "NJ")


def test_geocode_does_not_resolve_neighbors(directory):
    junction = lookup_jurisdiction("1 Fictional Rd", load_profiles(directory), opener=census("Princeton Junction"))
    assert junction.municipality == "Princeton Junction"
    assert find_profile(load_profiles(directory), "Princeton Junction", "NJ") is None
