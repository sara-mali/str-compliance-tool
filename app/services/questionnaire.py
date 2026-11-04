"""Shared questionnaire definitions; no submitted answers are stored."""

from app.services.field_types import Field, YES_NO
from app.services.city_registry import CITY_CONFIG


FIELDS = (
    Field("property_type", "Property type", options=(
        ("single_family", "Single-family home"), ("apartment", "Apartment"),
        ("condominium", "Condominium"), ("two_family", "Unit in a two-family building"),
        ("three_family", "Unit in a three-family building"),
        ("adu", "Legally established accessory dwelling unit (ADU)"), ("other", "Other"))),
    Field("primary_residence", "Is the offered unit your primary residence?", "boolean", YES_NO,
          hint="Answer about this specific unit, not another unit in the same building."),
    Field("rental_type", "Space offered", options=(
        ("entire_home", "Entire home or unit"), ("private_room", "Private room / shared home"))),
    Field("host_present", "Will you stay overnight in the same unit during every rental?", "boolean", YES_NO,
          hint="Being elsewhere in the building does not count. Select No for unhosted or mixed stays."),
    Field("annual_rental_days", "Estimated rental nights per calendar year", "integer"),
    Field("guest_count", "Maximum guests staying at one time", "integer", minimum=1, maximum=100),
    Field("permit_status", "Municipal STR registration status", options=(
        ("valid", "Current registration for this host and unit"), ("none", "Not registered"),
        ("pending", "Application pending"), ("expired", "Expired"),
        ("suspended", "Suspended, revoked, or denied")),
          hint="Do not enter a registration number. This tool cannot verify a registration."),
    Field("ownership_status", "Your relationship to the unit", options=(
        ("owner", "Owner"), ("tenant", "Tenant"), ("other", "Other")), allow_unknown=False,
          hint="Choose Other for any relationship that is not owner or tenant."),
    Field("accommodation_type", "What kind of stay are you assessing?", options=(
        ("residential", "Ordinary residential rental"),
        ("special", "Hotel, B&B, lodging house, SRO, or special contractual arrangement")),
          hint="Special accommodations and exemptions require separate review."),
    Field("stay_length", "Length of the proposed individual stay (nights)", "integer", minimum=1,
          maximum=10000, allow_unknown=False,
          hint="Assess one stay length at a time; annual rental nights are a different fact. Leave blank if unknown."),
    Field("insurance_confirmed", "Have you confirmed the applicable STR liability coverage?", "boolean", YES_NO,
          hint="A normal homeowners policy or platform name alone does not establish coverage."),

)
FIELDS += tuple(field for config in CITY_CONFIG.values() for field in config.fields)
FIELD_MAP = {field.name: field for field in FIELDS}


def is_known_fact(name, value):
    """Recognize strictly typed facts; bool is never accepted as an integer."""
    field = FIELD_MAP[name]
    return ((field.kind == "boolean" and type(value) is bool)
            or (field.kind == "integer" and type(value) is int and field.minimum <= value <= field.maximum)
            or (field.kind == "choice" and isinstance(value, str) and value in dict(field.options)))


def display_answer(name, value):
    """Describe a normalized answer without turning unknown into a negative."""
    if value is None:
        return "Unknown / not answered"
    field = FIELD_MAP[name]
    if field.kind == "boolean":
        return "Yes" if value else "No"
    return dict(field.options).get(value, str(value))


SECTIONS = (("property", "The property"), ("rental", "How you’ll rent"), ("status", "Your status"))
RENTAL_FIELDS = {"rental_type", "host_present", "annual_rental_days", "guest_count", "accommodation_type",
                 "stay_length", "counted_guests", "unhosted_nights", "boston_category"}
STATUS_FIELDS = {"permit_status", "insurance_confirmed", "tenant_lease_permission"}


def section_for(field):
    return field.section or ("rental" if field.name in RENTAL_FIELDS else
                             "status" if field.name in STATUS_FIELDS else "property")


def profile_field_names(profile):
    """Questions used by rules or registered answer-consistency checks."""
    if not profile:
        return {f.name for f in FIELDS if f.group == "common"}
    names = set(profile["required_fields"])
    for rule in profile["rules"]:
        for condition in [rule.get("condition", {}), *rule.get("when", [])]:
            if "field" in condition:
                names.add(condition["field"])
    config = CITY_CONFIG.get(profile["id"])
    if config:
        names.update(config.context_fields)
        names.update(field.name for field in config.fields)
    return names
