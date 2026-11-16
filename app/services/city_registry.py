"""Reviewed city extensions: fields, source hosts, display conditions and checks.

Add one entry here only when a profile needs extra inputs, checks, conditional
questions or new source hosts. This trusted code configuration is never
populated from submitted data.
"""

from dataclasses import dataclass
from app.services.field_types import Field, YES_NO


@dataclass(frozen=True)
class CityConfig:
    fields: tuple = ()
    official_hosts: tuple = ()
    answer_checks: tuple = ()
    context_fields: tuple = ()
    # (field, ((controlling_field, (allowed values...)), ...)): ask the field only when every
    # controlling answer is known and allowed. Hidden answers are discarded before assessment.
    show_if: tuple = ()


def san_francisco_answer_issues(facts):
    """Flag San Francisco residence answers that contradict each other."""
    nights = facts["resident_nights"]
    if facts["primary_residence"] is False and facts["full_year_resident"] is True and nights is not None and nights >= 275:
        return ("San Francisco primary-residence and resident-night answers differ; review the unit and occupancy evidence. A "
                "separate hard failure still applies when confirmed.",)
    return ()


TENANT = (("ownership_status", ("tenant",)),)
OWNER = (("ownership_status", ("owner",)),)

CITY_CONFIG = {
    "example_city": CityConfig(
        fields=(
            Field("special_restrictions", "Does the fictional property have a special restriction?", "boolean", YES_NO,
                  group="example_city", hint="Demo only: choose No for the sample without review conditions."),
        ),
        official_hosts=(),
    ),
    "nyc": CityConfig(
        fields=(
            Field("permanent_occupant", "Have you lived in this NYC unit for at least 30 days in a row?", "boolean", YES_NO,
                  group="nyc", hint="As a permanent occupant, not as a boarder, roomer, or lodger."),
            Field("counted_guests", "How many guests will stay at once, not counting children under four?", "integer", maximum=100,
                  group="nyc", hint="Count children aged four or older. A total is enough; no ages or names."),
            Field("tenant_lease_permission", "Do your lease and other agreements allow you to host?",
                  "boolean", YES_NO, group="nyc", hint="Do not share your lease."),
        ),
        official_hosts=('www.nyc.gov', 'www.tax.ny.gov', 'codelibrary.amlegal.com'),
        show_if=(("tenant_lease_permission", TENANT),),
    ),
    "san_francisco": CityConfig(
        context_fields=('host_present',),
        fields=(
            Field("unhosted_nights", "How many nights a year will guests stay while you are away?", "integer",
                  group="san_francisco", hint="Count nights when you will not sleep in the same unit as guests."),
            Field("full_year_resident", "Have you owned or rented this unit for the whole previous calendar year?",
                  "boolean", YES_NO, group="san_francisco"),
            Field("resident_nights", "How many nights this year will you live in the unit?", "integer",
                  group="san_francisco"),
            Field("prior_60_nights", "Will you have lived in the unit for 60 nights in a row before applying?",
                  "boolean", YES_NO, group="san_francisco"),
        ),
        official_hosts=('sfplanning.org', 'sftreasurer.org', 'codelibrary.amlegal.com'),
        answer_checks=(san_francisco_answer_issues,),
        show_if=(("unhosted_nights", (("host_present", (False,)),)),
                 ("resident_nights", (("full_year_resident", (True,)),))),
    ),
    "boston": CityConfig(
        fields=(
            Field("boston_category", "Which Boston rental category fits?", options=(
                ("limited_share", "Limited Share — part of your primary residence; you are present"),
                ("home_share", "Home Share — your primary residence"),
                ("owner_adjacent", "Owner-Adjacent — separate unit in the qualifying building where you live")),
                  group="boston", section="property", hint="Leave blank if you are not sure."),
            Field("boston_residency", "Have you lived (or will you live) in your Boston home at least nine months of a 12-month period?",
                  "boolean", YES_NO, group="boston",
                  hint="Nine of the past 12 months, or an intention to live there nine of the next 12. For Owner-Adjacent, this is "
                       "your own home in the building."),
        ),
        official_hosts=('content.boston.gov', 'www.boston.gov', 'malegislature.gov', 'codelibrary.amlegal.com'),
        show_if=(("primary_residence", (("boston_category", ("limited_share", "home_share")),)),
                 ("guest_count", (("boston_category", ("limited_share", "home_share")),))),
    ),
    "princeton": CityConfig(
        fields=(
            Field("princeton_arrangement", "Which describes the unit you would rent?", options=(
                ("principal_residence", "It is my principal residence"),
                ("second_unit", "A second unit in the two-family or multiple dwelling where I live"),
                ("adu", "An ADU on the property where I live"),
                ("none", "None of these")),
                  group="princeton", section="property",
                  hint="Up to two units of a two-family or multiple dwelling may qualify."),
            Field("princeton_residence_tests", "Does your principal residence meet all three Princeton tests?", "boolean", YES_NO,
                  group="princeton", section="status",
                  hint="You spend most non-working time there, it is the center of your domestic life, and it is the legal address "
                       "on your driver's license, voter registration, or state ID."),
            Field("princeton_lease_authorized", "Is your lease at least six months, and has the owner authorized short-term subletting?",
                  "boolean", YES_NO, group="princeton", section="status", hint="Do not share your lease."),
            Field("princeton_transition_permit", "Do you hold a Princeton transition permit (§ 16-88(c)) for this unit?", "boolean", YES_NO,
                  group="princeton", section="status",
                  hint="Only for units rented short-term before the ordinance took effect whose operator applied within 30 days. "
                       "It lasts 36 months."),
        ),
        official_hosts=('www.princetonnj.gov', 'princetonnj.gov', 'www.nj.gov'),
        show_if=(("princeton_residence_tests", (("princeton_arrangement", ("principal_residence", "second_unit", "adu")),)),
                 ("princeton_transition_permit", (("princeton_arrangement", ("none",)),)),
                 ("princeton_lease_authorized", TENANT)),
    ),
    "philadelphia": CityConfig(
        fields=(
            Field("phl_use_category", "Do you live in the unit you would rent?", options=(
                ("limited_lodging", "Yes, it is my primary residence (Limited Lodging)"),
                ("visitor_accommodation", "No, nobody lives there as a primary resident (Visitor Accommodations)")),
                  group="philadelphia", section="rental",
                  hint="In a duplex, answer about the unit you would rent, not the one you live in."),
            Field("phl_owner_homestead", "Do you live there and qualify for the homestead exemption on it?",
                  "boolean", YES_NO, group="philadelphia", section="status", hint="This tool does not check property records."),
            Field("phl_tenant_domicile", "Do you live there more than half the year, with the owner's written permission to host?",
                  "boolean", YES_NO, group="philadelphia", section="status", hint="Do not share your lease."),
            Field("phl_unrelated_within_three", "Will no more than three unrelated people, including you and the guests, stay at one time?",
                  "boolean", YES_NO, group="philadelphia", section="rental",
                  hint="People related by blood, marriage, life partnership, adoption, or foster-child status do not count as "
                       "unrelated to each other. Do not list names or relationships."),
        ),
        official_hosts=('www.phila.gov', 'www.pa.gov'),
        show_if=(("phl_owner_homestead", OWNER + (("phl_use_category", ("limited_lodging",)),)),
                 ("phl_tenant_domicile", TENANT + (("phl_use_category", ("limited_lodging",)),)),
                 ("phl_unrelated_within_three", (("phl_use_category", ("limited_lodging",)),))),
    ),
    "washington": CityConfig(
        fields=(
            Field("dc_homestead", "Are you eligible for DC's Homestead Tax Deduction for this property?", "boolean", YES_NO,
                  group="washington", section="status", hint="DC defines your primary residence this way."),
            Field("dc_association", "Is the property in a condo, co-op, or homeowner association?", options=(
                ("none", "No association"), ("permits", "Yes, and it allows short-term rentals"),
                ("prohibits", "Yes, and it does not allow short-term rentals")),
                  group="washington", section="property"),
            Field("dc_host_on_premises", "Will you be on the property during every stay?", "boolean", YES_NO,
                  group="washington", section="rental",
                  hint="Living elsewhere on the same property, such as upstairs while renting the basement, counts. Choose No if "
                       "guests ever have the property while you are away."),
            Field("dc_vacation_nights", "How many nights a year will guests stay while you are away?", "integer",
                  group="washington", section="rental"),
            Field("dc_vacation_exemption", "Has DLCP approved a work or medical exemption from the 90-night limit?", "boolean", YES_NO,
                  group="washington", section="rental",
                  hint="Only for work outside DC or serious health treatment for more than 90 days a year."),
        ),
        official_hosts=('dlcp.dc.gov', 'code.dccouncil.gov', 'otr.cfo.dc.gov', 'dcregs.dc.gov'),
        show_if=(("dc_homestead", OWNER),
                 ("dc_vacation_nights", (("dc_host_on_premises", (False,)),)),
                 ("dc_vacation_exemption", (("dc_host_on_premises", (False,)),))),
    ),
    "austin": CityConfig(
        fields=(
            Field("austin_site_type", "How many housing units are on the whole property?", options=(
                ("three_or_fewer", "Three or fewer (for example a house, duplex, or house with an ADU)"),
                ("four_plus_residential", "Four or more, with no commercial use"),
                ("four_plus_mixed_use", "Four or more, with at least one commercial use")),
                  group="austin", section="property", hint="Count every housing unit on the site, not just yours."),
            Field("austin_individual_owner", "Is the unit owned only by individuals, or by a trust or LLC made up only of individuals?",
                  "boolean", YES_NO, group="austin", section="status",
                  hint="A corporation, or an LLC with a company as a member, does not qualify."),
            Field("austin_strs_on_site", "How many short-term rentals will you run on this property, including this one?", "integer",
                  minimum=1, maximum=100, group="austin", section="rental"),
            Field("austin_other_site_within_1000ft", "Do you run, or plan, a short-term rental on another small property within "
                                                     "1,000 feet?",
                  "boolean", YES_NO, group="austin", section="rental",
                  hint="Count other properties with three or fewer units, including ones held through a trust or LLC you are part of."),
            Field("austin_existing_license", "Did this unit have an Austin STR license on September 30, 2025 that has been renewed "
                                             "on time since?",
                  "boolean", YES_NO, group="austin", section="status",
                  hint="Those licenses keep the older rules as long as each renewal is filed at least 30 days before expiring."),
        ),
        official_hosts=('www.austintexas.gov', 'services.austintexas.gov', 'financeonline.austintexas.gov', 'comptroller.texas.gov'),
        show_if=(("austin_individual_owner", (("austin_site_type", ("three_or_fewer",)),)),
                 ("austin_other_site_within_1000ft", (("austin_site_type", ("three_or_fewer",)),)),
                 ("austin_strs_on_site", (("austin_site_type", ("three_or_fewer", "four_plus_residential", "four_plus_mixed_use")),))),
    ),
}

OFFICIAL_HOSTS = frozenset(host for config in CITY_CONFIG.values() for host in config.official_hosts)


def answer_issues(profile_id, facts):
    """Run only checks registered for the selected profile."""
    config = CITY_CONFIG.get(profile_id, CityConfig())
    return tuple(issue for check in config.answer_checks for issue in check(facts))


def display_conditions(profile_id):
    """Return {field: ((controlling_field, allowed_values), ...)} for one profile."""
    return dict(CITY_CONFIG.get(profile_id, CityConfig()).show_if)


def hidden_fields(profile_id, facts):
    """Fields whose display conditions are unmet; their answers must not be used."""
    return {name for name, conditions in display_conditions(profile_id).items()
            if not all(facts.get(field) in allowed for field, allowed in conditions)}
