"""Merge official Census incorporated places into a non-legal research registry.

Source: TIGERweb ACS 2025 incorporated-place and state layers (January 1, 2025
vintage). This script never assigns verified coverage or researches STR law.
"""

import argparse
import csv
from datetime import date
from io import StringIO
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib import error, parse, request


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "data" / "municipality_registry.csv"
PLACES_URL = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
              "Places_CouSub_ConCity_SubMCD/MapServer/18/query")
STATES_URL = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
              "State_County/MapServer/36/query")
FIELDS = ("municipality_id", "name", "state", "state_fips", "place_fips",
          "municipality_type", "population", "official_website", "coverage_tier",
          "research_status", "profile_slug", "last_reviewed", "notes")
COVERAGE_TIERS = {"verified_profile", "partial_profile", "research_in_progress", "unsupported"}
RESEARCH_STATUSES = {"not_started", "sources_found", "needs_human_review",
                     "profile_drafted", "verified", "blocked_or_unavailable"}
PAGE_SIZE = 1000
MAX_RESPONSE_BYTES = 8_000_000
REQUEST_INTERVAL_SECONDS = 1.0


class RegistryError(ValueError):
    """A registry or Census response cannot be safely interpreted."""


class CensusRedirects(request.HTTPRedirectHandler):
    """Keep Census API requests on the same HTTPS host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, new = parse.urlsplit(req.full_url), parse.urlsplit(newurl)
        if new.scheme != "https" or new.hostname != old.hostname:
            raise RegistryError("Census request redirected away from its official HTTPS host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class CensusClient:
    """Make bounded, paced requests to the two fixed official Census layers."""

    def __init__(self, opener=None, sleep=time.sleep):
        self.opener = opener or request.build_opener(CensusRedirects()).open
        self.sleep = sleep
        self.calls = 0

    def query(self, endpoint: str, **params) -> dict:
        """Read one ArcGIS JSON response, rejecting errors and oversized bodies."""
        if endpoint not in {PLACES_URL, STATES_URL}:
            raise RegistryError("Unexpected Census endpoint")
        if self.calls:
            self.sleep(REQUEST_INTERVAL_SECONDS)
        self.calls += 1
        url = endpoint + "?" + parse.urlencode({"f": "json", **params})
        req = request.Request(url, headers={
            "User-Agent": "STR-Compass-ResearchRegistry/1.0 (academic Census data use)",
            "Accept-Encoding": "identity",
        })
        try:
            with self.opener(req, timeout=20) as response:
                if getattr(response, "status", 200) != 200:
                    raise RegistryError(f"Census returned HTTP {response.status}")
                body = response.read(MAX_RESPONSE_BYTES + 1)
        except (error.HTTPError, error.URLError, TimeoutError, OSError) as exc:
            raise RegistryError(f"Census request failed: {exc}") from exc
        if len(body) > MAX_RESPONSE_BYTES:
            raise RegistryError("Census response exceeded safe size limit")
        try:
            result = json.loads(body)
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise RegistryError("Census response was not valid JSON") from exc
        if not isinstance(result, dict) or "error" in result:
            raise RegistryError(f"Census API error: {result.get('error') if isinstance(result, dict) else result}")
        return result


def _attributes(feature: dict) -> dict:
    if not isinstance(feature, dict) or not isinstance(feature.get("attributes"), dict):
        raise RegistryError("Census feature is missing attributes")
    return feature["attributes"]


def fetch_incorporated_places(client: CensusClient) -> tuple[list[dict], dict[str, str]]:
    """Get all fixed-vintage incorporated places and matching state abbreviations."""
    states = client.query(STATES_URL, where="1=1", outFields="STATE,STUSAB",
                          returnGeometry="false")
    features = states.get("features")
    if not isinstance(features, list) or not features:
        raise RegistryError("Census state lookup returned no features")
    state_map = {}
    for feature in features:
        attrs = _attributes(feature)
        code, abbreviation = attrs.get("STATE"), attrs.get("STUSAB")
        if not (isinstance(code, str) and re.fullmatch(r"\d{2}", code)
                and isinstance(abbreviation, str) and re.fullmatch(r"[A-Z]{2}", abbreviation)):
            raise RegistryError("Census state lookup has invalid FIPS or abbreviation")
        if code in state_map and state_map[code] != abbreviation:
            raise RegistryError("Conflicting Census state abbreviations")
        state_map[code] = abbreviation

    count_data = client.query(PLACES_URL, where="1=1", returnCountOnly="true")
    count = count_data.get("count")
    if type(count) is not int or count <= 0:
        raise RegistryError("Census place count was missing or invalid")
    places = []
    while len(places) < count:
        page = client.query(PLACES_URL, where="1=1",
                            outFields="STATE,PLACE,BASENAME,NAME,LSADC",
                            returnGeometry="false", orderByFields="STATE,PLACE",
                            resultOffset=len(places), resultRecordCount=PAGE_SIZE)
        features = page.get("features")
        if not isinstance(features, list) or not features:
            raise RegistryError("Census place pagination ended before the reported count")
        places.extend(_attributes(feature) for feature in features)
        if len(places) > count:
            raise RegistryError("Census returned more places than its count")
    return places, state_map


def place_row(attributes: dict, state_map: dict[str, str]) -> dict[str, str]:
    """Convert a Census feature to a conservative, unresearched registry row."""
    state_fips, place_fips = attributes.get("STATE"), attributes.get("PLACE")
    base_name, full_name = attributes.get("BASENAME"), attributes.get("NAME")
    if not (isinstance(state_fips, str) and re.fullmatch(r"\d{2}", state_fips)
            and isinstance(place_fips, str) and re.fullmatch(r"\d{5}", place_fips)
            and isinstance(base_name, str) and base_name.strip()
            and isinstance(full_name, str) and full_name.strip()
            and state_fips in state_map):
        raise RegistryError("Census place is missing a valid name or FIPS code")
    name = base_name.strip()
    suffix = full_name.removeprefix(name).strip().lower() if full_name.startswith(name) else ""
    return dict(zip(FIELDS, (f"us-{state_fips}{place_fips}", name,
                             state_map[state_fips], state_fips, place_fips,
                             suffix or "incorporated_place", "", "", "unsupported",
                             "not_started", "", "",
                             "Census incorporated-place geography only; STR rules not researched."), strict=True))


def validate_row(row: dict[str, str]) -> None:
    """Require stable identity and enumerated research/coverage states."""
    if set(row) != set(FIELDS):
        raise RegistryError("Registry columns do not match the documented schema")
    if any(not isinstance(row[field], str) for field in FIELDS):
        raise RegistryError("Registry row has a missing or non-text cell")
    if not (re.fullmatch(r"\d{2}", row["state_fips"])
            and re.fullmatch(r"\d{5}", row["place_fips"])
            and row["municipality_id"] == f"us-{row['state_fips']}{row['place_fips']}"):
        raise RegistryError("Registry has an invalid or mismatched FIPS identifier")
    if not re.fullmatch(r"[A-Z]{2}", row["state"]):
        raise RegistryError("Registry state must be a two-letter abbreviation")
    if not row["name"].strip() or not row["municipality_type"].strip():
        raise RegistryError("Registry place name and type are required")
    if row["coverage_tier"] not in COVERAGE_TIERS or row["research_status"] not in RESEARCH_STATUSES:
        raise RegistryError("Registry has an unknown coverage tier or research status")
    if row["population"] and (not row["population"].isdigit() or int(row["population"]) < 0):
        raise RegistryError("Population must be blank or a nonnegative integer")
    if row["official_website"] and not row["official_website"].startswith("https://"):
        raise RegistryError("Official website must be an HTTPS URL or blank")
    if row["last_reviewed"]:
        try:
            if date.fromisoformat(row["last_reviewed"]).isoformat() != row["last_reviewed"]:
                raise ValueError
        except ValueError as exc:
            raise RegistryError("Last reviewed must be an ISO date or blank") from exc


def read_registry(path: Path = REGISTRY_PATH) -> list[dict[str, str]]:
    """Read and validate one registry CSV; reject duplicate identifiers."""
    try:
        with path.open(newline="", encoding="utf-8") as source:
            reader = csv.DictReader(source)
            if tuple(reader.fieldnames or ()) != FIELDS:
                raise RegistryError("Registry CSV header does not match the documented schema")
            rows = list(reader)
    except OSError as exc:
        raise RegistryError(f"Cannot read registry {path}: {exc}") from exc
    ids = set()
    for row in rows:
        validate_row(row)
        if row["municipality_id"] in ids:
            raise RegistryError("Registry contains duplicate municipality IDs")
        ids.add(row["municipality_id"])
    return rows


def merge_rows(existing: list[dict[str, str]], places: list[dict],
               state_map: dict[str, str]) -> list[dict[str, str]]:
    """Refresh Census geography while preserving human research annotations."""
    merged = {row["municipality_id"]: row.copy() for row in existing}
    seen = set()
    for attributes in places:
        census_row = place_row(attributes, state_map)
        identity = census_row["municipality_id"]
        if identity in seen:
            raise RegistryError(f"Duplicate Census place identifier: {identity}")
        seen.add(identity)
        old = merged.get(identity)
        if old:
            census_row.update({key: old[key] for key in (
                "population", "official_website", "coverage_tier", "research_status",
                "profile_slug", "last_reviewed", "notes")})
            if old["profile_slug"]:
                census_row["name"] = old["name"]
        merged[identity] = census_row
    return sorted(merged.values(), key=lambda row: (row["state"], row["name"].casefold(),
                                                   row["municipality_id"]))


def write_registry(path: Path, rows: list[dict[str, str]]) -> bool:
    """Write valid CSV only when its contents differ; return whether it changed."""
    ids = set()
    for row in rows:
        validate_row(row)
        if row["municipality_id"] in ids:
            raise RegistryError("Cannot write duplicate municipality IDs")
        ids.add(row["municipality_id"])
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    content = buffer.getvalue()
    temporary = None
    try:
        if path.exists() and path.read_text(encoding="utf-8") == content:
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, prefix=".registry-", delete=False) as output:
            temporary = Path(output.name)
            output.write(content)
        os.replace(temporary, path)
        return True
    except OSError as exc:
        raise RegistryError(f"Cannot write registry {path}: {exc}") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def build_registry(path: Path = REGISTRY_PATH, client: CensusClient | None = None) -> tuple[int, bool]:
    """Fetch the full Census layer, merge rows, then update the CSV once."""
    existing = read_registry(path) if path.exists() else []
    places, state_map = fetch_incorporated_places(client or CensusClient())
    rows = merge_rows(existing, places, state_map)
    return len(rows), write_registry(path, rows)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point; offline mode validates the local CSV without network."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="validate existing registry only; no network or writes")
    parser.add_argument("--output", type=Path, default=REGISTRY_PATH, help="registry CSV path")
    args = parser.parse_args(argv)
    try:
        if args.offline:
            print(f"Offline: {len(read_registry(args.output))} registry rows; no network or file changes.")
        else:
            count, changed = build_registry(args.output)
            print(f"Census ACS 2025 incorporated places: {count} registry rows; "
                  f"{'updated' if changed else 'unchanged'}: {args.output}")
    except RegistryError as exc:
        parser.exit(2, f"Registry build failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
