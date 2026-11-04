"""Jurisdiction discovery uses fake Census responses only; no real addresses."""

from io import BytesIO
import json
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

import pytest

from app.services.geocode import FALLBACK, MAX_BYTES, NoRedirects, lookup_jurisdiction
from app.services.rule_loader import load_profiles


def payload(city="Brooklyn", state="NY"):
    return {"result": {"addressMatches": [{"addressComponents": {"city": city, "state": state}}]}}


@pytest.mark.parametrize("city,state,expected", [
    ("Brooklyn", "NY", "New York City"), ("Queens", "NY", "New York City"),
    ("Bronx", "NY", "New York City"), ("Manhattan", "NY", "New York City"),
    ("Staten Island", "NY", "New York City"), ("Dorchester", "MA", "Boston"),
    ("Roxbury", "MA", "Boston"), ("San Francisco", "CA", "San Francisco"),
    ("South San Francisco", "CA", "South San Francisco"), ("Brooklyn", "CT", "Brooklyn"),
])
def test_census_components_and_exact_aliases(city, state, expected):
    calls = []
    def fake(req, timeout):
        calls.append((req.full_url, timeout))
        return BytesIO(json.dumps(payload(city, state)).encode())
    result = lookup_jurisdiction("123 Fictional St, Test", load_profiles(), opener=fake)
    assert (result.municipality, result.state) == (expected, state)
    url, timeout = calls[0]
    assert urlsplit(url).hostname == "geocoding.geo.census.gov"
    assert urlsplit(url).path.endswith("/onelineaddress")
    assert parse_qs(urlsplit(url).query)["benchmark"] == ["Public_AR_Current"]
    assert timeout == 4


@pytest.mark.parametrize("body", [b"not json", b"{}", b"null", b"x" * (MAX_BYTES + 1),
    b'{"result":{"addressMatches":[]}}', b'{"result":{"addressMatches":[{},{}]}}',
    json.dumps(payload("", "NY")).encode(), json.dumps(payload("Boston", None)).encode()])
def test_bad_or_ambiguous_response_falls_back(body):
    result = lookup_jurisdiction("123 Fictional St", [], opener=lambda *a, **k: BytesIO(body))
    assert result.message == FALLBACK
    assert result.municipality is None


@pytest.mark.parametrize("failure", [TimeoutError("private-address"), URLError("private-address"), OSError("private-address")])
def test_errors_are_never_logged_or_echoed(failure, caplog):
    def fake(*a, **k):
        raise failure
    result = lookup_jurisdiction("private-address", [], opener=fake)
    assert result.message == FALLBACK
    assert "private-address" not in repr(result) + caplog.text


def test_redirect_is_not_followed():
    assert NoRedirects().redirect_request(None, None, 302, None, None, "https://other.example") is None


@pytest.mark.parametrize("address", [None, "", "x" * 301])
def test_invalid_input_never_contacts_census(address):
    def fake(*a, **k):
        pytest.fail("Invalid address must not make a request")
    assert lookup_jurisdiction(address, [], opener=fake).message == FALLBACK


@pytest.mark.parametrize("city,state,supported", [("Dorchester", "MA", True), ("Princeton", "NJ", True), ("Trenton", "NJ", False)])
def test_lookup_route_forgets_address_and_lists_supported_cities(client, monkeypatch, city, state, supported):
    class FakeOpener:
        def open(self, *a, **k):
            return BytesIO(json.dumps(payload(city, state)).encode())
    monkeypatch.setattr("app.services.geocode.request.build_opener", lambda *a: FakeOpener())
    response = client.post("/locate", data={"address": "private-street-marker"})
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "private-street-marker" not in page
    assert ("City found" if supported else "Not yet supported") in page
    for name in ("Boston", "San Francisco", "New York City", "Princeton", "Philadelphia"):
        assert name in page
    assert response.headers["Cache-Control"] == "no-store"
    assert "Set-Cookie" not in response.headers


def test_lookup_failure_keeps_manual_path_and_results_never_geocode(client, monkeypatch, example_form):
    class BrokenOpener:
        def open(self, *a, **k):
            raise TimeoutError()
    monkeypatch.setattr("app.services.geocode.request.build_opener", lambda *a: BrokenOpener())
    page = client.post("/locate", data={"address": "private-marker"}).get_data(as_text=True)
    assert FALLBACK in page and 'name="municipality"' in page and 'name="state"' in page
    def forbidden(*a, **k):
        pytest.fail("Assessment must remain offline")
    monkeypatch.setattr("app.services.geocode.request.build_opener", forbidden)
    page = client.post("/demo/results", data=example_form | {"address": "private-marker"}).get_data(as_text=True)
    assert 'data-status="likely_eligible"' in page
    assert "private-marker" not in page


@pytest.mark.parametrize("city", ["WASHINGTON", "Washington"])
def test_census_dc_match_maps_to_district_not_washington_state(city):
    result = lookup_jurisdiction("1 Fictional Ave NW", load_profiles(),
                                 opener=lambda *a, **k: BytesIO(json.dumps(payload(city, "DC")).encode()))
    assert (result.municipality, result.state) == ("Washington", "DC")
    assert result.message is None
