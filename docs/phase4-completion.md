# Phase 4 completion and Phase 5 cleanup

> **Historical snapshot (October 2026).** Current behavior, cities and test counts are in the [README](../README.md) and [architecture notes](architecture.md).

Work is on `phase4-wip`. Audit checkpoint: `3763480` (includes the pre-existing research documents). No rule objects or verification dates changed in any of the four profiles compared with `main`; earlier phases added only jurisdiction aliases and cited display summaries to real profiles.

## Audit before continuation

The requested audit found **345 passed, 1 failed**. The failure was `test_boston_missing_answers_are_specific`: it expected deeper residency/registration unknowns while omitting the stay scope needed to evaluate those conditions. Its fixture now supplies ordinary residential scope and a three-night stay. Existing unknown-scope engine tests remain intact.

There were 22 modified tracked files and 20 new files. This is the complete checkpoint file list (including work done before the resumed instructions):

```text
README.md
app/data/municipalities/boston.json
app/data/municipalities/nyc.json
app/data/municipalities/san_francisco.json
app/routes/assessment.py
app/services/assessment.py
app/services/city_registry.py
app/services/field_types.py
app/services/geocode.py
app/services/questionnaire.py
app/services/result_presentation.py
app/services/rule_engine.py
app/services/rule_loader.py
app/services/states.py
app/services/validation.py
app/static/css/style.css
app/static/js/questionnaire.js
app/static/js/results.js
app/templates/base.html
app/templates/index.html
app/templates/location_form.html
app/templates/questionnaire.html
app/templates/results.html
docs/sources/austin-tx.md
docs/sources/chicago-il.md
docs/sources/philadelphia-pa.md
docs/sources/princeton-nj.md
docs/sources/washington-dc.md
docs/verification-audits/austin-tx-audit.md
docs/verification-audits/chicago-il-audit.md
docs/verification-audits/philadelphia-pa-audit.md
docs/verification-audits/princeton-nj-audit.md
docs/verification-audits/washington-dc-audit.md
tests/conftest.py
tests/test_boston_audit.py
tests/test_city_registry.py
tests/test_geocode.py
tests/test_municipal_profiles.py
tests/test_result_presentation.py
tests/test_routes.py
tests/test_rule_loader.py
tests/test_san_francisco_audit.py
```

The results structure and four questionnaire sections already existed. Missing work included the all-questions escape, address placement within Where, complete edit/city-change coverage, final verdict copy, browser verification, isolated demonstration routes and current documentation.

### Phase 1 assertion audit

Every status expectation changed from `manual_review_needed` to `eligible_pending_requirements` was reviewed against the unchanged profile conditions and the supplied facts:

- Boston: valid self-reports, at-limit guest counts, unmodeled generic unknowns and annual-day variations have no blocking unknown or non-always trigger. Standing property reviews remain explicit. Owner-Adjacent, unknown category, actual missing residency, and contradictory category/space cases still review.
- NYC: two counted guests with a larger total is not an unknown count; the age exception is modeled separately. Generic unused unknowns do not create required facts. Valid/expired registration leaves standing review and pending duties. Tenants still require lease permission: unknown/blank → manual review, no → likely ineligible, yes → pending requirements. These four tenant paths now have additional regression coverage.
- San Francisco: full-year residency at 275 nights, zero unhosted nights with larger annual totals, tenant status, valid self-reports and unmodeled guest totals have only standing review plus checklist duties. The 90-unhosted-night fixture still reviews when it contradicts the host-present answer. Unknown unhosted nights, partial-year residency, Other relationships/types, and pending/suspended status still review.

No over-loosened Phase 1 assertion was found. No unknown or triggered-review expectation was converted into a favorable result. Hard-failure precedence and provenance checks were retained. New tests also cover stale extra answers from a different city being ignored, consistent with disabled form inputs.

## Files changed during continuation, by requested step

| Step | Files |
| --- | --- |
| 1 — Questionnaire | `app/templates/questionnaire.html`, `app/templates/location_form.html`, `app/static/js/questionnaire.js`, `app/static/css/style.css`, `app/routes/assessment.py`, `app/services/assessment.py`, `tests/test_questionnaire_flow.py`, `tests/test_routes.py`, `scripts/check_ui.py` |
| 2 — Results | `app/services/rule_engine.py`, `app/services/result_presentation.py`, `app/templates/results.html`, `app/static/js/results.js`, `app/static/css/style.css`, `tests/test_result_presentation.py`, `tests/test_routes.py` |
| 3 — Visual verification | `app/static/css/style.css`, `tests/test_accessibility.py`, `scripts/check_ui.py`; screenshots outside the repository in `/tmp/str-compass-ui` |
| 4 — Cleanup | `app/routes/assessment.py`, `app/services/assessment.py`, `app/services/city_registry.py` (formatting), `app/templates/base.html`, `app/templates/index.html`, `app/templates/questionnaire.html`, `app/templates/results.html`, `app/templates/example_rules.html`, `app/static/css/style.css`, `tests/test_routes.py`, `tests/test_geocode.py`, `README.md`, `docs/architecture.md`, `docs/rule-schema.md`, `docs/example-city.md`, this report |

