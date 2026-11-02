# STR Compass

A Flask prototype for preliminary short-term-rental eligibility and compliance information. Assessments use deterministic, source-backed JSON rules. **This is not legal advice or legal approval.**

## Setup, run, and test

Python 3.10 or newer. Direct dependencies are Flask, Gunicorn, and pytest.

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

Local development needs no API keys, external services, or database. Production requires a `SECRET_KEY` environment variable. The optional source monitor requests cited public official pages; the online registry builder requests public Census TIGERweb data. Neither needs a key. `.env` and `.venv` are ignored. The built-in Flask server is for local development.

## Deploying to Render

Create a **Web Service** from this GitHub repository in the [Render dashboard](https://render.com/docs/deploy-flask). Select **Python 3**, the repository root, and the **Free** instance type. Enter these settings directly in the dashboard; this repository does not need a `render.yaml`:

| Setting | Value |
| --- | --- |
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn --bind 0.0.0.0:${PORT:-10000} wsgi:app` |
| Health check path | `/health` |
| Required environment variable | `SECRET_KEY` — a long random value set privately in Render |

`PORT` is supplied by Render and defaults to 10000; the start command binds to it on all interfaces. The production WSGI entry point refuses to start without `SECRET_KEY`, and debug mode is disabled. Generate the key privately and enter it under the service's [environment variables](https://render.com/docs/configure-environment-variables); do not put it in Git, a build/start command, or a public URL. No database, API key, or other environment variable is required. The web app reads its bundled rule profiles and source logs but does not run the source-monitoring script or write reports or baselines at runtime.

After the deployment finishes, open `https://<your-service>.onrender.com/health` and expect `ok`, then check `/`, `/check`, and one **Example City / DEMO** assessment. Check that an unsupported municipality stays unsupported and that the results retain their source links and legal-information disclaimer. Use fictional answers for a public demo. A [Free service spins down after 15 minutes without inbound traffic](https://render.com/docs/free), so the first request after idle may take about a minute; open it before class. Render's free-service filesystem is ephemeral, which is fine for this read-only app. Connecting the repository can enable deployment of future pushes, so review that dashboard setting before creating the service.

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

## Add a city

1. Research and review official sources in `docs/sources/<city>.md`. Each cited entry must have a heading such as `### ABC-01 — Title`, the exact URL and `**Accessed:** YYYY-MM-DD`. Keep research gaps explicit; a source log alone does not activate coverage.
2. Add `app/data/municipalities/<profile_id>.json` using the existing schema. Set exact city/state aliases, scope, verified date, required facts and sourced rules. Use `when` to limit applicability. Unknown facts stay unknown. Do not copy another city's legal thresholds.
3. If needed, add **one** `CityConfig` entry in `app/services/city_registry.py`: extra `Field` definitions (with `group` equal to the profile ID), independently reviewed exact official hostnames, and pure answer-consistency functions in `answer_checks`. No route, assessment-service, validation, or questionnaire branches are needed. Shared fields and existing reviewed hosts require no registry entry. Host entries are trusted reviewed code, never user-submitted or automatically learned from URLs. Every real rule still needs a matching local source-log entry and date.
4. Restart the app after configuration changes. Add regression tests for scope, boundaries, unknowns, contradictions, verdict precedence and provenance. Run `.venv/bin/python -m pytest -q`. The loader rejects invalid citations, duplicate aliases/IDs, malformed predicates and nonofficial sources. All 50 state names/abbreviations (plus DC and territories) normalize centrally.
5. Review any registry/research status update separately. A positive result means only that supplied answers meet modeled checks; standing property reviews remain and no status grants permission to operate.
