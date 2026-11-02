# Austin, TX — STR source research

Research access date: **2026-10-14**. Registry ID: `us-4805000`. Research only; no supported/verified profile or finding of legal eligibility. **4 substantive official sources reviewed**; legislative index and unreadable documents are separately identified and excluded. See the [audit](../verification-audits/austin-tx-audit.md).

### AUS-01 — Short-Term Rentals

- **Publisher:** Austin Development Services.
- **Official URL:** https://www.austintexas.gov/development-services/short-term-rentals
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Under-30-day rentals need licensing within full/limited-purpose jurisdiction; ETJ treatment differs. Guidance reports two-year licenses and tenant operation with landlord permission. Single-family operators face two-unit/site and 1,000-foot spacing conditions; mixed-use and multifamily limits use different percentages. Local-contact response, notices and information packets are required. Owners still report quarterly when platforms remit city tax, including zero reports where applicable.
- **Current questionnaire/schema:** `stay_length` and `permit_status` partially fit. Jurisdiction, site classification, ownership portfolios, distances and percentages cannot be established or calculated by current fields/predicates.
- **Uncertainty/manual review:** Confirm exact ownership aggregation, denominators, spacing and exceptions in operative text. Removed application requirements for occupancy-certificate/insurance proof do not establish physical safety or absence of other duties. Do not reuse historical Type 1/2/3 rules.

### AUS-02 — Hotel and Short Term Rentals

- **Publisher:** City of Austin, Austin Finance Online.
- **Official URL:** https://financeonline.austintexas.gov/afo/account_services/hotel/
- **Accessed:** 2026-10-14; public HTML read, no login.
- **Supported requirements:** City HOT collection/remittance applies in full-purpose jurisdiction. Platforms accepting payment collect for operators. Full- and limited-purpose properties require an operating license. The STR definition excludes certain extensions of existing longer leases and rentals between sale parties.
- **Current questionnaire/schema:** Tax/license checklists fit; jurisdiction, payment channel and contractual exclusions need additional facts.
- **Uncertainty/manual review:** An Austin mailing address does not establish jurisdiction. The page contains older code references and an apparent missing negation in its hospital definition; do not encode that wording or infer exemptions. Reconcile with current ordinance text.

### AUS-03 — Hotel Occupancy Tax FAQs

- **Publisher:** Texas Comptroller of Public Accounts.
- **Official URL:** https://comptroller.texas.gov/taxes/hotel/faq.php
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Describes state hotel tax for qualifying short stays and collection agreements with platforms. Direct bookings or noncollecting platforms leave collection/remittance with the owner. State and local duties require separate consideration; exemptions need supporting facts.
- **Current questionnaire/schema:** Tax-review checklist only; no rates, receipts, agreements or exemption evidence are collected.
- **Uncertainty/manual review:** City platform obligations do not establish state compliance or county treatment. No combined rate or automated tax exemption is proposed.

### AUS-04 — Update on Short-term Rental Program, April 30, 2026 memorandum

- **Publisher:** Austin Development Services, memorandum to Mayor and Council.
- **Official URL:** https://services.austintexas.gov/edims/document.cfm?id=472516
- **Accessed:** 2026-10-14; PDF text read.
- **Supported observation:** Identifies 2025 zoning, licensing and platform-tax ordinances and September 2025 replacement of Chapter 4-23. Staff did not recommend a provisional license; the memo describes pausing enforcement solely for unlicensed operation while applications are under review.
- **Current questionnaire/schema:** `permit_status=pending` can identify review, not authorization. This administrative memo is not a substitute for ordinance conditions.
- **Uncertainty/manual review:** Confirm whether the practice remains current and applies to the application. Enforcement discretion is not a license or favorable eligibility result. Historical fee and launch estimates must not become current rules.

## Official document gaps and access outcomes

Accessed 2026-10-14:

- [September 11, 2025 Council meeting, item 12](https://www.austintexas.gov/council/2025/20250911-reg): readable legislative index links executed Ordinance 20250911-012 separately from drafts. Used only for provenance, not counted as a substantive rule source.
- https://services.austintexas.gov/edims/document.cfm?id=459690 — executed ordinance linked by the agency/index; timed out, then returned a retrieval error on a single follow-up. Its search excerpt and draft versions were not used as authority.
- https://library.municode.com/tx/austin/codes/code_of_ordinances?nodeId=TIT4BUREPERE_CH4-23SHRMRE — city-linked current chapter returned no readable text.
- https://library.municode.com/tx/austin/codes/code_of_ordinances/469236?nodeId=TIT25LADE_CH25-2ZO_SUBCHAPTER_CUSDERE_ART4ADRECEUS_SPCRESHRMREUS — agency ordinance link returned no readable text; do not assume this versioned zoning link is current.
- https://statutes.capitol.texas.gov/Docs/TX/htm/TX.156.htm — Comptroller-linked tax statute returned a navigation shell, not the chapter text.

Follow-up: operative amended ordinance, current code, transitional/exception provisions, legal site/unit classification, affordable-housing/private restrictions, and property-specific county/tax jurisdiction. No jurisdiction map lookup, property inspection, portal submission, restriction bypass or tax calculation was performed.
