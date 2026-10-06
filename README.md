# STR Compass

A Flask prototype for preliminary short-term-rental eligibility and compliance information. Assessments use deterministic, source-backed JSON rules. **This is not legal advice or legal approval.**

## Setup, run, and test

Python 3.10 or newer. The only direct dependencies are Flask and pytest.

```bash
cd /Users/saramalinak/str-compliance
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m flask --app app run --port 5000
```

Open http://127.0.0.1:5000. Stop with Ctrl-C. In another terminal, from the repository:

```bash
.venv/bin/python -m pytest -q
.venv/bin/python scripts/check_sources.py
.venv/bin/python scripts/build_municipality_registry.py --offline
.venv/bin/python scripts/build_municipality_registry.py
.venv/bin/python scripts/create_research_batch.py --dry-run
.venv/bin/python scripts/create_research_batch.py
.venv/bin/python scripts/create_research_batch.py --mode alphabetical --limit 10 --dry-run
.venv/bin/python scripts/create_city_research_template.py --id us-2507000 --output-dir /tmp/str-research-sample
```

The Flask app needs no API keys, external services, database, or secret configuration. The optional source monitor requests cited public official pages; the online registry builder requests public Census TIGERweb data. Neither needs a key. `.env` and `.venv` are ignored. If secrets are introduced later, use environment variables, never committed values. The built-in Flask server is for local development.

## Supported flow

Enter any municipality and state; suggestions show the available profiles. Complete the questionnaire, using unknown or blank answers where appropriate. Results show the overall status, every modeled rule, applicable checklist, unresolved facts, direct sources, and verification date. Edit answers or start again. The flow works without JavaScript; JS only reveals relevant city questions.

Select **Example City / DEMO** to exercise every outcome using [explicitly fictional test data](docs/example-city.md). Real-city profiles exist for New York City, San Francisco, and Boston. Unknown municipalities never use example or neighboring-city rules.

## Current Scope and Limitations

- The NYC profile was last verified September 28, 2026; Boston and San Francisco were last verified September 29, 2026. The [source monitor](docs/source-monitoring/README.md) flags possible official-page changes for human review; it never updates rules or verification dates automatically.
- Real-city profiles can return `likely_ineligible` for confirmed applicable hard failures; otherwise they require `manual_review_needed`. Property-specific review conditions deliberately prevent favorable real-city assessments in this phase.
- Missing facts remain unknown. A known hard disqualifier outranks unrelated unknowns; unknown applicability does not justify applying a rule outside its established scope.
- Ordinary residential stays are assessed below 30 days for NYC/SF and below 28 for Boston. Special accommodations and longer stays receive review, not presumed eligibility or tax exemption.
- There is no address, zoning, property-record, permit, insurance, or tax verification. No tax calculator, fee schedule, or inferred bedroom capacity is provided.
- The app does not save submissions, collect identity documents, or use accounts/cookies. Assessment pages send `Cache-Control: no-store`; results and edit forms necessarily contain the user's answers in the browser. Avoid entering personal information in free-text fields.
- The fictional city demonstrates `likely_eligible` and `eligible_pending_requirements`; neither means permission to operate.
- All source logs ship with the app because the loader validates each real rule's source entry locally. A malformed catalog fails closed to manual review.

## Organization

```text
app/routes/              Flask blueprints and rendering only
app/services/            questionnaire definitions, validation, loader, engine, orchestration
app/data/municipalities/ one JSON profile per municipality plus fictional Example City
app/templates/           Jinja landing, questionnaire, results, fictional source page
app/static/              existing CSS design with assessment additions; minimal JS
tests/                   engine, loader, validation, route and municipality regressions
docs/sources/            official research logs and uncertainty notes
docs/source-monitoring/  tracked metadata baseline and monitoring instructions
scripts/                 source monitor and municipality research-workflow tools
data/                    municipality registry, intentional priorities, and research queue
notes/                   existing project notes
```

See the [rule schema and status precedence](docs/rule-schema.md), [architecture](docs/architecture.md), [research report](docs/sources/README.md), and [municipality expansion workflow](docs/municipality-expansion.md). The implementation uses an application factory, blueprints, and structured `RuleResult` / `Assessment` dataclasses. No LLM is used for eligibility decisions.
