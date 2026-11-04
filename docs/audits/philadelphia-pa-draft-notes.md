# Philadelphia, PA — draft profile notes

Prepared **2026-11-03** for [`app/data/municipalities/philadelphia.json`](../../app/data/municipalities/philadelphia.json) against the [source log](../sources/philadelphia-pa.md). The earlier research-readiness audit is in [verification-audits](../verification-audits/philadelphia-pa-audit.md).

**Status update (2026-11-03): `"verified": true`.** The project owner reviewed the sources and approved activation; Philadelphia now runs in the normal `/check` flow. The open items below were not resolved by this tool and remain recommended follow-ups.

**Main caveat:** the Philadelphia Code (amlegal) returned HTTP 403 on 2026-11-03. Every rule therefore cites city agency pages, the L&I FAQ, or the L&I regulation, not the code text. The previously read code entry (PHL-05) is not cited. A reviewer must read §§ 14-604(13), 14-601(7)(n), 9-3909 and 9-3910 before flipping the flag.

## Per-rule confidence

| Rule | Cat. | Source | Confidence | Not verified / notes |
| --- | --- | --- | --- | --- |
| `owner_primary_resident` | elig. | PHL-04 | High | The FAQ quotes the code definition (homestead exemption). Check it against the code text. |
| `tenant_primary_resident` | elig. | PHL-04 | High | "More than half the year" in the definition vs "at least half" in FAQ 1; the definition is used. |
| `unrelated_occupant_limit` | elig. | PHL-02 | Medium | Relies on the agency paraphrase of § 14-604(13). Whether the owner counts toward the three, and the edge cases, need the code text. |
| `visitor_accommodation_review` | review | PHL-04 | High | The Visitor Accommodations path is not modeled. |
| `tenth_district_review` | review (standing, tenants) | PHL-01 | High | District boundaries depend on the address; the tool can't determine them. |
| `other_relationship_review` | review | PHL-04 | High | — |
| `special_accommodation_scope` | review | PHL-02 | Medium | The shared "special" option is broader than the city's categories. |
| `thirty_day_boundary_review` | review | PHL-01 | High as a conflict flag | See conflicts below. |
| `longer_stay_scope` | review | PHL-04 FAQ 7 | Medium | — |
| `revoked_or_denied_review` | review | PHL-04 | Medium | Revocation and appeal rules were not read. |
| `zoning_review` | review (standing) | PHL-04 | High | — |
| `building_permit_review` | review (standing) | PHL-04 FAQ 10 | High | — |
| `private_restrictions_review` | review (standing) | PHL-04 FAQ 11 | High | — |
| `property_compliance_review` | review (standing) | PHL-01 | High | — |
| `tax_review` | review (standing) | PHL-03 | Medium | The 90-night sidebar is unreconciled. |
| `zoning_permit`, `business_registrations`, `operator_license`, `tenant_rental_license` | checklist | PHL-01, PHL-04 | High | Fees of $150 and $20 appear only in the log. |
| `lead_certification`, `residential_character` | checklist | PHL-08 | High | The regulation's adoption date was not found in the extracted text. |
| `licensed_booking_agent`, `license_number_in_ads` | checklist | PHL-04 | High | — |
| `smoke_and_co_alarms`, `guest_disclosures`, `records` | checklist | PHL-02 | Medium | These are agency paraphrases of code duties. |
| `city_hotel_tax` | checklist | PHL-03 | High | 8.5%, due the 15th. |
| `state_hotel_tax` | checklist | PHL-06 | Medium | Broker collection is described as voluntary (PHL-06) but booking-agent duties as mandatory (PHL-07). |

## Ambiguities and conflicts

1. **The 30-day boundary.** PHL-01 and PHL-04 say "30 consecutive days or less"; PHL-02 says "fewer than 30 days". The City Hotel Tax exempts 31+ days, and state tax applies under 30. The profile applies hard rules below 30 and sends exactly 30 days to review.
2. **The 90-night sidebar** on the Hotel Tax page conflicts with L&I's requirement that every limited lodging stay be licensed. It is not applied.
3. **Booking-agent tax collection.** PHL-06 calls it voluntary and PHL-07 calls it mandatory. No collection arrangement is assumed.
4. **Duplexes** (FAQ 8). In an owner-occupied duplex, the unit the owner doesn't live in follows the Visitor Accommodations path. The category question's hint says to answer about the offered unit.

## Requirements found but not modeled

- Fees, late surcharges, inspection scheduling within 60 days, and the single reinspection.
- Proofs of ownership and residency (deed or OPA record, PA ID showing the unit number).
- Booking-agent quarterly reporting and listing takedown. These duties fall on platforms.
- Visitor hours (8 a.m. to midnight) appear only as checklist text.
- **Insurance:** no Limited Lodging insurance requirement appeared in the sources read, so `insurance_confirmed` is unused. Confirm against the code.
- **Night cap and guest cap:** no annual night cap or numeric guest cap was found beyond the unrelated-persons rule.
- No neighbor notice requirement exists for licensing. Zoning Board appeals require posting a sign and meeting the Registered Community Organization (FAQ 6); that is folded into `zoning_review`.

## Aliases

The aliases are "City of Philadelphia", "Philly", "Phila", "Center City", the four "… Philadelphia" area names, "Manayunk" and "Fishtown". Common neighborhood names that may exist elsewhere in Pennsylvania (Germantown, Roxborough, Chestnut Hill, Kensington) were left out. The municipality registry lists only incorporated places, not townships or unincorporated villages, so it can't rule out collisions. Tests confirm that "New Philadelphia, PA" and Philadelphia in other states don't match.

## Engine and schema limitations hit

1. There is no OR in `when`, so the owner and tenant residency tests are separate rules.
2. There is no household model, so the unrelated-persons limit is an aggregate yes/no and `guest_count` is not used.
3. Address-dependent facts (council district, zoning district, building configuration) are standing reviews.
4. A one-date-per-profile rule means sources unreadable today can't be cited even when they were read earlier. This is a deliberate gate, but it forced agency pages in place of the code.
5. `OFFICIAL_HOSTS` is global, so `www.phila.gov` and `www.pa.gov` are now accepted for any profile.
