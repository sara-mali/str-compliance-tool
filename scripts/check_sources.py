"""Read-only, low-rate checks of official URLs cited by verified STR profiles.

This detects possible source changes. It never interprets law or edits profiles,
source logs, verification dates, tests, or the tracked baseline.
"""

import argparse
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import time
from urllib import error, request, robotparser
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.services.rule_loader import OFFICIAL_HOSTS, load_profiles  # noqa: E402


BASELINE = ROOT / "docs" / "source-monitoring" / "baseline.json"
REPORT_DIR = ROOT / "docs" / "source-monitoring" / "reports"
USER_AGENT = "STR-Compass-SourceMonitor/1.0 (academic read-only source review)"
MAX_BYTES = 2_000_000
ROBOTS_MAX_BYTES = 256_000
MIN_DELAY_SECONDS = 2.0
DEFAULT_TIMEOUT_SECONDS = 10.0


class TextOnly(HTMLParser):
    """Extract visible HTML text while ignoring code and styling."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "svg"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript", "svg"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def normalized_hash(body, content_type, charset="utf-8"):
    """Hash bounded HTML or plain text after whitespace and markup normalization."""
    if content_type not in {"text/html", "text/plain"}:
        return None
    try:
        text = body.decode(charset or "utf-8", errors="replace")
    except LookupError:
        text = body.decode("utf-8", errors="replace")
    if content_type == "text/html":
        parser = TextOnly()
        parser.feed(text)
        text = " ".join(parser.parts)
    text = " ".join(text.split())
    if not text:
        return None
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def allowed_url(url):
    """Only permit public HTTPS URLs on the profile loader's official host list."""
    try:
        parsed = urlsplit(url)
        return (parsed.scheme == "https" and parsed.hostname in OFFICIAL_HOSTS
                and not parsed.username and not parsed.password
                and parsed.port in {None, 443})
    except ValueError:
        return False


class OfficialRedirects(request.HTTPRedirectHandler):
    """Refuse cross-host or nonofficial redirects before any second request."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed_url(newurl) or urlsplit(newurl).hostname != urlsplit(req.full_url).hostname:
            raise ValueError("Redirect leaves the original official host or HTTPS")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class SourceClient:
    """Fetch public sources with robots checks, fixed bounds, and global pacing."""

    def __init__(self, timeout=DEFAULT_TIMEOUT_SECONDS, delay=MIN_DELAY_SECONDS,
                 opener=None, sleep=time.sleep, now=time.monotonic):
        self.timeout = timeout
        self.delay = max(delay, MIN_DELAY_SECONDS)
        self.opener = opener or request.build_opener(OfficialRedirects())
        self.sleep = sleep
        self.now = now
        self.last_request = None
        self.last_by_host = {}
        self.robots = {}
        self.blocked_hosts = set()

    def _open(self, url, host_delay=0):
        host = urlsplit(url).hostname
        waits = []
        if self.last_request is not None:
            waits.append(self.delay - (self.now() - self.last_request))
        if host in self.last_by_host:
            waits.append(host_delay - (self.now() - self.last_by_host[host]))
        if waits and max(waits) > 0:
            self.sleep(max(waits))
        self.last_request = self.now()
        self.last_by_host[host] = self.last_request
        req = request.Request(url, headers={"User-Agent": USER_AGENT,
                                            "Accept-Encoding": "identity"})
        return self.opener.open(req, timeout=self.timeout)

    def _robots_for(self, url):
        host = urlsplit(url).hostname
        if host in self.robots:
            return self.robots[host]
        robots_url = f"https://{host}/robots.txt"
        try:
            with self._open(robots_url) as response:
                status = response.status
                if status != 200:
                    raise RuntimeError(f"robots.txt returned HTTP {status}")
                body = response.read(ROBOTS_MAX_BYTES + 1)
                if len(body) > ROBOTS_MAX_BYTES:
                    raise RuntimeError("robots.txt exceeds safe size limit")
                policy = robotparser.RobotFileParser()
                policy.parse(body.decode("utf-8", errors="replace").splitlines())
        except error.HTTPError as exc:
            if exc.code == 404:
                policy = robotparser.RobotFileParser()
                policy.parse([])
            else:
                self.blocked_hosts.add(host)
                raise RuntimeError(f"robots.txt returned HTTP {exc.code}") from exc
        except (error.URLError, TimeoutError, OSError, ValueError) as exc:
            self.blocked_hosts.add(host)
            raise RuntimeError(f"robots.txt could not be checked: {exc}") from exc
        self.robots[host] = policy
        return policy

    def check(self, url, checked_at):
        """Return bounded response metadata, without retrying blocked or failed URLs."""
        result = {"checked_at": checked_at, "http_status": None, "final_url": None,
                  "content_type": None, "etag": None, "last_modified": None,
                  "sha256": None, "finding": None, "unavailable": False}
        if not allowed_url(url):
            result["finding"] = "URL is not an allowed official HTTPS source"
            return result
        host = urlsplit(url).hostname
        if host in self.blocked_hosts:
            result["finding"] = "Host was blocked or rate-limited earlier in this run"
            return result
        try:
            policy = self._robots_for(url)
            if not policy.can_fetch(USER_AGENT, url):
                result["finding"] = "robots.txt disallows this request"
                return result
            with self._open(url, policy.crawl_delay(USER_AGENT) or 0) as response:
                result["http_status"] = response.status
                result["final_url"] = response.geturl()
                result["content_type"] = response.headers.get_content_type()
                result["etag"] = response.headers.get("ETag")
                result["last_modified"] = response.headers.get("Last-Modified")
                if response.status != 200:
                    result["finding"] = f"HTTP {response.status}"
                elif result["content_type"] == "application/pdf":
                    result["finding"] = "PDF content needs human comparison; no PDF body stored"
                elif result["content_type"] not in {"text/html", "text/plain"}:
                    result["finding"] = "Unexpected content type; body not read"
                else:
                    body = response.read(MAX_BYTES + 1)
                    if len(body) > MAX_BYTES:
                        result["finding"] = "Page exceeds safe read limit"
                    else:
                        charset = response.headers.get_content_charset() or "utf-8"
                        result["sha256"] = normalized_hash(body, result["content_type"], charset)
                        if result["sha256"] is None:
                            result["finding"] = "No readable text on page"
        except error.HTTPError as exc:
            result["http_status"] = exc.code
            result["final_url"] = exc.geturl()
            result["etag"] = exc.headers.get("ETag") if exc.headers else None
            result["last_modified"] = exc.headers.get("Last-Modified") if exc.headers else None
            result["finding"] = f"HTTP {exc.code}"
            result["unavailable"] = True
            if exc.code in {401, 403, 429}:
                self.blocked_hosts.add(host)
        except (error.URLError, TimeoutError, OSError) as exc:
            result["finding"] = str(exc)
            result["unavailable"] = True
        except (ValueError, RuntimeError) as exc:
            result["finding"] = str(exc)
        return result


def discover_sources():
    """Deduplicate URLs cited by verified real-city profile rules."""
    sources = {}
    for profile in load_profiles():
        if profile["kind"] != "verified_municipality" or not profile["verified"]:
            continue
        for rule in profile["rules"]:
            sources.setdefault(rule["source_url"], set()).add(profile["name"])
    return {url: sorted(cities) for url, cities in sorted(sources.items())}


def compare(current, baseline):
    """Classify a check without changing the tracked baseline."""
    finding = current.get("finding")
    status = current.get("http_status")
    if current.get("unavailable") or (status is not None and status != 200):
        return "unavailable"
    if finding:
        return "needs_manual_review"
    if not current.get("sha256") or not current.get("final_url"):
        return "needs_manual_review"
    if not baseline or not baseline.get("sha256"):
        return "new"
    keys = ("http_status", "final_url", "sha256", "etag", "last_modified")
    return "unchanged" if all(current.get(key) == baseline.get(key) for key in keys) else "changed"


def comparison_detail(current, baseline, result):
    """Explain what a reviewer should inspect without interpreting the change."""
    labels = {"http_status": "HTTP status", "final_url": "final URL",
              "sha256": "normalized text hash", "etag": "ETag",
              "last_modified": "Last-Modified"}
    changed = ([label for key, label in labels.items()
                if current.get(key) != baseline.get(key)] if baseline else [])
    if result == "changed":
        return "Changed: " + ", ".join(changed)
    if result == "new":
        return "No readable-text baseline hash"
    finding = current.get("finding")
    if changed:
        return f"{finding or 'Review'}; metadata differs: {', '.join(changed)}"
    return finding


def load_baseline(path=BASELINE):
    """Read the committed metadata snapshot; never write it during checks."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != 1 or not isinstance(data.get("sources"), dict):
        raise ValueError("Invalid source-monitoring baseline")
    return data["sources"]