The fictional page remains useful for citations and explicit demonstrations, so it was retained. Obsolete address-disclosure styles were removed. No unused templates required deletion.

## Validation

- Full suite: **399 passed**. Test HTTP is mocked; accidental network access fails tests.
- Browser: **13 scenarios passed**, including all three cities with JS and without JS, Back/city switching, aliases, unknown-number serialization, the all-questions escape, temporary checklist marks, evidence links into disclosures with and without JS, edit round trips, and no cookies/storage.
- Layouts: landing, questionnaire and results at **375px, 768px and 1280px**, each in light and dark mode. Expanded evidence tables are checked too. An initially detected overflow from positioned accessible source labels was fixed by containing them in the table scroll region.
- Visible focus and input labels checked in Chromium; 28 theme contrast cases cover AA text thresholds and control boundaries.
- JavaScript syntax checks and `git diff --check` pass.
- All shipped rule objects and verification dates match `main` exactly.

## Exact verdict labels and summaries

### `likely_eligible` — Likely eligible

Based on your answers, the modeled checks pass; standing review items remain, and this is not approval.

### `likely_ineligible` — Likely ineligible

At least one eligibility rule does not match your answers; review the flagged conditions before making hosting plans.

### `eligible_pending_requirements` — Eligible pending requirements

Based on your answers, the modeled eligibility checks pass; the checklist and standing review items show what still needs attention, and this is not approval.

### `manual_review_needed` — More information or review needed

We need missing answers or a review of the flagged conditions before we can assess your plans.

### `unsupported_municipality` — Not yet supported

We do not have a verified rule profile for this city and state, so no eligibility assessment was made.

All verdicts also show the existing explicit informational-only, no-legal-advice/no-legal-approval notice. The “What this means” line explains practical next steps. Checklist checkmarks never change a verdict.

## Browser walkthroughs

Start the app using the README and open `/check` (or begin from the landing page). Use fictional answers, not identifying documents. For each supported city, choose **Skip to all questions** to inspect all sections at once. Common values where shown: ordinary residential stay; 3 nights; owner; primary residence Yes; private room/shared home; host present Yes; maximum guests 2; registration current; insurance Yes; 90 annual rental nights.

1. **New York City / NY:** use the common values, permanent occupant Yes and counted guests 2; leave the tenant-only permission unknown as an owner. Expect **Eligible pending requirements**. Change Space offered to Entire home and host presence to No; expect **Likely ineligible**. As a tenant, an unknown lease-permission answer must require review.
2. **San Francisco / CA:** add single-family home, full preceding calendar year Yes, 275 resident nights, prior 60 nights Yes, and 0 unhosted nights. Expect **Eligible pending requirements**. Change unhosted nights to 91, annual nights to 91, space to Entire home and host presence to No; expect **Likely ineligible**.
3. **Boston / MA:** choose Limited Share and nine-month residence Yes with the common values. Expect **Eligible pending requirements**. Change guests to 7; expect **Likely ineligible**. Use Edit answers and verify the selection returns. Check and uncheck checklist items; the verdict must not change.
4. **No JavaScript:** disable JavaScript, open `/check`, enter Boston / Massachusetts, select **Update city questions**, and fill the Boston baseline above. All four sections stay stacked, and city extras from NYC/SF remain disabled/absent. Submit, open Full rule-by-rule / Sources / Your answers, then Edit answers. Confirm values are preserved and no address appears. A numeric “I don't know” checkbox must override any entered number and produce an unknown fact, not zero.
5. **Coverage and demo:** Princeton / NJ returns **Not yet supported**, with the three supported cities listed. Typing Example City / DEMO into the real flow also stays unsupported. Open `/demo/check` explicitly to see the clearly labeled fictional demonstration; it cannot assess Boston/MA.

## Deliberate limits

- Live Census availability and address accuracy were not tested with real property addresses. API parsing/failure behavior is mocked, and the implementation follows the official Census API documentation linked in README. A single Census mailing-city match plus aliases is a jurisdiction suggestion for the user to confirm, not a boundary or property-record check.
- Real profiles still have duties without completion inputs, so `likely_eligible` is not reachable for current real submissions. Per-city tests of that engine branch use explicitly reduced test-only profile copies. No production duty was removed or turned into a completion input.
- Rule/source verification dates were not refreshed and no new legal research was performed. Historical source logs and audits remain unchanged; their old status-policy recommendations should be read alongside the current schema documentation.
- Chromium and token-level contrast checks do not replace screen-reader, Safari/Firefox, or independent legal/accessibility review.
- No deployment was performed. Application code does not log or store addresses; third-party Census processing and host-level logging configuration remain outside its control. Deployment guidance says not to log request bodies or outbound lookup URLs.
