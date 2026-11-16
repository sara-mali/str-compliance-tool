# STR Compass

A Flask app that gives a **preliminary, source-cited check** of whether you could host a short-term rental (STR) at a property, and what you would still need to do. Every rule comes from official city, county or state sources and is evaluated deterministically, with no AI, database or accounts.

> **Not legal advice or legal approval.** A favorable result means only that the answers you gave meet the rules we model. Property-specific reviews always remain.

## What it does

1. **Find your city.** Start typing an address (type-ahead suggestions), use **Find my city** (U.S. Census Geocoder), or enter a city and state.
2. **Answer a short questionnaire.** Answer the shared questions plus the city's own; a city question appears only when it applies to you. Blank means "not sure"; there is no "I don't know" option.
3. **Get a verdict with evidence.** You see one of five statuses, the rule that decided it, a checklist of duties grouped by *before listing / while hosting / ongoing*, standing property reviews, and a link to the official source for every rule.

| Status | Meaning |
| --- | --- |
| Likely ineligible | A known answer fails an eligibility rule. |
| More information or review needed | A needed answer is blank, a review condition was triggered, or answers conflict. |
| Eligible pending requirements | Eligibility checks pass; duties (license, insurance, taxes…) remain. The best result a real city can give. |
| Likely eligible | Everything passes. Reachable only in the fictional demo, because real cities always have duties left. |
| Not yet supported | No verified profile exists for that city. We never borrow another city's rules. |

## Supported cities

| City | Short-term means | Key eligibility rules | Sources last verified |
| --- | --- | --- | --- |
| New York City, NY | < 30 nights | Permanent occupant, host present, private room only, ≤ 2 counted guests | 2026-09-28 |
| San Francisco, CA | < 30 nights | Primary residence, 275 resident nights, ≤ 90 unhosted nights, no ADUs | 2026-09-29 |
| Boston, MA | < 28 nights | Owner-operator, nine-month residency, category guest caps | 2026-09-29 |
| Princeton, NJ | < 30 nights | Principal residence (or second unit/ADU where you live), long-term lessees, transition permits | 2026-11-03 |
| Philadelphia, PA | < 30 nights (30 = review) | Primary resident (owner homestead or tenant domicile), ≤ 3 unrelated people | 2026-11-03 |
| Washington, DC | ≤ 30 nights | Homestead-eligible owner, 90-night cap when away, association permission | 2026-11-03 |
| Austin, TX | < 30 nights | Owner or lessee, ≤ 2 STRs per small site, 1,000-ft spacing | 2026-11-03 |

Each city has a research log in [`docs/sources/`](docs/sources/) and, for the four newest, rule-by-rule confidence notes in [`docs/audits/`](docs/audits/). Chicago was researched but **not** drafted: its current code and agency guidance could not be read (see [`docs/sources/chicago-il.md`](docs/sources/chicago-il.md)).

## Quick start

Requires Python 3.10+. No API keys, database or network access are needed for assessments.

```bash
git clone https://github.com/sara-mali/str-compliance-tool.git str-compliance
cd str-compliance
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m flask --app app run --port 5000     # http://127.0.0.1:5000
```

```bash
.venv/bin/python -m pytest -q          # 563 tests, ~15 s; all external HTTP is mocked
pip install ruff && ruff check .       # lint (dev tool, not a runtime dependency; config in pyproject.toml)
```

Optional browser checks (16 scenarios: every city with and without JavaScript, conditional questions, address suggestions and keyboard focus; `--screenshots` adds 6 layout checks at 375/768/1280 px):

```bash
.venv/bin/python -m pip install playwright && .venv/bin/python -m playwright install chromium
.venv/bin/python scripts/check_ui.py --screenshots /tmp/str-compass-ui
```

Try the fictional demo at `/demo/check`. It exercises every verdict, including "Likely eligible".

## How it works

```text
form POST ─▶ validation.normalize_answers   blanks/invalid → None (unknown), never False or 0
         ─▶ rule_loader.find_profile        exact city/state alias match; unverified → unsupported
         ─▶ assessment.assess_submission    keep only this city's questions; drop ones that don't apply
         ─▶ rule_engine.evaluate            three-valued rules → every RuleResult + one status
         ─▶ result_presentation             checklist grouping, evidence index → results.html
```

