# New York City — STR source log

Research date: **2026-09-28**. Status: research complete for the initial prototype scope; a conservative NYC JSON profile now uses these entries. These are informational research notes, not legal advice or a determination that a property may operate.

Proposed scope: paid stays shorter than 30 consecutive days in ordinary residential dwelling units. Class B accommodations and uncertain occupancy classifications require a separate review. A source access date records when its text was reviewed, not a guarantee that all subsequent legislation is incorporated.

## Sources reviewed

<a id="nyc-01"></a>

### NYC-01 — Registration Law

- **Publisher:** NYC Office of Special Enforcement (OSE).
- **Official URL:** [Registration Law](https://www.nyc.gov/site/specialenforcement/registration-law/registration.page).
- **Accessed:** 2026-09-28.
- **Topic:** Registration, program scope, legal-occupancy exceptions.
- **Paraphrase:** Hosts must register with OSE; booking platforms must verify registrations. Approved Class B short-stay accommodations and rentals of at least 30 consecutive days are outside this registration requirement. Class B is an occupancy classification, not the Finance Department's tax classification.
- **Automation:** Registration checklist and a stay-length scope check are clear. Do not interpret an exception as general eligibility.
- **Missing facts / uncertainty:** The questionnaire does not establish legal Class A/B occupancy. Hotel, Class B, mixed-use, and uncertain cases need `manual_review_needed`.

<a id="nyc-02"></a>

### NYC-02 — Local Law 18 of 2022

- **Publisher:** City of New York; linked from OSE's [Registration Rules and Laws](https://www.nyc.gov/site/specialenforcement/registration-law/registration-rules-and-laws.page), also accessed 2026-09-28.
- **Official URL:** [Local Law 18 of 2022](https://www.nyc.gov/assets/specialenforcement/downloads/pdfs/LL18-of-2022.pdf).
- **Accessed:** 2026-09-28; PDF text reviewed, particularly §§ 26-3101–3102, printed pages 2–5.
- **Topic:** Registration eligibility, ownership/tenancy, excluded housing, limits of registration.
- **Paraphrase:** An applicant must be a natural person and permanent occupant, either an owner or qualifying tenant. Registration is unavailable for NYCHA units, regulated-rent units, and legally defined rooming units. Registration does not override leases, condominium/cooperative rules, zoning, or other laws.
- **Automation:** Known exclusions can support `likely_ineligible` within the residential program. Tenant status alone is not a disqualifier. Registration remains a compliance requirement.
- **Missing facts / uncertainty:** A private bedroom is not automatically a legally defined rooming unit. Current housing classification and restrictions need explicit facts; unknowns require review. The city-linked code chapter rendered only a heading, so the city-hosted law and implementing rules were read directly.

<a id="nyc-03"></a>

### NYC-03 — Final Rules Governing Registration and Requirements for Short-Term Rentals

- **Publisher:** OSE; final rule text linked by NYC-02's agency index.
- **Official URL:** [Final registration rules](https://www.nyc.gov/assets/specialenforcement/downloads/pdfs/FINAL-RULES-GOVERNING-REGISTRATION-AND-REQUIREMENTS-FOR-SHORT-TERM-RENTALS.pdf).
- **Accessed:** 2026-09-28.
- **Topic:** Permanent occupancy, application scope, renewal, unsafe conditions.
- **Paraphrase:** Sections 21-01–03 define permanent occupancy as at least 30 consecutive days, excluding boarders/roomers/lodgers, and limit an applicant to one registered unit. Section 21-05 sets a four-year registration term, shortened when occupancy rights expire sooner. Section 21-08 identifies dangerous violations and orders that prevent approval.
- **Automation:** Use an explicit permanent-occupancy question; a generic primary-residence checkbox is insufficient. Renewal belongs in the checklist; violation assessment needs review.
- **Missing facts / uncertainty:** Occupancy rights, legal sleeping-space approval, and agency violation findings are not established by the requested form. No general annual rental-day cap or universal STR liability-insurance minimum was established from the reviewed registration materials. Do not encode an invented cap, insurance amount, or blanket inspection schedule.

<a id="nyc-04"></a>

### NYC-04 — Do's and Don'ts

- **Publisher:** OSE.
- **Official URL:** [Do's and Don'ts](https://www.nyc.gov/site/specialenforcement/hosting-STRs/dos-and-donts.page).
- **Accessed:** 2026-09-28.
- **Topic:** Same-unit hosting, whole-unit prohibition, guest count, host presence.
- **Paraphrase:** Hosts must live in the offered unit and remain there during guest stays; they cannot offer the entire unit. OSE limits guests to two, excluding children under four.
- **Automation:** Entire-unit rental or an absent host is a clear failure for the scoped residential program. Guest-count failure can be evaluated only after accounting for the age exception.
- **Missing facts / uncertainty:** A total guest count above two cannot automatically fail without knowing how many guests count under OSE's rule. Ask for an aggregate count excluding children under four, not identities or birth dates. Unknown counts require review. A private-room listing does not by itself prove compliant shared access.

<a id="nyc-05"></a>

### NYC-05 — § 21-10 Registered host requirements

- **Publisher:** NYC rules on American Legal Publishing, directly linked from OSE's [What Laws Do I Need to Follow?](https://www.nyc.gov/site/specialenforcement/hosting-STRs/what-laws-do-i-need-to-follow.page), also accessed 2026-09-28.
- **Official code URL:** [43 RCNY § 21-10](https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCrules/0-0-0-136415).
- **Accessed:** 2026-09-28.
- **Topic:** Safety notices, common household, listings, record retention.
- **Paraphrase:** Hosts must display an exit diagram and registration certificate, include the registration number in listings, retain specified transaction records for seven years, maintain a common household with guests, and avoid entire-unit rentals. Applicable zoning, housing, and construction provisions still apply.
- **Automation:** Clear checklist items; whole-unit prohibition corroborates NYC-04. Shared household access and physical compliance require explicit confirmation or review.
- **Missing facts / uncertainty:** The app should describe recordkeeping obligations without collecting guest records. The code publisher warns that its online text may omit recent changes; it is used as city-linked legal text, not private commentary.

<a id="nyc-06"></a>

### NYC-06 — Before You Apply

- **Publisher:** OSE.
- **Official URL:** [Before You Apply](https://www.nyc.gov/site/specialenforcement/hosting-STRs/before-you-apply.page).
- **Accessed:** 2026-09-28.
- **Topic:** Rent regulation, NYCHA, building permission, unresolved violations.
- **Paraphrase:** OSE directs NYCHA and rent-regulated occupants not to apply, requires permanent occupancy, and advises checking leases and building governing documents. Dangerous violations, vacate orders, and stop-work orders can prevent registration.
- **Automation:** Confirmed excluded housing can fail an eligibility rule. Unknown housing restrictions or violation status must trigger review.
- **Missing facts / uncertainty:** Ownership is not proof that governing documents allow STR use. Do not infer the absence of restrictions from a registration answer or street address.

<a id="nyc-07"></a>

### NYC-07 — Prohibited Buildings List

- **Publisher:** OSE.
- **Official URL:** [Prohibited Buildings List](https://www.nyc.gov/site/specialenforcement/registration-law/pbl.page).
- **Accessed:** 2026-09-28.
- **Topic:** Building-wide contractual prohibition and registry screening.
- **Paraphrase:** OSE must deny new registration requests for listed buildings. Inclusion or absence does not change legal occupancy or zoning. Adding a building after registration may lead to revocation proceedings; revocation is not automatic.
- **Automation:** Known listing is a registration barrier; unknown listing requires review. Do not treat absence as a complete eligibility pass.
- **Missing facts / uncertainty:** No address lookup or list membership was performed. An existing registration plus a later building listing requires review, not an inferred automatic revocation.

<a id="nyc-08"></a>

### NYC-08 — Hotel room occupancy tax

- **Publisher:** NYC Department of Finance.
- **Official URL:** [Hotel room occupancy tax](https://www.nyc.gov/site/finance/business/business-hotel-room-occupancy-tax.page).
- **Accessed:** 2026-09-28.
- **Topic:** Local hotel tax, exemptions, tax registration.
- **Paraphrase:** The city distinguishes hotel occupancy tax from state-administered sales taxes and describes a single-room-in-one's-home exception. It also describes occasional-rental exceptions and tax registration obligations for taxable operators.
- **Automation:** A checklist directing the host to determine local tax obligations is supported. Do not calculate liability or automatically grant an exemption.
- **Conflict / uncertainty:** FAQ 1–2 and FAQ 5 describe the frequency/day exemption differently (tax triggers versus alternative exemption conditions). FAQ 6 also discusses a historical sales-tax exemption; it must not override the newer state guidance below. Room count, transaction count, rental charges, and applicable exemptions are absent from the form.

<a id="nyc-09"></a>

### NYC-09 — Hotel and Short-Term Rental Unit Occupancy, Tax Bulletin ST-331

- **Publisher:** New York State Department of Taxation and Finance.
- **Official URL:** [Tax Bulletin ST-331](https://www.tax.ny.gov/pubs_and_bulls/tg_bulletins/st/hotel_and_motel_occupancy.htm).
- **Accessed:** 2026-09-28; page identifies a July 30, 2025 issue date and July 9, 2026 update.
- **Topic:** State/local sales tax, NYC unit fee, booking-service responsibility.
- **Paraphrase:** Operators and booking services generally collect sales tax on taxable occupancy charges above $2 per day. A narrow own-property exception concerns direct rentals totaling at most three days annually. The bulletin also specifies a $1.50 NYC daily unit fee and other exemptions.
- **Automation:** Source-backed tax checklist only; the prototype should not compute tax or infer exemption from annual rental days alone.
- **Missing facts / uncertainty:** Booking channel, price, taxable charges, and exemptions matter. Paying tax does not establish land-use eligibility; city hotel tax and state-administered taxes must remain separate.

## Proposed implementation decisions

These are conservative product decisions based on the sources, not additional legal rules.

| Category | Candidate treatment | Evidence |
| --- | --- | --- |
| Hard eligibility | Evaluate permanent occupancy, host presence, and whole-unit rental only within the residential program's established scope. | NYC-02–04 |
| Hard eligibility needing more input | Counted guests; confirmed excluded housing; applicant's owner/tenant relationship. | NYC-02, NYC-04, NYC-06 |
| Manual review | Uncertain occupancy class, legal sleeping space, restrictions, shared access, violations, or building-list status. | NYC-01, NYC-05–07 |
| Compliance | Registration/renewal, listing number, posted certificate and exit plan, host-side records, separate tax review. | NYC-01, NYC-03, NYC-05, NYC-08–09 |

The minimum questionnaire leaves material property facts unanswered. A superficially compliant set of answers must therefore remain `manual_review_needed` until those facts can be evaluated. A missing registration by itself can be a pending requirement only after eligibility and applicability questions are resolved. No numeric annual limit, mandatory insurance amount, or universal inspection frequency should be invented.

## Legislative check, 2026-11-03

Not cited by any rule; the cited entries and their dates are unchanged. Int 0879-2026 (short-term rentals in owner-occupied one- and two-family dwellings) would allow up to 4 guests (children under 18 not counted), host absence, and lockable private rooms. It took effect 6 months after enactment if passed. NYC Council Legistar (https://legistar.council.nyc.gov/LegislationDetail.aspx?GUID=9CB9A12D-6F22-4582-9C44-C77AF36CE52F&ID=7998444) shows it **introduced and referred to the Committee on Housing and Buildings on 4/30/2026 with no later action**. The predecessor Int 0948-2024 was not enacted. The OSE registration page shows no 2025–2026 rule change. If Int 0879 is enacted, the host-presence, two-guest and entire-unit rules for qualifying one- and two-family owner-occupants must be revised.
