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

Local development needs no API keys or database. Optional address lookup uses the public U.S. Census Geocoder; manual city/state entry and all rule assessments work offline. Production requires a `SECRET_KEY` environment variable. The optional source monitor requests cited public official pages; the online registry builder requests public Census TIGERweb data. Neither needs a key. `.env` and `.venv` are ignored. The built-in Flask server is for local development.

## Deploying to Render

Create a **Web Service** from this GitHub repository in the [Render dashboard](https://render.com/docs/deploy-flask). Select **Python 3**, the repository root, and the **Free** instance type. Enter these settings directly in the dashboard; this repository does not need a `render.yaml`:

| Setting | Value |
| --- | --- |
| Build command | `pip install -r requirements.txt` |
| Start command | `gunicorn --bind 0.0.0.0:${PORT:-10000} wsgi:app` |
| Health check path | `/health` |
| Required environment variable | `SECRET_KEY` — a long random value set privately in Render |
| Optional environment variable | `MAPBOX_ACCESS_TOKEN` — enables real street-address autocomplete |

`PORT` is supplied by Render and defaults to 10000; the start command binds to it on all interfaces. The production WSGI entry point refuses to start without `SECRET_KEY`, and debug mode is disabled. Generate the key privately and enter it under the service's [environment variables](https://render.com/docs/configure-environment-variables); do not put it in Git, a build/start command, or a public URL. No database, API key, or other environment variable is required. The web app reads its bundled rule profiles and source logs but does not run the source-monitoring script or write reports or baselines at runtime.

After the deployment finishes, open `https://<your-service>.onrender.com/health` and expect `ok`, then check `/`, `/check`, and one explicitly fictional assessment at `/demo/check`. Check that an unsupported municipality stays unsupported and that the results retain their source links and legal-information disclaimer. Use fictional answers for a public demo. A [Free service spins down after 15 minutes without inbound traffic](https://render.com/docs/free), so the first request after idle may take about a minute; open it before class. Render's free-service filesystem is ephemeral, which is fine for this read-only app. Connecting the repository can enable deployment of future pushes, so review that dashboard setting before creating the service.

## Supported flow

Enter an optional address on the landing page, or use manual city/state entry. Address lookup runs only on POST `/locate` and returns city/state for you to confirm. It uses the [Census onelineaddress API](https://geocoding.geo.census.gov/geocoder/Geocoding_Services_API.html), a four-second timeout, bounded response reads, no redirects, and exact profile aliases for boroughs/neighborhoods. Failed or ambiguous matches fall back to manual entry. With JavaScript, typing four or more characters shows up to five address suggestions from [Photon](https://photon.komoot.io) (OpenStreetMap data), relayed through POST `/suggest` with a three-second timeout, bounded reads and no redirects; the browser never contacts Photon. Picking a suggestion fills city/state and, for a supported city, skips to **The property**; only city/state are sent onward. **For real street-address autocomplete, set `MAPBOX_ACCESS_TOKEN`** (a Mapbox public token; locally `export MAPBOX_ACCESS_TOKEN=pk...` before starting Flask, and on Render as a private environment variable). The server then uses [Mapbox Geocoding v6](https://docs.mapbox.com/api/search/geocoding/) with `types=address`, `country=us` and prefix autocomplete; results are temporary and never stored, and the token never reaches the browser. Mapbox bills per request (one per debounced keystroke burst). Without a token, or if Mapbox fails, it falls back to Photon, a free, best-effort OpenStreetMap service with patchier US house numbers; if that is also unavailable, suggestions simply do not appear and **Find my city** still works. Census mailing-city data is a jurisdiction suggestion, not a property-boundary or legal-use determination.

The four questionnaire sections are **Where / The property / How you'll rent / Your status**. Without JavaScript, all four are stacked; use **Update city questions** after changing city/state. JavaScript adds Back/Continue navigation and **Skip to all questions**. City-specific questions are disabled when hidden, and conditional questions appear only when they apply (for example, lease questions only for renters); answers to questions that do not apply are discarded on the server too. There is no “I don't know” option: blank and invalid answers remain unknown. Results show the verdict and disclaimer, cited hosting summary, grouped actions, failed/triggered conditions, standing reviews, and collapsed evidence and answers. Edit answers uses a POST round trip without sessions; the address is never included.

Real profiles exist for New York City, San Francisco, Boston, Princeton (NJ), Philadelphia (PA), Washington (DC) and Austin (TX). Princeton and Philadelphia were verified on November 3, 2026; their open follow-up items are in `docs/audits/`. Washington, DC and Austin, TX were reviewed and verified on November 4, 2026. Chicago is not drafted: its current code and agency guidance were unreadable on November 3, 2026 (see `docs/sources/chicago-il.md`). Unknown municipalities never borrow another city's rules. **Example City is isolated at `/demo/check` and `/demo/results`**, linked only from the explicitly fictional `/example-rules` page. The real `/check` and `/results` flow cannot assess it, even if someone manually types Example City / DEMO. The demo routes likewise do not assess real cities.

## Current Scope and Limitations

- The NYC profile was last verified September 28, 2026; Boston and San Francisco were last verified September 29, 2026. The [source monitor](docs/source-monitoring/README.md) flags possible official-page changes for human review; it never updates rules or verification dates automatically.
- Verdict precedence is hard eligibility failure → blocking unknowns or triggered review → pending checklist duties → likely eligible. Standing `always` reviews remain visible separately and do not force manual review. The current real profiles have checklist duties without completion inputs, so their best reachable verdict is **Eligible pending requirements**. Temporary checkmarks do not change this verdict or prove compliance.
- Missing facts remain unknown. A known hard disqualifier outranks unrelated unknowns; unknown applicability does not justify applying a rule outside its established scope.
- Ordinary residential stays are assessed below 30 days for NYC/SF and below 28 for Boston. Special accommodations and longer stays receive review, not presumed eligibility or tax exemption.
- Address lookup only suggests a city/state; it does not verify jurisdiction boundaries, zoning, property records, permits, insurance, or tax compliance. No tax calculator, fee schedule, or inferred bedroom capacity is provided.
- The app does not save or log addresses/answers, collect identity documents, or use accounts/cookies. An address is sent from the server to Census for the optional lookup only; third-party processing is outside this app. Do not enable request-body or outbound-URL logging in deployment. Assessment pages send `Cache-Control: no-store`; results and edit forms necessarily contain the user's answers in the browser. Avoid entering personal information in free-text fields.
- The isolated fictional city demonstrates all engine paths, including `likely_eligible`. Neither positive status means permission to operate. Historical source logs and verification audits retain their original product-policy recommendations; this README and the current schema document the new standing-review distinction.
- All source logs ship with the app because the loader validates each real rule's source entry locally. A malformed catalog fails closed to manual review.

## Organization

```text
app/routes/              Flask blueprints and rendering only
app/services/            questionnaire definitions, validation, loader, engine, orchestration
app/data/municipalities/ one JSON profile per municipality plus fictional Example City
app/templates/           Jinja landing, questionnaire, results, fictional source page
app/static/              token-based light-only CSS; progressive questionnaire, address-suggestion and evidence-link JS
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
3. If needed, add **one** `CityConfig` entry in `app/services/city_registry.py`: extra `Field` definitions (with `group` equal to the profile ID and optional `section="property"`, `"rental"` or `"status"`), independently reviewed exact official hostnames, and pure answer-consistency functions in `answer_checks`. Use `context_fields` for shared inputs needed by those checks but not by a rule predicate. No route, assessment-service, validation, or questionnaire branches are needed. Shared fields and existing reviewed hosts require no registry entry. Host entries are trusted reviewed code, never user-submitted or automatically learned from URLs. Every real rule still needs a matching local source-log entry and date.
4. Restart the app after configuration changes. Add regression tests for scope, boundaries, unknowns, contradictions, verdict precedence and provenance. Run `.venv/bin/python -m pytest -q`. The loader rejects invalid citations, duplicate aliases/IDs, malformed predicates and nonofficial sources. All 50 state names/abbreviations (plus DC and territories) normalize centrally.
5. Review any registry/research status update separately. A positive result means only that supplied answers meet modeled checks; standing property reviews remain and no status grants permission to operate.

## Optional browser checks

The pytest suite mocks all external HTTP; no Census requests occur in tests. Browser checks are a separate optional development tool, not a runtime dependency:

```bash
.venv/bin/python -m pip install playwright
.venv/bin/python -m playwright install chromium
.venv/bin/python scripts/check_ui.py --screenshots /tmp/str-compass-ui
```

The browser script intercepts every request with Flask test-client responses. It tests all seven cities with and without JavaScript, city switching, unknown answers, temporary checkmarks, edit round trips, keyboard focus, labels, and 375/768/1280px layouts, including with the operating system in dark mode (the app stays light), and the expanded evidence table. Theme-token contrast is covered by pytest. These checks are not a full screen-reader or multi-browser accessibility certification.

See [completion notes and browser walkthroughs](docs/phase4-completion.md) for the audit, changed files, exact verdict wording, and remaining limitations.
