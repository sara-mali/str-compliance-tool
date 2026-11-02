"""San Francisco's sourced boundaries and unresolved prerequisites."""

import pytest

from app.services.assessment import assess_submission
from app.services.questionnaire import FIELD_MAP


def sf_form(**changes):
    """Return a scoped San Francisco stay with self-reported ordinary facts."""
    form = dict(municipality="San Francisco", state="CA", property_type="single_family",
                primary_residence="yes", rental_type="private_room", host_present="yes",
                annual_rental_days="90", guest_count="2", permit_status="valid",
                ownership_status="owner", accommodation_type="residential", stay_length="3",
                insurance_confirmed="yes", full_year_resident="yes", resident_nights="275",
                prior_60_nights="yes", unhosted_nights="0")
    return form | changes


def assess(**changes):
    return assess_submission(sf_form(**changes))[0]


def rule(result, rule_id):
    return next(item for item in result.results if item.id == rule_id)


@pytest.mark.parametrize("rule_id,changes", [
    ("primary_residence", {"primary_residence": "no"}),
    ("prior_residency", {"prior_60_nights": "no"}),
    ("full_year_residency", {"resident_nights": "274"}),
    ("unhosted_limit", {"unhosted_nights": "91", "host_present": "no",
                        "annual_rental_days": "91", "rental_type": "entire_home"}),
    ("no_adu", {"property_type": "adu"}),
])
def test_sf_clear_violation_outweighs_unrelated_unknowns(rule_id, changes):
    result = assess(**(changes | {"permit_status": "unknown", "guest_count": "unknown"}))
    assert result.status == "likely_ineligible"
    assert rule(result, rule_id).outcome == "fail"
    assert result.unresolved
    assert FIELD_MAP["guest_count"].label not in result.unresolved


@pytest.mark.parametrize("field,at_limit,over_limit,rule_id", [
    ("resident_nights", "275", "274", "full_year_residency"),
    ("unhosted_nights", "90", "91", "unhosted_limit"),
])
def test_sf_numeric_boundaries(field, at_limit, over_limit, rule_id):
    passing = assess(**{field: at_limit})
    assert passing.status == ("eligible_pending_requirements" if field == "resident_nights" else "manual_review_needed")
    assert rule(passing, rule_id).outcome == "pass"
    failing = assess(**{field: over_limit})
    assert failing.status == "likely_ineligible"
    assert rule(failing, rule_id).outcome == "fail"


@pytest.mark.parametrize("field,rule_id", [
    ("primary_residence", "primary_residence"),
    ("prior_60_nights", "prior_residency"),
    ("full_year_resident", "full_year_residency"),
    ("resident_nights", "full_year_residency"),
    ("unhosted_nights", "unhosted_limit"),
    ("property_type", "no_adu"),
    ("ownership_status", "owner_or_tenant"),
    ("stay_length", "unhosted_limit"),
])
def test_sf_unknown_inputs_remain_unresolved(field, rule_id):
    result = assess(**{field: "unknown"})
    assert result.status == "manual_review_needed"
    assert rule(result, rule_id).outcome == "unknown"


def test_sf_partial_year_requires_review_even_with_high_night_count():
    result = assess(full_year_resident="no", resident_nights="275")
    assert result.status == "manual_review_needed"
    assert rule(result, "full_year_residency").outcome == "not_applicable"
    assert rule(result, "partial_year_residency").outcome == "review"


def test_sf_annual_total_does_not_replace_unhosted_nights():
    result = assess(annual_rental_days="200", unhosted_nights="0")
    assert result.status == "eligible_pending_requirements"
    assert rule(result, "unhosted_limit").outcome == "pass"
    result = assess(annual_rental_days="unknown", unhosted_nights="91", host_present="no",
                    rental_type="entire_home")
    assert result.status == "likely_ineligible"
    assert rule(result, "unhosted_limit").outcome == "fail"
    assert FIELD_MAP["annual_rental_days"].label not in result.unresolved


