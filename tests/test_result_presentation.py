"""Presentation preserves rule meaning while avoiding duplicate primary findings."""

import pytest

from app.services.assessment import assess_submission
from app.services.result_presentation import build_result_presentation
from tests.test_boston_audit import boston_form
from tests.test_san_francisco_audit import sf_form
from tests.test_municipal_profiles import city_form

FORMS = [boston_form(), sf_form(), city_form("NYC", "NY", permanent_occupant="yes", counted_guests="2")]


@pytest.mark.parametrize("form", FORMS)
def test_checklists_group_each_applicable_item_once_and_standing_stays_separate(form):
    result, _, _ = assess_submission(form)
    view = build_result_presentation(result)
    grouped = [rule for group in view.checklist_groups for rule in group.rules]
    assert len({r.id for r in grouped}) == len(grouped)
    assert set(grouped) == {r for r in result.results if r.category == "checklist" and r.outcome != "not_applicable"}
    assert {g.title for g in view.checklist_groups} == {"Before listing", "While hosting", "Ongoing"}
    assert result.standing_reviews
    assert not set(result.standing_reviews) & set(view.decisive_rules)
    assert not view.decisive_rules


@pytest.mark.parametrize("form", FORMS)
def test_hosting_summary_cites_unchanged_eligibility_rules(client, form):
    _, profile, _ = assess_submission(form)
    page = client.post("/results", data=form).get_data(as_text=True)
    assert "standing review items remain" in page
    for item in profile["summary"]:
        for rule_id in item["rule_ids"]:
            rule = next(r for r in profile["rules"] if r["id"] == rule_id)
            assert rule["category"] == "eligibility"
            assert rule_id.replace("_", " ") in page


def test_unknown_and_inapplicable_checklist_have_distinct_treatment():
    result, _, _ = assess_submission(boston_form(host_present="unknown", permit_status="unknown"))
    grouped = [r for g in build_result_presentation(result).checklist_groups for r in g.rules]
    assert next(r for r in grouped if r.id == "local_responder").outcome == "unknown"
    assert next(r for r in grouped if r.id == "registration").outcome == "unknown"
    result, _, _ = assess_submission(boston_form())
    assert all(r.id != "local_responder" for g in build_result_presentation(result).checklist_groups for r in g.rules)
