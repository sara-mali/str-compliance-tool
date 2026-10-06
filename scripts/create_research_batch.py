"""Select a priority or alphabetical research queue without changing the registry."""

import argparse
import csv
from io import StringIO
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_municipality_registry import (  # noqa: E402
    COVERAGE_TIERS, FIELDS, REGISTRY_PATH, RESEARCH_STATUSES, RegistryError,
    read_registry, write_registry,
)


QUEUE_PATH = ROOT / "data" / "research_queue.csv"
PRIORITIES_PATH = ROOT / "data" / "expansion_priorities.csv"
PRIORITY_FIELDS = ("priority", "municipality_id", "name", "state", "rationale")


def read_priorities(path: Path = PRIORITIES_PATH) -> list[dict[str, str]]:
    """Read an explicit, contiguous priority order; reject duplicate identities."""
    try:
        with path.open(newline="", encoding="utf-8") as source:
            reader = csv.DictReader(source)
            if tuple(reader.fieldnames or ()) != PRIORITY_FIELDS:
                raise RegistryError("Priority CSV header does not match the documented schema")
            priorities = list(reader)
    except OSError as exc:
        raise RegistryError(f"Cannot read priorities {path}: {exc}") from exc
    if not priorities:
        raise RegistryError("Priority CSV has no municipalities")
    identities = set()
    for expected, item in enumerate(priorities, start=1):
        if (set(item) != set(PRIORITY_FIELDS)
                or any(not isinstance(item[field], str) for field in PRIORITY_FIELDS)
                or item["priority"] != str(expected)
                or not item["municipality_id"] or not item["name"].strip()
                or not item["state"].strip() or not item["rationale"].strip()):
            raise RegistryError("Priorities must be complete and consecutively numbered from 1")
        if item["municipality_id"] in identities:
            raise RegistryError("Priority CSV contains a duplicate municipality ID")
        identities.add(item["municipality_id"])
    return priorities


def select_batch(rows: list[dict[str, str]], limit: int = 10, state: str | None = None,
                 coverage_tier: str | None = None,
                 research_status: str | None = "not_started",
                 priorities: list[dict[str, str]] | None = None) -> list[dict[str, str]]:
    """Filter candidates, preserving priorities or using state/name/FIPS order."""
    if limit < 1:
        raise RegistryError("--limit must be at least 1")
    if coverage_tier is not None and coverage_tier not in COVERAGE_TIERS:
        raise RegistryError("Unknown coverage tier")
    if research_status is not None and research_status not in RESEARCH_STATUSES:
        raise RegistryError("Unknown research status")
    if priorities is None:
        ordered = sorted(rows, key=lambda row: (row["state"], row["name"].casefold(),
                                                row["municipality_id"]))
    else:
        by_id = {row["municipality_id"]: row for row in rows}
        ordered = []
        for item in priorities:
            row = by_id.get(item["municipality_id"])
            if row is None or row["name"] != item["name"] or row["state"] != item["state"]:
                raise RegistryError(f"Priority identity is absent or mismatched: {item['municipality_id']}")
            ordered.append(row)
    selected = (row for row in ordered
                if (state is None or row["state"] == state)
                and (coverage_tier is None or row["coverage_tier"] == coverage_tier)
                and (research_status is None or row["research_status"] == research_status))
    return list(selected)[:limit]


def batch_csv(rows: list[dict[str, str]]) -> str:
    """Render the same documented columns used by the registry."""
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def main(argv: list[str] | None = None) -> int:
    """Write a queue or print a dry run; never change registry research status."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=REGISTRY_PATH)
    parser.add_argument("--output", type=Path, default=QUEUE_PATH)
    parser.add_argument("--mode", choices=("priority", "alphabetical"), default="priority",
                        help="priority uses expansion_priorities.csv; alphabetical scans the registry")
    parser.add_argument("--priorities", type=Path, default=PRIORITIES_PATH)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--state", help="two-letter state abbreviation")
    parser.add_argument("--coverage-tier", choices=sorted(COVERAGE_TIERS) + ["any"], default="any")
    parser.add_argument("--research-status", choices=sorted(RESEARCH_STATUSES) + ["any"],
                        default="not_started")
    parser.add_argument("--dry-run", action="store_true", help="print CSV without writing the queue")
    args = parser.parse_args(argv)
    state = args.state.upper() if args.state else None
    if state is not None and (len(state) != 2 or not state.isalpha()):
        parser.error("--state must be a two-letter abbreviation")
    try:
        priorities = read_priorities(args.priorities) if args.mode == "priority" else None
        rows = select_batch(read_registry(args.registry), args.limit, state,
                            None if args.coverage_tier == "any" else args.coverage_tier,
                            None if args.research_status == "any" else args.research_status,
                            priorities)
        if args.dry_run:
            print(batch_csv(rows), end="")
        else:
            changed = write_registry(args.output, rows)
            print(f"Selected {len(rows)} municipalities; queue "
                  f"{'updated' if changed else 'unchanged'}: {args.output}")
    except RegistryError as exc:
        parser.exit(2, f"Research batch failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