def test_sf_other_property_and_relationship_are_not_assumed_valid():
    result = assess(property_type="other", ownership_status="other")
    assert result.status == "manual_review_needed"
    assert rule(result, "no_adu").outcome == "not_applicable"
    assert rule(result, "owner_or_tenant").outcome == "not_applicable"
    assert rule(result, "other_property_type_review").outcome == "review"
    assert rule(result, "other_relationship_review").outcome == "review"
    tenant = assess(ownership_status="tenant")
    assert tenant.status == "eligible_pending_requirements"
    assert rule(tenant, "owner_or_tenant").outcome == "pass"


def test_sf_pending_and_suspended_are_manual_and_not_approved():
    for status in ("pending", "suspended"):
        result = assess(permit_status=status)
        assert result.status == "manual_review_needed"
        assert rule(result, "pending_or_suspended").outcome == "review"
        assert rule(result, "str_registration").outcome == "pending"
        assert rule(result, "quarterly_reports").outcome == "not_applicable"


def test_sf_self_reports_do_not_clear_property_review():
    result = assess(permit_status="valid", insurance_confirmed="yes")
    assert result.status == "eligible_pending_requirements"
    for rule_id in ("primary_residence", "full_year_residency", "owner_or_tenant",
                    "str_registration", "insurance"):
        assert "self-reported" in rule(result, rule_id).message
    assert rule(result, "str_registration").outcome == "pass"
    assert rule(result, "insurance").outcome == "pass"
    assert rule(result, "property_classification_review").outcome == "review"
    assert rule(result, "safety_zoning_review").outcome == "review"


def test_sf_distinct_checklist_items_and_source_sections():
    result = assess()
    for rule_id, section in (("safety_sign", "41A.5(g)(2)(D)"),
                             ("compliance_records", "41A.5(g)(1)(B)"),
                             ("ostr_renewal", "41A.5(g)(3)(A)")):
        item = rule(result, rule_id)
        assert item.category == "checklist"
        assert item.outcome == "pending"
        assert section in item.source_title
    for rule_id in ("quarterly_reports", "business_renewal"):
        assert rule(result, rule_id).outcome == "pending"
        assert rule(result, rule_id).source_entry == "docs/sources/san-francisco.md#sf-05"
    assert "safety_records" not in {item.id for item in result.results}
    assert "reports_renewals" not in {item.id for item in result.results}


@pytest.mark.parametrize("rule_id", [
    "ellis_act_review", "property_classification_review", "safety_zoning_review",
    "reservation_limit_review", "renter_and_capacity_review", "rent_control_review",
    "tax_applicability_review",
])
def test_sf_standing_conditions_remain_visible(rule_id):
    result = assess()
    assert result.status == "eligible_pending_requirements"
    assert rule(result, rule_id).outcome == "review"
    assert rule(result, rule_id).source_url.startswith("https://")


def test_sf_reservation_and_renter_guidance_is_not_a_guest_ceiling():
    result = assess(guest_count="6")
    assert result.status == "eligible_pending_requirements"
    assert not any(item.outcome == "fail" for item in result.results)
    assert "reservations" in rule(result, "reservation_limit_review").message
    assert "renters" in rule(result, "renter_and_capacity_review").message


def test_sf_scope_and_stay_description_mismatch():
    result = assess(rental_type="private_room", host_present="no")
    assert result.status == "manual_review_needed"
    assert any("private-room stay lists an absent host" in item for item in result.unresolved)
    assert assess(stay_length="29", property_type="adu").status == "likely_ineligible"
    outside = assess(stay_length="30", property_type="adu")
    assert outside.status == "manual_review_needed"
    assert rule(outside, "no_adu").outcome == "not_applicable"
    special = assess(accommodation_type="special", property_type="adu")
    assert special.status == "manual_review_needed"
    assert rule(special, "no_adu").outcome == "not_applicable"
