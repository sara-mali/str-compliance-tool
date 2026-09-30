# Phase 2 research report

Prepared **2026-09-28** for the Short-Term Rental Eligibility and Compliance Tool.

Historical research checkpoint: subsequent implementation and current behavior are documented in the [project README](../../README.md) and [rule schema](../rule-schema.md). The report below preserves the research-phase findings.

Phase 1 produced three source logs. This report is the requested Phase 2 stopping point; no final municipal JSON, engine, routes, templates, or styling were changed. The existing application is still an explicitly labeled demonstration, not an assessment for any of these cities.

## Source logs

| City | Log | Official authorities reviewed |
| --- | --- | --- |
| New York City | [nyc.md](nyc.md) | OSE guidance, city-hosted Local Law 18 and final rules, city-linked municipal code, NYC Finance, NYS Taxation and Finance |
| San Francisco | [san-francisco.md](san-francisco.md) | Planning/OSTR guidance, agency-linked Administrative Code §§ 41A.4–41A.5, Treasurer & Tax Collector |
| Boston | [boston.md](boston.md) | ISD guidance, published Boston Code §§ 9-14.2–9-14.6, Massachusetts insurance and tax statutes |

Every reviewed source entry records a direct URL, access date, subject, paraphrase, automation assessment, and unresolved facts. Boston's log separately identifies official pages whose full text could not be retrieved; those search excerpts were not used as authority. Only public pages were used. No API, paid service, login, or personal-property lookup was involved.

## What can be encoded

“Clear enough to encode” means the legal condition is supported. It does not mean the minimum questionnaire supplies every necessary input, or that passing one condition establishes eligibility.

| City | Supported checks, once scope and facts are established | Separate compliance checklist |
| --- | --- | --- |
| NYC | Permanent occupant; same-unit host presence; entire-unit restriction; counted-guest limit; confirmed excluded housing. | OSE registration, renewal, listing/certificate/exit-plan duties, records, tax review. |
| San Francisco | Same-unit permanent residency; unhosted-night ceiling; confirmed excluded unit categories. | OSTR and business registration, qualifying insurance, safety posting, reporting/records/renewals, tax review. |
| Boston | Owner-operator requirement; category-specific residence/presence and guest ceilings; confirmed excluded housing. | ISD registration, business certificate, applicable safety/inspection duties, local contact/notices/records, insurance and tax obligations. |

The corresponding evidence is identified in each log's implementation table. Do not promote checklist completion into proof of lawful property use.

## What must remain manual review

- Unknown jurisdiction, legal unit classification, zoning, sleeping-space approval, material restrictions, or enforcement facts.
- NYC Class B/rooming-unit issues, uncertain permanent occupancy or counted guests, prohibited-building questions, and unresolved local tax exceptions.
- San Francisco partial-year residence, incomplete hosted/unhosted breakdowns, pending-registration conditions, Ellis Act history, special accommodation arrangements, and legal occupancy capacity.
- Boston uncertain rental category, Owner-Adjacent facts, bedroom capacity, special contractual/licensing exceptions, and property-specific inspections.

The city logs cite the conditions underlying these review recommendations. This is a deliberate prototype limitation: a profile containing some verified rules is not a complete property clearance. With only the originally requested fields, apparently favorable answers will often still need `manual_review_needed`.

## Conflicting or incomplete material

- **San Francisco:** Agency Ellis Act summaries omit a five-year qualification present in § 41A.4. SRO summaries also require the separate hotel exceptions to be considered. Pending-application guidance requires facts beyond a generic permit answer.
- **NYC:** Finance's occasional-rental tax FAQ has inconsistent day/frequency wording. Its historical sales-tax discussion must be distinguished from newer state guidance. Tax exemptions remain review-only.
- **Boston:** Municipal and state tax stay-length definitions differ. Whole-year offering language is not evidence that residency requirements disappear. No universal Owner-Adjacent guest formula or property-independent inspection schedule was established.

Source-specific details and URLs are in the logs. No absence of a researched rule should be presented as proof that no restriction exists.

## Recommended questionnaire additions for the next phase

Retain all requested fields and unknown choices. Add conditional, non-sensitive questions for:

1. Municipality **and state**, per-booking stay length, and ordinary residential versus specialized accommodation scope.
2. Defined residency duration and same-unit occupancy; hosted versus unhosted nights where applicable.
3. NYC's counted guests; Boston's rental category, unit count, bedrooms offered, and owner-reserved bedroom.
4. Known housing restrictions, legal sleeping-space approval, governing-document restrictions, and enforcement status, with “unknown” available.
5. Distinct municipal STR registration, business registration, and relevant insurance/compliance answers.

These are implementation recommendations, not requests to collect identifying documents. Keep addresses optional. Do not request names, birth dates, IDs, deeds, insurance documents, guest records, or tax returns. Do not infer legal facts from an address.

## Engine behavior recommended for the next phase

- Unsupported municipality: `unsupported_municipality`, without importing a nearby city's rules or the example dataset.
- Uncertain applicability, incomplete profile coverage, or unknown material facts: `manual_review_needed`.
- A clear failed eligibility condition within established scope: a rule-level `likely_ineligible` finding, with its source. Overall precedence must be explicitly documented and tested; an uncertain scope must not create a false conclusive denial.
- Only when material eligibility checks are resolved should ordinary missing compliance steps permit `eligible_pending_requirements`.
- Reserve `likely_eligible` for cases with sufficient verified coverage and supplied facts; never display legal permission or legal advice. Keep individual failures and unknowns visible regardless of overall status.

These status-mapping choices are software policy recommendations, not language supplied by the municipalities.

## Repository inspection and next work

The repository has an application factory, two blueprints, and styled landing/questionnaire/results templates. The current POST handler branches only on primary residence. The service modules, example JSON, and test files are empty placeholders. The requested directory architecture already exists; `.env` is ignored and the working tree was clean at inspection.

The three highest-value next tasks are:

1. Document the rule schema, applicability/unknown semantics, and the conditional questionnaire fields identified above.
2. Implement the deterministic loader/engine with `RuleResult`, clearly fictional example data, and tests for boundaries, unknowns, unsupported municipalities, and status precedence.
3. Add conservative sourced city profiles, connect the form/results, and test that missing property facts cannot produce a favorable assessment.

Documentation review is the validation for this phase. No new automated tests were written or run because no application behavior was changed. The functioning prototype, pytest suite, final municipal profiles, and run/test README remain work for the implementation phase after this report.
