"""Check the SQLite freeze with a clean rebuild and two repeat migrations.

Run from the repository root with python database/clean_rebuild_check.py.
"""

from __future__ import annotations

import re
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

DB_MANAGER = Path(__file__).resolve().with_name("db_manager.py")

# The published v1.2 inventory is the reference for this freeze check.
SEED_COUNTS = {
    "users": 3,
    "hubs": 3,
    "items": 3,
    "shipments": 1,
    "shipment_items": 2,
    "tracking_events": 2,
}
EXPECTED_OBJECTS = {
    "table": set(SEED_COUNTS),
    "index": {
        "idx_shipment_items_item_id",
        "idx_shipments_current_hub_id",
        "idx_shipments_sender_time",
        "idx_shipments_status_created_at",
        "idx_tracking_events_hub_time",
        "idx_tracking_events_lookup",
        "idx_tracking_events_status_time",
    },
    "trigger": {"trg_shipment_items_price"},
    "view": {"v_shipment_order_summary"},
}


def run(action: str, db: Path) -> str:
    result = subprocess.run(
        [sys.executable, str(DB_MANAGER), action, "--db", str(db)],
        capture_output=True, text=True,
    )
    if result.returncode:
        detail = (result.stdout + result.stderr).strip()
        raise ValueError(f"{action} exited with {result.returncode}\n{detail}")
    return result.stdout


def check_equal(label: str, actual: object, expected: object) -> None:
    if actual != expected:
        raise ValueError(f"{label}\n  expected {expected!r}\n  observed {actual!r}")
    print(f"PASS  {label}")


def check_fresh_schema(db: Path) -> None:
    with closing(sqlite3.connect(db)) as conn:
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        check_equal("schema version is 2", version, 2)
        for kind, expected in EXPECTED_OBJECTS.items():
            rows = conn.execute(
                "SELECT name FROM sqlite_master WHERE type = ? AND name NOT GLOB 'sqlite_*'", (kind,)
            )
            names = sorted(row[0] for row in rows)
            check_equal(f"frozen {kind} inventory ({len(expected)})", names, sorted(expected))

        counts = {
            table: conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            for table in SEED_COUNTS
        }
        check_equal("seed row counts match all six tables", counts, SEED_COUNTS)
        stock = conn.execute("SELECT stock_quantity FROM items WHERE sku = 'TECH-WM-001'").fetchone()
        check_equal("TECH-WM-001 starts with 120 units", stock, (120,))


def snapshot(db: Path) -> tuple[int, list[str]]:
    with closing(sqlite3.connect(db)) as conn:
        # iterdump includes rows, DDL and AUTOINCREMENT sequences. Recreating
        # a view or trigger can reorder its statements without changing them.
        return conn.execute("PRAGMA user_version").fetchone()[0], sorted(conn.iterdump())


def check_rebuild(db: Path) -> None:
    run("rebuild", db)
    print("PASS  rebuild from schema.sql in an empty directory")
    check_fresh_schema(db)

    fresh = snapshot(db)
    for attempt in (1, 2):
        run("migrate", db)
        if snapshot(db) != fresh:
            raise ValueError(f"migration {attempt} changed the schema, rows or user_version")
    print("PASS  both migrations preserved the schema, rows and user_version")

    results = []
    for line in run("verify", db).splitlines():
        fields = line.split()
        if fields and re.fullmatch(r"C[0-9]+", fields[0]):
            results.append((fields[0], fields[-1]))
    expected = [(f"C{number}", "PASS") for number in range(1, 13)]
    check_equal("all twelve integrity checks passed (C1-C12)", sorted(results), sorted(expected))


def main() -> int:
    try:
        with tempfile.TemporaryDirectory(prefix="lms-clean-") as folder:
            check_rebuild(Path(folder) / "lms.db")
    except (OSError, sqlite3.Error, ValueError) as error:
        print(f"FAIL  {error}")
        print("RESULT: FAIL")
        return 1

    print("RESULT: PASS - schema is frozen and rebuilds cleanly")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
