# Municipality rule schema, version 1

One UTF-8 JSON file per municipality lives in `app/data/municipalities/`. The filename must match the profile `id`. `rule_loader.validate_profile` implements the schema with the standard library; no schema or expression-evaluation dependency is used. Data is never executed as Python.

## Profile fields

All fields below are required; the optional `summary` field is described afterward. Other unexpected keys are rejected.

| Field | Type / meaning |
| --- | --- |
| `schema_version` | Integer `1` |
| `id` | Unique lowercase snake-case identifier, matching the filename |
| `name` | Municipality display name |
| `state` | Uppercase two-letter state/territory abbreviation, or `DEMO` for Example City |
| `aliases` | Array of explicitly accepted alternate names; never fuzzy matches |
| `kind` | `verified_municipality` or `example` |
| `verified` | Boolean: the real profile's rules have source-backed research. This does **not** mean a property is verified or that the profile is exhaustive. Unverified real profiles are unsupported. |
| `last_verified` | ISO `YYYY-MM-DD` source-review date, not a future date |
| `scope` | Human-readable scope and limitations |
| `required_fields` | Unique questionnaire field names that must have known values for a favorable result |
| `rules` | Nonempty array of rules with unique IDs, including at least one eligibility rule |

`summary`, if present, is a list of objects with exactly `text` (nonempty string) and `rule_ids` (nonempty unique list of existing eligibility rule IDs). Its wording may only summarize existing sourced rules. The loader validates references and their underlying provenance; a person still reviews semantic accuracy. No rule or verification date changes when adding display metadata.

Example City is the sole exception to requiring a verified municipality: it must have `id: example_city`, `state: DEMO`, `kind: example`, and `verified: false`. It is selected explicitly only through `/demo/check` and `/demo/results`, never through the real-city flow or as a fallback. Its date describes fictional dataset preparation, not legal verification.

## Rule fields

| Field | Meaning |
| --- | --- |
| `id` | Unique lowercase snake-case rule identifier |
| `category` | `eligibility`, `manual_review`, or `checklist` |
| `message` | Specific condition, requirement, or uncertainty shown to the user |
| `condition` | Predicate; mandatory for eligibility and review rules, optional for checklists |
| `when` | Optional array of predicates joined with logical AND, establishing applicability |
| `source_url` | Direct official HTTPS page/legal section for a real rule; `/example-rules#<rule_id>` for fictional rules |
| `source_title` | Source title displayed alongside the rule |
| `source_entry` | Exact local research entry, e.g. `docs/sources/nyc.md#nyc-04` |
| `last_verified` | Source-review date; must equal the profile date |

Real profiles use the reviewed government hosts and the city-linked municipal code publisher. The loader checks that the cited log entry exists, contains the exact URL, and has the same access date. This checks provenance consistency, not whether a paraphrase correctly interprets law. Human review remains necessary.

### Example sourced eligibility rule

```json
{
  "id": "no_entire_unit",
  "category": "eligibility",
  "when": [
    {"field": "accommodation_type", "operator": "equals", "value": "residential"},
    {"field": "stay_length", "operator": "lt", "value": 30}
  ],
  "condition": {"field": "rental_type", "operator": "equals", "value": "private_room"},
  "message": "Ordinary residential STRs cannot offer an entire unit, even when the host owns or lives in it.",
  "source_url": "https://www.nyc.gov/site/specialenforcement/hosting-STRs/dos-and-donts.page",
  "source_title": "Do's and Don'ts",
  "source_entry": "docs/sources/nyc.md#nyc-04",
  "last_verified": "2026-09-28"
}
```

### Predicate vocabulary

Predicates have exactly `field`, `operator`, and `value`. Operators are `equals`, `not_equals`, `in`, `not_in`, `lt`, `lte`, and `gte`. Membership operators take a nonempty list. Numeric comparisons require integer fields and integer values; a boolean is not an integer. Enum comparisons must use the shared fields from `app/services/questionnaire.py` and `city_registry.py`.

`{"operator": "always"}` is reserved for explicit manual review. A property-specific review condition must not be disguised as a failed hard rule. Conditions are intentionally small; there is no arbitrary expression language, `eval`, LLM call, address inference, or network access.

## Unknown and applicability semantics

