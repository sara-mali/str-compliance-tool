"""Type-ahead suggestions use fake Photon responses only; no real addresses or network."""

from io import BytesIO
import json
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

import pytest

from app import create_app
from app.services.address_suggest import MAX_BYTES, suggest_addresses
from app.services.rule_loader import load_profiles


def feature(city="Princeton", state="New Jersey", country="US", number="10", street="Fictional Lane", postcode="08540", **extra):
    properties = {"countrycode": country, "city": city, "state": state, "housenumber": number,
                  "street": street, "postcode": postcode} | extra
    return {"type": "Feature", "properties": {k: v for k, v in properties.items() if v is not None}}


def fake(*features):
    calls = []
    def opener(req, timeout):
        calls.append((req, timeout))
        return BytesIO(json.dumps({"type": "FeatureCollection", "features": list(features)}).encode())
    opener.calls = calls
    return opener


def test_request_is_bounded_and_identifies_the_app():
    opener = fake(feature())
    results = suggest_addresses("10 Fictional Lane", load_profiles(), opener=opener)
    req, timeout = opener.calls[0]
    url = urlsplit(req.full_url)
    assert url.scheme == "https" and url.hostname == "photon.komoot.io" and url.path == "/api/"
    assert parse_qs(url.query)["q"] == ["10 Fictional Lane"]
    assert timeout == 3 and "STR-Compass" in req.get_header("User-agent")
    assert results[0].label == "10 Fictional Lane, Princeton, NJ 08540"
    assert (results[0].municipality, results[0].state, results[0].supported) == ("Princeton", "NJ", True)


@pytest.mark.parametrize("city,state,expected,supported", [
    ("Philadelphia", "Pennsylvania", "Philadelphia", True),
    ("Brooklyn", "New York", "New York City", True),
    ("Trenton", "New Jersey", "Trenton", False),
    ("Washington", "District of Columbia", "Washington", True),
    ("Chicago", "Illinois", "Chicago", False),
])
def test_cities_resolve_through_exact_profile_aliases(city, state, expected, supported):
    result = suggest_addresses("10 Fictional Lane", load_profiles(), opener=fake(feature(city, state)))[0]
    assert (result.municipality, result.supported) == (expected, supported)


def test_non_us_incomplete_and_duplicate_features_are_dropped():
    opener = fake(feature(country="CA", state="Ontario"), feature(city=None), feature(state="Atlantis"),
                  feature(number=None, street=None), feature(), feature(), feature(number="12"))
    results = suggest_addresses("Fictional Lane", load_profiles(), opener=opener)
    assert [r.label for r in results] == ["10 Fictional Lane, Princeton, NJ 08540", "12 Fictional Lane, Princeton, NJ 08540"]


def test_at_most_five_suggestions():
    features = [feature(number=str(n)) for n in range(1, 12)]
    assert len(suggest_addresses("Fictional Lane", load_profiles(), opener=fake(*features))) == 5


@pytest.mark.parametrize("query", [None, "", "abc", "   x  ", "x" * 201])
def test_short_or_long_input_never_contacts_photon(query):
    def forbidden(*a, **k):
        pytest.fail("Invalid query must not make a request")
    assert suggest_addresses(query, [], opener=forbidden) == ()


@pytest.mark.parametrize("body", [b"not json", b"{}", b"null", b'{"features": {}}', b"x" * (MAX_BYTES + 1)])
def test_bad_responses_return_nothing(body):
    assert suggest_addresses("10 Fictional Lane", [], opener=lambda *a, **k: BytesIO(body)) == ()


@pytest.mark.parametrize("failure", [TimeoutError("private-address"), URLError("private-address"), OSError("private-address")])
def test_errors_are_never_logged_or_echoed(failure, caplog):
    def opener(*a, **k):
        raise failure
    assert suggest_addresses("private-address", [], opener=opener) == ()
    assert "private-address" not in caplog.text


def test_suggest_route_returns_json_without_storage():
    client = create_app({"TESTING": True, "ADDRESS_SUGGEST_OPENER": fake(feature())}).test_client()
    response = client.post("/suggest", data={"q": "10 Fictional Lane"})
    assert response.status_code == 200 and response.is_json
    assert response.get_json() == {"suggestions": [{"label": "10 Fictional Lane, Princeton, NJ 08540",
                                                    "municipality": "Princeton", "state": "NJ", "supported": True}]}
    assert response.headers["Cache-Control"] == "no-store"
    assert "Set-Cookie" not in response.headers
    assert client.get("/suggest").status_code == 405


def test_picked_supported_suggestion_skips_to_property_questions(client):
    page = client.post("/check", data={"municipality": "Princeton", "state": "NJ", "located": "yes"}).get_data(as_text=True)
    assert 'data-start-step="1"' in page and "City found." in page
    assert 'name="princeton_arrangement"' in page
    unsupported = client.post("/check", data={"municipality": "Trenton", "state": "NJ", "located": "yes"}).get_data(as_text=True)
    assert 'data-start-step="0"' in unsupported and "Not yet supported" in unsupported
    plain = client.post("/check", data={"municipality": "Princeton", "state": "NJ"}).get_data(as_text=True)
    assert 'data-start-step="0"' in plain and "City found." not in plain


def test_census_lookup_of_supported_city_also_skips_ahead(client, monkeypatch):
    body = {"result": {"addressMatches": [{"addressComponents": {"city": "PHILADELPHIA", "state": "PA"}}]}}
    class FakeOpener:
        def open(self, *a, **k):
            return BytesIO(json.dumps(body).encode())
    monkeypatch.setattr("app.services.geocode.request.build_opener", lambda *a: FakeOpener())
    page = client.post("/locate", data={"address": "private-street-marker"}).get_data(as_text=True)
    assert 'data-start-step="1"' in page and "private-street-marker" not in page


