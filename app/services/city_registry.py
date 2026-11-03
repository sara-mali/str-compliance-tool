"""Reviewed city extensions: fields, source hosts and consistency checks.

Add one entry here only when a profile needs extra inputs, checks or new source
hosts. This trusted code configuration is never populated from submitted data.
"""

from dataclasses import dataclass
from app.services.field_types import Field, YES_NO


@dataclass(frozen=True)
class CityConfig:
    fields: tuple = ()
    official_hosts: tuple = ()
    answer_checks: tuple = ()
    context_fields: tuple = ()


def nyc_answer_issues(facts):
    """Flag NYC-specific answer mismatches without inferring a legal finding."""
    issues = []
    primary, permanent = facts["primary_residence"], facts["permanent_occupant"]
    if primary is not None and permanent is not None and primary != permanent:
        issues.append("NYC answers differ: primary residence and permanent occupant are distinct concepts. Review both answers; permanent occupant means at least 30 consecutive days in this unit.")
    if facts["ownership_status"] != "tenant" and facts["tenant_lease_permission"] is not None:
        issues.append("NYC tenant lease-permission answer was supplied without selecting Tenant; review the relationship and agreement answers.")
    return tuple(issues)


def boston_answer_issues(facts):
    """Surface Boston category mismatches without silently reclassifying a rental."""
    category, rental_type = facts["boston_category"], facts["rental_type"]
    issues = []
    if category == "limited_share" and rental_type == "entire_home":
        issues.append("Boston Limited Share describes part of the operator's unit, but Entire home or unit was selected. Review the rental category and offered space.")
    if category in {"home_share", "owner_adjacent"} and rental_type == "private_room":
        issues.append("Boston Home Share and Owner-Adjacent describe an entire unit, but Private room / shared home was selected. Review the rental category and offered space.")
    if category == "owner_adjacent" and facts["primary_residence"] is True:
        issues.append("Boston Owner-Adjacent describes a separate unit from the owner's primary residence; review the offered-unit residence answer.")
    return tuple(issues)


def san_francisco_answer_issues(facts):
    """Flag San Francisco stay-description mismatches without inferring legality."""
    issues = []
    if facts["rental_type"] == "private_room" and facts["host_present"] is False:
        issues.append("San Francisco private-room stay lists an absent host. Review whether this is a hosted or unhosted stay and whether the listing accurately describes the offered space.")
    if facts["primary_residence"] is False and facts["full_year_resident"] is True and facts["resident_nights"] is not None and facts["resident_nights"] >= 275:
        issues.append("San Francisco primary-residence and resident-night answers differ; review the unit and occupancy evidence. A separate hard failure still applies when confirmed.")
    return tuple(issues)


CITY_CONFIG = {
    "example_city": CityConfig(
        fields=(
            Field("special_restrictions", "Does the fictional property have a special restriction?", "boolean", YES_NO,
                  group="example_city", hint="Demo only: choose No for the sample without review conditions."),
        ),
        official_hosts=(),
    ),
    "nyc": CityConfig(
        context_fields=('primary_residence', 'guest_count'),
        fields=(
            Field("permanent_occupant", "Are you a permanent occupant of this NYC unit?", "boolean", YES_NO,
                  group="nyc", hint="At least 30 consecutive days of occupancy, not as a boarder, roomer, or lodger."),
            Field("counted_guests", "NYC guests excluding children under four", "integer", maximum=100,
                  group="nyc", hint="Count children aged four or older; exclude only children under four. Use an aggregate count, not ages, names, or birth dates."),
            Field("tenant_lease_permission", "If you are an NYC tenant, do your lease and other agreements allow you to apply and host?",
                  "boolean", YES_NO, group="nyc",
                  hint="Answer only if you are the tenant of the offered unit. Unknown remains unresolved; do not share your lease."),
        ),
        official_hosts=('www.nyc.gov', 'www.tax.ny.gov', 'codelibrary.amlegal.com'),
        answer_checks=(nyc_answer_issues,),
    ),
    "san_francisco": CityConfig(
        context_fields=('rental_type', 'host_present', 'annual_rental_days'),
        fields=(
            Field("unhosted_nights", "San Francisco unhosted rental nights per calendar year", "integer",
                  group="san_francisco", hint="Count nights when you will not sleep in the same unit as guests."),
            Field("full_year_resident", "Have you owned or rented this SF unit for the full preceding calendar year?",
                  "boolean", YES_NO, group="san_francisco"),
            Field("resident_nights", "Nights you occupy the SF unit in the rental calendar year", "integer",
                  group="san_francisco"),
            Field("prior_60_nights", "Have you lived in the SF unit for 60 consecutive nights before applying?",
                  "boolean", YES_NO, group="san_francisco"),
        ),
        official_hosts=('sfplanning.org', 'sftreasurer.org', 'codelibrary.amlegal.com'),
        answer_checks=(san_francisco_answer_issues,),
    ),
    "boston": CityConfig(
        context_fields=('rental_type',),
        fields=(
            Field("boston_category", "Boston rental category", options=(
                ("limited_share", "Limited Share — part of your primary residence; you are present"),
                ("home_share", "Home Share — your primary residence"),
                ("owner_adjacent", "Owner-Adjacent — separate unit in the qualifying building where you live")),
                  group="boston", hint="Choose Unknown if you cannot establish the category."),
            Field("boston_residency", "Does your Boston residence meet the nine-month requirement?", "boolean", YES_NO,
                  group="boston", hint="Nine of the past 12 months or an intention to reside nine of the next 12. For Owner-Adjacent, this refers to your own residence."),
        ),
        official_hosts=('content.boston.gov', 'www.boston.gov', 'malegislature.gov', 'codelibrary.amlegal.com'),
        answer_checks=(boston_answer_issues,),
    ),
}

OFFICIAL_HOSTS = frozenset(host for config in CITY_CONFIG.values() for host in config.official_hosts)


def answer_issues(profile_id, facts):
    """Run only checks registered for the selected profile."""
    config = CITY_CONFIG.get(profile_id, CityConfig())
    return tuple(issue for check in config.answer_checks for issue in check(facts))
