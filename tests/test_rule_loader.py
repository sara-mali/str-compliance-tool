"""Fail-closed data validation and exact municipality identity tests."""

from copy import deepcopy
import json

import pytest

from app.services.rule_loader import ProfileError, find_profile, load_profiles, validate_profile


@pytest.mark.parametrize("change", [
    {"schema_version": 99}, {"verified": "true"}, {"last_verified": "not-a-date"},
    {"rules": []}, {"required_fields": ["address_inferred_ownership"]},
])
def test_invalid_profiles_are_rejected(example_profile, change):
    with pytest.raises(ProfileError):
        validate_profile(example_profile | change)


@pytest.mark.parametrize("change", [
    {"condition": {"field": "guest_count", "operator": "eval", "value": 4}},
    {"condition": {"field": "guest_count", "operator": "lte", "value": True}},
    {"source_url": "javascript:alert(1)"}, {"source_title": ""},
    {"category": "approve"}, {"last_verified": "2026-09-27"},
])
def test_invalid_rules_are_rejected(example_profile, change):
    profile = deepcopy(example_profile)
    profile["rules"][0].update(change)
    with pytest.raises(ProfileError):
        validate_profile(profile)


def test_duplicate_rules_are_rejected(example_profile):
    example_profile["rules"].append(deepcopy(example_profile["rules"][0]))
    with pytest.raises(ProfileError):
        validate_profile(example_profile)


def test_corrupt_file_rejected(tmp_path):
    (tmp_path / "broken.json").write_text("{")
    with pytest.raises(ProfileError):
        load_profiles(tmp_path)


def test_duplicate_json_keys_rejected(tmp_path):
    (tmp_path / "ambiguous.json").write_text('{"verified": false, "verified": true}')
    with pytest.raises(ProfileError, match="Duplicate JSON key"):
        load_profiles(tmp_path)


def test_filename_must_match_id(tmp_path, example_profile):
    (tmp_path / "wrong.json").write_text(json.dumps(example_profile))
    with pytest.raises(ProfileError):
        load_profiles(tmp_path)


def test_exact_matching_and_no_path_traversal(example_profile):
    profiles = [example_profile]
    assert find_profile(profiles, "  EXAMPLE-CITY  ", "demo") == example_profile
    assert find_profile(profiles, "Example City", "NY") is None
    assert find_profile(profiles, "Example Cit", "DEMO") is None
    assert find_profile(profiles, "../../example_city", "DEMO") is None


@pytest.mark.parametrize("value", [None, [], "true", 1])
def test_malformed_conditions_fail_closed(example_profile, value):
    example_profile["rules"][0]["condition"] = value
    with pytest.raises(ProfileError):
        validate_profile(example_profile)


def test_real_source_must_match_specific_entry():
    profile = find_profile(load_profiles(), "Boston", "MA")
    profile["rules"][0]["source_url"] = "https://www.boston.gov/"
    with pytest.raises(ProfileError):
        validate_profile(profile)


def test_nonofficial_source_rejected():
    profile = find_profile(load_profiles(), "Boston", "MA")
    profile["rules"][0]["source_url"] = "https://example.com/rules"
    with pytest.raises(ProfileError):
        validate_profile(profile)


@pytest.mark.parametrize("summary", [None, {}, [{"text": "Missing sources"}],
    [{"text": "Test", "rule_ids": []}], [{"text": "Test", "rule_ids": ["invented"]}],
    [{"text": "Test", "rule_ids": ["registration"]}],
    [{"text": "Test", "rule_ids": ["primary_residence", "primary_residence"]}]])
def test_summary_requires_existing_eligibility_citations(example_profile, summary):
    with pytest.raises(ProfileError):
        validate_profile(example_profile | {"summary": summary})


def test_optional_summary_retains_provenance_validation(example_profile):
    profile = example_profile | {"summary": [{"text": "Fictional primary residence condition.", "rule_ids": ["primary_residence"]}]}
    assert validate_profile(profile) == profile
    profile["rules"][0]["source_url"] = "https://untrusted.example"
    with pytest.raises(ProfileError):
        validate_profile(profile)
