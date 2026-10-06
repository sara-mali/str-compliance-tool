"""Registry, queue, and template behavior without real network requests."""

import csv
from io import BytesIO
import json
from pathlib import Path

import pytest

from scripts import build_municipality_registry as registry
from scripts import create_city_research_template as template
from scripts import create_research_batch as batch


FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "tigerweb_incorporated_places.json")
                     .read_text(encoding="utf-8"))
SEED_PATH = Path(__file__).parent / "fixtures" / "seed_municipality_registry.csv"


def seed_rows():
    return registry.read_registry(SEED_PATH)


def test_existing_profile_seeds_are_conservative():
    rows = {row["municipality_id"]: row for row in registry.read_registry()}
    for identity, slug in (("us-3651000", "nyc"), ("us-2507000", "boston"),
                           ("us-0667000", "san_francisco")):
        row = rows[identity]
        assert (row["coverage_tier"], row["research_status"], row["profile_slug"]) == (
            "partial_profile", "needs_human_review", slug)
        assert row["last_reviewed"] == ""


class FakeCensusClient:
    def __init__(self, payload=FIXTURE):
        self.payload = payload
        self.calls = []

    def query(self, endpoint, **params):
        self.calls.append((endpoint, params))
        if endpoint == registry.STATES_URL:
            return {"features": self.payload["states"]}
        if params.get("returnCountOnly") == "true":
            return {"count": len(self.payload["places"])}
        offset = params["resultOffset"]
        return {"features": self.payload["places"][offset:offset + params["resultRecordCount"]]}


def test_fixed_official_layers_and_mocked_pagination(monkeypatch):
    monkeypatch.setattr(registry, "PAGE_SIZE", 2)
    client = FakeCensusClient()
    places, states = registry.fetch_incorporated_places(client)
    assert len(places) == 3
    assert states == {"06": "CA", "25": "MA", "36": "NY"}
    assert [call[1]["resultOffset"] for call in client.calls[2:]] == [0, 2]
    assert all(call[1]["returnGeometry"] == "false" for call in client.calls[2:])
    assert all(url.startswith("https://tigerweb.geo.census.gov/") for url, _ in client.calls)


def test_build_preserves_review_annotations_and_is_idempotent(tmp_path):
    path = tmp_path / "municipality_registry.csv"
    existing = seed_rows()
    assert registry.write_registry(path, existing)
    count, changed = registry.build_registry(path, FakeCensusClient())
    assert (count, changed) == (3, True)
    rows = registry.read_registry(path)
    nyc = next(row for row in rows if row["municipality_id"] == "us-3651000")
    assert nyc["name"] == "New York City"  # curated display name survives Census BASENAME
    assert nyc["coverage_tier"] == "partial_profile"
    assert nyc["research_status"] == "needs_human_review"
    assert nyc["profile_slug"] == "nyc"
    before = path.read_bytes()
    assert registry.build_registry(path, FakeCensusClient()) == (3, False)
    assert path.read_bytes() == before


def test_new_census_place_stays_unsupported_and_unresearched():
    row = registry.place_row(FIXTURE["places"][0]["attributes"], {"06": "CA"})
    assert row["municipality_id"] == "us-0667000"
    assert row["municipality_type"] == "city"
    assert row["coverage_tier"] == "unsupported"
    assert row["research_status"] == "not_started"
    assert row["official_website"] == row["population"] == row["last_reviewed"] == ""


def test_incomplete_census_page_does_not_overwrite_registry(tmp_path):
    path = tmp_path / "registry.csv"
    registry.write_registry(path, seed_rows())
    before = path.read_bytes()

    class Incomplete(FakeCensusClient):
        def query(self, endpoint, **params):
            if endpoint == registry.PLACES_URL and "resultOffset" in params:
                return {"features": []}
            return super().query(endpoint, **params)

    with pytest.raises(registry.RegistryError, match="pagination ended"):
        registry.build_registry(path, Incomplete())
    assert path.read_bytes() == before


def test_census_client_rejects_api_errors_and_paces_requests():
    requested, sleeps = [], []

    def opener(req, timeout):
        requested.append((req.full_url, timeout))
        return BytesIO(json.dumps({"error": {"message": "Unavailable"}}).encode())

    client = registry.CensusClient(opener=opener, sleep=sleeps.append)
    with pytest.raises(registry.RegistryError, match="Census API error"):
        client.query(registry.STATES_URL, where="1=1")
    with pytest.raises(registry.RegistryError, match="Census API error"):
        client.query(registry.STATES_URL, where="1=1")
    assert len(requested) == 2 and all(timeout == 20 for _, timeout in requested)
    assert sleeps == [1.0]


