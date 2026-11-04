"""Shared, explicit answers for the fictional city; no real property data."""

import pytest

from app import create_app
from app.services.rule_loader import find_profile, load_profiles


@pytest.fixture
def example_form():
    return {
        "municipality": "Example City", "state": "DEMO", "property_type": "single_family",
        "primary_residence": "yes", "rental_type": "private_room", "host_present": "yes",
        "annual_rental_days": "90", "guest_count": "4", "permit_status": "valid",
        "ownership_status": "owner", "accommodation_type": "residential", "stay_length": "3",
        "insurance_confirmed": "yes", "special_restrictions": "no",
    }


@pytest.fixture
def example_profile():
    return find_profile(load_profiles(), "Example City", "DEMO")


@pytest.fixture
def client():
    return create_app({"TESTING": True}).test_client()


@pytest.fixture(autouse=True)
def no_test_network(monkeypatch):
    """Fail fast if a test accidentally attempts a real network connection."""
    import socket
    def forbidden(*args, **kwargs):
        pytest.fail("Tests must mock network access")
    monkeypatch.setattr(socket, "create_connection", forbidden)
    # A developer's real token must not change which provider tests exercise.
    monkeypatch.delenv("MAPBOX_ACCESS_TOKEN", raising=False)


@pytest.fixture
def verified_copy(tmp_path):
    """Copy shipped profiles to a test directory, marking drafts as verified there only."""
    import json
    from pathlib import Path
    import shutil

    def make(*profile_ids):
        source = Path(__file__).resolve().parents[1] / "app" / "data" / "municipalities"
        target = tmp_path / "municipalities"
        shutil.copytree(source, target, dirs_exist_ok=True)
        for profile_id in profile_ids:
            path = target / f"{profile_id}.json"
            profile = json.loads(path.read_text(encoding="utf-8"))
            profile["verified"] = True
            path.write_text(json.dumps(profile), encoding="utf-8")
        return target
    return make
