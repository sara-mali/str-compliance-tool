"""Server-rendered assessment flows, including JavaScript-free form submission."""

import pytest

from app import create_app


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
    response = client.post("/results", data=example_form | changes)
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert f'data-status="{expected}"' in page
    assert "not legal advice or legal approval" in page
    assert "does not mean you are legally permitted" in page
    assert response.headers["Cache-Control"] == "no-store"
    assert "Set-Cookie" not in response.headers
    if expected != "unsupported_municipality":
        assert "Fictional Example City" in page
        assert "/example-rules#guest_limit" in page
        assert "2026-09-28" in page
        assert "Compliance checklist" in page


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
    page = client.post("/results", data=example_form).get_data(as_text=True)
    assert 'data-status="manual_review_needed"' in page
    assert "Rule data is unavailable or invalid" in page
    assert client.get("/check").status_code == 200


def test_editing_preserves_explicit_unknown(client, example_form):
    page = client.post("/check", data=example_form | {"primary_residence": "unknown"}).get_data(as_text=True)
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