def test_offline_mode_validates_without_network_or_writes(tmp_path, capsys, monkeypatch):
    path = tmp_path / "registry.csv"
    registry.write_registry(path, seed_rows())
    before = path.read_bytes()
    monkeypatch.setattr(registry, "CensusClient", lambda: pytest.fail("network client constructed"))
    assert registry.main(["--offline", "--output", str(path)]) == 0
    assert "Offline: 3 registry rows" in capsys.readouterr().out
    assert path.read_bytes() == before


def test_batch_filters_sorts_limits_and_dry_run_does_not_write(tmp_path, capsys):
    rows = seed_rows()
    choices = batch.select_batch(rows, limit=2, research_status="needs_human_review")
    assert [row["municipality_id"] for row in choices] == ["us-0667000", "us-2507000"]
    assert [row["municipality_id"] for row in batch.select_batch(
        rows, state="NY", coverage_tier="partial_profile", research_status=None)] == ["us-3651000"]
    assert batch.select_batch(rows) == []  # no unsupported seed cities invented
    queue = tmp_path / "queue.csv"
    assert batch.main(["--mode", "alphabetical", "--registry", str(SEED_PATH), "--output", str(queue),
                       "--research-status", "needs_human_review", "--limit", "2",
                       "--dry-run"]) == 0
    output = capsys.readouterr().out
    assert list(csv.DictReader(output.splitlines()))[0]["municipality_id"] == "us-0667000"
    assert not queue.exists()
    assert batch.main(["--mode", "alphabetical", "--registry", str(SEED_PATH), "--output", str(queue),
                       "--research-status", "needs_human_review", "--limit", "2"]) == 0
    assert len(registry.read_registry(queue)) == 2


def test_priority_queue_order_filters_and_dry_run(tmp_path, capsys):
    priorities = batch.read_priorities()
    expected = ["us-3460900", "us-4260000", "us-1150000", "us-1714000", "us-4805000"]
    assert [item["municipality_id"] for item in priorities] == expected
    rows = registry.read_registry()
    selected = batch.select_batch(rows, priorities=priorities)
    assert [row["municipality_id"] for row in selected] == expected
    assert all(row["coverage_tier"] == "unsupported" and row["research_status"] == "not_started"
               for row in selected)
    assert [row["name"] for row in batch.select_batch(rows, state="IL", priorities=priorities)] == ["Chicago"]
    assert batch.select_batch(rows, research_status="needs_human_review", priorities=priorities) == []
    queue = tmp_path / "priority_queue.csv"
    assert batch.main(["--output", str(queue), "--dry-run"]) == 0
    output = capsys.readouterr().out
    assert [row["municipality_id"] for row in csv.DictReader(output.splitlines())] == expected
    assert not queue.exists()
    assert batch.main(["--output", str(queue)]) == 0
    assert [row["municipality_id"] for row in registry.read_registry(queue)] == expected


def test_priority_file_rejects_gaps_and_mismatched_identity(tmp_path):
    path = tmp_path / "priorities.csv"
    path.write_text("priority,municipality_id,name,state,rationale\n"
                    "2,us-3460900,Princeton,NJ,Research target.\n")
    with pytest.raises(registry.RegistryError, match="consecutively numbered"):
        batch.read_priorities(path)
    wrong = [{"priority": "1", "municipality_id": "us-3460900",
              "name": "Wrong name", "state": "NJ", "rationale": "Research target."}]
    with pytest.raises(registry.RegistryError, match="absent or mismatched"):
        batch.select_batch(registry.read_registry(), priorities=wrong)


def test_committed_queue_matches_intentional_priority_order():
    expected = [item["municipality_id"] for item in batch.read_priorities()]
    rows = registry.read_registry(batch.QUEUE_PATH)
    assert [row["municipality_id"] for row in rows] == expected
    assert all(row["coverage_tier"] == "unsupported" and row["research_status"] == "not_started"
               for row in rows)


def test_template_resolves_id_or_name_and_refuses_overwrite(tmp_path):
    rows = seed_rows()
    nyc = template.find_municipality(rows, municipality_id="us-3651000")
    assert template.find_municipality(rows, name="new york city", state="ny") == nyc
    path = template.create_template(nyc, tmp_path)
    assert path.name == "nyc.md"
    text = path.read_text()
    assert "State FIPS:** `36`" in text and "Place FIPS:** `51000`" in text
    assert "Official URL" in text and "manual_review_needed" in text
    with pytest.raises(registry.RegistryError, match="already exists"):
        template.create_template(nyc, tmp_path)
    assert path.read_text() == text
    assert template.create_template(nyc, tmp_path, force=True) == path


def test_existing_sf_source_filename_is_respected():
    sf = template.find_municipality(seed_rows(), municipality_id="us-0667000")
    assert template.slugify(sf["profile_slug"].replace("_", "-")) == "san-francisco"
