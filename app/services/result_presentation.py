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
    decisive_rules: tuple[RuleResult, ...]
    checklist_groups: tuple[ChecklistGroup, ...]
    sources: tuple[RuleResult, ...]


HEADINGS = {
    "likely_ineligible": "Likely ineligible",
    "likely_eligible": "Likely eligible",
    "eligible_pending_requirements": "Likely eligible, with requirements still to complete",
    "manual_review_needed": "More information or review needed",
    "unsupported_municipality": "Not yet supported",
}
EXPLANATIONS = {
    "likely_ineligible": "At least one eligibility rule does not match your answers.",
    "likely_eligible": "Based on your answers, the modeled checks pass; standing review items remain.",
    "eligible_pending_requirements": "Based on your answers, the modeled eligibility checks pass, but compliance steps and standing review items remain.",
    "manual_review_needed": "Missing answers or a triggered review condition prevent a determination.",
    "unsupported_municipality": "We do not have a verified rule profile for this city, so no eligibility assessment was made.",
}
ICONS = {"likely_ineligible": "!", "likely_eligible": "✓", "eligible_pending_requirements": "✓",
         "manual_review_needed": "?", "unsupported_municipality": "—"}
OUTCOMES = {"pass": "Meets modeled condition (self-reported)", "fail": "Eligibility condition failed",
            "unknown": "Answer or applicability unknown", "review": "Review needed",
            "pending": "Action or confirmation needed", "not_applicable": "Not applicable"}

# Navigation labels only; full legal wording and scope remain on each sourced rule.
ACTION_TITLES = {
    "registration": "Confirm current STR registration", "str_registration": "Confirm OSTR certification or review pending-application conditions",
    "business_registration": "Maintain separate business registration", "state_registration": "Confirm state tax registration",
    "business_certificate": "Obtain the city business certificate after STR registration", "insurance": "Confirm qualifying STR liability coverage",
    "insurer_notice": "Notify your homeowners or renters insurer", "listing_number": "Include the active registration number in listings",
    "listing_registration_number": "Include your registration number and check listing details",
    "fire_safety_posting": "Post the required fire-safety information", "safety_sign": "Post the required safety sign",
    "posted_safety_documents": "Display the registration certificate and exit diagram", "local_responder": "Arrange a local responder when you are absent",
    "abutter_notice": "Notify residential abutters within the required period",
    "records": "Keep the required records", "compliance_records": "Keep residency, rental-night and insurance records",
    "quarterly_reports": "Submit quarterly reports, including zero activity", "renewal": "Check registration expiry and renew as required",
    "business_renewal": "Renew business registration annually", "ostr_renewal": "Renew approved OSTR certification after its two-year term",
    "taxes": "Review applicable taxes, collection and filing", "state_taxes": "Review state-administered taxes and exemptions",
    "business_property_tax": "Review business personal-property reporting and tax",
}
WHILE_HOSTING = {"fire_safety_posting", "safety_sign", "posted_safety_documents", "local_responder"}
ONGOING = {"records", "compliance_records", "quarterly_reports", "renewal", "business_renewal", "ostr_renewal",
           "taxes", "state_taxes", "business_property_tax"}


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
    return ResultPresentation(HEADINGS[assessment.status], EXPLANATIONS[assessment.status], ICONS[assessment.status],
                              decisive, tuple(groups), tuple(sources.values()))
