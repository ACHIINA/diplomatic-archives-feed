"""Acceptance tests for Diplomatic Archives Feed MVP."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.adapters import parse_gb_tna, parse_jp_jacar, parse_mofa_email, parse_us_frus_atom, parse_us_nsa, safe_url
from app.db import closing_conn, get_record_detail, init_db, query_records, record_check, upsert_record, upsert_source


def sample_source() -> dict:
    return {
        "id": "us-nsa",
        "name_ja": "米国・NSA",
        "name_orig": "NSA",
        "country": "US",
        "official_url": "https://nsarchive.gwu.edu/",
        "fetch_url": "https://nsarchive.gwu.edu/",
        "method": "HTML",
        "priority": "A",
        "cadence": "日次",
        "coverage_note": "test",
        "terms_note": "test",
    }


class TestDiplomaticArchivesFeed(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        init_db(self.db_path)
        with closing_conn(self.db_path) as conn:
            upsert_source(conn, sample_source())
            conn.commit()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_rerun_produces_zero_new_records_and_zero_extra_events(self) -> None:
        item = {
            "source_id": "us-nsa",
            "source_country": "US",
            "origin_id": "nsa:2026-12-23/test-book",
            "title_orig": "President Putin - Yeltsin New Year Surprise",
            "title_ja": "プーチン・エリツィン新史料",
            "summary_ja": "米国とロシアの会談記録",
            "url": "https://nsarchive.gwu.edu/briefing-book/2026-12-23/test-book",
            "subject_countries": ["US", "RU"],
            "topics": ["APEC"],
            "release_kind": "編集史料集公刊",
            "access_status": "全文オンライン",
            "event_date": "2026-12-23",
        }
        with closing_conn(self.db_path) as conn:
            is_new1, ev1, rec_id1 = upsert_record(conn, item, is_baseline=True)
            is_new2, ev2, rec_id2 = upsert_record(conn, item, is_baseline=False)
            conn.commit()
        self.assertTrue(is_new1)
        self.assertTrue(ev1)
        self.assertFalse(is_new2)
        self.assertFalse(ev2)
        self.assertEqual(rec_id1, rec_id2)

    def test_digitization_change_adds_one_event_not_new_record(self) -> None:
        base = {
            "source_id": "us-nsa",
            "source_country": "US",
            "origin_id": "nsa:okinawa-1972",
            "title_orig": "Okinawa Reversion Records",
            "title_ja": "沖縄返還関連記録",
            "summary_ja": "日米外交文書",
            "url": "https://example.org/okinawa",
            "subject_countries": ["US", "JP"],
            "release_kind": "原本閲覧公開",
            "access_status": "館内閲覧のみ",
            "event_date": "2026-03-01",
        }
        updated = dict(base, release_kind="新規電子化", access_status="全文オンライン", url="https://example.org/okinawa-digital")
        with closing_conn(self.db_path) as conn:
            _, _, rid1 = upsert_record(conn, base, is_baseline=True)
            is_new, added_ev, rid2 = upsert_record(conn, updated, is_baseline=False)
            detail = get_record_detail(conn, rid1)
        self.assertEqual(rid1, rid2)
        self.assertFalse(is_new)
        self.assertTrue(added_ev)
        self.assertEqual(len(detail["events"]), 2)
        self.assertIn("https://example.org/okinawa", detail["aliases"])

    def test_two_char_japanese_search_matches(self) -> None:
        item = {
            "source_id": "us-nsa",
            "source_country": "US",
            "origin_id": "nsa:jp-test",
            "title_orig": "Okinawa talks",
            "title_ja": "沖縄返還をめぐる米国交渉",
            "summary_ja": "",
            "url": "https://example.org/jp",
            "subject_countries": ["JP", "US"],
            "release_kind": "原本閲覧公開",
            "access_status": "全文オンライン",
            "event_date": None,
        }
        with closing_conn(self.db_path) as conn:
            upsert_record(conn, item)
            hits_okinawa = query_records(conn, q="沖縄")
            hits_us = query_records(conn, q="米国")
            hits_miss = query_records(conn, q="英国")
        self.assertEqual(len(hits_okinawa), 1)
        self.assertEqual(len(hits_us), 1)
        self.assertEqual(len(hits_miss), 0)
        self.assertIsNone(hits_okinawa[0]["event_date"])

    def test_failed_check_keeps_previous_records(self) -> None:
        item = {
            "source_id": "us-nsa",
            "source_country": "US",
            "origin_id": "nsa:keep-me",
            "title_orig": "Keep Me",
            "url": "https://example.org/keep",
            "release_kind": "公開状態未確認",
            "access_status": "未確認",
            "event_date": "2026-12-20",
        }
        with closing_conn(self.db_path) as conn:
            upsert_record(conn, item)
            record_check(
                conn,
                "us-nsa",
                "2026-12-25T00:00:00+00:00",
                "2026-12-25T00:00:05+00:00",
                "error",
                http_status=403,
                error_message="HTTP 403: Forbidden",
            )
            conn.commit()
            rows = query_records(conn)
            src = conn.execute("SELECT last_status, last_error FROM sources WHERE id='us-nsa'").fetchone()
        self.assertEqual(len(rows), 1)
        self.assertEqual(src["last_status"], "error")
        self.assertIn("403", src["last_error"])

    def test_safe_url_and_parsers(self) -> None:
        self.assertIsNone(safe_url("https://example.org/", "javascript:alert(1)"))
        self.assertIsNone(safe_url("https://example.org/", ""))

        gb_html = b'<h3><a href="https://www.nationalarchives.gov.uk/news/document-releases/sample/">Cabinet Office files</a></h3><p>17 December 2026</p>'
        gb = parse_gb_tna(gb_html, "https://www.nationalarchives.gov.uk/news/document-releases/")
        self.assertEqual(len(gb), 1)
        self.assertEqual(gb[0]["event_date"], "2026-12-17")

        jp_html = '<ul><li><time class="news-date">2026/11/17</time><a href="https://www.jacar.go.jp/wp/janews/contents/2767/">新規資料公開のお知らせ</a></li></ul>'.encode("utf-8")
        jp = parse_jp_jacar(jp_html, "https://www.jacar.go.jp/wp/janews/")
        self.assertEqual(len(jp), 1)
        self.assertEqual(jp[0]["event_date"], "2026-11-17")

        frus_xml = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title/><id>/historicaldocuments/frus1989-92v31</id><link href="/historicaldocuments/frus1989-92v31"/><published>2026-09-18</published></entry></feed>'
        us = parse_us_frus_atom(frus_xml, "https://history.state.gov/open/frus-latest.xml")
        self.assertEqual(len(us), 1)
        self.assertEqual(us[0]["record_date"], "1989-92")

        nsa_html = b'<a href="/briefing-book/2026-12-23/president-putin-test">President Putin Test Briefing Book</a>'
        nsa = parse_us_nsa(nsa_html, "https://nsarchive.gwu.edu/")
        self.assertEqual(len(nsa), 1)
        self.assertEqual(nsa[0]["event_date"], "2026-12-23")

    def test_mofa_email_parser_allowlist_and_filter(self) -> None:
        sample_mail = "\n".join([
            "2026/12/23 外交記録の公開について（令和8年度）",
            "https://www.mofa.go.jp/mofaj/press/release/pressit_000001_04667.html",
            "2026/12/24 外交史料館 偽フィッシング案内",
            "https://evil.example.org/mofa/fake.html",
            "2026/12/24 パスポート窓口のご案内",
            "https://www.mofa.go.jp/mofaj/toko/passport/index.html",
            "2026/11/30 外交記録公開目録（通常公開） https://www.mofa.go.jp/mofaj/files/101125911.pdf",
        ])
        parsed = parse_mofa_email(sample_mail)
        self.assertEqual(len(parsed), 2)
        self.assertTrue(all(r["review_status"] == "needs_check" for r in parsed))
        self.assertTrue(all("mofa.go.jp" in r["url"] for r in parsed))
        self.assertEqual(parsed[0]["event_date"], "2026-12-23")
        self.assertEqual(parsed[1]["event_date"], "2026-11-30")


if __name__ == "__main__":
    unittest.main()
