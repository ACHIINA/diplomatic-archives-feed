"""SQLite storage, schema, deduplication, and search for Diplomatic Archives Feed MVP."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "archives.db"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    return unicodedata.normalize("NFKC", value).casefold().strip()


def compute_hash(*parts: Any) -> str:
    payload = "||".join("" if p is None else str(p) for p in parts)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY,
    name_ja TEXT NOT NULL,
    name_orig TEXT NOT NULL,
    country TEXT NOT NULL,
    official_url TEXT NOT NULL,
    fetch_url TEXT NOT NULL,
    method TEXT NOT NULL,
    priority TEXT NOT NULL,
    cadence TEXT NOT NULL,
    coverage_note TEXT NOT NULL,
    terms_note TEXT NOT NULL,
    last_status TEXT NOT NULL DEFAULT 'never',
    last_http_status INTEGER,
    last_checked_at TEXT,
    last_success_at TEXT,
    last_error TEXT,
    last_item_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL REFERENCES sources(id),
    source_country TEXT NOT NULL,
    origin_id TEXT NOT NULL,
    title_orig TEXT NOT NULL,
    title_ja TEXT NOT NULL DEFAULT '',
    summary_ja TEXT NOT NULL DEFAULT '',
    summary_en TEXT NOT NULL DEFAULT '',
    about_ja TEXT NOT NULL DEFAULT '',
    about_en TEXT NOT NULL DEFAULT '',
    url TEXT NOT NULL,
    aliases_json TEXT NOT NULL DEFAULT '[]',
    subject_countries_json TEXT NOT NULL DEFAULT '[]',
    topics_json TEXT NOT NULL DEFAULT '[]',
    record_date TEXT,
    record_date_precision TEXT NOT NULL DEFAULT 'unknown',
    release_kind TEXT NOT NULL,
    access_status TEXT NOT NULL,
    review_status TEXT NOT NULL DEFAULT 'pending',
    event_date TEXT,
    event_date_precision TEXT NOT NULL DEFAULT 'unknown',
    content_hash TEXT NOT NULL,
    search_blob TEXT NOT NULL,
    is_baseline INTEGER NOT NULL DEFAULT 0,
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    UNIQUE(source_id, origin_id)
);

CREATE INDEX IF NOT EXISTS idx_records_country ON records(source_country);
CREATE INDEX IF NOT EXISTS idx_records_event_date ON records(event_date DESC);
CREATE INDEX IF NOT EXISTS idx_records_source ON records(source_id);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id INTEGER NOT NULL REFERENCES records(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    event_date TEXT,
    date_precision TEXT NOT NULL DEFAULT 'unknown',
    observed_at TEXT NOT NULL,
    source_url TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    diff_hash TEXT NOT NULL,
    UNIQUE(record_id, event_type, diff_hash)
);

CREATE INDEX IF NOT EXISTS idx_events_record ON events(record_id);

CREATE TABLE IF NOT EXISTS checks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL REFERENCES sources(id),
    started_at TEXT NOT NULL,
    finished_at TEXT NOT NULL,
    status TEXT NOT NULL,
    http_status INTEGER,
    item_count INTEGER NOT NULL DEFAULT 0,
    new_count INTEGER NOT NULL DEFAULT 0,
    event_count INTEGER NOT NULL DEFAULT 0,
    error_message TEXT
);

CREATE INDEX IF NOT EXISTS idx_checks_source ON checks(source_id, id DESC);
"""


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing_conn(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()


@contextmanager
def closing_conn(db_path: Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(db_path), timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
    finally:
        conn.close()


def upsert_source(conn: sqlite3.Connection, meta: dict[str, Any]) -> None:
    conn.execute(
        """
        INSERT INTO sources (
            id, name_ja, name_orig, country, official_url, fetch_url,
            method, priority, cadence, coverage_note, terms_note
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            name_ja=excluded.name_ja,
            name_orig=excluded.name_orig,
            country=excluded.country,
            official_url=excluded.official_url,
            fetch_url=excluded.fetch_url,
            method=excluded.method,
            priority=excluded.priority,
            cadence=excluded.cadence,
            coverage_note=excluded.coverage_note,
            terms_note=excluded.terms_note
        """,
        (
            meta["id"],
            meta["name_ja"],
            meta["name_orig"],
            meta["country"],
            meta["official_url"],
            meta["fetch_url"],
            meta["method"],
            meta["priority"],
            meta["cadence"],
            meta["coverage_note"],
            meta["terms_note"],
        ),
    )


def _build_search_blob(item: dict[str, Any]) -> str:
    parts = [
        item.get("origin_id", ""),
        item.get("title_orig", ""),
        item.get("title_ja", ""),
        item.get("summary_ja", ""),
        " ".join(item.get("subject_countries") or []),
        " ".join(item.get("topics") or []),
        item.get("release_kind", ""),
        item.get("access_status", ""),
        item.get("record_date") or "",
        item.get("event_date") or "",
    ]
    return normalize_text(" ".join(parts))


def upsert_record(
    conn: sqlite3.Connection,
    item: dict[str, Any],
    *,
    is_baseline: bool = False,
    observed_at: str | None = None,
) -> tuple[bool, bool, int]:
    """Insert or update a normalized record.

    Returns (is_new_record, added_event, record_id).
    Never treats a URL-only change or re-seen item as a brand-new record.
    """
    now = observed_at or utc_now_iso()
    source_id = item["source_id"]
    origin_id = item["origin_id"]
    url = item["url"]
    release_kind = item.get("release_kind", "公開状態未確認")
    access_status = item.get("access_status", "未確認")
    event_date = item.get("event_date")
    event_date_precision = item.get("event_date_precision", "day" if event_date else "unknown")
    content_hash = compute_hash(
        item.get("title_orig", ""),
        release_kind,
        access_status,
        event_date or "",
        item.get("record_date") or "",
    )
    search_blob = _build_search_blob(item)

    row = conn.execute(
        "SELECT * FROM records WHERE source_id = ? AND origin_id = ?",
        (source_id, origin_id),
    ).fetchone()

    if row is None:
        cur = conn.execute(
            """
            INSERT INTO records (
                source_id, source_country, origin_id, title_orig, title_ja, summary_ja, summary_en,
                url, aliases_json, subject_countries_json, topics_json,
                record_date, record_date_precision, release_kind, access_status,
                review_status, event_date, event_date_precision, content_hash,
                search_blob, is_baseline, first_seen_at, last_seen_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_id,
                item["source_country"],
                origin_id,
                item["title_orig"],
                item.get("title_ja", ""),
                item.get("summary_ja", ""),
                item.get("summary_en", ""),
                url,
                json.dumps([], ensure_ascii=False),
                json.dumps(item.get("subject_countries") or [], ensure_ascii=False),
                json.dumps(item.get("topics") or [], ensure_ascii=False),
                item.get("record_date"),
                item.get("record_date_precision", "unknown"),
                release_kind,
                access_status,
                item.get("review_status", "pending"),
                event_date,
                event_date_precision,
                content_hash,
                search_blob,
                1 if is_baseline else 0,
                now,
                now,
            ),
        )
        record_id = int(cur.lastrowid)
        event_type = "baseline" if is_baseline else item.get("event_type", release_kind)
        diff_hash = compute_hash(event_type, event_date or "", url, release_kind, access_status)
        conn.execute(
            """
            INSERT OR IGNORE INTO events (
                record_id, event_type, event_date, date_precision,
                observed_at, source_url, note, diff_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                event_type,
                event_date,
                event_date_precision,
                now,
                url,
                item.get("event_note", "初回ベースライン登録" if is_baseline else "新規取得"),
                diff_hash,
            ),
        )
        return True, True, record_id

    record_id = int(row["id"])
    aliases = json.loads(row["aliases_json"] or "[]")
    url_changed = row["url"] != url
    if url_changed and row["url"] not in aliases:
        aliases.append(row["url"])

    added_event = False
    changes: list[str] = []
    if row["release_kind"] != release_kind:
        changes.append(f"公開種別: {row['release_kind']} → {release_kind}")
    if row["access_status"] != access_status:
        changes.append(f"閲覧状態: {row['access_status']} → {access_status}")
    if row["title_orig"] != item["title_orig"]:
        changes.append("原題更新")
    if url_changed:
        changes.append("URL変更（同一原典ID）")

    if changes:
        note = " / ".join(changes)
        event_type = "状態変更"
        if "新規電子化" in release_kind and row["release_kind"] != release_kind:
            event_type = "新規電子化"
        diff_hash = compute_hash(event_type, content_hash, url, note)
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO events (
                record_id, event_type, event_date, date_precision,
                observed_at, source_url, note, diff_hash
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                event_type,
                event_date or row["event_date"],
                event_date_precision if event_date else row["event_date_precision"],
                now,
                url,
                note,
                diff_hash,
            ),
        )
        added_event = cur.rowcount > 0

    conn.execute(
        """
        UPDATE records SET
            title_orig = ?,
            url = ?,
            aliases_json = ?,
            release_kind = ?,
            access_status = ?,
            event_date = COALESCE(?, event_date),
            event_date_precision = CASE WHEN ? IS NOT NULL THEN ? ELSE event_date_precision END,
            content_hash = ?,
            search_blob = ?,
            last_seen_at = ?
        WHERE id = ?
        """,
        (
            item["title_orig"],
            url,
            json.dumps(aliases, ensure_ascii=False),
            release_kind,
            access_status,
            event_date,
            event_date,
            event_date_precision,
            content_hash,
            search_blob,
            now,
            record_id,
        ),
    )
    return False, added_event, record_id


def record_check(
    conn: sqlite3.Connection,
    source_id: str,
    started_at: str,
    finished_at: str,
    status: str,
    *,
    http_status: int | None = None,
    item_count: int = 0,
    new_count: int = 0,
    event_count: int = 0,
    error_message: str | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO checks (
            source_id, started_at, finished_at, status,
            http_status, item_count, new_count, event_count, error_message
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            source_id,
            started_at,
            finished_at,
            status,
            http_status,
            item_count,
            new_count,
            event_count,
            error_message,
        ),
    )
    if status == "ok":
        conn.execute(
            """
            UPDATE sources SET
                last_status = 'ok',
                last_http_status = ?,
                last_checked_at = ?,
                last_success_at = ?,
                last_error = NULL,
                last_item_count = ?
            WHERE id = ?
            """,
            (http_status, finished_at, finished_at, item_count, source_id),
        )
    else:
        conn.execute(
            """
            UPDATE sources SET
                last_status = ?,
                last_http_status = ?,
                last_checked_at = ?,
                last_error = ?
            WHERE id = ?
            """,
            (status, http_status, finished_at, error_message, source_id),
        )


def query_records(
    conn: sqlite3.Connection,
    *,
    country: str | None = None,
    source_id: str | None = None,
    release_kind: str | None = None,
    q: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    sql = """
        SELECT r.*, s.name_ja AS source_name_ja, s.name_orig AS source_name_orig,
               (SELECT COUNT(*) FROM events e WHERE e.record_id = r.id) AS event_count
        FROM records r
        JOIN sources s ON s.id = r.source_id
        WHERE 1=1
    """
    params: list[Any] = []
    if country and country in ("US", "GB", "JP", "KR", "AU", "DE", "CH"):
        sql += " AND r.source_country = ?"
        params.append(country)
    if source_id:
        sql += " AND r.source_id = ?"
        params.append(source_id)
    if release_kind:
        sql += " AND r.release_kind = ?"
        params.append(release_kind)
    if q and q.strip():
        for token in q.strip().split():
            sql += " AND r.search_blob LIKE ?"
            params.append(f"%{normalize_text(token)}%")

    sql += " ORDER BY COALESCE(r.event_date, '') DESC, r.first_seen_at DESC, r.id DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    return [_row_to_record(r) for r in rows]


def get_record_detail(conn: sqlite3.Connection, record_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        """
        SELECT r.*, s.name_ja AS source_name_ja, s.name_orig AS source_name_orig,
               s.official_url AS source_official_url, s.terms_note AS source_terms_note
        FROM records r
        JOIN sources s ON s.id = r.source_id
        WHERE r.id = ?
        """,
        (record_id,),
    ).fetchone()
    if row is None:
        return None
    item = _row_to_record(row)
    events = conn.execute(
        "SELECT * FROM events WHERE record_id = ? ORDER BY COALESCE(event_date, '') DESC, id DESC",
        (record_id,),
    ).fetchall()
    item["events"] = [dict(e) for e in events]
    item["source_official_url"] = row["source_official_url"]
    item["source_terms_note"] = row["source_terms_note"]
    return item


def _row_to_record(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["aliases"] = json.loads(d.pop("aliases_json", "[]") or "[]")
    d["subject_countries"] = json.loads(d.pop("subject_countries_json", "[]") or "[]")
    d["topics"] = json.loads(d.pop("topics_json", "[]") or "[]")
    return d
