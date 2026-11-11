"""Shared questionnaire definitions; no submitted answers are stored."""

from app.services.field_types import Field, YES_NO
from app.services.city_registry import CITY_CONFIG, display_conditions


FIELDS = (
    Field("property_type", "What type of property is it?", options=(
        ("single_family", "Single-family home"), ("apartment", "Apartment"),
        ("condominium", "Condominium"), ("two_family", "Unit in a two-family building"),
        ("three_family", "Unit in a three-family building"),
        ("adu", "Legally established accessory dwelling unit (ADU)"), ("other", "Other"))),
    Field("primary_residence", "Is the unit you would rent your primary residence?", "boolean", YES_NO,
          hint="Answer about this specific unit, not another unit in the same building."),
    Field("rental_type", "What will guests book?", options=(
        ("entire_home", "The entire home or unit"), ("private_room", "A private room in a shared home"))),
    Field("host_present", "Will you stay overnight in the same unit during every rental?", "boolean", YES_NO,
          hint="Being elsewhere in the building does not count. Choose No if you will ever be away."),
    Field("annual_rental_days", "About how many nights a year will you rent it?", "integer"),
    Field("guest_count", "What is the most guests staying at one time?", "integer", minimum=1, maximum=100),
    Field("permit_status", "Do you have the city's short-term rental license or registration?", options=(
        ("valid", "Yes, a current one for me and this unit"), ("none", "No"),
        ("pending", "I have applied and am waiting"), ("expired", "It has expired"),
        ("suspended", "It was suspended, revoked, or denied")),
          hint="No number needed. This tool cannot check licenses."),
    Field("ownership_status", "Do you own or rent this unit?", options=(
        ("owner", "I own it"), ("tenant", "I rent it"), ("other", "Something else (for example a manager or company)"))),
    Field("accommodation_type", "What kind of rental is this?", options=(
        ("residential", "A home, apartment, or room"),
        ("special", "A hotel, B&B, lodging house, SRO, or special contract")),
          hint="Hotels and other special lodging are reviewed separately."),
    Field("stay_length", "What is the shortest stay you plan to offer, in nights?", "integer", minimum=1,
          maximum=10000, hint="Short-term rules depend on stay length. Enter your shortest booking."),
    Field("insurance_confirmed", "Have you confirmed you have the required liability insurance?", "boolean", YES_NO,
          hint="A normal homeowners policy or a platform's name alone may not be enough."),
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


def form_conditions(profile):
    """Display conditions as submitted form values, for progressive enhancement."""
    def form_value(value):
        return "yes" if value is True else "no" if value is False else value
    return {name: [[field, [form_value(v) for v in allowed]] for field, allowed in conditions]
            for name, conditions in display_conditions(profile["id"]).items()}
