"""Benchmark the dedup views and the per-archetype export query set.

Usage:
    .venv/bin/python scripts/bench_open_placements.py data/ninja-spinner.db

Run against a production-sized database before and after an index change.
Local databases are not representative: `data/ninja-spinner.db` has an empty
`cards` table, so parts of the export short-circuit that do not short-circuit
in production.
"""

import sqlite3
import sys
import time

ARCHETYPE_QUERIES = (
    ("archetype_ids", "SELECT p.id FROM open_placements p WHERE p.archetype = ?"),
    (
        "archetype_cards",
        """
        SELECT dc.card_id, dc.card_name, COUNT(*) AS n, SUM(dc.count) AS total
        FROM decklist_cards dc
        WHERE dc.placement_id IN (
            SELECT p.id FROM open_placements p WHERE p.archetype = ?
        )
        GROUP BY dc.card_id, dc.card_name
        """,
    ),
    ("archetype_avg", "SELECT AVG(standing) FROM open_placements WHERE archetype = ?"),
)


def _time_ms(fn, repeats: int = 3) -> float:
    """Mean wall time of `repeats` runs, in milliseconds."""
    start = time.perf_counter()
    for _ in range(repeats):
        fn()
    return (time.perf_counter() - start) / repeats * 1000


def bench(db_path: str) -> dict[str, float]:
    conn = sqlite3.connect(db_path)
    results: dict[str, float] = {}

    results["open_placements_count"] = _time_ms(
        lambda: conn.execute("SELECT COUNT(*) FROM open_placements").fetchone()
    )
    results["open_tournaments_count"] = _time_ms(
        lambda: conn.execute("SELECT COUNT(*) FROM open_tournaments").fetchone()
    )

    row = conn.execute(
        "SELECT archetype FROM placements GROUP BY archetype ORDER BY COUNT(*) DESC LIMIT 1"
    ).fetchone()
    if row:
        archetype = row[0]
        for label, sql in ARCHETYPE_QUERIES:
            results[label] = _time_ms(lambda s=sql: conn.execute(s, (archetype,)).fetchall())

    conn.close()
    return results


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    path = sys.argv[1]
    print(f"Benchmarking {path}")
    for label, ms in bench(path).items():
        print(f"  {label:26s} {ms:9.2f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
