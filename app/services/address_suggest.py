"""Optional type-ahead address suggestions, separate from offline rule assessment.

The server relays the partial address so the browser never contacts a third
party. With a Mapbox token, Mapbox Geocoding v6 supplies real US street
addresses; without one, or if Mapbox fails, Photon (OpenStreetMap) is used.
Never log requests, responses or exceptions here: they can contain the typed
address or the access token. No cache or storage (Mapbox temporary results).
"""

from dataclasses import dataclass
import json
from urllib import request
from urllib.parse import urlencode

from app.services.geocode import NoRedirects
from app.services.rule_loader import find_profile, normalize_state
from app.services.states import STATE_NAMES

ENDPOINT = "https://photon.komoot.io/api/"
MAPBOX_ENDPOINT = "https://api.mapbox.com/search/geocode/v6/forward"
TIMEOUT = 3
MAX_BYTES = 200_000
MIN_LENGTH, MAX_LENGTH = 4, 200
LIMIT = 5
USER_AGENT = "STR-Compass/1.0 (academic short-term rental prototype)"


@dataclass(frozen=True)
class Suggestion:
    label: str
    municipality: str
    state: str
    supported: bool


def _text(properties, key):
    value = properties.get(key)
    return value.strip() if isinstance(value, str) and value.strip() and len(value) <= 120 else None


def _suggestion(feature, profiles):
    properties = feature["properties"]
    if properties.get("countrycode") != "US":
        return None
    city, state_name = _text(properties, "city"), _text(properties, "state")
    if not city or not state_name:
        return None
    state = normalize_state(state_name)
    if state not in set(STATE_NAMES.values()):
        return None
    street, number = _text(properties, "street"), _text(properties, "housenumber")
    first = f"{number} {street}" if number and street else street or _text(properties, "name")
    if not first:
        return None
    postcode = _text(properties, "postcode")
    label = ", ".join([first, city, f"{state} {postcode}" if postcode else state])
    profile = find_profile(profiles, city, state)
    return Suggestion(label, profile["name"] if profile else city, state, profile is not None)


def _mapbox_suggestion(feature, profiles):
    properties = feature["properties"]
    context = properties.get("context") or {}
    if properties.get("feature_type") != "address" or (context.get("country") or {}).get("country_code") != "US":
        return None
    label, city = _text(properties, "full_address"), _text(context.get("place") or {}, "name")
    region = context.get("region") or {}
    state = normalize_state(_text(region, "region_code") or _text(region, "name") or "")
    if not label or not city or state not in set(STATE_NAMES.values()):
        return None
    label = label.removesuffix(", United States")
    profile = find_profile(profiles, city, state)
    return Suggestion(label, profile["name"] if profile else city, state, profile is not None)


def _fetch(url, opener, headers=None):
    """Return parsed features, or None on any failure; never raise or log."""
    req = request.Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT} | (headers or {}))
    try:
        open_request = opener or request.build_opener(NoRedirects()).open
        with open_request(req, timeout=TIMEOUT) as response:
            if getattr(response, "status", 200) != 200:
                return None
            body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            return None
        features = json.loads(body)["features"]
        return features if isinstance(features, list) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        # Never echo HTTPError/URLError: their URL contains the typed address and token.
        return None


def _collect(features, build, profiles):
    results, seen = [], set()
    for feature in features:
        try:
            suggestion = build(feature, profiles)
        except (KeyError, TypeError, AttributeError):
            suggestion = None
        if suggestion and suggestion.label not in seen:
            seen.add(suggestion.label)
            results.append(suggestion)
    return tuple(results[:LIMIT])


def suggest_addresses(query, profiles, opener=None, mapbox_token=None):
    """Return up to five US suggestions, or an empty tuple on any doubt or failure."""
    if not isinstance(query, str) or not MIN_LENGTH <= len(query.strip()) <= MAX_LENGTH:
        return ()
    real = [p for p in profiles if p["kind"] != "example"]
    if mapbox_token:
        params = urlencode({"q": query.strip(), "access_token": mapbox_token, "autocomplete": "true",
                            "country": "us", "types": "address", "limit": LIMIT, "language": "en"})
        features = _fetch(MAPBOX_ENDPOINT + "?" + params, opener)
        if features is not None:
            return _collect(features, _mapbox_suggestion, real)
    params = urlencode({"q": query.strip(), "limit": LIMIT * 2, "lang": "en"})
    features = _fetch(ENDPOINT + "?" + params, opener)
    return _collect(features, _suggestion, real) if features is not None else ()


def provider(mapbox_token):
    """Name the active suggestion source for the privacy notice."""
    return "Mapbox" if mapbox_token else "OpenStreetMap (Photon)"
