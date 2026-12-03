"""Regression coverage for the clean-rebuild command."""

import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from database import clean_rebuild_check as freeze


class TestCleanRebuild(unittest.TestCase):
    def test_cli_cleans_up_and_leaves_configured_database_untouched(self):
        with tempfile.TemporaryDirectory() as folder:
            existing = Path(folder) / "existing.db"
            existing.write_bytes(b"keep the configured database")
            env = {**os.environ, "TMPDIR": folder, "TEMP": folder, "TMP": folder,
                   "LMS_DB_PATH": str(existing)}
            result = subprocess.run([sys.executable, freeze.__file__], cwd=folder, env=env,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("RESULT: PASS", result.stdout)
            self.assertEqual(list(Path(folder).iterdir()), [existing])
            self.assertEqual(existing.read_bytes(), b"keep the configured database")

    def assert_rejected(self, run, reason):
        output = StringIO()
        with patch.object(freeze, "run", run), redirect_stdout(output):
            self.assertEqual(freeze.main(), 1, output.getvalue())
        self.assertIn(reason, output.getvalue())

    def test_detects_stock_changes_on_either_migration(self):
        run = freeze.run
        for changed_pass in (1, 2):
            with self.subTest(changed_pass=changed_pass):
                migrations = 0

                def change_stock(action, db):
                    nonlocal migrations
                    output = run(action, db)
                    if action == "migrate":
                        migrations += 1
                        if migrations == changed_pass:
                            with closing(sqlite3.connect(db)) as conn:
                                conn.execute("UPDATE items SET stock_quantity = 1 WHERE sku = 'TECH-KB-002'")
                                conn.commit()
                    return output

                self.assert_rejected(change_stock, f"migration {changed_pass} changed")

    def test_rejects_duplicate_check_even_when_verify_reports_success(self):
        run = freeze.run

        def duplicate_check(action, db):
            output = run(action, db)
            return output.replace("C12 ", "C1  ") if action == "verify" else output

        self.assert_rejected(duplicate_check, "FAIL  all twelve integrity checks")

    def test_checks_named_trigger_before_migrate_can_restore_it(self):
        run = freeze.run

        def replace_trigger(action, db):
            output = run(action, db)
            if action == "rebuild":
                with closing(sqlite3.connect(db)) as conn:
                    conn.executescript("""
                        DROP TRIGGER trg_shipment_items_price;
                        CREATE TRIGGER other_trigger AFTER INSERT ON items BEGIN SELECT 1; END;
                    """)
            return output

        self.assert_rejected(replace_trigger, "FAIL  frozen trigger inventory")