def report_markdown(checks, checked_at):
    """Render an actionable, human-readable report without webpage content."""
    totals = {state: sum(item["result"] == state for item in checks.values()) for state in
              ("unchanged", "changed", "new", "unavailable", "needs_manual_review")}
    lines = ["# STR source-monitor report", "", f"Checked: {checked_at}", "",
             "This reports possible source changes, not legal changes. Human review is required for every flagged URL.", "",
             " | ".join(f"{state}: **{count}**" for state, count in totals.items()), "",
             "| Source URL | City | Checked at (UTC) | Result | HTTP | Final URL | ETag | Last-Modified | SHA-256 | Finding |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for url, item in checks.items():
        data = item["current"]
        fields = (f"<{url}>", ", ".join(item["cities"]), data.get("checked_at"), item["result"],
                  data.get("http_status"), data.get("final_url"), data.get("etag"),
                  data.get("last_modified"), data.get("sha256"), item.get("detail") or data.get("finding"))
        lines.append("| " + " | ".join(str(value or "—").replace("|", "\\|").replace("\n", " ")
                                     for value in fields) + " |")
    lines += ["", "Review flagged official pages manually before any rule, test, source-log,",
              "baseline, or `last_verified` update. An unchanged page does not prove the law is unchanged.", ""]
    return "\n".join(lines)


def run(offline=False, report_dir=REPORT_DIR):
    """Check each source once, write only a timestamped report, and return its path/status."""
    checked_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    baseline = load_baseline()
    client = SourceClient()
    checks = {}
    for url, cities in discover_sources().items():
        source_checked_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        current = (client.check(url, source_checked_at) if not offline else
                   {"checked_at": source_checked_at, "http_status": None, "final_url": None,
                    "sha256": None, "finding": "Offline mode: no network request made"})
        result = compare(current, baseline.get(url))
        checks[url] = {"cities": cities, "current": current, "result": result,
                       "detail": comparison_detail(current, baseline.get(url), result)}
    report_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = report_dir / f"source-report-{stamp}.md"
    with path.open("x", encoding="utf-8") as output:
        output.write(report_markdown(checks, checked_at))
    flagged = sum(item["result"] != "unchanged" for item in checks.values())
    print(f"Checked {len(checks)} official URLs; {flagged} need review. Report: {path}")
    return path, 1 if flagged else 0


def main():
    """Run the monitor locally or in CI; nonzero exit visibly flags review work."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Generate a report without network requests")
    args = parser.parse_args()
    try:
        _, code = run(offline=args.offline)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Source monitor could not run safely: {exc}", file=sys.stderr)
        return 2
    return code


if __name__ == "__main__":
    raise SystemExit(main())