def mapbox_feature(full="221 Fictional Street, Princeton, New Jersey 08542, United States", place="Princeton",
                   region_code="NJ", region="New Jersey", country="US", feature_type="address"):
    return {"type": "Feature", "properties": {
        "feature_type": feature_type, "full_address": full,
        "context": {"place": {"name": place}, "region": {"name": region, "region_code": region_code},
                    "country": {"country_code": country}}}}


def routed(mapbox=None, photon=None):
    """Answer Mapbox and Photon separately; None simulates a provider failure."""
    calls = []
    def opener(req, timeout):
        host = urlsplit(req.full_url).hostname
        calls.append(host)
        features = mapbox if host == "api.mapbox.com" else photon
        if features is None:
            raise URLError("down")
        return BytesIO(json.dumps({"type": "FeatureCollection", "features": features}).encode())
    opener.calls = calls
    return opener


def test_mapbox_request_uses_us_address_autocomplete():
    opener = routed(mapbox=[mapbox_feature()])
    results = suggest_addresses("221 Fict", load_profiles(), opener=opener, mapbox_token="pk.test-token")
    assert opener.calls == ["api.mapbox.com"]
    assert results[0].label == "221 Fictional Street, Princeton, New Jersey 08542"
    assert (results[0].municipality, results[0].state, results[0].supported) == ("Princeton", "NJ", True)


def test_mapbox_query_parameters():
    seen = []
    def opener(req, timeout):
        seen.append(urlsplit(req.full_url))
        return BytesIO(b'{"features": []}')
    suggest_addresses("221 Fict", [], opener=opener, mapbox_token="pk.test-token")
    url = seen[0]
    assert url.scheme == "https" and url.path == "/search/geocode/v6/forward"
    query = parse_qs(url.query)
    assert query["q"] == ["221 Fict"] and query["access_token"] == ["pk.test-token"]
    assert (query["country"], query["types"], query["autocomplete"], query["limit"]) == (["us"], ["address"], ["true"], ["5"])


@pytest.mark.parametrize("feature,expected", [
    (mapbox_feature(place="Philadelphia", region_code="PA", region="Pennsylvania",
                    full="1500 Fictional Street, Philadelphia, Pennsylvania 19102, United States"), ("Philadelphia", True)),
    (mapbox_feature(place="Brooklyn", region_code="NY", region="New York",
                    full="1 Fictional Avenue, Brooklyn, New York 11201, United States"), ("New York City", True)),
    (mapbox_feature(place="Washington", region_code="DC", region="District of Columbia",
                    full="1 Fictional Avenue NW, Washington, District of Columbia 20001, United States"), ("Washington", True)),
    (mapbox_feature(place="Chicago", region_code="IL", region="Illinois",
                    full="1 Fictional Street, Chicago, Illinois 60601, United States"), ("Chicago", False)),
])
def test_mapbox_cities_resolve_through_profile_aliases(feature, expected):
    result = suggest_addresses("1 Fictional", load_profiles(), opener=routed(mapbox=[feature]), mapbox_token="pk.t")[0]
    assert (result.municipality, result.supported) == expected


def test_mapbox_non_addresses_and_incomplete_features_are_dropped():
    features = [mapbox_feature(feature_type="street"), mapbox_feature(country="CA"), mapbox_feature(place=None),
                mapbox_feature(region_code="ZZ", region="Nowhere"), {"properties": None}, mapbox_feature()]
    results = suggest_addresses("221 Fict", load_profiles(), opener=routed(mapbox=features), mapbox_token="pk.t")
    assert [r.municipality for r in results] == ["Princeton"]


def test_mapbox_empty_result_does_not_fall_back_to_photon():
    opener = routed(mapbox=[], photon=[feature()])
    assert suggest_addresses("221 Fict", load_profiles(), opener=opener, mapbox_token="pk.t") == ()
    assert opener.calls == ["api.mapbox.com"]


def test_mapbox_failure_falls_back_to_photon(caplog):
    opener = routed(mapbox=None, photon=[feature()])
    results = suggest_addresses("10 Fictional Lane", load_profiles(), opener=opener, mapbox_token="pk.secret-token")
    assert opener.calls == ["api.mapbox.com", "photon.komoot.io"]
    assert results[0].label == "10 Fictional Lane, Princeton, NJ 08540"
    assert "pk.secret-token" not in caplog.text


def test_token_comes_from_environment_and_never_reaches_pages(monkeypatch):
    monkeypatch.setenv("MAPBOX_ACCESS_TOKEN", " pk.secret-token ")
    app = create_app({"TESTING": True, "ADDRESS_SUGGEST_OPENER": routed(mapbox=[mapbox_feature()])})
    assert app.config["MAPBOX_ACCESS_TOKEN"] == "pk.secret-token"
    client = app.test_client()
    for page in (client.get("/").get_data(as_text=True), client.get("/check").get_data(as_text=True)):
        assert "pk.secret-token" not in page
        assert "Suggestions come from Mapbox" in page and "Search by Mapbox" in page
    response = client.post("/suggest", data={"q": "221 Fict"})
    assert "pk.secret-token" not in response.get_data(as_text=True)
    assert response.get_json()["suggestions"][0]["municipality"] == "Princeton"


def test_without_token_pages_name_photon(monkeypatch):
    monkeypatch.delenv("MAPBOX_ACCESS_TOKEN", raising=False)
    page = create_app({"TESTING": True}).test_client().get("/").get_data(as_text=True)
    assert "Suggestions come from OpenStreetMap (Photon)" in page and "Search by Mapbox" not in page
