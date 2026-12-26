"""Check the library snapshot and its inclusion in new static exports."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.db import init_db
from scripts import enrich_and_export as exporter


class DigitizationTest(unittest.TestCase):
    def test_library_snapshot(self):
        source = exporter.STATIC_DIR / "digitization.json"
        snapshot = json.loads(source.read_text(encoding="utf-8"))
        rows = snapshot["libraries"]
        self.assertEqual(sorted(r["order"] for r in rows), list(range(31, 45)))
        self.assertEqual(len({r["code"] for r in rows}), 14)
        self.assertEqual(snapshot["retrieved"], "2026-12-26")
        self.assertEqual(sum(r["total"] for r in rows), 673521400)
        self.assertEqual(sum(r["scans"] for r in rows), 3100563)
        for row in rows:
            self.assertRegex(row["code"], r"^pl-[a-z]+$")
            self.assertGreater(row["total"], 0)
            self.assertGreaterEqual(row["scans"], 0)
        self.assertEqual(source.read_bytes(), (exporter.DIST_DIR / source.name).read_bytes())

    def test_export_includes_library_snapshot_without_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.db"
            out = Path(tmp) / "dist"
            init_db(db)
            with patch.object(exporter, "DIST_DIR", out):
                exporter.export_dist(db)
            for name in ("digitization.json", "notices.json", "index.html", "calendar.js", "app.js", "style.css"):
                self.assertEqual((out / name).read_bytes(), (exporter.STATIC_DIR / name).read_bytes())
