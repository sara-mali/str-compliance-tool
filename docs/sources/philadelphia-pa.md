# Philadelphia, PA — STR source research

Research access date: **2026-10-14**. Registry ID: `us-4260000`. Research only; no supported or verified profile is asserted. **7 official sources reviewed**, including the city-linked published code. Counts exclude failed retrievals and search excerpts. See the [audit](../verification-audits/philadelphia-pa-audit.md).

### PHL-01 — Get a Limited Lodging Operator License

- **Publisher:** Philadelphia Department of Licenses and Inspections (L&I).
- **Official URL:** https://www.phila.gov/services/permits-violations-licenses/rent-or-sell-property/get-a-limited-lodging-operator-license/
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Primary-residence rentals of 30 consecutive days or less use this license. Tenth Council District applicants must own the property; eligible tenants elsewhere need owner authorization and an active underlying Rental License. Zoning approval, Commercial Activity License, tax registration, lead compliance, absence of outstanding violations, and initial/renewal inspections are described.
- **Current questionnaire/schema:** Residence, ownership, stay and generic permit fields provide partial inputs; distinct licenses and district facts are absent. Checklists are possible.
- **Uncertainty/manual review:** The form cannot establish district boundaries, lead status, inspections, title, tax clearance or license type.

### PHL-02 — Rent your property (short-term)

- **Publisher:** City of Philadelphia.
- **Official URL:** https://www.phila.gov/services/permits-violations-licenses/rent-or-sell-property/rent-your-property-short-term/
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Distinguishes limited lodging from visitor accommodations, the latter requiring a Rental License with hotel designation and appropriate zoning. Describes alarms, guest disclosures, residential-character restrictions and recordkeeping.
- **Current questionnaire/schema:** Separate category questions needed; `accommodation_type= residential` does not distinguish these uses. Duties can be checklist entries.
- **Uncertainty/manual review:** Introductory “fewer than 30” wording differs from PHL-01/05. Non-primary residence is not by itself proof of prohibition or permission.

### PHL-03 — Hotel Tax

- **Publisher:** Philadelphia Department of Revenue.
- **Official URL:** https://www.phila.gov/services/business-self-employment/business-taxes/hotel-tax/
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Page reports 8.5% city tax, monthly filing/payment by the 15th, and conditional booking-agent collection treatment. It describes a 31-consecutive-day exemption boundary and additional state-administered tax.
- **Current questionnaire/schema:** Tax checklist/review only; no transaction, exemption or remittance facts.
- **Uncertainty/manual review:** Its sidebar associates additional licensing with more than 90 nights; do not use that to override L&I's all-duration licensing guidance. Reported rates are source observations, not an implemented or guaranteed current combined rate. Reconcile enacted tax amendments before drafting calculations.

### PHL-04 — Short-Term Rental FAQ, revision September 2025

- **Publisher:** Philadelphia L&I.
- **Official URL:** https://www.phila.gov/media/20250924082427/PZ_003_FAQ-Limited-Lodging-Rev-9.25.pdf
- **Accessed:** 2026-10-14; PDF narrative and extracted table text read; graphical flowcharts not relied upon.
- **Supported requirements:** Zoning permission precedes licensing; limited lodging uses a licensed booking agent and displays its license number. Building permits/certificates depend on occupancy configuration; a duplex's nonresident unit follows a different pathway.
- **Current questionnaire/schema:** Checklists possible; building-use history, legal unit configuration, approved occupancy and booking-agent status are absent.
- **Uncertainty/manual review:** FAQ 7's mixed-duration permit combination needs L&I clarification. Simplified “at least half” residence wording elsewhere in the FAQ must not replace the code's precise definitions. No blanket occupancy or room ceiling is inferred from its building-permit table.

### PHL-05 — Philadelphia Code § 14-604(13), Limited Lodging

- **Publisher:** City code on American Legal Publishing, directly linked by PHL-02; government code text, not publisher commentary.
- **Official URL:** https://codelibrary.amlegal.com/codes/philadelphia/latest/philadelphia_pa/0-0-0-292789
- **Accessed:** 2026-10-14; readable 2026 code text.
- **Supported requirements:** Limited lodging covers no more than 30 consecutive days. Owner primary-resident status includes homestead-exclusion entitlement; tenants need more-than-half-year domicile and written permission. The occupancy restriction concerns unrelated persons including residents, not simply paying guests. Residential accessory use, alarms, notices and one-year records are specified.
- **Current questionnaire/schema:** `stay_length <= 30` is expressible after classification; residence/guest fields lack the defined facts. Remaining requirements need questions or review.
- **Uncertainty/manual review:** No inference from `guest_count <= 3`; household composition and lawful occupancy remain unresolved. Published code may lag amendments.

### PHL-06 — Home-sharing/Third-party Broker Rentals

- **Publisher:** Pennsylvania Department of Revenue.
- **Official URL:** https://www.pa.gov/agencies/revenue/resources/tax-types-and-information/sales-use-and-hotel-occupancy-tax/home-sharing
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Describes state hotel tax for stays under 30 days, 6% plus 1% for Philadelphia County, and registration/remittance depending on exclusive broker use and confirmed collection.
- **Current questionnaire/schema:** Checklist/review only; payment arrangements unavailable.
- **Uncertainty/manual review:** This page calls some broker collection voluntary; reconcile with PHL-07's mandatory booking-agent duties. Municipal and state duration boundaries must remain separate.

### PHL-07 — Hotel Occupancy Tax — Booking Agents

- **Publisher:** Pennsylvania Department of Revenue.
- **Official URL:** https://www.pa.gov/agencies/revenue/resources/tax-types-and-information/sales-use-and-hotel-occupancy-tax/hotel-occupancy-tax--booking-agents
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Describes collection on accommodation fees and room charges, booking-agent registration, separate local tax duties, and host registration for direct bookings. Distinguishes state-administered tax from locally administered hotel taxes.
- **Current questionnaire/schema:** Review/checklist only; no fee, channel or collection fields.
- **Uncertainty/manual review:** A platform listing or generic permit answer does not prove remittance. No exemption or combined tax calculation is proposed.

## Gaps

The city legislative history URL https://phila.legistar.com/LegislationDetail.aspx?FullText=1&GUID=1F3C1B17-2106-400A-AA15-4FB7AD140154&ID=4789067&Options=ID%7CText%7C returned a retrieval error; no rule relies on its search excerpt. Full licensing-code amendment reconciliation, zoning overlays, mixed-use approvals and current tax-amendment history remain follow-up work. No property lookup or portal submission was performed.
