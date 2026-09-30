"""Shared questionnaire definitions; no submitted answers are stored."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    """A non-identifying fact accepted by the form and rule engine."""

    name: str
    label: str
    kind: str = "choice"
    options: tuple = ()
    minimum: int = 0
    maximum: int = 366
    hint: str = ""
    group: str = "common"


YES_NO = (("yes", "Yes"), ("no", "No"))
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
        ("owner", "Owner"), ("tenant", "Tenant"), ("other", "Other"))),
    Field("accommodation_type", "What kind of stay are you assessing?", options=(
        ("residential", "Ordinary residential rental"),
        ("special", "Hotel, B&B, lodging house, SRO, or special contractual arrangement")),
          hint="Special accommodations and exemptions require separate review."),
    Field("stay_length", "Length of the proposed individual stay (nights)", "integer", minimum=1,
          maximum=10000, hint="Assess one stay length at a time; annual rental nights are a different fact."),
    Field("insurance_confirmed", "Have you confirmed the applicable STR liability coverage?", "boolean", YES_NO,
          hint="A normal homeowners policy or platform name alone does not establish coverage."),
    Field("special_restrictions", "Does the fictional property have a special restriction?", "boolean", YES_NO,
          group="example_city", hint="Demo only: choose No for the sample without review conditions."),
    Field("permanent_occupant", "Are you a permanent occupant of this NYC unit?", "boolean", YES_NO,
          group="nyc", hint="At least 30 consecutive days of occupancy, not as a boarder, roomer, or lodger."),
    Field("counted_guests", "NYC guests excluding children under four", "integer", maximum=100,
          group="nyc", hint="Count children aged four or older; exclude only children under four. Use an aggregate count, not ages, names, or birth dates."),
    Field("tenant_lease_permission", "If you are an NYC tenant, do your lease and other agreements allow you to apply and host?",
          "boolean", YES_NO, group="nyc",
          hint="Answer only if you are the tenant of the offered unit. Unknown remains unresolved; do not share your lease."),
    Field("unhosted_nights", "San Francisco unhosted rental nights per calendar year", "integer",
          group="san_francisco", hint="Count nights when you will not sleep in the same unit as guests."),
    Field("full_year_resident", "Have you owned or rented this SF unit for the full preceding calendar year?",
          "boolean", YES_NO, group="san_francisco"),
    Field("resident_nights", "Nights you occupy the SF unit in the rental calendar year", "integer",
          group="san_francisco"),
    Field("prior_60_nights", "Have you lived in the SF unit for 60 consecutive nights before applying?",
          "boolean", YES_NO, group="san_francisco"),
    Field("boston_category", "Boston rental category", options=(
        ("limited_share", "Limited Share — part of your primary residence; you are present"),
        ("home_share", "Home Share — your primary residence"),
        ("owner_adjacent", "Owner-Adjacent — separate unit in the qualifying building where you live")),
          group="boston", hint="Choose Unknown if you cannot establish the category."),
    Field("boston_residency", "Does your Boston residence meet the nine-month requirement?", "boolean", YES_NO,
          group="boston", hint="Nine of the past 12 months or an intention to reside nine of the next 12. For Owner-Adjacent, this refers to your own residence."),
)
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
