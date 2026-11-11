"""Server-rendered assessment flows, including JavaScript-free form submission."""

import html
import re

import pytest

from app import create_app
from app.services.assessment import assess_submission


@pytest.mark.parametrize("path", ["/", "/check", "/example-rules", "/static/css/style.css", "/static/js/questionnaire.js"])
def test_existing_pages_and_assets_work(client, path):
    assert client.get(path).status_code == 200


def test_health_returns_plain_success_without_cookie(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_data(as_text=True) == "ok\n"
    assert response.mimetype == "text/plain"
    assert "Set-Cookie" not in response.headers


@pytest.mark.parametrize("changes, expected", [
    ({}, "likely_eligible"), ({"guest_count": "5"}, "likely_ineligible"),
    ({"permit_status": "none"}, "eligible_pending_requirements"),
    ({"guest_count": "unknown"}, "manual_review_needed"),
    ({"municipality": "Princeton", "state": "NJ"}, "unsupported_municipality"),
])
def test_all_statuses_render_without_javascript(client, example_form, changes, expected):
    response = client.post("/demo/results", data=example_form | changes)
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert f'data-status="{expected}"' in page
    assert "not legal advice or legal approval" in page
    assert "does not mean you are legally permitted" in page
    assert response.headers["Cache-Control"] == "no-store"
    assert "Set-Cookie" not in response.headers
    if expected != "unsupported_municipality":
        assert "Fictional Example City" in page
        assert "the linked sources here are fictional" in page
        assert "/example-rules#guest_limit" in page
        assert "2026-09-28" in page
        assert "Requirements and compliance checklist" in page


@pytest.mark.parametrize("changes,status", [
    ({}, "likely_eligible"), ({"guest_count": "5"}, "likely_ineligible"),
    ({"permit_status": "none"}, "eligible_pending_requirements"),
    ({"guest_count": "unknown"}, "manual_review_needed"),
    ({"municipality": "Princeton", "state": "NJ"}, "unsupported_municipality"),
])
def test_result_structure_and_disclosures(client, example_form, changes, status):
    page = client.post("/demo/results", data=example_form | changes).get_data(as_text=True)
    assert f'data-status="{status}"' in page
    sections = ["This is informational only", "What this means:", "What you can do here",
                '>Do this</h2>', "Why we said this", "We can't check these for you",
                "Full rule-by-rule assessment", "Your answers"]
    positions = [page.index(section) for section in sections]
    assert positions == sorted(positions)
    assert page.count("not legal advice or legal approval") == 1
    assert page.count("<details ") == 4
    assert not re.search(r"<details\b[^>]*\bopen\b", page)
    assert 'aria-hidden="true"' in page
    assert "Edit answers" in page


def test_hard_failure_precedes_unresolved_facts(client, example_form):
    page = client.post("/demo/results", data=example_form | {
        "guest_count": "5", "primary_residence": "unknown", "permit_status": "unknown",
    }).get_data(as_text=True)
    why = page.split('<h2 id="why-heading">', 1)[1].split('</section>', 1)[0]
    assert 'data-status="likely_ineligible"' in page
    assert why.index("Demo rule: no more than four guests") < why.index("Unresolved facts")
    assert "Is the offered unit your primary residence?" in why


def test_each_failure_is_visible_once_in_main_sections(client, example_form):
    form = example_form | {"primary_residence": "no", "guest_count": "5",
                           "annual_rental_days": "100", "host_present": "no"}
    result, _, _ = assess_submission(form)
    page = html.unescape(client.post("/demo/results", data=form).get_data(as_text=True))
    for rule in result.results:
        if rule.outcome == "fail":
            assert page.count(rule.message) == 1
            assert f'id="{rule.id}"' in page
            assert f'href="{rule.source_url}"' in page


def test_boston_missing_answers_are_specific(client):
    page = client.post("/results", data={"municipality": "Boston", "state": "MA",
        "accommodation_type": "residential", "stay_length": "3"}).get_data(as_text=True)
    why = page.split('<h2 id="why-heading">', 1)[1].split('</section>', 1)[0]
    assert "Boston rental category" in why
    assert "nine-month requirement" in why
    assert "Municipal STR registration status" in why


def test_why_excludes_passing_and_standing_rules(client, example_form):
    page = client.post("/demo/results", data=example_form | {"guest_count": "5"}).get_data(as_text=True)
    why = page.split('<h2 id="why-heading">', 1)[1].split('</section>', 1)[0]
    full = page.split("<summary>Full rule-by-rule assessment</summary>", 1)[1].split("</details>", 1)[0]
    assert "Demo rule: no more than four guests" in why
    assert "Demo rule: the offered unit must be your primary residence" not in why
    assert "Demo rule: the offered unit must be your primary residence" in full


def test_real_blocker_has_source_and_date_in_main_flow(client):
    form = {"municipality": "New York City", "state": "NY", "accommodation_type": "residential",
            "stay_length": "3", "rental_type": "entire_home"}
    assessment, _, _ = assess_submission(form)
    blocker = next(rule for rule in assessment.results if rule.id == "no_entire_unit")
    page = html.unescape(client.post("/results", data=form).get_data(as_text=True))
    why = page.split('<h2 id="why-heading">', 1)[1].split('</section>', 1)[0]
    assert blocker.message in why
    assert f'href="{blocker.source_url}"' in why and blocker.last_verified in why
    assert "permanent occupant" in why


@pytest.mark.parametrize("city,state", [("New York City", "NY"), ("Boston", "MA"), ("San Francisco", "CA")])
def test_every_rule_retains_evidence_and_full_wording(client, city, state):
    form = {"municipality": city, "state": state}
    assessment, profile, _ = assess_submission(form)
    page = html.unescape(client.post("/results", data=form).get_data(as_text=True))
    assert profile["scope"] in page
    for rule in assessment.results:
        assert rule.message in page and rule.explanation in page
        assert rule.source_title in page and f'href="{rule.source_url}"' in page
        assert rule.last_verified in page
        assert f'id="evidence-{rule.id}"' in page


def test_blank_submission_needs_review(client):
    page = client.post("/results", data={}).get_data(as_text=True)
    assert 'data-status="manual_review_needed"' in page
    assert "Municipality and state are needed" in page


def test_user_input_is_escaped_and_unknown_fields_are_not_echoed(client):
    page = client.post("/results", data={"municipality": "<script>alert(1)</script>", "state": "NJ", "ssn": "private-value"}).get_data(as_text=True)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page
    assert "private-value" not in page


def test_invalid_catalog_returns_review_not_server_error(tmp_path, example_form):
    (tmp_path / "invalid.json").write_text("{}")
    client = create_app({"TESTING": True, "PROFILE_DIRECTORY": tmp_path}).test_client()
    page = client.post("/demo/results", data=example_form).get_data(as_text=True)
    assert 'data-status="manual_review_needed"' in page
    assert "Rule data is unavailable or invalid" in page
    assert client.get("/check").status_code == 200


def test_editing_preserves_explicit_unknown(client, example_form):
    page = client.post("/demo/check", data=example_form | {"primary_residence": "unknown"}).get_data(as_text=True)
    assert 'value="unknown" selected' in page
    assert 'value="Example City"' in page


@pytest.mark.parametrize("city,state,verified", [
    ("New York City", "NY", "2026-09-28"),
    ("San Francisco", "CA", "2026-09-29"),
    ("Boston", "MA", "2026-09-29"),
])
def test_real_city_results_include_sources_and_review(client, city, state, verified):
    page = client.post("/results", data={"municipality": city, "state": state}).get_data(as_text=True)
    assert 'data-status="manual_review_needed"' in page
    assert 'href="https://' in page
    assert verified in page
    assert "Unresolved facts" in page
    assert "Fictional Example City — demonstration" not in page


@pytest.mark.parametrize("form,failed_rule", [
    ({"municipality": "Boston", "state": "MA", "accommodation_type": "residential",
      "stay_length": "3", "boston_category": "limited_share", "ownership_status": "tenant",
      "rental_type": "private_room", "host_present": "yes", "guest_count": "2"},
     "owner_required"),
    ({"municipality": "San Francisco", "state": "CA", "accommodation_type": "residential",
      "stay_length": "3", "property_type": "adu", "ownership_status": "owner",
      "primary_residence": "yes", "unhosted_nights": "0"},
     "no_adu"),
])
def test_city_questionnaire_to_results_hard_failure_with_unknowns(client, form, failed_rule):
    questionnaire = client.post("/check", data=form).get_data(as_text=True)
    assert form["municipality"] in questionnaire
    page = client.post("/results", data=form).get_data(as_text=True)
    assert 'data-status="likely_ineligible"' in page
    assert failed_rule in page
    assert "Unresolved facts" in page
    assert "not legal advice or legal approval" in page


def test_real_flow_cannot_select_fictional_profile(client, example_form):
    for path in ("/", "/check"):
        page = client.get(path).get_data(as_text=True)
        assert "Example City" not in page and 'name="special_restrictions"' not in page
        assert "/demo/" not in page and "/example-rules" not in page
    page = client.post("/results", data=example_form).get_data(as_text=True)
    assert 'data-status="unsupported_municipality"' in page
    assert '/example-rules#' not in page


def test_demo_is_explicit_and_does_not_assess_real_cities(client, example_form):
    page = client.get("/demo/check").get_data(as_text=True)
    assert "demonstration only" in page and 'value="Example City"' in page
    assert 'action="/demo/results"' in page and 'name="address"' not in page
    result = client.post("/demo/results", data=example_form).get_data(as_text=True)
    assert 'data-status="likely_eligible"' in result and 'action="/demo/check"' in result
    real = client.post("/demo/results", data={"municipality": "Boston", "state": "MA"}).get_data(as_text=True)
    assert 'data-status="unsupported_municipality"' in real
    assert 'codelibrary.amlegal.com' not in real


@pytest.mark.parametrize("city,state", [("Trenton", "NJ"), ("Pittsburgh", "PA"), ("Princeton", "PA"),
                                        ("Chicago", "IL"), ("Washington", "WA"), ("Austin", "MN")])
def test_unprofiled_real_cities_are_not_yet_supported(client, city, state):
    page = client.post("/results", data={"municipality": city, "state": state, "stay_length": "3",
                                         "accommodation_type": "residential"}).get_data(as_text=True)
    assert 'data-status="unsupported_municipality"' in page
    assert "Not yet supported" in page


def test_relationship_and_stay_length_have_no_explicit_unknown_control(client):
    import re
    page = client.get("/check").get_data(as_text=True)
    relationship = re.search(r'<select id="ownership_status".*?</select>', page, re.S).group(0)
    assert 'value="unknown"' not in relationship and 'value="other"' in relationship
    assert 'name="stay_length_unknown"' not in page
    assert 'name="guest_count_unknown"' in page
    property_type = re.search(r'<select id="property_type".*?</select>', page, re.S).group(0)
    assert 'value="unknown"' in property_type


def test_blank_stay_length_still_means_unknown(client):
    from app.services.assessment import assess_submission
    form = {"municipality": "Boston", "state": "MA", "accommodation_type": "residential", "ownership_status": "owner"}
    result, _, answers = assess_submission(form | {"stay_length": ""})
    assert answers.facts["stay_length"] is None and result.status == "manual_review_needed"


def test_source_links_open_in_a_new_tab(client):
    import re
    from tests.test_princeton import princeton_form
    page = client.post("/results", data=princeton_form()).get_data(as_text=True)
    links = re.findall(r'<a href="https://[^"]+"[^>]*>', page)
    assert links and all('target="_blank"' in link and 'rel="noopener noreferrer"' in link for link in links)
    assert "(opens in a new tab)" in page


def test_home_lists_supported_cities_with_proper_state_names(client):
    page = client.get("/").get_data(as_text=True)
    assert "District of Columbia" in page and "District Of Columbia" not in page
    for city in ("Austin", "Boston", "New York City", "Philadelphia", "Princeton", "San Francisco", "Washington"):
        assert city in page
