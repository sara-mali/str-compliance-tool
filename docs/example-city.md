# Fictional Example City

This is **invented test data**, not a U.S. municipality, government source, or legal rule set. Open `/demo/check` to select `Example City` and state `DEMO` explicitly. Real-city routes cannot select this profile. The dataset preparation date is 2026-09-28. No real jurisdiction ever falls back to these rules.

The fictional specification is intentionally small:

- <a id="primary_residence"></a>The offered unit must be the host's primary residence.
- <a id="guest_limit"></a>The maximum is four guests, inclusive.
- <a id="annual_limit"></a>The maximum is 90 rental nights, inclusive.
- <a id="room_host_presence"></a>Private-room rentals require same-unit host presence; this condition is not applicable to entire-home rentals in the fictional specification.
- <a id="special_restriction"></a>A declared special restriction requires review.
- <a id="registration"></a>A current registration is a compliance requirement.
- <a id="insurance"></a>Confirmed appropriate insurance is a compliance requirement, with no fictional monetary minimum specified.

The app serves these fictional citations at `/example-rules` with individual rule anchors. They are visibly distinguished from official sources.

## Reproduce each status

For the baseline, choose single-family home, primary residence Yes, private room, host present Yes, 90 annual rental nights, four guests, valid registration, owner, ordinary residential rental, three nights per stay, insurance Yes, and special restriction No. Leave questions for real cities unanswered.

| Change from baseline | Expected result |
| --- | --- |
| None | `likely_eligible`, explicitly fictional and not legal approval |
| Five guests, 91 annual nights, or primary residence No | `likely_ineligible` |
| No registration or insurance No | `eligible_pending_requirements` |
| Required answer blank/unknown, or special restriction Yes | `manual_review_needed` |
| Municipality Princeton, state NJ | `unsupported_municipality` |

A hard failure still wins if other required facts are unknown. Those unknowns remain visible. Missing registration status differs from known absence of registration: the former needs review, the latter is a pending step if all other applicable facts are resolved.
