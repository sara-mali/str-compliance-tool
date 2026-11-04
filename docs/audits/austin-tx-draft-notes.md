# Austin, TX — draft profile notes

Prepared **2026-11-03** for [`app/data/municipalities/austin.json`](../../app/data/municipalities/austin.json) against the [source log](../sources/austin-tx.md). The earlier readiness audit is in [verification-audits](../verification-audits/austin-tx-audit.md).

**Status update (2026-11-04): `"verified": true`.** At the project owner's request, each rule was re-checked against the source texts read on 2026-11-03, fixes were applied (see "Review, 2026-11-04" below), and the profile was activated. This is a careful source review, not legal advice; the open items below remain.

The controlling text is the **signed Ordinance 20250911-012** (AUS-05), which replaced Chapter 4-23 effective October 1, 2025 and was read in full. It is cross-checked against the city's STR page (AUS-01), which matches it on every point modeled. The codified chapter on Municode was unreadable, so later amendments (if any) are unverified.

## Austin differs from the other cities

- **No primary-residence requirement.** Owners and tenants can operate units they don't live in (§ 4-23-31(A)).
- **No annual night cap, no guest cap, and no insurance requirement** in Chapter 4-23. The profile invents none. Tests confirm 366 nights and 16 guests don't fail.
- The limits are **per site and per operator**, not per person living there.

## Per-rule confidence

| Rule | Cat. | Source | Confidence | Not verified / notes |
| --- | --- | --- | --- | --- |
| `owns_or_leases` | elig. | § 4-23-31(A) | High | — |
| `individual_operator` | elig. | § 4-23-31(B), (E) | High | Applies on sites with three or fewer units. Whether it also limits 4+ unit sites isn't stated, so it isn't applied there. |
| `two_per_site` | elig. | § 4-23-31(B) | High | Counts the STRs *this individual* operates on the site. |
| `site_spacing` | elig. | § 4-23-31(C), (F) | Medium | The 1,000-foot measurement method isn't specified. Self-reported. |
| `large_site_share_review` | review | § 4-23-31(D) | High | The share is of units the person owns or leases, not of the whole building. One STR always qualifies ("greater of one unit"). |
| `existing_license_review` | review | Part 3 | High | Grandfathering depends on renewals filed at least 30 days early, which the tool can't check. |
| `pending_or_revoked_review` | review | AUS-04, § 4-23-31(G)–(H) | High | The enforcement pause during review is not a license. |
| `jurisdiction_review` | review (standing) | AUS-01 | High | Full purpose, limited purpose and ETJ depend on the address. |
| `violations_certification_review` | review (standing) | § 4-23-41 | High | — |
| Checklists | checklist | AUS-05, AUS-01, AUS-03, AUS-06 | High | City HOT 11% (9% + 2% venue), quarterly (AUS-06); state 6% (AUS-03). |

## Review, 2026-11-04

- `owns_or_leases` now excludes grandfathered licenses: Part 3(D) exempts renewed pre-October-2025 licenses from all of § 4-23-31, including (A).
- `city_hotel_tax` text was trimmed to what its cited page (AUS-06) states.
- Added the standing `other_laws_review` (§ 4-23-34(A)). Chapter 4-23 has no guest cap, but general zoning, building and dwelling-occupancy limits (not readable on Municode) still apply.
- Removed an answer check that sent users to review for answering the always-shown individual-owner question on a 4+ unit site.
- The spacing question now counts only other sites with three or fewer units, following § 4-23-31(C)'s "except as provided in (D)". Confidence: medium.
- Ten realistic scenarios (non-resident investor, LLC with a corporate member, three STRs on a duplex-plus-ADU site, tenant operator, 20-unit building) each produced the expected verdict.

## Not modeled

- Fees ($736.60 new, $369.60 renewal), the one-time 30-day extension, appeals, mitigation plans, nuisance procedures, and penalties (up to $500/day).
- Platform duties (license display and delisting from July 1, 2026; delisting paused six months after the May 18, 2026 system launch).
- The February 2025 zoning ordinance (STRs as an accessory use in all districts) is cited from the staff memo only and isn't the basis of any hard rule.
