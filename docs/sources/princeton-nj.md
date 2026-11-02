# Princeton, NJ — STR source research

Research access date: **2026-10-14**. Registry ID: `us-3460900`.
Research only; not a verified profile or a finding of legal eligibility. Registry and queue remain unchanged. **3 official sources reviewed** (readable source bodies, not search summaries). See the [research verification audit](../verification-audits/princeton-nj-audit.md).

### PRI-01 — Short-Term Rentals

- **Publisher:** Municipality of Princeton, Rental Housing Inspections.
- **Official URL:** https://www.princetonnj.gov/1772/Short-Term-Rentals
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Stays under 30 days require the municipal process. Guidance describes annual permits, inspection, at least $500,000 liability coverage, listing permit numbers, a door placard, two-year records, and a continuously available responder with a two-hour response time. It identifies a 3% local tax for qualifying transient accommodations.
- **Current questionnaire/schema:** `stay_length`, `permit_status`, and `insurance_confirmed` provide partial self-report inputs; operational duties can be pending checklists. They do not prove compliance.
- **Uncertainty/manual review:** The page's generalized residence language must be read with PRI-02's separate-unit and transition provisions. Inspection, capacity, parking, coverage terms and tax applicability are property-specific. No annual-night ceiling is inferred.

### PRI-02 — Ordinance 2025-20

- **Publisher:** Municipality of Princeton; PDF linked by PRI-01.
- **Official URL:** https://www.princetonnj.gov/DocumentCenter/View/22469/2025-20-Ordinance-PDF
- **Accessed:** 2026-10-14; PDF text read, particularly §§ 16-78–81, 16-88 and effective-date clause.
- **Supported requirements:** Authorized lessees need a tenancy of at least six months. Section 16-80 allows specified two-unit arrangements and ADUs with residence elsewhere on the qualifying property. Section 16-88 provides a conditional 36-month transition, with application within 30 days and prior use established within 180 days by rental or 30 consecutive days of advertising. The PDF records adoption December 8, 2025 and final publication December 12, 2025; tax commencement depends on Treasury transmittal.
- **Current questionnaire/schema:** Partial only. `ownership_status` and offered-unit `primary_residence` cannot establish these pathways. New category/lease/history inputs are needed; dates cannot be compared by the current predicate vocabulary.
- **Uncertainty/manual review:** Confirm transition eligibility and operative dates with the municipality. Open permits, municipal arrears, violations, legal dwelling classification and exemptions need review. Do not treat every non-primary offered unit as prohibited.

### PRI-03 — Taxes Imposed On Charges For The Rental Of Transient Accommodations

- **Publisher:** New Jersey Division of Taxation.
- **Official URL:** https://www.nj.gov/treasury/taxation/transientbuffer.shtml
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** State guidance distinguishes marketplace bookings and professionally managed units from other direct rentals. Its professional-management definition concerns ownership/control of three or more rented units during a calendar year. Sales tax, occupancy fees and other applicable taxes depend on that classification.
- **Current questionnaire/schema:** Tax-review checklist only; no booking-channel or portfolio facts exist.
- **Uncertainty/manual review:** No combined rate, exemption or platform-remittance conclusion is calculated. Resolve local commencement separately from state tax classification.

## Gaps and research limits

The attempted state URL https://www.nj.gov/treasury/taxation/transientaccommodations.shtml returned a retrieval error and is not evidence; PRI-03 was readable. No property records, portal submissions, Treasury transmittal record, or full zoning/housing-code reconciliation was reviewed. These are follow-up needs, not evidence of an exemption. Only government-hosted material supports the findings.
