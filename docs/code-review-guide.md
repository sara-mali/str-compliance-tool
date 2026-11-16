# Code review guide

A suggested path through the code, the guarantees worth checking, and the known trade-offs. Allow about 30 minutes for a thorough pass.

## Suggested reading order

1. **[`app/services/rule_engine.py`](../app/services/rule_engine.py)** (~170 lines): the decision core. Three-valued predicates, outcomes per rule category, and status precedence.
2. **One rule profile**, for example [`app/data/municipalities/washington.json`](../app/data/municipalities/washington.json): what a city looks like as data. Read it next to [`docs/rule-schema.md`](rule-schema.md).
3. **[`app/services/assessment.py`](../app/services/assessment.py)** (~55 lines): the request pipeline in four commented steps.
4. **[`app/services/city_registry.py`](../app/services/city_registry.py)**: per-city questions and `show_if` conditions; the only place with city-specific code.
5. **[`app/services/rule_loader.py`](../app/services/rule_loader.py)**: strict schema and provenance validation.
6. **[`app/routes/assessment.py`](../app/routes/assessment.py)** and **[`app/static/js/questionnaire.js`](../app/static/js/questionnaire.js)**: how the form and pages are wired.
7. **A city test file**, for example [`tests/test_washington.py`](../tests/test_washington.py): the testing pattern every city follows.

## Invariants and where they are enforced

| Guarantee | Enforced in | Tested in |
| --- | --- | --- |
| A blank answer never causes a failure | `rule_engine._condition` returns `None` for unknown facts | `test_rule_engine.py`; `test_unknown_answers_never_become_no` in the Austin, DC, Philadelphia and Princeton files; `test_boston_unknown_facts_remain_unknown`; `test_sf_unknown_inputs_remain_unresolved` |
| A rule cannot fail when its applicability is unknown | `rule_engine._applicable` / `_evaluate_rule` | `test_municipal_profiles.py::test_unknown_scope_is_not_assumed` |
| Unverified profiles are never assessed | `rule_loader.find_profile`, `rule_engine.evaluate` | `test_municipal_profiles.py::test_unverified_real_profile_is_unsupported` |
| Every real rule cites an approved host and a matching source-log entry | `rule_loader._validate_rule`, `_validate_source_entry` | `test_rule_loader.py` |
| A city's answers cannot leak into another city | `assessment.assess_submission` step 2 | `test_questionnaire_flow.py::test_stale_city_questions_cannot_affect_another_city`; `test_city_fields_do_not_leak` in the four newest city files |
| Answers to non-applicable questions are ignored | `assessment.assess_submission` step 3 | `test_answers_to_questions_that_do_not_apply_are_discarded` (DC, Philadelphia, Princeton); `test_large_site_hides_small_site_questions` (Austin); `test_boston_category_hides_questions_that_do_not_apply` |
| Rules only read questions the user was shown | consistency of `show_if` and `when` | `test_city_registry.py::test_conditional_questions_are_only_used_where_they_are_shown` |
| Addresses are never stored, logged or echoed | `geocode.py`, `address_suggest.py`, `routes/assessment.py` | `test_geocode.py`, `test_address_suggest.py` |
| Real and demo flows are isolated | `profile_kind` in `assess_submission`; `/demo/*` routes | `test_routes.py` |
| Theme colors meet WCAG AA contrast | CSS tokens | `test_accessibility.py` |

## Verifying it yourself

```bash
.venv/bin/python -m pytest -q                       # 563 tests
pip install ruff && ruff check .                    # lint
.venv/bin/python scripts/check_ui.py                # 16 browser scenarios, 22 with --screenshots (needs Playwright)
.venv/bin/python -m flask --app app run --port 5000
```

Manual spot checks:

- **DC tenant** (`/check`, Washington, DC, "I rent it", 3 nights): Likely ineligible, citing 14 DCMR § 9901.5.
- **Austin non-resident investor** (owner, one STR on a single-family site): Eligible pending requirements, because Austin has no residency rule.
- **San Francisco host who is always present:** the "nights away" question never appears.
- **Any city with only city and state filled in:** review needed, never a denial.
- **`/demo/check`:** the fictional Example City reaches every status.

## Known trade-offs and limitations

- **Self-reported facts.** The tool trusts answers and cannot check deeds, licenses or tax records. Messages say so ("self-reported").
- **No cross-field arithmetic in the rule language.** Rules like DC's "8 guests or 2 per bedroom" or Austin's "10% of your units" become manual reviews rather than computed checks. This keeps the schema small and auditable.
- **Profiles are loaded from disk per request.** That's fine at this scale; a cache would be the first optimization if traffic grew.
- **One date per profile.** Every rule's `last_verified` must equal its profile's date and its source-log access date. Re-verifying one rule therefore means re-reading every source the profile cites.
- **Third-party suggestion services.** Photon is best-effort, and Mapbox needs a token. Both degrade quietly to manual city entry.
- **Legal currency.** Rules reflect sources as read on the dates shown. Pending legislation (for example DC Bill 26-647 and NYC Int 0879-2026) is flagged in source logs and, for DC, in a standing review.
