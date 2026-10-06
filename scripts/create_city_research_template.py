"""Create a non-destructive official-source research log from a registry row."""

import argparse
from pathlib import Path
import re
import sys
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_municipality_registry import (  # noqa: E402
    REGISTRY_PATH, RegistryError, read_registry,
)


SOURCE_DIR = ROOT / "docs" / "sources"


def find_municipality(rows: list[dict[str, str]], municipality_id: str | None = None,
                      name: str | None = None, state: str | None = None) -> dict[str, str]:
    """Require one exact registry identity; never infer a nearby municipality."""
    if municipality_id:
        matches = [row for row in rows if row["municipality_id"] == municipality_id]
    elif name and state:
        matches = [row for row in rows if row["name"].casefold() == name.casefold()
                   and row["state"] == state.upper()]
    else:
        raise RegistryError("Supply a registry ID or both municipality name and state")
    if len(matches) != 1:
        raise RegistryError("Municipality was not found uniquely in the registry")
    return matches[0]


def slugify(value: str) -> str:
    """Build a safe ASCII filename stem from a human-readable name."""
    ascii_name = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")
    if not slug:
        raise RegistryError("Municipality name cannot form a safe filename")
    return slug


def template_text(row: dict[str, str]) -> str:
    """Render an empty, review-first log; no rule or source is asserted."""
    return f"""# {row['name']}, {row['state']} — STR source research

- **Registry ID:** `{row['municipality_id']}`
- **State FIPS:** `{row['state_fips']}`
- **Place FIPS:** `{row['place_fips']}`
- **Municipality type:** {row['municipality_type']}
- **Coverage tier:** `{row['coverage_tier']}`
- **Research status:** `{row['research_status']}`
- **Official website to check:** {row['official_website'] or 'Not recorded; verify before using'}
- **Researcher / reviewer:** [record names or initials]
- **Research started:** [YYYY-MM-DD]

Only official city, county, state, or other government sources may support a rule. This file is a research workspace, not an approved municipal profile. Unresolved, conflicting, zoning-specific, building-specific, lease/HOA, and other property-specific conditions must remain `manual_review_needed`; do not infer legal permission.

## Official sources to locate

- [ ] Municipal ordinance or code text and effective date
- [ ] Official STR permit / registration page and agency guidance
- [ ] Primary-residence, host-presence, unit-type, guest, and rental-day rules
- [ ] Zoning, housing, inspection, safety, and insurance requirements
- [ ] City, county, and state tax guidance where applicable
- [ ] Amendments, exceptions, enforcement notices, and conflicting language

## Source entries

### Source 1 — [official title]

- **Official URL:** [direct official URL]
- **Accessed:** [YYYY-MM-DD]
- **Publisher / agency:** [name]
- **Exact topic and section:** [topic / ordinance section]
- **Supported rule, paraphrased:** [what the source actually says]
- **Clear enough to automate?** [yes / no / only with additional facts]
- **Missing facts or uncertainty:** [details]
- **Reviewer notes:** [independent review and decision]

Copy the source-entry block for each distinct official source. Follow an official ordinance link when agency guidance depends on it. Do not add a rule JSON file or change a verification date until a human has reviewed the source, the questionnaire facts, the conservative outcome, and focused tests.
"""


def create_template(row: dict[str, str], output_dir: Path = SOURCE_DIR,
                    force: bool = False) -> Path:
    """Create one source-log file; refuse to replace an existing log by default."""
    stem = (slugify(row["profile_slug"].replace("_", "-")) if row["profile_slug"]
            else f"{slugify(row['name'])}-{row['state'].lower()}")
    path = output_dir / f"{stem}.md"
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("w" if force else "x", encoding="utf-8") as output:
            output.write(template_text(row))
    except FileExistsError as exc:
        raise RegistryError(f"Research log already exists: {path}; use --force only if replacement is intended") from exc
    return path


def main(argv: list[str] | None = None) -> int:
    """Resolve a registry city and write its research template."""
    parser = argparse.ArgumentParser(description=__doc__)
    identity = parser.add_mutually_exclusive_group(required=True)
    identity.add_argument("--id", dest="municipality_id")
    identity.add_argument("--name")
    parser.add_argument("--state", help="required with --name")
    parser.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    parser.add_argument("--output-dir", type=Path, default=SOURCE_DIR)
    parser.add_argument("--force", action="store_true", help="replace an existing research log")
    args = parser.parse_args(argv)
    if bool(args.name) != bool(args.state):
        parser.error("--name requires --state, and --state requires --name")
    try:
        row = find_municipality(read_registry(args.registry), args.municipality_id,
                                args.name, args.state)
        path = create_template(row, args.output_dir, args.force)
    except RegistryError as exc:
        parser.exit(2, f"Research template failed: {exc}\n")
    print(f"Created research template: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
