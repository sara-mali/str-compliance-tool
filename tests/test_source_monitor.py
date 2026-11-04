"""Source monitoring uses only fake HTTP responses; tests never access the network."""

from email.message import Message
from io import BytesIO
from urllib.error import HTTPError

import pytest

from scripts.check_sources import (OfficialRedirects, SourceClient, allowed_url, compare,
                                   comparison_detail,
                                   discover_sources, normalized_hash, report_markdown)


SOURCE = "https://sfplanning.org/str/become-certified-host"
ROBOTS = "https://sfplanning.org/robots.txt"
NOW = "2026-10-05T12:00:00+00:00"


class FakeResponse(BytesIO):
    def __init__(self, url, body, content_type="text/html", status=200, **headers):
        super().__init__(body)
        self.url = url
        self.status = status
        self.headers = Message()
        self.headers["Content-Type"] = content_type
        for name, value in headers.items():
            self.headers[name.replace("_", "-")] = value

    def geturl(self):
        return self.url


class FakeOpener:
    def __init__(self, responses):
        self.responses = responses
        self.requested = []

    def open(self, req, timeout):
        self.requested.append((req.full_url, timeout, req.get_header("User-agent")))
        item = self.responses[req.full_url]
        if isinstance(item, Exception):
            raise item
        return item


class Clock:
    def __init__(self):
        self.value = 0.0
        self.sleeps = []

    def now(self):
        return self.value

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.value += seconds


def client_with(responses):
    clock = Clock()
    opener = FakeOpener({ROBOTS: FakeResponse(ROBOTS, b"User-agent: *\nAllow: /\n", "text/plain")}
                        | responses)
    client = SourceClient(opener=opener, sleep=clock.sleep, now=clock.now)
    return client, opener, clock


def test_sources_are_supported_official_urls_and_deduplicated():
    sources = discover_sources()
    assert len(sources) == 34
    assert sources[SOURCE] == ["San Francisco"]
    assert all(allowed_url(url) for url in sources)
    assert not allowed_url("http://sfplanning.org/str/become-certified-host")
    assert not allowed_url("https://sfplanning.org.evil.example/str")
    assert not allowed_url("https://sfplanning.org:8443/str")


def test_normalization_ignores_markup_script_and_whitespace():
    first = normalized_hash(b"<h1> A </h1><script>random()</script><p>B</p>", "text/html")
    second = normalized_hash(b"<h1>A</h1><style>.x{}</style><p> B </p>", "text/html")
    assert first == second
    assert first != normalized_hash(b"A C", "text/plain")
    assert normalized_hash(b"anything", "application/pdf") is None
    assert normalized_hash(b"<script>only code</script>", "text/html") is None


def test_http_metadata_hash_pacing_and_comparison():
    response = FakeResponse(SOURCE, b"<h1>Official rule</h1>", ETag='"version-1"',
                            Last_Modified="Mon, 05 Oct 2026 10:00:00 GMT")
    client, opener, clock = client_with({SOURCE: response})
    current = client.check(SOURCE, NOW)
    assert current["http_status"] == 200
    assert current["final_url"] == SOURCE
    assert current["etag"] == '"version-1"'
    assert current["last_modified"] == "Mon, 05 Oct 2026 10:00:00 GMT"
    assert current["sha256"] == normalized_hash(b"Official rule", "text/plain")
    assert current["checked_at"] == NOW
    assert [item[0] for item in opener.requested] == [ROBOTS, SOURCE]
    assert all(item[1] == 10.0 and "STR-Compass" in item[2] for item in opener.requested)
    assert clock.sleeps == [2.0]
    assert compare(current, None) == "new"
    assert compare(current, current.copy()) == "unchanged"
    assert compare(current | {"sha256": "different"}, current) == "changed"
    assert compare(current | {"final_url": SOURCE + "?new"}, current) == "changed"
    assert compare(current | {"etag": '"version-2"'}, current) == "changed"
    assert comparison_detail(current | {"etag": '"version-2"'}, current, "changed") == "Changed: ETag"
    pdf = current | {"sha256": None, "finding": "PDF content needs human comparison"}
    assert "metadata differs: normalized text hash" in comparison_detail(pdf, current, "needs_manual_review")


def test_robots_disallow_prevents_source_request():
    opener = FakeOpener({ROBOTS: FakeResponse(ROBOTS, b"User-agent: *\nDisallow: /str/", "text/plain")})
    client = SourceClient(opener=opener, sleep=lambda _: None)
    result = client.check(SOURCE, NOW)
    assert result["finding"] == "robots.txt disallows this request"
    assert compare(result, None) == "needs_manual_review"
    assert [item[0] for item in opener.requested] == [ROBOTS]


@pytest.mark.parametrize("content_type,body,expected", [
    ("application/pdf", b"%PDF-1.4", "PDF content needs human comparison; no PDF body stored"),
    ("application/json", b'{"rule":1}', "Unexpected content type; body not read"),
    ("text/html", b"x" * 2_000_001, "Page exceeds safe read limit"),
    ("text/html", b"<style>only style</style>", "No readable text on page"),
])
def test_unreadable_or_unexpected_content_flags_review(content_type, body, expected):
    client, _, _ = client_with({SOURCE: FakeResponse(SOURCE, body, content_type)})
    result = client.check(SOURCE, NOW)
    assert result["finding"] == expected
    assert result["sha256"] is None
    assert compare(result, None) == "needs_manual_review"


def test_http_error_is_unavailable_and_rate_limit_blocks_host():
    limited = HTTPError(SOURCE, 429, "Too Many Requests", Message(), None)
    client, opener, _ = client_with({SOURCE: limited})
    first = client.check(SOURCE, NOW)
    second = client.check(SOURCE, NOW)
    assert first["http_status"] == 429
    assert compare(first, None) == "unavailable"
    assert "rate-limited" in second["finding"]
    assert [item[0] for item in opener.requested] == [ROBOTS, SOURCE]


def test_nonofficial_redirect_is_rejected_before_followup_request():
    handler = OfficialRedirects()
    from urllib.request import Request
    req = Request(SOURCE)
    with pytest.raises(ValueError, match="Redirect leaves"):
        handler.redirect_request(req, None, 302, "Found", Message(), "https://example.org/other")


def test_report_keeps_metadata_and_finding_visible():
    current = {"http_status": 200, "final_url": SOURCE, "sha256": "abc",
               "etag": '"v1"', "last_modified": None, "finding": None}
    report = report_markdown({SOURCE: {"cities": ["San Francisco"], "current": current,
                                       "result": "changed"}}, NOW)
    assert SOURCE in report
    assert "changed: **1**" in report
    assert "human review" in report.lower()
    assert "abc" in report