- Every unanswered, whitespace-only, or explicit `unknown` answer becomes `None`. Invalid enums/numbers also become `None` with a visible validation issue. Explicit `no` becomes `False`; a valid numeric zero remains zero.
- The form has no explicit “I don't know” control: a blank answer is the unknown answer. (Legacy `unknown` values and `<field>_unknown` checkboxes are still accepted and treated as unknown.) Unknown answers are never truth-tested as `False`.
- Conditional questions: `CityConfig.show_if` in `city_registry.py` lists, per city, which questions are asked only when other answers match. The form hides them; `assess_submission` discards their answers when the condition is unmet. A rule may use a conditional answer only if its own `when` implies the same condition (enforced by `tests/test_city_registry.py`).
- Unknown fields that are neither required nor relevant to an applicable rule do not block an assessment. They remain unknown in the answer summary.
- A predicate returns true, false, or unknown. In `when`, a false condition makes the rule not applicable; otherwise any unknown makes applicability unknown. Otherwise evaluate the rule's condition.
- Scope must be established before a conditional hard rule can fail. For example, NYC entire-unit use is a hard failure for a known ordinary residential stay under 30 days even if registration, residence, and guest count are unknown. If stay length itself is unknown, that rule's **applicability** is unknown. It cannot safely deny a potentially exempt or out-of-scope stay.
- All rules are visited; there is no early return on an unknown fact or hard failure. Skipped rules are shown as not applicable.
- Contradictions are reported as review needs. They do not erase independently supplied hard-rule failures. Facts are not inferred or silently corrected.

## Category outcomes and overall precedence

| Category | Condition true | Condition false | Unknown |
| --- | --- | --- | --- |
| Eligibility | `pass` | `fail` (hard disqualifier) | `unknown` |
| Manual review | `review` | `pass` (review not triggered) | `unknown` |
| Checklist | `pass` based on self-report | `pending` | `unknown` |

A checklist without a predicate is `pending`: an action or confirmation the tool has not verified. The engine derives status from the category; it does not accept arbitrary `failure_status` values that could accidentally turn legal uncertainty into approval.

1. Missing municipality or state: `manual_review_needed`. Supplied city/state with no verified matching profile: `unsupported_municipality`, with no borrowed rules or sources.
2. Unreadable/invalid rule catalog: `manual_review_needed`, never a favorable result or unhandled application error.
3. Any applicable hard failure: `likely_ineligible`, while preserving all other findings and unresolved facts.
4. Otherwise, required unknowns, unknown applicability, triggered non-`always` review conditions, contradictions, or no applicable eligibility checks: `manual_review_needed`.
5. Otherwise, pending checklist steps: `eligible_pending_requirements`.
6. Otherwise: `likely_eligible`.

The order of JSON rules does not change the status. No status is legal approval. `RuleResult` records the rule ID, category, outcome, explanation, source metadata, and unresolved facts. `Assessment` contains every rule result, the status, specific reasons, and unresolved facts. `blocking_unknowns` holds missing/invalid/inconsistent facts; `triggered_reviews` holds non-`always` review findings; `standing_reviews` holds applicable `always` findings. `unresolved` combines blocking unknowns and triggered review messages for compatibility. Unknown applicability on an `always` review still blocks; an inapplicable standing review is not displayed as active.

## Real-city coverage

All seven real profiles (NYC, San Francisco, Boston, Princeton, Philadelphia, Washington DC, Austin) keep unconditional ("standing") property reviews drawn from their research logs. These **do not change the verdict**, but they list property matters to confirm before hosting. Every real profile also has checklist duties with no completion input, so its best reachable status is `eligible_pending_requirements`. Tests reach `likely_eligible` for each city only through reduced, test-only profile copies; shipped rules are unchanged. Checkmarks on the results page do not complete duties or grant permission.

City-specific modeling notes:

- **San Francisco:** a separate unhosted-night count (asked only when the host is sometimes away) and a full-year vs. partial-year residence distinction.
- **Boston:** the offered-unit residence rule depends on the category; Owner-Adjacent does not fail it.
- **NYC:** a separate count of guests excluding children under four.
- **Princeton:** pathways for a principal residence, a second unit or an ADU, plus long-term lessees and transition permits.
- **Philadelphia:** owner (homestead) and tenant (domicile) residency paths, and the unrelated-persons limit.
- **Washington, DC:** "present" means on the premises, so DC asks its own presence question; a 90-night cap applies when the host is away.
- **Austin:** limits per site and per operator, with no residency rule.

Where a source states a formula the rule language cannot compute (DC's "8 guests or 2 per bedroom", Austin's "10% / 25% of your units"), the profile uses a manual review instead of approximating. No annual limit, bedroom formula, fee schedule or inspection period is invented.

## Validation and maintenance

Duplicate JSON keys, duplicate rule IDs, ambiguous city/state aliases, bad field names/types, unknown operators, missing citations, mismatched dates, and unsupported versions fail closed. A malformed file conservatively disables catalog assessments until corrected, including otherwise valid cities.

Keep `docs/sources/` with the application: it is part of local provenance validation. Revisit official sources before changing facts or dates; changing `last_verified` alone does not constitute verification. There is no automatic rule refresh. The separate source monitor flags possible page changes for human review and never changes rules or dates. Tests cover behavior, boundary cases, source linkage, and safe failure, but cannot prove completeness of the legal research.
