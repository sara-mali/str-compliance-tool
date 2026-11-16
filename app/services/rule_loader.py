"""Load local, strictly validated profiles; never use user input as a file path."""

from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from app.services.city_registry import OFFICIAL_HOSTS
from app.services.questionnaire import FIELD_MAP, is_known_fact
from app.services.states import STATE_NAMES

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "municipalities"
# Source logs ship with the app: every real rule must cite an entry here (see _validate_source_entry).
SOURCE_DIR = Path(__file__).resolve().parents[2] / "docs" / "sources"
CATEGORIES = {"eligibility", "manual_review", "checklist"}
OPERATORS = {"equals", "not_equals", "in", "not_in", "lt", "lte", "gte", "always"}


class ProfileError(ValueError):
    """A profile cannot be safely interpreted; callers must fail closed."""


def _require(condition, message):
    if not condition:
        raise ProfileError(message)


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _valid_date(value):
    """An exact ISO date that is not in the future (a verification cannot happen tomorrow)."""
    try:
        parsed = date.fromisoformat(value) if isinstance(value, str) else None
        return parsed is not None and parsed.isoformat() == value and parsed <= date.today()
    except ValueError:
        return False


def _validate_condition(condition):
    _require(isinstance(condition, dict), "Condition must be an object.")
    operator = condition.get("operator")
    _require(operator in OPERATORS, "Unknown rule operator.")
    if operator == "always":
        _require(set(condition) == {"operator"}, "Always has no field or value.")
        return
    _require(set(condition) == {"field", "operator", "value"}, "Condition keys are invalid.")
    field = FIELD_MAP.get(condition["field"])
    _require(field is not None, "Unknown questionnaire field.")
    value = condition["value"]
    if operator in {"in", "not_in"}:
        _require(isinstance(value, list) and bool(value), "Membership needs a nonempty list.")
        values = value
    else:
        values = [value]
    # Comparison values must be legal answers for the field, so a typo cannot silently never match.
    for item in values:
        _require(is_known_fact(field.name, item), f"Invalid comparison value for {field.name}.")
    if operator in {"lt", "lte", "gte"}:
        _require(field.kind == "integer", "Numeric operator requires an integer field.")


def validate_profile(profile):
    """Validate local schema and provenance; expose all invalid data as ProfileError."""
    try:
        return _validate_profile(profile)
    except (ValueError, TypeError, KeyError, AttributeError, OSError) as exc:
        raise ProfileError(f"Invalid rule profile: {exc}") from exc


def _validate_profile(profile):
    _require(isinstance(profile, dict), "Profile must be an object.")
    keys = {"schema_version", "id", "name", "state", "aliases", "kind", "verified", "last_verified",
            "scope", "required_fields", "rules"}
    _require(keys <= set(profile) <= keys | {"summary"}, "Missing or unexpected profile keys.")
    _require(type(profile["schema_version"]) is int and profile["schema_version"] == 1, "Unsupported schema version.")
    _require(_nonempty(profile["id"]) and re.fullmatch(r"[a-z][a-z0-9_]*", profile["id"]), "Invalid profile ID.")
    for key in ("name", "state", "scope"):
        _require(_nonempty(profile[key]), f"Missing {key}.")
    _require(re.fullmatch(r"[A-Z]{2}|DEMO", profile["state"]), "State must be an abbreviation or DEMO.")
    _require(profile["kind"] in {"verified_municipality", "example"}, "Unknown profile kind.")
    _require(type(profile["verified"]) is bool, "Verified must be boolean.")
    _require(_valid_date(profile["last_verified"]), "Invalid profile verification date.")
    if profile["kind"] == "example":
        _require(profile["id"] == "example_city" and profile["state"] == "DEMO" and not profile["verified"],
                 "Only explicitly selected fictional Example City can be an example.")
    _require(isinstance(profile["aliases"], list) and all(_nonempty(a) for a in profile["aliases"]), "Invalid aliases.")
    required = profile["required_fields"]
    _require(isinstance(required, list) and all(isinstance(f, str) and f in FIELD_MAP for f in required),
             "Invalid required fields.")
    _require(len(required) == len(set(required)), "Duplicate required fields.")
    _require(isinstance(profile["rules"], list) and bool(profile["rules"]), "Profile has no rules.")
    ids = set()
    for rule in profile["rules"]:
        _validate_rule(rule, profile)
        _require(rule["id"] not in ids, "Duplicate rule ID.")
        ids.add(rule["id"])
    _require(any(r["category"] == "eligibility" for r in profile["rules"]), "An assessment profile needs eligibility rules.")
    summaries = profile.get("summary", [])
    _require(isinstance(summaries, list), "Summary must be a list.")
    eligibility_ids = {r["id"] for r in profile["rules"] if r["category"] == "eligibility"}
    for item in summaries:
        _require(isinstance(item, dict) and set(item) == {"text", "rule_ids"}, "Invalid summary keys.")
        _require(_nonempty(item["text"]), "Summary text is required.")
        refs = item["rule_ids"]
        _require(isinstance(refs, list) and bool(refs)
                 and all(isinstance(ref, str) and ref in eligibility_ids for ref in refs),
                 "Summary must cite existing eligibility rule IDs.")
        _require(len(refs) == len(set(refs)), "Duplicate summary citations.")
    return profile


