# Application architecture

`create_app(test_config=None)` registers the main and assessment blueprints. `PROFILE_DIRECTORY` can be overridden for isolated tests. There is no persistence or session. Production `wsgi.py` requires a `SECRET_KEY`; development and tests do not.

## Location discovery, separate from assessment

POST `/locate` sends an optional address to the Census Geocoder using a fixed HTTPS endpoint, bounded reads and a four-second timeout. It accepts exactly one well-formed match and resolves exact city/state aliases. No address, response body, coordinates or exception text is saved, logged, or echoed. Only the city/state reaches the questionnaire. Failed/ambiguous lookup leaves manual city/state entry available.

POST `/suggest` (`services.address_suggest`) relays a partial address (4–200 characters) to Photon for up to five US suggestions, using the same fixed-endpoint, no-redirect, bounded-read and never-log rules. Any failure returns an empty list. A picked suggestion posts only city/state to `/check` with `located=yes`; a supported city opens at step 2. Tests and browser checks inject `ADDRESS_SUGGEST_OPENER` so no real request occurs. This is a location suggestion, not property or jurisdiction-boundary verification.

## Deterministic assessment

POST `/results` delegates to `services.assessment.assess_submission` with the real-profile kind restriction:

1. `validation.normalize_answers` converts input to typed facts, preserving missing values as `None` and reporting invalid/contradictory inputs.
2. `rule_loader` reads local JSON and validates schema, reviewed official hosts, exact source-log entries and dates. Municipality resolution uses an exact normalized alias plus state. All 50 states normalize centrally in `states.py`.
3. Inputs from other cities' extra field groups are discarded. `city_registry.answer_issues` dispatches pure consistency checks by profile ID; no per-city orchestration branches are needed.
4. `rule_engine.evaluate` returns every `RuleResult`, blocking unknowns, triggered reviews, standing reviews and status. Hard failures outrank blocking unknowns/triggered review, then pending compliance. Standing `always` reviews alone do not change status.
5. `result_presentation` groups actions and selects failed/triggered findings. Verdict label/summary have one authority in `rule_engine.STATUS_TEXT`. Jinja retains complete legal wording and provenance, with a compact evidence index referring back to findings instead of repeating them.

Every assessment uses only bundled data: no network, LLM, database, persistence or legal facts inferred from an address. The current real profiles always retain some pending checklist duties; browser checkmarks are temporary UI state and never assessment inputs.

## Forms and demonstrations

Shared `Field` definitions live in `field_types.py`, common fields in `questionnaire.py`, and city extensions in `city_registry.py`. Extra fields, contextual shared fields, answer checks and official hosts require only a registry entry. Optional profile summaries cite validated existing eligibility rule IDs; they cannot introduce executable rules.

The questionnaire renders four stacked sections without JavaScript. POST `/check` refreshes city-specific inputs or restores whitelisted answers for editing. JavaScript adds step navigation and an all-questions escape, with city/state aliases and field lists supplied by the server. Hidden city inputs are disabled. The optional street-address input belongs to a separate `/locate` form, even when visually inside Where; it is never submitted with assessment facts.

Example City is accessible only through explicit `/demo/check` and `/demo/results` routes. Those routes reject real profiles; real routes reject fictional profiles. `/example-rules` labels every rule fictional and links to the isolated demonstration. Real navigation contains no demo link. All responses use `Cache-Control: no-store`.
