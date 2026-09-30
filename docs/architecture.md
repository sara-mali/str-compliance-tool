# Application architecture

`create_app(test_config=None)` registers the main and assessment blueprints. `PROFILE_DIRECTORY` can be overridden for isolated tests. There is no persistence, session, or secret requirement.

The POST `/results` route delegates to `services.assessment.assess_submission`:

1. `validation.normalize_answers` converts input to typed facts, preserving missing values as `None` and reporting invalid/contradictory inputs.
2. `rule_loader` reads local JSON and validates the schema and source-log references. Municipality resolution matches an exact normalized name/alias plus state, without address inference.
3. `rule_engine.evaluate` evaluates every applicable predicate and returns `RuleResult` objects and an overall `Assessment` using the documented precedence.
4. Jinja renders the status, reasons, sources, checklist, and unresolved facts. POST `/check` can restore the bounded, whitelisted form values for editing without server storage.

`questionnaire.FIELDS` is shared by the form, normalizer, schema validator, and answer summary, so allowable enums and types have one definition. Minimal JavaScript selects the appropriate city field group; all server behavior works without it. `/example-rules` is a clearly fictional citation page generated from the example JSON.

All three real-city profiles retain explicit manual-review conditions because this questionnaire cannot establish the property facts in the source logs. They never give a favorable assessment in this version. The detailed semantics and deliberate unknown-applicability distinction are in [rule-schema.md](rule-schema.md).

No authenticated users, database, address lookup, external requests, or LLM calls are involved in an assessment. Existing landing styles, navigation, and blueprint paths are preserved.
