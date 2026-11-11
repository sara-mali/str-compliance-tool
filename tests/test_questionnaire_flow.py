"""Native HTML form contracts, city switching and lossless answer editing."""

from html.parser import HTMLParser
import re

import pytest

from app.services.assessment import assess_submission
from app.services.questionnaire import FIELDS
from tests.test_boston_audit import boston_form
from tests.test_san_francisco_audit import sf_form
from tests.test_municipal_profiles import city_form


class FormParser(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.controls = []
        self.forms = []
        self.current_form = None
        self.depth = 0
        self.max_depth = 0
        self.feed(page)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "form":
            self.depth += 1
            self.max_depth = max(self.max_depth, self.depth)
            self.current_form = attrs
            self.forms.append(attrs)
        if tag in {"input", "select", "option", "fieldset", "button"}:
            self.controls.append((tag, attrs, self.current_form))

    def handle_endtag(self, tag):
        if tag == "form":
            self.depth -= 1
            self.current_form = None


def test_four_native_sections_and_separate_address_owner(client):
    page = client.get("/check").get_data(as_text=True)
    parser = FormParser(page)
    assert parser.max_depth == 1
    steps = [attrs for tag, attrs, _ in parser.controls if tag == "fieldset"]
    assert len(steps) == 4 and all("hidden" not in attrs for attrs in steps)
    address = next(attrs for tag, attrs, _ in parser.controls if attrs.get("name") == "address")
    assert address["form"] == "address-lookup" and not address.get("value")
    assert 'id="show-all-questions"' in page


@pytest.mark.parametrize("form,visible,hidden", [
    (boston_form(), "boston_category", "permanent_occupant"),
    (sf_form(), "unhosted_nights", "boston_category"),
    (city_form("Brooklyn", "New York", permanent_occupant="yes", counted_guests="2"), "permanent_occupant", "unhosted_nights"),
])
def test_city_refresh_without_js_enables_only_selected_questions(client, form, visible, hidden):
    page = client.post("/check", data=form).get_data(as_text=True)
    controls = {attrs.get("name"): attrs for tag, attrs, _ in FormParser(page).controls if tag in {"input", "select"}}
    assert "disabled" not in controls[visible]
    assert "disabled" in controls[hidden]
    assert "I don&#39;t know" not in page and "I don't know" not in page
    assert 'name="guest_count_unknown"' not in page


@pytest.mark.parametrize("form", [boston_form(), sf_form(), city_form("NYC", "NY", permanent_occupant="yes", counted_guests="2")])
def test_edit_roundtrip_preserves_all_given_city_and_common_answers(client, form):
    form = form | {"insurance_confirmed": "", "guest_count": ""}
    page = client.post("/results", data=form | {"address": "never-echo-this-address"}).get_data(as_text=True)
    parser = FormParser(page)
    values = {attrs["name"]: attrs["value"] for tag, attrs, owner in parser.controls
              if tag == "input" and attrs.get("type") == "hidden" and owner.get("class") == "edit-answers"}
    assert values == form
    edit = client.post("/check", data=values).get_data(as_text=True)
    insurance = re.search(r'<select id="insurance_confirmed".*?</select>', edit, re.S).group(0)
    assert "selected" not in insurance
    assert "never-echo-this-address" not in page + edit
    facts = assess_submission(values)[2].facts
    assert facts["guest_count"] is None and facts["insurance_confirmed"] is None


def test_stale_city_questions_cannot_affect_another_city():
    form = boston_form() | {"counted_guests": "invalid", "unhosted_nights": "100"}
    result, _, answers = assess_submission(form)
    assert result.status == "eligible_pending_requirements"
    assert answers.facts["counted_guests"] is answers.facts["unhosted_nights"] is None


@pytest.mark.parametrize("permission,expected", [("yes", "eligible_pending_requirements"),
    ("no", "likely_ineligible"), ("unknown", "manual_review_needed"), ("", "manual_review_needed")])
def test_nyc_tenant_permission_remains_a_real_condition(permission, expected):
    form = city_form("NYC", "NY", permanent_occupant="yes", counted_guests="2")
    form.update(ownership_status="tenant", tenant_lease_permission=permission)
    result, _, answers = assess_submission(form)
    assert result.status == expected
    if permission in {"", "unknown"}:
        assert answers.facts["tenant_lease_permission"] is None
        assert result.blocking_unknowns


def test_native_city_refresh_then_full_submission(client):
    form = boston_form()
    refreshed = client.post("/check", data={"municipality": "Boston", "state": "Massachusetts"})
    assert refreshed.status_code == 200
    response = client.post("/results", data=form)
    assert 'data-status="eligible_pending_requirements"' in response.get_data(as_text=True)
    assert "Set-Cookie" not in response.headers