def _validate_rule(rule, profile):
    keys = {"id", "category", "message", "source_url", "source_title", "source_entry", "last_verified"}
    _require(isinstance(rule, dict) and keys <= set(rule) <= keys | {"condition", "when"}, "Invalid rule keys.")
    for key in keys - {"category", "last_verified"}:
        _require(_nonempty(rule[key]), f"Missing rule {key}.")
    _require(re.fullmatch(r"[a-z][a-z0-9_]*", rule["id"]), "Invalid rule ID.")
    _require(rule["category"] in CATEGORIES, "Unknown rule category.")
    _require(_valid_date(rule["last_verified"]), "Invalid rule verification date.")
    _require(rule["last_verified"] == profile["last_verified"], "Verification dates must match within a profile.")
    url = urlsplit(rule["source_url"])
    if profile["kind"] == "example":
        _require(rule["source_url"] == f"/example-rules#{rule['id']}", "Example citations must match fictional rule anchors.")
    else:
        # Real rules must cite a reviewed government host (city_registry.OFFICIAL_HOSTS) over plain HTTPS.
        _require(url.scheme == "https" and url.hostname in OFFICIAL_HOSTS and not url.username
                 and not url.password and url.port in {None, 443},
                 "Real rules require an approved official HTTPS source.")
        _require(re.fullmatch(r"docs/sources/[a-z-]+\.md#[a-z]+-\d{2}", rule["source_entry"]),
                 "Missing specific research entry.")
        _validate_source_entry(rule)
    if "condition" in rule:
        _validate_condition(rule["condition"])
        if rule["condition"]["operator"] == "always":
            _require(rule["category"] == "manual_review", "Always is only allowed for manual review.")
    else:
        _require(rule["category"] == "checklist", "Eligibility/review rules require a condition.")
    when = rule.get("when", [])
    _require(isinstance(when, list), "When must be a list of conditions.")
    for condition in when:
        _validate_condition(condition)


def _validate_source_entry(rule):
    """The cited log entry must exist, contain the exact URL, and record the same access date.

    This checks provenance consistency only; whether the rule correctly paraphrases the
    law is a human review question.
    """
    filename, anchor = rule["source_entry"].removeprefix("docs/sources/").split("#")
    content = (SOURCE_DIR / filename).read_text(encoding="utf-8")
    entry = next((part for part in re.split(r"^### ", content, flags=re.M)[1:]
                  if part.startswith(anchor.upper() + " — ")), None)
    _require(entry is not None, "Source-log entry does not exist.")
    entry = entry.split("\n## ")[0]
    _require(rule["source_url"] in entry, "Rule URL is not in the cited research entry.")
    _require(f"**Accessed:** {rule['last_verified']}" in entry, "Source-log date does not match rule date.")


def load_profiles(directory=DATA_DIR):
    """Read one JSON per profile; reject malformed catalogs and ambiguous aliases."""
    profiles, identities = [], set()
    try:
        paths = sorted(Path(directory).glob("*.json"))
        _require(bool(paths), "No rule data is available.")
        for path in paths:
            profile = validate_profile(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_keys))
            _require(path.stem == profile["id"], "Profile ID and filename must match.")
            # Two profiles answering to the same name in the same state would be ambiguous: fail closed.
            for alias in {normalize_name(a) for a in [profile["name"], *profile["aliases"]]}:
                identity = (normalize_state(profile["state"]), alias)
                _require(identity not in identities, "Ambiguous municipality alias.")
                identities.add(identity)
            profiles.append(profile)
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, KeyError) as exc:
        raise ProfileError("Rule data could not be read safely.") from exc
    return profiles


def _unique_keys(pairs):
    """json object_pairs_hook: reject duplicate keys instead of silently keeping the last one."""
    obj = {}
    for key, value in pairs:
        _require(key not in obj, f"Duplicate JSON key: {key}.")
        obj[key] = value
    return obj


def normalize_name(value):
    """Normalize exact names without fuzzy matching or interpreting addresses."""
    return " ".join((value or "").casefold().replace("-", " ").split())


def normalize_state(value):
    """Accept all US state names as well as abbreviations; never infer a state."""
    text = normalize_name(value)
    return STATE_NAMES.get(text, text.upper())


def find_profile(profiles, municipality, state):
    """Resolve an exact city/state pair; unverified real data is never supported."""
    city, region = normalize_name(municipality), normalize_state(state)
    for profile in profiles:
        supported = profile["verified"] or profile["kind"] == "example"
        names = {normalize_name(n) for n in [profile["name"], *profile["aliases"]]}
        if supported and region == profile["state"] and city in names:
            return profile
    return None