- **Rules are data.** Each city is one JSON profile in [`app/data/municipalities/`](app/data/municipalities/) with `eligibility`, `manual_review` and `checklist` rules, each with a `when` (applies-if) clause, a `condition`, and a citation. See [docs/rule-schema.md](docs/rule-schema.md).
- **Unknown is never "no".** A blank answer can lead to "review needed" but never to a denial, and a rule whose applicability is unknown cannot fail.
- **Provenance is enforced at load time.** Every real rule must cite an approved government host *and* an entry in its city's source log with the same URL and access date, or the whole catalog fails closed.
- **City-specific behavior lives in one place.** [`city_registry.py`](app/services/city_registry.py) holds each city's extra questions, conditional-display rules (`show_if`), approved source hosts and contradiction checks. Routes, validation and the engine have no city branches.

More detail: [docs/architecture.md](docs/architecture.md).

## Privacy and safety

- Nothing is stored: no database, accounts, cookies or sessions. Every response sends `Cache-Control: no-store`.
- Addresses are never logged or echoed back. They go server-side only to the Census Geocoder (Find my city) or the suggestion provider. Only the resulting city and state continue into the questionnaire.
- Outbound lookups use fixed HTTPS endpoints, short timeouts, size-capped reads and no redirects, and they fail quietly to manual entry.
- Real and fictional data are isolated. The real flow cannot assess Example City, and the demo cannot assess real cities.
- A malformed or unverifiable rule catalog makes every assessment "review needed", never a favorable result.

## Configuration

| Variable | Required | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | Production only | `wsgi.py` refuses to start without it. |
| `MAPBOX_ACCESS_TOKEN` | No | Real street-address autocomplete via Mapbox Geocoding v6. Without it, suggestions use the free Photon (OpenStreetMap) service. The token never reaches the browser. |

## Deploying to Render

Create a **Web Service** from this repository (Python 3, repository root, Free instance) with:

| Setting | Value |
| --- | --- |
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn --bind 0.0.0.0:${PORT:-10000} wsgi:app` |
| Health check path | `/health` |
| Environment | `SECRET_KEY` (required), `MAPBOX_ACCESS_TOKEN` (optional) |

After deploying, `/health` should return `ok`, and `/`, `/check` and `/demo/check` should load. Free services sleep after 15 idle minutes, so the first request can take about a minute.

## Project layout

```text
app/
  routes/                  Flask blueprints: request parsing and rendering only
  services/                questionnaire, validation, rule loader, rule engine, assessment,
                           city registry, geocoding, address suggestions, result presentation
  data/municipalities/     one JSON rule profile per city + the fictional Example City
  templates/, static/      Jinja pages, light-only CSS, progressive-enhancement JS
tests/                     563 pytest tests (engine, loader, routes, every city, privacy, a11y)
scripts/                   browser checks, source monitor, municipality research tools
docs/                      schema, architecture, per-city source logs and audit notes
data/                      Census municipality registry and research queue
```

## Adding a city

1. **Research** official sources into `docs/sources/<city>.md`. Each cited entry needs an anchor (`<a id="abc-01"></a>`), a heading (`### ABC-01 — Title`), the exact URL, and an `**Accessed:** YYYY-MM-DD` line.
2. **Write the profile** `app/data/municipalities/<id>.json` with `"verified": false`. Use `when` clauses to scope every rule, and model address-dependent requirements (zoning, districts, deed restrictions) as standing `manual_review` rules.
3. **Register** extra questions, approved source hosts, `show_if` conditions and any contradiction checks in one `CityConfig` entry in `city_registry.py`.
4. **Test** scope boundaries, hard failures, unknowns, hidden-answer discarding and provenance, testing against a verified temporary copy (see the `verified_copy` fixture in `tests/conftest.py`). `test_conditional_questions_are_only_used_where_they_are_shown` guards the `show_if` wiring.
5. **Review, then verify.** Flip `"verified": true` only after a person has checked the sources.

## Limitations

- The tool models the rules we researched. It does not check zoning, property records, permits, insurance policies or tax filings, and it calculates no fees or taxes.
- Address lookup suggests a city; a mailing city is not always the legal municipality (Princeton, for example, carries a standing boundary review).
- Laws change. The [source monitor](docs/source-monitoring/README.md) flags possible changes to cited pages for human review; it never edits rules. Open legal questions per city (for example, a pending DC bill) are listed in each city's audit notes.

## Documentation

- [Rule schema and status precedence](docs/rule-schema.md)
- [Architecture](docs/architecture.md)
- [Source logs](docs/sources/) and [audit notes](docs/audits/)
- [Municipality expansion workflow](docs/municipality-expansion.md)
- [Code review guide](docs/code-review-guide.md): where to start reading
- Historical: [phase 4 completion notes](docs/phase4-completion.md), [phase 2 research report](docs/sources/README.md)
