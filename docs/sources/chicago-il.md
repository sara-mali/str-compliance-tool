# Chicago, IL — STR source research

Research access date: **2026-10-14**; legislative-history update **2026-11-03** (see the final section). No profile drafted: current code text was unreadable on 2026-11-03. Registry ID: `us-1714000`. Research only; no supported/verified profile or property conclusion. **11 substantive official sources reviewed**: eight published municipal-code sections, one county page and two state pages. Navigation indexes, failed requests and search excerpts are excluded. See the [audit](../verification-audits/chicago-il-audit.md).

Municipal entries below use Chicago's published code on American Legal Publishing, edition displayed as 2026 S-74. The [City Clerk's Municipal Code page](https://www.chicityclerk.com/about-city-government-chicago-city-council/municipal-code) was opened on 2026-10-14 and confirms the publisher link (provenance/navigation only, excluded from the substantive-source count). They are municipal legislative text, not publisher commentary; the publisher warns that adopted amendments may not yet be reflected.

### CHI-01 — § 4-14-010, Definitions

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2611530
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Primary residence involves at least 245 days of daily residence in the calendar year. Shared housing is a distinct category, excluding specified specialized accommodations, conversion units and certain coach houses.
- **Current questionnaire/schema:** Generic `primary_residence` and `property_type` lack these definitions; new category/residency questions needed.
- **Uncertainty/manual review:** Do not derive a rental-night ceiling by subtracting residence days from a year. Attached buildings and legal unit classification require review.

### CHI-02 — § 4-14-020, Shared housing unit registration

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2611567
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Each unit needs registration and an assigned number before advertising or booking; pending registration is insufficient. Annual renewal, nontransferability and zoning/prohibited-building/restricted-zone review are specified.
- **Current questionnaire/schema:** `permit_status` can support a self-reported checklist; separate registration category and current agency determination are absent.
- **Uncertainty/manual review:** A number does not independently establish continuing approval, host/unit match or lawful location.

### CHI-03 — § 4-14-060, Rental requirements and restrictions

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2611638
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Requires lawful residential units with no more than six sleeping rooms and compliance with landlord/association restrictions. Residence and unit-count rules differ for single-family, two-to-four-unit and larger buildings. Larger-building shared/vacation units are limited by six units or one quarter of units, whichever is less. Military, adjustment and historical-license exceptions affect specified smaller-building rules.
- **Current questionnaire/schema:** Building inventory, room count and exception status are absent; percentage arithmetic is unsupported.
- **Uncertainty/manual review:** Review rounding under § 4-14-105, other operators' units, adjustments and historical status before encoding any density rule. Generic apartment/condominium answers are insufficient.

### CHI-04 — § 4-14-040, Legal duties

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2611594
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Listing disclosures, registration display, cleaning, alarms, local-contact and evacuation postings, three-year guest records and applicable tax compliance are specified.
- **Current questionnaire/schema:** Pending checklist entries fit; actual completion is not captured.
- **Uncertainty/manual review:** Food service can add requirements. Do not collect guest records or contact identities in this tool.

### CHI-05 — § 4-14-050, Unlawful acts

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2611622
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Occupancy depends on guest rooms, specified child exclusions and building capacity. The text restricts stays under two consecutive nights and rental-start frequency, subject to later joint rulemaking. It prohibits overlapping bookings and addresses restricted zones, conversion units and post-May-1-2021 coach houses.
- **Current questionnaire/schema:** `stay_length` could express a night threshold only after rulemaking review; hourly intervals, counted persons, room arithmetic and bookings are absent.
- **Uncertainty/manual review:** Do not hard-code a current two-night denial without checking implementing rules. Total `guest_count` does not implement the occupancy formula.

### CHI-06 — § 4-13-260, Ineligibility — Listing on platform by a provider prohibited when

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2611445
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Lists nuisance/enforcement, zoning, host-person, building prohibition and restricted-zone conditions, including legally established-use treatment.
- **Current questionnaire/schema:** Manual review only with present fields; no relevant agency/history inputs.
- **Uncertainty/manual review:** Current building/zone records and exceptions must be checked by a person. No absence-of-violations inference from registration.

### CHI-07 — § 4-6-300, Vacation rentals

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2610323
- **Accessed:** 2026-10-14; definition and application provisions read; not an exhaustive audit of the section.
- **Supported requirements:** Defines a separate regulated vacation-rental licensing pathway and exclusions, distinct from registered shared housing.
- **Current questionnaire/schema:** New licensing-category input required; `rental_type=entire_home` does not establish this legal category.
- **Uncertainty/manual review:** Complete vacation-rental and operator-license requirements need separate review before covering those pathways. Do not apply shared-housing predicates universally.

### CHI-08 — § 3-24-060, Tax return to be filed

- **Publisher:** Municipal Code of Chicago.
- **Official URL:** https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2606104
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** City hotel-tax filing and payment duties are distinct; subsection B supersedes the earlier monthly-return language for later periods through cross-referenced annual-return/payment provisions.
- **Current questionnaire/schema:** Tax review/checklist only.
- **Uncertainty/manual review:** Review controlling cross-references, surcharge provisions and current finance guidance before specifying filing dates or total rates. No blanket monthly filing statement or combined rate is proposed.

### CHI-09 — Hotel Tax

- **Publisher:** Cook County Department of Revenue.
- **Official URL:** https://www.cookcountyil.gov/service/hotel-tax
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** County registration/return process includes additional-site reporting; page flags December 2023 ordinance amendments.
- **Current questionnaire/schema:** County-tax checklist possible; sites, accounts and taxable transactions absent.
- **Uncertainty/manual review:** County liability and exemptions require review of the applicable ordinance and transaction. No inference that state/platform collection satisfies county obligations.

### CHI-10 — Publication 106, Hotel Operators' Occupation Tax

- **Publisher:** Illinois Department of Revenue (IDOR), HTML revision August 2026.
- **Official URL:** https://tax.illinois.gov/research/publications/pubs/hotel-operators-occupation-tax.html
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** State and specified Chicago-area taxes are administered by IDOR. Direct bookings and qualifying marketplace transactions have different registration/remittance treatment. Marketplace certificates and records matter.
- **Current questionnaire/schema:** Tax review/checklist only; booking channels and collection facts absent.
- **Uncertainty/manual review:** State-administered Chicago-area taxes are not all city/county taxes. No combined rate or exemption inferred.

### CHI-11 — FY 2026-33, Hotel Operators' Occupation Tax Changes, Effective July 1, 2026

- **Publisher:** IDOR.
- **Official URL:** https://tax.illinois.gov/research/news/fy-2026-33-news.html
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Describes removal of the 200-transaction threshold and marketplace-facilitator treatment at the specified $100,000 threshold, including qualifying STR hosting platforms.
- **Current questionnaire/schema:** No marketplace revenue or legal-role inputs; manual tax review.
- **Uncertainty/manual review:** Earlier re-renter guidance must not be treated as the current collection framework. This is not a host revenue exemption.

## Gaps and access failures

On 2026-10-14, https://www.chicago.gov/city/en/depts/bacp/supp_info/sharedhousing.html returned a retrieval error. An attempted clerk route https://www.chicityclerk.com/legislation-records/municipal-code returned 404. Code URL https://codelibrary.amlegal.com/codes/chicago/latest/chicago_il/0-0-0-2606111 also failed; its search excerpt was not used as tax authority. Chapter 4-16 and 3-24 navigation indexes were inspected but are not counted as substantive sources.

Current agency process, full vacation-rental/operator licensing, minimum-stay implementing rules, insurance provisions, code amendments, tax surcharges, and live building/zone restrictions need follow-up. No property records or restricted systems were queried; no bypass was attempted.

## Legislative history and access check, 2026-11-03

Not cited by any rule; this section records what was checked so the next drafting pass starts from current law.

- **Access:** the code pages above (codelibrary.amlegal.com) and BACP guidance PDFs on www.chicago.gov returned **HTTP 403** on 2026-11-03. No workaround was attempted. The CHI-01–CHI-08 code entries therefore cannot be re-dated and no Chicago profile was drafted.
- **Official source used:** the City Clerk's eLMS public API (https://api.chicityclerkelms.chicago.gov, documented at /swagger.json). Matter records and signed-ordinance attachments are hosted by the Clerk.
- **Enacted Chapter 4-14 / shared-housing ordinances found** (status and final action read from eLMS):
  - O2016-5111 — passed 2016-06-22: base shared housing and vacation rental regulation (Titles 2, 3, 4, 17).
  - SO2016-8627 — passed as substitute 2017-02-22: legal duties for B&Bs, vacation rentals and shared housing units (Chs. 4-6, 4-13, 4-14).
  - O2018-4988 — passed 2018-07-25: § 3-24-030 surcharge for vacation rentals and shared housing units.
  - SO2020-3986 — passed 2020-09-09: licensing fees and operating regulations for shared housing (Chs. 4-5, 4-6, 4-13, 4-14, 4-16, 4-17).
  - O2021-921 — passed 2021-03-24: moved full-force dates for certain registered-shared-housing requirements to June 1, 2021.
  - O2024-0013531 — passed 2025-01-15: § 17-13-1003-M allows shared housing units in nonconforming owner-occupied dwelling units in M districts.
  - **SO2024-0013637 — passed 2025-05-21**: amends §§ 4-13-240 (intermediary reports become monthly; aldermanic reports quarterly), 4-13-260 (ineligibility conditions), 4-14-020(b)(5) (registration disclosure of whether the unit is the host's primary residence) and 4-14-040 (listing duties), among others. The signed copy is a scanned image; underlined insertions and struck deletions did not extract, so its full effect was **not** determined.
- **Not law:** O2020-3457, O2022-2967 and O2023-1017 show "Failed to Pass" (filed 2023-05-24/25).
- **Pending:** O2025-0021710 (shared-housing license fees, §§ 4-5-010, 4-14-100) is in committee; the 2027 Revenue Ordinance (O2026-0029643) and 2027 Code Corrections (O2026-0029649) amend Titles 3 and 4 and are in committee.
- **Address-dependent restrictions are active:** many precinct-level "Restricted Residential Zone" designations prohibiting additional shared housing passed in 2026 (for example 31st Ward precincts, O2026-0028773–28807, final 2026-10-14). SR2025-0021045 put a 26th Ward shared-housing question on the **November 3, 2026** ballot.

**Next step:** obtain the current codified §§ 4-14-010–4-14-060 and the BACP registration guide/rules (e.g., saved by a person from a browser), re-date CHI entries, then draft. Precinct restrictions must be a standing manual review.
