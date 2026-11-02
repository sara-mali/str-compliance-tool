"""Optional jurisdiction discovery, separate from offline rule assessment.

Only the Census request sees the address. Never log requests, responses or
exceptions here: they can contain the submitted address. No cache or storage.
"""

from dataclasses import dataclass
import json
from urllib import request
from urllib.parse import urlencode

from app.services.rule_loader import find_profile, normalize_state

ENDPOINT = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"
TIMEOUT = 4
MAX_BYTES = 256_000
FALLBACK = "We could not confidently find your city. Enter the city and state below to continue without an address."


@dataclass(frozen=True)
class Jurisdiction:
    municipality: str | None = None
    state: str | None = None
    message: str | None = None


class NoRedirects(request.HTTPRedirectHandler):
    """Do not forward an address to another URL, including on redirects."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def lookup_jurisdiction(address, profiles, opener=None):
    """Accept exactly one Census match; return only a city/state or safe error."""
    if not isinstance(address, str) or not address.strip() or len(address) > 300:
        return Jurisdiction(message=FALLBACK)
    params = urlencode({"address": address.strip(), "benchmark": "Public_AR_Current", "format": "json"})
    req = request.Request(ENDPOINT + "?" + params, headers={"Accept": "application/json"})
    try:
        open_request = opener or request.build_opener(NoRedirects()).open
        with open_request(req, timeout=TIMEOUT) as response:
            if getattr(response, "status", 200) != 200:
                return Jurisdiction(message=FALLBACK)
            body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            return Jurisdiction(message=FALLBACK)
        matches = json.loads(body)["result"]["addressMatches"]
        if not isinstance(matches, list) or len(matches) != 1:
            return Jurisdiction(message=FALLBACK)
        components = matches[0]["addressComponents"]
        city, state = components["city"], components["state"]
        if not (isinstance(city, str) and city.strip() and len(city) <= 120
                and isinstance(state, str) and len(state) == 2 and state.isalpha()):
            return Jurisdiction(message=FALLBACK)
        state = normalize_state(state)
        profile = find_profile([p for p in profiles if p["kind"] != "example"], city, state)
        return Jurisdiction(profile["name"] if profile else city.strip(), state)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        # In particular, never echo HTTPError/URLError (their URL has the address).
        return Jurisdiction(message=FALLBACK)
