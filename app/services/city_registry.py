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


def princeton_answer_issues(facts):
    """Flag Princeton arrangement and relationship mismatches without reclassifying."""
    issues = []
    arrangement, property_type = facts["princeton_arrangement"], facts["property_type"]
    if facts["ownership_status"] != "tenant" and facts["princeton_lease_authorized"] is not None:
        issues.append("Princeton long-term lessee answer was supplied without selecting Tenant; review the relationship and lease answers.")
    if arrangement is not None and property_type is not None and (arrangement == "adu") != (property_type == "adu"):
        issues.append("Princeton arrangement and property type differ on whether the offered unit is an ADU; review both answers.")
    if arrangement == "second_unit" and property_type == "single_family":
        issues.append("Princeton second-unit arrangement describes a two-family or multiple dwelling, but Single-family home was selected; review the property answers.")
    return tuple(issues)


def philadelphia_answer_issues(facts):
    """Flag Philadelphia residency-path mismatches without choosing a license path."""
    issues = []
    ownership, category = facts["ownership_status"], facts["phl_use_category"]
    if ownership != "owner" and facts["phl_owner_homestead"] is not None:
        issues.append("Philadelphia owner homestead answer was supplied without selecting Owner; review the relationship and residency answers.")
    if ownership != "tenant" and facts["phl_tenant_domicile"] is not None:
        issues.append("Philadelphia tenant domicile answer was supplied without selecting Tenant; review the relationship and residency answers.")
    if category == "visitor_accommodation" and True in (facts["phl_owner_homestead"], facts["phl_tenant_domicile"]):
        issues.append("Philadelphia answers differ: you report living in the unit as its primary resident but chose the no-primary-resident (Visitor Accommodations) path. Review the use category.")
    return tuple(issues)


def washington_answer_issues(facts):
    """Flag DC presence and ownership mismatches without inferring a license type."""
    issues = []
    if facts["ownership_status"] != "owner" and facts["dc_homestead"] is not None:
        issues.append("DC homestead answer was supplied without selecting Owner; review the relationship and residence answers.")
    if facts["dc_host_on_premises"] is True and facts["dc_vacation_nights"] not in (None, 0):
        issues.append("DC answers differ: you will be present on the property for every stay but reported unhosted vacation-rental nights. Review both answers.")
    return tuple(issues)


