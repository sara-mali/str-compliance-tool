# Municipality research registry and expansion queue

The registry is a **research planning catalog**, not the app's eligibility catalog. Only the JSON profiles loaded from `app/data/municipalities/` affect assessments. A registry row does not mean an STR can operate there. The three seeded cities have source-backed deterministic profiles, but each retains property-specific manual-review conditions; the registry therefore labels them `partial_profile` and `needs_human_review`, without changing their existing app behavior.

## Official geography source and scope

The online builder queries the U.S. Census Bureau's fixed **ACS 2025 / January 1, 2025** TIGERweb [Incorporated Places layer 18](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/18) and matching [States layer 36](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/36). Layer metadata and fields (`STATE`, `PLACE`, `BASENAME`, `NAME`, `STUSAB`) were checked on **2026-10-06**. The builder requests only these public Census JSON endpoints, without geometry, pages the complete result with a one-second gap, and verifies the returned count before writing. The first live import on **2026-10-06** produced **19,733** registry rows: 19,730 `unsupported`/`not_started` places and the three preserved `partial_profile`/`needs_human_review` seed cities. Population and official websites are not supplied by those layers; new rows leave both blank. Existing seed websites were recorded from their official city/agency sites, not inferred from Census data.

The incorporated-place layer is not a complete list of local STR jurisdictions. It excludes Census-designated places, many county or township authorities, and other special jurisdictions. Even where a place is listed, the correct governing law may depend on county, zoning, building, and state rules. A nationwide geography list therefore cannot justify nationwide eligibility coverage.

## CSV schema

`data/municipality_registry.csv` is UTF-8 CSV with exactly these columns. `data/research_queue.csv` uses the same columns so selected rows preserve identity and review context. Its row order is significant when generated from priorities.

| Column | Meaning |
| --- | --- |
| `municipality_id` | Stable `us-` plus two-digit state FIPS and five-digit place FIPS, e.g. `us-2507000`. |
| `name` | Human display name; curated names for existing profiles are preserved on Census refresh. |
| `state` | Two-letter state or territory abbreviation from the Census state layer. |
| `state_fips`, `place_fips` | Zero-padded Census codes; never numeric CSV cells. |
| `municipality_type` | Designation following the base name in the Census `NAME` field; `incorporated_place` if unclear. |
| `population` | Optional; blank until an official population source is added and reviewed. |
| `official_website` | Optional HTTPS municipal/agency site; blank for newly imported places. |
| `coverage_tier` | Scope of **this app's researched screening**, not a legal conclusion. |
| `research_status` | Stage of the human research workflow. |
| `profile_slug` | Existing or proposed JSON filename stem without `.json`; blank until set deliberately. |
| `last_reviewed` | Optional date of human registry/research review; blank is not verified. This is separate from rule `last_verified`. |
| `notes` | Short research/coverage caveat; no legal conclusion. |

Coverage tiers are `verified_profile` (human-reviewed official-source rules and tests, with all modeled prerequisites handled), `partial_profile` (some sourced checks but unresolved conditions require manual review), `research_in_progress` (source work underway), and `unsupported` (no assessed profile). Research statuses are `not_started`, `sources_found`, `needs_human_review`, `profile_drafted`, `verified`, and `blocked_or_unavailable`. A source log alone does not change a tier. The builder assigns every new Census row `unsupported`/`not_started`; it preserves existing research annotations and never upgrades them. Rows absent from a later Census response remain in the CSV for human reconciliation rather than being silently deleted.

`data/expansion_priorities.csv` is the version-controlled active research plan. Its columns are `priority` (consecutive integers starting at 1), `municipality_id` (the registry's FIPS-based ID), `name`, `state`, and `rationale` (a brief planning reason, not a legal finding). The batch script rejects missing or mismatched registry identities and preserves this order after filters. The current plan is Princeton, NJ; Philadelphia, PA; Washington, DC; Chicago, IL; and Austin, TX. The committed queue contains exactly those five rows in that order, all still `unsupported`/`not_started`.

## Deliberate workflow

1. Run `.venv/bin/python scripts/build_municipality_registry.py --offline` to validate the nationwide CSV without network. Run `.venv/bin/python scripts/build_municipality_registry.py` to refresh from the fixed Census vintage and review the diff before accepting it. The command is idempotent if Census data and local annotations are unchanged. If the service is unavailable or pagination is incomplete, it fails without writing the registry.
2. Run `.venv/bin/python scripts/create_research_batch.py --dry-run` to preview the five active priorities. Remove `--dry-run` to write `data/research_queue.csv`. Filter with `--state NJ`, `--coverage-tier unsupported`, or `--research-status needs_human_review`; `any` disables a status filter. `--limit` truncates the selected priority order. To scan the broader registry instead, use `--mode alphabetical --limit 10`; that mode orders by state, case-insensitive name, then FIPS ID. Batch creation does not change registry statuses or the priority file.
3. For a selected row, run `.venv/bin/python scripts/create_city_research_template.py --id us-2507000 --output-dir /tmp/str-research-sample` as a safe example, or use `--name "Boston" --state MA`. New-city logs normally go under `docs/sources/`. Existing logs are not overwritten without explicit `--force`.
4. A researcher collects **official government** ordinances, permit pages, tax guidance, and agency materials in the log, records exact URLs and access dates, and identifies facts the questionnaire cannot resolve. A human reviews each proposed rule, its source, wording, hard-failure boundary, manual-review conditions, and focused tests before a profile or `last_verified` date changes. No LLM decides eligibility.
5. Only after that gate may a municipality JSON profile be added and the registry tier/status updated manually. The weekly [source monitor](source-monitoring/README.md) then discovers URLs cited by verified app profiles and flags possible source changes; it never approves or edits a rule.

The queue and registry do not feed the Flask assessment engine or add UI coverage. A newly listed place remains unsupported until a separate, reviewed rule profile exists.
