import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from app.adapters import MANUAL_SEED_RECORDS, SOURCES
from app.db import init_db, closing_conn, upsert_source, upsert_record
from scripts import watch


class NoticeTests(unittest.TestCase):
    day = date(2026, 12, 26)

    def test_pdf_requires_matching_identifier_and_release_clause(self):
        text = "PA 2027-019 December 20, 2026. 60 working days from the date of this letter,\nwhich is March 30, 2027"
        self.assertEqual(watch.release_day(text, "2027-019"), "2027-03-30")
        self.assertIsNone(watch.release_day(text, "2027-020"))
        self.assertIsNone(watch.release_day(text.split("60 working")[0], "2027-019"))

    def test_new_letter_deduplicated_and_undated_not_counted(self):
        page = '<a href="/files/a.pdf">PA 2027-021 (Obama Presidential records)</a>'
        rows = {}
        with patch.object(watch, "pdf_day", side_effect=[None, "2027-03-31"]) as read:
            watch.nara(page, rows, self.day)
            self.assertEqual(rows["pa:2027-021"]["kind"], "check")
            watch.nara(page, rows, self.day)
            watch.nara(page, rows, self.day)
            self.assertEqual(read.call_count, 2)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows["pa:2027-021"]["event_date"], "2027-03-31")

    def test_meeting_not_release_and_foreign_links_rejected(self):
        rows = {}
        watch.japan('<a href="/mofaj/test.html">第42回会合（令和9年1月10日）</a>'
                    '<a href="https://example.org">第43回会合</a>', rows, self.day)
        self.assertEqual(list(rows), ["mofa:42"])
        self.assertIsNone(rows["mofa:42"]["event_date"])

    def test_launch_event_is_not_publication(self):
        rows = {}
        with patch.object(watch, "fetch", return_value=b"Vernissage 3. Januar 2027. Dodis am 1. Januar 2027 ver\xc3\xb6ffentlichen wird."):
            watch.switzerland('Dodis <a href="/de/vernissage1996">DDS</a>', rows, self.day)
        self.assertEqual(rows["ch-dodis:dds-1996-planned"]["event_date"], "2027-01-01")
        watch.annual("AU", "On 1 January each year, National Archives releases Cabinet records", rows, self.day)
        self.assertEqual(rows["au-naa:cabinet-2006-planned"]["kind"], "estimate")

    def test_timeout_preserves_previous(self):
        with patch.object(watch, "fetch", side_effect=TimeoutError):
            _, meta, items = watch.check("JP", {"items": [{"source_country": "JP", "origin_id": "mofa:41"}]}, self.day)
        self.assertEqual(meta["status"], "error")
        self.assertEqual(len(items), 1)

    def test_base_catalog_matches_seeds(self):
        base = json.loads((watch.ROOT/"dist/data/snapshot.json").read_text())
        planned = [r for r in base["records"] if r["release_kind"] == "公開予定"]
        seeds = [r for r in MANUAL_SEED_RECORDS if r["release_kind"] == "公開予定"]
        self.assertGreaterEqual(len(planned), 14)
        self.assertTrue({(r["origin_id"], r["event_date"]) for r in seeds} <=
                        {(r["origin_id"], r["event_date"]) for r in planned})
        self.assertEqual(len(planned), len({r["url"] for r in planned}))
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp)/"seed.db"
            init_db(db)
            with closing_conn(db) as conn:
                for s in SOURCES:
                    upsert_source(conn, s.meta)
                for r in seeds:
                    upsert_record(conn, r)
                    self.assertEqual(upsert_record(conn, r)[:2], (False, False))
                self.assertGreaterEqual(conn.execute("SELECT count(*) FROM records WHERE summary_en!=''").fetchone()[0], 9)
