# Washington, DC — STR source research

Research access date: **2026-10-14**. Registry ID: `us-1150000`. Research only; no supported/verified profile or legal eligibility finding. **5 substantive official sources reviewed**; regulation metadata and unreadable status pages listed separately, not counted. See the [audit](../verification-audits/washington-dc-audit.md).

### DC-01 — Operating a Short-Term Rental in the District of Columbia

- **Publisher:** Department of Licensing and Consumer Protection (DLCP).
- **Official URL:** https://dlcp.dc.gov/page/operating-short-term-rental-district-columbia
- **Accessed:** 2026-10-14; HTML read.
- **Supported requirements:** Guidance describes individual homeowner primary-residence hosting, homestead eligibility, hosted versus vacation-rental licenses, stays of at most 30 continuous nights, and a 90-night vacation-rental limit with exemptions. It calls for $250,000 liability insurance, Clean Hands eligibility, association permission and habitability certification.
- **Current questionnaire/schema:** `stay_length`, ownership, permit and insurance fields partially fit. `host_present` means same unit, whereas this guidance describes presence on the property. `annual_rental_days` cannot isolate vacation nights; the SF-specific field must not silently be reused.
- **Uncertainty/manual review:** Insurance conflicts with DC-02 absent a verified rulemaking adjustment. Title, homestead status, association documents, code compliance and correct endorsement cannot be established by generic answers.

### DC-02 — D.C. Code, Title 30, Chapter 2: Short-term Rental Regulation

- **Publisher:** Council of the District of Columbia, Law Library.
- **Official URL:** https://code.dccouncil.gov/us/dc/council/code/titles/30/chapters/2/index.full.html
- **Accessed:** 2026-10-14; §§ 30-201.01–.08 read.
- **Supported requirements:** Code specifies primary residence, endorsements, two-year licensing, $500,000 insurance adjustable by rulemaking, operating/safety duties and records. Vacation rentals have a 90-night default limit with approved exemptions. The guest ceiling is the greater of eight or twice the bedrooms, subject to other occupancy rules.
- **Current questionnaire/schema:** Checklists and review predicates fit; bedroom arithmetic and field-to-field comparisons do not. New inputs needed for vacation nights, approved exemptions and property-level hosting.
- **Uncertainty/manual review:** Do not substitute a flat eight-person ceiling or treat it as lawful capacity. Reconcile insurance with DC-01. Historical applicability notes include both superseded budget restrictions and later implementation notes; read them together. Exceptions require actual agency determinations, not a host's claimed reason.

### DC-03 — Mayor Bowser Announces New Short-Term Rental Legislation to Create More Economic Opportunities for District Residents

- **Publisher:** DLCP / Mayor's administration.
- **Official URL:** https://dlcp.dc.gov/release/mayor-bowser-announces-new-short-term-rental-legislation-create-more-economic-opportunities
- **Accessed:** 2026-10-14; HTML read.
- **Supported observation:** The release describes proposed changes involving renters, second properties, special events and consolidated endorsements.
- **Current questionnaire/schema:** No operative rule to encode from a proposal announcement.
- **Uncertainty/manual review:** Legislative status must be checked before future drafting. This release is not enactment evidence and does not override DC-01/02.

### DC-04 — Taxable and Non-Taxable Services

- **Publisher:** Office of Tax and Revenue (OTR).
- **Official URL:** https://otr.cfo.dc.gov/am/page/taxable-and-non-taxable-services
- **Accessed:** 2026-10-14; HTML current-rate section read.
- **Supported requirement:** OTR reports a temporary 15.95% total tax on transient lodging extended through September 30, 2027.
- **Current questionnaire/schema:** Tax-review checklist only; no taxable receipts, payment dates or exemption facts.
- **Uncertainty/manual review:** No tax computation or blanket platform-remittance assumption. Recheck the applicable period and statutory amendments before future implementation.

### DC-05 — OTR Tax Notice 2023-01: Sales and Use Tax Rate Increase on Transient Accommodations

- **Publisher:** OTR.
- **Official URL:** https://otr.cfo.dc.gov/release/otr-tax-notice-2023-01-sales-and-use-tax-rate-increase-transient-accommodations
- **Accessed:** 2026-10-14; HTML read.
- **Supported observation:** Historical notice describes the 15.95% increase and payment-timing treatment, with a March 2027 endpoint.
- **Current questionnaire/schema:** Historical tax context only; no current sunset rule from this page.
- **Uncertainty/manual review:** DC-04 reports a later extension. Do not copy an older notice's endpoint into a future profile.

## Incomplete official documents and follow-up

Accessed 2026-10-14:

- https://dcregs.dc.gov/Common/NoticeDetail.aspx?NoticeId=N116540 — final-rulemaking metadata identifies December 3, 2021 publication, but its operative attachment was not exposed as readable text.
- https://dcregs.dc.gov/Common/DCMR/SectionList.aspx?SectionNumber=14-9901 — section metadata and version table readable; underlying rule body not retrieved. This does not resolve the insurance discrepancy.
- https://lims.dccouncil.gov/Legislation/B26-0647 — returned only an application shell; current legislative disposition was not readable. No third-party status report or search summary substitutes for official evidence.

Full DCMR reconciliation, current bill disposition, approved exemption terms and property-specific occupancy remain outstanding. No login, bypass or property lookup was attempted.
