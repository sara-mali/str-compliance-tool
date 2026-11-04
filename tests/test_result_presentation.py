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
    assert "standing review items show what still needs attention" in page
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


@pytest.mark.parametrize("status", ["likely_eligible", "likely_ineligible", "eligible_pending_requirements",
                                    "manual_review_needed", "unsupported_municipality"])
def test_single_authority_for_verdict_copy(status):
    from app.services.rule_engine import Assessment
    assessment = Assessment(status)
    view = build_result_presentation(assessment)
    assert view.heading == assessment.label
    assert view.explanation == assessment.summary
    assert view.meaning and view.icon
    if status in {"likely_eligible", "eligible_pending_requirements"}:
        assert "Based on your answers" in view.explanation
        assert "not approval" in view.explanation
        assert "standing review items" in view.explanation


@pytest.mark.parametrize("form", FORMS)
def test_standing_review_prose_is_not_repeated_in_other_panels(client, form):
    import html
    result, _, _ = assess_submission(form)
    page = html.unescape(client.post("/results", data=form).get_data(as_text=True))
    standing = page.split('<details class="card standing-reviews">', 1)[1].split('</details>', 1)[0]
    why = page.split('<h2 id="why-heading">', 1)[1].split('</section>', 1)[0]
    for rule in result.standing_reviews:
        assert page.count(rule.message) == 1
        assert rule.message in standing and rule.message not in why
        assert rule.last_verified in standing and rule.source_url in standing


def test_triggered_review_prose_is_in_why_once(client):
    import html
    form = boston_form(boston_category="owner_adjacent", rental_type="entire_home", primary_residence="no", host_present="no")
    result, _, _ = assess_submission(form)
    page = html.unescape(client.post("/results", data=form).get_data(as_text=True))
    why = page.split('<h2 id="why-heading">', 1)[1].split('</section>', 1)[0]
    for rule in result.triggered_reviews:
        assert page.count(rule.message) == 1 and rule.message in why


def test_each_checklist_item_has_its_own_source_date_and_transient_checkbox(client):
    from tests.test_questionnaire_flow import FormParser
    form = boston_form()
    result, _, _ = assess_submission(form)
    page = client.post("/results", data=form).get_data(as_text=True)
    for group in build_result_presentation(result).checklist_groups:
        for rule in group.rules:
            item = page.split(f'<li id="action-{rule.id}">', 1)[1].split('</li>', 1)[0]
            assert rule.source_url in item and rule.last_verified in item
            checkbox = next(attrs for tag, attrs, _ in FormParser(item).controls if attrs.get("type") == "checkbox")
            assert "name" not in checkbox and "checked" not in checkbox


def test_every_real_checklist_rule_has_a_short_action_title():
    from app.services.result_presentation import ACTION_TITLES
    from app.services.rule_loader import load_profiles
    for profile in load_profiles():
        for rule in profile["rules"]:
            if rule["category"] == "checklist":
                assert rule["id"] in ACTION_TITLES, (profile["id"], rule["id"])


def test_shared_rule_ids_do_not_show_another_citys_license_name():
    from app.services.result_presentation import ACTION_TITLES
    from app.services.rule_loader import load_profiles
    city_terms = {"Limited Lodging": "philadelphia", "DLCP": "washington", "Austin": "austin", "OSTR": "san_francisco"}
    for profile in load_profiles():
        for rule in profile["rules"]:
            title = ACTION_TITLES.get(rule["id"], "")
            for term, owner in city_terms.items():
                if term in title:
                    assert profile["id"] == owner, (profile["id"], rule["id"], title)
