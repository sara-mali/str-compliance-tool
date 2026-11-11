"""City extension registry and complete state normalization."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from app.services.city_registry import CITY_CONFIG, CityConfig, answer_issues
from app.services.questionnaire import FIELD_MAP
from app.services.rule_loader import normalize_state
from app.services.states import STATE_NAMES


@pytest.mark.parametrize("name,abbreviation", list(STATE_NAMES.items()))
def test_state_names_and_abbreviations(name, abbreviation):
    assert normalize_state("  " + name.title() + "  ") == abbreviation
    assert normalize_state(abbreviation.lower()) == abbreviation


def test_all_fifty_states_present():
    assert len(set(STATE_NAMES.values()) - {"DC", "PR", "GU", "AS", "MP", "VI"}) == 50


def test_registered_fields_are_shared_and_checks_are_scoped(monkeypatch):
    for city, config in CITY_CONFIG.items():
        assert all(FIELD_MAP[field.name] == field and field.group == city for field in config.fields)
    monkeypatch.setitem(CITY_CONFIG, "new_city", CityConfig(answer_checks=(lambda facts: ("Review new fact",),)))
    assert answer_issues("new_city", {}) == ("Review new fact",)
    assert answer_issues("unregistered_city", {}) == ()


def test_new_city_needs_only_profile_source_and_optional_registry_entry(tmp_path):
    # Separate interpreter models an app restart after adding reviewed local data.
    root = Path(__file__).resolve().parents[1]
    shutil.copytree(root / "app", tmp_path / "app", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(root / "docs/sources", tmp_path / "docs/sources")
    registry = tmp_path / "app/services/city_registry.py"
    content = registry.read_text().replace('OFFICIAL_HOSTS =', '''CITY_CONFIG["test_city"] = CityConfig(
    fields=(Field("test_fact", "Test fact?", "boolean", YES_NO, group="test_city"),),
    official_hosts=("test-city.gov",),
    answer_checks=(lambda facts: ("Test consistency issue",) if facts["test_fact"] is False else (),),
)
OFFICIAL_HOSTS =''')
    registry.write_text(content)
    (tmp_path / "docs/sources/test-city.md").write_text(
        '### TST-01 — Test source\nhttps://test-city.gov/rules\n**Accessed:** 2026-09-28\n')
    profile = {"schema_version": 1, "id": "test_city", "name": "Test City", "state": "NJ",
               "aliases": [], "kind": "verified_municipality", "verified": True,
               "last_verified": "2026-09-28", "scope": "Test fixture only", "required_fields": ["test_fact"],
               "rules": [{"id": "test_fact", "category": "eligibility", "message": "Test rule",
                          "source_url": "https://test-city.gov/rules", "source_title": "Test source",
                          "source_entry": "docs/sources/test-city.md#tst-01", "last_verified": "2026-09-28",
                          "condition": {"field": "test_fact", "operator": "equals", "value": True}}]}
    (tmp_path / "app/data/municipalities/test_city.json").write_text(json.dumps(profile))
    script = '''from app.services.assessment import assess_submission
from app import create_app
form = {"municipality": "Test City", "state": "New Jersey", "test_fact": "yes"}
assert assess_submission(form)[0].status == "likely_eligible"
assert assess_submission(form | {"test_fact": "unknown"})[0].status == "manual_review_needed"
result = assess_submission(form | {"test_fact": "no"})[0]
assert result.status == "likely_ineligible" and "Test consistency issue" in result.unresolved
page = create_app({"TESTING": True}).test_client().get("/check").get_data(as_text=True)
assert 'name="test_fact"' in page and 'data-group="test_city"' in page
'''
    result = subprocess.run([sys.executable, "-c", script], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("value", ["DC", "dc", "D.C.", "District of Columbia", "Washington, DC",
                                   "Washington D.C.", "washington dc"])
def test_district_of_columbia_normalizes(value):
    assert normalize_state(value) == "DC"


def test_washington_state_is_not_dc():
    assert normalize_state("Washington") == "WA"
    assert normalize_state("WA") == "WA"


def test_conditional_questions_are_only_used_where_they_are_shown():
    """A rule may use a conditionally shown answer only when its own `when` implies the condition."""
    from app.services.city_registry import display_conditions
    from app.services.rule_loader import load_profiles

    def implied(when, field, allowed):
        for predicate in when:
            if predicate["field"] != field:
                continue
            values = [predicate["value"]] if predicate["operator"] == "equals" else (
                predicate["value"] if predicate["operator"] == "in" else None)
            if values is not None and all(v in allowed for v in values):
                return True
        return False

    problems = []
    for profile in load_profiles():
        conditions = display_conditions(profile["id"])
        for rule in profile["rules"]:
            used = {p["field"] for p in rule.get("when", []) if "field" in p}
            if "field" in rule.get("condition", {}):
                used.add(rule["condition"]["field"])
            for field in used & set(conditions):
                for control, allowed in conditions[field]:
                    if not implied(rule.get("when", []), control, allowed):
                        problems.append((profile["id"], rule["id"], field, control))
    assert not problems, problems
