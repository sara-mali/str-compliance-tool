# Princeton, NJ — draft profile notes

Prepared **2026-11-03** for [`app/data/municipalities/princeton.json`](../../app/data/municipalities/princeton.json) against the [source log](../sources/princeton-nj.md). The earlier research-readiness audit is in [verification-audits](../verification-audits/princeton-nj-audit.md).

**Status update (2026-11-03): `"verified": true`.** The project owner reviewed the sources and approved activation; Princeton now runs in the normal `/check` flow. The open items below were not resolved by this tool and remain recommended follow-ups.

## Per-rule confidence

| Rule | Cat. | Source | Confidence | Not verified / notes |
| --- | --- | --- | --- | --- |
| `long_term_lessee` | elig. | PRI-02 § 16-78, 16-81(c)(2) | High | Self-report. "Tenancy of at least six months" is read as the lease term, not time already lived there. |
| `principal_residence_definition` | elig. | PRI-02 § 16-78 | High | The three-part test is quoted closely. Document proofs (NJ ID, 1040, bank statement) are not checked. |
| `eligible_arrangement` | elig. | PRI-02 §§ 16-79(b), 16-80, 16-88(c) | Medium | The arrangement is self-classified, and "two-family"/"multiple dwelling" depend on § 17A-201 definitions, which were not read. A "none" answer with no transition permit fails. That is correct after the 30-day application window, but the window's exact dates weren't confirmed. |
| `transition_review` | review | PRI-02 § 16-88(c) | Medium | The 36-month end date depends on the effective date, which isn't confirmed; it is probably December 12, 2025 publication, giving about December 2028. The engine has no date arithmetic. |
| `other_relationship_review` | review | PRI-02 §§ 16-78, 16-82(c)(1) | High | — |
| `special_accommodation_scope` | review | PRI-02 § 16-79(f) | High | The shared "special" option is broader than the § 16-79(f) list. |
| `longer_stay_scope` | review | PRI-02 § 16-78, § 16-23 | High | The registration requirement for 30+ day rentals is not modeled. |
| `revoked_or_denied_review` | review | PRI-02 §§ 16-82(d), 16-86(c) | High | — |
| `municipal_boundary_review` | review (standing) | PRI-02 § 16-79(a) | High as a tool limitation | No official source on mailing-city overlap was read. The review is about what the tool can determine, not a legal claim. |
| `unit_count_review` | review | PRI-02 § 16-80(a)(2)–(3) | High | Counting units needs building facts. |
| `property_compliance_review` | review (standing) | PRI-02 § 16-81(c)(7) | High | — |
| `occupancy_review` | review (standing) | PRI-05 § B16-3A(c) | Medium | Housing-code amendments after 2015 weren't checked, because ecode360 is unreadable. |
| `zoning_and_other_law_review` | review (standing) | PRI-02 § 16-79(d) | Medium | The zoning chapter wasn't researched. The mention of private restrictions (condo rules, leases) is a tool caveat; the ordinance doesn't state it. |
| `affordable_unit_review` | review (standing) | PRI-07 § T10B-342(c) | High | Added 2026-11-03. Deed restrictions are property-specific. |
| `tax_review` | review (standing) | PRI-03 | Medium | The State Occupancy Fee rate isn't stated. The effective date of the 3% local tax (depends on Treasury transmittal) wasn't found. |
| `permit` | checklist | PRI-02 §§ 16-79(c), 16-81, 16-82 | High | Self-report. |
| `insurance` | checklist | PRI-02 § 16-81(c)(10) | High | $500,000. |
| `listing_permit_number` | checklist | PRI-02 § 16-82(c)(3) | High | — |
| `renewal` | checklist | PRI-02 § 16-83 | High | — |
| `placard` | checklist | PRI-02 § 16-85(g) | High | — |
| `responder` | checklist | PRI-02 § 16-85(e)–(f) | High | — |
| `ledger_records` | checklist | PRI-02 § 16-85(b) | High | Two years. |
| `no_exterior_signage` | checklist | PRI-02 § 16-85(d) | High | — |
| `local_occupancy_tax` | checklist | PRI-02 § 16-84, ch. 15A | Medium | Same unconfirmed start date as `tax_review`. |
| `state_registration` | checklist | PRI-04 | Medium | The FAQ summary was paraphrased by the fetch tool; re-read the original wording. |

## Could not verify

- **The codified Article VIII on ecode360** (HTTP 403). Ord. 2026-15 was read directly: it is the affordable-housing article and bars leasing restricted ownership units (now a standing review). Of the 34 adopted 2026 ordinances, none amends the STR article except that 2026-18 and 2026-21 are illegible scans and unchecked.
- The exact effective date of Article VIII and the Treasury transmittal date for the 3% tax.
- The zoning § 17A-201 definitions of one-family, attached, two-family, and multiple dwelling and of ADU.

## Ambiguities and conflicts

- PRI-01 says the principal residence is "listed on driver's license/ID". § 16-78 also accepts a voter registration card. The ordinance controls.
- PRI-01 summarizes eligibility as the operator's principal residence. § 16-80(a)(2)–(4) also allows a second unit or an ADU that is *not* the operator's residence. The profile follows the ordinance.
- § 16-88(b) (existing principal-residence STRs that applied within 30 days) needs no separate rule today, because those units qualify under § 16-80(a) anyway.
- "Short-term lessee" in § 16-88(b) looks like a drafting slip for "long-term lessee".

## Requirements found but not modeled

- Application contents: floor plan, parking details, identity and tax documents. The tool doesn't collect them.
- The $200 and $100 fees (shown in the checklist text only), inspection scheduling, the appeal timelines, and penalties (fines up to $1,250, up to 90 days).
- Complaint coordination through the municipal clerk (§ 16-85(e)).
- Marketplace record-keeping duties (§ 15A-4(c)). These fall on platforms, not hosts.
- The 30-day application window for transition and existing-use permits (date arithmetic).
- No annual night cap, guest cap, host-presence requirement, or neighbor notice was found in the ordinance. The profile invents none.

## Engine and schema limitations hit

1. There is no date arithmetic for the 36-month and 30-day windows, so these are self-report plus review.
2. `when` supports AND only, so the transition rule pairs a hard rule with a review rule on the same condition.
3. Occupancy depends on floor area, which can't be expressed, so it's a standing review.
4. Census returns the mailing city, which can't establish municipal boundaries, so it's a standing review. "Princeton Junction" is not an alias.
5. `OFFICIAL_HOSTS` is global. `www.princetonnj.gov`, `princetonnj.gov`, and `www.nj.gov` are now accepted for any profile.
6. `kind` must be `verified_municipality` even while `verified` is false.
