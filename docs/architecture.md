# Application architecture

STR Compass is a small server-rendered Flask app. `create_app()` in [`app/__init__.py`](../app/__init__.py) registers two blueprints (`main`, `assessment`), sets `Cache-Control: no-store` on every response, and reads two optional settings from the environment (`SECRET_KEY`, `MAPBOX_ACCESS_TOKEN`). There is no database, session or background job.

## Module map

| Module | Responsibility |
| --- | --- |
| `routes/main.py` | Landing page (city list built from loaded profiles), `/health`, fictional `/example-rules`. |
| `routes/assessment.py` | `/check` (questionnaire), `/results`, `/locate` (Census lookup), `/suggest` (type-ahead JSON), plus `/demo/*` twins. Parsing and rendering only. |
| `services/field_types.py` | The immutable `Field` dataclass for every question. |
| `services/questionnaire.py` | Shared questions, the global `FIELDS`/`FIELD_MAP`, sections, and which questions a profile uses. |
| `services/city_registry.py` | Per-city extensions: extra questions, `show_if` display conditions, approved source hosts, contradiction checks. |
| `services/validation.py` | Turns form strings into typed facts. Blank or invalid becomes `None`, never `False` or `0`. |
| `services/rule_loader.py` | Loads and strictly validates JSON profiles, including provenance checks against `docs/sources/`; exact city/state matching. |
| `services/assessment.py` | Orchestration: resolve the city, filter answers, drop non-applicable answers, run checks and the engine. |
| `services/rule_engine.py` | Deterministic three-valued evaluation and status precedence; `STATUS_TEXT` is the single source of verdict wording. |
| `services/result_presentation.py` | Checklist titles and grouping, decisive findings, de-duplicated evidence list. |
| `services/geocode.py` | Census one-line-address lookup for "Find my city". |
| `services/address_suggest.py` | Type-ahead suggestions: Mapbox v6 when a token is set, Photon otherwise. |
| `services/states.py` | State names and abbreviations (all 50, DC variants, territories). |

## Request flow: POST `/results`

1. **Normalize.** `validation.normalize_answers` parses every known field. Invalid values become `None` with a visible issue.
2. **Resolve the city.** `rule_loader.find_profile` matches the exact normalized name or alias *and* state. Unverified real profiles are never matched, so they return "Not yet supported".
3. **Filter.** `assessment.assess_submission` keeps shared answers and the selected city's own answers. It then removes answers to conditional questions whose `show_if` condition is unmet (`city_registry.hidden_fields`), so stale or forged inputs cannot affect the result and behavior is identical with or without JavaScript.
4. **Check.** The city's contradiction checks (`answer_issues`) add review items. Answers are reported, never "corrected".
5. **Evaluate.** `rule_engine.evaluate` visits every rule and returns all `RuleResult`s plus one status, with precedence *hard failure → blocking unknowns or triggered review → pending checklist → likely eligible*. Standing (`"always"`) reviews are displayed but do not change the status.
6. **Present.** `result_presentation` groups checklist items into before listing, while hosting and ongoing, and builds the evidence index. `results.html` shows the full legal wording and the source of every rule.

## Conditional questions

`CityConfig.show_if` maps a question to the answers it depends on, for example `("dc_vacation_nights", (("dc_host_on_premises", (False,)),))`. Three layers use the same data:

- **Form** (`questionnaire.js`): the datalist entry for each city carries the conditions as JSON. The script hides and disables non-applicable questions and moves each dependent question directly after the question it depends on.
- **Server** (`assessment.py`): answers to hidden questions are discarded before evaluation.
- **Tests** (`test_city_registry.py`): any rule that reads a conditional answer must require the same condition in its own `when` clause, so a rule can never depend on a question the user was not shown.

## Location services

Both services have one job: suggest a **city and state**. Neither verifies jurisdiction, zoning or eligibility.

- **POST `/locate`** sends the typed address to the Census Geocoder and accepts exactly one well-formed match.
- **POST `/suggest`** relays 4–200 typed characters to Mapbox Geocoding v6 (US street addresses only, when `MAPBOX_ACCESS_TOKEN` is set) or to Photon. If Mapbox fails, the server falls back to Photon. Picking a suggestion posts only city and state to `/check` with `located=yes`, and a supported city opens at step 2.
- Shared safeguards: fixed HTTPS endpoints, no redirects, short timeouts, size-capped reads, and nothing logged or echoed (errors can contain the address or token).
- Tests and browser checks inject fake openers (`ADDRESS_SUGGEST_OPENER`, mocked `build_opener`), so they never touch the network.

## Design decisions

- **Rules as validated data, not code.** Adding a city means a JSON profile plus a registry entry. The loader rejects unknown fields, operators and duplicate keys, and any rule without a matching source-log entry.
- **Three-valued logic.** Missing facts can only produce "review needed". A rule cannot fail when its own applicability is unknown, which prevents false denials for stays that might be out of scope.
- **Fail closed.** One malformed profile disables all assessments (everything becomes "review needed") instead of silently dropping a city.
- **Progressive enhancement.** Every feature works without JavaScript: four stacked sections, an "Update city questions" button and the plain Find my city form. JavaScript adds steps, conditional display and type-ahead.
- **Isolated demo.** Example City is reachable only at `/demo/check` and `/demo/results`. Real routes reject it, and demo routes reject real cities.
- **Light-only UI.** Theme tokens live in one `:root` block, and pytest checks their WCAG AA contrast.
