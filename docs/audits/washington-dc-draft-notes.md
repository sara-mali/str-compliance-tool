# Washington, DC — draft profile notes

Prepared **2026-11-03** for [`app/data/municipalities/washington.json`](../../app/data/municipalities/washington.json) against the [source log](../sources/washington-dc.md). The earlier readiness audit is in [verification-audits](../verification-audits/washington-dc-audit.md).

**Status update (2026-11-04): `"verified": true`.** At the project owner's request, each rule was re-checked against the source texts read on 2026-11-03, fixes were applied (see "Review, 2026-11-04" below), and the profile was activated. This is a careful source review, not legal advice; the open items below remain.

**Biggest open item:** whether the **Short-Term Rental Regulation Amendment Act of 2026 (Bill 26-647)**, introduced March 13, 2026, has been enacted. If it has, tenants (not rent-stabilized) could host, owners could license a second property (90-night limit if unoccupied), and the two endorsements would merge. The Council's LIMS was unreadable; its weekly summaries show only introduction and committee referral (March 2026), a site search found no hearing or vote, and the D.C. Code shows no 2026 amendment. The profile therefore models **current codified law**. A standing review tells every user to confirm.

## Per-rule confidence

| Rule | Cat. | Source | Confidence | Not verified / notes |
| --- | --- | --- | --- | --- |
| `owner_host` | elig. | DC-08 (14 DCMR § 9901.5) | High under current law; **Low if B26-0647 was enacted** | The rule says the property "shall be owned by the host". |
| `homestead_residence` | elig. | DC-02 | High | Self-report; tax records not checked. |
| `association_permits` | elig. | DC-07 § 30-201.03 | High | — |
| `vacation_night_cap` | elig. | DC-02 § 30-201.06(e) | High | "Present" means on the premises, so a dedicated DC question is used instead of the shared same-unit question. |
| `vacation_exemption_review` | review | § 30-201.06(f) | High | — |
| `guest_ceiling_review` | review | § 30-201.06(g) | High | No bedroom arithmetic; above 8 guests goes to review. |
| `pending_legislation_review` | review (standing) | DC-03 | High as a flag | — |
| `longer_stay_scope` | review | DC-01 | Medium | The Code defines no night threshold; DLCP's 30-night maximum is used. |
| `insurance` | checklist | DC-08 (14 DCMR § 9901.3) | High | Resolved on 2026-11-03: the adopted rule sets $250,000, as the Code (§ 30-201.02) allows by rulemaking. |
| Other checklists | checklist | DC-01, DC-02, DC-04 | High | 15.95% tax through Sept. 30, 2027; booking services collect it. |

## Review, 2026-11-04

- Each rule was re-checked against D.C. Code ch. 2 (DC-02, DC-06, DC-07), 14 DCMR § 9901 (DC-08) and DLCP guidance (DC-01).
- `listing_number` now includes 14 DCMR § 9901.7's direct-booking clause.
- Scenarios checked: basement host living upstairs (pending requirements); renter (ineligible under § 9901.5); owner away 120 nights without exemption (ineligible); condo prohibition (ineligible); 10 guests (review for bedrooms).

## Not modeled

- The $99 two-year fee, penalties ($500 / $2,000 / $6,000), and booking-service reporting duties.
- Multiple rental units at one property (allowed, subject to occupancy). The one-endorsement-per-host limit.
- No zoning, rent-stabilization, or building research, because current law allows only homestead owners. That becomes necessary if B26-0647 passes.

## Limitations hit

1. The guest formula (the greater of 8 or 2 per bedroom) needs cross-field arithmetic, so it is a review.
2. DC's "present" (on the premises) differs from the shared "same unit" question, so a new DC field covers it.
3. Unhosted nights get their own field. Annual rental nights would overstate vacation use.
