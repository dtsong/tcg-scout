#!/usr/bin/env python3
"""Smoke-test the live site and check that it serves fresh data.

Usage:
    python3 scripts/smoke_test.py [--site URL] [--attempts N] [--delay SECONDS]

The pages come from the live ``/data/formats.json``, not a hard-coded list, so
a format rotation does not break the test. For every active format that has
data, the test loads the dashboard and the detail page of its top archetype.
It also fails when the newest ``generated_at`` across active formats is older
than ``STALE_HOURS``, or (with ``--manifest``) older than the release that
``web/data-manifest.json`` names, less ``RELEASE_SLACK``: either way the site
did not pick up the latest data release.

``--attempts`` retries the whole check, which gives a Vercel deploy time to
finish when a manifest push starts the run. Exit status 0 means healthy.
The Harness ``scout_monitor`` pipeline runs this; its failure is the alert.

Uses only stdlib, so no install step is needed.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

DEFAULT_SITE = "https://scout.trainerlab.io"
STALE_HOURS = 72
# The export runs before the release upload, so live data predates the
# archive stamp by the validate and publish time. Releases are a day apart.
RELEASE_SLACK = timedelta(hours=2)
STAMP_FORMAT = "%Y%m%dT%H%M%SZ"
TIMEOUT_SECONDS = 15

# fetch(url) -> (status, body). Status 0 means the request did not complete.
Fetch = Callable[[str], tuple[int, bytes]]


def http_fetch(url: str) -> tuple[int, bytes]:
    req = urllib.request.Request(
        url, headers={"Cache-Control": "no-cache", "User-Agent": "scout-smoke-test"}
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except (OSError, ValueError):
        return 0, b""


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def release_time(manifest_path: Path) -> datetime:
    """Return the newest archive stamp in a data manifest."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    stamp = max(a["created_at"] for a in manifest["archives"])
    return datetime.strptime(stamp, STAMP_FORMAT).replace(tzinfo=UTC)


def check_site(
    site: str, fetch: Fetch, now: datetime, release: datetime | None = None
) -> list[str]:
    """Return a list of failures; an empty list means the site is healthy."""
    site = site.rstrip("/")
    failures: list[str] = []

    def get(path: str, label: str) -> bytes | None:
        status, body = fetch(f"{site}{path}")
        if status != 200:
            failures.append(f"{label}: HTTP {status or 'no response'} ({site}{path})")
            return None
        print(f"OK: {label} ({site}{path})")
        return body

    get("/", "Homepage")
    raw_formats = get("/data/formats.json", "Formats index")
    if raw_formats is None:
        return failures
    try:
        formats = json.loads(raw_formats)
    except ValueError:
        return [*failures, "Formats index: not valid JSON"]

    active = [f for f in formats if f.get("status") == "active" and f.get("generated_at")]
    if not active:
        return [*failures, "Formats index: no active format has data"]

    for fmt in active:
        slug = fmt["slug"]
        get(f"/{slug}", f"Dashboard {slug}")
        raw_meta = get(f"/data/{slug}/meta.json", f"Meta {slug}")
        if raw_meta is None:
            continue
        try:
            archetypes = json.loads(raw_meta).get("archetypes") or []
        except (ValueError, AttributeError):
            failures.append(f"Meta {slug}: not valid JSON")
            continue
        if archetypes and archetypes[0].get("slug"):
            top = archetypes[0]["slug"]
            get(f"/{slug}/archetypes/{top}", f"Archetype {slug}/{top}")

    newest = max(_parse_time(f["generated_at"]) for f in active)
    age_hours = (now - newest).total_seconds() / 3600
    if age_hours > STALE_HOURS:
        failures.append(
            f"Live data is {age_hours:.0f}h old (threshold {STALE_HOURS}h); "
            f"newest export {newest:%Y-%m-%d %H:%M} UTC"
        )
    else:
        print(f"OK: live data is {age_hours:.0f}h old (threshold {STALE_HOURS}h)")
    if release is not None:
        if newest < release - RELEASE_SLACK:
            failures.append(
                f"Live data ({newest:%Y-%m-%d %H:%M} UTC) predates the release in the "
                f"manifest ({release:%Y-%m-%d %H:%M} UTC); the deploy did not pick it up"
            )
        else:
            print(f"OK: live data matches the release of {release:%Y-%m-%d %H:%M} UTC")
    return failures


def main(argv: list[str] | None = None, fetch: Fetch = http_fetch) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", default=DEFAULT_SITE)
    parser.add_argument("--attempts", type=int, default=1)
    parser.add_argument("--delay", type=float, default=60.0)
    parser.add_argument("--manifest", type=Path, help="data manifest the site must serve")
    args = parser.parse_args(argv)
    release = release_time(args.manifest) if args.manifest else None

    failures: list[str] = []
    for attempt in range(1, args.attempts + 1):
        failures = check_site(args.site, fetch, datetime.now(UTC), release)
        if not failures:
            print("Smoke test passed")
            return 0
        if attempt < args.attempts:
            print(f"Attempt {attempt}/{args.attempts} failed; retrying in {args.delay:.0f}s")
            time.sleep(args.delay)

    print("Smoke test FAILED:")
    for failure in failures:
        print(f"  - {failure}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
