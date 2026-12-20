"""Tests for scripts/smoke_test.py (live-site smoke test run by scout_monitor)."""

import json
from datetime import UTC, datetime, timedelta

from scripts.smoke_test import check_site, main, release_time

SITE = "https://scout.example"
NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)


def _site(generated_at=NOW - timedelta(hours=5), missing=(), top="blaziken-dragapult"):
    formats = [
        {"slug": "hadou-seeker", "status": "active", "generated_at": generated_at.isoformat()},
        {"slug": "tpci-standard-2027", "status": "active", "generated_at": None},
        {"slug": "storm-emeralda", "status": "frozen", "generated_at": "2026-12-08T06:10:52"},
    ]
    pages = {
        "/": b"<html>",
        "/data/formats.json": json.dumps(formats).encode(),
        "/hadou-seeker": b"<html>",
        "/data/hadou-seeker/meta.json": json.dumps({"archetypes": [{"slug": top}]}).encode(),
        f"/hadou-seeker/archetypes/{top}": b"<html>",
    }
    requested: list[str] = []

    def fetch(url):
        path = url.removeprefix(SITE)
        requested.append(path)
        if path in missing or path not in pages:
            return 404, b""
        return 200, pages[path]

    return fetch, requested


def test_healthy_site_passes_and_skips_frozen_and_empty_formats():
    fetch, requested = _site()
    assert check_site(SITE, fetch, NOW) == []
    assert "/storm-emeralda" not in requested
    assert "/tpci-standard-2027" not in requested


def test_archetype_page_comes_from_live_meta_not_a_hard_coded_slug():
    fetch, requested = _site(top="gardevoir")
    assert check_site(SITE, fetch, NOW) == []
    assert "/hadou-seeker/archetypes/gardevoir" in requested


def test_missing_page_fails():
    fetch, _ = _site(missing={"/hadou-seeker/archetypes/blaziken-dragapult"})
    failures = check_site(SITE, fetch, NOW)
    assert len(failures) == 1
    assert "HTTP 404" in failures[0]


def test_stale_live_data_fails():
    fetch, _ = _site(generated_at=NOW - timedelta(hours=73))
    failures = check_site(SITE, fetch, NOW)
    assert len(failures) == 1
    assert "73h old" in failures[0]


def test_unreachable_formats_index_stops_early():
    fetch, _ = _site(missing={"/data/formats.json"})
    failures = check_site(SITE, fetch, NOW)
    assert failures == [f"Formats index: HTTP 404 ({SITE}/data/formats.json)"]


def test_main_exit_status():
    good, _ = _site(generated_at=datetime.now(UTC))
    bad, _ = _site(missing={"/"}, generated_at=datetime.now(UTC))
    assert main(["--site", SITE], fetch=good) == 0
    assert main(["--site", SITE, "--attempts", "2", "--delay", "0"], fetch=bad) == 1


def test_live_data_older_than_the_manifest_release_fails():
    fetch, _ = _site(generated_at=NOW - timedelta(hours=26))
    failures = check_site(SITE, fetch, NOW, release=NOW - timedelta(hours=1))
    assert len(failures) == 1
    assert "did not pick it up" in failures[0]


def test_live_data_exported_just_before_the_release_passes():
    fetch, _ = _site(generated_at=NOW - timedelta(minutes=30))
    assert check_site(SITE, fetch, NOW, release=NOW - timedelta(minutes=10)) == []


def test_release_time_reads_the_newest_archive(tmp_path):
    manifest = tmp_path / "data-manifest.json"
    manifest.write_text(
        json.dumps(
            {"archives": [{"created_at": "20261219T071153Z"}, {"created_at": "20261220T071153Z"}]}
        )
    )
    assert release_time(manifest) == datetime(2026, 12, 20, 7, 11, 53, tzinfo=UTC)
