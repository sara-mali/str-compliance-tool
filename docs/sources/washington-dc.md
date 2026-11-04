# Washington, DC — STR source research

Research access date: **2026-11-03** (initial research 2026-10-14; cited entries re-read 2026-11-03). Registry ID: `us-1150000`.
Status: **draft profile** (`app/data/municipalities/washington.json`, `"verified": false`) pending owner review. Not a finding of legal eligibility. See the [2026-10-14 research audit](../verification-audits/washington-dc-audit.md) and the [2026-11-03 draft notes](../audits/washington-dc-draft-notes.md).

Proposed scope: ordinary residential stays of **30 consecutive nights or fewer** (DC-01). The D.C. Code chapter itself defines no night threshold (DC-06), so 31+ nights go to review rather than being presumed out of scope.

## Sources reviewed

<a id="dc-01"></a>

### DC-01 — Operating a Short-Term Rental in the District of Columbia

- **Publisher:** Department of Licensing and Consumer Protection (DLCP).
- **Official URL:** https://dlcp.dc.gov/page/operating-short-term-rental-district-columbia
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** Only a natural person may host; LLCs and corporations may not. Primary residence = a property for which the owner is eligible for the Homestead Tax Deduction; ADUs and English basements qualify when the owner meets homestead eligibility. **Hosted Short-Term Rental:** host present, no annual limit. **Vacation Rental:** host absent, guests have exclusive use, limit of 90 nights cumulatively per calendar year. Both: maximum 30 consecutive nights per stay; occupancy the greater of 8 guests or 2 per bedroom. 90-night exemptions: employer requires work outside DC 90+ days, or the host leaves for serious health treatment (own or family member's) 90+ days. Liability insurance of at least **$250,000**. Owner must be eligible for a Certificate of Clean Hands (debt over $1,000 or unfiled returns disqualify). Attest that association bylaws/governing documents allow STRs or provide written association permission. Self-certify Housing Code and Property Maintenance Code compliance; no pre-issuance inspection. Unobstructed egress, working smoke/CO detectors and fire extinguisher, 24-hour phone, license posted inside, two-year booking records, transient lodging taxes. Listings must show the license number. $99 two-year license. Booking services collect transient lodging taxes. Cites 14 DCMR § 9901.6.
- **Current questionnaire/schema:** New DC fields for homestead eligibility, on-premises presence, unhosted nights, exemption and association permission.
- **Uncertainty/manual review:** Insurance amount differs from DC-06 ($500,000). Agency page does not mention 2026 legislation.

<a id="dc-02"></a>

### DC-02 — D.C. Code, Title 30, Chapter 2: Short-term Rental Regulation (full chapter)

- **Publisher:** Council of the District of Columbia, Law Library.
- **Official URL:** https://code.dccouncil.gov/us/dc/council/code/titles/30/chapters/2/index.full.html
- **Accessed:** 2026-11-03; §§ 30-201.01–30-201.10 read.
- **Supported requirements:** § 30-201.01 definitions: *short-term rental* is paid lodging for transient guests with the host present, unless a vacation rental; *vacation rental* is where the guest has exclusive use and the host is not present on the premises; *host* is a natural person using a booking service; *primary residence* means eligible for the homestead deduction under § 47-850. § 30-201.04: endorsements only to a host, valid two years, no more than one endorsement per host. § 30-201.06: posting, 24-hour phone, detectors, egress, cleaning, listing number, two-year records, taxes, 90-night vacation-rental limit with exemptions, occupancy maximum of 8 or 2 per bedroom, whichever is greater. § 30-201.08: booking services report monthly and collect and remit transient occupancy taxes. § 30-201.10 penalties: $500 / $2,000 / $6,000 plus revocation.
- **Current questionnaire/schema:** Hard checks possible for ownership and homestead residence, association permission, and the unexempted 90-night cap. The bedroom formula needs review above 8 guests (no cross-field arithmetic).
- **Uncertainty/manual review:** Amendment notes list D.C. Laws 22-307, 23-48, 23-68, 23-269 and Act 23-165; **no 2024–2026 amendment appears**.

<a id="dc-03"></a>

### DC-03 — Mayor Bowser Announces New Short-Term Rental Legislation to Create More Economic Opportunities for District Residents

- **Publisher:** DLCP / Mayor's administration.
- **Official URL:** https://dlcp.dc.gov/release/mayor-bowser-announces-new-short-term-rental-legislation-create-more-economic-opportunities
- **Accessed:** 2026-11-03; HTML read.
- **Supported observation:** Release dated Friday, March 13, 2026 announcing the **introduction** of the Short-Term Rental Regulation Amendment Act of 2026 (Bill 26-647). Proposed: renters may host at their primary residence (not if rent-stabilized or barred by lease); a license for a second owned property with a 90-night limit if unoccupied; a special-event license; one consolidated endorsement replacing Short-Term Rental / Vacation Rental. It describes a proposal, not enacted law.
- **Current questionnaire/schema:** Cited only by the standing `pending_legislation_review` rule; no operative rule is drawn from it.
- **Uncertainty/manual review:** The Council LIMS page for B26-0647 returned only a JavaScript shell and its API requires a token (2026-11-03). Enactment status is **unknown**; the D.C. Code chapter (DC-02) shows no 2026 amendment.

<a id="dc-04"></a>

### DC-04 — Taxable and Non-Taxable Services

- **Publisher:** Office of Tax and Revenue (OTR).
- **Official URL:** https://otr.cfo.dc.gov/am/page/taxable-and-non-taxable-services
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirement:** "The temporary total sales tax rate of 15.95% on sales or charges for rooms, lodging, or accommodations furnished to transients is extended until September 30, 2027."
- **Current questionnaire/schema:** Checklist only.

<a id="dc-05"></a>

### DC-05 — OTR Tax Notice 2023-01: Sales and Use Tax Rate Increase on Transient Accommodations

- **Publisher:** OTR.
- **Official URL:** https://otr.cfo.dc.gov/release/otr-tax-notice-2023-01-sales-and-use-tax-rate-increase-transient-accommodations
- **Accessed:** 2026-10-14. Historical context only; not cited.

<a id="dc-06"></a>

### DC-06 — D.C. Code § 30-201.02, Short-term rental license endorsement requirements

- **Publisher:** Council of the District of Columbia, Law Library.
- **Official URL:** https://code.dccouncil.gov/us/dc/council/code/sections/30-201.02
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** Basic business license with Short-Term Rental endorsement. The property must be the host's primary residence. Liability insurance of **at least $500,000, which may be provided by the booking service**; the Mayor may adjust the minimum by rulemaking. 24-hour emergency contact. Multiple rentals (bedrooms, in-law suites) at one property are permitted subject to occupancy limits.
- **Uncertainty/manual review:** DLCP (DC-01) states $250,000, consistent with an adjustment by rulemaking, but the rule text (14 DCMR 9901) was not readable (2026-10-14). The insurance checklist states both figures.

<a id="dc-07"></a>

### DC-07 — D.C. Code § 30-201.03, Application for a short-term rental license endorsement

- **Publisher:** Council of the District of Columbia, Law Library.
- **Official URL:** https://code.dccouncil.gov/us/dc/council/code/sections/30-201.03
- **Accessed:** 2026-11-03; HTML read.
- **Supported requirements:** The applicant provides evidence of compliance with § 30-201.02 and, for property in a condominium, cooperative or homeowner association, **proof that the association permits short-term rental**; states the number of rentals at the property; pays the fee.

## Incomplete official documents and follow-up

- 14 DCMR § 9901 (regulation body) — not readable on 2026-10-14; not retried.
- Bill B26-0647 status — unreadable (see DC-03). If enacted, tenant and second-property rules would change and this profile must be revised.
- No zoning, building, or rent-stabilization research was needed for current law, which limits hosting to homestead-eligible owners; these become relevant if B26-0647 is enacted.
