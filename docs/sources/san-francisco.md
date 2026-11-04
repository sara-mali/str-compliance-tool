# San Francisco — STR source log

Research date: **2026-09-29**. Status: source-backed San Francisco profile in use; rule links and text were rechecked against the official Planning, code, and tax pages below. Informational research only, not legal advice or permission to operate.

Proposed scope: ordinary residential rentals shorter than 30 days in the City and County of San Francisco, California, not South San Francisco. Specialized accommodations and uncertain property classifications require review. Access dates record source review, not a guarantee of legislative completeness.

## Sources reviewed

<a id="sf-01"></a>

### SF-01 — Become a Certified Host

- **Publisher:** San Francisco Planning, Office of Short-Term Rentals (OSTR).
- **Official URL:** [Become a Certified Host](https://sfplanning.org/str/become-certified-host).
- **Accessed:** 2026-09-29.
- **Topic:** Residency, permitted unit types, business registration, insurance.
- **Paraphrase:** An owner or tenant must be a natural-person permanent resident of the particular unit offered. Guidance requires 60 consecutive nights of prior residence and generally 275 nights annually, with a 75% occupancy provision for shorter tenure. It excludes ADUs, affordable/public housing, and various nonresidential spaces. Business registration and STR registration are separate. This page also refers to no more than five distinct renters simultaneously in a unit.
- **Automation:** Same-unit residency and confirmed ADU exclusion are clear candidate checks. Ask specific residency-duration questions; do not interpret an undefined primary-residence answer as satisfying all thresholds.
- **Missing facts / uncertainty:** Partial-year residency, lawful unit boundaries, property approvals, and enforcement history need review. The page lists SRO and Ellis Act exclusions more broadly than some other official text; see SF-02 and SF-03. Its five-distinct-renters language differs from SF-05's five-individual-reservations language; neither creates a five-guest ceiling. A tenant is not automatically ineligible.

<a id="sf-02"></a>

### SF-02 — FAQs on Short-Term Rentals

- **Publisher:** San Francisco Planning / OSTR.
- **Official URL:** [FAQs on Short-Term Rentals](https://sfplanning.org/str/faqs-short-term-rentals).
- **Accessed:** 2026-09-29.
- **Topic:** Pending applications, hosted stays, restricted properties, exceptions.
- **Paraphrase:** Hosted stays require sleeping in the same unit overnight. A complete pending application can be treated differently from no application if business registration, permanent residency, and absence of property complaints/enforcement are established. Some residential-hotel/SRO rooms have separate tourist-use arrangements. ADUs/JADUs, prohibited spaces, and specified locations are excluded from the ordinary program.
- **Automation:** Overnight host presence can distinguish hosted from unhosted nights. Treat a pending application as unresolved rather than automatic approval.
- **Missing facts / uncertainty:** SRO/hotel exceptions, Ellis Act history, private agreements, live/work boundaries, and special jurisdictions need review. The FAQ mentions seasonal SRO arrangements while SF-01 broadly excludes SROs. Resolve classification before applying ordinary residential rules.

<a id="sf-03"></a>

### SF-03 — Administrative Code § 41A.4, Definitions

- **Publisher:** San Francisco municipal code on American Legal Publishing, reached through SF-01's official [Chapter 41A link](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_admin/0-0-0-27937), also accessed 2026-09-29.
- **Official code URL:** [§ 41A.4](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_admin/0-0-0-27955).
- **Accessed:** 2026-09-29.
- **Topic:** Permanent resident, primary residence, excluded units, Ellis Act timing.
- **Paraphrase:** Permanent residents may own or lease the unit; the definition requires 60 consecutive days of occupancy with intent to establish primary residence. The STR definition excludes specified affordable housing and residential-hotel units subject to stated exceptions. Its Ellis Act provision refers to an eviction within five years before application, if after November 1, 2014.
- **Automation:** Natural-person/same-unit and tenure checks can be modeled when relevant facts are supplied. Exclusion applicability needs precise classification.
- **Conflict / uncertainty:** SF-01–02 describe post-November-2014 Ellis Act evictions without this five-year qualification. Do not silently choose a permanent ban or expiration rule. Any relevant or uncertain eviction history should trigger `manual_review_needed`. The online code publisher warns that recent changes may not yet appear.

<a id="sf-04"></a>

### SF-04 — Administrative Code § 41A.5, Unlawful Conversion; Remedies

- **Publisher:** San Francisco municipal code; official agency-linked publication.
- **Official code URL:** [§ 41A.5](https://codelibrary.amlegal.com/codes/san_francisco/latest/sf_admin/0-0-0-27965).
- **Accessed:** 2026-09-29; particularly subsection (g).
- **Topic:** Residency threshold, insurance, safety, registration, rent control, zoning-dependent procedure.
- **Paraphrase:** The exception requires 275 days of occupancy or the specified 75% alternative, at least $500,000 qualifying liability coverage or equivalent platform coverage for every transaction, business registration, and no outstanding listed code enforcement. It requires safety information inside the front door, two-year records, and two-year STR registration. Rent-controlled tenants face a monthly charge limitation. RH-1(D) applications have additional notice and review requirements.
- **Automation:** Insurance, safety notices, recordkeeping, and registration are clear checklist items. Confirming coverage, rent limitations, enforcement, and zoning requires additional facts.
- **Missing facts / uncertainty:** Do not infer coverage from a platform name. Statutory fee amounts may be adjusted administratively. The registration wording must be read alongside OSTR's pending-application guidance; no automatic permission should result from “applied.”

<a id="sf-05"></a>

### SF-05 — Maintain Your Certified Host Status

- **Publisher:** San Francisco Planning / OSTR.
- **Official URL:** [Maintain Your Certified Host Status](https://sfplanning.org/str/maintain-your-certified-host-status).
- **Accessed:** 2026-09-29.
- **Topic:** Annual rental limits, reporting, renewals, occupancy-related wording, property tax.
- **Paraphrase:** Unhosted stays are limited to 90 nights per calendar year; hosted stays have no corresponding annual cap. Certified hosts report quarterly, including zero activity; pending applicants do not file these reports. Business registration renews annually and STR certification every two years. The page separately mentions no more than five individual short-term rental reservations within the dwelling and business personal-property reporting as requested by the Assessor.
- **Automation:** A known unhosted-night count above 90 can fail a rule. Reporting and renewals belong in the checklist.
- **Missing facts / uncertainty:** Total rental days cannot substitute for unhosted nights. The five-reservations wording differs from SF-01's five-distinct-renters wording; the form collects neither fact, so both remain manual review. Neither is a five-guest limit or universal safe occupancy formula. Legal sleeping-space capacity needs review. Do not infer a routine inspection schedule from certification.

<a id="sf-06"></a>

### SF-06 — Transient Occupancy Tax (TOT)

- **Publisher:** San Francisco Treasurer & Tax Collector.
- **Official URL:** [Transient Occupancy Tax](https://sftreasurer.org/business/taxes-fees/transient-occupancy-tax-tot).
- **Accessed:** 2026-09-29.
- **Topic:** Lodging tax, platform collection, exemptions, TID, tax registration.
- **Paraphrase:** San Francisco's TOT rate is 14% for taxable short-stay accommodations. Qualified Website Companies can collect, remit, and file for covered transactions. Direct transactions and exemptions affect host responsibilities. The page also addresses Tourism Improvement District assessments and says STR hosts are not required to obtain a Certificate of Authority.
- **Automation:** A tax-compliance checklist is supported; no liability or exemption calculation in the initial prototype.
- **Missing facts / uncertainty:** Booking channels, exemptions, rates/charges, and assessment applicability are absent from the questionnaire. Business registration remains distinct from a Certificate of Authority. Do not apply every hotel-specific tax requirement to residential hosts.

## Proposed implementation decisions

The following classification is a product recommendation, not new law.

| Category | Candidate treatment | Evidence |
| --- | --- | --- |
| Hard eligibility | Same-unit permanent residence; separately count unhosted nights; confirmed excluded residential categories such as ADUs. | SF-01, SF-03, SF-05 |
| Manual review | Partial-year residency, mixed hosted/unhosted totals without a split, pending/denied/suspended registration, special occupancy types, disputed restrictions, legal sleeping capacity, unknown enforcement or zoning. | SF-01–05 |
| Compliance | OSTR and business registration, qualifying insurance, safety posting, recordkeeping, reporting, renewals, and applicable tax filings. | SF-04–06 |

Known scoped rule failures can support `likely_ineligible`. An ordinary property description and primary-residence checkbox do not establish the facts needed for a favorable assessment. Unknown material facts remain `manual_review_needed`; a checklist cannot substitute for reviewing them.

## Conflicts and unresolved details

- **Ellis Act:** The time qualification differs between SF-03 and agency summaries. Keep affected cases under review.
- **Special accommodations:** SF-01's broad SRO exclusion is qualified by SF-02's separate hotel arrangements. Do not label all such accommodations ineligible for every possible short-stay program.
- **Pending registration:** SF-02 provides a conditional agency pathway. A generic permit-status field cannot establish its prerequisites; review the application status and conditions.
- **Annual days:** The general 275-day standard and partial-year provision in SF-04 must be distinguished from the unhosted-night operational limit in SF-05. Do not derive residency simply by subtracting reported rental days from 365.
- **Concurrent occupancy wording:** SF-01 refers to five distinct renters at one time, while SF-05 refers to five individual short-term rental reservations. Do not silently equate renters, reservations, or total guests; review the actual arrangement.
- **Capacity and inspections:** No universal guest-count limit or universal recurring inspection interval was verified for this prototype. Preserve property-specific review; do not treat this research gap as absence of a requirement.
- **Fees:** SF-04 permits fee adjustments, while the agency FAQ quotes a current fee. Avoid hardcoding fees without a separately verified schedule.

## Legislative check, 2026-11-03

Not cited by any rule; the cited entries and their dates are unchanged. A site-restricted search of sfplanning.org, sf.gov, sfbos.org, sfgov.legistar.com and sftreasurer.org found no 2025–2026 ordinance amending Administrative Code Chapter 41A. The most recent Chapter 41A amendments found were earlier ordinances (for example, No. 89-17). The search is not exhaustive; a Legistar file search for "41A" is the recommended follow-up before the next re-verification.
