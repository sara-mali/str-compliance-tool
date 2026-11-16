"""Source-linked presentation of results; never alters rule decisions."""

from dataclasses import dataclass
from app.services.rule_engine import Assessment, RuleResult


@dataclass(frozen=True)
class ChecklistGroup:
    title: str
    rules: tuple[RuleResult, ...]


@dataclass(frozen=True)
class ResultPresentation:
    heading: str
    explanation: str
    icon: str
    meaning: str
    decisive_rules: tuple[RuleResult, ...]
    checklist_groups: tuple[ChecklistGroup, ...]
    sources: tuple[RuleResult, ...]


MEANINGS = {
    "likely_ineligible": "A known eligibility failure takes precedence over other missing answers. Completing a checklist does not "
                         "resolve that failure.",
    "likely_eligible": "No pending modeled requirement was found. Confirm property-specific conditions with the relevant agencies "
                       "before acting.",
    "eligible_pending_requirements": "Here is what still needs attention before hosting. Some duties cannot be confirmed in this "
                                     "tool, and checkmarks do not grant permission or change the verdict.",
    "manual_review_needed": "Unknown answers stay unknown. Confirm the listed facts and any conditions that require separate review.",
    "unsupported_municipality": "Check the city and state or contact the municipality directly. We never apply another city's "
                                "rules to your property.",
}
ICONS = {"likely_ineligible": "!", "likely_eligible": "✓", "eligible_pending_requirements": "✓",
         "manual_review_needed": "?", "unsupported_municipality": "—"}
OUTCOMES = {"pass": "Meets modeled condition (self-reported)", "fail": "Eligibility condition failed",
            "unknown": "Answer or applicability unknown", "review": "Review needed",
            "pending": "Action or confirmation needed", "not_applicable": "Not applicable"}

# Navigation labels only; full legal wording and scope remain on each sourced rule.
ACTION_TITLES = {
    # New York City
    "registration": "Confirm current STR registration",
    "renewal": "Check registration expiry and renew as required",
    "posted_safety_documents": "Display the registration certificate and exit diagram",
    "listing_registration_number": "Include your registration number and check listing details",
    "records": "Keep the required records",
    "state_taxes": "Review state-administered taxes and exemptions",
    # San Francisco
    "str_registration": "Confirm OSTR certification or review pending-application conditions",
    "business_registration": "Maintain separate business registration",
    "insurance": "Confirm qualifying STR liability coverage",
    "safety_sign": "Post the required safety sign",
    "compliance_records": "Keep residency, rental-night and insurance records",
    "quarterly_reports": "Submit quarterly reports, including zero activity",
    "business_renewal": "Renew business registration annually",
    "ostr_renewal": "Renew approved OSTR certification after its two-year term",
    "taxes": "Review applicable taxes, collection and filing",
    "business_property_tax": "Review business personal-property reporting and tax",
    # Boston (also uses: registration, insurance, records, state_taxes)
    "business_certificate": "Obtain the city business certificate after STR registration",
    "fire_safety_posting": "Post the required fire-safety information",
    "local_responder": "Arrange a local responder when you are absent",
    "listing_number": "Include the active registration number in listings",
    "abutter_notice": "Notify residential abutters within the required period",
    "state_registration": "Confirm state tax registration",
    "insurer_notice": "Notify your homeowners or renters insurer",
    # Princeton (also uses: insurance, renewal, state_registration)
    "permit": "Get a short-term rental permit for this unit",
    "listing_permit_number": "Show your permit number in every listing",
    "placard": "Post the required placard inside the front door",
    "responder": "Stay reachable around the clock while rented",
    "ledger_records": "Keep a two-year guest ledger",
    "no_exterior_signage": "Keep rental signage off the exterior",
    "local_occupancy_tax": "Collect the local occupancy tax",
    # Philadelphia (also uses: records)
    "zoning_permit": "Get the zoning permit first",
    "business_registrations": "Register your business with the city",
    "operator_license": "Get a Limited Lodging Operator License",
    "tenant_rental_license": "Confirm the Rental License and owner authorization",
    "lead_certification": "Provide a lead-safe certification",
    "licensed_booking_agent": "List only through a licensed booking agent",
    "license_number_in_ads": "Show your license number in every listing",
    "smoke_and_co_alarms": "Install smoke and carbon monoxide alarms",
    "residential_character": "Keep the home residential in character",
    "guest_disclosures": "Share house information with guests",
    "city_hotel_tax": "File and pay the city hotel tax",
    "state_hotel_tax": "Register for and remit state hotel occupancy tax",
    # Washington, DC (also uses: insurance, listing_number, renewal)
    "license_endorsement": "Get a DLCP short-term rental license endorsement",
    "clean_hands": "Confirm Clean Hands eligibility",
    "housing_code_certification": "Self-certify housing code compliance",
    "safety_equipment": "Keep detectors, extinguisher and exits ready",
    "posted_license_and_phone": "Post your license and a 24-hour contact number",
    "booking_records": "Keep two years of booking records",
    "lodging_taxes": "Confirm transient lodging taxes are collected",
    # Austin (also uses: license_number_in_ads, city_hotel_tax, state_hotel_tax)
    "austin_operator_license": "Get an Austin short-term rental operator's license",
    "tenant_authorization": "Get owner authorization and show you pay utilities",
    "safety_checklist": "Complete the safety checklist",
    "local_contact": "Designate a local contact who can respond within two hours",
    "information_packet": "Give guests the City information packet",
    "noise_limits": "Follow the noise limits",
    "shared_space_standards": "Give guests a private bedroom and a full bathroom",
    "update_information": "Keep license details current and renew on time",
}
# Checklist grouping on the results page; anything not listed here is shown under "Before listing".
WHILE_HOSTING = {
    "fire_safety_posting", "guest_disclosures", "information_packet", "local_contact", "local_responder",
    "no_exterior_signage", "noise_limits", "placard", "posted_license_and_phone", "posted_safety_documents",
    "residential_character", "responder", "safety_equipment", "safety_sign", "shared_space_standards",
}
ONGOING = {
    "booking_records", "business_property_tax", "business_renewal", "city_hotel_tax", "compliance_records",
    "ledger_records", "local_occupancy_tax", "lodging_taxes", "ostr_renewal", "quarterly_reports", "records",
    "renewal", "state_hotel_tax", "state_taxes", "taxes", "update_information",
}


def action_title(rule):
    return ACTION_TITLES.get(rule.id, rule.message)


def build_result_presentation(assessment: Assessment) -> ResultPresentation:
    """Show each finding once in the main flow, with a compact evidence index."""
    checklist = [r for r in assessment.results if r.category == "checklist" and r.outcome != "not_applicable"]
    groups = []
    for title, matches in (
        ("Before listing", lambda r: r.id not in WHILE_HOSTING | ONGOING),
        ("While hosting", lambda r: r.id in WHILE_HOSTING),
        ("Ongoing", lambda r: r.id in ONGOING),
    ):
        rules = tuple(r for r in checklist if matches(r))
        if rules:
            groups.append(ChecklistGroup(title, rules))
    decisive = tuple(r for r in assessment.results if r.outcome == "fail" or r in assessment.triggered_reviews)
    sources = {}
    for rule in assessment.results:
        sources.setdefault((rule.source_url, rule.source_title, rule.last_verified), rule)
    return ResultPresentation(assessment.label, assessment.summary, ICONS[assessment.status], MEANINGS[assessment.status],
                              decisive, tuple(groups), tuple(sources.values()))
