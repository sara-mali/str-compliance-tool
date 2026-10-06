# Official-source monitoring

`scripts/check_sources.py` reads the official URLs cited by verified NYC, Boston, and San Francisco JSON profiles. It deduplicates URLs, checks each host's `robots.txt`, waits at least two seconds between requests, and reads at most 2 MB of HTML/plain text per source. It uses a ten-second timeout, does not log in or retry a blocked/rate-limited page, and refuses cross-host or non-HTTPS redirects. PDFs and unexpected or oversized content receive manual-review findings without storing their bodies.

The script compares HTTP status, final URL, `ETag`, `Last-Modified`, and a SHA-256 hash of normalized readable text with the tracked [metadata baseline](baseline.json). It writes a timestamped Markdown report under `docs/source-monitoring/reports/` and exits nonzero if any source is `changed`, `new`, `unavailable`, or `needs_manual_review`. Reports are ignored by Git locally and uploaded as GitHub Actions artifacts when the workflow runs. To disable network access while checking the reporting path, add `--offline`; every source will then be marked for manual review.

The GitHub workflow is scheduled for **Monday at 5:17 AM America/New_York** using GitHub's timezone-aware schedule, and it can also be started manually. GitHub may delay a scheduled run during heavy load; the cron expression specifies the intended start time.

```bash
.venv/bin/python scripts/check_sources.py
.venv/bin/python scripts/check_sources.py --offline
.venv/bin/python -m pytest -q
```

**A detected webpage or header change is only a possible source change, not a legal change.** A human must open and review every flagged official source. Only a human-approved update may change the baseline, municipal rule JSON, tests, source logs, or `last_verified` dates. Routine monitor runs never edit those files. An unchanged webpage does not guarantee that the law has not changed: the official page may lag enacted law, linked material may change separately, or relevant facts may live elsewhere.

The baseline contains response metadata only, never full webpage text or user submissions. A baseline entry with no hash is an initial unresolved reference, not a claim that content was verified. Review current reports and source material before manually accepting new metadata into the baseline. Treat inaccessible pages, PDF content, and header-only changes as review tasks; do not infer eligibility from monitor results.

The initial capture on October 6, 2026 reached 14 readable text pages. The city-linked code host returned HTTP 403 and was not retried; two NYC PDFs returned metadata but were not text-hashed. Those entries remain review findings until a person can compare their official content by permitted means. The baseline is a monitoring reference, not a new verification date for any city profile.
