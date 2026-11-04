# Philadelphia, PA — STR source research

Research access date: **2026-11-03** (initial research 2026-10-14). Registry ID: `us-4260000`.
Status: **profile in use** (`app/data/municipalities/philadelphia.json`, `"verified": true` on 2026-11-03 after the project owner's source review). Not a finding of legal eligibility. Open manual-verification items remain listed below and in the draft notes. See the [2026-10-14 research audit](../verification-audits/philadelphia-pa-audit.md) and the [2026-11-03 draft notes](../audits/philadelphia-pa-draft-notes.md).

Proposed scope: ordinary residential stays of **fewer than 30 consecutive days**, with a 30-day stay held for review because sources differ on whether 30 days is included (PHL-01/PHL-04 "30 consecutive days or less"; PHL-02 "fewer than 30 days"). Rules cite only entries re-read on 2026-11-03. PHL-05 (code text) could not be re-read and is **not cited**.

## Sources reviewed

<a id="phl-01"></a>

### PHL-01 — Get a Limited Lodging Operator License

- **Publisher:** Philadelphia Department of Licenses and Inspections (L&I).
- **Official URL:** https://www.phila.gov/services/permits-violations-licenses/rent-or-sell-property/get-a-limited-lodging-operator-license/
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** For owners living in the property as their primary residence and for eligible tenants with signed leases. Rentals are limited to "30 consecutive days or less". **Tenth Council District:** a primary resident there must also own the property. Owners prove ownership by deed, settlement sheet or OPA record. Tenants need a current signed lease, a signed owner statement authorizing STR, and an active Rental License as part of the lease. Requirements: Business Income and Receipts Tax account, Commercial Activity License, Zoning Permit for limited lodging, lead-free/lead-safe certification, no outstanding L&I violations, current on City taxes, and a virtual or on-site inspection before issuance and renewal. Fee $150 (including a $20 nonrefundable application fee); annual renewal $150; 1.5% monthly surcharge if renewed 60+ days late. Cites Philadelphia Code § 9-3909.
- **Current questionnaire/schema:** `ownership_status`, `stay_length`, `permit_status`, and new Philadelphia fields for use category, owner homestead and tenant domicile.
- **Uncertainty/manual review:** The tool cannot determine council districts; the Tenth District rule is a standing review for tenants.

<a id="phl-02"></a>

### PHL-02 — Rent your property (short-term)

- **Publisher:** City of Philadelphia.
- **Official URL:** https://www.phila.gov/services/permits-violations-licenses/rent-or-sell-property/rent-your-property-short-term/
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** STRs are rentals "for fewer than 30 days at a time". **Limited Lodging** applies when the property has a primary resident. **Visitor Accommodation** applies when it does not and operates like a hotel. All operators need a Commercial Activity License, a Zoning Permit for the applicable use, and either a Limited Lodging Operator License or a Rental License with hotel designation. Smoke alarms in each bedroom, the hallway near bedrooms and on each floor including basements. CO alarms within 15 ft of every bedroom entrance or bed. Give renters trash/recycling days and the owner's or designee's contact. Visitors only between 8 a.m. and midnight; no excessive noise. Limited lodging cannot accommodate **more than three people (including the owner and renters) who are not related** by blood, marriage, life partnership, adoption or foster-child status. No lodging signs; the house must still resemble a private residence. Keep records for one year of primary-residence status, rental dates and guest numbers. Pay the City Hotel Tax monthly at 8.5%.
- **Current questionnaire/schema:** The unrelated-persons limit can be asked as an aggregate yes/no without collecting relationships. Other duties are checklists.
- **Uncertainty/manual review:** "Fewer than 30 days" conflicts with PHL-01/PHL-04 "30 consecutive days or less"; a 30-day stay is routed to review.

<a id="phl-03"></a>

### PHL-03 — Hotel Tax

- **Publisher:** Philadelphia Department of Revenue.
- **Official URL:** https://www.phila.gov/services/business-self-employment/business-taxes/hotel-tax/
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** 8.5% of the amount paid by the guest, plus Pennsylvania's separate 7% (15.5% total), for temporary lodging including private homes. Stays of 31 or more consecutive days are exempt, as are specified government-employee and diplomatic stays. Due the 15th of each month for the prior month. If a booking agent has an agreement to collect and remit, the operator need not file separately.
- **Current questionnaire/schema:** Checklist and review only.
- **Uncertainty/manual review:** The page says rentals of "more than 90 nights a year" need additional licenses (a Use Registration Permit, and for non-primary residences a rental license). That conflicts with L&I's all-duration licensing (PHL-01, PHL-04) and is not used to relax any rule.

<a id="phl-04"></a>

### PHL-04 — Short-Term Rental FAQ, revision September 2025

- **Publisher:** Philadelphia L&I (PZ_003_FAQ, Rev 9.2025).
- **Official URL:** https://www.phila.gov/media/20250924082427/PZ_003_FAQ-Limited-Lodging-Rev-9.25.pdf
- **Accessed:** 2026-11-03; 7-page PDF text extracted locally; flowchart graphics not readable or relied upon.
- **Supported requirements:**
  - Bill No. 210081 (2021) requires operators to give booking agents a valid L&I license before a unit can be advertised. No unit may be offered for less than 30 days without the necessary permits and licenses.
  - A zoning permit is required "for any amount of time".
  - The primary resident is either (1) a natural person who owns and lives in the unit and is entitled to a homestead exemption for it, or (2) a natural-person renter who lives in the unit as primary domicile for more than half the year and is authorized in writing by the owner to provide limited lodging.
  - Limited Lodging (primary resident; no rental over 30 consecutive days for any visitor) is an accessory use requiring a Household Living zoning permit (14-604(13)). Visitor Accommodations (14-601(7)(n)) is a commercial use not permitted in lower-density residential districts.
  - A Limited Lodging operator must live in the unit more than half the year (or, in the 10th Councilmanic District, own the property), use only a licensed booking agent to advertise, display the license number in advertisements, and pass inspections for issuance and renewal. Visitor Accommodations need a Rental License for Hotel use.
  - FAQ 7: leasing a room 30+ days while listing STRs needs both the Household Living and Visitor Accommodations zoning permits and a Rental License plus a Limited Lodging license.
  - FAQ 8: in an owner-occupied duplex, the unit the owner does not live in follows the Visitor Accommodations / Hotel rental license path.
  - FAQ 10: whether a building permit or CO is needed depends on configuration, owner occupancy, five rooms / ten occupants, and buildings with three or more units.
  - FAQ 11: an L&I permit "does not negate any prohibitions within your lease, HOA agreement or similar contract".
- **Current questionnaire/schema:** The primary-resident definitions are expressible as self-reports. Zoning, building configuration and private restrictions are standing reviews.
- **Uncertainty/manual review:** The FAQ's simplified "at least half of the year" (FAQ 1) differs slightly from "more than half"; the definition wording is used. The FAQ disclaimer says it is guidance subject to change.

<a id="phl-05"></a>

### PHL-05 — Philadelphia Code § 14-604(13), Limited Lodging

- **Publisher:** City code on American Legal Publishing, linked by PHL-02.
- **Official URL:** https://codelibrary.amlegal.com/codes/philadelphia/latest/philadelphia_pa/0-0-0-292789
- **Accessed:** 2026-10-14 (readable then). **Re-read attempt on 2026-11-03 returned HTTP 403**; an attempt on another Philadelphia code page also returned 403.
- **Supported requirements (as of 2026-10-14):** Limited lodging covers no more than 30 consecutive days. The owner primary-resident status includes homestead-exclusion entitlement; tenants need more-than-half-year domicile and written permission. The occupancy restriction concerns unrelated persons including residents. Residential accessory use, alarms, notices and one-year records.
- **Current questionnaire/schema:** **Not cited by any rule**, because the profile date must equal a same-day access. The matching requirements are cited to PHL-01/02/04/08.
- **Uncertainty/manual review:** Manual verification of the current code text (§§ 14-604(13), 9-3909, 9-3910) is required before activation.

<a id="phl-06"></a>

### PHL-06 — Home-sharing/Third-party Broker Rentals

- **Publisher:** Pennsylvania Department of Revenue.
- **Official URL:** https://www.pa.gov/agencies/revenue/resources/tax-types-and-information/sales-use-and-hotel-occupancy-tax/home-sharing
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** 6% state hotel occupancy tax, plus 1% Philadelphia County local hotel tax remitted to the county, for rentals to the same person of fewer than 30 consecutive days. Hosts must hold a Sales, Use and Hotel Occupancy Tax License unless they exclusively use a third-party booking site that confirms collection and remittance. File through myPATH.
- **Current questionnaire/schema:** Checklist only.
- **Uncertainty/manual review:** The page describes some broker collection as voluntary; PHL-07 describes mandatory booking-agent duties.

<a id="phl-07"></a>

### PHL-07 — Hotel Occupancy Tax — Booking Agents

- **Publisher:** Pennsylvania Department of Revenue.
- **Official URL:** https://www.pa.gov/agencies/revenue/resources/tax-types-and-information/sales-use-and-hotel-occupancy-tax/hotel-occupancy-tax--booking-agents
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** Since January 22, 2019 (Act 109 of 2018), booking agents must charge and remit state hotel occupancy tax on the accommodation fee and room charge, and hold a sales/use/hotel occupancy tax license and a hotel booking agent license. State and local hotel taxes are separate. Homeowners renting directly without a booking agent need their own license.
- **Current questionnaire/schema:** Checklist only.
- **Uncertainty/manual review:** No collection arrangement is assumed.

<a id="phl-08"></a>

### PHL-08 — Amendments to Regulations Under Sections 9-3909 and 9-3910

- **Publisher:** Philadelphia L&I and Department of Public Health (Department of Records regulation filing).
- **Official URL:** https://www.phila.gov/departments/department-of-records/regulations/limited-lodging-regulation_amended.pdf
- **Accessed:** 2026-11-03; 4-page PDF text extracted locally.
- **Supported requirements:** Regulation 1: no Limited Lodging License issued or renewed without lead paint certification under § 6-803(3). Regulation 3: booking agents report licensed operators, license numbers and addresses quarterly. Regulation 4: inspections for new and renewed licenses (virtual by default) confirm the § 14-604(13)(b) conditions: the primary unit is household living with shared housekeeping facilities; limited lodging is secondary and accessory; no separate street-visible entrance solely for the limited lodging; no accessory signage; smoke and CO alarms per the Fire Code; proper garbage containers. Inspection must be scheduled within 60 days of preliminary approval; one reinspection.
- **Current questionnaire/schema:** Checklists.
- **Uncertainty/manual review:** The adoption date is not shown in the extracted text.

## Gaps

- Philadelphia code pages on codelibrary.amlegal.com returned 403 on 2026-11-03 (see PHL-05). Code §§ 9-3909, 9-3910, 14-604(13) and 14-601(7)(n) need manual reading.
- The legislative-history URL attempted on 2026-10-14 (phila.legistar.com) returned an error and was not retried. A City Controller review (June 2026, controller.phila.gov) appeared in search but was not read or relied on.
- No insurance requirement for Limited Lodging was found in the sources read. No annual night cap applies to Limited Lodging in these sources (PHL-03's 90-night sidebar is unreconciled).
- Zoning overlays, council-district boundaries, building-code occupancy classification and property records were not researched. No property lookup or portal submission was performed.
- **Legislative check, 2026-11-03 (not cited by any rule):**
  - Bill 210081 (2021), the base limited-lodging and booking-agent ordinance, is now readable on Legistar (https://phila.legistar.com/ViewReport.ashx?M=R&N=Text&GID=30&ID=4334425&GUID=E80A0D6F-42C9-42F0-909E-EFCCA5D849F5&Title=Legislation+Text). It amends Chapter 9-3900, § A-906, § 14-604 and Chapter 19-2400, and confirms § 9-3909's primary-resident and Tenth District owner-only limits.
  - **Bill 250329-AA**, which amends Chapter 9-3900, was enacted (passed 4/23/2026, signed 5/7/2026). Its text concerns rental licenses, a proactive inspection program, reporting and tenant remedies. It does **not** mention limited lodging or § 9-3909, so it is not reflected in any rule. It affects tenant operators indirectly through the underlying Rental License.
  - Bill 250330-AA (Chapter 9-800, Landlord and Tenant; effective November 1, 2026) has no limited-lodging provisions.
  - Bill 250042 (ADU changes to § 14-604) is in committee.
  - A search-engine summary described a § 14-604 amendment requiring notice to building owners and residents about licensed limited-lodging units. No such bill was found on Legistar, and that claim is **unconfirmed**.
  - The Legistar web API returned 403 (token required), so this check relied on site search and is not exhaustive.