def austin_answer_issues(facts):
    """Flag Austin site descriptions that conflict with the property type."""
    issues = []
    if facts["austin_site_type"] in {"four_plus_residential", "four_plus_mixed_use"} and facts["property_type"] in {
            "single_family", "two_family", "three_family"}:
        issues.append("Austin site type lists four or more housing units, but the property type describes a smaller building; review both answers.")
    if facts["austin_individual_owner"] is not None and facts["austin_site_type"] not in {None, "three_or_fewer"}:
        issues.append("Austin individual-ownership answer applies only to sites with three or fewer units; review the site type.")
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
    "princeton": CityConfig(
        context_fields=('property_type',),
        fields=(
            Field("princeton_arrangement", "Which Princeton arrangement describes the offered unit?", options=(
                ("principal_residence", "The offered unit is your principal residence"),
                ("second_unit", "A second unit in the two-family or multiple dwelling where another unit is your principal residence"),
                ("adu", "An ADU whose main one-family dwelling is your principal residence"),
                ("none", "None of these")),
                  group="princeton", section="property",
                  hint="Choose Unknown if you cannot tell. Up to two units of a two-family or multiple dwelling may qualify."),
            Field("princeton_residence_tests", "Does your principal residence meet all three Princeton tests?", "boolean", YES_NO,
                  group="princeton", section="status",
                  hint="You spend most non-working time there, it is the center of your domestic life, and it is the legal address on your driver's license, voter registration, or state ID."),
            Field("princeton_lease_authorized", "If you are a tenant, is your tenancy at least six months and has the owner authorized short-term subletting?",
                  "boolean", YES_NO, group="princeton", section="status",
                  hint="Answer only if you rent the unit. Do not share your lease."),
            Field("princeton_transition_permit", "Do you hold a Princeton transition permit (§ 16-88(c)) for this unit?", "boolean", YES_NO,
                  group="princeton", section="status",
                  hint="Only for units in STR use before the ordinance took effect whose operator applied within 30 days. It lasts 36 months."),
        ),
        official_hosts=('www.princetonnj.gov', 'princetonnj.gov', 'www.nj.gov'),
        answer_checks=(princeton_answer_issues,),
    ),
    "philadelphia": CityConfig(
        fields=(
            Field("phl_use_category", "Does a primary resident live in the offered Philadelphia unit?", options=(
                ("limited_lodging", "Yes — you live there as its primary resident (Limited Lodging)"),
                ("visitor_accommodation", "No — no primary resident lives in the unit (Visitor Accommodations)")),
                  group="philadelphia", section="rental",
                  hint="In a duplex, answer about the unit you would rent, not the one you live in."),
            Field("phl_owner_homestead", "If you own the unit, do you live there and are you entitled to the homestead exemption for it?",
                  "boolean", YES_NO, group="philadelphia", section="status",
                  hint="Answer only if you are the owner. This tool does not check property records."),
            Field("phl_tenant_domicile", "If you rent the unit, is it your primary domicile for more than half the year, with the owner's written authorization for short-term rental?",
                  "boolean", YES_NO, group="philadelphia", section="status",
                  hint="Answer only if you are the tenant. Do not share your lease."),
            Field("phl_unrelated_within_three", "Will no more than three unrelated people, including you and the guests, stay in the unit at one time?",
                  "boolean", YES_NO, group="philadelphia", section="rental",
                  hint="People related by blood, marriage, life partnership, adoption, or foster-child status are not counted as unrelated to each other. Do not list names or relationships."),
        ),
        official_hosts=('www.phila.gov', 'www.pa.gov'),
        answer_checks=(philadelphia_answer_issues,),
    ),
    "washington": CityConfig(
        fields=(
            Field("dc_homestead", "Are you eligible for DC's Homestead Tax Deduction for this property?", "boolean", YES_NO,
                  group="washington", section="status",
                  hint="DC defines your primary residence this way. Answer only if you own the property."),
            Field("dc_association", "Is the property in a condo, co-op, or homeowner association?", options=(
                ("none", "No association"), ("permits", "Yes, and it permits short-term rentals"),
                ("prohibits", "Yes, and it does not permit short-term rentals")),
                  group="washington", section="property"),
            Field("dc_host_on_premises", "Will you be present on the property during every stay?", "boolean", YES_NO,
                  group="washington", section="rental",
                  hint="In DC, living elsewhere on the same property (for example upstairs while renting the basement) counts as present. Choose No if guests ever have the property while you are away."),
            Field("dc_vacation_nights", "DC nights per calendar year when you are not present (vacation rental)", "integer",
                  group="washington", section="rental", hint="Enter 0 if you are always present."),
            Field("dc_vacation_exemption", "Has DLCP approved a work or medical exemption from the 90-night limit?", "boolean", YES_NO,
                  group="washington", section="status",
                  hint="Only for work outside DC or serious health treatment for more than 90 days a year."),
        ),
        official_hosts=('dlcp.dc.gov', 'code.dccouncil.gov', 'otr.cfo.dc.gov', 'dcregs.dc.gov'),
        answer_checks=(washington_answer_issues,),
    ),
    "austin": CityConfig(
        context_fields=('property_type',),
        fields=(
            Field("austin_site_type", "What kind of site is the Austin rental on?", options=(
                ("three_or_fewer", "Three or fewer housing units (for example a house, duplex, or house with an ADU)"),
                ("four_plus_residential", "Four or more housing units, no commercial use"),
                ("four_plus_mixed_use", "Four or more housing units with at least one commercial use")),
                  group="austin", section="property",
                  hint="A site is the whole property, not just your unit."),
            Field("austin_individual_owner", "Is the unit owned only by individuals (or a trust or LLC made up only of individuals)?",
                  "boolean", YES_NO, group="austin", section="status",
                  hint="Required on sites with three or fewer units. A corporation or an LLC with a company member does not qualify."),
            Field("austin_strs_on_site", "Short-term rentals you will operate on this site, including this one", "integer",
                  minimum=1, maximum=100, group="austin", section="rental"),
            Field("austin_other_site_within_1000ft", "Do you operate or plan another Austin short-term rental on a different site within 1,000 feet?",
                  "boolean", YES_NO, group="austin", section="rental",
                  hint="Count rentals held through a trust or LLC you participate in."),
            Field("austin_existing_license", "Was this unit covered by an Austin STR license valid on September 30, 2025 that has been renewed on time?",
                  "boolean", YES_NO, group="austin", section="status",
                  hint="Those licenses keep the older eligibility rules while renewed at least 30 days before expiring."),
        ),
        official_hosts=('www.austintexas.gov', 'services.austintexas.gov', 'financeonline.austintexas.gov', 'comptroller.texas.gov'),
        answer_checks=(austin_answer_issues,),
    ),
}

OFFICIAL_HOSTS = frozenset(host for config in CITY_CONFIG.values() for host in config.official_hosts)


def answer_issues(profile_id, facts):
    """Run only checks registered for the selected profile."""
    config = CITY_CONFIG.get(profile_id, CityConfig())
    return tuple(issue for check in config.answer_checks for issue in check(facts))
