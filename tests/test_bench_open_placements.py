"""The benchmark script is operational tooling, but its helpers still get tested."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from bench_open_placements import _time_ms, bench  # noqa: E402


def test_time_ms_runs_fn_repeats_times_and_returns_non_negative_ms():
    calls = []
    assert _time_ms(lambda: calls.append(1), repeats=3) >= 0.0
    assert len(calls) == 3


def test_bench_reports_view_timings(tmp_path):
    import sqlite3

    from db import init_db

    db_path = tmp_path / "bench.db"
    conn = sqlite3.connect(db_path)
    init_db(conn)
    conn.execute(
        "INSERT INTO tournaments (id, name, date, player_count, division) "
        "VALUES ('play-1', 'Test Cup', '2026-07-01', 32, 'open')"
    )
    conn.execute(
        "INSERT INTO placements (tournament_id, standing, player_name, archetype) "
        "VALUES ('play-1', 1, 'tester', 'Wailord')"
    )
    conn.commit()
    conn.close()

    results = bench(str(db_path))
    assert "open_placements_count" in results
    assert "archetype_ids" in results
    assert all(value >= 0.0 for value in results.values())
