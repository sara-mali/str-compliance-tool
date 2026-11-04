# Boston — STR source log

Research date: **2026-09-29**. Status: source-backed Boston profile in use; rule links and text were rechecked against the official city and state pages below. Informational research only, not legal advice or permission to operate.

Proposed scope: ordinary residential rentals for fewer than 28 consecutive calendar days in Boston, Massachusetts. State tax definitions have a different duration boundary. Specialized accommodations and uncertain legal classifications require review.

## Sources reviewed

<a id="bos-01"></a>

### BOS-01 — Short-Term Rentals

- **Publisher:** City of Boston Inspectional Services Department (ISD).
- **Official URL reviewed:** [Short-Term Rentals](https://content.boston.gov/departments/inspectional-services/short-term-rentals).
- **Accessed:** 2026-09-29. This is the public Boston.gov content host returned by search; the canonical `www.boston.gov` page did not render readable content in the research tool.
- **Topic:** Program categories, eligible property types, municipal process.
- **Paraphrase:** The program covers owner-occupied condominiums and one-, two-, and three-family properties; for two-/three-family buildings the owner-occupant must own all units. The city describes Limited Share, Home Share, and Owner-Adjacent registrations, business certification after STR registration, and renewal obligations.
- **Automation:** Ownership and recognized categories can be modeled. Split apartment from condominium and ask building-unit count rather than using the existing combined option.
- **Missing facts / uncertainty:** The page retains an expired 2018–2019 transition discussion; do not encode it as a current exception. The city's eligibility lookup is described as non-definitive. An address or generic “apartment” answer cannot establish zoning or eligibility.

<a id="bos-02"></a>

### BOS-02 — Code § 9-14.2, Definitions

- **Publisher:** Boston Code of Ordinances on American Legal Publishing. BOS-01 links municipal-code provisions on the same publisher; the current code was read instead of relying on an unreadable ordinance PDF.
- **Official code URL:** [§ 9-14.2 Definitions](https://codelibrary.amlegal.com/codes/boston/latest/boston_ma/0-0-0-6354).
- **Accessed:** 2026-09-29; publisher labels this edition 2026 S-2.
- **Topic:** Ownership, residence, categories, occupancy limits.
- **Paraphrase:** Operators are natural-person owners. Primary residence means nine months in a 12-month period, using the specified past/future residence evidence. Limited Share requires the operator's presence and a reserved bedroom; limits are three guest bedrooms or six guests, whichever is less. Home Share specifies five bedrooms or ten guests, whichever is less. Owner-Adjacent involves one secondary unit in a qualifying two-/three-family dwelling owned by the resident operator.
- **Automation:** Known non-owner status can fail within ordinary program scope. Apply category-specific guest ceilings only after classifying the rental.
- **Missing facts / uncertainty:** Preserve the bedroom/guest wording; do not invent a two-guests-per-bedroom formula. Owner-Adjacent is an exception to requiring the offered unit itself to be the primary residence. Bedroom capacity and category remain unresolved with the minimum form.

<a id="bos-03"></a>

### BOS-03 — Code § 9-14.4A, Ineligible Residential Units

- **Publisher:** Boston municipal code, reached from its Chapter IX index.
- **Official code URL:** [§ 9-14.4A](https://codelibrary.amlegal.com/codes/boston/latest/boston_ma/0-0-0-6376).
- **Accessed:** 2026-09-29.
- **Topic:** Housing restrictions, problem properties, violation history.
- **Paraphrase:** Exclusions include income-restricted/assisted units, applicable legal prohibitions, designated problem or public-nuisance properties (including specified owner-related cases), and the stated repeated-violation conditions within six months.
- **Automation:** A confirmed applicable exclusion can support `likely_ineligible`; unknown restriction or enforcement history requires `manual_review_needed`.
- **Missing facts / uncertainty:** The user's ownership and permit answers do not establish these conditions. No property or owner records were queried. Do not infer a clean history from the absence of an address.

<a id="bos-04"></a>

### BOS-04 — Code § 9-14.4B, Residential Units Not Subject to Certain Provisions of this Chapter

- **Publisher:** Boston municipal code.
- **Official code URL:** [§ 9-14.4B](https://codelibrary.amlegal.com/codes/boston/latest/boston_ma/0-0-0-6383).
- **Accessed:** 2026-09-29.
- **Topic:** Lodging-house/B&B provisions and contractual stay exceptions.
- **Paraphrase:** Certain lodging houses and B&Bs with qualifying licenses/certificates at the ordinance's effective date remain subject to registration with specified exceptions. Qualifying hospital contracts and qualifying institutional/business arrangements have separate exclusions; the latter requires at least a ten-day stay and the stated contract parties.
- **Automation:** Route claimed exceptions to `manual_review_needed`.
- **Missing facts / uncertainty:** Neither a “B&B” label nor a ten-day stay alone establishes an exception. Historical licenses, occupancy documents, and actual contracts require review. These cases must be screened before applying ordinary residential exclusions.

<a id="bos-05"></a>

### BOS-05 — Code § 9-14.5, Requirements for Short-Term Rentals

- **Publisher:** Boston municipal code.
- **Official code URL:** [§ 9-14.5](https://codelibrary.amlegal.com/codes/boston/latest/boston_ma/0-0-0-6389).
- **Accessed:** 2026-09-29.
- **Topic:** Days offered, concurrent units, governing documents, safety, inspections, records.
- **Paraphrase:** The three categories may be offered for the stated 365 days, but only one whole-unit listing at a time. Operators must comply with governing documents and applicable codes, resolve outstanding violations, and meet applicable rental inspection requirements. An absent operator needs a local responder available within two hours. The section requires three-year records, listing registration numbers, fire-safety information, and notice within 30 days to residential abutters within 300 feet.
- **Automation:** Supported checklist items; no blanket 90-day cap. Concurrent listings and violations require additional questions or review.
- **Missing facts / uncertainty:** The permission to offer a unit throughout the year does not waive residency requirements. Do not subtract nine months from a year to manufacture a rental cap. Inspection applicability under § 9-1.3 was not determined for an individual property; do not invent a universal inspection frequency.

<a id="bos-06"></a>

### BOS-06 — Code § 9-14.6, Short-Term Rental Registration Process; Certifications; Fee

- **Publisher:** Boston municipal code.
- **Official code URL:** [§ 9-14.6](https://codelibrary.amlegal.com/codes/boston/latest/boston_ma/0-0-0-6407).
- **Accessed:** 2026-09-29.
- **Topic:** ISD registration, renewal, ownership transfer.
- **Paraphrase:** Operators register with ISD for a one-year term, normally the calendar year or another commissioner-designated 12-month period. Registration is tied to operator and unit and does not automatically transfer on sale; a new operator must register.
- **Automation:** Registration and renewal checklist. Distinguish none, pending, valid, expired, and suspended/revoked status; possession of a number is not proof of current validity.
- **Missing facts / uncertainty:** The app will not verify registrations against live records. A missing registration is a pending requirement only when other eligibility questions are resolved; it cannot make an otherwise uncertain property appear eligible.

<a id="bos-07"></a>

### BOS-07 — Massachusetts General Laws c. 175, § 4F

- **Publisher:** Massachusetts General Court.
- **Official URL:** [Liability insurance and notice requirements](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleXXII/Chapter175/Section4F).
- **Accessed:** 2026-09-29; public statutory text read without signing in.
- **Topic:** STR liability insurance and insurer notification.
- **Paraphrase:** Operators must maintain at least $1 million in qualifying liability coverage per STR unless the hosting platform provides equal or greater coverage. Coverage must protect the specified operator, owners, and tenants. Operators must notify their homeowners/renters insurer of intended STR operation.
- **Automation:** Clear insurance and notification checklist items.
- **Missing facts / uncertainty:** A platform name or ordinary homeowners policy does not prove sufficient coverage for every booking. Policy terms need verification. The broader state definition does not authorize a rental disallowed by Boston.

<a id="bos-08"></a>

### BOS-08 — Massachusetts General Laws c. 64G, § 3

- **Publisher:** Massachusetts General Court.
- **Official URL:** [Room occupancy excise](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleIX/Chapter64G/Section3).
- **Accessed:** 2026-09-29.
- **Topic:** State room excise, small-rent and limited-day provisions.
- **Paraphrase:** The statute imposes room occupancy excise and provides a narrowly conditioned exception for STRs transferred for no more than 14 days annually, requiring prior state registration and an annual declaration. Reaching 15 days or failing the prerequisites creates liability including the earlier days.
- **Automation:** Tax review checklist; do not exempt someone solely because their estimated annual days are 14 or fewer.
- **Missing facts / uncertainty:** Total tax includes provisions outside this section; no combined Boston tax rate was verified. Income, booking arrangements, declaration status, and other fees/exemptions are not captured. Tax liability is separate from municipal eligibility.

<a id="bos-09"></a>

### BOS-09 — Massachusetts General Laws c. 64G, § 1

- **Publisher:** Massachusetts General Court.
- **Official URL:** [Room occupancy definitions](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleIX/Chapter64G/Section1).
- **Accessed:** 2026-09-29.
- **Topic:** State tax duration and accommodation definitions.
- **Paraphrase:** Taxable “occupancy” for an STR uses a period of not more than 31 consecutive calendar days. The statute separately defines accommodation and operator categories.
- **Automation:** Keep municipal and tax duration checks separate.
- **Missing facts / uncertainty:** Boston's under-28-day municipal definition must not be reused as a state tax exemption. Stays outside the municipal prototype scope should receive review or an explicit out-of-scope explanation, never a favorable STR assessment.

<a id="bos-10"></a>

### BOS-10 — Massachusetts General Laws c. 62C, § 67

- **Publisher:** Massachusetts General Court.
- **Official URL:** [Registration applications](https://malegislature.gov/Laws/GeneralLaws/PartI/TitleIX/Chapter62C/Section67).
- **Accessed:** 2026-09-29.
- **Topic:** State operator registration procedure referenced by BOS-08.
- **Paraphrase:** The section provides the application mechanism for operators seeking registration under the room occupancy chapter, separately from municipal licensing.
- **Automation:** Separate state tax-registration checklist entry, subject to the applicable operator requirements.
- **Missing facts / uncertainty:** A city STR number is not evidence of state tax registration. Procedural detail and filing dates should be confirmed with the Department of Revenue rather than guessed from the city's process.

## Access limitations and excluded material

The following official resources were located or attempted on **2026-09-29**, but their bodies were not readable through the research tool. Their search summaries were **not** used to establish rules:

| Official title and direct URL | Topic intended | Outcome / automation decision |
| --- | --- | --- |
| [An Ordinance Allowing Short-Term Residential Rentals in the City of Boston](https://www.boston.gov/sites/default/files/document-file-08-2018/short-term_rental_ordinance.pdf) | Enacted city ordinance linked by BOS-01 | Returned no readable PDF body; use the directly reviewed current code sections above. No independent paraphrase or rule from this file. |
| [Short-Term Rental Insurance — Massachusetts Division of Insurance](https://www.mass.gov/info-details/short-term-rental-insurance) | State insurance guidance | Retrieval error; BOS-07 supplies directly reviewed statutory authority. No rule based solely on the search excerpt. |
| [Room Occupancy Excise Tax — Massachusetts Department of Revenue](https://www.mass.gov/info-details/room-occupancy-excise-tax) | Rates, fees, filing and collection guidance | Retrieval error; BOS-08–10 establish limited statutory facts. Combined rates, local assessments, filing detail, and platform arrangements remain unresolved. |

No login, bypass, or bulk scraping was used. Earlier proposed ordinances and citizen-submitted 311 complaints were not treated as enacted rules. American Legal is used for the city's published code text, not publisher commentary; its warning about possible lag behind adopted legislation remains relevant.

## Proposed implementation decisions

| Category | Candidate treatment | Evidence |
| --- | --- | --- |
| Hard eligibility | Ownership; category-dependent residence and host presence; explicit category guest ceilings; confirmed applicable housing exclusions. | BOS-02–03 |
| Manual review | Unclassified rental category, possible Owner-Adjacent arrangement, missing bedroom facts, special exceptions, zoning/occupancy, governing restrictions, and enforcement history. | BOS-01–05 |
| Compliance | City registration, business certificate, safety/inspection duties as applicable, records/notices, insurance, state tax registration and tax review. | BOS-01, BOS-05–10 |

These are product recommendations. The minimum questionnaire does not establish a complete Boston eligibility case. In particular, `is_primary_residence = false` must not automatically fail every Boston property: the Owner-Adjacent pathway must first be resolved. Missing material facts require `manual_review_needed`.

No direct contradiction was found in the core ownership and registration requirements. Unresolved matters include interpreting the bedroom/guest limit for a particular floor plan, Owner-Adjacent occupancy capacity, application of property-specific inspections, and reconciling whole-year offering language with residence facts. Do not turn any of these into an invented numeric rule.

## Legislative check, 2026-11-03

Not cited by any rule; the cited entries and their dates are unchanged. A site-restricted search of boston.gov, malegislature.gov and mass.gov found no 2025–2026 amendment to Code §§ 9-14.1–9-14.13. The Council's 2025 hearing order on STR oversight and enforcement (https://www.boston.gov/sites/default/files/file/2025/10/STR%20Oversight_Hearing%20Order.pdf, docket 2025-1634) concerns enforcement, including misuse of medical-stay exemptions, and is not a rule change. The mass.gov page "RE109R25: Short Term Residential Vacation Rental" returned HTTP 403 and was not read; its relevance is unknown.
