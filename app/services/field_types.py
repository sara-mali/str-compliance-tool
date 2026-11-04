"""Shared immutable questionnaire field definition."""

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
    section: str = ""
    allow_unknown: bool = True  # False hides the explicit "I don't know" control; blank still means unknown.


YES_NO = (("yes", "Yes"), ("no", "No"))
